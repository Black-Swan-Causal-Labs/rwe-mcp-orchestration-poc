import json, sys
uc = open('$WORKDIR/user_content.txt').read()
A = json.load(open('$WORKDIR/assessment.json'))
leaf = {i['id']: i for i in A['items']}
def Q(s):
    n = uc.find(s); assert n >= 0, s[:80]; assert uc.count(s) >= 1
    return {"quote": s, "char_start": n, "char_end": n + len(s), "source": "supplement:DOM-28-7367-s001.docx" if n >= 37832 else "main"}
def L(*ids): return [{"leaf": i, "verdict": leaf[i]["verdict"]} for i in ids]
conf_groups = {
 "demographics_calendar": ["age", "sex (male)", "index (calendar) year 2015-2022"],
 "diabetes_related": ["diabetes duration", "retinopathy", "neuropathy", "nephropathy", "insulin therapy", "GLP-1RA", "DPP4 inhibitors", "sulfonylureas", "other diabetes treatment", "HbA1c category (<6.5, 6.5-7.4, >=7.5, missing)", "eGFR category (<45, 45-59, 60-89, >=90, missing)"],
 "comorbidities": ["atherosclerotic cardiovascular disease", "heart failure", "solid cancer (not urogenital)", "urogenital cancer", "haematological cancer", "COPD", "hospital-diagnosed obesity", "urological surgery", "genital surgery", "UTI 1 year prior", "GTI 1 year prior", "UTI 10 years prior", "GTI 10 years prior", "benign prostatic hypertrophy", "urinary incontinence", "urinary stone/obstruction", "psoriasis", "lichen planus", "lichen sclerosus", "dermatitis and eczema"],
 "comedications": ["antihypertensive drugs", "thiazide diuretics", "loop diuretics", "statins", "antiplatelet drugs", "oral glucocorticoids", "topical glucocorticoids", "NSAIDs", "immunosuppressive drugs", "hormone replacement therapy"],
 "frailty_social_markers": ["mental disorder", "alcoholism", "dementia", "hospital outpatient contacts 1 year prior (0, 1-2, >=3)", "hospital admissions 1 year prior (0, 1-4, >=5)"],
}
spec = {
 "schema": "mcp-stack/02-target/tte_spec v1",
 "intended_consumer": "Stage 3 DAG Studio (dagstudio-mcp 0.3.0). Node names below are suggestions; DAG Studio is stateless and receives the DAG the agent writes.",
 "provenance": {
  "what_this_is": "Agent-structured extraction of the target trial specification and emulation. TARGET MCP 0.2.0 has NO spec-extraction tool; it assesses reporting completeness. Every field below is anchored to verbatim quotes located (char offsets) in the exact text TARGET ingested (assess_manuscript.user_content, text_sha256 below), and cross-referenced to the TARGET leaf verdicts from the stamped assessment.",
  "extracted_by": "claude-opus-5-5 (orchestrator), not an MCP tool",
  "target_text_sha256": A["text_sha256"], "target_stamp": "TGT-73592AA95DAD", "target_spec_version": A["spec_version"],
  "paper": {"pmid": "42236297", "pmcid": "PMC13341337", "doi": "10.1111/dom.70937", "citation": A["citation"]},
  "primary_source_for_spec": "Supplement Table S1 (target trial vs emulation), with main-text sections 2.2-2.7 and Table 1",
 },
 "scientific_question": {"value": "Comparative effect of empagliflozin vs dapagliflozin on UTI, GTI and phimosis in adults with type 2 diabetes", "evidence": [Q("Among individuals with type 2 diabetes, what is the comparative effect of empagliflozin versus dapagliflozin on the risk of urinary tract infections, genital tract infections, and phimosis?")]},
 "design": {"value": "Active-comparator new-user cohort emulating a target trial; nationwide Danish registries (CPR, DNPR, NPR, RLRR)", "evidence": [Q("This population‐based, active‐comparator, new‐user cohort study emulating a target trial included adult metformin users initiating empagliflozin or dapagliflozin during 2015–2022.")], "target_leaves": L("1a", "5")},
 "eligibility": {
  "target_trial": ["age >= 18 years", "type 2 diabetes treated with metformin within past 365 days", "no prior or current SGLT2i", "no kidney failure (eGFR < 30 mL/min/1.73 m2)"],
  "emulation_deviations": ["additionally required >= 12 months residence in Denmark before index (baseline data availability)"],
  "operationalisation": "metformin redeemed in preceding year; eGFR = most recent measurement before initiation",
  "enrolment_period": "2015-01-01 to 2022-12-31",
  "evidence": [Q("Type 2 diabetes treated with metformin within the past 365 days."), Q("Same. In addition, patients were required to have resided in Denmark for at least 12 months before initiating treatment to ensure availability of baseline characteristics."), Q("The eGFR value used was the most recent measurement prior to treatment initiation.")],
  "target_leaves": L("6a", "7a")},
 "treatment_strategies": {
  "arms": [{"id": "empagliflozin", "definition": "initiate empagliflozin 10 or 25 mg once daily (max 25 mg) for duration of follow-up unless contraindication", "atc": ["A10BK03", "A10BD19", "A10BD20", "A10BD27"]},
           {"id": "dapagliflozin", "definition": "initiate dapagliflozin 5 or 10 mg once daily (max 10 mg) for duration of follow-up unless contraindication", "atc": ["A10BK01", "A10BD15", "A10BD21", "A10BD25"]}],
  "background_therapy": "all other glucose-lowering therapies allowed; physicians may adjust antihyperglycaemic treatment",
  "blinding": "open label (not blinded)",
  "evidence": [Q("Empagliflozin starting at 10 mg or 25 mg and escalating to a maximum of 25 mg, or"), Q("Dapagliflozin starting at 5 mg or 10 mg and escalating to a maximum of 10 mg"), Q("All other glucose‐lowering therapies were allowed as background treatment, reflecting routine clinical care.")],
  "target_leaves": L("6b", "7b")},
 "assignment": {
  "target_trial": "randomised 1:1, unblinded",
  "emulation": "classified by first SGLT2i dispensing after eligibility; conditional exchangeability assumed after stabilised IPT weighting on predefined baseline covariates; calendar year NOT fully balanced",
  "evidence": [Q("Randomly assigned in a 1:1 ratio to receive either the defined dose of empagliflozin or dapagliflozin"), Q("We assume random assignment after inverse-probability of treatment weighting based on predefined characteristics, to balance the distribution of potential confounders across the two treatment cohorts."), Q("Because treatment choice evolved over calendar time reflecting changes in clinical practice, complete balance for calendar year was not achieved")],
  "target_leaves": L("6c", "7c")},
 "time_zero": {"value": "index date = date of first reimbursed prescription of empagliflozin or dapagliflozin; eligibility, assignment and start of follow-up aligned", "evidence": [Q("The index date was defined as the date of the first reimbursed prescription for either drug.")], "target_leaves": L("6d", "7d")},
 "follow_up": {
  "start": "index date", "max_duration_years": 5, "administrative_end": "2024-01-31",
  "end_events_target_trial_table_S1": ["outcome", "emigration", "5 years", "administrative censoring"],
  "end_events_main_text": ["outcome", "death", "emigration", "5 years", "study end"],
  "discrepancy": "Table S1 omits death from end-of-follow-up; main text includes it and the analysis treats death as a competing event.",
  "evidence": [Q("Intention-to-treat: From treatment assignment until an outcome, emigration, five-years of follow-up, or 31 January 2024 (administrative censoring), whichever occurs first"), Q("Follow‐up continued until the occurrence of an outcome, death, emigration, a maximum of 5 years or study end (January 31, 2024), whichever came first.")],
  "target_leaves": L("6d", "7d", "10")},
 "outcomes": {
  "list": [
   {"id": "UTI", "definition": "first hospital inpatient/outpatient diagnosis (nephritis, renal abscess, cystitis, urethritis, urethral abscess) OR redemption of sulfamethizole, trimethoprim, pivmecillinam or nitrofurantoin", "icd10": "N10, N11, N12, N136, N151, DN30 except N304, N340-341, N390", "atc": ["J01EB02", "J01EA", "J01CA08", "J01XE01"], "population": "all"},
   {"id": "GTI", "definition": "first hospital diagnosis of urogenital candidiasis/balanitis/vaginitis/vulvitis OR reimbursed clotrimazole", "icd10": "B373, B374, N481, N493, N771, N760-763, N7682", "atc": ["D01AC01"], "population": "all"},
   {"id": "phimosis", "definition": "hospital diagnosis (inpatient or outpatient)", "icd10": "N47", "population": "males only (PS and weights re-estimated in males)"}],
  "primary_outcome_named_by_authors": None,
  "note": "The paper reports three co-equal outcomes and never names a primary outcome.",
  "evidence": [Q("UTI, GTI and phimosis were assessed as separate outcomes and identified from the Danish National Patient Registry and the Danish National Prescription Registry.")],
  "target_leaves": L("6e", "7e")},
 "specified_result_provisional": {
  "status": "PROVISIONAL, pipeline choice pending human review checkpoint (stage 4); not an author designation",
  "outcome": "UTI", "horizon": "1 year", "estimand": "intention-to-treat", "measure": "risk ratio",
  "estimate": {"rr": 0.98, "ci95": [0.95, 1.01], "rd_pct": -0.2, "rd_ci95": [-0.6, 0.1], "risk_empagliflozin_pct": 10.3, "risk_dapagliflozin_pct": 10.6},
  "orientation_flag": "Methods say RDs/RRs compare 'dapagliflozin and empagliflozin users' and Table S4/S5 titles say 'dapagliflozin initiators compared with empagliflozin', but the numbers (10.3 vs 10.6 -> RR 0.98, RD -0.2) are empagliflozin relative to dapagliflozin. Treat as RR(empa/dapa) and confirm at review.",
  "evidence": [Q("The 1‐year risk of UTI was nearly identical for empagliflozin and dapagliflozin initiators: 10.3% (95% CI, 10.1–10.6) for empagliflozin versus 10.6% (95% CI, 10.3–10.9) for dapagliflozin."), Q("The corresponding RD was −0.2% (95% CI, −0.6–0.1) and the RR was 0.98 (95% CI, 0.95–1.01).")]},
 "causal_contrast": {
  "estimand": "intention-to-treat (effect of being assigned to / initiating either strategy)", "secondary": "on-treatment (censor at discontinuation or switch, 180-day grace period), sensitivity only",
  "competing_events": "death treated as competing risk (Aalen-Johansen)", "effect_measures": ["cumulative risk at 1, 3, 5 years", "risk difference", "risk ratio"],
  "evidence": [Q("Causal estimand\tIntention-to-treat: The effect of being assigned to either treatment strategy."), Q("We compared initiators of dapagliflozin with initiators of empagliflozin using an intention‐to‐treat approach, classifying individuals according to their initial treatment on their index date and following them for the entire study period, regardless of subsequent changes in therapy.")],
  "target_leaves": L("6f", "7f")},
 "identifying_assumptions": {
  "stated": ["conditional exchangeability given predefined baseline covariates (via IPTW)"],
  "not_stated_in_specification": ["exchangeability for censoring (emigration/administrative)", "positivity", "consistency"],
  "acknowledged_threats": ["calendar-year imbalance not resolved", "unmeasured: lifestyle, socioeconomic status, hygiene behaviours, BMI (BMI checked in external DD2 cohort)"],
  "evidence": [Q("Detailed data on lifestyle factors, socioeconomic status, hygiene‐related behaviours and BMI were not available.")],
  "target_leaves": L("6g", "7g.i", "7g.ii")},
 "analysis": {
  "adjustment": "stabilised IPT weights from logistic-regression PS (dapagliflozin vs empagliflozin); balance by SMD < 0.1; weights re-estimated in males for phimosis",
  "estimator": "IPT-weighted Aalen-Johansen cause-specific cumulative incidence, death as competing risk; 500 bootstrap samples for 95% CI",
  "missing_data": "complete case (HbA1c, eGFR missing categories also appear in Table 1)",
  "subgroups": ["sex", "age", "HbA1c", "eGFR", "diabetes duration", "calendar period"],
  "sensitivity": ["on-treatment with 180-day grace period", "severe outcome definitions"],
  "software": "R 4.3",
  "evidence": [Q("Propensity scores (PSs) were computed using logistic regression models predicting the probability of initiating dapagliflozin versus empagliflozin."), Q("IPT‐weighted cause‐specific cumulative risk curves for UTI, GTI and phimosis were estimated using the Aalen–Johansen method, accounting for death as a competing risk.")],
  "target_leaves": L("6h", "7h.i", "7h.ii")},
 "confounders": {
  "role": "baseline covariates entered in the propensity score model (all Table 1 variables per Table S1 emulation row)",
  "groups": conf_groups,
  "n_variables": sum(len(v) for v in conf_groups.values()),
  "lookback": "1 year for prescriptions, 10 years for hospital diagnoses",
  "known_unmeasured": ["BMI (only hospital-diagnosed obesity)", "lifestyle", "socioeconomic status", "hygiene behaviours"],
  "residual_imbalance": ["calendar year of initiation"],
  "evidence": [Q("Data on covariates were obtained from nationwide registries and are listed in Tables 1 and S2."), Q("Same, except all baseline covariates used to calculate the inverse probability weights"), Q("IPT weighting reduced all standardized mean differences to ≤ 0.01, except for initiation year (Figure S2).")],
  "status": "author-reported adjustment set; NOT yet ratified as the prespecified confounder list (human checkpoint stage 4 / ROBINS gate P1)"},
 "dag_studio_seed": {
  "exposure": "SGLT2i_choice (empagliflozin vs dapagliflozin)", "outcome": "UTI_1y",
  "measured_covariate_nodes": ["Age", "Sex", "CalendarYear", "DiabetesDuration", "DiabetesComplications", "GlucoseLoweringTx", "HbA1c", "eGFR", "PriorUrogenitalInfection", "UrogenitalPathology_Surgery", "Comorbidities", "Comedications", "Frailty_HealthcareUse", "Obesity_dx"],
  "unmeasured_nodes": ["BMI", "Lifestyle", "SES", "Hygiene"],
  "competing_event": "Death",
  "note": "Seed only; the DAG structure must be written by the stage-3 agent and reviewed at stage 4."},
 "reporting_discrepancies_found": [
  "Main text cites BMI comparison as Table S7; supplement labels it Table S6.",
  "Table S1 follow-up omits death; main text includes it.",
  "Contrast orientation wording (dapa vs empa) vs reported numbers (empa/dapa).",
  "No primary outcome designated.",
  "Supplement title page misspells first author ('Ljungerg')."]
}
json.dump(spec, open(sys.argv[1], 'w'), indent=2, ensure_ascii=False)
print("ok", spec["confounders"]["n_variables"])
