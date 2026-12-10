# Technical interoperability report

**Scope.** What worked, what did not, and what could improve when four independently developed MCP servers were composed into one conversationally orchestrated workflow. Every number here is recomputed by `scripts/compute_metrics.py` (output: [metrics.md](metrics.md)) or cited to a file under `stages/`. Observed findings (sections 1 to 6) are kept separate from proposed improvements (section 7), which were **not** implemented or tested.

## 1. Summary

| Question | Observed answer |
|---|---|
| Did every server connect at protocol level? | **Yes.** 3 local stdio servers + 1 remote connector. All local servers negotiated MCP `2025-11-25`; `tools/list` matched each README (11, 9, 9 tools). |
| Did the workflow run end to end on real MCP calls? | **Yes.** 52 pipeline tool calls across stages 1 to 5; every scientific output of record is a server response or server render. |
| Were all calls successful? | **No.** 38 returned successfully, 14 returned errors: 3 from a TARGET render defect, 2 deliberate DAG Studio limit tests, 9 from a ROBINS response-schema defect (7 of which still changed server state). |
| Could one server's output be fed to the next unchanged? | **No, never.** No native schema interoperability between stages. Every handoff needed agent-written transformation (22 logged). |
| Did the human checkpoint hold? | **Yes.** No ROBINS tool was called before the human's approval (02:10:40); the first ROBINS call was 02:12:39. |
| Was any MCP operation silently replaced by model reasoning? | **No** for operations the servers provide. Where a server has no tool for a step (DAG proposal, TTE spec extraction), the agent did it and labelled it agent output. |
| Was it code-free? | **No.** It was initiated and coordinated in natural language, but agents wrote 12 distinct driver, adapter or diagnostic scripts (section 5). |

## 2. Levels of interoperability (definitions used throughout)

1. **Protocol-level connectivity** – a client can launch or reach the server, complete `initialize`, list tools and get a valid response to a call.
2. **Agent-mediated interoperability** – output of server A reaches server B because an agent reads it, restructures it and writes B's arguments.
3. **Native schema interoperability** – output of A is a valid input to B with no transformation, because both share a schema.

| Handoff | Protocol | Agent-mediated | Native schema |
|---|---|---|---|
| PubMed → TARGET (`parse_manuscript`) | ✓ | ✓ (full text re-serialized to a file, header added) | Partial: plain text is accepted by any text parameter, but no structured fields carry over |
| PubMed → ROBINS (`parse_document`) | ✓ | ✓ | Partial (same) |
| TARGET → DAG Studio | ✓ | ✓ (T0–T8) | ✗ TARGET has no spec output; DAG Studio takes dagitty or `{nodes, edges}` only |
| DAG Studio → ROBINS | ✓ | ✓ (via review packet and P1 text) | ✗ ROBINS has no input slot for adjustment sets |
| Human review → ROBINS | n/a | ✓ (ratified_inputs.json → P1 + `specify_result`) | ✗ free-text `ratified_by` only |
| TARGET ↔ ROBINS text identity | ✓ | — | **Observed coincidence:** both servers ingested the article + supplement to the same `text_sha256` (`96ec4d42…`), so quote anchors are comparable across them. Neither server documents this as a contract. |

## 3. Execution results

| Stage | Server | Calls | OK | Errors | Server time | Error class |
|---|---|---|---|---|---|---|
| 0 | 3 local servers (smoke) | 5 | 5 | 0 | 175 ms | — |
| 1 | PubMed connector | 6 | 6 | 0 | ≤ 27.9 s (agent-measured upper bound) | 1 `ok_incomplete` (copyright tool returned no licence) |
| 2 | target-mcp 0.2.0 | 8 | 5 | 3 | 697 ms | `render_checklist` output validation (defect), incl. 2 retries |
| 3 | dagstudio-mcp 0.3.0 | 23 | 21 | 2 | 891 ms | 50-node limit, deliberate test |
| 5 | robins-i-mcp 0.1.0 | 15 | 6 | 9 | 1,717 ms | `assess_result` ×2 (no effect), `submit_answers` ×7 (**state updated**) |

Stage wall-clock time (thread start to report, from [`../workflow/timeline.json`](../workflow/timeline.json)): 3.1, 4.2, 6.3, 5.7 and 10.1 min for stages 0, 1, 2, 3 and 5. The whole run, from the stage 0 thread start to the ROBINS report, took 44.2 min, including 5.5 min waiting on the human checkpoint and under 1 min waiting for the supplement upload. MCP server time was a small fraction (3.3 s across 46 local calls); the rest was agent reasoning, scorer fan-out, scripting and file writing.

### Successful response vs state-changing error

This distinction matters for any orchestrator that treats `isError` as "nothing happened".

| Call | `isError` | Server state changed? | What the caller lost |
|---|---|---|---|
| TARGET `render_checklist` (×3) | true | No (read-only render) | The official 3-column view only |
| ROBINS `assess_result` (×2) | true | No | Per-domain scaffold: questions in play, cue hits, answer schema |
| ROBINS `submit_answers` domains 1–6 (×6) | true | **Yes**: answers stored, domain judgement computed | Per-domain judgement, `incomplete` signal, evidence warnings |
| ROBINS `submit_answers` finalize (×1) | true | **Yes**: assessment finalized | Stamped `record` object |

The ROBINS thread established that state had changed only indirectly: finalize raises a readable error if any domain is incomplete (it did not), and `render_report` then returned all six server-computed judgements.

## 4. Defects, workarounds and recovery

IDs refer to the stage provenance files. No server code was modified at any point.

| ID | Where | What happened | Recovery |
|---|---|---|---|
| Net-1 | Sandbox | Network policy blocked Europe PMC and PMC, so `parse_pmcid` (TARGET, ROBINS) could not be used and supplements could not be fetched | Full text via the PubMed connector; supplement link read in the human's browser (logged as a non-MCP step); human uploaded the `.docx` |
| PM-1 | PubMed connector | No tool returns supplement links; `get_copyright_status` reported `is_open_access=false`, licence null for a CC BY-NC-ND article | Recorded as `ok_incomplete`; licence read from PMC page |
| TG-1 | target-mcp 0.2.0 | `render_checklist` always fails: `Output validation error: None is not of type 'string'`. Cause diagnosed read-only: a `TypedDict(total=False)` return type yields an output schema whose absent keys FastMCP fills with `None` | 1 retry in a fresh session (both views, same error); stamped HTML/Markdown via `submit_scaffold_verdicts(report_formats=…)` and Word via `render_checklist_docx` |
| TG-2 | target-mcp | Section detection mis-split the PubMed plain-text layout (methods span 567 chars) | Recorded; affects only the "location" column |
| TG-3 | Orchestration | One scorer subagent wrongly said Table S1 was absent (leaf 6h) | Orchestrator re-dispatched that leaf; verdict unchanged (partial); both versions kept |
| DS-1 | dagstudio-mcp | 50-node cap rejects 49 covariates + exposure + outcome | Covariates grouped into 14 nodes (T1); human later required this limitation to be preserved |
| DS-2 | dagstudio-mcp | Results returned only as JSON text; `structuredContent` null on every call | Driver parses text as JSON (W2) |
| DS-3 | dagstudio-mcp | Path-list truncation on dense DAGs: `IDENT_NONE` with `unmeasured_confounding_present=false` and empty `open_backdoor_paths` (D1, D2) | Follow-up session on a pruned DAG surfaced the latent paths; sufficiency verdicts were exact throughout |
| DS-4 | dagstudio-mcp | `compute_bias` reports `overadjustment_detected=true` with an empty variable list (D3); `classify_effect_modification` returns one type per modifier (D4) | Recorded as caveats |
| RB-1 | robins-i-mcp 0.1.0 | `assess_result` always fails (same bug class as TG-1) | Rubric rebuilt from `get_spec(detail="full")` + `parse_document` cue survey, both real MCP calls |
| RB-2 | robins-i-mcp 0.1.0 | `submit_answers` always returns an error but mutates state | Finalize + `render_report` used as the completion check; `export_robvis` read session state |
| RB-3 | robins-i-mcp | Quotes must be verbatim substrings of the server's bundle text, which the API does not return | Bundle text rebuilt by importing the server's own ingest module in a separate process; hash-verified equal to the server's `text_sha256`; used only to give scorers exact text |
| CL-1 | Client | Shared driver crashed on the system `mcp` SDK 2.3.0 (`serverInfo` renamed) | Dedicated venv with `mcp` 1.30.0 |
| CL-2 | Client | In-process server state (TARGET cache, ROBINS assessment) dies with the process, but scoring happens outside the server | Drivers that hold one session open while subagents work (`mcp_session_wait.py`, `mcp_repl.py`) |
| AG-1 | Agent | DAG driver looked for the wrong key (`minimal_sets`) and skipped planned checks (B1) | Not re-run: the only minimal set equalled the already-checked paper set |

## 5. Agent-generated scripts and adapters

The experiment was conversational at the level of instruction and coordination. Execution still required code: 12 distinct Python scripts, all written by stage agents during the run (`stages/03-dagstudio/driver/mcp_session.py` is a copy of the stage 0 client; `stages/03-dagstudio/dag/dag_v1.R` and `dag_v1.py` were generated by DAG Studio's `generate_code` tool, not by an agent):

| Script | Stage | Purpose |
|---|---|---|
| `00-connectivity/probe.py`, `mcp_session.py` | 0 | Connectivity probe; batch MCP client with per-call logging |
| `02-target/driver/mcp_session_wait.py` | 2 | Holds one TARGET session open while scorer subagents work |
| `02-target/driver/build_spec.py`, `docx2txt.py` | 2 | Builds `tte_spec.json`; human-readable supplement text |
| `03-dagstudio/driver/build_inputs.py`, `run_stage.py` | 3 | Deterministic spec → DAG transformation; stage runner |
| `04-review/build_ratified.py` | 4 | Writes `ratified_inputs.json` from the human's message |
| `05-robins/driver/mcp_repl.py`, `call.py`, `rebuild_bundle_text.py` | 5 | Persistent session with a file queue; bundle-text rebuild for verbatim quotes |
| `05-robins/driver/diag_out_of_band.py` | 5 | Read-only diagnosis of the output-schema defect in a separate process; outputs discarded |

## 6. Information preservation across handoffs

Preserved: paper identifiers and text hash (`aa013cc6…` main text, `96ec4d42…` ingested bundle) from stage 1 to 5; the provisional result, the treatment-contrast inconsistency and the "no primary outcome" caveat from stage 1 through the review packet to the ROBINS `specify_result`; the 49 author covariates via an explicit 49→14 mapping file; calendar-year residual imbalance (SMD 0.40) from TARGET to DAG Studio to P1 to ROBINS 1.1.

Lost or degraded:
- **DAG Studio → ROBINS.** Adjustment-set verdicts reached ROBINS only as free text in the review packet and P1 rationale; no machine slot.
- **Granularity.** 49 covariates became 14 nodes (forced by DS-1) and then 14 strings in P1.
- **Structure from PubMed.** Tables arrived as tab-separated text; figures as captions only.
- **Human ratification identity.** ROBINS records ratification as a free-text `ratified_by` string; it cannot verify that a human ratified.

All 22 logged transformations: stage 1 (4, `01-pubmed/provenance.json`), stage 2 (4, `02-target/provenance.json`), stage 3 (T0–T8, `03-dagstudio/transformations.json`), stage 5 (T1–T5, `05-robins/provenance.json`).

## 7. Opportunities to improve (proposed, not tested)

For server developers:
1. Fix the `TypedDict(total=False)` output-schema pattern (TG-1, RB-1, RB-2), or return `structuredContent` that omits absent keys; add an integration test that calls every tool through an MCP client, not only in-process.
2. Never report `isError` after a state change; return the new state and a warning instead.
3. DAG Studio: populate `structuredContent`; compute latent-confounding flags from exact analysis, not the truncated path list; consider a higher node cap or grouped-node support.
4. Expose a shared, versioned **TTE specification schema** (eligibility, strategies, time zero, outcomes, estimand, confounders) that TARGET can emit and DAG Studio / ROBINS can consume.
5. Let ROBINS accept an adjustment-set artifact (e.g. DAG Studio's `check_overadjustment` result plus engine version) as structured context for domain 1.
6. Return the canonical ingested text (or a retrieval tool for it) so callers can quote verbatim without importing server internals; document the shared ingest hash as a contract.
7. A signed or platform-attested human-ratification token instead of free-text `ratified_by`.

For orchestration environments:
8. Allow project threads to mount local stdio servers as native tools, which would remove most driver scripts.
9. A shared allow-list for scholarly hosts (Europe PMC, PMC) in sandboxed runs.
10. Make coordinator-to-thread instructions exportable with the thread, for provenance.
