from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from ..deps import get_db
from ...models import Attachment
from ...utils.storage import get_attachment_path

router = APIRouter()


@router.get("/{attachment_id}")
def get_attachment(attachment_id: int, db: Session = Depends(get_db)):
    """Download an attachment by ID."""
    attachment = db.query(Attachment).filter(Attachment.id == attachment_id).first()

    if not attachment:
        raise HTTPException(status_code=404, detail="Attachment not found")

    if not attachment.file_path:
        raise HTTPException(status_code=404, detail="Attachment file not found")

    file_path = get_attachment_path(attachment.file_path)

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Attachment file not found on disk")

    return FileResponse(
        path=str(file_path),
        filename=attachment.name or attachment.source,
        media_type=attachment.content_type or "application/octet-stream",
    )
