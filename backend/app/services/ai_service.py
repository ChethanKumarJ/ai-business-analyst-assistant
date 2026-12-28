"""Reusable AI service layer.

If OPENAI_API_KEY is set and DEMO_MODE is not true, calls the OpenAI API with
structured JSON output, validates the result, and retries transient failures
with backoff. Otherwise uses the deterministic demo generator. API keys live
only in backend environment variables and are never logged or sent to the
frontend.
"""
import json
import logging
import time
from ..config import get_settings
from . import demo_generator

logger = logging.getLogger(__name__)

class AIServiceError(Exception):
    pass

PROMPTS = {
    "brd": "a Business Requirement Document with keys: title, executive_summary, project_scope (in_scope, out_of_scope), business_objectives, stakeholders, current_challenges, expected_outcomes, functional_requirements (id, title, description, business_justification, source_stakeholder, priority, dependencies, acceptance_criteria), non_functional_requirements (id, title, description), business_rules, assumptions, constraints, dependencies, risks (risk, impact, mitigation), user_provided_facts, ai_suggestions_note, open_questions",
    "functional_requirements": "functional requirements with keys: title, requirements (id, title, description, business_justification, source_stakeholder, priority, dependencies, acceptance_criteria), user_provided_facts, ai_suggestions_note, open_questions",
    "user_stories": "Agile user stories with keys: title, stories (id, role, description in As a/I want/so that form, business_value, priority, acceptance_criteria, dependencies, story_points, story_points_note), user_provided_facts, ai_suggestions_note, open_questions",
    "acceptance_criteria": "acceptance criteria with keys: title, criteria (id, title, given, when, then), user_provided_facts, ai_suggestions_note, open_questions",
    "process_docs": "process documentation with keys: title, as_is_process, to_be_process, workflow_steps, gap_analysis (gap, impact, recommendation), improvement_recommendations, mermaid_flowchart, user_provided_facts, ai_suggestions_note, open_questions",
}

DEMO_BUILDERS = {
    "brd": demo_generator.generate_brd,
    "functional_requirements": demo_generator.generate_functional_requirements,
    "user_stories": demo_generator.generate_user_stories,
    "acceptance_criteria": demo_generator.generate_acceptance_criteria,
    "process_docs": demo_generator.generate_process_docs,
}

def register_demo_builder(doc_type, builder):
    DEMO_BUILDERS[doc_type] = builder

def _call_openai(doc_type: str, inp: dict) -> dict:
    settings = get_settings()
    try:
        from openai import OpenAI
    except ImportError as exc:
        raise AIServiceError("OpenAI package is not installed on the backend.") from exc
    client = OpenAI(api_key=settings.openai_api_key, timeout=60.0, max_retries=0)
    system = (
        "You are a senior Business Analyst. Produce structured JSON only. "
        "Distinguish user-provided facts from suggestions. Never invent stakeholder "
        "approvals or business decisions. List assumptions and open questions explicitly."
    )
    user = f"Generate {PROMPTS[doc_type]}.\n\nUser input (JSON):\n{json.dumps(inp)}"
    last_error = None
    for attempt in range(3):
        try:
            response = client.chat.completions.create(
                model=settings.openai_model,
                messages=[{"role": "system", "content": system},
                          {"role": "user", "content": user}],
                response_format={"type": "json_object"},
                temperature=0.3,
            )
            content = json.loads(response.choices[0].message.content)
            if not isinstance(content, dict) or "title" not in content:
                raise AIServiceError("AI response did not match the expected structure.")
            return content
        except AIServiceError:
            raise
        except Exception as exc:  # transient API/network errors: retry with backoff
            last_error = exc
            logger.warning("OpenAI call attempt %s failed: %s", attempt + 1, type(exc).__name__)
            if attempt < 2:
                time.sleep(2 ** attempt)
    raise AIServiceError(
        "The AI provider could not complete the request. Check the API key and "
        "network, or enable DEMO_MODE=true for the deterministic demonstration mode."
    ) from last_error

def generate(doc_type: str, inp: dict) -> tuple[dict, bool, str]:
    """Return (content, demo_mode, model_name)."""
    settings = get_settings()
    if settings.demo_mode:
        builder = DEMO_BUILDERS.get(doc_type)
        if builder is None:
            raise AIServiceError(f"No demo generator registered for {doc_type}.")
        return builder(inp), True, "demo-generator"
    return _call_openai(doc_type, inp), False, settings.openai_model
