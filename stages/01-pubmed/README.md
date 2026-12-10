# Stage 1: PubMed selection (handoff)

Selected: Ljungberg C, et al. Empagliflozin versus dapagliflozin and urogenital adverse events in type 2 diabetes: a target trial emulation. Diabetes Obes Metab 2026;28(8):7367-7379.
PMID 42236297 | PMCID PMC13341337 | DOI 10.1111/dom.70937 | Licence (PMC page) CC BY-NC-ND 4.0

For downstream stages:
- Manuscript text for TARGET parse_manuscript: fulltext.PMC13341337.txt (parse_pmcid will fail: Europe PMC blocked).
- Structured seed (agent-extracted, NOT an MCP output): article_record.json.
- Supplement DOM-28-7367-s001.docx (holds Table S1 target trial spec, Table S2 code lists): NOT retrieved; expected at mcp-stack/01-pubmed/supplements/ after user upload.
  https://pmc.ncbi.nlm.nih.gov/articles/instance/13341337/bin/DOM-28-7367-s001.docx
- Open items for the human review checkpoint: primary-outcome choice (paper has 3 co-equal outcomes; pipeline uses 1-year UTI RR 0.98 [0.95-1.01]) and contrast orientation inconsistency. See article_record.json -> agent_interpretations_requiring_review.
- Provenance of every call: provenance.json. Raw connector responses: raw/.
