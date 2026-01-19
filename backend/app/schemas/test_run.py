from datetime import datetime
from pydantic import BaseModel, computed_field
from typing import Optional


class TestRunSummary(BaseModel):
    """Summary of a test run."""
    id: int
    project_id: int
    created_at: datetime
    total_count: int
    passed_count: int
    failed_count: int
    broken_count: int
    skipped_count: int
    unknown_count: int
    duration_ms: int

    @computed_field
    @property
    def pass_rate(self) -> float:
        if self.total_count == 0:
            return 0.0
        return self.passed_count / self.total_count

    class Config:
        from_attributes = True


class TestRunListResponse(BaseModel):
    """Schema for paginated test runs list."""
    items: list[TestRunSummary]
    total: int
    page: int
    per_page: int


class TestCaseSummary(BaseModel):
    """Summary of a test case."""
    id: int
    name: str
    full_name: Optional[str]
    status: str
    duration_ms: Optional[int]
    status_message: Optional[str]

    class Config:
        from_attributes = True


class TestRunDetail(TestRunSummary):
    """Detailed test run with test cases."""
    test_cases: list[TestCaseSummary] = []

    class Config:
        from_attributes = True
