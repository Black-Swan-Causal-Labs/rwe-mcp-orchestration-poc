"""Transform 02-target/tte_spec.json into DAG Studio inputs (agent-written; every step logged).
Writes inputs/*.dagitty, inputs/covariate_mapping.json, inputs/transformations.json."""
import json, sys, os
SPEC = sys.argv[1]; OUT = sys.argv[2]
spec = json.load(open(SPEC))
groups = spec["confounders"]["groups"]
all49 = [v for g in groups.values() for v in g]
assert len(all49) == 49, len(all49)

# T1: 49 author covariates -> 14 grouped nodes (dag_studio_seed names). Forced: server caps DAGs at 50 nodes.
NODE_OF = {
 "age":"Age","sex (male)":"Sex","index (calendar) year 2015-2022":"CalendarYear",
 "diabetes duration":"DiabetesDuration","retinopathy":"DiabetesComplications","neuropathy":"DiabetesComplications",
 "nephropathy":"DiabetesComplications","insulin therapy":"GlucoseLoweringTx","GLP-1RA":"GlucoseLoweringTx",
 "DPP4 inhibitors":"GlucoseLoweringTx","sulfonylureas":"GlucoseLoweringTx","other diabetes treatment":"GlucoseLoweringTx",
 "HbA1c category (<6.5, 6.5-7.4, >=7.5, missing)":"HbA1c","eGFR category (<45, 45-59, 60-89, >=90, missing)":"eGFR",
 "atherosclerotic cardiovascular disease":"Comorbidities","heart failure":"Comorbidities","solid cancer (not urogenital)":"Comorbidities",
 "urogenital cancer":"UrogenitalPathology_Surgery","haematological cancer":"Comorbidities","COPD":"Comorbidities",
 "hospital-diagnosed obesity":"Obesity_dx","urological surgery":"UrogenitalPathology_Surgery","genital surgery":"UrogenitalPathology_Surgery",
 "UTI 1 year prior":"PriorUrogenitalInfection","GTI 1 year prior":"PriorUrogenitalInfection","UTI 10 years prior":"PriorUrogenitalInfection",
 "GTI 10 years prior":"PriorUrogenitalInfection","benign prostatic hypertrophy":"UrogenitalPathology_Surgery",
 "urinary incontinence":"UrogenitalPathology_Surgery","urinary stone/obstruction":"UrogenitalPathology_Surgery",
 "psoriasis":"Comorbidities","lichen planus":"UrogenitalPathology_Surgery","lichen sclerosus":"UrogenitalPathology_Surgery",
 "dermatitis and eczema":"Comorbidities",
 "antihypertensive drugs":"Comedications","thiazide diuretics":"Comedications","loop diuretics":"Comedications","statins":"Comedications",
 "antiplatelet drugs":"Comedications","oral glucocorticoids":"Comedications","topical glucocorticoids":"Comedications","NSAIDs":"Comedications",
 "immunosuppressive drugs":"Comedications","hormone replacement therapy":"Comedications",
 "mental disorder":"Frailty_HealthcareUse","alcoholism":"Frailty_HealthcareUse","dementia":"Frailty_HealthcareUse",
 "hospital outpatient contacts 1 year prior (0, 1-2, >=3)":"Frailty_HealthcareUse","hospital admissions 1 year prior (0, 1-4, >=5)":"Frailty_HealthcareUse",
}
missing = [v for v in all49 if v not in NODE_OF]; assert not missing, missing
seed = spec["dag_studio_seed"]
measured = seed["measured_covariate_nodes"]; assert set(NODE_OF.values()) == set(measured), set(measured) ^ set(NODE_OF.values())
latent = seed["unmeasured_nodes"]
X, Y = "SGLT2i_Empa", "UTI_1y"   # T2: exposure coded empagliflozin (vs dapagliflozin) to match RR(empa/dapa) numbers

E = []  # (src, tgt, basis)
for m in measured:   # T3: paper-implied: every PS covariate is a common cause of treatment choice and outcome
    E += [(m, X, "paper: covariate in PS model (predicts initiation)"), (m, Y, "paper: covariate in PS model (confounder)")]
E += [(X, Y, "effect of interest (ITT)")]
inter = [("Age","DiabetesDuration"),("Age","Comorbidities"),("Age","Frailty_HealthcareUse"),("Age","eGFR"),("Age","UrogenitalPathology_Surgery"),
 ("Sex","UrogenitalPathology_Surgery"),("Sex","PriorUrogenitalInfection"),("DiabetesDuration","DiabetesComplications"),
 ("DiabetesDuration","GlucoseLoweringTx"),("DiabetesComplications","eGFR"),("HbA1c","GlucoseLoweringTx"),("Comorbidities","Comedications"),
 ("Comorbidities","Frailty_HealthcareUse"),("CalendarYear","GlucoseLoweringTx"),("UrogenitalPathology_Surgery","PriorUrogenitalInfection")]
E += [(a, b, "agent-proposed covariate-covariate edge (not from paper)") for a, b in inter]
lat = [("BMI","Obesity_dx"),("BMI","HbA1c"),("BMI","Comorbidities"),("BMI",Y),("Lifestyle","BMI"),("Lifestyle","Comorbidities"),("Lifestyle",Y),
 ("SES","Lifestyle"),("SES","Hygiene"),("SES","Comorbidities"),("SES","Frailty_HealthcareUse"),("Hygiene",Y)]
E += [(a, b, "paper names factor as unmeasured; agent-proposed edge") for a, b in lat]
post = [(X,"Glycosuria","agent-proposed mediator (SGLT2i mechanism); post-baseline"),("Glycosuria",Y,"agent-proposed mediator"),
 (X,"Discontinuation_Switch","post-baseline; defines on-treatment censoring"),("Discontinuation_Switch",Y,"post-baseline"),
 (X,"Death","post-baseline competing event (paper: Aalen-Johansen)"),("Death",Y,"competing event prevents outcome"),
 ("Age","Death","agent-proposed"),("Comorbidities","Death","agent-proposed"),("Frailty_HealthcareUse","Death","agent-proposed")]
E += post
# V2 (sensitivity): acknowledged unmeasured factors also drive drug choice -> violates paper's exchangeability assumption
V2_EXTRA = [("BMI", X, "sensitivity: prescriber choice depends on body weight beyond hospital-diagnosed obesity"),
            ("SES", X, "sensitivity: practice/region/SES-related prescribing preference")]

def dagitty(edges):
    lines = [f"{X} [exposure]", f"{Y} [outcome]"] + [f"{l} [latent]" for l in latent]
    lines += [f"{a} -> {b}" for a, b, _ in edges]
    return "dag {\n  " + "\n  ".join(lines) + "\n}"
os.makedirs(OUT, exist_ok=True)
open(f"{OUT}/dag_v1_paper_assumption.dagitty","w").write(dagitty(E))
open(f"{OUT}/dag_v2_unmeasured_sensitivity.dagitty","w").write(dagitty(E + V2_EXTRA))
# 49-variable attempt (ungrouped) to test server limits
def sid(s): return "C_" + "".join(ch if ch.isalnum() else "_" for ch in s)[:40]
full = [f"{X} [exposure]", f"{Y} [outcome]", f"{X} -> {Y}"] + [f"{sid(v)} -> {X}\n  {sid(v)} -> {Y}" for v in all49]
open(f"{OUT}/dag_ungrouped_49.dagitty","w").write("dag {\n  " + "\n  ".join(full) + "\n}")
paper_set = sorted(measured)
json.dump({"exposure": X, "outcome": Y, "measured_nodes": measured, "latent_nodes": latent,
  "post_baseline_nodes": ["Glycosuria","Discontinuation_Switch","Death"],
  "paper_adjustment_set": paper_set, "covariate_to_node": NODE_OF,
  "node_to_covariates": {m: [v for v in all49 if NODE_OF[v]==m] for m in measured},
  "edges_v1": [{"src":a,"tgt":b,"basis":c} for a,b,c in E], "edges_v2_extra": [{"src":a,"tgt":b,"basis":c} for a,b,c in V2_EXTRA]},
  open(f"{OUT}/covariate_mapping.json","w"), indent=1)
print(len(E), "edges v1;", len(measured)+len(latent)+5, "nodes")
