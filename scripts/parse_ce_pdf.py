"""Run a CE answer PDF through the extractor and print what it finds.

Usage:
  uv run python -m scripts.parse_ce_pdf path/to/answers.pdf [--raw-only]
"""

import argparse
import json
from pathlib import Path

from app.services.extraction import (
    MAPPED_QUESTION_IDS,
    build_extraction,
    extract_answers,
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("pdf", type=Path, help="IASME/Pervade CE answer PDF")
    parser.add_argument(
        "--raw-only", action="store_true", help="skip structured output"
    )
    args = parser.parse_args()

    answers, report_date = extract_answers(args.pdf.read_bytes())

    print("=== RAW Q->A PAIRS ===")
    for qid, answer in sorted(answers.items()):
        print(f"  {qid}: {answer[:300]!r}")
    if not answers:
        print("  (none found - are there tables with question IDs like A1.1?)")
    if args.raw_only:
        return

    print(f"\n=== STRUCTURED (report_date={report_date!r}) ===")
    print(json.dumps(build_extraction(answers, report_date), indent=2))

    print("\n=== UNMAPPED QUESTION IDs ===")
    for qid in sorted(set(answers) - MAPPED_QUESTION_IDS):
        print(f"  {qid}: {answers[qid][:200]!r}")


if __name__ == "__main__":
    main()
