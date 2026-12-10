# Stage 4: ratified inputs (human review checkpoint)

**Decision:** John approved proceeding to ROBINS-I V2 with qualifications A, B and C (2026-12-10 02:10 UTC, project thread). This is a technical interoperability POC, not a scientific validation. No MCP server code is to be modified. The machine-readable version is `ratified_inputs.json`.

## Qualifications (verbatim)

**A. Causal assumptions**

Accept the proposed DAGs as illustrative representations for this interoperability experiment, rather than independently validated causal models.

Accept conditional exchangeability as the assumption encoded in V1, not as an established scientific fact. Retain V2 as the alternative unmeasured-confounding scenario.

The inclusion of variables in the authors' propensity-score model does not establish that all are true confounders. Preserve this limitation, including the grouping of 49 covariates into 14 nodes.

Accept calendar year as a plausible confounder and carry forward its reported residual imbalance. Do not infer the magnitude of residual confounding from imbalance alone.

Accept the ITT framework and competing-risk treatment of death. Retain uncertainty regarding positivity, consistency and non-informative censoring.

**B. Specified result**

Approve the one-year UTI result, using the ITT estimand and empagliflozin relative to dapagliflozin. Document that this outcome was selected for the demonstration and was not designated as the primary outcome by the authors. Preserve and verify the reported treatment-contrast inconsistency.

**C. Confounders**

Approve the measured covariate list as the working candidate set for this demonstration. Retain BMI, lifestyle, socioeconomic status and hygiene behaviors as potential unmeasured confounders, with their importance requiring justification.

## Structured

| Item | Ratified value |
|---|---|
| Result | 1-year UTI, ITT, empagliflozin vs dapagliflozin (reference). RR 0.98 (95% CI 0.95 to 1.01); RD -0.2% (-0.6 to 0.1); risks 10.3% vs 10.6% (Table 2) |
| Primary? | **No.** The pipeline chose it for the demo. The authors name no primary outcome (UTI, GTI and phimosis are co-equal) |
| ROBINS C4 | `no_itt` (ITT, no censoring at switch or discontinuation; Methods) |
| Confounders (P1) | 14 measured nodes covering 49 PS covariates (`03-dagstudio/inputs/covariate_mapping.json`), approved as a working candidate set only |
| Calendar year | Plausible confounder. Residual imbalance carried forward: index-year SMD 0.41 crude and 0.40 after IPTW (Table 1). Magnitude of residual confounding is **not** inferred from this |
| Unmeasured, retained | BMI (only hospital-diagnosed obesity is measured), lifestyle, SES, hygiene behaviours. Their importance needs justification and is not asserted |
| Retained uncertainty | Positivity, consistency, non-informative censoring (not stated by the authors) |
| DAGs | V1 and V2 are illustrative. Exchangeability is the V1 assumption, not a fact. PS inclusion does not prove a variable is a confounder |

## Treatment-contrast inconsistency: verified

The labels say "dapagliflozin versus empagliflozin", but every reported ratio is empagliflozin over dapagliflozin. The check was done by the agent against the text; it is not an MCP operation.

- Table 2 title: "...dapagliflozin versus empagliflozin initiators", yet the empagliflozin columns come first and the 1-year UTI row reads 10.3 (empa) and 10.6 (dapa), with RD −0.2 and RR 0.98.
- Results text: "10.3% ... for empagliflozin versus 10.6% ... for dapagliflozin ... RR was 0.98".
- Methods: the PS model predicts "initiating dapagliflozin versus empagliflozin".
- Tables S4 and S5 titles: "dapagliflozin initiators compared with empagliflozin initiators". Table S1 scientific question: "empagliflozin versus dapagliflozin".
- Arithmetic: 10.3/10.6 ≈ 0.97, which is consistent with RR 0.98 as empa/dapa. The inverse would be about 1.03.

**Handling:** the result is assessed as empagliflozin relative to dapagliflozin, per B. The inconsistency is recorded as a reporting issue and passed to ROBINS as context. It is not treated as a bias judgement.
