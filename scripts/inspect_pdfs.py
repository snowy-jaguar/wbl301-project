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


def main() -> None:
    raise NotImplementedError


if __name__ == "__main__":
    main()
