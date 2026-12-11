# Technology Stack and Architecture Decisions

_First proposed in November 2026, before development started, and updated in December 2026 to match the code. The reasons for each change are in [ARCHITECTURE_DECISIONS.md](ARCHITECTURE_DECISIONS.md)._

## Current Stack

| Area | Technology | Purpose | Status |
|---|---|---|---|
| Application language | Python 3.13 | Core processing and application code. | In use |
| Web application | FastAPI and Uvicorn | Assessor-facing application and processing endpoints. | In use |
| PDF extraction | PyMuPDF (`find_tables()`) | Read the answer tables in IASME/Pervade reports. | In use, pinned below 2.0 (ADR-002) |
| Serialisation | msgspec | JSON output from the PDF structure inspector. | In use |
| Tooling | uv, ruff, pre-commit, pytest | Dependencies, linting, formatting and tests. | In use |
| Data processing | pandas | Clean, transform and structure extracted answers. | Not used so far; plain Python is enough |
| Application metadata | SQLAlchemy with SQLite | Store limited metadata and review status. | Planned, once review status needs storing |
| Interface | Jinja2 and lightweight JavaScript | Simple assessor review interface. | Planned |
| Runtime | Docker | Repeatable development and test environment. | Planned |
| Deployment | Azure or approved internal environment | Hosting after data-handling approval. | Deferred |
| AI-assisted review | None selected | Stretch-goal fallback (see below). | Deferred |

This adapts the modular Python architecture proposed for SecFormatters. The components remain separate so that the PDF extractor, answer mapping, matching rules, reviewer interface, and any future AI/ML experiment can be developed and evaluated independently.

## Changes From the Proposal

| Proposed | Now | Why |
|---|---|---|
| Docling | PyMuPDF | SecFormatters already extracts these reports with PyMuPDF, so extraction worked from the start (ADR-001). Docling is still an option for scanned PDFs. |
| pandas | Plain Python | Answers are short question/answer lists, so a dataframe adds nothing yet. |
| SecFormatters' `src/` layout | Flat `app/` package | One service with no plugins (ADR-003). |
| (not planned) | PDF structure inspector | Compares real report layouts without exposing client data (ADR-005). |

## Core Architecture

```mermaid
flowchart LR
    PDF[Assessment PDF] --> D[PyMuPDF table extraction]
    D --> M[Answer mapping and structured data]
    M --> R[Deterministic marking rules]
    R --> O[Assessor review output]
    O --> A[Assessor decision]
    R --> X[Uncertain answer flag]
    X --> A
    DB[(Review status - planned)] --- O
```

The PDF structure inspector sits beside extraction as developer tooling. It isn't part of the assessor workflow.

## AI/ML Decision Record

### Decision

The minimum deliverable will use deterministic rules and human assessor review. A learning algorithm or generative-AI interpretation component is not part of the core build. No model, provider, or external AI service has been selected.

If built, AI would act as a fallback in two places:

1. **PDF reading:** when the deterministic extractor can't parse a report's layout.
2. **Answer interpretation:** suggesting how to read a vague answer, to help choose the type of feedback.

In both cases the deterministic path runs first, and an assessor reviews every suggestion.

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

## Validation Work

1. **Done:** reused the SecFormatters PyMuPDF extractor instead of evaluating Docling (ADR-001). Tests run on generated PDFs.
2. Survey real report layouts with the PDF structure inspector, run on a work machine so client PDFs stay there.
3. Record extraction accuracy for question labels, answers, tables and reading order across those layouts.
4. Build the deterministic matching baseline and assessor-facing review output.
5. Confirm the data-handling constraints before choosing any AI tooling.
