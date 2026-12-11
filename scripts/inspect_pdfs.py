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

from pathlib import Path

import msgspec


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
    raise NotImplementedError


if __name__ == "__main__":
    main()
