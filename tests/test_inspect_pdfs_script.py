"""Smoke tests for the batch inspection CLI."""

import sys

import pytest

from scripts import inspect_pdfs


def _run(monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", ["inspect_pdfs", *map(str, args)])
    inspect_pdfs.main()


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


def test_full_text_output_is_refused_inside_the_repo(monkeypatch, answer_pdf, tmp_path):
    pdf = tmp_path / "answers.pdf"
    pdf.write_bytes(answer_pdf)
    repo_out = inspect_pdfs.AppContext().base_dir / "samples" / "private" / "out"
    with pytest.raises(SystemExit):
        _run(monkeypatch, pdf, "--out", repo_out, "--include-text")
    assert not repo_out.exists()
