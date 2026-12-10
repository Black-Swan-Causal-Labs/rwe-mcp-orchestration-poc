# Sanitization, copyright and redistribution

The stage folders under `stages/` were produced from the project workspace in two scripted passes, both committed so the process is auditable:

1. [`scripts/sanitize_export.py`](../scripts/sanitize_export.py) → log [sanitization_report.json](sanitization_report.json): excludes the article and supplement, omits third-party abstracts, scrubs paths, e-mails and platform identifiers.
2. [`scripts/dedupe_quotes.py`](../scripts/dedupe_quotes.py) → log [dedupe_report.json](dedupe_report.json): keeps verbatim article excerpts only in canonical files and replaces every other copy with a pointer.

No verdict, judgement, status, timing or error text was changed. [`scripts/verify_claims.py`](../scripts/verify_claims.py) re-checks every headline figure against the sanitized logs.

## 1. Not redistributed

The article (Ljungberg et al. 2026) and its supplement are licensed **CC BY-NC-ND 4.0**. They are linked, not copied:

| Excluded | Why |
|---|---|
| `01-pubmed/fulltext.PMC13341337.txt`, `01-pubmed/raw/get_full_text_article.PMC13341337.json` | Full article text |
| `01-pubmed/supplements/DOM-28-7367-s001.docx`, `02-target/supplement.DOM-28-7367-s001.txt` | Supplement |
| `02-target/scaffold/scaffold_user_content.txt`, `05-robins/inputs/bundle_text.PMC13341337.txt` | Server-ingested article + supplement text |
| Full text inside two raw logs (`02-target/raw/01_parse_manuscript.json` request, `02-target/raw/02_assess_manuscript.json` response) | Replaced by a placeholder that keeps length and sha256, so recorded hashes stay checkable against your own copy |
| Abstracts of the 20 screened candidate articles (`01-pubmed/raw/get_article_metadata.screen20.json`) | Third-party copyright; titles, journals, DOIs and author names retained as bibliographic metadata |

## 2. Evidence quotations

Short verbatim quotations are retained because quote-level evidence is what the TARGET and ROBINS-I servers validate, and the verdicts cannot be audited without them. Measured on the TARGET verdicts: 90 quotations, median 19 words, longest 49 words, each a single sentence or table entry, together covering roughly a tenth of the article's text. ROBINS-I answers add 43 quotations across the six domains (4 to 10 per domain, longest 36 words).

To avoid duplicated reproduction, each quotation appears only in the files that are needed for traceability or reproduction:

| Stage | Canonical files (quotes kept) | Why |
|---|---|---|
| 1 | `article_record.json` | One quote in the agent-extracted record |
| 2 | `TARGET_checklist.PMC13341337.html`, `checklist_results.json`, `tte_spec.json`, `scaffold/rescore_6h.json` | Server artifact of record; structured verdicts; offset-anchored TTE spec handed to stage 3; the superseded 6h verdict (orchestrator intervention) |
| 4 | `ratified_inputs.json`, `ratified_inputs.md` | Verification of the treatment-contrast inconsistency (table titles) |
| 5 | `ROBINS-I_V2_report.UTI1y_ITT.html`, `inputs/submit_d1..6.json`, `inputs/specify_result.json`, `inputs/p1_confounders.json` | Server artifact of record; exact payloads needed to reproduce the server-computed judgements |

Everywhere else (raw request/response logs, session logs, provenance call arguments, scorer batches and answers), 1,655 verbatim excerpts were replaced by `[verbatim excerpt omitted here (N words); kept in …]`. Two base64-embedded renders (TARGET Word checklist, ROBINS HTML report) were replaced by their sha256. Two duplicate server renders of the stamped TARGET checklist (`.md` and `.docx`) were removed; their sha256 values are in `dedupe_report.json`, and the successful `render_checklist_docx` call remains in `02-target/raw/05_render_checklist_docx.json`.

**Consequence.** Raw logs are no longer byte-identical to what the servers received or returned; they are faithful in structure, status, timing and every non-quoted field. The canonical files above hold the quoted text.

## 3. Methodological instruments and server outputs

TARGET checklist wording and ROBINS-I V2 signalling questions appear in server outputs (`02-target/scaffold/scaffold_system_prompt.txt`, `02-target/raw/00_get_checklist.json`, `05-robins/raw/05_get_spec_full.json`, `05-robins/scoring/rubrics/`). The same text is distributed in the servers' public Apache-2.0 repositories; the instruments belong to their authors and are cited in the README. See [LICENSE-docs.md](../LICENSE-docs.md).

## 4. Other sanitization

- Sandbox paths rewritten: `/tmp/mcp` → `$MCP_HOME`, other temporary directories → `$WORKDIR`, the project-files mount → `stages/`, home directories → `$HOME`.
- E-mail addresses (author correspondence fields in PubMed metadata) → `[email redacted]`.
- Platform conversation and session identifiers removed. The repository's commit message carries the Claude Code session attribution link required for agent-authored commits.
- No credentials or tokens were used in the run; scans for API-key, GitHub-token and bearer patterns found none.
- One sentence in the investigator's message 02 was redacted at the investigator's request (marked in place); it named a publication excluded from selection for reasons unrelated to this experiment.
- The investigator appears by first name ("John") in approval and ratification records, with their agreement.
