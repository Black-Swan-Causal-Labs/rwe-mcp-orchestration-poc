import json, hashlib, sys
base = "stages/"
cm = json.load(open(base + "03-dagstudio/inputs/covariate_mapping.json"))
ft = open(base + "01-pubmed/fulltext.PMC13341337.txt").read().splitlines()
sp = open(base + "02-target/supplement.DOM-28-7367-s001.txt").read().splitlines()
def L(lines, n): return lines[n-1].strip()
verbatim = {
"A": """Accept the proposed DAGs as illustrative representations for this interoperability experiment, rather than independently validated causal models.

Accept conditional exchangeability as the assumption encoded in V1, not as an established scientific fact. Retain V2 as the alternative unmeasured-confounding scenario.

The inclusion of variables in the authors' propensity-score model does not establish that all are true confounders. Preserve this limitation, including the grouping of 49 covariates into 14 nodes.

Accept calendar year as a plausible confounder and carry forward its reported residual imbalance. Do not infer the magnitude of residual confounding from imbalance alone.

Accept the ITT framework and competing-risk treatment of death. Retain uncertainty regarding positivity, consistency and non-informative censoring.""",
"B": """Approve the one-year UTI result, using the ITT estimand and empagliflozin relative to dapagliflozin. Document that this outcome was selected for the demonstration and was not designated as the primary outcome by the authors. Preserve and verify the reported treatment-contrast inconsistency.""",
"C": """Approve the measured covariate list as the working candidate set for this demonstration. Retain BMI, lifestyle, socioeconomic status and hygiene behaviors as potential unmeasured confounders, with their importance requiring justification."""}
out = {
 "schema": "mcp-stack/04-review/ratified_inputs v1",
 "stage": "04-review (human checkpoint)",
 "approved_by": "John (project owner), in project thread message [conversation-id redacted]",
 "approved_at_utc": "2026-12-10T02:10:40Z",
 "decision": "APPROVED WITH QUALIFICATIONS: proceed to ROBINS-I V2 stage (technical proof of concept)",
 "scope_note": "Technical interoperability POC, not formal scientific validation. No MCP server code to be modified.",
 "review_packet": "mcp-stack/03-dagstudio/review_packet.md",
 "qualifications_verbatim": verbatim,
 "qualifications_structured": {
  "A_causal_assumptions": [
   {"id":"A-1","item":"DAGs V1/V2","status":"accepted_as_illustrative","note":"Not independently validated causal models."},
   {"id":"A-2","item":"Conditional exchangeability (assumption A3)","status":"accepted_as_encoded_assumption","note":"Encoded in V1; not an established fact. V2 retained as the unmeasured-confounding alternative."},
   {"id":"A-3","item":"PS-model inclusion != confirmed confounding","status":"limitation_preserved","note":"Includes the 49-to-14 covariate grouping forced by DAG Studio's 50-node cap."},
   {"id":"A-4","item":"Calendar year","status":"accepted_as_plausible_confounder","carry_forward":"Reported residual imbalance: Table 1 index-year SMD 0.41 crude, 0.40 after IPTW; text: 'IPT weighting reduced all standardized mean differences to <= 0.01, except for initiation year (Figure S2)'.","constraint":"Do not infer magnitude of residual confounding from imbalance alone."},
   {"id":"A-5","item":"ITT framework; death as competing risk","status":"accepted","retain_uncertainty":["positivity","consistency","non-informative censoring"]}],
  "B_specified_result": {
   "result_id":"UTI1y_ITT_empa_vs_dapa",
   "outcome":"Urinary tract infection (diagnosis or dispensing of sulfamethizole, trimethoprim, pivmecillinam or nitrofurantoin) within 1 year",
   "estimand":"Intention-to-treat (effect of assignment to initiation strategy); ROBINS C4 = 'no_itt'",
   "contrast":"empagliflozin (intervention) relative to dapagliflozin (comparator)",
   "estimate":"RR 0.98 (95% CI 0.95 to 1.01); RD -0.2% (-0.6 to 0.1); weighted 1-year risk 10.3% empagliflozin vs 10.6% dapagliflozin",
   "location":"Abstract results; Results text; Table 2 row 'Urinary tract infections, 1 year'",
   "author_designated_primary": False,
   "selection_note":"Selected by the pipeline for the demonstration. The authors name no single primary outcome; UTI, GTI and phimosis are co-equal."},
  "C_confounders": {
   "status":"approved_as_working_candidate_set (demonstration only)",
   "measured_nodes": cm["measured_nodes"],
   "node_to_covariates": cm["node_to_covariates"],
   "n_covariates": len(cm["covariate_to_node"]),
   "flags": {"CalendarYear":"residual imbalance after IPTW reported; magnitude of residual confounding not inferred"},
   "unmeasured_potential_confounders_retained": ["BMI (only hospital-diagnosed obesity measured)","lifestyle","socioeconomic status","hygiene behaviours"],
   "unmeasured_note":"Retained as potential confounders; their importance requires justification (not asserted)."}
 },
 "treatment_contrast_inconsistency_verification": {
  "verified_by":"agent (claude-opus-5-5) text check against 01-pubmed/fulltext.PMC13341337.txt and 02-target/supplement.DOM-28-7367-s001.txt; not an MCP operation",
  "finding":"CONFIRMED. Labels say 'dapagliflozin versus empagliflozin' in places, but every reported ratio is empagliflozin/dapagliflozin.",
  "evidence": [
   {"source":"fulltext line 186 (Table 2 title)","text":L(ft,186)},
   {"source":"fulltext line 188 (Table 2 column order)","text":L(ft,188)},
   {"source":"fulltext line 191 (Table 2, UTI 1 year)","text":L(ft,191)},
   {"source":"fulltext line 184 (Results)","text":L(ft,184)},
   {"source":"fulltext line 150 (Methods, PS model)","text":L(ft,150)[:260]},
   {"source":"supplement line 156 (Table S4 title)","text":L(sp,156)},
   {"source":"supplement line 174 (Table S5 title)","text":L(sp,174)},
   {"source":"supplement line 7 (Table S1 scientific question)","text":L(sp,7)[:230]}],
  "arithmetic_check":"10.3 / 10.6 = 0.97 (crude ratio of rounded risks), consistent with reported RR 0.98 as empagliflozin/dapagliflozin; the inverse (dapa/empa) would be ~1.03. RD -0.2% is also empa minus dapa.",
  "resolution_for_stage_5":"Result assessed as empagliflozin relative to dapagliflozin (per B). The labelling inconsistency is a reporting issue; passed to ROBINS as context, not as a bias judgement."},
 "derived_robins_inputs": {
  "P1_confounders_file":"mcp-stack/05-robins/inputs/p1_confounders.json",
  "specify_result_C4":"no_itt"}
}
json.dump(out, open(base+"04-review/ratified_inputs.json","w"), indent=1, ensure_ascii=False)
print("ok")
