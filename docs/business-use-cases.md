# Business Use Cases

## 1. From workshop notes to a review-ready BRD

A Business Analyst captures the problem, objectives, stakeholders, challenges,
and expected outcomes from a discovery workshop, generates a BRD, edits the
Markdown, and exports DOCX for stakeholder review. Open questions and
assumptions are explicit, so reviewers see what is decided and what is not.

## 2. Backlog refinement

Objectives become user stories in As a / I want / so that form with acceptance
criteria, dependencies, and story points marked as estimates. Stories are
editable in the UI and can be regenerated after scope changes.

## 3. Requirements traceability starter

Functional requirements carry IDs, justification, and source stakeholder, so
the team can trace each requirement back to an objective and an owner.

## 4. Test-ready acceptance criteria

A feature description becomes Given/When/Then criteria covering the happy
path, validation, authorization, status visibility, and audit - a starting
point QA can refine instead of a blank page.

## 5. Process improvement

AS-IS and TO-BE steps produce a gap analysis and a Mermaid flowchart that can
be pasted into wikis, tickets, or design docs.

## 6. Policy and document Q&A

Upload an existing policy, BRD, or process document (PDF, DOCX, TXT) and ask
questions. Answers cite the source passages; if the document does not cover
the question, the app says so instead of inventing an answer.

## 7. Portfolio view for a BA practice

The dashboard shows document volume by type, recent projects, and pending
review items - a simple view of analysis throughput and review bottlenecks.

## Honesty guardrails

- User-provided facts are listed separately from generated suggestions.
- Assumptions and open questions are always surfaced.
- Stakeholder approvals are never invented; documents start as
  pending_review until a human marks them approved.
- Demo mode output is labelled in the API and the UI.
