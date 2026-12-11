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
