"""Render structured document content to Markdown.

Heading depth is capped at level 3 (###) so exported PDF and DOCX files
never contain raw "####" markdown artifacts.
"""
import json

MAX_LEVEL = 3


def _heading(level: int, text: str) -> str:
    return f"{'#' * min(level, MAX_LEVEL)} {text}"


def _render_value(value, level=2):
    lines = []
    if isinstance(value, dict):
        for key, val in value.items():
            heading = key.replace("_", " ").title()
            if isinstance(val, dict) and val:
                lines.append(_heading(level, heading))
                lines.append(_render_value(val, level + 1))
            elif isinstance(val, list) and val and isinstance(val[0], (dict, list)):
                lines.append(_heading(level, heading))
                lines.append(_render_value(val, level + 1))
            elif isinstance(val, list):
                lines.append(_heading(level, heading))
                for item in val:
                    lines.append(f"- {item}")
            elif val in ("", None, [], {}):
                lines.append(f"**{heading}:** Not specified.")
            else:
                lines.append(f"**{heading}:** {val}")
        return "\n\n".join(line for line in lines if line)
    if isinstance(value, list):
        for item in value:
            if isinstance(item, dict):
                title = item.get("title") or item.get("risk") or item.get("id") or "Item"
                prefix = f"{item.get('id')} - " if item.get("id") and item.get("title") else ""
                lines.append(_heading(level, f"{prefix}{title}"))
                skip = {"title"}
                if item.get("title"):
                    skip.add("id")
                if not item.get("title") and item.get("risk"):
                    skip.add("risk")
                rest = {k: v for k, v in item.items() if k not in skip}
                lines.append(_render_value(rest, level + 1))
            else:
                lines.append(f"- {item}")
        return "\n\n".join(line for line in lines if line)
    return str(value)


def content_to_markdown(content: dict) -> str:
    title = content.get("title", "Document")
    body = {k: v for k, v in content.items() if k != "title"}
    parts = [f"# {title}"]
    mermaid = body.pop("mermaid_flowchart", None)
    parts.append(_render_value(body))
    if mermaid:
        parts.append("## Process Flowchart (Mermaid)\n\n```mermaid\n" + str(mermaid) + "\n```")
    return "\n\n".join(p for p in parts if p).strip() + "\n"


def content_to_json_text(content: dict) -> str:
    return json.dumps(content, indent=2)
