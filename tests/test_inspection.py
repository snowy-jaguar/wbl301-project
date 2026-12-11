"""Unit tests for the PDF structure inspector."""

from app.services import inspection


def test_describe_text_redacts_by_default():
    assert (
        inspection.describe_text("Example Widgets Ltd", False)
        == "<text: 19 chars, 1 line>"
    )
    assert inspection.describe_text("a\nb", False) == "<text: 3 chars, 2 lines>"


def test_describe_text_keeps_text_when_asked_and_ignores_blanks():
    assert (
        inspection.describe_text("Example Widgets Ltd", True) == "Example Widgets Ltd"
    )
    assert inspection.describe_text("  ", False) == ""
    assert inspection.describe_text(None, False) == ""


def test_summarise_metadata_redacts_identifying_fields():
    metadata = {
        "title": "Acme Ltd CE answers",
        "producer": "IASME portal",
        "author": "",
    }
    assert inspection.summarise_metadata(metadata, False) == {
        "title": "<text: 19 chars, 1 line>",
        "producer": "IASME portal",
    }


def test_describe_cell_keeps_question_id_but_redacts_the_rest():
    assert (
        inspection.describe_cell("A2.4 End user devices", False)
        == "A2.4 <text: 16 chars, 1 line>"
    )
    assert inspection.describe_cell("A2.4", False) == "A2.4"
    assert (
        inspection.describe_cell("15x Windows 11", False) == "<text: 14 chars, 1 line>"
    )


def test_question_id_key_sorts_numerically():
    ids = ["A2.10", "A10.1", "A2.9", "A2.4.1"]
    assert sorted(ids, key=inspection.question_id_key) == [
        "A2.4.1",
        "A2.9",
        "A2.10",
        "A10.1",
    ]


def test_describe_table_counts_rows_columns_and_question_ids():
    rows = [["A1.1 Organisation name", "Acme Ltd"], ["Notes", None, "extra"]]
    table = inspection.describe_table(rows, (10.04, 20, 300, 400), False)
    assert table["rows"] == 2
    assert table["columns"] == 3
    assert table["question_ids"] == ["A1.1"]
    assert table["bbox"] == [10.0, 20, 300, 400]
    assert "Acme" not in str(table)


def test_inspect_pdf_describes_the_generated_report(answer_pdf):
    report = inspection.inspect_pdf(answer_pdf)
    assert report["page_count"] == 1
    assert report["question_ids"] == ["A1.1", "A2.4", "A2.7", "A2.9", "A5.1"]
    [table] = report["pages"][0]["tables"]
    assert (table["rows"], table["columns"]) == (5, 2)
    assert len(report["fingerprint"]) == 12


def test_inspect_pdf_redacts_answers_unless_asked(answer_pdf):
    assert "Example Widgets" not in str(inspection.inspect_pdf(answer_pdf))
    assert "Example Widgets" in str(
        inspection.inspect_pdf(answer_pdf, include_text=True)
    )


def _report(fingerprint, question_ids, columns, producer="IASME"):
    return {
        "fingerprint": fingerprint,
        "page_count": 1,
        "metadata": {"producer": producer},
        "question_ids": question_ids,
        "pages": [{"tables": [{"columns": columns}]}],
    }


def _batch():
    return [
        _report("aaa", ["A1.1", "A2.4"], 2),
        _report("bbb", ["A1.1", "A2.4"], 2),
        _report("ccc", ["A1.1"], 3, producer="Other"),
        _report("ddd", [], 3),
    ]


def test_compare_reports_counts_layouts_and_producers():
    summary = inspection.compare_reports(_batch())
    assert summary["pdf_count"] == 4
    assert summary["table_columns"] == {"2": 2, "3": 2}
    assert summary["producers"] == {"? / IASME": 3, "? / Other": 1}


def test_compare_reports_lists_missing_question_ids():
    summary = inspection.compare_reports(_batch())
    assert summary["question_id_frequency"] == {"A1.1": 3, "A2.4": 2}
    assert summary["missing_common_ids"] == {"ccc": ["A2.4"], "ddd": ["A1.1", "A2.4"]}
    assert summary["no_question_ids"] == ["ddd"]
