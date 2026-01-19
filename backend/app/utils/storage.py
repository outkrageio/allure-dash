import os
import shutil
from pathlib import Path

from ..config import get_settings


def get_storage_path() -> Path:
    """Get the base storage path for attachments."""
    settings = get_settings()
    path = Path(settings.attachment_storage_path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_project_storage_path(project_slug: str) -> Path:
    """Get the storage path for a specific project."""
    path = get_storage_path() / project_slug
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_run_storage_path(project_slug: str, run_id: int) -> Path:
    """Get the storage path for a specific test run."""
    path = get_project_storage_path(project_slug) / str(run_id)
    path.mkdir(parents=True, exist_ok=True)
    return path


def save_attachment(
    project_slug: str,
    run_id: int,
    source_filename: str,
    content: bytes,
) -> str:
    """
    Save an attachment and return the relative file path.

    Args:
        project_slug: The project slug
        run_id: The test run ID
        source_filename: Original filename from Allure
        content: File content as bytes

    Returns:
        Relative path to the saved file
    """
    run_path = get_run_storage_path(project_slug, run_id)
    file_path = run_path / source_filename
    file_path.write_bytes(content)
    return f"{project_slug}/{run_id}/{source_filename}"


def get_attachment_path(relative_path: str) -> Path:
    """Get the full path to an attachment from its relative path."""
    return get_storage_path() / relative_path


def delete_run_attachments(project_slug: str, run_id: int) -> None:
    """Delete all attachments for a test run."""
    run_path = get_run_storage_path(project_slug, run_id)
    if run_path.exists():
        shutil.rmtree(run_path)


def delete_project_attachments(project_slug: str) -> None:
    """Delete all attachments for a project."""
    project_path = get_project_storage_path(project_slug)
    if project_path.exists():
        shutil.rmtree(project_path)
