from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session
from ..config import get_settings
from ..database import get_db
from ..models import UploadedDocument
from ..schemas import AskRequest, AskResponse
from ..services import document_service

router = APIRouter(prefix="/api/uploads", tags=["uploads"])

def to_out(upload: UploadedDocument) -> dict:
    return {"id": upload.id, "project_id": upload.project_id, "filename": upload.filename,
            "file_type": upload.file_type, "size_bytes": upload.size_bytes,
            "character_count": len(upload.extracted_text or ""),
            "created_at": upload.created_at.isoformat() if upload.created_at else None}

@router.post("", status_code=201)
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    settings = get_settings()
    # Safe handling: only the basename is kept, content is parsed in memory,
    # and extracted text (not the raw file) is stored.
    filename = (file.filename or "upload").replace("\\", "/").split("/")[-1]
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in document_service.ALLOWED_TYPES:
        raise HTTPException(status_code=422, detail="Only PDF, DOCX, and TXT files are supported.")
    data = await file.read()
    max_bytes = settings.max_upload_mb * 1024 * 1024
    if len(data) > max_bytes:
        raise HTTPException(status_code=413, detail=f"File exceeds the {settings.max_upload_mb} MB limit.")
    if not data:
        raise HTTPException(status_code=422, detail="The uploaded file is empty.")
    try:
        text, file_type = document_service.extract_text(filename, data)
    except Exception:
        raise HTTPException(status_code=422, detail="Could not extract text from this file. Check that it is a valid PDF, DOCX, or TXT file.")
    if not text:
        raise HTTPException(status_code=422, detail="No extractable text was found in this file.")
    upload = UploadedDocument(filename=filename, file_type=file_type,
                              size_bytes=len(data), extracted_text=text)
    db.add(upload); db.commit(); db.refresh(upload)
    return to_out(upload)

@router.get("")
def list_uploads(db: Session = Depends(get_db)):
    return [to_out(u) for u in db.query(UploadedDocument)
            .order_by(UploadedDocument.created_at.desc()).all()]

@router.get("/{upload_id}")
def get_upload(upload_id: int, db: Session = Depends(get_db)):
    upload = db.get(UploadedDocument, upload_id)
    if not upload:
        raise HTTPException(status_code=404, detail="Uploaded document not found")
    result = to_out(upload)
    result["extracted_text_preview"] = (upload.extracted_text or "")[:2000]
    return result

@router.delete("/{upload_id}", status_code=204)
def delete_upload(upload_id: int, db: Session = Depends(get_db)):
    upload = db.get(UploadedDocument, upload_id)
    if not upload:
        raise HTTPException(status_code=404, detail="Uploaded document not found")
    db.delete(upload); db.commit()

@router.post("/{upload_id}/ask", response_model=AskResponse)
def ask(upload_id: int, payload: AskRequest, db: Session = Depends(get_db)):
    upload = db.get(UploadedDocument, upload_id)
    if not upload:
        raise HTTPException(status_code=404, detail="Uploaded document not found")
    try:
        return document_service.answer_question(upload.extracted_text or "", payload.question)
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
