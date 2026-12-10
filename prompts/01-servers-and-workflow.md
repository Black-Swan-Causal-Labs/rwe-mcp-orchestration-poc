# 01 · Servers and workflow (human, 2026-12-10 01:36 UTC, project chat; started the stage 0 thread)

All three MCP servers are developed by Black Swan Causal Labs and are publicly available on GitHub.

1. TARGET Checklist MCP

* Repository: https://github.com/Black-Swan-Causal-Labs/target-mcp
* Deployment: Local, stdio transport.
* The repository includes a Claude-specific fan-out skill under `.claude/skills/target-checklist-fanout/`. Please inspect and use this skill where supported.

2. DAG Studio Analytical MCP

* Repository: https://github.com/Black-Swan-Causal-Labs/dagstudio-mcp
* Hosted endpoint: https://dagstudio-mcp.blackswancausallabs.com/mcp
* The hosted endpoint requires an access token. Alternatively, run the server locally from the repository using Node.js.
* Use the analytical MCP rather than the separate WebMCP shared-canvas implementation.

3. ROBINS-I V2 MCP

* Repository: https://github.com/Black-Swan-Causal-Labs/robins-i-mcp
* Deployment: Local, stdio transport.
* Can be launched using `uvx robins-i-mcp`.

I would prefer that we run all three locally for this initial proof of concept, if feasible.
Please first establish connectivity and verify the actual tool inventory and specification versions for each server. Review their README files and any accompanying orchestration skills.
Once connectivity is confirmed, I would like to establish the following workflow using independent project threads:

1. PubMed: Retrieve a published target trial emulation and its supplementary materials.
2. TARGET: Assess reporting completeness and extract the target trial specification.
3. DAG Studio: Propose a causal diagram, identify potential confounders, evaluate adjustment sets and document causal assumptions.
4. Human review: Pause for my approval of the causal assumptions, specified result and important confounding factors.
5. ROBINS-I V2: Conduct the risk-of-bias assessment using the approved inputs and the original publication.
6. Coordinator: Assemble an integrated scientific report, including the outputs, actual MCP tool calls, provenance, thread handoffs, execution times and limitations.

Please preserve structured intermediate outputs in the shared project workspace so that downstream agents can consume them.
Do not substitute native Claude reasoning for MCP functionality if a server cannot be accessed. Flag any connectivity or execution failures explicitly.
The objective is to evaluate whether a multi-agent system can orchestrate independently developed MCP servers to execute a transparent, reproducible RWE methodological assessment workflow.
