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

## AI/ML Decision Record

### Decision

The minimum deliverable will use deterministic rules and human assessor review. A learning algorithm or generative-AI interpretation component is not part of the core build. No model, provider, or external AI service has been selected.

Docling may use layout, OCR, or table-recognition models to extract document structure. This is distinct from using AI to interpret answers or make assessment recommendations.

### Rationale

- The project can meet its aim through reliable extraction, structured data, rules-based matching, and clear human review.
- A learning algorithm needs a sufficiently large, representative, and appropriately handled labelled dataset. Its availability has not been established.
- Assessment answers can contain confidential client information, so any future AI processing needs an approved data-handling route before real data is used.
- Separating the optional experiment protects the core delivery schedule and gives a clear deterministic baseline for evaluation.

### Stretch-Goal Entry Criteria

The AI/ML experiment can start only when the core workflow works end to end and all of the following are available:

1. An approved dataset of anonymised or synthetic ambiguous-answer examples with assessor-reviewed expected outcomes.
2. Agreement on the permitted processing location and whether an external service may receive any data.
3. A written evaluation plan comparing the experiment with the deterministic baseline.
4. A design that keeps outputs advisory, records the reason or confidence, and always requires assessor review.

### Evaluation and Exit Criteria

The experiment should be evaluated for usefulness, agreement with assessor decisions, false reassurance, processing time, and data-handling suitability. It will not be incorporated into the main workflow if it cannot meet the agreed privacy, reliability, explainability, or human-review requirements. Its findings can instead be documented as future work.

## Immediate Validation Work

1. Test Docling on a small set of representative, manually checked PDF samples.
2. Record extraction accuracy for question labels, answers, tables, and reading order.
3. Build the deterministic matching baseline and assessor-facing review output.
4. Confirm the data-handling constraints before making any decision on AI/ML tooling.
