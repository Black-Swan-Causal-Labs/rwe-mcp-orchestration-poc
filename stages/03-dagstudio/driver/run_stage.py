"""Stage 3 driver: one stdio session to dagstudio-mcp, calls decided at run time from earlier
results (DAG Studio returns JSON as text content, structuredContent is null, so chaining parses text).
Usage: python -I run_stage.py server.json inputs_dir raw_dir log.json
Requires mcp SDK >=1.9,<2."""
import asyncio, json, sys, time, datetime, os, copy
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
now = lambda: datetime.datetime.now(datetime.timezone.utc).isoformat()
srv, IN, RAW, OUT = sys.argv[1:5]; os.makedirs(RAW, exist_ok=True)
cfg = json.load(open(srv)); M = json.load(open(f"{IN}/covariate_mapping.json"))
V1 = open(f"{IN}/dag_v1_paper_assumption.dagitty").read(); V2 = open(f"{IN}/dag_v2_unmeasured_sensitivity.dagitty").read()
U49 = open(f"{IN}/dag_ungrouped_49.dagitty").read()
PAPER = M["paper_adjustment_set"]; X, Y = M["exposure"], M["outcome"]
log = {"driver": "run_stage.py", "server": cfg, "started_at": now(), "calls": []}

def summarize(a):
    if isinstance(a, str) and len(a) > 400: return f"<str len={len(a)}; see inputs/>"
    if isinstance(a, dict): return {k: summarize(v) for k, v in a.items()}
    if isinstance(a, list) and len(a) > 60: return f"<list len={len(a)}>"
    return a

async def main():
    p = StdioServerParameters(command=cfg["command"], args=cfg["args"], cwd=cfg.get("cwd"))
    async with stdio_client(p) as (r, w):
        async with ClientSession(r, w) as s:
            t0 = time.time(); init = await s.initialize()
            log.update(server_info=init.serverInfo.model_dump(exclude_none=True), protocol_version=init.protocolVersion,
                       initialize_ms=round((time.time()-t0)*1000))
            async def call(label, tool, args, purpose):
                i = len(log["calls"]); t = time.time()
                e = {"index": i, "label": label, "tool": tool, "purpose": purpose, "arguments": summarize(args), "at": now()}
                out = None
                try:
                    res = await s.call_tool(tool, args)
                    txt = "".join(x.text for x in res.content if getattr(x, "type", "") == "text")
                    e.update(isError=res.isError, structured_present=res.structuredContent is not None)
                    try: out = json.loads(txt)
                    except Exception: out = None; e["text"] = txt[:4000]
                except Exception as ex:
                    e["error"] = repr(ex)
                e["elapsed_ms"] = round((time.time()-t)*1000)
                json.dump({"call": e, "arguments": args, "response": out if out is not None else e.get("text")},
                          open(f"{RAW}/{i:02d}_{label}.json", "w"), indent=1)
                log["calls"].append(e); json.dump(log, open(OUT, "w"), indent=1)
                print(i, label, "ERROR" if e.get("error") or e.get("isError") else "ok", e["elapsed_ms"], "ms", file=sys.stderr)
                return out
            await call("validate_engine", "validate_engine", {"suite": "all"}, "engine trust check before relying on results")
            canon = await call("parse_v1", "parse_dagitty", {"dagitty_string": V1}, "parse paper-assumption DAG (V1) to canonical form")
            a1 = await call("analyze_v1", "analyze_dag", {"dagitty_string": V1}, "backdoor paths + minimal sufficient sets, V1")
            await call("check_v1_paper_set", "check_overadjustment", {"dagitty_string": V1, "adjustment_set": PAPER}, "is the paper's PS covariate set sufficient and free of overadjustment (V1)?")
            await call("check_v1_paper_minus_calendar", "check_overadjustment", {"dagitty_string": V1, "adjustment_set": [c for c in PAPER if c != "CalendarYear"]}, "calendar year was not balanced by IPTW: is the set sufficient without it?")
            await call("check_v1_paper_plus_death", "check_overadjustment", {"dagitty_string": V1, "adjustment_set": PAPER + ["Death"]}, "would conditioning on death (censoring instead of competing risk) overadjust?")
            await call("check_v1_paper_plus_postbaseline", "check_overadjustment", {"dagitty_string": V1, "adjustment_set": PAPER + ["Glycosuria", "Discontinuation_Switch"]}, "would adjusting for post-baseline mediator / switching overadjust?")
            sets = (a1 or {}).get("minimal_sets") or (a1 or {}).get("adjustment_sets") or []
            for k, ms in enumerate(sets[:3]):
                await call(f"check_v1_minimal_set_{k}", "check_overadjustment", {"dagitty_string": V1, "adjustment_set": ms}, "confirm engine-proposed minimal set")
            await call("parse_v2", "parse_dagitty", {"dagitty_string": V2}, "parse sensitivity DAG (V2: BMI, SES -> treatment choice)")
            await call("analyze_v2", "analyze_dag", {"dagitty_string": V2}, "identifiability when acknowledged unmeasured factors drive drug choice")
            await call("check_v2_paper_set", "check_overadjustment", {"dagitty_string": V2, "adjustment_set": PAPER}, "is the paper set sufficient under V2?")
            await call("parse_ungrouped49", "parse_dagitty", {"dagitty_string": U49}, "test: can the 49 author covariates be passed ungrouped?")
            await call("analyze_ungrouped49", "analyze_dag", {"dagitty_string": U49}, "test: 51-node DAG vs server limits")
            if canon:
                dag = copy.deepcopy(canon)
                for j, ed in enumerate(dag["edges"]): ed["id"] = f"e{j}"   # T: edge ids needed for modifier targets
                xy = next(ed["id"] for ed in dag["edges"] if ed["src"] == X and ed["tgt"] == Y)
                dag["modifiers"] = [{"id": f"m_{m}", "src": m, "tgtEdge": xy} for m in ["Sex", "Age", "HbA1c", "eGFR", "DiabetesDuration", "CalendarYear"]]
                json.dump(dag, open(f"{IN}/canonical_v1_with_modifiers.json", "w"), indent=1)
                await call("classify_em_subgroups", "classify_effect_modification", {"dag": dag}, "classify the paper's subgroup variables as effect modifiers of the empa->UTI edge")
                plain = {k: v for k, v in dag.items() if k != "modifiers"}
                await call("generate_code_r", "generate_code", {"dag": plain, "language": "r"}, "emit dagitty R code + DAG Studio canvas link")
                await call("generate_code_python", "generate_code", {"dag": plain, "language": "python"}, "emit networkx code for downstream pipelines")
                for lab, st in [("paper_set", PAPER), ("paper_minus_calendar", [c for c in PAPER if c != "CalendarYear"]), ("paper_plus_death", PAPER + ["Death"])]:
                    await call(f"compute_bias_{lab}", "compute_bias", {"dag": plain, "adjustment_set": st, "n": 10000, "seed": 42}, "linear-Gaussian toy demonstration only (not the paper's data)")
    log["finished_at"] = now(); json.dump(log, open(OUT, "w"), indent=1)
asyncio.run(main())
