from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import BusinessDocument, Project, Requirement, UserStory
from .documents import to_out

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])

@router.get("")
def dashboard(db: Session = Depends(get_db)):
    by_type = dict(db.query(BusinessDocument.doc_type, func.count(BusinessDocument.id))
                   .group_by(BusinessDocument.doc_type).all())
    recent_projects = db.query(Project).order_by(Project.created_at.desc()).limit(5).all()
    pending = (db.query(BusinessDocument)
               .filter(BusinessDocument.status == "pending_review")
               .order_by(BusinessDocument.created_at.desc()).limit(10).all())
    return {
        "total_documents": db.query(func.count(BusinessDocument.id)).scalar() or 0,
        "brds_created": by_type.get("brd", 0),
        "user_stories_generated": db.query(func.count(UserStory.id)).scalar() or 0,
        "functional_requirements_generated": db.query(func.count(Requirement.id)).scalar() or 0,
        "documents_by_type": [{"type": k, "count": v} for k, v in sorted(by_type.items())],
        "recent_projects": [{"id": p.id, "name": p.name, "is_sample": bool(p.is_sample),
                             "created_at": p.created_at.isoformat() if p.created_at else None}
                            for p in recent_projects],
        "pending_review": [to_out(d).model_dump(mode="json") for d in pending],
    }
