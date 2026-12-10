# Licensing of this repository's contents

This repository mixes material with different owners and licences. Each category is listed below; when in doubt, the more specific entry applies.

| Category | Examples | Owner | Licence |
|---|---|---|---|
| **Original code** written for this experiment | `scripts/*.py`; agent-written drivers and adapters under `stages/*/driver/`, `stages/00-connectivity/*.py`, `stages/04-review/build_ratified.py` | Black Swan Causal Labs | [MIT](LICENSE) |
| **Original documentation and data** | `README.md`, `docs/`, `prompts/`, `workflow/`, `servers/`, stage READMEs, provenance logs, agent-authored structured outputs (`tte_spec.json`, `article_record.json`, DAGs, review packet, ratified inputs, scorer rationales) | Black Swan Causal Labs | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| **Third-party copyrighted text** | Short verbatim evidence quotations from Ljungberg et al., *Diabetes Obes Metab* 2026 (doi:10.1111/dom.70937), and bibliographic metadata of screened articles | The article's authors / publisher | **Not** covered by MIT or CC BY 4.0. The article is licensed CC BY-NC-ND 4.0; quotations are reproduced unmodified, attributed, and limited to evidence for individual judgements. The article, its supplement and third-party abstracts are **not** included. |
| **Methodological instruments** | TARGET checklist item wording; ROBINS-I V2 signalling questions, response options and algorithms as served by the MCP servers | Their respective authors (TARGET Statement group; ROBINS-I V2 development group) | Not covered by MIT or CC BY 4.0. Reproduced only as returned by the servers; cite the original instruments (README references 4 to 6). |
| **Other Black Swan Causal Labs products** | The `target-mcp`, `dagstudio-mcp` and `robins-i-mcp` servers; their manifests, rubrics, renders, stamped reports and generated code (`stages/03-dagstudio/dag/dag_v1.R`, `dag_v1.py`) reproduced as server outputs | Black Swan Causal Labs | Licensed separately under each product repository's own licence (Apache-2.0 at the pinned versions). Nothing in this repository relicenses those products, and they are not part of this repository's MIT or CC BY 4.0 grant. |
| **Platform and connector outputs** | PubMed connector responses (identifiers, metadata) | NCBI / connector provider | Subject to the provider's terms; retained only as provenance |

Trademarks and product names (Claude, Claude Projects, PubMed, ROBINS-I, TARGET) belong to their owners and are used descriptively.
