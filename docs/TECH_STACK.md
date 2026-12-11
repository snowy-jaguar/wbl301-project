# Technology Stack and Architecture Decisions

_As proposed in November 2026, before development started._

## Proposed Stack

| Area | Proposed technology | Purpose | Decision status |
|---|---|---|---|
| Application language | Python 3.13 | Core processing and application code. | Proposed |
| Web application | FastAPI and Uvicorn | Provide the assessor-facing application and processing endpoints. | Proposed |
| PDF extraction | Docling | Extract layout-aware text and tables from complex or scanned PDFs; use OCR where required. | Proposed; evaluate on representative samples |
| Data processing | pandas | Clean, transform, and structure extracted answers. | Proposed |
| Application metadata | SQLAlchemy with SQLite | Store limited operational metadata and review status during prototype work. | Proposed |
| Interface | Jinja2 and lightweight JavaScript | Render a simple assessor review interface. | Proposed |
| Runtime | Docker | Give development and testing a repeatable environment. | Proposed |
| Deployment | Azure or approved internal environment | Possible hosting route after data-handling approval. | Deferred |
| Automated decision support | No AI/ML technology selected | A stretch goal only, considered after the core workflow is complete. | Deferred |

This adapts the modular Python architecture proposed for SecFormatters. The components remain separate so that the PDF extractor, answer mapping, matching rules, reviewer interface, and any future AI/ML experiment can be developed and evaluated independently.

## Core Architecture

```mermaid
flowchart LR
    PDF[Assessment PDF] --> D[Docling extraction]
    D --> M[Answer mapping and structured data]
    M --> R[Deterministic marking rules]
    R --> O[Assessor review output]
    O --> A[Assessor decision]
    R --> X[Uncertain answer flag]
    X --> A
    DB[(Limited metadata and review status)] --- O
```
