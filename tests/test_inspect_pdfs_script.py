"""Smoke tests for the batch inspection CLI."""

import pytest

from scripts import inspect_pdfs


def test_find_pdfs_expands_folders_recursively(tmp_path):
    (tmp_path / "sub").mkdir()
    for name in ("a.pdf", "notes.txt", "sub/B.PDF"):
        (tmp_path / name).write_bytes(b"")
    assert inspect_pdfs.find_pdfs([tmp_path]) == [
        tmp_path / "a.pdf",
        tmp_path / "sub" / "B.PDF",
    ]
    with pytest.raises(FileNotFoundError):
        inspect_pdfs.find_pdfs([tmp_path / "missing"])
