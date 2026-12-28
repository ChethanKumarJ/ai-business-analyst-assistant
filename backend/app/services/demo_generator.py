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

def generate_user_stories(inp: dict) -> dict:
    stakeholders = _stakeholders(inp.get("stakeholders", ""))
    roles = stakeholders[:3] or ["Business User", "Operations Manager", "Administrator"]
    seeds = _items(inp.get("objectives", "")) + _items(inp.get("expected_outcomes", ""))
    if inp.get("feature"):
        seeds = [inp["feature"]] + seeds
    if not seeds and inp.get("business_problem"):
        seeds = [f"solve the problem: {inp['business_problem']}"]
    if not seeds:
        seeds = ["complete the core task efficiently"]
    actions = [
        "submit and track requests in one place",
        "review, approve, or request changes with a clear audit trail",
        "search, filter, and export records for reporting",
        "receive notifications when status changes",
        "see validation errors immediately and correct them",
        "view a dashboard of pending and completed work",
    ]
    stories = []
    for i in range(max(3, min(6, len(seeds) + 2))):
        role = roles[i % len(roles)]
        seed = seeds[i % len(seeds)]
        seed_text = seed[0].lower() + seed[1:] if seed else seed
        action = actions[i % len(actions)]
        stories.append({
            "id": f"US-{i+1:03d}",
            "role": role,
            "description": f"As a {role}, I want to {action}, so that I can {seed_text}.",
            "business_value": f"Directly supports: {seed}.",
            "priority": "High" if i < 2 else ("Medium" if i < 4 else "Low"),
            "acceptance_criteria": [
                f"Given a signed-in {role}, when they {action}, then the outcome is saved and its status is visible.",
                "Given invalid input, when they submit, then clear validation errors are shown and nothing is saved.",
            ],
            "dependencies": [] if i == 0 else [f"US-{i:03d}"],
            "story_points": [3, 5, 3, 2, 2, 5][i % 6],
            "story_points_note": "Estimate only - confirm with the delivery team during refinement.",
        })
    return {
        "title": f"User Stories - {inp.get('project_name', 'Untitled Project')}",
        "stories": stories,
        "user_provided_facts": _facts(inp),
        "ai_suggestions_note": "Stories and story points are suggestions and estimates for refinement, not commitments or approvals.",
        "open_questions": _open_questions(inp),
    }

def generate_acceptance_criteria(inp: dict) -> dict:
    feature = inp.get("feature") or inp.get("business_problem") or "the requested feature"
    feature_text = feature[0].lower() + feature[1:] if feature else feature
    scenarios = [
        ("Happy path", f"a user with permission to use {feature_text}",
         "the user submits valid, complete information",
         "the request is processed successfully and a confirmation with a reference is shown"),
        ("Validation failure", f"a user entering information for {feature_text}",
         "the user submits missing or invalid information",
         "clear field-level errors are shown and nothing is saved"),
        ("Unauthorized access", "a user without the required role",
         f"the user attempts to access {feature_text}",
         "access is denied and the attempt is logged"),
        ("Status visibility", f"a user who submitted a request for {feature_text}",
         "the user checks the request status",
         "the current status, owner, and last update time are displayed"),
        ("Audit trail", f"an auditor reviewing {feature_text}",
         "the auditor opens the history of a completed request",
         "every action is shown with actor, timestamp, and outcome"),
    ]
    criteria = [{
        "id": f"AC-{i+1:03d}", "title": title,
        "given": given, "when": when, "then": then,
        "statement": f"Given {given}, when {when}, then {then}.",
    } for i, (title, given, when, then) in enumerate(scenarios)]
    return {
        "title": f"Acceptance Criteria - {inp.get('project_name', 'Untitled Project')}",
        "feature": feature,
        "criteria": criteria,
        "user_provided_facts": _facts(inp),
        "ai_suggestions_note": "Criteria are editable suggestions. Confirm business rules with stakeholders before development.",
        "open_questions": _open_questions(inp),
    }

def _steps(text: str, fallback: list[str]) -> list[str]:
    items = _items(text)
    return items if len(items) >= 2 else fallback

def generate_process_docs(inp: dict) -> dict:
    as_is = _steps(inp.get("current_process", ""), [
        "Request received by email or spreadsheet",
        "Analyst manually checks completeness and re-keys data",
        "Approvals chased by email with no status visibility",
        "Outcome recorded in a local tracker",
    ])
    to_be = _steps(inp.get("future_process", ""), [
        "Request submitted through a guided form with validation",
        "System routes the request to the right reviewer automatically",
        "Reviewer approves or requests changes in the workflow",
        "Status, notifications, and audit history are available to all parties",
    ])
    nodes = []
    edges = []
    for i, step in enumerate(to_be[:8]):
        label = step.replace('"', "'")[:70]
        nodes.append(f'    S{i+1}["{label}"]')
        if i > 0:
            edges.append(f"    S{i} --> S{i+1}")
    mermaid = "flowchart TD\n" + "\n".join(nodes + edges)
    gaps = []
    for i in range(min(len(as_is), len(to_be), 4)):
        gaps.append({
            "gap": f"Current: {as_is[i]}. Future: {to_be[i]}.",
            "impact": "Manual effort, delay, and error risk" if i < 2 else "Limited visibility and auditability",
            "recommendation": f"Implement: {to_be[i]}.",
        })
    return {
        "title": f"Process Documentation - {inp.get('project_name', 'Untitled Project')}",
        "as_is_process": as_is,
        "to_be_process": to_be,
        "workflow_steps": [f"Step {i+1}: {s}" for i, s in enumerate(to_be)],
        "gap_analysis": gaps,
        "improvement_recommendations": [
            "Automate validation and routing to remove manual re-keying.",
            "Publish status and notifications so stakeholders stop chasing by email.",
            "Measure cycle time and rework before and after the change.",
        ],
        "mermaid_flowchart": mermaid,
        "user_provided_facts": _facts(inp),
        "ai_suggestions_note": "Process steps are suggestions where the user did not provide detail. Validate with process owners.",
        "open_questions": _open_questions(inp),
    }
