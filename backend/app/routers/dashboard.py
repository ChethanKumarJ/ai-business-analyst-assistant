from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import BusinessDocument, GenerationHistory, Project, Requirement, UserStory
from .documents import to_out

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("")
def dashboard(db: Session = Depends(get_db)):
    by_type = dict(db.query(BusinessDocument.doc_type, func.count(BusinessDocument.id))
                   .group_by(BusinessDocument.doc_type).all())
    by_status = dict(db.query(BusinessDocument.status, func.count(BusinessDocument.id))
                     .group_by(BusinessDocument.status).all())
    recent_projects = db.query(Project).order_by(Project.created_at.desc()).limit(5).all()
    pending = (db.query(BusinessDocument)
               .filter(BusinessDocument.status == "pending_review")
               .order_by(BusinessDocument.created_at.desc()).limit(10).all())

    # Generation activity for the last 14 days, zero-filled, oldest first.
    today = datetime.now(timezone.utc).date()
    days = [today - timedelta(days=offset) for offset in range(13, -1, -1)]
    counts = {day: 0 for day in days}
    since = datetime.combine(days[0], datetime.min.time(), tzinfo=timezone.utc)
    rows = (db.query(GenerationHistory.created_at)
            .filter(GenerationHistory.created_at >= since,
                    GenerationHistory.status == "success").all())
    for (created_at,) in rows:
        if created_at is None:
            continue
        day = created_at.date() if created_at.tzinfo else created_at.date()
        if day in counts:
            counts[day] += 1
    generation_activity = [
        {"date": day.isoformat(), "label": day.strftime("%d %b"), "count": counts[day]}
        for day in days
    ]

    return {
        "total_documents": db.query(func.count(BusinessDocument.id)).scalar() or 0,
        "brds_created": by_type.get("brd", 0),
        "user_stories_generated": db.query(func.count(UserStory.id)).scalar() or 0,
        "functional_requirements_generated": db.query(func.count(Requirement.id)).scalar() or 0,
        "documents_by_type": [{"type": k, "count": v} for k, v in sorted(by_type.items())],
        "documents_by_status": [{"status": k, "count": v} for k, v in sorted(by_status.items())],
        "generation_activity": generation_activity,
        "recent_projects": [{"id": p.id, "name": p.name, "is_sample": bool(p.is_sample),
                             "created_at": p.created_at.isoformat() if p.created_at else None}
                            for p in recent_projects],
        "pending_review": [to_out(d).model_dump(mode="json") for d in pending],
    }
