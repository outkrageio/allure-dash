from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from ..deps import get_db
from ...models import Project, TestRun
from ...schemas import ProjectStats, TrendDataPoint, DashboardStats

router = APIRouter()


def get_project_or_404(db: Session, project_id: int) -> Project:
    """Get a project by ID or raise 404."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail=f"Project with ID {project_id} not found")
    return project


@router.get("/{project_id}/stats", response_model=ProjectStats)
def get_project_stats(
    project_id: int,
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
):
    """Get statistics for a project."""
    project = get_project_or_404(db, project_id)

    cutoff = datetime.utcnow() - timedelta(days=days)

    # Get runs in the time period
    runs = (
        db.query(TestRun)
        .filter(TestRun.project_id == project_id, TestRun.created_at >= cutoff)
        .order_by(desc(TestRun.created_at))
        .all()
    )

    if not runs:
        return ProjectStats(
            project_id=project_id,
            total_runs=0,
            total_test_cases=0,
            avg_pass_rate=0.0,
            avg_duration_ms=0.0,
            last_run_at=None,
            trend="stable",
        )

    total_runs = len(runs)
    total_test_cases = sum(r.total_count for r in runs)
    avg_pass_rate = sum(r.passed_count / r.total_count if r.total_count > 0 else 0 for r in runs) / total_runs
    avg_duration = sum(r.duration_ms or 0 for r in runs) / total_runs

    # Calculate trend (compare recent half vs older half)
    mid = total_runs // 2
    if mid > 0:
        recent_runs = runs[:mid]
        older_runs = runs[mid:]
        recent_rate = sum(r.passed_count / r.total_count if r.total_count > 0 else 0 for r in recent_runs) / len(recent_runs)
        older_rate = sum(r.passed_count / r.total_count if r.total_count > 0 else 0 for r in older_runs) / len(older_runs)

        if recent_rate > older_rate + 0.05:
            trend = "improving"
        elif recent_rate < older_rate - 0.05:
            trend = "declining"
        else:
            trend = "stable"
    else:
        trend = "stable"

    return ProjectStats(
        project_id=project_id,
        total_runs=total_runs,
        total_test_cases=total_test_cases,
        avg_pass_rate=avg_pass_rate,
        avg_duration_ms=avg_duration,
        last_run_at=runs[0].created_at,
        trend=trend,
    )


@router.get("/{project_id}/stats/trends", response_model=list[TrendDataPoint])
def get_project_trends(
    project_id: int,
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
):
    """Get trend data for a project (daily aggregations)."""
    get_project_or_404(db, project_id)

    cutoff = datetime.utcnow() - timedelta(days=days)

    runs = (
        db.query(TestRun)
        .filter(TestRun.project_id == project_id, TestRun.created_at >= cutoff)
        .order_by(TestRun.created_at)
        .all()
    )

    # Group by date
    daily_data: dict[str, list[TestRun]] = {}
    for run in runs:
        date_key = run.created_at.date().isoformat()
        if date_key not in daily_data:
            daily_data[date_key] = []
        daily_data[date_key].append(run)

    # Calculate aggregations
    result = []
    for date_str, day_runs in sorted(daily_data.items()):
        total = sum(r.total_count for r in day_runs)
        passed = sum(r.passed_count for r in day_runs)
        failed = sum(r.failed_count for r in day_runs)
        broken = sum(r.broken_count for r in day_runs)
        skipped = sum(r.skipped_count for r in day_runs)

        result.append(TrendDataPoint(
            date=datetime.fromisoformat(date_str),
            total_count=total,
            passed_count=passed,
            failed_count=failed,
            broken_count=broken,
            skipped_count=skipped,
            pass_rate=passed / total if total > 0 else 0,
        ))

    return result


@router.get("/stats", response_model=DashboardStats)
def get_dashboard_stats(db: Session = Depends(get_db)):
    """Get overall dashboard statistics."""
    total_projects = db.query(Project).count()

    today = datetime.utcnow().date()
    today_start = datetime.combine(today, datetime.min.time())

    week_ago = datetime.utcnow() - timedelta(days=7)

    runs_today = (
        db.query(TestRun)
        .filter(TestRun.created_at >= today_start)
        .count()
    )

    runs_week = (
        db.query(TestRun)
        .filter(TestRun.created_at >= week_ago)
        .count()
    )

    # Calculate overall pass rate from recent runs
    recent_runs = (
        db.query(TestRun)
        .filter(TestRun.created_at >= week_ago)
        .all()
    )

    if recent_runs:
        total_tests = sum(r.total_count for r in recent_runs)
        total_passed = sum(r.passed_count for r in recent_runs)
        overall_pass_rate = total_passed / total_tests if total_tests > 0 else 0
    else:
        overall_pass_rate = 0

    # Count projects with failures in last run
    projects_with_failures = 0
    projects = db.query(Project).all()
    for project in projects:
        last_run = (
            db.query(TestRun)
            .filter(TestRun.project_id == project.id)
            .order_by(desc(TestRun.created_at))
            .first()
        )
        if last_run and (last_run.failed_count > 0 or last_run.broken_count > 0):
            projects_with_failures += 1

    return DashboardStats(
        total_projects=total_projects,
        total_runs_today=runs_today,
        total_runs_week=runs_week,
        overall_pass_rate=overall_pass_rate,
        projects_with_recent_failures=projects_with_failures,
    )
