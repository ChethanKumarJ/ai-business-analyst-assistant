"""Deterministic demonstration generator.

Used when no OpenAI API key is configured or DEMO_MODE=true. It derives
structured content from the user input with templates and rules. Output is
always labelled demo_mode and separates user-provided facts from suggestions,
assumptions, and open questions. It never invents stakeholder approvals.
"""
import re

def _items(text: str) -> list[str]:
    if not text:
        return []
    parts = re.split(r"[\n;]+", text)
    out = []
    for part in parts:
        part = part.strip(" -\t")
        if not part:
            continue
        # Split long prose into sentences only when it looks like a paragraph.
        if len(part) > 160 and ". " in part:
            out.extend(s.strip() for s in part.split(". ") if s.strip())
        else:
            out.append(part.rstrip("."))
    return out

def _stakeholders(text: str) -> list[str]:
    if not text:
        return []
    return [s.strip() for s in re.split(r"[,\n;]+", text) if s.strip()]

def _facts(inp: dict) -> list[str]:
    facts = []
    if inp.get("business_problem"):
        facts.append(f"Business problem (user-provided): {inp['business_problem']}")
    if inp.get("project_description"):
        facts.append(f"Project description (user-provided): {inp['project_description']}")
    for s in _stakeholders(inp.get("stakeholders", "")):
        facts.append(f"Stakeholder named by user: {s}")
    return facts or ["No facts were provided by the user yet."]

def _open_questions(inp: dict) -> list[str]:
    questions = []
    if not inp.get("stakeholders"):
        questions.append("Who are the accountable stakeholders and approvers for this project?")
    if not inp.get("expected_outcomes"):
        questions.append("What measurable outcomes define success, and by when?")
    if not inp.get("challenges"):
        questions.append("What constraints or current-state challenges must the solution respect?")
    questions.append("What is the target timeline, budget, and release approach?")
    questions.append("Which systems, data sources, and integrations are in scope?")
    return questions

def generate_brd(inp: dict) -> dict:
    objectives = _items(inp.get("objectives", "")) or ["Clarify and document the business objectives with stakeholders (open question)."]
    outcomes = _items(inp.get("expected_outcomes", ""))
    challenges = _items(inp.get("challenges", ""))
    stakeholders = _stakeholders(inp.get("stakeholders", ""))
    functional = generate_functional_requirements(inp)["requirements"]
    return {
        "title": f"Business Requirement Document - {inp.get('project_name', 'Untitled Project')}",
        "executive_summary": (
            f"This BRD addresses the following business problem: {inp.get('business_problem') or 'not yet stated'}. "
            f"{inp.get('project_description') or ''}").strip(),
        "project_scope": {
            "in_scope": objectives + outcomes,
            "out_of_scope": ["Items not listed in the objectives above are out of scope until confirmed by stakeholders."],
        },
        "business_objectives": objectives,
        "stakeholders": stakeholders or ["To be confirmed (open question). No approvals are assumed."],
        "current_challenges": challenges or ["Current-state challenges were not provided (open question)."],
        "expected_outcomes": outcomes or ["Expected outcomes were not provided (open question)."],
        "functional_requirements": functional,
        "non_functional_requirements": [
            {"id": "NFR-001", "title": "Performance", "description": "Key user actions should complete within 2 seconds under normal load (suggested target, to confirm)."},
            {"id": "NFR-002", "title": "Security and privacy", "description": "Access is role-based, data is encrypted in transit, and personal data handling follows applicable policy."},
            {"id": "NFR-003", "title": "Availability", "description": "The solution should be available during agreed business hours with a defined support process (suggested, to confirm)."},
            {"id": "NFR-004", "title": "Usability and accessibility", "description": "Interfaces follow enterprise design standards and WCAG 2.1 AA guidance where applicable."},
            {"id": "NFR-005", "title": "Auditability", "description": "Important business actions are logged with user, timestamp, and outcome for audit."},
        ],
        "business_rules": [
            "Only authorized roles may approve or reject items in the workflow (roles to confirm).",
            "Required fields must be validated before submission, with clear error messages.",
            "Every status change is recorded with actor and timestamp.",
        ],
        "assumptions": [
            "Stakeholders named by the user are available for review; no approval is assumed or implied.",
            "Existing systems referenced in the input remain available during delivery.",
        ],
        "constraints": challenges or ["No constraints were provided by the user."],
        "dependencies": [
            "Stakeholder review and sign-off on scope (not yet obtained).",
            "Access to source systems and test data.",
        ],
        "risks": [
            {"risk": "Scope expands beyond the stated objectives.", "impact": "High", "mitigation": "Change control with stakeholder approval."},
            {"risk": "Key stakeholder availability delays decisions.", "impact": "Medium", "mitigation": "Named approvers and review deadlines (open question)."},
            {"risk": "Data quality in source systems is lower than expected.", "impact": "Medium", "mitigation": "Early data profiling and validation rules."},
        ],
        "user_provided_facts": _facts(inp),
        "ai_suggestions_note": "Sections beyond the user-provided facts are structured suggestions for review, not approved business decisions.",
        "open_questions": _open_questions(inp),
    }

def generate_functional_requirements(inp: dict) -> dict:
    objectives = _items(inp.get("objectives", ""))
    outcomes = _items(inp.get("expected_outcomes", ""))
    stakeholders = _stakeholders(inp.get("stakeholders", ""))
    source = stakeholders[0] if stakeholders else "To be confirmed"
    seeds = objectives + outcomes
    if not seeds and inp.get("business_problem"):
        seeds = [f"Address the stated business problem: {inp['business_problem']}"]
    if not seeds:
        seeds = ["Capture and manage the core business information for this project"]
    templates = [
        ("Capture and validate input", "The system shall allow authorized users to create and submit {seed} with field-level validation and clear error messages."),
        ("Review and approve workflow", "The system shall route submissions related to {seed} through a review workflow with approve, reject, and request-changes actions."),
        ("Search, filter, and report", "The system shall allow users to search, filter, and export records related to {seed} for reporting and audit."),
        ("Notifications and status tracking", "The system shall notify relevant stakeholders of status changes related to {seed} and show current status at all times."),
        ("Audit history", "The system shall keep an immutable audit history of changes related to {seed}, including actor and timestamp."),
    ]
    requirements = []
    for i, seed in enumerate(seeds[:5]):
        title, desc = templates[i % len(templates)]
        seed_text = seed[0].lower() + seed[1:] if seed else seed
        requirements.append({
            "id": f"FR-{i+1:03d}",
            "title": title,
            "description": desc.format(seed=seed_text),
            "business_justification": f"Supports the stated objective: {seed}.",
            "source_stakeholder": source,
            "priority": "High" if i < 2 else "Medium",
            "dependencies": [] if i == 0 else [f"FR-{i:03d}"],
            "acceptance_criteria": [
                f"Given an authorized user, when they complete the {title.lower()} flow, then the result is saved and visible with its status.",
                "Given invalid or incomplete input, when the user submits, then validation errors are shown and nothing is saved.",
            ],
        })
    return {
        "title": f"Functional Requirements - {inp.get('project_name', 'Untitled Project')}",
        "requirements": requirements,
        "user_provided_facts": _facts(inp),
        "ai_suggestions_note": "Requirements are structured suggestions derived from the input, for stakeholder review. No approvals are assumed.",
        "open_questions": _open_questions(inp),
    }
