"""Export documents to DOCX, PDF, Markdown, and JSON.

PDF and DOCX exports render the stored Markdown with a clean heading
hierarchy, one bullet per line with a hanging indent, no raw markdown
symbols, and a title header plus page-number footer on PDF.
"""
import io
import json
import re
from datetime import datetime, timezone

from .render import content_to_markdown


def _clean(text: str) -> str:
    """Normalize a line, keeping paired **bold** markers for the renderers.

    Unpaired markers are dropped so literal asterisks can never leak into
    PDF or DOCX output, whatever the source markdown contains.
    """
    text = text.strip().lstrip("-*• ").strip()
    if text.count("**") % 2:
        text = text.replace("**", "")
    return text.replace("__", "")


def _bold_segments(text: str):
    """Split text into (segment, is_bold) pairs on ** markers."""
    parts = text.split("**")
    return [(part, i % 2 == 1) for i, part in enumerate(parts) if part]


def _lines(markdown: str):
    """Yield (kind, text) with kind in h1..h4, bullet, code, p."""
    in_code = False
    for raw in markdown.splitlines():
        line = raw.rstrip()
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            if stripped:
                yield ("code", stripped)
            continue
        if not stripped:
            continue
        heading = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if heading:
            level = min(len(heading.group(1)), 4)
            yield (f"h{level}", _clean(heading.group(2)))
        elif re.match(r"^[-*•]\s+", stripped):
            yield ("bullet", _clean(re.sub(r"^[-*•]\s+", "", stripped)))
        else:
            yield ("p", _clean(stripped))


def _mode_note(doc) -> str:
    if getattr(doc, "demo_mode", True):
        return "Demo mode output - structured suggestions for stakeholder review, not approved decisions."
    return "AI-generated output - structured suggestions for stakeholder review, not approved decisions."


def _doc_date(doc) -> str:
    created = getattr(doc, "created_at", None)
    if created is None:
        created = datetime.now(timezone.utc)
    return created.strftime("%d %B %Y")


def _export_docx(doc, markdown: str) -> bytes:
    from docx import Document
    from docx.shared import Pt, RGBColor

    document = Document()
    styles = document.styles
    styles["Normal"].font.name = "Calibri"
    styles["Normal"].font.size = Pt(11)
    styles["Normal"].paragraph_format.space_after = Pt(6)
    styles["Normal"].paragraph_format.line_spacing = 1.15

    title_seen = False
    for kind, text in _lines(markdown):
        if kind == "h1" and not title_seen:
            heading = document.add_heading(text, level=0)
            for run in heading.runs:
                run.font.color.rgb = RGBColor(0x1B, 0x2A, 0x4A)
            meta = document.add_paragraph()
            run = meta.add_run(f"Generated {_doc_date(doc)}  |  Status: {doc.status}  |  {_mode_note(doc)}")
            run.italic = True
            run.font.size = Pt(9)
            run.font.color.rgb = RGBColor(0x55, 0x5F, 0x6E)
            title_seen = True
        elif kind in ("h1", "h2"):
            document.add_heading(text, level=1)
        elif kind == "h3":
            document.add_heading(text, level=2)
        elif kind == "h4":
            document.add_heading(text.replace("**", ""), level=3)
        elif kind == "bullet":
            para = document.add_paragraph(style="List Bullet")
            for segment, bold in _bold_segments(text):
                para.add_run(segment).bold = bold
            para.paragraph_format.space_after = Pt(3)
            para.paragraph_format.left_indent = Pt(18)
        elif kind == "code":
            para = document.add_paragraph()
            run = para.add_run(text)
            run.font.name = "Consolas"
            run.font.size = Pt(9)
            para.paragraph_format.space_after = Pt(2)
        else:
            para = document.add_paragraph()
            for segment, bold in _bold_segments(text):
                para.add_run(segment).bold = bold
    buf = io.BytesIO()
    document.save(buf)
    return buf.getvalue()


def _export_pdf(doc, markdown: str) -> bytes:
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import HRFlowable, Paragraph, SimpleDocTemplate, Spacer
    from xml.sax.saxutils import escape

    navy = colors.HexColor("#1B2A4A")
    grey = colors.HexColor("#555F6E")
    base = getSampleStyleSheet()
    styles = {
        "title": ParagraphStyle("DocTitle", parent=base["Title"], fontSize=20,
                                leading=24, textColor=navy, alignment=TA_LEFT,
                                spaceAfter=4),
        "meta": ParagraphStyle("Meta", parent=base["BodyText"], fontSize=9,
                               leading=12, textColor=grey, spaceAfter=2),
        "h2": ParagraphStyle("H2", parent=base["Heading1"], fontSize=14,
                             leading=17, textColor=navy, spaceBefore=14,
                             spaceAfter=6, keepWithNext=True),
        "h3": ParagraphStyle("H3", parent=base["Heading2"], fontSize=12,
                             leading=15, textColor=navy, spaceBefore=10,
                             spaceAfter=4, keepWithNext=True),
        "h4": ParagraphStyle("H4", parent=base["Heading3"], fontSize=10.5,
                             leading=13, textColor=navy, spaceBefore=8,
                             spaceAfter=3, keepWithNext=True),
        "p": ParagraphStyle("Body", parent=base["BodyText"], fontSize=10.5,
                            leading=15, spaceAfter=6),
        "bullet": ParagraphStyle("Bullet", parent=base["BodyText"], fontSize=10.5,
                                 leading=15, leftIndent=16, firstLineIndent=0,
                                 bulletIndent=6, spaceAfter=3),
        "code": ParagraphStyle("Code", parent=base["Code"], fontSize=8.5,
                               leading=11, leftIndent=12, spaceAfter=2),
    }

    def rich(text: str) -> str:
        return "".join(
            f"<b>{escape(seg)}</b>" if bold else escape(seg)
            for seg, bold in _bold_segments(text))

    story = []
    title_seen = False
    for kind, text in _lines(markdown):
        if kind == "h1" and not title_seen:
            story.append(Paragraph(escape(text), styles["title"]))
            story.append(Paragraph(
                escape(f"Generated {_doc_date(doc)}  |  Status: {doc.status}"),
                styles["meta"]))
            story.append(Paragraph(escape(_mode_note(doc)), styles["meta"]))
            story.append(Spacer(1, 3 * mm))
            story.append(HRFlowable(width="100%", thickness=0.7, color=navy))
            story.append(Spacer(1, 4 * mm))
            title_seen = True
        elif kind in ("h1", "h2"):
            story.append(Paragraph(escape(text), styles["h2"]))
        elif kind == "h3":
            story.append(Paragraph(escape(text.replace("**", "")), styles["h3"]))
        elif kind == "h4":
            story.append(Paragraph(escape(text.replace("**", "")), styles["h4"]))
        elif kind == "bullet":
            story.append(Paragraph(rich(text), styles["bullet"], bulletText="•"))
        elif kind == "code":
            story.append(Paragraph(escape(text), styles["code"]))
        else:
            story.append(Paragraph(rich(text), styles["p"]))

    def footer(canvas, _doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(grey)
        canvas.drawString(20 * mm, 12 * mm, "AI Business Analyst Assistant")
        canvas.drawRightString(A4[0] - 20 * mm, 12 * mm, f"Page {canvas.getPageNumber()}")
        canvas.restoreState()

    buf = io.BytesIO()
    SimpleDocTemplate(
        buf, pagesize=A4, title=doc.title,
        leftMargin=20 * mm, rightMargin=20 * mm,
        topMargin=18 * mm, bottomMargin=18 * mm,
    ).build(story, onFirstPage=footer, onLaterPages=footer)
    return buf.getvalue()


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
        return _export_docx(doc, markdown), (
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        ), f"{safe_title}.docx"
    if fmt == "pdf":
        return _export_pdf(doc, markdown), "application/pdf", f"{safe_title}.pdf"
    raise ValueError("format must be one of: docx, pdf, markdown, json")
