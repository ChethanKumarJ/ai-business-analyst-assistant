# Database Design

SQLAlchemy 2.0 models in `backend/app/models.py`. SQLite is the local
default; set `DATABASE_URL` to a PostgreSQL URL for deployment - no code
changes are needed. Alembic migrations live in `backend/migrations/`
(`alembic upgrade head`); for local development the app also creates tables
on startup.

```mermaid
erDiagram
    PROJECTS ||--o{ BUSINESS_DOCUMENTS : contains
    PROJECTS ||--o{ UPLOADED_DOCUMENTS : contains
    BUSINESS_DOCUMENTS ||--o{ REQUIREMENTS : has
    BUSINESS_DOCUMENTS ||--o{ USER_STORIES : has
    BUSINESS_DOCUMENTS ||--o{ ACCEPTANCE_CRITERIA : has
    BUSINESS_DOCUMENTS ||--o{ GENERATION_HISTORY : logged_in
```

| Table | Purpose | Key fields |
|---|---|---|
| projects | A BA initiative | name, description, is_sample |
| business_documents | Every generated deliverable | project_id, doc_type, title, content_json, content_markdown, status (draft / pending_review / approved), demo_mode |
| requirements | Normalized functional requirements for dashboard counts | document_id, requirement_id (FR-001), title, description, justification, source_stakeholder, priority, dependencies, acceptance_criteria |
| user_stories | Normalized user stories | document_id, story_id (US-001), role, description, business_value, priority, acceptance_criteria, dependencies, story_points |
| acceptance_criteria | Normalized Given/When/Then criteria | document_id, criteria_id (AC-001), title, given_text, when_text, then_text |
| uploaded_documents | Uploaded source documents | project_id, filename, file_type, size_bytes, extracted_text |
| generation_history | Audit of generation runs | document_id, doc_type, demo_mode, model, status, prompt_summary |

Design notes:

- Documents store both structured JSON (source of truth for editing and
  export) and rendered Markdown (preview and text export).
- Child tables are written at generation time so dashboard totals are real
  counts, not estimates.
- Deleting a project or document cascades to its children.
- Uploaded files are parsed in memory; only extracted text is stored.
