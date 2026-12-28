# Architecture

## Overview

The AI Business Analyst Assistant is a two-tier web application. A React
single-page frontend talks to a FastAPI backend over REST/JSON. The backend
owns all AI calls (the OpenAI API key never reaches the browser), document
parsing, exports, and persistence through SQLAlchemy.

```mermaid
flowchart LR
    User[Business Analyst] --> FE[React + TypeScript + Vite frontend]
    FE -->|REST / JSON| API[FastAPI backend]
    API --> SVC[AI service layer]
    SVC -->|OPENAI_API_KEY set| OAI[OpenAI API - structured JSON]
    SVC -->|no key or DEMO_MODE| DEMO[Deterministic demo generator]
    API --> DB[(SQLite local / PostgreSQL via DATABASE_URL)]
    API --> FILES[Upload parsing: PDF / DOCX / TXT]
    API --> EXPORT[Export: DOCX / PDF / Markdown / JSON]
```

## Key design decisions

- AI service layer: one reusable service validates structured output with
  Pydantic, retries transient failures with backoff, and times out cleanly.
- Demo mode: with no API key (or DEMO_MODE=true) a deterministic, rule-based
  generator derives structured content from the user input. Responses and the
  UI are clearly labelled as demo mode. Nothing is presented as AI output.
- Facts vs suggestions: every generated document separates user-provided
  facts, AI/demo suggestions, assumptions, and open questions. Stakeholder
  approvals are never invented.
- Persistence: generated documents are stored as structured JSON plus rendered
  Markdown, with normalized child tables for requirements, user stories, and
  acceptance criteria so the dashboard can report real counts.
- Security: input validation with Pydantic, file type and size validation,
  CORS restricted by environment variable, secrets only in backend env vars,
  no sensitive data in logs. No authentication in this version - local,
  single-user use only.

## Folder structure

```
ai-business-analyst-assistant/
  backend/
    app/
      main.py            FastAPI app, CORS, health, seed
      config.py          Environment settings
      database.py        SQLAlchemy engine and session
      models.py          ORM models
      schemas.py         Pydantic request/response schemas
      routers/           projects, documents, generate, uploads, dashboard, export
      services/          ai_service, demo_generator, document_service, export_service
    migrations/          Alembic migrations
    tests/               Pytest suite
    requirements.txt
    Dockerfile
  frontend/
    src/
      App.tsx            Shell, sidebar navigation, view routing
      api.ts             Typed API client
      components/        Sidebar, stat cards, document preview, story card
      pages/             Dashboard, generators, document Q&A, library
      __tests__/         Vitest + React Testing Library
    package.json
    Dockerfile
  docs/                  Architecture, database, API, use cases, testing
  docker-compose.yml
```

## Requirements summary

Eight modules: BRD generator, user story generator, functional requirements,
acceptance criteria (Given/When/Then), process documentation with Mermaid
flowcharts, document upload and source-grounded Q&A, dashboard, and export
plus document management (DOCX, PDF, Markdown, JSON).
