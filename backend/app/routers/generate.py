import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import (AcceptanceCriteria, BusinessDocument, GenerationHistory,
                      Project, Requirement, UserStory)
from ..schemas import DocumentOut, GenerationInput
from ..services import ai_service
from ..services.render import content_to_markdown
from .documents import to_out

router = APIRouter(prefix="/api/generate", tags=["generate"])

def _persist(db: Session, doc_type: str, inp: GenerationInput) -> DocumentOut:
    data = inp.model_dump()
    try:
        content, demo_mode, model = ai_service.generate(doc_type, data)
    except ai_service.AIServiceError as exc:
        db.add(GenerationHistory(doc_type=doc_type, demo_mode=False, status="error",
                                 prompt_summary=(inp.business_problem or inp.feature)[:500]))
        db.commit()
        raise HTTPException(status_code=502, detail=str(exc))
    project = db.get(Project, inp.project_id) if inp.project_id else None
    if project is None:
        project = Project(name=inp.project_name,
                          description=inp.project_description or inp.business_problem)
        db.add(project); db.flush()
    doc = BusinessDocument(
        project_id=project.id, doc_type=doc_type,
        title=content.get("title", f"{doc_type} - {inp.project_name}"),
        content_json=json.dumps(content),
        content_markdown=content_to_markdown(content),
        status="pending_review", demo_mode=demo_mode)
    db.add(doc); db.flush()
    for req in content.get("functional_requirements", []) + content.get("requirements", []):
        if isinstance(req, dict):
            db.add(Requirement(
                document_id=doc.id, requirement_id=str(req.get("id", "FR-000")),
                title=str(req.get("title", "Requirement")),
                description=str(req.get("description", "")),
                justification=str(req.get("business_justification", "")),
                source_stakeholder=str(req.get("source_stakeholder", "")),
                priority=str(req.get("priority", "Medium")),
                dependencies=", ".join(map(str, req.get("dependencies", []))),
                acceptance_criteria="\n".join(map(str, req.get("acceptance_criteria", [])))))
    for story in content.get("stories", []):
        if isinstance(story, dict):
            db.add(UserStory(
                document_id=doc.id, story_id=str(story.get("id", "US-000")),
                role=str(story.get("role", "user")),
                description=str(story.get("description", "")),
                business_value=str(story.get("business_value", "")),
                priority=str(story.get("priority", "Medium")),
                acceptance_criteria="\n".join(map(str, story.get("acceptance_criteria", []))),
                dependencies=", ".join(map(str, story.get("dependencies", []))),
                story_points=int(story.get("story_points", 3) or 3)))
    for crit in content.get("criteria", []):
        if isinstance(crit, dict):
            db.add(AcceptanceCriteria(
                document_id=doc.id, criteria_id=str(crit.get("id", "AC-000")),
                title=str(crit.get("title", "")),
                given_text=str(crit.get("given", "")),
                when_text=str(crit.get("when", "")),
                then_text=str(crit.get("then", ""))))
    db.add(GenerationHistory(document_id=doc.id, doc_type=doc_type, demo_mode=demo_mode,
                             model=model, status="success",
                             prompt_summary=(inp.business_problem or inp.feature or inp.project_name)[:500]))
    db.commit(); db.refresh(doc)
    return to_out(doc)

@router.post("/brd", response_model=DocumentOut, status_code=201)
def generate_brd(inp: GenerationInput, db: Session = Depends(get_db)):
    if not inp.business_problem and not inp.project_description:
        raise HTTPException(status_code=422, detail="Provide a business problem or project description.")
    return _persist(db, "brd", inp)

@router.post("/functional-requirements", response_model=DocumentOut, status_code=201)
def generate_functional(inp: GenerationInput, db: Session = Depends(get_db)):
    if not (inp.business_problem or inp.objectives or inp.project_description):
        raise HTTPException(status_code=422, detail="Provide a business problem, objectives, or project description.")
    return _persist(db, "functional_requirements", inp)


@router.post("/user-stories", response_model=DocumentOut, status_code=201)
def generate_stories(inp: GenerationInput, db: Session = Depends(get_db)):
    if not (inp.business_problem or inp.objectives or inp.feature or inp.project_description):
        raise HTTPException(status_code=422, detail="Provide a business problem, objectives, or feature.")
    return _persist(db, "user_stories", inp)

@router.post("/acceptance-criteria", response_model=DocumentOut, status_code=201)
def generate_criteria(inp: GenerationInput, db: Session = Depends(get_db)):
    if not (inp.feature or inp.business_problem):
        raise HTTPException(status_code=422, detail="Describe the feature or user story to test.")
    return _persist(db, "acceptance_criteria", inp)

@router.post("/process-docs", response_model=DocumentOut, status_code=201)
def generate_process(inp: GenerationInput, db: Session = Depends(get_db)):
    if not (inp.current_process or inp.business_problem or inp.project_description):
        raise HTTPException(status_code=422, detail="Describe the current process or the business problem.")
    return _persist(db, "process_docs", inp)
