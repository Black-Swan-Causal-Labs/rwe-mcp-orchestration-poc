# Stage 3: DAG Studio MCP (handoff)

Server: dagstudio-mcp analytical MCP, engine 0.3.0+ba5488d (commit ba5488d, package 0.1.0, MCP protocol 2025-11-25). It ran locally over stdio with Node 22. No WebMCP canvas, hosted endpoint or token was used. Two sessions made 23 tool calls: 21 ok and 2 errors, both expected (the 50-node limit test). Server time was 0.9 s in total.

**Result:** under the paper's own exchangeability assumption, the authors' covariate set is sufficient with no overadjustment. Calendar year is indispensable, and it is the one covariate that IPTW left imbalanced. Conditioning on death, switching or a mediator is flagged as overadjustment. If BMI or SES drive the choice between empagliflozin and dapagliflozin, the effect is not identifiable. **Stage 4 review is pending:** see `review_packet.md`.

| File | What |
|---|---|
| review_packet.md | **For John's stage 4 checkpoint**: assumptions, specified result and confounders to approve, plus open issues |
| assumptions.md | Causal assumptions A1 to A11, sourced to paper vs agent |
| adjustment_set_results.json | Every sufficiency/overadjustment verdict, effect-modification classes and the toy bias simulation |
| dag/ | V1 (paper assumption) and V2 (unmeasured-confounding sensitivity) as dagitty and canonical JSON, R/Python code from `generate_code`, and the canvas URL |
| transformations.json | T0 to T8: every manual step needed to turn `02-target/tte_spec.json` into DAG Studio inputs |
| inputs/ | Exact DAG strings sent, the 49-to-14 covariate mapping, and the canonical DAG with modifiers |
| provenance.json | Versions, every call with timing and status, input hashes, and errors/retries/workarounds (W1, W2, E1, B1, D1 to D4, P1) |
| raw/ | Full request and response for every call (`NN_label.json`), session logs, `followup/` |
| driver/ | build_inputs.py (spec to DAG), run_stage.py (main session), mcp_session.py and followup_calls.json |

Who did what: the DAG structure was **written by the agent** (claude-opus-5-5). DAG Studio has no tool that proposes a DAG. Every analytical verdict (backdoor paths, adjustment sets, overadjustment, effect-modification classes, bias simulation) comes from DAG Studio tool responses. None of these verdicts were substituted by the model.

Key interoperability findings:
- There is no shared schema between TARGET output and DAG Studio input, so the agent had to transform it by hand (T0 to T8).
- The 50-node cap forced the 49 covariates to be grouped into 14 nodes.
- DAG Studio returns JSON as text and `structuredContent` is null.
- The shared driver breaks on mcp SDK 2.x.
- Path-list truncation makes the latent-confounding flag and the `open_backdoor_paths` list unreliable on dense DAGs (D1, D2), even though the sufficiency verdicts are exact.

Reproduce: clone and build per `00-connectivity/README.md`, then create a venv with `mcp<2` and run
`python -I driver/build_inputs.py ../02-target/tte_spec.json inputs` followed by `python -I driver/run_stage.py driver/server.json inputs raw raw/session_log.json`.
