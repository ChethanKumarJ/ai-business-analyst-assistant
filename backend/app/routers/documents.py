import json
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import BusinessDocument
from ..schemas import DocumentOut, DocumentUpdate

router = APIRouter(prefix="/api/documents", tags=["documents"])

def to_out(doc: BusinessDocument) -> DocumentOut:
    try:
        content = json.loads(doc.content_json or "{}")
    except json.JSONDecodeError:
        content = {}
    return DocumentOut(id=doc.id, project_id=doc.project_id, doc_type=doc.doc_type,
        title=doc.title, content=content, content_markdown=doc.content_markdown or "",
        status=doc.status, demo_mode=bool(doc.demo_mode),
        created_at=doc.created_at, updated_at=doc.updated_at)

@router.get("", response_model=list[DocumentOut])
def list_documents(doc_type: str | None = Query(default=None), db: Session = Depends(get_db)):
    q = db.query(BusinessDocument)
    if doc_type:
        q = q.filter(BusinessDocument.doc_type == doc_type)
    return [to_out(d) for d in q.order_by(BusinessDocument.created_at.desc()).all()]

@router.get("/{document_id}", response_model=DocumentOut)
def get_document(document_id: int, db: Session = Depends(get_db)):
    doc = db.get(BusinessDocument, document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return to_out(doc)

@router.put("/{document_id}", response_model=DocumentOut)
def update_document(document_id: int, payload: DocumentUpdate, db: Session = Depends(get_db)):
    doc = db.get(BusinessDocument, document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    if payload.title is not None:
        doc.title = payload.title
    if payload.status is not None:
        doc.status = payload.status
    if payload.content is not None:
        doc.content_json = json.dumps(payload.content)
    if payload.content_markdown is not None:
        doc.content_markdown = payload.content_markdown
    db.commit(); db.refresh(doc)
    return to_out(doc)

@router.delete("/{document_id}", status_code=204)
def delete_document(document_id: int, db: Session = Depends(get_db)):
    doc = db.get(BusinessDocument, document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    db.delete(doc); db.commit()
