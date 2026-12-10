#!/usr/bin/env python3
"""Check every headline figure quoted in README.md and docs/ against the stage logs.

Usage: python -I scripts/verify_claims.py   (from the repository root; exits non-zero on any mismatch)
"""
import glob, json, os, sys
from datetime import datetime
def load(p): return json.load(open(p, encoding="utf-8"))
def ts(s): return datetime.fromisoformat(s.replace("Z", "+00:00"))
M = load("docs/metrics.json"); T = M["totals"]
per = {r["stage"]: r for r in M["per_stage"]}
checks = []
def check(label, got, want): checks.append((label, got, want, got == want))

check("pipeline MCP calls", T["pipeline_calls"], 52)
check("pipeline OK", T["pipeline_ok"], 38)
check("pipeline errors", T["pipeline_errors"], 14)
check("local server calls", T["local_server_calls"], 46)
check("local server ms", T["local_server_ms"], 3305)
check("stage-0 smoke calls", T["connectivity_calls"], 5)
check("stage-0 smoke ms", sum(r["server_ms"] for r in M["per_stage"] if r["stage"].startswith("0")), 175)
check("PubMed calls/ok", (per["1 PubMed"]["calls"], per["1 PubMed"]["ok"]), (6, 6))
check("PubMed upper bound s", per["1 PubMed"]["upper_bound_s"], 27.9)
check("TARGET calls/ok/err/ms", tuple(per["2 TARGET"][k] for k in ("calls", "ok", "errors", "server_ms")), (8, 5, 3, 697))
check("DAG calls/ok/err/ms", tuple(per["3 DAG Studio"][k] for k in ("calls", "ok", "errors", "server_ms")), (23, 21, 2, 891))
check("ROBINS calls/ok/err/ms", tuple(per["5 ROBINS-I V2"][k] for k in ("calls", "ok", "errors", "server_ms")), (15, 6, 9, 1717))
check("ROBINS state-changing errors", per["5 ROBINS-I V2"]["errors_state_updated"], 7)
wall = {w["stage"]: w["minutes"] for w in M["stage_wall_clock_minutes"]}
check("wall clock min (0,1,2,3,4,5)", tuple(wall.values()), (3.1, 4.2, 6.3, 5.7, 5.5, 10.1))
tl = load("workflow/timeline.json")["stage_wall_clock"]
check("end-to-end minutes", round((ts(tl[-1]["end"]) - ts(tl[0]["start"])).total_seconds() / 60, 1), 44.2)

tg = load("stages/02-target/provenance.json")["outputs"]
check("TARGET completeness", tuple(tg["completeness"][k] for k in ("reported", "partial", "not_reported", "total")), (23, 14, 2, 39))
check("TARGET stamp", tg["stamp"], "TGT-73592AA95DAD")
cr = load("stages/02-target/checklist_results.json")
check("TARGET partial leaves", sorted(i["id"] for i in cr["items"] if i["verdict"] == "partial"),
      sorted(["1b", "1c", "3", "4", "7e", "6f", "7g.i", "6h", "7h.ii", "8", "10", "15", "19", "20"]))
check("TARGET not-reported leaves", sorted(i["id"] for i in cr["items"] if i["verdict"] == "not_reported"), ["17", "6g"])
check("TARGET evidence quotes", sum(len(i["evidence"]) for i in cr["items"]), 90)

check("TARGET scorer batches", len(glob.glob("stages/02-target/scaffold/batches/B[0-9][0-9].json")), 11)
check("ROBINS scorer outputs", len(glob.glob("stages/05-robins/scoring/answers/domain*.json")), 6)

j = load("stages/05-robins/judgements.json")
check("ROBINS overall", j["overall"], "moderate")
check("ROBINS domains", [d["judgement"] for d in j["domains"]], ["moderate", "low", "low", "low", "moderate", "low"])
check("ROBINS overrides", sum(d["overridden"] for d in j["domains"]), 0)
check("ROBINS 1.1 / 4.3", ([p["response"] for p in j["domains"][0]["path"] if p["question"] == "1.1"],
                           [p["response"] for p in j["domains"][3]["path"] if p["question"] == "4.3"]), (["WN"], ["PY"]))
check("ROBINS not final", j["status"].startswith("NOT FINAL"), True)

rp = load("stages/05-robins/provenance.json")
check("first ROBINS call after approval (02:10:40Z)", ts(rp["calls"][0]["at"]) > ts("2026-12-10T02:10:40Z"), True)

tr = (len(load("stages/01-pubmed/provenance.json")["transformations"]) +
      len(load("stages/02-target/provenance.json")["manual_transformations"]) +
      len(load("stages/03-dagstudio/transformations.json")["transformations"]) +
      len(rp["transformations"]))
check("logged transformations", tr, 22)
ds = load("stages/03-dagstudio/provenance.json")
check("DAG engine", ds["server"]["engine_version"], "0.3.0+ba5488d")
ri = load("stages/04-review/ratified_inputs.json")
s = json.dumps(ri)
check("ratified RR 0.98 (0.95 to 1.01) present", all(x in s for x in ("0.98", "0.95", "1.01")), True)

bad = [c for c in checks if not c[3]]
for l, g, w, ok in checks: print(("OK  " if ok else "FAIL"), l, "=", g, "" if ok else f"(expected {w})")
print(f"{len(checks) - len(bad)}/{len(checks)} checks passed")
sys.exit(1 if bad else 0)
