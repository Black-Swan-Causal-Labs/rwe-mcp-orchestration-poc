# Integrated methodological assessment: Ljungberg et al. (2026)

> **Status: PROVISIONAL. Technical demonstration, not a scientific appraisal.**
> The ROBINS-I V2 result below is **not final**: two reviewer-prior answers (1.1 and 4.3) await human ratification, and the ROBINS-I V2 instrument used is a **draft** (20 Nov 2025). The specified result was chosen for the demonstration; the authors did not designate it as primary. Nothing here should be cited as an assessment of the study's validity.

**Article.** Ljungberg C, Bonnesen K, Schmidt M, et al. Empagliflozin versus dapagliflozin and urogenital adverse events in type 2 diabetes: a target trial emulation. *Diabetes Obes Metab.* 2026;28(8):7367–7379. doi:[10.1111/dom.70937](https://doi.org/10.1111/dom.70937). PMID 42236297; [PMC13341337](https://pmc.ncbi.nlm.nih.gov/articles/PMC13341337/). Supplement: [DOM-28-7367-s001.docx](https://pmc.ncbi.nlm.nih.gov/articles/instance/13341337/bin/DOM-28-7367-s001.docx). Licence CC BY-NC-ND 4.0; neither is redistributed here.

**Reading key.** Each finding is tagged by who produced it:
**[MCP]** computed or validated by an MCP server · **[Agent]** written by a Claude agent · **[Human]** decided by the investigator.

## 1. Study as retrieved (stage 1, PubMed connector)

Active-comparator, new-user emulation in Danish national registries: adult metformin users initiating empagliflozin (n = 53,083) or dapagliflozin (n = 33,349), no prior SGLT2 inhibitor, 2015–2022. Outcomes UTI, genital tract infection and phimosis, with death as a competing event; IPTW-weighted ITT risk ratios. **[MCP]** retrieval (6 connector calls); **[Agent]** the structured summary in `stages/01-pubmed/article_record.json`.

## 2. Reporting completeness (stage 2, TARGET)

TARGET guideline spec `target-0.1.0`, 39 leaves, stamp `TGT-73592AA95DAD`.

| Verdict | Leaves |
|---|---|
| Reported | 23 |
| Partial | 14 (1b, 1c, 3, 4, 7e, 6f, 7g.i, 6h, 7h.ii, 8, 10, 15, 19, 20) |
| Not reported | 2: **6g** identifying assumptions of the target trial (exchangeability, positivity, consistency); **17** ethics approval |

**[Agent]** 11 scorer subagents assigned every verdict and evidence quote (TARGET scaffold mode is designed this way). **[MCP]** the server enforced coverage and vocabulary, resolved every quote to a span in the ingested text (0 unresolved) and stamped the result. Artifact of record: `stages/02-target/TARGET_checklist.PMC13341337.html`.

**[Agent]** reporting issues noted for review: contrast labelled "dapagliflozin versus empagliflozin" while every ratio is empagliflozin/dapagliflozin; death omitted from follow-up end in Table S1 (present in the main text); BMI table cited as S7 but labelled S6; no outcome designated primary.

The target-trial specification (`stages/02-target/tte_spec.json`) is **[Agent]**-structured with verbatim, offset-anchored quotes; TARGET has no extraction tool.

## 3. Causal structure (stage 3, DAG Studio)

**[Agent]** wrote two illustrative DAGs, because DAG Studio analyses DAGs but does not propose them: V1 encodes the authors' conditional-exchangeability assumption; V2 adds BMI → treatment and SES → treatment. The 49 propensity-score covariates were grouped into 14 nodes to fit the server's 50-node limit. **[MCP]** engine `0.3.0+ba5488d` (35/35 self-validation) returned:

| Question | Result |
|---|---|
| Authors' covariate set under V1 | Sufficient, no overadjustment; the single minimal sufficient set equals the authors' 14 grouped nodes |
| Same set without calendar year | Insufficient (`ADJ_INSUFFICIENT`, open path exposure ← CalendarYear → UTI) |
| Adding death, discontinuation/switch or glycosuria | Overadjustment (`OVERADJ_DESCENDANT`) |
| Under V2 (BMI, SES affect drug choice) | Not identifiable from measured covariates (`IDENT_NONE`) |
| Toy linear-Gaussian simulation (`compute_bias`, synthetic data, not the study's) | True effect 1.25; omitting calendar year leaves bias +0.35; conditioning on death −0.24 |

These verdicts are exact **given** the DAGs; the DAGs themselves are agent-proposed and unvalidated. V1's sufficiency result is close to true by construction.

## 4. Human review checkpoint (stage 4)

**[Human]** approved proceeding with qualifications (verbatim in `prompts/03-human-review-approval.md`; structured in `stages/04-review/ratified_inputs.json`):
- DAGs are illustrative; conditional exchangeability is V1's assumption, not a fact; V2 retained. Inclusion in the PS model does not establish confounding; the 49→14 grouping is a preserved limitation.
- Calendar year accepted as a plausible confounder; its residual imbalance (index-year SMD 0.41 crude, 0.40 after IPTW, Table 1) is carried forward, without inferring the magnitude of residual confounding.
- ITT and competing-risk handling of death accepted; positivity, consistency and non-informative censoring remain uncertain.
- **Specified result:** 1-year UTI, ITT, empagliflozin vs dapagliflozin (reference): risk 10.3% vs 10.6%, RD −0.2% (−0.6 to 0.1), **RR 0.98 (0.95 to 1.01)**. Selected for the demonstration, not by the authors.
- Measured covariates approved as a working candidate set. BMI, lifestyle, socioeconomic status and hygiene behaviours retained as potential unmeasured confounders whose importance needs justification.

**[Agent]** verified the contrast inconsistency against the text: 10.3/10.6 ≈ 0.97, consistent with RR 0.98 as empagliflozin/dapagliflozin (the inverse would be ≈ 1.03). Recorded as a reporting issue, not a bias judgement.

## 5. Risk of bias (stage 5, ROBINS-I V2) — PROVISIONAL

robins-i-mcp 0.1.0, spec `robins-i-v2-cohort-0.1.0`, fingerprint `sha256:da46a69afa13`, domain 1 variant A (ITT). **[Agent]** six scorer subagents answered the signalling questions with verbatim quotes; the orchestrator set B1 = Y, B3 = N. **[MCP]** the server bound every quote, ran the absence search for 6.1, and **computed every judgement**; no judgement was supplied or overridden by an agent.

| Domain | Judgement **[MCP]** | Signalling path **[Agent answers]** | Direction of bias (as recorded in the report) |
|---|---|---|---|
| 1 Confounding | **Moderate** | 1.1 **WN**\*, 1.3 N, 1.2 PY, 1.4 N | Unpredictable |
| 2 Classification of interventions | Low | 2.1 Y, 2.4 N, 2.5 PN | Likely negligible |
| 3 Selection of participants | Low | 3.1 Y, 3.2 N, 3.3 N | None predicted |
| 4 Missing data | Low | 4.1 Y, 4.2 Y, 4.3 **PY**\* | Probably negligible |
| 5 Measurement of the outcome | **Moderate** | 5.1 PN, 5.2 Y, 5.3 WY | Unpredictable |
| 6 Selection of the reported result | Low | 6.1 NI, 6.2–6.4 PN | Unpredictable |
| **Overall** | **Moderate (provisional)** | | |

\* **Awaiting human ratification.** 1.1 WN: all 14 confounder nodes are controlled by IPTW but calendar year remains imbalanced; PY and SN are also defensible. 4.3 PY: only HbA1c and eGFR have missing values (about 2–3%); a PN answer would open questions 4.4–4.11 and could change the domain judgement.

Artifact of record: `stages/05-robins/ROBINS-I_V2_report.UTI1y_ITT.html` (server-stamped). robvis export `stages/05-robins/robvis_ROBINS-I.csv` maps V2 onto the V1 template and is flagged not final.

## 6. How the three assessments connect

| Thread of evidence | TARGET | DAG Studio | ROBINS-I V2 |
|---|---|---|---|
| Identifying assumptions not stated | 6g not reported | Encoded as V1 assumption; V2 shows dependence on it | Carried as retained uncertainty (Human A) |
| Calendar year | Imbalance noted from Table 1 | Indispensable for sufficiency | Deciding item for 1.1 WN → domain 1 Moderate |
| Unmeasured BMI/SES/lifestyle/hygiene | Reported by authors as unmeasured | V2: not identifiable if they drive drug choice | In P1 rationale, not P1 list (Human C) |
| Death as competing event | Partial (omitted from Table S1 follow-up) | Conditioning on death = overadjustment | Consistent with ITT variant A |

## 7. Limitations

- One article, one result, one run. No inter-rater comparison, no gold standard, no replication.
- All verdicts and signalling answers in TARGET and ROBINS were produced by the same model family that orchestrated the run; the servers validate evidence and compute judgements but do not independently score.
- DAGs are agent-written; groupings and covariate-to-covariate edges are illustrative.
- ROBINS-I V2 source is a draft; ROBINS responses were recovered through `render_report` because two tools always returned response-validation errors (see the technical report).
- Full text came through the PubMed connector as plain text (tables as tab-separated text, figures as captions); the supplement was a human upload.
