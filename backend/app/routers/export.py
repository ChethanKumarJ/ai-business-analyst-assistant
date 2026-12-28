from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import BusinessDocument
from ..services.export_service import export_document

router = APIRouter(prefix="/api/documents", tags=["export"])

@router.get("/{document_id}/export")
def export(document_id: int, format: str = Query(default="markdown"),
           db: Session = Depends(get_db)):
    doc = db.get(BusinessDocument, document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    try:
        data, media_type, filename = export_document(doc, format.lower())
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    return Response(content=data, media_type=media_type,
                    headers={"Content-Disposition": f'attachment; filename="{filename}"'})
