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
    # Markdown export may keep markdown syntax; sub-sections use ####.
    assert "#### Dependencies" in markdown
    assert "AI Suggestions Note" in markdown and "Ai Suggestions" not in markdown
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

def _export_texts(content, doc_type):
    import io
    from types import SimpleNamespace
    from docx import Document as DocxDocument
    from pypdf import PdfReader
    from app.services.export_service import export_document
    from app.services.render import content_to_markdown
    doc = SimpleNamespace(id=1, doc_type=doc_type, title=content["title"],
                          status="pending_review", demo_mode=True,
                          content_markdown=content_to_markdown(content),
                          content_json="{}", created_at=None)
    pdf_bytes, _, _ = export_document(doc, "pdf")
    pdf_text = "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(pdf_bytes)).pages)
    docx_bytes, _, _ = export_document(doc, "docx")
    docx_text = "\n".join(p.text for p in DocxDocument(io.BytesIO(docx_bytes)).paragraphs)
    return pdf_text, docx_text

def test_all_doc_types_export_without_artifacts():
    generators = [
        ("brd", demo_generator.generate_brd),
        ("functional_requirements", demo_generator.generate_functional_requirements),
        ("user_stories", demo_generator.generate_user_stories),
        ("acceptance_criteria", demo_generator.generate_acceptance_criteria),
        ("process_docs", demo_generator.generate_process_docs),
    ]
    for doc_type, gen in generators:
        pdf_text, docx_text = _export_texts(gen(SAMPLE), doc_type)
        for text in (pdf_text, docx_text):
            assert "**" not in text, doc_type
            assert "####" not in text, doc_type
            assert "Ai Suggestions" not in text, doc_type
            assert "AI Suggestions Note" in text, doc_type

def test_brd_nfr_and_risks_are_separate_items():
    pdf_text, docx_text = _export_texts(demo_generator.generate_brd(SAMPLE), "brd")
    for text in (pdf_text, docx_text):
        for nfr in ["NFR-001 - Performance", "NFR-002 - Security and privacy",
                    "NFR-003 - Availability", "NFR-004 - Usability and accessibility",
                    "NFR-005 - Auditability"]:
            assert f"\n{nfr}\n" in f"\n{text}\n", nfr
        assert "Non-Functional Requirements" in text
        # Each risk stands on its own line with Impact and Mitigation lines.
        assert text.count("Impact:") == 3
        assert text.count("Mitigation:") == 3
        assert "Dependencies" in text and "Acceptance Criteria" in text
        assert "None specified." in text  # FR-001 has no dependencies

def test_export_strips_unpaired_bold_markers_from_ai_content():
    # AI-mode or hand-edited markdown must not leak literal asterisks either.
    import io
    from types import SimpleNamespace
    from pypdf import PdfReader
    from app.services.export_service import export_document
    doc = SimpleNamespace(
        id=2, doc_type="brd", title="Edited Document", status="draft",
        demo_mode=False, content_json="{}", created_at=None,
        content_markdown="# Edited Document\n\n## Risks\n\n**Risk one\n\n"
                         "#### Dependencies\n\n- FR-001\n\n**Priority:** High\n")
    pdf_bytes, _, _ = export_document(doc, "pdf")
    text = "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(pdf_bytes)).pages)
    assert "**" not in text and "####" not in text
    assert "Dependencies" in text and "Priority: High" in text
