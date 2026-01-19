from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import desc

from ..deps import get_db
from ...models import Project, TestRun, TestCase, Step
from ...schemas import (
    TestRunSummary,
    TestRunDetail,
    TestRunListResponse,
    TestCaseListResponse,
)
from ...schemas.test_case import TestCaseSummary, TestCaseDetail, LabelResponse, StepResponse, AttachmentResponse
from ...utils.storage import delete_run_attachments

router = APIRouter()


def get_project_or_404(db: Session, project_id: int) -> Project:
    """Get a project by ID or raise 404."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail=f"Project with ID {project_id} not found")
    return project


def get_run_or_404(db: Session, project_id: int, run_id: int) -> TestRun:
    """Get a test run by ID or raise 404."""
    run = (
        db.query(TestRun)
        .filter(TestRun.id == run_id, TestRun.project_id == project_id)
        .first()
    )
    if not run:
        raise HTTPException(status_code=404, detail=f"Test run with ID {run_id} not found")
    return run


def build_step_tree(steps: list[Step], parent_id: int | None = None) -> list[StepResponse]:
    """Build a tree of steps from flat list."""
    result = []
    for step in steps:
        if step.parent_step_id == parent_id:
            step_response = StepResponse(
                id=step.id,
                name=step.name,
                status=step.status,
                status_message=step.status_message,
                start_time=step.start_time,
                stop_time=step.stop_time,
                duration_ms=step.duration_ms,
                steps=build_step_tree(steps, step.id),
                attachments=[AttachmentResponse.model_validate(a) for a in step.attachments],
            )
            result.append(step_response)
    return sorted(result, key=lambda x: x.id)


@router.get("/{project_id}/runs", response_model=TestRunListResponse)
def list_runs(
    project_id: int,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Get paginated list of test runs for a project."""
    project = get_project_or_404(db, project_id)

    # Get total count
    total = db.query(TestRun).filter(TestRun.project_id == project_id).count()

    # Get paginated runs
    runs = (
        db.query(TestRun)
        .filter(TestRun.project_id == project_id)
        .order_by(desc(TestRun.created_at))
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )

    return TestRunListResponse(
        items=[TestRunSummary.model_validate(run) for run in runs],
        total=total,
        page=page,
        per_page=per_page,
    )


@router.get("/{project_id}/runs/{run_id}", response_model=TestRunDetail)
def get_run(
    project_id: int,
    run_id: int,
    db: Session = Depends(get_db),
):
    """Get detailed information about a test run including test cases."""
    run = get_run_or_404(db, project_id, run_id)

    # Get test cases
    test_cases = (
        db.query(TestCase)
        .filter(TestCase.test_run_id == run_id)
        .order_by(TestCase.status, TestCase.name)
        .all()
    )

    return TestRunDetail(
        id=run.id,
        project_id=run.project_id,
        created_at=run.created_at,
        total_count=run.total_count,
        passed_count=run.passed_count,
        failed_count=run.failed_count,
        broken_count=run.broken_count,
        skipped_count=run.skipped_count,
        unknown_count=run.unknown_count,
        duration_ms=run.duration_ms,
        test_cases=[TestCaseSummary.model_validate(tc) for tc in test_cases],
    )


@router.get("/{project_id}/runs/{run_id}/cases", response_model=TestCaseListResponse)
def list_test_cases(
    project_id: int,
    run_id: int,
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=1, le=200),
    status: str | None = Query(None),
    search: str | None = Query(None),
    db: Session = Depends(get_db),
):
    """Get paginated list of test cases for a run."""
    get_run_or_404(db, project_id, run_id)

    query = db.query(TestCase).filter(TestCase.test_run_id == run_id)

    if status:
        query = query.filter(TestCase.status == status)

    if search:
        search_term = f"%{search}%"
        query = query.filter(
            (TestCase.name.ilike(search_term)) | (TestCase.full_name.ilike(search_term))
        )

    total = query.count()

    test_cases = (
        query
        .order_by(TestCase.status, TestCase.name)
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )

    return TestCaseListResponse(
        items=[TestCaseSummary.model_validate(tc) for tc in test_cases],
        total=total,
        page=page,
        per_page=per_page,
    )


@router.get("/{project_id}/runs/{run_id}/cases/{case_id}", response_model=TestCaseDetail)
def get_test_case(
    project_id: int,
    run_id: int,
    case_id: int,
    db: Session = Depends(get_db),
):
    """Get detailed information about a test case."""
    get_run_or_404(db, project_id, run_id)

    test_case = (
        db.query(TestCase)
        .options(
            joinedload(TestCase.labels),
            joinedload(TestCase.steps),
            joinedload(TestCase.attachments),
        )
        .filter(TestCase.id == case_id, TestCase.test_run_id == run_id)
        .first()
    )

    if not test_case:
        raise HTTPException(status_code=404, detail=f"Test case with ID {case_id} not found")

    # Load step attachments
    for step in test_case.steps:
        db.refresh(step, ['attachments'])

    # Build step tree
    steps = build_step_tree(list(test_case.steps))

    return TestCaseDetail(
        id=test_case.id,
        uuid=test_case.uuid,
        history_id=test_case.history_id,
        test_case_id=test_case.test_case_id,
        name=test_case.name,
        full_name=test_case.full_name,
        description=test_case.description,
        description_html=test_case.description_html,
        status=test_case.status,
        status_message=test_case.status_message,
        status_trace=test_case.status_trace,
        stage=test_case.stage,
        start_time=test_case.start_time,
        stop_time=test_case.stop_time,
        duration_ms=test_case.duration_ms,
        parameters=test_case.parameters,
        links=test_case.links,
        labels=[LabelResponse.model_validate(l) for l in test_case.labels],
        steps=steps,
        attachments=[AttachmentResponse.model_validate(a) for a in test_case.attachments if a.step_id is None],
    )


@router.delete("/{project_id}/runs/{run_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_run(
    project_id: int,
    run_id: int,
    db: Session = Depends(get_db),
):
    """Delete a test run and all its test cases."""
    project = get_project_or_404(db, project_id)
    run = get_run_or_404(db, project_id, run_id)

    # Delete attachments from storage
    delete_run_attachments(project.slug, run_id)

    # Delete from database
    db.delete(run)
    db.commit()
    return None
