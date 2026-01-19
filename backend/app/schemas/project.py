from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional


class ProjectCreate(BaseModel):
    """Schema for creating a new project."""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None


class ProjectUpdate(BaseModel):
    """Schema for updating a project."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None


class TestRunSummary(BaseModel):
    """Summary of a test run (used in project listings)."""
    id: int
    created_at: datetime
    total_count: int
    passed_count: int
    failed_count: int
    broken_count: int
    skipped_count: int
    unknown_count: int
    duration_ms: int

    class Config:
        from_attributes = True


class ProjectResponse(BaseModel):
    """Schema for project response."""
    id: int
    name: str
    slug: str
    description: Optional[str]
    created_at: datetime
    updated_at: datetime
    last_run: Optional[TestRunSummary] = None

    class Config:
        from_attributes = True


class ProjectListResponse(BaseModel):
    """Schema for list of projects."""
    items: list[ProjectResponse]
    total: int
