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
