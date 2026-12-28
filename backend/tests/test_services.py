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
