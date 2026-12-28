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

## Day 4 - User stories, acceptance criteria, process documentation
- User story generator with roles, business value, priority, acceptance
  criteria, dependencies, and story points clearly marked as estimates.
- Acceptance criteria generator in Given/When/Then format.
- Process documentation: AS-IS, TO-BE, workflow, gap analysis,
  recommendations, and a Mermaid flowchart definition.

## Day 5 - React frontend and dashboard
- Enterprise SaaS interface: sidebar navigation for all eight modules,
  dashboard stat cards with Recharts bar and pie charts, recent projects,
  and pending review items.
- Generation workspace forms, document preview with editable Markdown and
  review status, editable story cards, regeneration, download buttons,
  documents library, loading and error states, responsive layout.
- Demo mode banner driven by the backend health endpoint.

## Day 6 - Document upload, export functionality, testing
- PDF, DOCX, and TXT upload with type and 10 MB size validation, in-memory
  parsing, and stored extracted text.
- Source-grounded document Q&A: extractive retrieval with cited excerpts in
  demo mode, excerpt-grounded OpenAI answers with a key, missing information
  flagged instead of invented.
- Export to DOCX, PDF, Markdown, and JSON.
- Test suites: Pytest for API, generation, validation, upload, database CRUD,
  export, and mocked OpenAI; Vitest and React Testing Library for the frontend.

## Day 7 - Bug fixes, documentation, deployment, final review
- Dockerfiles for backend and frontend, docker-compose with persistent volume.
- Full README (features, AI design, versions, quick start, Docker, Render
  deployment, security notes), CONTRIBUTING, and docs for database design,
  API, business use cases, and testing.
- Final verification: backend and frontend test suites, production build,
  live end-to-end run of both servers, export and upload checks.
- Screenshots: headless browser capture was not available in the build
  environment, so no screenshots are included rather than placeholders.
