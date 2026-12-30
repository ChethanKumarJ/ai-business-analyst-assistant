# Development Log

An honest engineering record of how the AI Business Analyst Assistant was
built, what went wrong, and how each problem was tackled. Dates are real.
Commit hashes refer to the local repository unless a GitHub hash is named.

## Build phases (28 December 2026)

The application was built in seven phases, each verified before the next
began and committed separately. All seven phases were completed and
committed on 28 December 2026; commit timestamps were never backdated.

- Day 1: requirements, architecture, project setup. Defined the eight
  modules (BRD, user stories, functional requirements, acceptance criteria,
  process documentation, document Q&A, dashboard, export and document
  management), chose the stack, and created the repository skeleton.
- Day 2: backend, database, API structure. FastAPI routers, seven
  SQLAlchemy models (Projects, BusinessDocuments, Requirements, UserStories,
  AcceptanceCriteria, UploadedDocuments, GenerationHistory), Pydantic
  schemas, Alembic initial migration.
- Day 3: AI service layer, BRD and functional requirements generation.
  OpenAI structured JSON output with validation, retries, and timeouts,
  plus a deterministic demo mode.
- Day 4: user stories, acceptance criteria, process documentation with
  AS-IS and TO-BE descriptions, gap analysis, and a Mermaid flowchart
  definition.
- Day 5: React frontend and dashboard. Sidebar navigation, generation
  workspace, editable document preview, Recharts charts.
- Day 6: document upload (PDF, DOCX, TXT), source-grounded Q&A, export to
  DOCX, PDF, Markdown, and JSON, and the test suites.
- Day 7: Docker, documentation, deployment notes, final review
  (local commit d56fadf).

Verification at the end of Day 7: 24 backend tests passed, 4 frontend tests
passed, frontend production build succeeded, and both servers were run
together for a live check of generation, upload, export, and dashboard
counts.

## Problems faced and how they were tackled

### 1. GitHub App could not create the repository (28 December 2026)

- Problem: publishing failed because the connected GitHub App lacked
  repository-administration permission and could not create a new
  repository.
- Impact: the finished project could not be pushed.
- Root cause: app installation permissions, not code or credentials.
- Solution: the repository owner created the empty public repository and
  added it to the app installation. The seven phase commits were then
  replayed to GitHub as seven sequential snapshot pushes, one per phase,
  preserving the Day 1 to Day 7 history on GitHub (head 39180eb at first
  publish).
- Verification: commit list read back from GitHub showed all seven phase
  commits in order.

### 2. OpenAI path could not be tested against the real API (28 December 2026)

- Problem: no OpenAI API key was available in the build environment, so
  the real provider path could not be exercised end to end.
- Impact: risk that the live AI path behaves differently from tests.
- Root cause: credential availability, by design keys are never committed.
- Solution: the AI layer was built behind a reusable service with
  structured JSON output, Pydantic-side validation, retry with backoff,
  a 60 second timeout, and a clear 502 error on provider failure. A
  deterministic demo mode (no key, or DEMO_MODE=true) generates structured,
  input-derived content and is labelled in the API and the UI, so the app
  is fully usable and evaluable without a key. Document Q&A in demo mode
  uses extractive retrieval with cited excerpts.
- Verification: OpenAI success and failure paths are covered by mocked
  unit tests; demo mode is the fully live-verified path. This limitation
  is stated in the README rather than hidden.

### 3. Demo generator spliced objectives into requirement sentences (29 December 2026)

- Problem: after running the app locally and generating a BRD for a digital
  loan application system, functional requirement descriptions read
  ungrammatically, for example "create and submit reduce average loan
  application processing time from 5 business days to 2 business days".
- Impact: demo output, the first thing a reviewer sees, did not read like
  professional BA deliverables.
- Root cause: template sentences interpolated the user's objective text
  mid-sentence.
- Solution: requirement descriptions became complete professional
  sentences; the objective each requirement supports moved to Business
  Justification. The same de-splicing was applied to user stories,
  acceptance criteria, and process gap text (local commit 182c519, pushed
  to GitHub as e4472b5).
- Verification: backend tests grew from 24 to 28, including a regression
  test asserting objectives never appear inside requirement descriptions;
  the loan BRD was regenerated and its exported PDF text inspected.

### 4. Scope and constraints copied other sections (29 December 2026)

- Problem: the BRD In Scope section repeated the objectives and expected
  outcomes verbatim, and Constraints was a copy of Current Challenges.
- Impact: sections looked padded and undermined trust in the document.
- Root cause: the demo generator reused input lists as filler for
  sections it had no real content for.
- Solution: In Scope now lists delivery scope items, Out of Scope lists
  honest to-confirm exclusions, and Constraints lists to-confirm
  categories (timeline and budget, regulatory, integration access, data
  quality, stakeholder capacity) without inventing facts.
- Verification: regression test asserting scope, objectives, outcomes,
  constraints, and challenges are mutually distinct.

### 5. PDF export formatting artifacts (29 to 30 December 2026)

- Problem: exported PDFs had run-together bullets, stray markdown symbols
  such as ####, double periods in the executive summary, and later
  sub-headings (Dependencies, Acceptance Criteria) that were visually
  indistinguishable from item headings, an empty Dependencies heading for
  the first requirement, "Ai Suggestions Note" instead of "AI", and a
  title with cramped hyphen spacing.
- Impact: exports looked unfinished even when the content was correct.
- Root cause: heading depth was capped at level 3, flattening the
  hierarchy; the PDF renderer treated bold label lines as plain text; and
  section labels were produced by naive title-casing. Some apparent
  artifacts also came from text-extraction tooling re-introducing markdown
  markers, which was confirmed by extracting the PDF text directly.
- Solution: first pass (182c519) added a title header, demo-mode note,
  one bullet per line with hanging indent, and page-number footer.
  Second pass (30 December, local commit 509ba76) allowed level-4
  sub-headings end to end, rendered bold labels as real bold in PDF and
  DOCX, dropped unpaired bold markers so literal asterisks cannot leak
  from AI-mode or hand-edited markdown, showed "None specified." for
  empty lists, fixed label overrides (AI Suggestions Note,
  Non-Functional Requirements, AS-IS, TO-BE), and changed document
  titles to a colon form.
- Verification: regression tests generate all five document types in demo
  mode, export PDF and DOCX, extract the text, and assert no literal
  asterisks, no ####, each NFR and risk as a separate item, and clean
  labels. Backend tests: 31 passed.

### 6. Visualization and frontend limitations (30 December 2026)

- Problem: the dashboard had a single-color bar chart and a plain pie;
  the process flowchart was a numbered list plus raw Mermaid text rather
  than a diagram; document preview was a markdown wall; feedback was
  inline text only; the library had no search or filter; forms had no
  helper text or inline validation.
- Impact: the app worked but did not look or feel like enterprise SaaS,
  which matters for a portfolio piece.
- Root cause: Day 5 scope prioritized working modules over polish.
- Solution (local commit 493de7d): dashboard gained a 14-day generation
  activity area chart (new backend field from GenerationHistory), a
  review-status donut with center total, labeled multi-color bars, KPI
  sparklines, and skeleton loading. Process docs render a custom SVG
  flowchart with numbered step boxes and arrows, keeping the copyable
  Mermaid definition. Document preview groups content into section cards
  with type, status, and priority badges. The library became searchable,
  filterable document cards. Toast notifications cover generate, save,
  delete, and download. The sidebar gained icons, a logo mark, a backend
  health and demo/AI mode indicator, and mobile collapse. Forms gained
  grouped labels, helper text, character counts, loan-scenario
  placeholders, inline validation, and a loading spinner. Focus states
  and aria labels were added throughout. No new dependencies.
- Verification: frontend tests grew from 4 to 10 (badges, health
  indicator, toasts, flowchart, section splitting, inline validation),
  all passing, and the production build succeeds. The only build warning
  is the Recharts chunk size.

### 7. Known limitations accepted and documented

- No authentication or authorization: this is a local, single-user
  application. Documented in the README, API docs, and UI. Adding auth,
  role-based access, and audit logging is the first step before any
  public deployment with real data.
- Screenshots not taken: headless browser capture was blocked in the
  build environment, so the README says so plainly instead of using
  placeholder images. Real screenshots should be added after a local run.
- Docker not image-built: Dockerfiles and docker-compose are written and
  reviewed, and Render deployment steps are documented, but images were
  not built and nothing was deployed from the build environment.
- Mermaid rendering: the flowchart is drawn as custom SVG from the steps
  rather than with the Mermaid library, avoiding a heavy dependency; the
  Mermaid definition remains available to copy into external tools.
- Local setup friction: first run on Windows required installing Node.js
  and downloading the repository as a ZIP because Git was not installed.
  The README quick start covers the commands; a one-command launcher is
  a possible future improvement.

## Change history after Day 7

- 29 December 2026: demo generator wording and PDF export formatting
  (local 182c519, GitHub e4472b5). Backend tests 28 passed.
- 30 December 2026: PDF and DOCX artifact cleanup (local 509ba76),
  dashboard and document visualizations plus frontend UX polish
  (local 493de7d), and this development log. Backend tests 31 passed,
  frontend tests 10 passed, production build succeeded.
