from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session

from ..deps import get_db
from ...models import Project
from ...schemas import TestRunSummary
from ...services.result_parser import parse_allure_zip
from ...utils.exceptions import InvalidZipFileError
from ...config import get_settings

router = APIRouter()
settings = get_settings()


def get_project_or_404(db: Session, project_id: int) -> Project:
    """Get a project by ID or raise 404."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail=f"Project with ID {project_id} not found")
    return project


@router.post("/{project_id}/results", response_model=TestRunSummary, status_code=status.HTTP_201_CREATED)
async def upload_results(
    project_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """
    Upload Allure test results as a zip file.

    The zip file should contain Allure result files (*-result.json) and any attachments.
    This is typically the contents of the allure-results directory.

    Example usage with curl:
    ```bash
    zip -r allure-results.zip allure-results/
    curl -X POST -F "file=@allure-results.zip" http://localhost:8000/api/v1/projects/1/results
    ```
    """
    project = get_project_or_404(db, project_id)

    # Validate file type
    if not file.filename or not file.filename.endswith('.zip'):
        raise HTTPException(
            status_code=400,
            detail="File must be a zip file"
        )

    # Read file content
    content = await file.read()

    # Check file size
    max_size = settings.max_upload_size_mb * 1024 * 1024  # Convert to bytes
    if len(content) > max_size:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size is {settings.max_upload_size_mb}MB"
        )

    try:
        test_run = parse_allure_zip(db, project, content)
        return TestRunSummary.model_validate(test_run)
    except InvalidZipFileError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing results: {str(e)}")
