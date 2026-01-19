from fastapi import HTTPException, status


class AllureDashException(Exception):
    """Base exception for Allure Dashboard."""

    def __init__(self, message: str, code: str | None = None, status_code: int = 400):
        self.message = message
        self.code = code
        self.status_code = status_code
        super().__init__(message)


class ProjectNotFoundError(AllureDashException):
    """Raised when a project is not found."""

    def __init__(self, project_id: int):
        super().__init__(
            message=f"Project with ID {project_id} not found",
            code="PROJECT_NOT_FOUND",
            status_code=404,
        )


class TestRunNotFoundError(AllureDashException):
    """Raised when a test run is not found."""

    def __init__(self, run_id: int):
        super().__init__(
            message=f"Test run with ID {run_id} not found",
            code="TEST_RUN_NOT_FOUND",
            status_code=404,
        )


class TestCaseNotFoundError(AllureDashException):
    """Raised when a test case is not found."""

    def __init__(self, case_id: int):
        super().__init__(
            message=f"Test case with ID {case_id} not found",
            code="TEST_CASE_NOT_FOUND",
            status_code=404,
        )


class AttachmentNotFoundError(AllureDashException):
    """Raised when an attachment is not found."""

    def __init__(self, attachment_id: int):
        super().__init__(
            message=f"Attachment with ID {attachment_id} not found",
            code="ATTACHMENT_NOT_FOUND",
            status_code=404,
        )


class InvalidZipFileError(AllureDashException):
    """Raised when an uploaded zip file is invalid."""

    def __init__(self, message: str = "Invalid zip file"):
        super().__init__(
            message=message,
            code="INVALID_ZIP_FILE",
            status_code=400,
        )


class ProjectSlugExistsError(AllureDashException):
    """Raised when a project with the same slug already exists."""

    def __init__(self, slug: str):
        super().__init__(
            message=f"Project with slug '{slug}' already exists",
            code="PROJECT_SLUG_EXISTS",
            status_code=409,
        )
