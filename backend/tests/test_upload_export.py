import io
from conftest import SAMPLE

DOC_TEXT = ("Approval Policy\n\nAll payments above 10000 dollars require approval "
            "from the Finance Lead before release.\n\nOnboarding\n\nNew customers "
            "must verify identity with a government issued document.")

def test_upload_txt_and_ask_grounded(client):
    r = client.post("/api/uploads", files={"file": ("policy.txt", DOC_TEXT.encode(), "text/plain")})
    assert r.status_code == 201
    upload_id = r.json()["id"]
    answer = client.post(f"/api/uploads/{upload_id}/ask",
                         json={"question": "Who must approve payments above 10000 dollars?"})
    assert answer.status_code == 200
    body = answer.json()
    assert body["grounded"] is True and body["demo_mode"] is True
    assert any("Finance Lead" in x for x in body["excerpts"])

def test_ask_missing_information(client):
    r = client.post("/api/uploads", files={"file": ("policy.txt", DOC_TEXT.encode(), "text/plain")})
    upload_id = r.json()["id"]
    body = client.post(f"/api/uploads/{upload_id}/ask",
                       json={"question": "What is the cafeteria menu on Fridays?"}).json()
    assert body["grounded"] is False and body["missing_information"]

def test_upload_rejects_bad_type_and_empty(client):
    bad = client.post("/api/uploads", files={"file": ("evil.exe", b"MZ123", "application/octet-stream")})
    assert bad.status_code == 422
    empty = client.post("/api/uploads", files={"file": ("empty.txt", b"", "text/plain")})
    assert empty.status_code == 422

def test_upload_docx_extraction(client):
    from docx import Document
    buf = io.BytesIO(); doc = Document()
    doc.add_paragraph("Refund rule: refunds are issued within 14 days of approval.")
    doc.save(buf)
    r = client.post("/api/uploads", files={
        "file": ("rules.docx", buf.getvalue(),
                 "application/vnd.openxmlformats-officedocument.wordprocessingml.document")})
    assert r.status_code == 201 and r.json()["character_count"] > 20

def test_upload_pdf_extraction(client):
    from reportlab.pdfgen import canvas
    buf = io.BytesIO(); c = canvas.Canvas(buf)
    c.drawString(72, 720, "Escalation rule: unresolved tickets escalate after 48 hours.")
    c.save()
    r = client.post("/api/uploads", files={"file": ("rules.pdf", buf.getvalue(), "application/pdf")})
    assert r.status_code == 201 and r.json()["character_count"] > 20

def test_export_all_formats(client):
    doc = client.post("/api/generate/brd", json=SAMPLE).json()
    for fmt, marker in [("markdown", b"#"), ("json", b"content"),
                        ("docx", b"PK"), ("pdf", b"%PDF")]:
        r = client.get(f"/api/documents/{doc['id']}/export", params={"format": fmt})
        assert r.status_code == 200, fmt
        assert marker in r.content[:200] or marker in r.content, fmt
        assert "attachment" in r.headers["content-disposition"]
    bad = client.get(f"/api/documents/{doc['id']}/export", params={"format": "xlsx"})
    assert bad.status_code == 422
