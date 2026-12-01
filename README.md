# wbl301-assessor-helper

An internal tool that extracts client answers from IASME/Pervade Cyber
Essentials answer-report PDFs and structures them for assessor review.
Built for the WBL301 Work-Based Learning Synoptic Project.

The tool supports the assessor and does not replace them. It never makes a
certification decision.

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
  routers/             HTTP only: health, extraction upload
  services/            business logic: PDF extraction and answer parsing
scripts/               developer CLIs
tests/                 smoke and unit tests on generated PDFs
docs/                  design decisions
```

## Logging

Logs go to the console and, as JSON Lines, to `logs/app.log.jsonl`. Set
`LOG_LEVEL` and `LOG_DIR` to change the level and location (see
`.env.example`).

## Data handling

Real assessment PDFs contain client information. They **must not be
committed**. Keep any local samples in `samples/private/`, which is
gitignored. The test suite generates its own synthetic PDFs.

## Further reading

- [Architecture decisions](docs/ARCHITECTURE_DECISIONS.md)
