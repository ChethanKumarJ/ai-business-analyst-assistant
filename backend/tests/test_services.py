from unittest.mock import MagicMock, patch
from app.services import ai_service, demo_generator
from app.services.document_service import answer_question, extract_text, retrieve
from conftest import SAMPLE

def test_demo_generator_is_deterministic():
    assert demo_generator.generate_brd(SAMPLE) == demo_generator.generate_brd(SAMPLE)

def test_demo_never_claims_approval():
    text = str(demo_generator.generate_brd(SAMPLE)).lower()
    assert "no approval is assumed" in text or "not yet obtained" in text

def test_extract_txt_and_reject_other():
    text, ext = extract_text("a.txt", b"hello world")
    assert text == "hello world" and ext == "txt"
    try:
        extract_text("a.exe", b"MZ")
        raise AssertionError("should have raised")
    except ValueError:
        pass

def test_retrieve_scores_keywords():
    hits = retrieve("Payments need Finance Lead approval.\n\nLunch is at noon.",
                    "Who gives approval for payments?")
    assert hits and "Finance Lead" in hits[0][1]

def test_answer_missing_info_not_invented():
    result = answer_question("Lunch is at noon.", "What is the refund policy?")
    assert result["grounded"] is False

def test_openai_path_mocked():
    fake_content = '{"title": "Mocked BRD", "open_questions": []}'
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value.choices[0].message.content = fake_content
    with patch.object(ai_service, "get_settings") as mock_settings, \
         patch("openai.OpenAI", return_value=mock_client):
        mock_settings.return_value.demo_mode = False
        mock_settings.return_value.openai_api_key = "test-key-not-real"
        mock_settings.return_value.openai_model = "gpt-4o-mini"
        content, demo_mode, model = ai_service.generate("brd", SAMPLE)
    assert content["title"] == "Mocked BRD" and demo_mode is False and model == "gpt-4o-mini"

def test_openai_failure_raises_clear_error():
    mock_client = MagicMock()
    mock_client.chat.completions.create.side_effect = RuntimeError("boom")
    with patch.object(ai_service, "get_settings") as mock_settings, \
         patch("openai.OpenAI", return_value=mock_client), \
         patch.object(ai_service.time, "sleep", return_value=None):
        mock_settings.return_value.demo_mode = False
        mock_settings.return_value.openai_api_key = "test-key-not-real"
        mock_settings.return_value.openai_model = "gpt-4o-mini"
        try:
            ai_service.generate("brd", SAMPLE)
            raise AssertionError("should have raised")
        except ai_service.AIServiceError as exc:
            assert "DEMO_MODE" in str(exc)

def test_fr_descriptions_do_not_splice_objectives():
    brd = demo_generator.generate_brd(SAMPLE)
    for req in brd["functional_requirements"]:
        assert "Reduce onboarding time" not in req["description"]
        assert "Increase completion rate" not in req["description"]
        assert req["description"].startswith("The system shall")
        assert ".." not in req["description"]
    assert "Reduce onboarding time" in brd["functional_requirements"][0]["business_justification"]

def test_brd_scope_and_constraints_are_distinct():
    brd = demo_generator.generate_brd(SAMPLE)
    in_scope = brd["project_scope"]["in_scope"]
    assert not set(in_scope) & set(brd["business_objectives"])
    assert not set(in_scope) & set(brd["expected_outcomes"])
    assert len(brd["project_scope"]["out_of_scope"]) >= 3
    assert brd["constraints"] != brd["current_challenges"]
    assert not set(brd["constraints"]) & set(brd["current_challenges"])
    assert ".." not in brd["executive_summary"]

def test_user_stories_do_not_splice_objectives():
    stories = demo_generator.generate_user_stories(SAMPLE)["stories"]
    for story in stories:
        assert "so that I can Reduce" not in story["description"]
        assert ".." not in story["description"]

def test_render_and_pdf_have_no_markdown_artifacts():
    import io
    from types import SimpleNamespace
    from pypdf import PdfReader
    from app.services.export_service import export_document
    from app.services.render import content_to_markdown
    content = demo_generator.generate_brd(SAMPLE)
    markdown = content_to_markdown(content)
    assert "####" not in markdown
    doc = SimpleNamespace(id=1, doc_type="brd", title=content["title"],
                          status="pending_review", demo_mode=True,
                          content_markdown=markdown, content_json="{}",
                          created_at=None)
    pdf_bytes, media, _ = export_document(doc, "pdf")
    assert media == "application/pdf"
    text = "\n".join(page.extract_text() or "" for page in PdfReader(io.BytesIO(pdf_bytes)).pages)
    assert "####" not in text and "**" not in text and ".." not in text
    assert "Page 1" in text and "Demo mode" in text
    docx_bytes, _, _ = export_document(doc, "docx")
    assert len(docx_bytes) > 1000
