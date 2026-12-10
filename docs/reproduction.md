# Reproducing the experiment

Reproduction means re-running the same servers on the same article with the same orchestration pattern. Scorer outputs are model-generated, so verdicts and signalling answers may differ between runs; server-computed results (DAG analyses, ROBINS judgements given the same answers) are deterministic.

## 1. Requirements

- An MCP-capable agent environment. The original run used Claude Projects (Beta) with one thread per stage, model `claude-opus-5-5`, and a PubMed connector. Any client that can call stdio MCP servers and dispatch subagents can follow the same steps.
- Python 3.11+, Node ≥ 20, [`uv`](https://docs.astral.sh/uv/), git.
- The article and its supplement, obtained yourself from [PMC13341337](https://pmc.ncbi.nlm.nih.gov/articles/PMC13341337/) under its CC BY-NC-ND 4.0 licence (not included here).

## 2. Install the servers at the pinned versions

```bash
export MCP_HOME=$PWD/mcp && mkdir -p $MCP_HOME && cd $MCP_HOME
git clone https://github.com/Black-Swan-Causal-Labs/target-mcp
git -C target-mcp checkout 88f44bc7dd4475beb015583e94b0ff17fa464611
git clone https://github.com/Black-Swan-Causal-Labs/dagstudio-mcp
git -C dagstudio-mcp checkout ba5488dad3a416ca2baaedfd79a20cb7527af1aa
(cd target-mcp && python3 -m venv .venv && .venv/bin/pip install -e .)
(cd dagstudio-mcp && npm ci && npm run build)
python3 -m venv mcpvenv && mcpvenv/bin/pip install "mcp>=1.9,<2"   # client SDK; 2.x breaks the drivers
# ROBINS-I: uvx robins-i-mcp==0.1.0 fetches it on first launch
```

Edit the `server.json` files in `stages/*/driver/` so `$MCP_HOME` points at your directory ([`../servers/launch.json`](../servers/launch.json) lists all three).

## 3. Run the stages

| Stage | Conversational step | Scripted step (from this repo) |
|---|---|---|
| 0 | "Establish connectivity and verify tool inventories" ([prompt](../prompts/01-servers-and-workflow.md)) | `mcpvenv/bin/python -I stages/00-connectivity/probe.py <server.json> out.json` |
| 1 | Paper selection via PubMed ([prompt](../prompts/02-poc-objectives-and-paper-criteria.md)) | Use your PubMed client; save full text as plain text. Supplement from PMC. |
| 2 | TARGET fan-out per the repo skill `.claude/skills/target-checklist-fanout/` | `stages/02-target/driver/mcp_session_wait.py` with `calls.json`; scorers return verdict JSON in the batch format of `stages/02-target/scaffold/batches/` |
| 3 | DAG Studio | `python -I stages/03-dagstudio/driver/build_inputs.py stages/02-target/tte_spec.json inputs` then `python -I stages/03-dagstudio/driver/run_stage.py driver/server.json inputs raw raw/session_log.json` (DAG Studio is stateless, so stage 3 reproduces exactly from the committed inputs) |
| 4 | **Human review** of `stages/03-dagstudio/review_packet.md` | `stages/04-review/build_ratified.py` records the decision |
| 5 | ROBINS-I V2 | `stages/05-robins/driver/mcp_repl.py` (persistent session); payloads in `stages/05-robins/inputs/` |

Stage 3 and the ROBINS judgement computation can be checked against the committed raw responses without any model: re-send the committed requests (`stages/03-dagstudio/inputs/`, `stages/05-robins/inputs/submit_d*.json`) and compare. ROBINS quote binding needs the same article and supplement files, which must ingest to `text_sha256 96ec4d427804fc4a166b1d27c17fcdd3a4746d33a3dba664e76730d65356d2fd`.

## 4. Recompute the reported metrics

```bash
python3 -I scripts/compute_metrics.py   # rewrites docs/metrics.md and docs/metrics.json
python3 -I scripts/verify_claims.py     # checks headline figures against the logs
```

Note: scorer batches and raw logs in `stages/` carry pointers in place of verbatim quotes; the quotes themselves are in the canonical files listed in [sanitization-and-copyright.md](sanitization-and-copyright.md) (e.g. `stages/02-target/checklist_results.json`, `stages/05-robins/inputs/submit_d*.json`).

## 5. Known obstacles you will hit (as of the pinned versions)

TARGET `render_checklist`, ROBINS `assess_result` and ROBINS `submit_answers` return output-validation errors (the last one after changing state). See [technical-interoperability-report.md](technical-interoperability-report.md) §4 for the workarounds used. Later server versions may have fixed these; this repository preserves the baseline behaviour deliberately.
