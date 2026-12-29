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
    parts = re.split(r"[\n;\u2022]+", text)
    out = []
    for part in parts:
        part = part.strip(" -\t\u2022")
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

def _sentence(text: str) -> str:
    """Return text as one clean sentence ending in a single period."""
    text = re.sub(r"\s+", " ", (text or "").strip())
    text = re.sub(r"\.{2,}", ".", text)
    if not text:
        return ""
    return text if text.endswith((".", "!", "?")) else text + "."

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
        "executive_summary": " ".join(part for part in [
            "This BRD addresses the following business problem: "
            + _sentence(inp.get("business_problem") or "not yet stated (open question)"),
            _sentence(inp.get("project_description") or ""),
            "The sections below separate user-provided facts from suggested "
            "requirements, assumptions, and open questions for stakeholder review.",
        ] if part).strip(),
        "project_scope": {
            "in_scope": [
                "Design and delivery of the solution described in the project description, covering the end-to-end workflow from request capture through review, decision, and status reporting.",
                "Guided forms and role-based dashboards for the stakeholder groups named in this document (exact roles to confirm).",
                "Workflow routing, review and approval actions, notifications, and a complete audit history for every request.",
                "Search, reporting, and export of request records to support operational follow-up and audit.",
                "Integration with the existing systems named in the project description, subject to confirmation of interfaces, access, and test data (open question).",
            ],
            "out_of_scope": [
                "Changes to underlying business policies, eligibility rules, or approval authority, unless stakeholders confirm otherwise (to confirm).",
                "Replacement of existing core systems that are not named in the project description (to confirm).",
                "Migration of historical records beyond what stakeholders agree is required for reporting and audit (to confirm).",
                "Any item not covered by the objectives or the project description, until stakeholders confirm it in writing.",
            ],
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
        "constraints": [
            "Timeline and budget limits are to be confirmed with stakeholders before delivery planning (open question).",
            "The solution must comply with applicable regulatory, privacy, and data-retention requirements for the domain (specific obligations to confirm).",
            "Integration is limited to systems and interfaces that stakeholders confirm are available, with access and test data provided in time for development.",
            "Data quality in source systems may limit automation; validation rules and manual review paths must remain available.",
            "Stakeholder review and approval capacity may constrain how quickly requirements can be confirmed and released.",
        ],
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
    # Descriptions are complete professional sentences. The objective each
    # requirement supports is recorded in business_justification, never
    # spliced into the description text.
    templates = [
        ("Capture and validate input",
         "The system shall provide a guided form that allows authorized users to create and submit a request, with field-level validation and clear error messages for missing or invalid information.",
         "Given an authorized user, when they submit a complete and valid request, then the request is saved, assigned a reference, and its status is visible."),
        ("Review and approve workflow",
         "The system shall route each submitted request to the appropriate reviewer and support approve, reject, and request-changes actions, recording the decision, the reviewer, and the timestamp.",
         "Given a submitted request, when the assigned reviewer records a decision, then the status is updated and the decision is visible in the request history."),
        ("Search, filter, and report",
         "The system shall allow authorized users to search, filter, and export request records by status, owner, and date, to support operational follow-up, reporting, and audit.",
         "Given saved request records, when an authorized user applies search filters, then only matching records are shown and can be exported."),
        ("Notifications and status tracking",
         "The system shall notify relevant stakeholders whenever a request changes status, and shall display the current status, the current owner, and the last update time at all times.",
         "Given a request in progress, when its status changes, then the relevant stakeholders are notified and the new status is visible immediately."),
        ("Audit history",
         "The system shall maintain an immutable audit history of every creation, update, and decision, including the actor, the timestamp, and the outcome of each action.",
         "Given a completed request, when an auditor opens its history, then every action is listed with actor, timestamp, and outcome."),
    ]
    requirements = []
    for i, seed in enumerate(seeds[:5]):
        title, desc, happy_path = templates[i % len(templates)]
        requirements.append({
            "id": f"FR-{i+1:03d}",
            "title": title,
            "description": desc,
            "business_justification": "Supports the stated objective: " + _sentence(seed),
            "source_stakeholder": source,
            "priority": "High" if i < 2 else "Medium",
            "dependencies": [] if i == 0 else [f"FR-{i:03d}"],
            "acceptance_criteria": [
                happy_path,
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
        ("submit and track requests in one place", "nothing is lost between teams and status is always visible"),
        ("review, approve, or request changes with a clear audit trail", "decisions are faster and fully traceable"),
        ("search, filter, and export records for reporting", "follow-up and audit take minutes instead of hours"),
        ("receive notifications when status changes", "I never have to chase updates by email"),
        ("see validation errors immediately and correct them", "incomplete requests are fixed at entry, not days later"),
        ("view a dashboard of pending and completed work", "bottlenecks are visible and can be acted on early"),
    ]
    stories = []
    for i in range(max(3, min(6, len(seeds) + 2))):
        role = roles[i % len(roles)]
        seed = seeds[i % len(seeds)]
        action, value = actions[i % len(actions)]
        stories.append({
            "id": f"US-{i+1:03d}",
            "role": role,
            "description": f"As a {role}, I want to {action}, so that {value}.",
            "business_value": "Directly supports the stated objective: " + _sentence(seed),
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
    feature = (inp.get("feature") or "the requested feature").strip().rstrip(".")
    # Long free-text features read badly inside Given/When/Then sentences.
    if len(feature) > 80:
        feature = "the requested feature"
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
            "gap": "Current state: " + _sentence(as_is[i]) + " Future state: " + _sentence(to_be[i]),
            "impact": "Manual effort, delay, and error risk" if i < 2 else "Limited visibility and auditability",
            "recommendation": "Implement the future-state step: " + _sentence(to_be[i]),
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
