# Cyber Essentials Assessment Workflow Assistant

`wbl301-assessor-helper`: an internal tool that helps Cyber Essentials
assessors review client answers.

| | |
|---|---|
| **Module** | WBL301 Work-Based Learning Synoptic Project |
| **Supervisor** | Ji-Jian Chin |
| **Status** | In development: PDF extraction works; matching against marking standards is next |

## Vision

Assessors check each client's Cyber Essentials answers against internal
marking standards. The answers arrive as IASME/Pervade PDF reports, which
are awkward to process by hand, so the work is repetitive and hard to keep
consistent.

This tool extracts the answers from those PDFs, compares them with the
marking standards using deterministic rules, and flags anything unclear for
an assessor to review. Routine checks get faster, leaving assessors more
time for the answers that need judgement.

The tool supports the assessor and does not replace them. It never makes a
certification decision.

## How it works

1. **Extract** *(working)*: read the answer tables from an uploaded report.
2. **Structure** *(working)*: key each answer by its question ID, such as
   `A2.4`. Break down device, network and cloud-service answers, and work out
   how many devices need sampling.
3. **Compare** *(next)*: check each answer against the marking standards
   with deterministic rules.
4. **Review** *(planned)*: show the assessor the results, explaining each
   classification and flagging uncertain answers.

AI is a stretch goal. If it's built, it will only be a fallback: reading
PDFs the extractor can't parse, and suggesting how to interpret vague
answers to help choose the right feedback. An assessor reviews every
suggestion.

## Quick start

Requires [uv](https://docs.astral.sh/uv/). uv installs Python 3.13 if needed.

```bash
make dev    # install dependencies and git hooks
make test   # run the test suite
make run    # start the dev server on http://localhost:8000
```

Interactive API docs are at `/docs` once the server is running.

To check what the extractor finds in a PDF without starting the server:

```bash
uv run python -m scripts.parse_ce_pdf path/to/answers.pdf
```

## Layout

```
app/
  main.py              create_app() factory and lifespan
  core/                AppContext, logging
  routers/             HTTP only: health, extraction and inspection uploads
  services/            business logic: PDF extraction, parsing and inspection
scripts/               developer CLIs
tests/                 smoke and unit tests on generated PDFs
docs/                  design decisions
```

## Inspecting PDF structure

To compare the layout of many answer reports, for example to find versions
the extractor doesn't handle:

```bash
uv run python -m scripts.inspect_pdfs ~/client-pdfs --out ~/pdf-structure
```

This writes one JSON file per PDF and a `summary.json` comparing them:
producers, page counts, table widths, and PDFs missing common question IDs.
Answers and identifying metadata are replaced with size descriptions, and
filenames only appear on the console. `--include-text` keeps the full text,
and is refused if the output folder is inside this repository.

`POST /inspection` returns the same redacted structure for one uploaded PDF.
It's developer tooling, so it's only available when `APP_ENV=development`.

## Logging

Logs go to the console and, as JSON Lines, to `logs/app.log.jsonl`. Set
`LOG_LEVEL` and `LOG_DIR` to change the level and location (see
`.env.example`).

## Data handling

Real assessment PDFs contain client information. They **must not be
committed**. Keep any local samples in `samples/private/`, which is
gitignored, or better, outside the repository altogether. The test suite
generates its own synthetic PDFs.

## Further reading

- [Project proposal](docs/PROPOSAL.md)
- [Technology stack](docs/TECH_STACK.md)
- [Architecture decisions](docs/ARCHITECTURE_DECISIONS.md)
