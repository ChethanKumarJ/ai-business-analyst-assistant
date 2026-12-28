# AI Business Analyst Assistant

A production-style, full-stack application that helps Business Analysts turn raw
business inputs into structured deliverables: BRDs, user stories, functional
requirements, acceptance criteria, process documentation, and document Q&A.

> Status: under active development in seven working sessions (see CHANGELOG.md).
> This is a local, single-user application. Authentication and authorization are
> not implemented in this version - do not expose it publicly with real data.

## Stack

- Frontend: React 18.3, TypeScript 5.7, Vite 6, Tailwind CSS 3.4, Recharts 2.15
- Backend: Python 3.12, FastAPI 0.115, Pydantic 2.10, SQLAlchemy 2.0
- AI: OpenAI API (structured JSON output) with a deterministic demo mode
- Database: SQLite locally, PostgreSQL-compatible via DATABASE_URL
- Tests: Pytest, Vitest, React Testing Library
- Deployment: Docker, docker-compose, Render notes below

Full setup, features, and deployment instructions are completed in Day 7.
