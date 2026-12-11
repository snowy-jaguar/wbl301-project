"""Describe the layout of answer-report PDFs without exposing client data.

Used to compare real IASME/Pervade reports and improve extraction. By
default every piece of text is replaced by a short description, except
question IDs (standard IASME labels such as ``A2.4``). Pass
``include_text=True`` only when the output stays on the machine that
holds the PDFs.
"""

from app.services.extraction import QUESTION_ID_RE

# ── Redaction ──────────────────────────────────────────────────────────────

# Metadata fields that can hold client names; the rest describe the software
REDACTED_METADATA = frozenset({"title", "author", "subject", "keywords"})


def describe_text(text: str | None, include_text: bool) -> str:
    """Return the text itself, or a placeholder giving only its size."""
    text = (text or "").strip()
    if include_text or not text:
        return text
    lines = len(text.splitlines())
    return f"<text: {len(text)} chars, {lines} line{'s' if lines != 1 else ''}>"


def summarise_metadata(metadata: dict | None, include_text: bool) -> dict[str, str]:
    """Keep producer/creator details; describe fields that may name a client."""
    summary = {}
    for key, value in (metadata or {}).items():
        if not value:
            continue
        if key in REDACTED_METADATA:
            summary[key] = describe_text(value, include_text)
        else:
            summary[key] = str(value)
    return summary


def describe_cell(text: str | None, include_text: bool) -> str:
    """Describe a table cell, keeping a leading question ID visible."""
    text = (text or "").strip()
    if include_text:
        return text
    m = QUESTION_ID_RE.match(text + " ")
    if not m:
        return describe_text(text, False)
    rest = describe_text(text[m.end() :], False)
    return f"{m.group(1)} {rest}".strip()


def question_id_key(question_id: str) -> tuple[int, ...]:
    """Sort key so that A2.10 comes after A2.9."""
    return tuple(int(part) for part in question_id[1:].split("."))
