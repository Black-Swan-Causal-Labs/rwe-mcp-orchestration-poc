# Causal assumptions encoded in the stage 3 DAGs

Paper: Ljungberg et al. 2026, *Diabetes Obes Metab*, PMC13341337 (empagliflozin vs dapagliflozin, urogenital adverse events). The paper has **no explicit DAG** (no "DAG" or "directed acyclic" in main text or supplement). DAG Studio's tool descriptions ask the agent to surface the *construct vs reproduce* ambiguity: these DAGs **reproduce the paper's implied structural assumptions** (what it adjusts for, its estimand, its competing-risk handling, what it calls unmeasured). Edges the paper does not support are marked as agent-proposed. Nothing here comes from outside literature beyond plausibility of agent-proposed edges.

Source key: **P** = stated or implied by the paper (quote in `02-target/tte_spec.json`), **A** = agent-proposed, needs human approval.

| # | Assumption | Source | Encoded as | Tested by DAG Studio |
|---|---|---|---|---|
| A1 | Exposure is initiation of empagliflozin vs dapagliflozin (reference); ITT total effect | P (Table S1 estimand) | `SGLT2i_Empa -> UTI_1y` | all calls |
| A2 | Every PS covariate (49, grouped into 14 nodes) is a common cause of drug choice and UTI | P (implied by PS model) | each node -> exposure and -> outcome | analyze_dag V1 |
| A3 | **Conditional exchangeability**: no unmeasured factor affects drug choice except through the measured covariates | P (Table S1: "We assume random assignment after IPTW...") | V1: latents BMI, Lifestyle, SES, Hygiene have no edge into exposure | V1 vs V2 contrast |
| A4 | BMI, lifestyle, SES and hygiene affect UTI and some measured covariates | P names them unmeasured; edges A | latent nodes, 12 edges | V1, V2 |
| A5 | Calendar year affects both drug choice (practice changed over time) and UTI ascertainment | P (choice); A (outcome edge) | `CalendarYear -> exposure, outcome` | check without CalendarYear |
| A6 | Covariate-to-covariate structure (15 edges, e.g. Age -> DiabetesDuration, DiabetesComplications -> eGFR, BMI -> HbA1c) | A | edges | affects path structure only |
| A7 | Death is a post-baseline competing event caused partly by treatment; it must not be conditioned on | P (Aalen-Johansen, death as competing risk) | `exposure -> Death -> UTI_1y` | overadjustment check |
| A8 | Treatment discontinuation/switch is post-baseline; ITT ignores it | P (ITT; on-treatment only as sensitivity) | `exposure -> Discontinuation_Switch -> UTI` | overadjustment check |
| A9 | Glycosuria mediates the drug effect on UTI | A (mechanism; paper does not model) | `exposure -> Glycosuria -> UTI` | overadjustment check |
| A10 | No selection at baseline beyond eligibility (12-month residence, metformin use, eGFR >= 30); censoring by emigration/administrative end is non-informative | P (eligibility); A (non-informative censoring, not stated by authors; TARGET leaf 6g "not reported") | not encoded (no selection node) | not tested |
| A11 | Positivity and consistency hold | not stated by authors (TARGET 6g) | not encodable in a DAG | not tested |

## Sensitivity structure (V2)
Same as V1 plus `BMI -> exposure` and `SES -> exposure`: prescribers' choice depends on body weight beyond hospital-diagnosed obesity, or on practice/region/socioeconomic patterns. This violates A3.

## What DAG Studio cannot check
DAG Studio verifies analyses *given* a DAG. It does not check that the DAG is right, that variables are measurable, or that the 14 groupings are valid composites. All results are conditional on the assumptions above.
