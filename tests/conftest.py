"""Shared fixtures. All PDFs are generated here: never commit real client reports."""

import pymupdf
import pytest
from fastapi.testclient import TestClient

from app.main import create_app

# A synthetic answer report: (question label, answer)
SAMPLE_ROWS = [
    ("A1.1 Organisation name", "Example Widgets Ltd"),
    ("A2.4 End user devices", "15x Windows 11 Pro 24H2\n2 x Apple macOS 15 Sequoia"),
    ("A2.7 Networks", "Office LAN at Plymouth for staff"),
    ("A2.9 Cloud services", "Microsoft 365, Xero"),
    ("A5.1 Unmapped question", "Yes"),
]


def _make_answer_pdf(rows: list[tuple[str, str]]) -> bytes:
    """Draw a ruled two-column table, like the IASME report, onto one page."""
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((50, 40), "Report date: 3/11/2026")
    top, row_h, left, mid, right = 60, 60, 50, 230, 560
    bottom = top + len(rows) * row_h
    for x in (left, mid, right):
        page.draw_line((x, top), (x, bottom))
    for i in range(len(rows) + 1):
        page.draw_line((left, top + i * row_h), (right, top + i * row_h))
    for i, (label, answer) in enumerate(rows):
        y0, y1 = top + i * row_h, top + (i + 1) * row_h
        page.insert_textbox(
            pymupdf.Rect(left + 4, y0 + 4, mid - 4, y1), label, fontsize=9
        )
        page.insert_textbox(
            pymupdf.Rect(mid + 4, y0 + 4, right - 4, y1), answer, fontsize=9
        )
    data = doc.tobytes()
    doc.close()
    return data


@pytest.fixture
def answer_pdf() -> bytes:
    return _make_answer_pdf(SAMPLE_ROWS)


@pytest.fixture
def client(tmp_path, monkeypatch) -> TestClient:
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("LOG_DIR", str(tmp_path / "logs"))
    with TestClient(create_app()) as test_client:
        yield test_client
