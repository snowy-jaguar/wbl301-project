"""Describe the layout of answer-report PDFs without exposing client data.

Used to compare real IASME/Pervade reports and improve extraction. By
default every piece of text is replaced by a short description, except
question IDs (standard IASME labels such as ``A2.4``). Pass
``include_text=True`` only when the output stays on the machine that
holds the PDFs.
"""


# ── Redaction ──────────────────────────────────────────────────────────────


def describe_text(text: str | None, include_text: bool) -> str:
    """Return the text itself, or a placeholder giving only its size."""
    text = (text or "").strip()
    if include_text or not text:
        return text
    lines = len(text.splitlines())
    return f"<text: {len(text)} chars, {lines} line{'s' if lines != 1 else ''}>"
