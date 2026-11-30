"""Unit tests for the free-text answer parsers."""

import pytest

from app.services import extraction


@pytest.mark.parametrize(
    ("total", "expected"),
    [(0, 0), (1, 1), (5, 2), (6, 3), (20, 4), (61, 5)],
)
def test_required_sample(total, expected):
    assert extraction.required_sample(total) == expected
