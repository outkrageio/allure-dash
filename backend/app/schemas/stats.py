from datetime import datetime
from pydantic import BaseModel
from typing import Optional


class ProjectStats(BaseModel):
    """Statistics for a project."""
    project_id: int
    total_runs: int
    total_test_cases: int
    avg_pass_rate: float
    avg_duration_ms: float
    last_run_at: Optional[datetime]
    trend: str  # "improving", "declining", "stable"


class TrendDataPoint(BaseModel):
    """Single data point for trend chart."""
    date: datetime
    total_count: int
    passed_count: int
    failed_count: int
    broken_count: int
    skipped_count: int
    pass_rate: float


class DashboardStats(BaseModel):
    """Overall dashboard statistics."""
    total_projects: int
    total_runs_today: int
    total_runs_week: int
    overall_pass_rate: float
    projects_with_recent_failures: int
