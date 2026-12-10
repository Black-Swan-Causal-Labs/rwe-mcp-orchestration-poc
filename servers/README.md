# Server configurations and versions

| Role | Server | Repository | Version actually run | Spec / engine | Transport | Tools |
|---|---|---|---|---|---|---|
| Literature retrieval | PubMed connector (claude.ai) | — (hosted connector) | Not exposed by the connector | — | Remote MCP, native tool binding | 7 available; 5 distinct used |
| Reporting completeness, TTE spec | TARGET Checklist MCP (`target-mcp`) | [Black-Swan-Causal-Labs/target-mcp](https://github.com/Black-Swan-Causal-Labs/target-mcp) | package 0.2.0, commit `88f44bc7dd4475beb015583e94b0ff17fa464611` | `target-0.1.0` (39 leaves) | local stdio, Python venv | 11 |
| Causal DAG analysis | DAG Studio analytical MCP (`dagstudio-mcp`) | [Black-Swan-Causal-Labs/dagstudio-mcp](https://github.com/Black-Swan-Causal-Labs/dagstudio-mcp) | package 0.1.0, commit `ba5488dad3a416ca2baaedfd79a20cb7527af1aa` | engine `0.3.0+ba5488d`, dagitty concordance 15/15, self-validation 35/35 | local stdio, Node 22 | 9 |
| Risk of bias | ROBINS-I V2 MCP (`robins-i-mcp`) | [Black-Swan-Causal-Labs/robins-i-mcp](https://github.com/Black-Swan-Causal-Labs/robins-i-mcp) | 0.1.0 from PyPI (`uvx robins-i-mcp==0.1.0`) | `robins-i-v2-cohort-0.1.0`, fingerprint `sha256:da46a69afa13`, instrument source **draft** of 20 Nov 2025 | local stdio, uvx | 9 |

All three local servers negotiated MCP protocol `2025-11-25`. The two Python servers report `serverInfo.version = 1.30.0`, which is the FastMCP SDK version, not the package version. Not used: the hosted DAG Studio endpoint, any access token, the DAG Studio WebMCP canvas, TARGET judge mode (needs an API key), and the `target-checklist` server on the investigator's own computer.

## Where the details are

- Launch recipes: [launch.json](launch.json) and `stages/00-connectivity/README.md`.
- Full tool inventories with input and output schemas: `stages/00-connectivity/*.manifest.json`.
- Raw `initialize` + `tools/list` + smoke-call records: `stages/00-connectivity/raw/*.probe.json`.
- Per-stage server stamps: each `stages/NN-*/provenance.json` has a `server` block.
