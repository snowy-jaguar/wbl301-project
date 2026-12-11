# WBL301 Proposal Brief

_First sent to my university supervisor and employer in October 2026, updated December 2026 (see [Changes](#changes-since-october-2026))._

**Project title:** Cyber Essentials Assessment Workflow Assistant

In a recent 1-to-1 catchup with my manager, we discussed possible WBL301 project directions. The topics included Cyber Essentials assessment workflows, assessment data processing, vulnerability management reporting, client feedback and remediation support, process automation, and security/client-data restrictions.

This builds on my earlier WBL work. WBL103 looked at a broad security assessment/process automation idea, while WBL203 narrowed this into the SecFormatters CSV/report-formatting tool. For WBL301, I want to broaden the work again, but keep it focused on one real business workflow rather than trying to cover every automation opportunity.

The proposed focus is Cyber Essentials assessment processing. Assessors currently review client answers from IASME-generated PDF outputs, compare them against internal marking standards, and identify where feedback or remediation guidance is needed. These PDFs are awkward to process manually, so there is an opportunity to reduce repetitive work and improve consistency while keeping assessor judgement in control.

I propose to build and evaluate an internal tool that extracts Cyber Essentials client answers from IASME-style PDFs, structures them into a usable format, and compares them against internal marking standards. Clear answers would be handled using deterministic matching rules. Unclear or unusual answers would be flagged for assessor review. The system would not approve clients or replace assessor judgement.

**Aim:** To develop and evaluate a secure internal tool that improves Cyber Essentials assessment processing by extracting client answers, comparing them with marking standards, and flagging uncertain answers for assessor review.

**Initial objectives:**

1. Map the current Cyber Essentials assessment workflow.
2. Design a structured format for questions, answers, standards, confidence levels, and review outcomes.
3. Build a PDF extraction and answer-structuring process.
4. Implement rule-based matching against internal standards.
5. Produce assessor-facing review output that explains classifications and flags uncertain answers.
6. Evaluate extraction accuracy, matching usefulness, time saving, assessor usefulness, and secure data handling.

**Stretch goal:** AI-assisted review, built only if the core workflow is complete and data-handling approval is in place. It would act as a fallback in two places: reading a PDF when the deterministic extractor can't parse its layout, and interpreting vague answers to help choose the right type of feedback. Its suggestions would be advisory, and an assessor would review every one.

The project scope excludes automatic certification decisions, full IASME portal integration, production rollout, and replacing assessor judgement. The main risks are client-data handling, unreliable PDF extraction, over-trusting AI output, and scope growth. These would be managed using anonymised or synthetic data where possible, validation against checked samples, advisory-only AI, and a clearly limited prototype.

## Changes since October 2026

- **AI-assisted review is a stretch goal** (December 2026). The original made it an objective. After discussing it with my supervisor and head of technical, it became a stretch goal with a fallback role, so the core tool doesn't depend on it.
- **Technology choices** are tracked in [TECH_STACK.md](TECH_STACK.md), with the reasons in [ARCHITECTURE_DECISIONS.md](ARCHITECTURE_DECISIONS.md).
