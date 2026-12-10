# Stage 0: MCP server connectivity (2026-12-10, ~01:40 UTC)

**Result: all three servers connect over stdio in the Claude cloud sandbox, list their tools, and answer a harmless smoke call.** Nothing was assessed; no PubMed retrieval was done. No hosted endpoint or token was used.

| Server | Status | Repo commit | Package | Spec / engine version | MCP protocol | Tools | Smoke call(s) |
|---|---|---|---|---|---|---|---|
| TARGET (`target-mcp`) | Connected | `88f44bc` (2026-08-22) | 0.2.0 | `target-0.1.0`, 39 leaves, E&E pending | 2025-11-25 | 11 | `get_checklist` ok, 74 ms |
| DAG Studio analytical (`dagstudio-mcp`) | Connected | `ba5488d` (2026-11-12) | 0.1.0 | engine `0.3.0+ba5488d`, dagitty concordance 15/15 | 2025-11-25 | 9 | `validate_engine` 35/35 pass; `parse_dagitty`, `analyze_dag`, `check_overadjustment` ok |
| ROBINS-I V2 (`robins-i-mcp`) | Connected | `aee5a0b` (docs); server from PyPI | 0.1.0 | `robins-i-v2-cohort-0.1.0`, source 20 Nov 2025 **draft**, fingerprint `sha256:da46a69afa13` | 2025-11-25 | 9 | `get_spec` ok, 88 ms |

The two Python servers report `serverInfo.version = 1.30.0`. That is the FastMCP SDK version, not the package version.

## Tool inventory (full input schemas are in `*.manifest.json`)

- **TARGET:** get_checklist, parse_manuscript, parse_pmcid, assess_manuscript, submit_scaffold_verdicts, render_checklist, render_checklist_docx, render_checklist_html, aggregate_corpus, build_coding_sheet, validate_against_gold. This matches the README's "11 tools".
- **DAG Studio:** parse_dagitty, analyze_dag, check_overadjustment, get_canonical_example, validate_engine, generate_code, classify_effect_modification, simulate_data, compute_bias. This matches the README's 9.
- **ROBINS-I:** get_spec, parse_document, parse_pmcid, set_prespecified_confounders, specify_result, assess_result, submit_answers, render_report, export_robvis. This matches the README's 9.

## Launch recipes (reproduce in a fresh container)

Downstream threads run in their own containers, so they must re-clone. `/tmp` does not carry over between threads.

```bash
mkdir -p $MCP_HOME && cd $MCP_HOME
git clone https://github.com/Black-Swan-Causal-Labs/target-mcp    && git -C target-mcp checkout 88f44bc7dd4475beb015583e94b0ff17fa464611
git clone https://github.com/Black-Swan-Causal-Labs/dagstudio-mcp && git -C dagstudio-mcp checkout ba5488dad3a416ca2baaedfd79a20cb7527af1aa
(cd target-mcp && python3 -m venv .venv && .venv/bin/pip install -e .)
(cd dagstudio-mcp && npm ci && npm run build)        # Node >= 20
# ROBINS-I needs no install: uvx fetches robins-i-mcp==0.1.0 from PyPI
```

| Server | command | args |
|---|---|---|
| TARGET | `$MCP_HOME/target-mcp/.venv/bin/python` | `-m target_mcp.server` |
| DAG Studio | `node` | `$MCP_HOME/dagstudio-mcp/dist/index.js` |
| ROBINS-I | `uvx` | `robins-i-mcp==0.1.0` |

**How to drive them.** This thread cannot mount the servers as native tools. Instead it uses a real MCP client: the official `mcp` Python SDK over stdio JSON-RPC. `mcp_session.py` runs a list of tool calls in **one** session and logs each call's arguments, response, timestamp and elapsed time. That log is the provenance record for the final report.

```bash
$MCP_HOME/target-mcp/.venv/bin/python -I mcp_session.py server.json calls.json log.json
```

`calls.json` supports `"@file:/path"` for passing manuscript text and `"$prev.key"` for chaining values from the previous call. `probe.py` is the connectivity probe used here, and `raw/*.probe.json` holds its full output.

## How each server expects to be driven

**TARGET.** The flow is `parse_manuscript` (text plus `supplements=`, `citation=`), then `assess_manuscript(mode="scaffold")`, which returns a `system` rubric, `user_content` and `leaf_ids`. Next comes `submit_scaffold_verdicts(text_sha256, items, model)` and then render. The server does not score. In scaffold mode the calling agent scores, and the server enforces leaf coverage, the verdict vocabulary and verbatim evidence quotes that resolve to spans. Judge mode is headless and needs `ANTHROPIC_API_KEY`, which is not available here.

The **fan-out skill** (`.claude/skills/target-checklist-fanout/SKILL.md`) works like this:
- The orchestrator makes every MCP call.
- The 39 leaves are split into 11 batches, keeping each 6x specification leaf with its 7x emulation pair.
- One subagent per batch is dispatched in parallel with a **pinned model**, and the same model string goes to `submit`.
- Subagents are pure scorers with no server access. They return `{id, verdict, confidence, rationale, evidence_quotes}`.
- The orchestrator normalizes ids, checks coverage (re-dispatching any dropped leaf) and orders the results.
- It then submits once. The server's stamped render is the artifact of record.
- Without subagents, the fallback is a single scaffold pass.

The skill states that it needs a subagent-capable client, which this environment is.

**DAG Studio.** The server is stateless: every call takes the full DAG, either as a canonical object or a `dagitty_string`. Responses carry `engine_version`, a dagitty `concordance` attestation, severity-coded `diagnostics` and citations. Proposing the DAG itself is outside the server's tools. The agent writes the DAG, and the server analyses it. The repo has no orchestration skill.

**ROBINS-I V2.** The flow is `parse_document`, then `set_prespecified_confounders` (**gate P1**: domain 1 is blocked until a human-ratified confounder list exists), then `specify_result`. That call requires `accounts_for_deviations` (**gate C4**, ITT versus per-protocol, with no default) and decides which question set domain 1 uses. After that, run `assess_result`/`submit_answers` for domains 1 to 6, then `submit_answers(domain=0)` to finalize. The unit of assessment is one numerical result. The agent answers the signalling questions with verbatim quotes. The server binds the quotes, runs absence searches itself, and **computes** every judgement; no tool accepts a judgement as input. There is no fan-out skill yet: `docs/STATUS.md` lists one as planned (preliminaries done serially, then six domain subagents, with all MCP calls staying with the orchestrator).

## Failures, limitations and flags

1. **Europe PMC is blocked.** The sandbox network policy rejected `www.ebi.ac.uk` with a 403 from the proxy. `parse_pmcid` on TARGET and ROBINS will therefore fail here, and PMC-hosted supplements cannot be auto-fetched. Workaround: retrieve full text with the PubMed connector (`get_full_text_article`) and pass it to `parse_manuscript`/`parse_document`. Supplements must be obtained separately, or the host must be allow-listed in the environment's network settings.
2. **State lives in-process.** TARGET's text-hash cache and ROBINS's result and confounder state disappear when the process exits. Each stage must run its full call sequence in one `mcp_session.py` run. Alternatively, it can re-parse: `submit_scaffold_verdicts` accepts `document=`.
3. **Judgement by the calling model is by design.** In TARGET scaffold mode and in ROBINS, the LLM in the loop supplies verdicts and answers. The servers validate evidence and, for ROBINS, compute the judgements. This is the servers' intended architecture, not a substitution of Claude for the server. Each record should stamp the scoring model honestly.
4. **ROBINS-I V2 source is a draft.** Every report stamps this. robvis export maps V2 onto the V1 template, and that mapping causes losses.
5. **ROBINS ran from PyPI 0.1.0, not the repo HEAD.** The repo HEAD is the same version number. The README notes that `parse_pmcid` has never been exercised against the live API.
6. **Fallback device server.** John's computer already exposes a `target-checklist` MCP server to this project. It was not used here, but it is an alternative if the sandbox route fails.
