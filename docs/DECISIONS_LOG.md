# DeepDraft — Decisions Log

Implementation decisions for FYP-1. The approved proposal remains the authority for objectives.
Nothing here is supervisor-approved unless the Status column says so, with the date.

| ID | Date | Decision | Status |
|---|---|---|---|
| D-001 | 22 Nov 2026 | FYP-1 schedule compressed to 22 Nov – 14 Dec 2026. MVP scope unchanged; only dates moved. | Team decision |
| D-002 | 22 Nov 2026 | FYP-1 uses a hosted LLM behind the `LLMProvider` interface. LLaMA 3 (8B) + QLoRA fine-tuning moves to FYP-2 and plugs into the same interface. | Pending supervisor confirmation |
| D-003 | 22 Nov 2026 | FYP-1 scope: multi-platform generation, three language modes, experimental consistency score, save/edit/export, pilot dataset pipeline. Other proposal objectives stay in the FYP-2 plan. | Pending supervisor confirmation |
| D-004 | 25 Nov 2026 | Hosted LLM = Gemini API, model `gemini-3.5-flash-lite`, via the `google-genai` SDK, free tier. Only fictional demo brands and test briefs are sent (free-tier inputs may be used by Google). | Team decision |
| D-005 | 4 Dec 2026 | Feature freeze moved from Sat 5 Dec to Mon 7 Dec. Testing and documentation Tue 8 – Wed 9 Dec. Draft report to supervisor Wed 9 Dec (unchanged). | Proposed — confirm with team |
| D-006 | 3 Dec 2026 | Dataset plan open points sent to supervisor: (1) manual collection of public brand posts for FYP-1; (2) virality rule: account median ×2 vs top 20% per platform; (3) Cohen's Kappa on human labels, not on the rule-based virality label; (4) short example posts in the report. | Pending supervisor answer |
| D-007 | 5 Dec 2026 | `docs/evaluation/language_test_set.csv` holds 30 fictional briefs (10 per language mode). It drives the format-compliance pilot (Z12) and the human review sheet. Language-detector accuracy is measured against the human language label on those generated posts. | Proposed — confirm with team |
| D-008 | 5 Dec 2026 | Consistency score v0 follows `docs/SCORING_RUBRIC.md`, always labelled `experimental`. Validation against human labels is FYP-2. | Team decision |

When the supervisor answers, change the Status cell to "Approved by supervisor, <date>" or record her change.
