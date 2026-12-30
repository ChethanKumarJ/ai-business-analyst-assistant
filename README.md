# AI Business Analyst Assistant

A production-style, full-stack application that helps Business Analysts turn
raw business inputs into structured, review-ready deliverables: Business
Requirement Documents, user stories, functional requirements, acceptance
criteria, process documentation, and source-grounded document Q&A.

Built by [ChethanKumarJ](https://github.com/ChethanKumarJ) as a portfolio
project demonstrating full-stack development, AI integration with structured
outputs, and business analysis domain expertise.

> **Scope note:** this version is a local, single-user application.
> Authentication and authorization are not implemented - do not expose it
> publicly with real or sensitive data.

## Features (8 modules)

1. **BRD Generator** - business problem, description, objectives,
   stakeholders, challenges, and outcomes become a BRD with scope, objectives,
   functional and non-functional requirements, business rules, assumptions,
   constraints, dependencies, risks, and open questions.
2. **User Story Generator** - As a / I want / so that stories with ID, role,
   business value, priority, acceptance criteria, dependencies, and story
   points clearly marked as estimates. Editable, with regeneration.
3. **Functional Requirements** - ID, title, description, justification,
   source stakeholder, priority, dependencies, acceptance criteria.
4. **Acceptance Criteria** - Given/When/Then format, editable and exportable.
5. **Process Documentation** - AS-IS, TO-BE, workflow, gap analysis,
   improvement recommendations, and a Mermaid flowchart definition with a
   step visual and copy button.
6. **Document Upload and Q&A** - PDF, DOCX, TXT (10 MB limit). Questions are
   answered from the document with cited excerpts; missing information is
   flagged, never invented.
7. **Dashboard** - total documents, BRDs, user stories, functional
   requirements, Recharts bar and pie charts, recent projects, pending
   review items.
8. **Export and Document Management** - DOCX, PDF, Markdown, JSON downloads;
   save, retrieve, edit (Markdown and review status), and delete documents.

## AI design

- The OpenAI API key lives only in backend environment variables and is never
  exposed to the frontend.
- With a key, the backend requests structured JSON output, validates it,
  retries transient failures with backoff, and returns a clear 502 error if
  the provider is unavailable.
- **Demo mode:** with no key (or `DEMO_MODE=true`) a deterministic,
  rule-based generator derives structured content from your input, and
  document Q&A uses extractive retrieval with cited excerpts. Demo output is
  labelled in API responses and with a banner in the UI. The app is fully
  usable for evaluation without any API key.
- Every document separates **user-provided facts** from **suggestions**,
  **assumptions**, and **open questions**. Stakeholder approvals are never
  invented; new documents start as `pending_review`.

## Tech stack and versions

| Layer | Technology |
|---|---|
| Frontend | React 18.3, TypeScript 5.7, Vite 6.0, Tailwind CSS 3.4, Recharts 2.15 |
| Backend | Python 3.12, FastAPI 0.115, Pydantic 2.10, SQLAlchemy 2.0, Alembic 1.14 |
| AI | OpenAI API 1.58 (`gpt-4o-mini` default, `OPENAI_MODEL` to change), structured JSON |
| Documents | pypdf 5.1, python-docx 1.1, reportlab 4.2 |
| Database | SQLite locally, PostgreSQL-compatible via `DATABASE_URL` |
| Tests | Pytest 8.3, Vitest 3.0, React Testing Library 16 |
| Deployment | Docker, docker-compose, Render (notes below) |

Exact pins: `backend/requirements.txt` and `frontend/package.json`.

## Quick start (local)

Backend (terminal 1):

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
DEMO_MODE=true uvicorn app.main:app --reload --port 8000
```

Frontend (terminal 2):

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. The API is at http://localhost:8000 with
interactive docs at http://localhost:8000/docs. A clearly labelled sample
project is seeded on first run so the dashboard is not empty.

### Using the OpenAI API

```bash
cp .env.example .env   # then set OPENAI_API_KEY and DEMO_MODE=false
cd backend
OPENAI_API_KEY=sk-your-key DEMO_MODE=false uvicorn app.main:app --port 8000
```

Environment variables: `OPENAI_API_KEY`, `OPENAI_MODEL` (default
`gpt-4o-mini`), `DEMO_MODE`, `DATABASE_URL`, `CORS_ORIGINS`, `MAX_UPLOAD_MB`.
Frontend: `VITE_API_URL` (default `http://localhost:8000`).

## Docker

```bash
docker compose up --build
```

Frontend at http://localhost:5173, backend at http://localhost:8000. Demo mode
is on by default; set `OPENAI_API_KEY` and `DEMO_MODE=false` in your shell or
a root `.env` file to use the OpenAI API.

## Deployment (Render)

1. Create a **Web Service** from `backend/` with the provided Dockerfile.
   Set `DEMO_MODE=false`, `OPENAI_API_KEY`, `CORS_ORIGINS` (your frontend
   URL), and `DATABASE_URL` from a Render PostgreSQL instance.
2. Create a **Static Site** (or Web Service with `frontend/Dockerfile`) for
   the frontend. Build command `npm ci && npm run build`, publish directory
   `dist`, and set `VITE_API_URL` to the backend URL at build time.
3. Run `alembic upgrade head` against the production database, or rely on
   startup table creation for a first deploy.
4. Add authentication before any public or multi-user deployment - this
   version has none (see scope note).

## Tests

```bash
cd backend && python -m pytest tests -q     # API, generation, upload, export, mocked OpenAI
cd frontend && npm test && npm run build    # component tests + production build
```

See `docs/testing.md` for coverage details.

## Screenshots

Screenshots are not included yet - run the app locally (Quick start above) to
see the dashboard, generators, and document library. The sample project makes
the first screen meaningful immediately.

## Documentation

- `docs/architecture.md` - architecture and Mermaid diagram, folder structure
- `docs/database-design.md` - schema and relationships
- `docs/api-documentation.md` - every endpoint
- `docs/business-use-cases.md` - who this is for and honesty guardrails
- `docs/testing.md` - test strategy and manual checklist
- `docs/development-log.md` - problems faced, root causes, solutions, and verification
- `CHANGELOG.md` - the seven working sessions, Day 1 to Day 7

## Security notes

Input validation with Pydantic, file type and size validation, in-memory file
parsing (only extracted text is stored), CORS restricted by environment
variable, secrets only in backend env vars, no sensitive data in logs, safe
error messages. No authentication in this version - local, single-user use.

## License

MIT - see `LICENSE`.
