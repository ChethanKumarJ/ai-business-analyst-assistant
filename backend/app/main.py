import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import get_settings
from .database import Base, SessionLocal, engine
from .models import Project
from .routers import dashboard, documents, export, generate, projects, uploads

logging.basicConfig(level=logging.INFO)
settings = get_settings()

@asynccontextmanager
async def lifespan(_app):
    startup_seed()
    yield

app = FastAPI(title="AI Business Analyst Assistant", version="1.0.0", lifespan=lifespan,
              description="Local, single-user BA deliverables generator. No authentication in this version.")
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins,
                   allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(projects.router)
app.include_router(documents.router)
app.include_router(dashboard.router)
app.include_router(generate.router)
app.include_router(uploads.router)
app.include_router(export.router)

@app.get("/api/health")
def health():
    return {"status": "ok", "demo_mode": settings.demo_mode,
            "model": "demo-generator" if settings.demo_mode else settings.openai_model}

def startup_seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(Project).count() == 0:
            from .schemas import GenerationInput
            from .routers.generate import _persist
            sample = GenerationInput(
                project_name="Sample: Customer Onboarding Improvement",
                business_problem="New customers abandon onboarding because identity verification is manual and slow.",
                project_description="Digitize customer onboarding with guided verification and status tracking. (Sample project, safe to delete.)",
                objectives="Reduce onboarding time\nIncrease completion rate\nImprove auditability",
                stakeholders="Product Owner, Operations Lead, Compliance Officer",
                challenges="Manual document checks\nNo status visibility for customers",
                expected_outcomes="Onboarding completed in one session\nFewer support tickets")
            doc = _persist(db, "brd", sample)
            project = db.get(Project, doc.project_id)
            if project:
                project.is_sample = True
                db.commit()
    finally:
        db.close()
