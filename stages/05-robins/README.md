# Stage 5: ROBINS-I V2 (handoff)

**Result:** overall risk of bias is **Moderate**. This is not final: two reviewer-prior answers (1.1 and 4.3) are still waiting for human ratification, and the ROBINS-I V2 source is a draft. The result assessed is the 1-year UTI result, ITT, empagliflozin vs dapagliflozin, RR 0.98 (0.95 to 1.01). The pipeline chose this result; the authors did not designate it as primary.

| Domain | Judgement (server-computed) | Path |
|---|---|---|
| 1 Confounding (variant A, ITT) | Moderate | 1.1 WN, 1.3 N, 1.2 PY, 1.4 N |
| 2 Classification of interventions | Low | 2.1 Y, 2.4 N, 2.5 PN |
| 3 Selection of participants | Low | 3.1 Y, 3.2 N, 3.3 N |
| 4 Missing data | Low | 4.1 Y, 4.2 Y, 4.3 PY |
| 5 Measurement of outcome | Moderate | 5.1 PN, 5.2 Y, 5.3 WY |
| 6 Selection of reported result | Low | 6.1 NI, 6.2 to 6.4 PN |

**Ratification queue (John):**
- **1.1 WN.** All 14 P1 nodes are controlled by IPTW. Calendar year stays imbalanced (SMD 0.40). No magnitude is inferred from that imbalance, and the authors report stable UTI estimates across calendar strata. PY and SN are both defensible readings.
- **4.3 PY.** Only HbA1c and eGFR have missing values, at about 2 to 3%. A PN answer would open the 4.4 to 4.11 path.

**Who did what:** six scorer subagents (claude-opus-5-5, one per domain, with no server access) answered the signalling questions, which is what the server is designed to have the caller do. The orchestrator set B1=Y and B3=N. robins-i-mcp bound every quote, ran the absence search for 6.1 and **computed** every judgement. There were no overrides.

**Server:** robins-i-mcp 0.1.0 (PyPI), spec robins-i-v2-cohort-0.1.0, fingerprint sha256:da46a69afa13. All calls ran in one stdio session: 15 calls, 9 of which returned isError, with 1.7 s of server time in total.

**Key technical findings (details in provenance.json):**
- **E1:** `assess_result` always fails with "Output validation error". Its TypedDict output schema plus FastMCP fills absent keys with null, which then fails the server's own validation. This is the same bug class as TARGET render_checklist. As a result, the per-domain scaffold cannot be reached over MCP.
- **E2:** `submit_answers` fails the same way for every domain and for finalize. **State is still updated server-side**, but the caller never sees the per-domain judgement, any "incomplete" signal, evidence warnings or the stamped `record`.
- **Workarounds, all within MCP calls with no server code modified:** I used `get_spec(full)` and the `parse_document` cue survey as the rubric. Completion was confirmed via finalize (which raises if any domain is incomplete) and then `render_report`, which works and returned everything. `export_robvis` drew on session state.
- The bundle text was reconstructed out-of-band with the server's own ingest code (hash-verified) only so that quotes could be verbatim.
- The supplement went in as the original .docx with no conversion. `parse_pmcid` was not used because Europe PMC is blocked.
- No shared schema exists between the upstream outputs (TARGET spec, DAG Studio sets) and ROBINS inputs. P1 and `specify_result` were hand-mapped (T1, T2).

| File | What |
|---|---|
| ROBINS-I_V2_report.UTI1y_ITT.html | **Artifact of record**: the server's stamped report |
| judgements.json | Domain and overall judgements, paths, ratification queue, stamp |
| provenance.json | Versions, every call with timing and status, errors E1 and E2, workarounds W1 to W6, transformations T1 to T5 |
| robvis_ROBINS-I.csv | robvis export (V1 template; D4 deviations = NA; flagged not final) |
| raw/ | Full request and response for every call, plus session_log.json |
| inputs/ | P1, specify_result, submit payloads, bundle text (sha256 96ec4d42…) |
| scoring/ | Per-domain rubrics given to scorers, and the scorers' answers with notes |
| driver/ | mcp_repl.py (persistent session), call.py, server.json, diagnostics |
