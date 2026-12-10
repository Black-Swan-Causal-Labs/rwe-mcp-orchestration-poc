# Conversational Multi-Agent Orchestration of Scientific MCP Servers: An RWE Proof of Concept

A technical proof of concept in which a human investigator, writing in plain language inside **Claude Projects (Beta)**, had a coordinating Claude agent compose four independently developed Model Context Protocol (MCP) servers into a human-supervised methodological assessment of a published target trial emulation (TTE).

> **What this is.** An evaluation of *interoperability, composability and orchestration*. **What this is not.** A scientific validation of any assessment. All scientific outputs are illustrative; the ROBINS-I V2 result is **provisional** (two answers await human ratification; the instrument is a draft).

**At a glance (2026-12-10, one run, one article).** 4 MCP servers · 5 agent threads + 17 scorer subagents · 52 pipeline tool calls (38 OK, 14 errors) · 22 logged agent-mediated transformations · 1 human checkpoint honoured · 44 min end to end, of which 3.3 s was local MCP server time. Sources: [docs/metrics.md](docs/metrics.md).

---

## Contents

1. [Background and motivation](#1-background-and-motivation)
2. [Research question and objectives](#2-research-question-and-objectives)
3. [Claude Projects (Beta) as the orchestration environment](#3-claude-projects-beta-as-the-orchestration-environment)
4. [Workflow architecture](#4-workflow-architecture)
5. [MCP servers](#5-mcp-servers)
6. [Selected publication](#6-selected-publication)
7. [Conversational instructions](#7-conversational-instructions)
8. [Agents, threads, dependencies and the human checkpoint](#8-agents-threads-dependencies-and-the-human-checkpoint)
9. [Technical execution results](#9-technical-execution-results)
10. [Information handoffs and schema transformations](#10-information-handoffs-and-schema-transformations)
11. [Defects, workarounds and recovery](#11-defects-workarounds-and-recovery)
12. [Lessons learned](#12-lessons-learned)
13. [Limitations and future directions](#13-limitations-and-future-directions)
14. [Reproducing the experiment](#14-reproducing-the-experiment)
15. [References](#15-references)

Repository map: [Repository layout](#repository-layout) · [Key distinctions](#key-distinctions-used-throughout) · [Licensing](#licensing)

---

## 1. Background and motivation

Real-world evidence (RWE) appraisal chains several specialised methods: retrieving the publication, checking reporting against a guideline (here TARGET for TTEs), reasoning about causal structure (DAGs and adjustment sets), and assessing risk of bias (ROBINS-I V2). Each method increasingly has its own machine-callable tool. MCP gives such tools a common transport, but a common transport does not make tools from different developers agree on inputs, outputs or workflow state. Other groups are exploring scientific tool composition with MCP and agent platforms (e.g. Ruscone et al. 2026; Gao et al., ToolUniverse, 2026); this repository adds one documented, failure-inclusive case study from pharmacoepidemiology. It does not claim to be the first of its kind.

## 2. Research question and objectives

**Question.** Can a multi-agent system, instructed in natural language, orchestrate independently developed scientific MCP servers into a transparent, reproducible and human-supervised RWE methodological workflow?

**Objectives** (from the investigator's instructions, [prompts/02](prompts/02-poc-objectives-and-paper-criteria.md)):
1. Execute the servers' actual tools rather than model substitutes.
2. Transfer structured information between independent threads.
3. Test input/output compatibility across servers.
4. Manage task dependencies, including a blocking human review.
5. Preserve scientific information across handoffs.
6. Record every error, retry, workaround and transformation, with server version, tools, status, inputs, outputs and timing per stage.

## 3. Claude Projects (Beta) as the orchestration environment

As used here (described from observed behaviour, not from platform internals):

- A **project** has a **project chat** where the human talks to a **coordinator** Claude session.
- The coordinator starts **threads**, one per task. Each thread is an independent Claude agent session with its own cloud container, its own checklist visible to the human, and the ability to dispatch its own subagents.
- Threads share a persistent **project files** folder (the handoff medium in this run) and a **project memory** (used for runtime notes such as launch recipes and known blockers).
- **Connectors** such as PubMed appear to threads as native MCP tools. Local stdio servers do not; threads cloned, built and launched them in their containers and called them through an MCP client script they wrote.
- Only the human can approve; a thread waiting on the human shows as blocked until the human writes.

The investigator never wrote code or configuration. They sent six messages (one a file upload); the agents did the rest, including writing the client scripts and adapters listed in §11.

## 4. Workflow architecture

```mermaid
flowchart LR
    H([Human]) -- natural language --> C[Coordinator<br/>project chat]
    C --> S0[Thread 0<br/>Connectivity]
    C --> S1[Thread 1<br/>PubMed]
    C --> S2[Thread 2<br/>TARGET<br/>+11 scorers]
    C --> S3[Thread 3<br/>DAG Studio]
    C --> S5[Thread 5<br/>ROBINS-I V2<br/>+6 scorers]
    S1 -- MCP --> PM[(PubMed<br/>connector)]
    S2 -- MCP stdio --> TG[(target-mcp)]
    S3 -- MCP stdio --> DG[(dagstudio-mcp)]
    S5 -- MCP stdio --> RB[(robins-i-mcp)]
    S1 -- full text --> S2
    H -. uploads supplement .-> S2
    S2 -- tte_spec.json --> S3
    S3 -- review_packet.md --> R{{4 Human review}}
    H -- approval A-C --> R
    R -- ratified_inputs.json --> S5
    S5 --> REP[Reports<br/>this repo]
```

Detailed topology, dependency graph and role table: [workflow/architecture.md](workflow/architecture.md).

## 5. MCP servers

| Role | Server | Version run | Transport | Tools |
|---|---|---|---|---|
| Retrieve publication | PubMed connector (claude.ai) | not exposed | remote MCP | 7 (5 used) |
| Reporting completeness; TTE spec source | [TARGET Checklist MCP](https://github.com/Black-Swan-Causal-Labs/target-mcp) | 0.2.0 @ `88f44bc`, spec `target-0.1.0` | local stdio (Python) | 11 |
| DAG analysis, adjustment sets | [DAG Studio analytical MCP](https://github.com/Black-Swan-Causal-Labs/dagstudio-mcp) | engine `0.3.0+ba5488d` @ `ba5488d` | local stdio (Node) | 9 |
| Risk of bias | [ROBINS-I V2 MCP](https://github.com/Black-Swan-Causal-Labs/robins-i-mcp) | 0.1.0 (PyPI), spec `robins-i-v2-cohort-0.1.0` (draft source) | local stdio (uvx) | 9 |

The three analytical servers are developed by Black Swan Causal Labs. Hosted endpoints, tokens and the DAG Studio WebMCP canvas were not used. Configurations: [servers/](servers/).

## 6. Selected publication

Ljungberg C, Bonnesen K, Schmidt M, et al. *Empagliflozin versus dapagliflozin and urogenital adverse events in type 2 diabetes: a target trial emulation.* Diabetes Obes Metab. 2026;28(8):7367–79. [doi:10.1111/dom.70937](https://doi.org/10.1111/dom.70937) · [PMC13341337](https://pmc.ncbi.nlm.nih.gov/articles/PMC13341337/) · [supplement](https://pmc.ncbi.nlm.nih.gov/articles/instance/13341337/bin/DOM-28-7367-s001.docx). CC BY-NC-ND 4.0, linked rather than redistributed.

**Why (against the investigator's criteria):** recent, open access, pharmacological; active-comparator new-user design (empagliflozin vs dapagliflozin, Danish registries); explicit target-trial table (Table S1); ~50 named confounders; a simple weighted ITT risk ratio; a supplement. One publication was excluded by instruction. The paper names no primary outcome, so 1-year UTI was selected for the demonstration and ratified as such by the human.

## 7. Conversational instructions

The workflow was started and steered by six human messages, reproduced verbatim in [prompts/](prompts/): the initial idea (dictated), the server list and six-step plan, the POC objectives and paper criteria, a supplement upload, the stage 4 approval with qualifications, and the request for this repository. Coordinator replies and every stage thread's final report are also there. The coordinator's private start-up notes to stage threads were not exportable from the platform; this is stated in [prompts/README.md](prompts/README.md).

## 8. Agents, threads, dependencies and the human checkpoint

| Stage | Thread | Depends on | Subagents | Human action |
|---|---|---|---|---|
| 0 Connectivity | Verify MCP server connectivity | — | — | — |
| 1 PubMed | Select TTE publication | 0 | — | Uploaded supplement (blocked stage 2) |
| 2 TARGET | Assess TTE reporting | 1 + upload | 11 scorers (repo fan-out skill) | — |
| 3 DAG Studio | Build causal DAG | 2 | — | — |
| 4 Review | (none: pipeline paused) | 3 | — | **Approved with qualifications A–C** |
| 5 ROBINS-I V2 | Assess risk of bias | 4 | 6 scorers (one per domain) | **Pending:** ratify answers 1.1, 4.3 |

Scorer subagents had no MCP access; they returned verdicts or answers with verbatim quotes, and the thread orchestrator made every MCP call. The first ROBINS tool call (02:12:39) followed the human's approval (02:10:40). Timeline: [workflow/timeline.json](workflow/timeline.json); roles: [workflow/agents.json](workflow/agents.json).

## 9. Technical execution results

| Stage | Calls | OK | Errors | Server time | Wall clock | Outcome |
|---|---|---|---|---|---|---|
| 0 Connectivity | 5 smoke | 5 | 0 | 175 ms | 3.1 min | 3/3 servers up; tool counts match READMEs |
| 1 PubMed | 6 | 6 | 0 | ≤ 27.9 s (remote) | 4.2 min | Paper + full text; supplement needed human upload |
| 2 TARGET | 8 | 5 | 3 | 697 ms | 6.3 min | 39/39 leaves; stamp `TGT-73592AA95DAD`; 23 reported / 14 partial / 2 not reported |
| 3 DAG Studio | 23 | 21 | 2 (deliberate) | 891 ms | 5.7 min | Authors' set sufficient under V1; calendar year indispensable; V2 not identifiable |
| 4 Review | — | — | — | — | 5.5 min (human) | Approved with qualifications |
| 5 ROBINS-I V2 | 15 | 6 | 9 (7 changed state) | 1,717 ms | 10.1 min | Overall **Moderate (provisional)** |

Every figure is recomputed from the stage logs by [`scripts/compute_metrics.py`](scripts/compute_metrics.py) → [docs/metrics.md](docs/metrics.md), and [`scripts/verify_claims.py`](scripts/verify_claims.py) checks the headline figures in this README against the logs (31 checks). Scientific outputs: [docs/integrated-scientific-report.md](docs/integrated-scientific-report.md).

## 10. Information handoffs and schema transformations

There was **no native schema interoperability** between any two stages: each handoff was agent-mediated through files in the shared folder. 22 transformations were logged, for example: re-serializing connector full text to a file; structuring a TTE specification from the TARGET-ingested text (TARGET has no extraction tool); collapsing 49 covariates into 14 DAG nodes to satisfy DAG Studio's 50-node cap; adding edge ids so `classify_effect_modification` could reference edges that `parse_dagitty` does not return; flattening DAG nodes into ROBINS `set_prespecified_confounders` strings; hand-writing `specify_result`. DAG Studio's adjustment-set verdicts reached ROBINS only as text. One positive observation: TARGET and ROBINS ingested the same article + supplement to the same text hash, making quote anchors comparable. Full table: [docs/technical-interoperability-report.md §2, §6](docs/technical-interoperability-report.md).

## 11. Defects, workarounds and recovery

| Issue | Effect | Recovery (no server code changed) |
|---|---|---|
| Sandbox blocked Europe PMC / PMC | `parse_pmcid` unusable; no supplement download | Full text via PubMed connector; human uploaded supplement |
| TARGET `render_checklist` output-schema defect | Official 3-column view unavailable (3 failed calls incl. retries) | Stamped HTML/Markdown/Word via other TARGET tools |
| ROBINS `assess_result` same defect class | Per-domain scaffold unreachable | Rubric from `get_spec(full)` + `parse_document` cue survey |
| ROBINS `submit_answers` **returns error but updates state** | Caller never sees per-domain judgement or record | Finalize as completion check, then `render_report` |
| DAG Studio text-only results, path truncation | Latent-confounding flag missed on dense DAG | JSON parsed from text; pruned-DAG follow-up |
| `mcp` SDK 2.x incompatibility; in-process server state | Driver crash; state lost between processes | Pinned SDK venv; persistent-session drivers |

**Agent-written code.** Twelve distinct driver, adapter or diagnostic scripts were written by stage agents during the run (listed in the technical report §5 and kept under `stages/*/driver/`). The workflow was conversational in instruction and coordination, not code-free in execution.

## 12. Lessons learned

1. **Protocol connectivity is necessary but far from sufficient.** All servers connected on the first attempt; every cross-server handoff still needed an agent to restructure data.
2. **`isError` is not the same as "nothing happened".** A tool that changes state and then fails response validation is the most dangerous failure for an orchestrator.
3. **Output schemas need end-to-end tests through a real client.** The two defects that cost most were invisible to in-process tests.
4. **The model scores, the server validates and computes.** TARGET and ROBINS deliberately leave judgement inputs to the caller; provenance must say so, and it did (model stamped by each server).
5. **Human checkpoints work best as explicit artifacts.** A review packet in, a ratified-inputs file out, kept the boundary auditable.
6. **Provenance written by each stage made the whole run auditable after the fact**, including this repository's metrics.

## 13. Limitations and future directions

**Limitations.** One article, one result, one run, one model family; no replication, inter-rater comparison or gold standard. Agent-written DAGs and agent-supplied verdicts/answers. ROBINS-I V2 draft source; ROBINS result provisional. Local servers driven through agent-written clients, not native tool binding. Coordinator start-up notes to stage threads were not exportable. Wall-clock times include agent reasoning and are not benchmarks.

**Future directions (proposed, not tested).** A shared TTE-specification schema; structured adjustment-set input to ROBINS; fixed output schemas and state-safe error semantics; native mounting of stdio servers in project threads; repeated runs across articles and models to measure reproducibility of scorer outputs; independent human assessment for comparison. Details: [technical report §7](docs/technical-interoperability-report.md#7-opportunities-to-improve-proposed-not-tested).

## 14. Reproducing the experiment

See [docs/reproduction.md](docs/reproduction.md): pinned installs, per-stage drivers, which parts reproduce exactly (DAG Studio analyses; ROBINS judgements from committed answers) and which do not (model-scored verdicts). You must obtain the article and supplement yourself.

## 15. References

1. Ljungberg C, Bonnesen K, Schmidt M, et al. Empagliflozin versus dapagliflozin and urogenital adverse events in type 2 diabetes: a target trial emulation. *Diabetes Obes Metab.* 2026;28(8):7367–79. https://doi.org/10.1111/dom.70937
2. Ruscone M, Vazquez M, Valencia A. Intelligent tool orchestration for rapid mechanistic model prototyping: MCP servers as AI-biology interfaces. *npj Syst Biol Appl.* 2026. https://doi.org/10.1038/s41540-026-00767-3 (preprint: bioRxiv https://doi.org/10.1101/2025.09.10.675105)
3. Gao S, Zhu R, Sui P, et al. ToolUniverse: an open platform for democratizing AI scientists. *Nat Methods.* 2026. https://doi.org/10.1038/s41592-026-03412-3 (preprint: arXiv:2509.23426)
4. Cashin AG, Hansford HJ, Hernán MA, et al. Transparent reporting of observational studies emulating a target trial—the TARGET statement. *JAMA.* 2025;334(12):1084–93. https://doi.org/10.1001/jama.2025.13350
5. ROBINS-I V2: Risk Of Bias In Non-randomized Studies of Interventions, version 2, follow-up (cohort) studies. Draft of 20 November 2025. https://www.riskofbias.info
6. Sterne JA, Hernán MA, Reeves BC, et al. ROBINS-I: a tool for assessing risk of bias in non-randomised studies of interventions. *BMJ.* 2016;355:i4919. https://doi.org/10.1136/bmj.i4919
7. Hernán MA, Robins JM. Using big data to emulate a target trial when a randomized trial is not available. *Am J Epidemiol.* 2016;183(8):758–64. https://doi.org/10.1093/aje/kwv254
8. Textor J, van der Zander B, Gilthorpe MS, Liśkiewicz M, Ellison GTH. Robust causal inference using directed acyclic graphs: the R package 'dagitty'. *Int J Epidemiol.* 2016;45(6):1887–94. https://doi.org/10.1093/ije/dyw341
9. Model Context Protocol specification, version 2025-11-25. https://modelcontextprotocol.io/specification/2025-11-25
10. Black Swan Causal Labs MCP servers (Apache-2.0): [target-mcp](https://github.com/Black-Swan-Causal-Labs/target-mcp), [dagstudio-mcp](https://github.com/Black-Swan-Causal-Labs/dagstudio-mcp), [robins-i-mcp](https://github.com/Black-Swan-Causal-Labs/robins-i-mcp).

---

## Key distinctions used throughout

| Distinction | How this repository marks it |
|---|---|
| Protocol connectivity vs agent-mediated vs native schema interoperability | Defined and tabulated per handoff in the technical report §2 |
| Successful response vs state-changing error | Separate columns in metrics; ROBINS `submit_answers` flagged wherever counted |
| Agent reasoning vs MCP-computed results | **[Agent] / [MCP] / [Human]** tags in the scientific report |
| Human approval vs autonomous execution | Human actions are hexagons in diagrams and listed in `workflow/agents.json` |
| Technical feasibility vs scientific validity | Provisional banners on every scientific output; no validity claims |
| Observed findings vs proposed improvements | Separate sections in the technical report |

## Repository layout

```
README.md                         this overview
docs/
  integrated-scientific-report.md   stage outputs combined, provisional, tagged by producer
  technical-interoperability-report.md  what worked, what did not, proposals
  metrics.md / metrics.json         generated; every number with its source file
  reproduction.md                   how to re-run
  sanitization-and-copyright.md     what was removed and why
prompts/                          verbatim human prompts, coordinator messages, thread reports
workflow/                         architecture, agents.json, timeline.json
servers/                          versions, repositories, launch configuration
stages/                           sanitized workspace export, one folder per stage
  00-connectivity/                manifests (full tool schemas), probe logs, client driver
  01-pubmed/                      connector call log, raw responses, agent article record
  02-target/                      stamped checklist (HTML), verdicts, tte_spec.json, scaffold batches
  03-dagstudio/                   DAGs, adjustment-set results, assumptions, review packet, transformations
  04-review/                      human-ratified inputs (JSON + MD)
  05-robins/                      stamped ROBINS-I V2 report, judgements, inputs, scoring rubrics/answers
scripts/                          compute_metrics.py, verify_claims.py, sanitize_export.py, dedupe_quotes.py
```

Every stage folder has its own `README.md` (handoff summary, as written during the run) and `provenance.json` (versions, every call with timing and status, errors, workarounds, transformations). Raw request/response pairs are in each `raw/`, with verbatim article excerpts replaced by pointers to the canonical files ([docs/sanitization-and-copyright.md](docs/sanitization-and-copyright.md)). Stage READMEs may name files that were deliberately not redistributed (article text, supplement, duplicate renders).

## Licensing

Original code: [MIT](LICENSE). Original documentation and data: [CC BY 4.0](LICENSE-docs.md). Neither licence extends to third-party material (short attributed quotations from the CC BY-NC-ND 4.0 article; the TARGET and ROBINS-I V2 instrument wording) or to the separately licensed Black Swan Causal Labs MCP server products whose outputs are reproduced here. The article, its supplement and third-party abstracts are not included. Full breakdown: [LICENSE-docs.md](LICENSE-docs.md).

## Status

Baseline experiment as run on 2026-12-10. Server defects are documented, not fixed. Outcomes are recorded as produced. The ROBINS-I V2 judgement remains provisional until answers 1.1 and 4.3 are ratified.
