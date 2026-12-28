# Testing

## Backend (Pytest)

```
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pytest tests -q
```

Coverage areas:

- API endpoints: health, projects CRUD, documents CRUD, dashboard counts.
- Generation services: all five generators in deterministic demo mode,
  structure assertions (BRD sections, story format, Given/When/Then, Mermaid).
- Input validation: empty generation input, invalid status, short names.
- File upload: TXT, DOCX, and PDF extraction; bad type and empty file rejected.
- Document Q&A: grounded answers with excerpts; missing information flagged.
- Export: DOCX, PDF, Markdown, JSON content and download headers; bad format 422.
- AI service: OpenAI calls are mocked (success and failure paths, retry
  behavior, clear error). No test needs a real API key or network.
- Database operations run against a temporary SQLite database per session.

## Frontend (Vitest + React Testing Library)

```
cd frontend
npm install
npm test
npm run build
```

Coverage areas:

- Dashboard stat cards render real totals.
- Story card renders description, business value, and estimate labelling.
- Generator form submits to the API (fetch mocked) and shows the generated
  document, demo badge, and download buttons.
- Backend errors are surfaced to the user.

## Manual verification checklist

1. Start backend and frontend; dashboard shows the labelled sample project.
2. Generate one document of each type; edit and save; change review status.
3. Upload a TXT policy and ask a covered and an uncovered question.
4. Download all four export formats and open each file.
