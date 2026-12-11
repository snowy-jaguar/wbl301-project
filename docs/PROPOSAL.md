# WBL301 Proposal Brief

_As sent to my university supervisor and employer in October 2026._

**Project title:** Cyber Essentials Assessment Workflow Assistant

In a recent 1-to-1 catchup with my manager, we discussed possible WBL301 project directions. The topics included Cyber Essentials assessment workflows, assessment data processing, vulnerability management reporting, client feedback and remediation support, process automation, and security/client-data restrictions.

This builds on my earlier WBL work. WBL103 looked at a broad security assessment/process automation idea, while WBL203 narrowed this into the SecFormatters CSV/report-formatting tool. For WBL301, I want to broaden the work again, but keep it focused on one real business workflow rather than trying to cover every automation opportunity.

The proposed focus is Cyber Essentials assessment processing. Assessors currently review client answers from IASME-generated PDF outputs, compare them against internal marking standards, and identify where feedback or remediation guidance is needed. These PDFs are awkward to process manually, so there is an opportunity to reduce repetitive work and improve consistency while keeping assessor judgement in control.

I propose to build and evaluate an internal tool that extracts Cyber Essentials client answers from IASME-style PDFs, structures them into a usable format, and compares them against internal marking standards. Clear answers would be handled using deterministic matching rules. Unclear or unusual answers would be flagged for assessor review, with AI used only as a fallback to suggest an interpretation or explain why review is needed. The system would not approve clients or replace assessor judgement.

**Aim:** To develop and evaluate a secure internal tool that improves Cyber Essentials assessment processing by extracting client answers, comparing them with marking standards, and flagging uncertain answers for assessor review.

**Initial objectives:**

1. Map the current Cyber Essentials assessment workflow.
2. Design a structured format for questions, answers, standards, confidence levels, and review outcomes.
3. Build a PDF extraction and answer-structuring process.
4. Implement rule-based matching against internal standards.
5. Prototype AI-assisted review for answers normal logic cannot handle reliably.
6. Evaluate extraction accuracy, matching usefulness, time saving, assessor usefulness, and secure data handling.

The project scope excludes automatic certification decisions, full IASME portal integration, production rollout, and replacing assessor judgement. The main risks are client-data handling, unreliable PDF extraction, over-trusting AI output, and scope growth. These would be managed using anonymised or synthetic data where possible, validation against checked samples, advisory-only AI, and a clearly limited prototype.
