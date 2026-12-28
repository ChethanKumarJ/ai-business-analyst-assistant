from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from .database import Base

def utcnow():
    return datetime.now(timezone.utc)

class Project(Base):
    __tablename__ = "projects"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, default="")
    is_sample = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)
    documents = relationship("BusinessDocument", back_populates="project", cascade="all, delete-orphan")
    uploads = relationship("UploadedDocument", back_populates="project", cascade="all, delete-orphan")

class BusinessDocument(Base):
    __tablename__ = "business_documents"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=True, index=True)
    doc_type = Column(String(64), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    content_json = Column(Text, default="{}")
    content_markdown = Column(Text, default="")
    status = Column(String(32), default="pending_review", index=True)
    demo_mode = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)
    project = relationship("Project", back_populates="documents")
    requirements = relationship("Requirement", back_populates="document", cascade="all, delete-orphan")
    user_stories = relationship("UserStory", back_populates="document", cascade="all, delete-orphan")
    acceptance_criteria = relationship("AcceptanceCriteria", back_populates="document", cascade="all, delete-orphan")

class Requirement(Base):
    __tablename__ = "requirements"
    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("business_documents.id"), index=True)
    requirement_id = Column(String(32), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, default="")
    justification = Column(Text, default="")
    source_stakeholder = Column(String(255), default="")
    priority = Column(String(32), default="Medium")
    dependencies = Column(Text, default="")
    acceptance_criteria = Column(Text, default="")
    document = relationship("BusinessDocument", back_populates="requirements")

class UserStory(Base):
    __tablename__ = "user_stories"
    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("business_documents.id"), index=True)
    story_id = Column(String(32), nullable=False)
    role = Column(String(255), nullable=False)
    description = Column(Text, default="")
    business_value = Column(Text, default="")
    priority = Column(String(32), default="Medium")
    acceptance_criteria = Column(Text, default="")
    dependencies = Column(Text, default="")
    story_points = Column(Integer, default=3)
    document = relationship("BusinessDocument", back_populates="user_stories")

class AcceptanceCriteria(Base):
    __tablename__ = "acceptance_criteria"
    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("business_documents.id"), index=True)
    criteria_id = Column(String(32), nullable=False)
    title = Column(String(255), default="")
    given_text = Column(Text, default="")
    when_text = Column(Text, default="")
    then_text = Column(Text, default="")
    document = relationship("BusinessDocument", back_populates="acceptance_criteria")

class UploadedDocument(Base):
    __tablename__ = "uploaded_documents"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=True, index=True)
    filename = Column(String(255), nullable=False)
    file_type = Column(String(16), nullable=False)
    size_bytes = Column(Integer, default=0)
    extracted_text = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)
    project = relationship("Project", back_populates="uploads")

class GenerationHistory(Base):
    __tablename__ = "generation_history"
    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("business_documents.id"), nullable=True)
    doc_type = Column(String(64), nullable=False)
    demo_mode = Column(Boolean, default=True)
    model = Column(String(128), default="demo-generator")
    status = Column(String(32), default="success")
    prompt_summary = Column(String(500), default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)
