# Architecture Decisions

Why the project is built the way it is. When a decision changes, add a new
entry instead of editing the old one.

## ADR-001: Use PyMuPDF instead of Docling (2026-11-30)

**Context:** The proposal suggested Docling. SecFormatters already extracts
IASME/Pervade answers using PyMuPDF's `find_tables()`.

**Decision:** Reuse the SecFormatters extractor.

**Consequences:**
- Extraction works from the start.
- Docling can still be compared if scanned PDFs break table detection.
- PyMuPDF is AGPL-licensed: fine for internal use, but check before
  distributing.

## ADR-002: Pin PyMuPDF below 2.0 (2026-11-30)

**Context:** In PyMuPDF 2.2, `find_tables()` adds an empty middle column to
a two-column table and splits multi-line cells into separate rows, so no
answers are extracted. Version 1.28 reads the table correctly.

**Decision:** Require `pymupdf>=1.27.2.3,<2`.

**Consequences:** Run the tests before removing the pin.
`tests/test_extraction_pdf.py` fails on 2.x, so it will show whether the
extractor needs changing.

## ADR-003: Flat `app/` package (2026-11-30)

**Context:** SecFormatters uses a `src/` layout because it loads processors
as plugins. This project is one service with no plugins.

**Decision:** Use a flat `app/` package. `create_app()` builds the app and
stores an `AppContext` on `app.state`. Routers handle HTTP only; the logic
is in `services/`.

**Consequences:** Scripts and tests can use the extractor without the web
layer. Move to `src/` if plugins are ever needed.

## ADR-004: Reuse the SecFormatters logging setup (2026-12-01)

**Context:** My other projects all log through a queue to the console and
a JSON Lines file. SecFormatters has the most complete version.

**Decision:** Port it to `app/core/logging_config.py`, taking the level and
folder from `AppContext` (`LOG_LEVEL`, `LOG_DIR`). The app stops the queue
listener on shutdown so no log lines are lost.

**Consequences:**
- Colours are only used when the terminal supports them.
- `logs/app.log.jsonl` keeps a structured copy of every log line. Treat it
  as sensitive if a message ever includes client data.

## ADR-005: Redact PDF structure output by default (2026-12-11)

**Context:** Improving extraction means studying real client PDFs, which
contain client names and answers. The output needs to be safe to keep and
to show in the report and demo video.

**Decision:** The inspector replaces all text with a size description,
except question IDs. Metadata that can name a client is redacted, files are
identified by a content hash instead of their name, and the upload route
never returns full text. Full text needs `--include-text` and an output
folder outside the repository.

**Consequences:**
- Redacted output can be shared and committed.
- Layout problems that depend on the wording of answers need a local
  `--include-text` run on the machine holding the PDFs.
- The inspector is developer tooling, not an assessor feature, so the
  upload route is only registered when `APP_ENV=development`.
