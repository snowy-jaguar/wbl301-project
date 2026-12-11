"""Inspect a batch of answer-report PDFs and summarise how their layouts differ.

Writes one JSON file per PDF plus summary.json to the output folder.
Answers and identifying metadata are redacted unless --include-text is
given, and full-text output is refused inside the repository. Filenames are
never written: each PDF is identified by a content fingerprint, and the
fingerprint-to-filename list is only printed to the console.

Usage:
  uv run python -m scripts.inspect_pdfs ~/client-pdfs --out ~/pdf-structure
  uv run python -m scripts.inspect_pdfs a.pdf b.pdf --out ~/pdf-structure --include-text
"""

import argparse
from pathlib import Path

import msgspec

from app.core.context import AppContext
from app.services.inspection import compare_reports, inspect_pdf


def find_pdfs(paths: list[Path]) -> list[Path]:
    """Expand folders (recursively) into the PDF files they contain."""
    pdfs = []
    for path in paths:
        if path.is_dir():
            pdfs.extend(
                sorted(p for p in path.rglob("*") if p.suffix.lower() == ".pdf")
            )
        elif path.is_file():
            pdfs.append(path)
        else:
            raise FileNotFoundError(f"{path} does not exist")
    return pdfs


def write_json(path: Path, data: dict) -> None:
    path.write_bytes(msgspec.json.format(msgspec.json.encode(data), indent=2) + b"\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("paths", nargs="+", type=Path, help="PDF files or folders")
    parser.add_argument(
        "--out", type=Path, required=True, help="folder for JSON output"
    )
    parser.add_argument(
        "--include-text",
        action="store_true",
        help="keep answers and metadata (local use only)",
    )
    args = parser.parse_args()

    out = args.out.expanduser().resolve()
    repo = AppContext().base_dir
    if args.include_text and out.is_relative_to(repo):
        parser.error(f"--include-text output must be outside the repository ({repo})")
    out.mkdir(parents=True, exist_ok=True)

    reports = []
    for pdf in find_pdfs(args.paths):
        try:
            report = inspect_pdf(pdf.read_bytes(), include_text=args.include_text)
        except Exception as exc:  # one unreadable PDF shouldn't stop the batch
            print(f"  skipped       {pdf}: {exc}")
            continue
        write_json(out / f"{report['fingerprint']}.json", report)
        reports.append(report)
        print(f"  {report['fingerprint']}  {len(report['question_ids']):>3} IDs  {pdf}")

    summary = compare_reports(reports)
    write_json(out / "summary.json", summary)
    print(f"\nInspected {summary['pdf_count']} PDFs -> {out}")
    print(f"  table widths (columns: tables): {summary['table_columns']}")
    print(f"  PDFs missing common question IDs: {len(summary['missing_common_ids'])}")
    print(f"  PDFs with no question IDs: {len(summary['no_question_ids'])}")


if __name__ == "__main__":
    main()
