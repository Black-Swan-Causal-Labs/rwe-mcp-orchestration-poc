# Stage 4 human review packet (prepared by stage 3, DAG Studio)

**For John.** Approve, edit or reject each item in sections A, B and C below. Stage 5 (ROBINS-I V2) must not start until you do. ROBINS-I gate P1 needs the ratified confounder list from C, and `specify_result` needs B, including the ITT vs per-protocol choice.

Paper: Ljungberg et al. 2026, DOM 28(8):7367-79, PMID 42236297 / PMC13341337. TARGET stamp TGT-73592AA95DAD. DAG Studio engine 0.3.0+ba5488d (35/35 validation cases pass, dagitty concordance 15/15).

## What DAG Studio found (all conditional on the agent-written DAG)

1. **Under the paper's own assumption (V1), the paper's covariate set is sufficient and contains no overadjustment** (`check_overadjustment`: ok). This is close to true by construction, because V1 encodes the paper's exchangeability claim. The engine finds exactly one minimal sufficient set, and it equals the paper's 14 grouped nodes.
2. **Calendar year is indispensable.** Without it, the set is insufficient because the path exposure <- CalendarYear -> UTI stays open (ADJ_INSUFFICIENT). The paper reports that IPTW did *not* balance initiation year (SMD stayed above 0.01). So residual confounding by calendar time is the most concrete threat that the DAG flags. In a linear toy simulation (`compute_bias`, not the paper's data), dropping calendar year leaves a bias of +0.35 on a true effect of 1.25.
3. **Do not condition on post-baseline variables.** Adding Death, Discontinuation/Switch or Glycosuria is flagged as OVERADJ_DESCENDANT. This supports the paper's competing-risk handling of death (the toy simulation shows a bias of -0.24 if death is conditioned on) and supports keeping ITT as the primary analysis.
4. **If BMI or SES influence the choice between empagliflozin and dapagliflozin (V2), the effect is not identifiable from measured covariates** (IDENT_NONE). Both latent factors would have to be adjusted for, which is impossible. In the pruned V2, conditioning on Comorbidities also opens a collider path (BMI -> Comorbidities <- SES).
5. **Subgroup variables** (sex, age, HbA1c, eGFR, diabetes duration, calendar period) are all classed as "pure-interaction" because each has a direct edge to UTI. Each is also a confounder, so subgroup effects need within-stratum adjustment. The tool reports only one type per modifier.

## A. Causal assumptions to approve
See `assumptions.md` for the full table (A1 to A11). The decisions that matter:

| ID | Assumption | Proposed |
|---|---|---|
| A3 | No unmeasured factor (BMI, lifestyle, SES, hygiene) drives empa vs dapa choice except through measured covariates | Accept as the paper's assumption, and flag it as **the key untestable assumption**. Both drugs are same-class SGLT2i, which makes it plausible, but V2 shows the result depends on it |
| A5 | Calendar year is a confounder | Accept. It is carried forward as a known residual-imbalance issue |
| A4, A6, A9 | Agent-proposed edges (latent-to-covariate, covariate-to-covariate, glycosuria mediator) | Accept as illustrative. They do not change the sufficiency verdict |
| A7 | Death is a competing event and must not be conditioned on | Accept (matches the paper) |
| A10, A11 | Non-informative censoring, positivity, consistency | Not stated by authors (TARGET leaf 6g not reported). Carry to ROBINS |

## B. Specified result (provisional, needs your confirmation)
- **Outcome:** UTI at 1 year, all initiators. The paper names **no primary outcome**. UTI, GTI and phimosis are co-equal.
- **Estimate:** RR 0.98 (95% CI 0.95 to 1.01); RD -0.2% (-0.6 to 0.1); risks 10.3% empa vs 10.6% dapa.
- **Estimand:** ITT (assignment to initiation strategy). For ROBINS `specify_result`, `accounts_for_deviations` = ITT / effect of assignment.
- **Orientation:** treat as empagliflozin relative to dapagliflozin (see open issue 1).

## C. Confounders to ratify (for ROBINS gate P1)
Proposed: the authors' 49 PS covariates, grouped below, with calendar year marked as imbalanced after weighting. The mapping is in `inputs/covariate_mapping.json`.

| Node | Covariates |
|---|---|
| Age, Sex | age; sex |
| CalendarYear | index year 2015 to 2022 (**imbalanced after IPTW**) |
| DiabetesDuration | diabetes duration |
| DiabetesComplications | retinopathy, neuropathy, nephropathy |
| GlucoseLoweringTx | insulin, GLP-1RA, DPP4i, sulfonylureas, other |
| HbA1c / eGFR | categories incl. missing |
| PriorUrogenitalInfection | UTI and GTI in prior 1 y and 10 y |
| UrogenitalPathology_Surgery | urogenital cancer, urological/genital surgery, BPH, incontinence, stone/obstruction, lichen planus, lichen sclerosus |
| Comorbidities | ASCVD, heart failure, solid and haematological cancer, COPD, psoriasis, dermatitis/eczema |
| Comedications | antihypertensives, thiazides, loop diuretics, statins, antiplatelets, oral/topical glucocorticoids, NSAIDs, immunosuppressants, HRT |
| Frailty_HealthcareUse | mental disorder, alcoholism, dementia, outpatient contacts, admissions |
| Obesity_dx | hospital-diagnosed obesity |

**Important confounders not measured** (declare to ROBINS as unadjusted): BMI (only hospital-diagnosed obesity; the authors checked this in an external DD2 cohort), lifestyle, socioeconomic status, hygiene behaviours.

## Open issues carried forward from TARGET
1. **Reversed contrast wording.** The Methods and the Table S4/S5 titles say "dapagliflozin vs empagliflozin", but the reported numbers are empagliflozin/dapagliflozin. The DAG codes the exposure as empagliflozin (T2).
2. **Death missing from follow-up end in Table S1.** The main text includes it and the analysis treats it as a competing event. The DAG follows the main text (A7).
3. No primary outcome named. Item B above is a pipeline choice, not an author designation.
4. Other reporting slips: BMI table cited as S7 but labelled S6; first author misspelled on the supplement.

## Simplified DAG (V1; latents dashed; V2 adds the red edges)
```mermaid
graph LR
  L[14 measured covariate nodes<br/>incl. CalendarYear] --> X[Empagliflozin vs dapagliflozin]
  L --> Y[UTI at 1 year]
  X --> Y
  U([BMI, Lifestyle, SES, Hygiene<br/>unmeasured]) -.-> L
  U -.-> Y
  U -. V2 only .-> X
  X --> D[Death, competing] --> Y
  X --> S[Discontinuation/switch] --> Y
  X --> G[Glycosuria] --> Y
  linkStyle 5 stroke:red
```
Full DAG: `dag/dag_v1_paper_assumption.dagitty` (23 nodes, 65 edges). The R and Python code are in `dag/`, and the canvas link is `dag/dagstudio_canvas_url_v1.txt` (it points to the hosted DAG Studio viewer, which this pipeline did not use).
