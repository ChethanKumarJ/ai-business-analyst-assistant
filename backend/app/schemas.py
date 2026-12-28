from datetime import datetime
from typing import Any, List, Optional
from pydantic import BaseModel, Field, field_validator

class ProjectCreate(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    description: str = Field(default="", max_length=5000)

class ProjectOut(BaseModel):
    id: int
    name: str
    description: str = ""
    is_sample: bool = False
    created_at: Optional[datetime] = None
    class Config:
        from_attributes = True

class DocumentOut(BaseModel):
    id: int
    project_id: Optional[int] = None
    doc_type: str
    title: str
    content: dict = {}
    content_markdown: str = ""
    status: str = "pending_review"
    demo_mode: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

class DocumentUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=2, max_length=255)
    status: Optional[str] = None
    content: Optional[dict] = None
    content_markdown: Optional[str] = Field(default=None, max_length=200000)
    @field_validator("status")
    @classmethod
    def check_status(cls, v):
        if v is not None and v not in ("draft", "pending_review", "approved"):
            raise ValueError("status must be draft, pending_review, or approved")
        return v

class GenerationInput(BaseModel):
    project_id: Optional[int] = None
    project_name: str = Field(default="Untitled Project", min_length=2, max_length=255)
    business_problem: str = Field(default="", max_length=10000)
    project_description: str = Field(default="", max_length=10000)
    objectives: str = Field(default="", max_length=10000)
    stakeholders: str = Field(default="", max_length=5000)
    challenges: str = Field(default="", max_length=10000)
    expected_outcomes: str = Field(default="", max_length=10000)
    feature: str = Field(default="", max_length=10000)
    current_process: str = Field(default="", max_length=10000)
    future_process: str = Field(default="", max_length=10000)

    @field_validator("business_problem", "project_description", "feature", "current_process")
    @classmethod
    def strip_text(cls, v):
        return v.strip()

class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)

class AskResponse(BaseModel):
    answer: str
    excerpts: List[str] = []
    missing_information: List[str] = []
    demo_mode: bool = True
    grounded: bool = True
