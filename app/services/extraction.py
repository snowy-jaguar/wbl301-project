"""Extract Cyber Essentials answers from IASME/Pervade answer-report PDFs.

Ported from the SecFormatters CE+ assessment module. Answers are read from
the report's two-column tables, where the first cell starts with a question
ID such as ``A2.4`` and the second cell holds the client's answer.
"""

import re

import pymupdf

# ── Raw extraction ─────────────────────────────────────────────────────────

_QUESTION_ID_RE = re.compile(r"^(A\d+(?:\.\d+)+)\s")
_REPORT_DATE_RE = re.compile(r"Report\s+date:\s*(\d{1,2})[/\-](\d{1,2})[/\-](\d{4})")


def extract_answers(pdf_bytes: bytes) -> tuple[dict[str, str], str | None]:
    """Return ``(question_id -> answer, report_date_iso)`` from a CE answer PDF."""
    answers: dict[str, str] = {}
    report_date: str | None = None

    with pymupdf.open(stream=pdf_bytes, filetype="pdf") as doc:
        for page_num, page in enumerate(doc):
            # The report date appears as free text on the first two pages
            if page_num < 2 and report_date is None:
                m = _REPORT_DATE_RE.search(page.get_text())
                if m:
                    day, month, year = (
                        m.group(1).zfill(2),
                        m.group(2).zfill(2),
                        m.group(3),
                    )
                    report_date = f"{year}-{month}-{day}"

            for table in page.find_tables():
                for row in table.extract():
                    if not row or len(row) < 2:
                        continue
                    label = str(row[0] or "").strip()
                    answer = str(row[1] or "").strip()
                    m = _QUESTION_ID_RE.match(label)
                    if m and answer:
                        answers[m.group(1)] = answer

    return answers, report_date
