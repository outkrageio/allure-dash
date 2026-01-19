"""Pydantic schemas for parsing Allure JSON format."""

from pydantic import BaseModel
from typing import Optional


class AllureStatusDetails(BaseModel):
    """Status details from Allure result."""
    known: Optional[bool] = None
    muted: Optional[bool] = None
    flaky: Optional[bool] = None
    message: Optional[str] = None
    trace: Optional[str] = None


class AllureAttachment(BaseModel):
    """Attachment from Allure result."""
    name: Optional[str] = None
    source: str
    type: Optional[str] = None


class AllureStep(BaseModel):
    """Step from Allure result (supports nesting)."""
    name: str
    status: Optional[str] = None
    statusDetails: Optional[AllureStatusDetails] = None
    stage: Optional[str] = None
    start: Optional[int] = None  # Unix timestamp in milliseconds
    stop: Optional[int] = None
    steps: Optional[list["AllureStep"]] = None
    attachments: Optional[list[AllureAttachment]] = None
    parameters: Optional[list["AllureParameter"]] = None


class AllureLabel(BaseModel):
    """Label from Allure result."""
    name: str
    value: Optional[str] = None


class AllureParameter(BaseModel):
    """Parameter from Allure result."""
    name: str
    value: Optional[str] = None
    excluded: Optional[bool] = None
    mode: Optional[str] = None


class AllureLink(BaseModel):
    """Link from Allure result."""
    name: Optional[str] = None
    url: str
    type: Optional[str] = None


class AllureResult(BaseModel):
    """Complete Allure test result."""
    uuid: Optional[str] = None
    historyId: Optional[str] = None
    testCaseId: Optional[str] = None
    name: str
    fullName: Optional[str] = None
    description: Optional[str] = None
    descriptionHtml: Optional[str] = None
    status: str
    statusDetails: Optional[AllureStatusDetails] = None
    stage: Optional[str] = None
    start: Optional[int] = None  # Unix timestamp in milliseconds
    stop: Optional[int] = None
    labels: Optional[list[AllureLabel]] = None
    links: Optional[list[AllureLink]] = None
    parameters: Optional[list[AllureParameter]] = None
    attachments: Optional[list[AllureAttachment]] = None
    steps: Optional[list[AllureStep]] = None


class AllureContainer(BaseModel):
    """Allure container (test suite/class)."""
    uuid: Optional[str] = None
    name: Optional[str] = None
    children: Optional[list[str]] = None
    befores: Optional[list[AllureStep]] = None
    afters: Optional[list[AllureStep]] = None
    start: Optional[int] = None
    stop: Optional[int] = None


# Update forward references
AllureStep.model_rebuild()
