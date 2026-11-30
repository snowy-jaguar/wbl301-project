"""Extraction from a generated PDF, end to end through the service layer."""

from app.services import extraction


def test_extract_answers_reads_table_rows_and_report_date(answer_pdf):
    answers, report_date = extraction.extract_answers(answer_pdf)
    assert report_date == "2026-11-03"
    assert answers["A1.1"] == "Example Widgets Ltd"
    assert answers["A2.4"].splitlines() == [
        "15x Windows 11 Pro 24H2",
        "2 x Apple macOS 15 Sequoia",
    ]
    assert set(answers) == {"A1.1", "A2.4", "A2.7", "A2.9", "A5.1"}
