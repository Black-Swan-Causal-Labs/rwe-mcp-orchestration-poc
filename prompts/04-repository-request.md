# 04 · Repository request (human, 2026-12-10 03:07 UTC, project chat; started the repository thread)

I would like to publicly document this experiment as an open technical proof of concept under Black Swan Causal Labs.
Create a new GitHub repository under the Black-Swan-Causal-Labs organization.
Suggested repository name: `rwe-mcp-orchestration-poc`
Repository title: Conversational Multi-Agent Orchestration of Scientific MCP Servers: An RWE Proof of Concept
Objective
Document our experiment evaluating whether multiple independently functioning scientific MCP servers can be composed into a coordinated, human-supervised research workflow initiated through natural-language instructions using Claude Projects (Beta).
The primary objective is technical interoperability, composability and orchestration — not scientific validation of the methodological assessments.
Repository contents
Create a professional, self-contained README.md that includes:

1. Background and motivation.
2. Research question and proof-of-concept objectives.
3. A description of Claude Projects Beta and its role as the orchestration environment.
4. Workflow architecture, including a Mermaid diagram.
5. The four MCP servers, their respective roles, versions and repository links.
6. The selected publication and rationale for its selection.
7. The conversational instructions used to initiate and coordinate the workflow.
8. Agent and thread responsibilities, dependencies, and human review checkpoints.
9. Technical execution results, including tool-call counts, execution times, successful responses and errors.
10. Information handoffs and schema transformations.
11. Technical defects, workarounds and recovery mechanisms.
12. Key lessons learned.
13. Limitations and future directions.
14. Instructions for attempting to reproduce the experiment.
15. References.

Supporting materials
Organize the repository into logical folders containing:

* Original conversational prompts and coordinator instructions.
* Workflow architecture and agent assignments.
* Server configurations and version information.
* Structured intermediate outputs and handoff artifacts.
* Human-ratified inputs.
* Selected TARGET, DAG Studio and ROBINS-I outputs.
* Technical provenance and sanitized execution logs.
* Interoperability findings.
* Reproduction instructions and relevant driver scripts.

Preserve the original baseline experiment. Do not retrospectively fix MCP server defects or alter the recorded outcomes.
Important distinctions
Clearly distinguish between:

* MCP protocol-level connectivity.
* Agent-mediated interoperability.
* Native schema interoperability.
* Successful tool responses versus operations that updated server state but returned response-validation errors.
* Agent-generated scientific reasoning versus MCP-computed analytical results.
* Human approval versus autonomous execution.
* Technical feasibility versus scientific validity.

Emphasize that the workflow was initiated and coordinated through conversational language. Acknowledge any agent-generated scripts or adapters required during execution; do not characterize the entire implementation as code-free.
Related work
Acknowledge the following publications as relevant examples of emerging scientific tool composition and orchestration:

* Ruscone M, Vazquez M, Valencia A. Intelligent tool orchestration for rapid mechanistic model prototyping: MCP servers as AI-biology interfaces. npj Systems Biology and Applications. 2026. https://doi.org/10.1038/s41540-026-00767-3
* ToolUniverse: An open platform for democratizing AI scientists. Nature Methods. 2026. https://doi.org/10.1038/s41592-026-03412-3

Do not claim that our experiment is the first of its kind.
Publication safeguards
Before publishing:

* Remove credentials, tokens, sensitive information and unnecessary machine-specific details.
* Review all source materials and outputs for copyright and redistribution restrictions.
* Link to the original publication and supplements rather than redistributing them unless permitted.
* Clearly label provisional scientific judgments.
* Ensure all reported metrics can be traced to the original logs.
* Distinguish observed findings from proposed future improvements.
* Review appropriate licensing for original code and documentation.

Keep the documentation concise, professional, and suitable for a public technical research repository.
Create the repository initially as private, populate it, and present the completed repository and a summary of its contents for my review before making it public.
