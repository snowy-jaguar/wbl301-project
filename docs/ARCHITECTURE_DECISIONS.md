# Architecture Decisions

Short records of why the project is shaped the way it is. Add a new entry
rather than editing an old one when a decision changes.

## ADR-001: PyMuPDF for PDF extraction, not Docling (2026-11-30)

**Context.** The proposal listed Docling as a candidate for layout-aware
extraction. It was a suggestion, not a requirement. The SecFormatters
project already contains a working extractor for IASME/Pervade answer
reports, built on PyMuPDF's `find_tables()`.

**Decision.** Port the SecFormatters extractor and keep PyMuPDF.

**Consequences.**
- A proven baseline is available from day one.
- Docling remains an option to evaluate against this baseline if
  scanned or unusual PDFs defeat table detection.
- PyMuPDF is AGPL-licensed. That is acceptable for an internal tool
  that is not distributed, but would need reviewing before any wider release.

## ADR-002: Pin PyMuPDF below 2.0 (2026-11-30)

**Context.** With PyMuPDF 2.2, `find_tables()` on a ruled two-column
table returned an extra empty middle column and split multi-line cells
into separate rows. Answers therefore landed in the wrong cell and nothing
was extracted. The 1.27/1.28 line returns the expected two cells.

**Decision.** Constrain the dependency to `pymupdf>=1.27.2.3,<2`.

**Consequences.** Before lifting the pin, re-run the test suite. The
generated-PDF tests in `tests/test_extraction_pdf.py` reproduce the
problem. If 2.x is needed, adapt the extractor to its table model.

## ADR-003: Flat `app/` package with routers and services (2026-11-30)

**Context.** SecFormatters uses a `src/` layout because it has a plugin
registry of processors. This project is a single deployable service with
no plugin system.

**Decision.** Use a flat `app/` package. `create_app()` builds the
application and an `AppContext` on `app.state`. Routers only handle HTTP,
and logic lives in `services/`, so the extractor can be used from scripts
and tests without the web layer.

**Consequences.** If a registry of rule sets or output formats appears
later, revisit the `src/` layout then.
