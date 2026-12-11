"""Describe the layout of answer-report PDFs without exposing client data.

Used to compare real IASME/Pervade reports and improve extraction. By
default every piece of text is replaced by a short description, except
question IDs (standard IASME labels such as ``A2.4``). Pass
``include_text=True`` only when the output stays on the machine that
holds the PDFs.
"""

import hashlib
from collections import Counter

import pymupdf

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


# ── Layout ─────────────────────────────────────────────────────────────────


def _round_box(box) -> list[float]:
    return [round(v, 1) for v in box]


def describe_table(rows: list[list[str | None]], bbox, include_text: bool) -> dict:
    """Summarise one table: size, position, question IDs and redacted cells."""
    question_ids = []
    for row in rows:
        if row and (m := QUESTION_ID_RE.match(str(row[0] or "").strip() + " ")):
            question_ids.append(m.group(1))
    return {
        "bbox": _round_box(bbox),
        "rows": len(rows),
        "columns": max((len(row) for row in rows), default=0),
        "question_ids": question_ids,
        "cells": [[describe_cell(cell, include_text) for cell in row] for row in rows],
    }


def describe_page(page: pymupdf.Page, include_text: bool) -> dict:
    """Summarise one page: size, text blocks, ruled lines, images and tables."""
    return {
        "number": page.number + 1,
        "size": [round(page.rect.width, 1), round(page.rect.height, 1)],
        "rotation": page.rotation,
        "text_blocks": len(page.get_text("blocks")),
        "drawings": len(page.get_drawings()),
        "images": len(page.get_images()),
        "tables": [
            describe_table(table.extract(), table.bbox, include_text)
            for table in page.find_tables()
        ],
    }


def inspect_pdf(pdf_bytes: bytes, include_text: bool = False) -> dict:
    """Describe a whole PDF. Identified by a content hash, never its filename."""
    with pymupdf.open(stream=pdf_bytes, filetype="pdf") as doc:
        pages = [describe_page(page, include_text) for page in doc]
        metadata = summarise_metadata(doc.metadata, include_text)

    question_ids = {
        qid
        for page in pages
        for table in page["tables"]
        for qid in table["question_ids"]
    }
    return {
        "fingerprint": hashlib.sha256(pdf_bytes).hexdigest()[:12],
        "page_count": len(pages),
        "metadata": metadata,
        "question_ids": sorted(question_ids, key=question_id_key),
        "pages": pages,
    }


# ── Batch comparison ───────────────────────────────────────────────────────


def _counts(values) -> dict[str, int]:
    return {str(key): count for key, count in sorted(Counter(values).items(), key=str)}


def compare_reports(reports: list[dict]) -> dict:
    """Summarise how a batch of inspected PDFs differ from each other.

    A question ID counts as "common" when at least half the PDFs contain it;
    each PDF lacking a common ID is listed under ``missing_common_ids``.
    """
    seen = Counter(qid for report in reports for qid in report["question_ids"])
    common = {qid for qid, count in seen.items() if count * 2 >= len(reports)}

    missing = {}
    for report in reports:
        if gaps := common - set(report["question_ids"]):
            missing[report["fingerprint"]] = sorted(gaps, key=question_id_key)

    return {
        "pdf_count": len(reports),
        "producers": _counts(
            f"{r['metadata'].get('creator', '?')} / {r['metadata'].get('producer', '?')}"
            for r in reports
        ),
        "page_counts": _counts(r["page_count"] for r in reports),
        "table_columns": _counts(
            table["columns"]
            for r in reports
            for page in r["pages"]
            for table in page["tables"]
        ),
        "question_id_frequency": {
            qid: seen[qid] for qid in sorted(seen, key=question_id_key)
        },
        "missing_common_ids": missing,
        "no_question_ids": [r["fingerprint"] for r in reports if not r["question_ids"]],
    }
