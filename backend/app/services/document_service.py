"""Document text extraction and source-grounded Q&A.

Demo mode uses extractive retrieval: the document is chunked into paragraphs,
chunks are scored by keyword overlap with the question, and the answer cites
the best excerpts. If nothing matches, the answer says the information is
missing instead of inventing it. With an OpenAI key, the same retrieved
excerpts ground the model answer.
"""
import io
import re
from ..config import get_settings

ALLOWED_TYPES = {"pdf", "docx", "txt"}
STOPWORDS = {"what", "does", "the", "about", "document", "say", "is", "are", "how",
             "when", "where", "who", "why", "and", "for", "with", "that", "this"}

def extract_text(filename: str, data: bytes) -> tuple[str, str]:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in ALLOWED_TYPES:
        raise ValueError("Only PDF, DOCX, and TXT files are supported.")
    if ext == "txt":
        return data.decode("utf-8", errors="replace"), ext
    if ext == "pdf":
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(data))
        return "\n\n".join((page.extract_text() or "") for page in reader.pages).strip(), ext
    from docx import Document
    doc = Document(io.BytesIO(data))
    parts = [p.text for p in doc.paragraphs if p.text.strip()]
    for table in doc.tables:
        for row in table.rows:
            parts.append(" | ".join(cell.text for cell in row.cells))
    return "\n\n".join(parts).strip(), ext

def _chunks(text: str) -> list[str]:
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks = []
    for para in paras:
        if len(para) <= 900:
            chunks.append(para)
        else:
            sentences = re.split(r"(?<=[.!?])\s+", para)
            buf = ""
            for sentence in sentences:
                if len(buf) + len(sentence) > 900 and buf:
                    chunks.append(buf.strip()); buf = sentence
                else:
                    buf += " " + sentence
            if buf.strip():
                chunks.append(buf.strip())
    return chunks

def _keywords(question: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", question.lower())
            if len(w) > 2 and w not in STOPWORDS}

def retrieve(text: str, question: str, top_k: int = 3) -> list[tuple[int, str]]:
    keywords = _keywords(question)
    scored = []
    for chunk in _chunks(text):
        words = set(re.findall(r"[a-z0-9]+", chunk.lower()))
        score = len(keywords & words)
        if score:
            scored.append((score, chunk))
    return sorted(scored, key=lambda x: -x[0])[:top_k]

def answer_question(text: str, question: str) -> dict:
    settings = get_settings()
    hits = retrieve(text, question)
    if not hits:
        return {
            "answer": "The uploaded document does not appear to contain information that answers this question. "
                      "No answer has been invented - please check the document or ask a question it covers.",
            "excerpts": [],
            "missing_information": [f"No passage in the document matches: {question}"],
            "demo_mode": settings.demo_mode,
            "grounded": False,
        }
    excerpts = [chunk for _, chunk in hits]
    if settings.demo_mode:
        answer = ("Based only on the uploaded document, the most relevant passages are cited below. "
                  "Key point: " + excerpts[0][:400])
        return {"answer": answer, "excerpts": excerpts, "missing_information": [],
                "demo_mode": True, "grounded": True}
    # OpenAI mode: ground the model strictly in retrieved excerpts.
    try:
        from openai import OpenAI
        client = OpenAI(api_key=settings.openai_api_key, timeout=60.0, max_retries=2)
        context = "\n\n---\n\n".join(excerpts)
        response = client.chat.completions.create(
            model=settings.openai_model, temperature=0.1,
            messages=[
                {"role": "system", "content": "Answer only from the provided excerpts. If they do not answer the question, say what is missing. Never invent facts."},
                {"role": "user", "content": f"Excerpts:\n{context}\n\nQuestion: {question}"},
            ])
        return {"answer": response.choices[0].message.content, "excerpts": excerpts,
                "missing_information": [], "demo_mode": False, "grounded": True}
    except Exception as exc:
        raise RuntimeError("The AI provider could not answer the question. Try again or enable DEMO_MODE.") from exc
