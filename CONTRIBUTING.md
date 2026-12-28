# Contributing

Thanks for your interest in the AI Business Analyst Assistant.

## Development setup

1. Backend: `cd backend && python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt && DEMO_MODE=true uvicorn app.main:app --reload --port 8000`
2. Frontend: `cd frontend && npm install && npm run dev` (http://localhost:5173)

## Before opening a pull request

- Backend tests pass: `cd backend && python -m pytest tests -q`
- Frontend tests and build pass: `cd frontend && npm test && npm run build`
- New generation logic keeps demo mode deterministic and clearly labelled.
- Generated content separates user-provided facts, suggestions, assumptions,
  and open questions. Never invent stakeholder approvals.
- No API keys or secrets in code, tests, or frontend bundles. Backend
  environment variables only.
- Plain hyphens only in documentation and UI text (no em or en dashes).

## Reporting issues

Include the module, steps to reproduce, expected and actual behavior, and
whether demo mode or the OpenAI API was active. Never paste a real API key.
