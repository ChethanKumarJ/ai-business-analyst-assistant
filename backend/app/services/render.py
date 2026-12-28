"""Render structured document content to Markdown."""
import json

def _render_value(value, level=2):
    lines = []
    if isinstance(value, dict):
        for key, val in value.items():
            heading = key.replace("_", " ").title()
            if isinstance(val, (dict, list)) and val and isinstance(val[0] if isinstance(val, list) else val, (dict, list)):
                lines.append(f"{'#' * level} {heading}")
                lines.append(_render_value(val, min(level + 1, 4)))
            elif isinstance(val, list):
                lines.append(f"{'#' * level} {heading}")
                for item in val:
                    lines.append(_render_value(item, level + 1) if isinstance(item, (dict, list)) else f"- {item}")
            elif isinstance(val, dict):
                lines.append(f"{'#' * level} {heading}")
                lines.append(_render_value(val, min(level + 1, 4)))
            else:
                lines.append(f"**{heading}:** {val}")
        return "\n\n".join(l for l in lines if l)
    if isinstance(value, list):
        for item in value:
            if isinstance(item, dict):
                title = item.get("title") or item.get("id") or item.get("risk") or "Item"
                prefix = f"{item.get('id')} - " if item.get("id") and item.get("title") else ""
                lines.append(f"{'#' * level} {prefix}{title}")
                rest = {k: v for k, v in item.items() if k not in ("title",)}
                lines.append(_render_value(rest, min(level + 1, 4)))
            else:
                lines.append(f"- {item}")
        return "\n\n".join(l for l in lines if l)
    return str(value)

def content_to_markdown(content: dict) -> str:
    title = content.get("title", "Document")
    body = {k: v for k, v in content.items() if k != "title"}
    parts = [f"# {title}"]
    # Mermaid definitions render as fenced code blocks.
    mermaid = body.pop("mermaid_flowchart", None)
    parts.append(_render_value(body))
    if mermaid:
        parts.append("## Process Flowchart (Mermaid)\n\n```mermaid\n" + str(mermaid) + "\n```")
    return "\n\n".join(p for p in parts if p).strip() + "\n"

def content_to_json_text(content: dict) -> str:
    return json.dumps(content, indent=2)
