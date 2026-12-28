# Changelog

## Day 1 - Business analysis, requirements, architecture, project setup
- Defined the eight modules, requirements, and architecture.
- Chose stable dependency versions and created the repository skeleton,
  license, gitignore, env example, and architecture documentation.

## Day 2 - Backend, database, API structure
- FastAPI project structure with routers for projects, documents, dashboard.
- SQLAlchemy models: Projects, BusinessDocuments, Requirements, UserStories,
  AcceptanceCriteria, UploadedDocuments, GenerationHistory, with relationships.
- Pydantic schemas with input validation, Alembic initial migration.

## Day 3 - AI integration, BRD and functional requirements generation
- Reusable AI service layer: OpenAI structured JSON output, Pydantic-side
  validation, retry with backoff, timeout, clear provider errors.
- Deterministic demo mode when no API key is set, clearly labelled, separating
  user-provided facts, suggestions, assumptions, and open questions.
- BRD and functional requirements generation endpoints with persistence,
  Markdown rendering, generation history, health endpoint, and sample seed.
