# Workflow architecture and agent assignments

## Topology

```mermaid
flowchart TB
    H([Human investigator])
    subgraph P["Claude Projects (Beta) project"]
        C["Coordinator session<br/>(project chat)"]
        FS[("Shared project files<br/>mcp-stack/NN-stage/")]
        M[("Project memory<br/>runtime notes")]
        subgraph T0["Thread: Stage 0 connectivity"]
            A0[Agent] --> D0[mcp_session.py / probe.py]
        end
        subgraph T1["Thread: Stage 1 PubMed"]
            A1[Agent]
        end
        subgraph T2["Thread: Stage 2 TARGET"]
            A2[Orchestrator agent] --> S2["11 scorer subagents<br/>(pinned model, no MCP access)"]
        end
        subgraph T3["Thread: Stage 3 DAG Studio"]
            A3[Agent]
        end
        subgraph T5["Thread: Stage 5 ROBINS-I V2"]
            A5[Orchestrator agent] --> S5["6 scorer subagents<br/>(one per domain, no MCP access)"]
        end
    end
    PM["PubMed connector<br/>(remote MCP)"]
    TG["target-mcp 0.2.0<br/>(local stdio)"]
    DG["dagstudio-mcp engine 0.3.0<br/>(local stdio, Node)"]
    RB["robins-i-mcp 0.1.0<br/>(local stdio, uvx)"]

    H -- natural-language instructions --> C
    C -- starts thread + note --> T0 & T1 & T2 & T3 & T5
    A1 -- native MCP tool calls --> PM
    D0 -. stdio JSON-RPC .-> TG & DG & RB
    A2 -- "agent-written driver (stdio)" --> TG
    A3 -- "agent-written driver (stdio)" --> DG
    A5 -- "agent-written driver (stdio)" --> RB
    T0 & T1 & T2 & T3 & T5 -- write outputs + provenance --> FS
    FS -- read upstream outputs --> T2 & T3 & T5
    T3 -- review_packet.md --> H
    H -- "approval with qualifications A-C" --> C
    C -. relays .-> T5
```

## Stage dependencies

```mermaid
flowchart LR
    S0["0 Connectivity"] --> S1["1 PubMed<br/>select + retrieve"]
    S1 --> U{{"Human uploads<br/>supplement"}}
    U --> S2["2 TARGET<br/>reporting + spec"]
    S2 -- tte_spec.json --> S3["3 DAG Studio<br/>DAG + adjustment sets"]
    S3 -- review_packet.md --> S4{{"4 Human review<br/>checkpoint"}}
    S4 -- ratified_inputs.json --> S5["5 ROBINS-I V2<br/>risk of bias"]
    S1 -- full text --> S2 & S5
    S5 --> S6["6 Reports<br/>(this repository)"]
    S5 -. "1.1 and 4.3<br/>await ratification" .-> S4
```

Hexagons are human actions. The coordinator started each thread only after the upstream thread reported; stage 3 started without any human message, stages 2 and 5 waited on a human action (upload, approval).

## How each agent reached its server

| Stage | Server | How the agent reached it | Native MCP tool binding? |
|---|---|---|---|
| 1 | PubMed connector | The thread's own MCP tools (claude.ai connector) | Yes |
| 0, 2, 3, 5 | target-mcp, dagstudio-mcp, robins-i-mcp | Cloned/built in the thread's cloud container; driven through the official `mcp` Python SDK over stdio by scripts the agent wrote (`mcp_session.py`, `mcp_session_wait.py`, `run_stage.py`, `mcp_repl.py`) | **No.** Threads cannot mount a stdio server as a native tool, so every call went through an agent-written client. Each call was still a real MCP `tools/call` on the real server. |

## Agent assignments

See [agents.json](agents.json) for the machine-readable version and [timeline.json](timeline.json) for timestamps.

| Actor | Responsibility | Allowed to | Not allowed to |
|---|---|---|---|
| Human investigator | Goals, constraints, paper exclusion, supplement upload, stage 4 approval, final ratification | Approve, qualify, ratify | — |
| Coordinator (Claude, project chat) | Start one thread per stage, pass the human's messages, relay results, enforce ordering | Start threads, post to the human | Run stage work itself |
| Stage thread agent (Claude, model `claude-opus-5-5`) | Run its server, write outputs and provenance to the shared folder | Write driver scripts, transform upstream outputs (logged), dispatch subagents | Modify server code; substitute its own reasoning for an unreachable server |
| Scorer subagents (TARGET 11, ROBINS 6; pinned `claude-opus-5-5`) | Answer checklist items / signalling questions with verbatim quotes | Read the rubric and the text | Call any MCP tool; set judgements |
| MCP servers | Validate evidence, compute judgements or graph analyses, stamp provenance | — | — |
