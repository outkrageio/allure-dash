from datetime import datetime
from pydantic import BaseModel
from typing import Optional


class LabelResponse(BaseModel):
    """Schema for label response."""
    id: int
    name: str
    value: Optional[str]

    class Config:
        from_attributes = True


class AttachmentResponse(BaseModel):
    """Schema for attachment response."""
    id: int
    name: Optional[str]
    source: Optional[str]
    content_type: Optional[str]
    file_size: Optional[int]

    class Config:
        from_attributes = True


class StepResponse(BaseModel):
    """Schema for step response (supports nesting)."""
    id: int
    name: str
    status: Optional[str]
    status_message: Optional[str]
    start_time: Optional[datetime]
    stop_time: Optional[datetime]
    duration_ms: Optional[int]
    steps: list["StepResponse"] = []
    attachments: list[AttachmentResponse] = []

    class Config:
        from_attributes = True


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


class TestCaseDetail(BaseModel):
    """Detailed test case with all information."""
    id: int
    uuid: Optional[str]
    history_id: Optional[str]
    test_case_id: Optional[str]
    name: str
    full_name: Optional[str]
    description: Optional[str]
    description_html: Optional[str]
    status: str
    status_message: Optional[str]
    status_trace: Optional[str]
    stage: Optional[str]
    start_time: Optional[datetime]
    stop_time: Optional[datetime]
    duration_ms: Optional[int]
    parameters: Optional[list[dict]]
    links: Optional[list[dict]]
    labels: list[LabelResponse] = []
    steps: list[StepResponse] = []
    attachments: list[AttachmentResponse] = []

    class Config:
        from_attributes = True


class TestCaseListResponse(BaseModel):
    """Schema for paginated test cases list."""
    items: list[TestCaseSummary]
    total: int
    page: int
    per_page: int


# Update forward references
StepResponse.model_rebuild()
