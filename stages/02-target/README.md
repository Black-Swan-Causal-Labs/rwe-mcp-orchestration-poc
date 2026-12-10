# Stage 2: TARGET MCP (handoff)

Paper: Ljungberg et al. 2026, Diabetes Obes Metab, PMID 42236297 / PMC13341337. Server: target-mcp 0.2.0 (commit 88f44bc, spec target-0.1.0), stdio in the cloud sandbox, one session.

**Result:** 39/39 leaves scored and accepted by the server. Stamp `TGT-73592AA95DAD`. 23 reported, 14 partial, 2 not reported (6g target-trial identifying assumptions; 17 ethics approval).

| File | What |
|---|---|
| TARGET_checklist.PMC13341337.html / .md / .docx | Server-stamped checklist (artifact of record) |
| checklist_results.json | Verdicts, rationales, resolved evidence spans, rollups |
| tte_spec.json | **For DAG Studio.** Eligibility, strategies, assignment, time zero, follow-up, outcomes, contrast, analysis, 49 confounders, DAG seed. Agent-structured (TARGET has no extraction tool), each field quote-anchored to the ingested text |
| supplement.DOM-28-7367-s001.txt | Supplement as text (human copy; the server parsed the .docx itself) |
| provenance.json | Versions, every call with timings, failures, transformations |
| raw/, scaffold/, driver/ | Raw tool outputs, scaffold prompt + batch verdicts, scripts |

Scoring is scaffold mode by design: Claude subagents (pinned claude-opus-5-5, 11 batches per the repo's fan-out skill) scored; the server validated quotes and stamped.

Flags for downstream:
- `render_checklist` fails (output-schema bug in 0.2.0, retried once). HTML/markdown/docx renders were obtained by other tools.
- Specified result is PROVISIONAL: 1-year ITT UTI RR 0.98 (0.95-1.01), empa vs dapa. The paper names no primary outcome. Contrast wording says dapa vs empa but the numbers are empa/dapa.
- Confounders are the author-reported PS set, not yet ratified (stage 4 / ROBINS gate P1). Calendar year remains imbalanced. BMI, lifestyle and SES are unmeasured.
