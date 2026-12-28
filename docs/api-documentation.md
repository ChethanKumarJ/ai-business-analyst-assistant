# API Documentation

Base URL (local): `http://localhost:8000`. Interactive OpenAPI docs are at
`/docs` when the backend is running. All responses are JSON unless noted.
This version is local and single-user: there is no authentication.

## Health

- `GET /api/health` - status, demo_mode flag, active model name.

## Generation

All generation endpoints accept the same input shape (unused fields may be
omitted): `project_id`, `project_name`, `business_problem`,
`project_description`, `objectives`, `stakeholders`, `challenges`,
`expected_outcomes`, `feature`, `current_process`, `future_process`.
They create or reuse a project, persist the document, and return it with
`content` (structured JSON), `content_markdown`, `status`, and `demo_mode`.

- `POST /api/generate/brd` - Business Requirement Document.
- `POST /api/generate/user-stories` - Agile user stories (points are estimates).
- `POST /api/generate/functional-requirements` - structured FR list.
- `POST /api/generate/acceptance-criteria` - Given/When/Then criteria.
- `POST /api/generate/process-docs` - AS-IS, TO-BE, gap analysis, Mermaid.

Validation failures return 422 with a clear `detail`. AI provider failures
return 502 with guidance (check key/network or enable demo mode).

## Projects and documents

- `GET /api/projects`, `POST /api/projects`, `GET /api/projects/{id}`, `DELETE /api/projects/{id}`
- `GET /api/documents?doc_type=brd`, `GET /api/documents/{id}`
- `PUT /api/documents/{id}` - edit title, status, content, or Markdown.
- `DELETE /api/documents/{id}`

## Dashboard

- `GET /api/dashboard` - totals (documents, BRDs, user stories, functional
  requirements), documents by type, recent projects, pending review items.

## Uploads and Q&A

- `POST /api/uploads` (multipart `file`) - PDF, DOCX, or TXT, max 10 MB
  (configurable with MAX_UPLOAD_MB). Returns metadata and character count.
- `GET /api/uploads`, `GET /api/uploads/{id}`, `DELETE /api/uploads/{id}`
- `POST /api/uploads/{id}/ask` with `{"question": "..."}` - source-grounded
  answer with cited `excerpts`, `missing_information`, `demo_mode`, `grounded`.

## Export

- `GET /api/documents/{id}/export?format=docx|pdf|markdown|json` - file
  download with a title-based filename.
