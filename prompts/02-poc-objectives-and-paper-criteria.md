# 02 · POC objectives and paper criteria (human, 2026-12-10 01:47 UTC, project chat; started the stage 1 thread)

> Verbatim except for one sentence redacted at the investigator's request; the redaction is marked in place.

The primary objective of this experiment is to evaluate MCP interoperability and multi-agent workflow orchestration, rather than validate the scientific accuracy of individual methodological assessments.
[REDACTED at the investigator's request before publication: one sentence excluding a specific named publication from selection, for reasons unrelated to this experiment. The exclusion was applied in stage 1; it did not alter the selection criteria or any other instruction below.]
Using the PubMed MCP, identify a recently published, open-access target trial emulation of a pharmacological intervention, preferably with:

* An active-comparator, new-user design.
* An explicitly described target trial specification.
* Clearly defined exposures, outcomes and confounding variables.
* A relatively straightforward primary treatment-effect estimate.
* Available supplementary materials.

Present the selected publication and links to any supplements so that I can upload them if necessary.
Once the publication is selected, orchestrate the previously discussed workflow using PubMed, TARGET, DAG Studio and ROBINS-I V2.
The primary focus should be on:

* Successful execution of actual MCP tools.
* Structured information transfer between independent threads.
* Compatibility of inputs and outputs across MCP servers.
* Management of task dependencies.
* Preservation of scientific information across handoffs.
* Adherence to the human review checkpoint.
* Identification of technical errors, retries, workarounds and limitations.

Document any instances where an agent must transform, reinterpret or manually restructure an upstream output before it can be consumed by a downstream MCP server.
For every stage, record the server version, tools invoked, execution status, inputs, outputs, execution time and any errors encountered.
In addition to the integrated scientific outputs, produce a separate technical interoperability report summarizing what worked, what did not work, and opportunities to improve MCP compatibility and orchestration.
Do not silently substitute native model capabilities for required MCP operations.
This is a technical proof of concept, not a formal scientific validation study.
