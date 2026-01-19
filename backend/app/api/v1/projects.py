from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import desc
from slugify import slugify

from ..deps import get_db
from ...models import Project, TestRun
from ...schemas import ProjectCreate, ProjectUpdate, ProjectResponse, ProjectListResponse
from ...schemas.project import TestRunSummary
from ...utils.exceptions import ProjectNotFoundError, ProjectSlugExistsError

router = APIRouter()


def get_project_or_404(db: Session, project_id: int) -> Project:
    """Get a project by ID or raise 404."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail=f"Project with ID {project_id} not found")
    return project


def get_last_run(db: Session, project_id: int) -> TestRun | None:
    """Get the most recent test run for a project."""
    return (
        db.query(TestRun)
        .filter(TestRun.project_id == project_id)
        .order_by(desc(TestRun.created_at))
        .first()
    )


@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(project_in: ProjectCreate, db: Session = Depends(get_db)):
    """Create a new project."""
    # Generate slug from name
    slug = slugify(project_in.name)

    # Check if slug already exists
    existing = db.query(Project).filter(Project.slug == slug).first()
    if existing:
        # Add a number suffix to make it unique
        counter = 1
        while existing:
            new_slug = f"{slug}-{counter}"
            existing = db.query(Project).filter(Project.slug == new_slug).first()
            counter += 1
        slug = new_slug if counter > 1 else f"{slug}-1"

    project = Project(
        name=project_in.name,
        slug=slug,
        description=project_in.description,
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


@router.get("", response_model=list[ProjectResponse])
def list_projects(db: Session = Depends(get_db)):
    """List all projects with their last test run."""
    projects = db.query(Project).order_by(desc(Project.updated_at)).all()

    result = []
    for project in projects:
        last_run = get_last_run(db, project.id)
        project_response = ProjectResponse.model_validate(project)
        if last_run:
            project_response.last_run = TestRunSummary.model_validate(last_run)
        result.append(project_response)

    return result


@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(project_id: int, db: Session = Depends(get_db)):
    """Get a project by ID."""
    project = get_project_or_404(db, project_id)
    last_run = get_last_run(db, project.id)
    project_response = ProjectResponse.model_validate(project)
    if last_run:
        project_response.last_run = TestRunSummary.model_validate(last_run)
    return project_response


@router.put("/{project_id}", response_model=ProjectResponse)
def update_project(project_id: int, project_in: ProjectUpdate, db: Session = Depends(get_db)):
    """Update a project."""
    project = get_project_or_404(db, project_id)

    if project_in.name is not None:
        project.name = project_in.name
    if project_in.description is not None:
        project.description = project_in.description

    db.commit()
    db.refresh(project)

    last_run = get_last_run(db, project.id)
    project_response = ProjectResponse.model_validate(project)
    if last_run:
        project_response.last_run = TestRunSummary.model_validate(last_run)
    return project_response


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(project_id: int, db: Session = Depends(get_db)):
    """Delete a project and all its test runs."""
    project = get_project_or_404(db, project_id)
    db.delete(project)
    db.commit()
    return None
