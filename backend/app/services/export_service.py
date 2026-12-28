"""Export documents to DOCX, PDF, Markdown, and JSON."""
import io
import json
import re
from .render import content_to_markdown

def _lines(markdown: str):
    for line in markdown.splitlines():
        line = line.rstrip()
        if line.startswith("# "):
            yield ("h1", line[2:])
        elif line.startswith("## "):
            yield ("h2", line[3:])
        elif line.startswith("### "):
            yield ("h3", line[4:])
        elif line.startswith("- "):
            yield ("bullet", line[2:])
        elif line.strip() in ("```mermaid", "```"):
            continue
        elif line.strip():
            yield ("p", line.replace("**", ""))

def export_document(doc, fmt: str) -> tuple[bytes, str, str]:
    """Return (bytes, media_type, filename)."""
    safe_title = re.sub(r"[^A-Za-z0-9_-]+", "_", doc.title).strip("_") or "document"
    markdown = doc.content_markdown or content_to_markdown(json.loads(doc.content_json or "{}"))
    if fmt == "markdown":
        return markdown.encode(), "text/markdown", f"{safe_title}.md"
    if fmt == "json":
        payload = {"id": doc.id, "doc_type": doc.doc_type, "title": doc.title,
                   "status": doc.status, "demo_mode": bool(doc.demo_mode),
                   "content": json.loads(doc.content_json or "{}")}
        return json.dumps(payload, indent=2).encode(), "application/json", f"{safe_title}.json"
    if fmt == "docx":
        from docx import Document
        document = Document()
        for kind, text in _lines(markdown):
            if kind == "h1":
                document.add_heading(text, level=0)
            elif kind == "h2":
                document.add_heading(text, level=1)
            elif kind == "h3":
                document.add_heading(text, level=2)
            elif kind == "bullet":
                document.add_paragraph(text, style="List Bullet")
            else:
                document.add_paragraph(text)
        buf = io.BytesIO(); document.save(buf)
        return buf.getvalue(), ("application/vnd.openxmlformats-officedocument."
                                "wordprocessingml.document"), f"{safe_title}.docx"
    if fmt == "pdf":
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib.units import mm
        from reportlab.platypus import ListFlowable, ListItem, Paragraph, SimpleDocTemplate, Spacer
        from xml.sax.saxutils import escape
        styles = getSampleStyleSheet()
        story, bullets = [], []
        def flush_bullets():
            if bullets:
                story.append(ListFlowable([ListItem(Paragraph(escape(b), styles["BodyText"]))
                                           for b in bullets], bulletType="bullet"))
                story.append(Spacer(1, 3 * mm)); bullets.clear()
        for kind, text in _lines(markdown):
            if kind == "bullet":
                bullets.append(text); continue
            flush_bullets()
            style = {"h1": "Title", "h2": "Heading1", "h3": "Heading2"}.get(kind, "BodyText")
            story.append(Paragraph(escape(text), styles[style]))
            story.append(Spacer(1, 2 * mm))
        flush_bullets()
        buf = io.BytesIO()
        SimpleDocTemplate(buf, pagesize=A4, title=doc.title).build(story)
        return buf.getvalue(), "application/pdf", f"{safe_title}.pdf"
    raise ValueError("format must be one of: docx, pdf, markdown, json")
