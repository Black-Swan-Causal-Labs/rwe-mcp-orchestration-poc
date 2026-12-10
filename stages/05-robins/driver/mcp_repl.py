"""Persistent single-session MCP driver (stage 5). Keeps ONE stdio session open so the
server's in-process state (bundle, P1, specify_result, domain answers) survives while the
calling agent reads each domain scaffold and prepares answers between calls.
Protocol: drop <inbox>/NN_label.json = {"tool": ..., "arguments": {...}}; the driver runs it
and writes <outdir>/NN_label.json = {"call": meta, "arguments": args, "structured": ..., "text": ...}.
"@file:/path" string args are replaced by that file's text, "@json:/path" by parsed JSON.
A file named STOP in inbox ends the session. Log rewritten after each call.
Usage: python -I mcp_repl.py server.json inbox outdir log.json
"""
import asyncio, json, sys, time, datetime, os
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
now = lambda: datetime.datetime.now(datetime.timezone.utc).isoformat()
def resolve(v):
    if isinstance(v, str):
        if v.startswith("@file:"): return open(v[6:]).read()
        if v.startswith("@json:"): return json.load(open(v[6:]))
        return v
    if isinstance(v, dict): return {k: resolve(x) for k, x in v.items()}
    if isinstance(v, list): return [resolve(x) for x in v]
    return v
def summ(a):
    if isinstance(a, str) and len(a) > 300: return f"<str len={len(a)}>"
    if isinstance(a, dict): return {k: summ(x) for k, x in a.items()}
    if isinstance(a, list): return [summ(x) for x in a]
    return a
async def main(srv, inbox, outdir, logp):
    cfg = json.load(open(srv)); os.makedirs(outdir, exist_ok=True); done = set()
    log = {"driver": "mcp_repl.py", "server": cfg, "started_at": now(), "calls": []}
    p = StdioServerParameters(command=cfg["command"], args=cfg.get("args", []), cwd=cfg.get("cwd"), env=cfg.get("env"))
    async with stdio_client(p) as (r, w):
        async with ClientSession(r, w) as s:
            init = await s.initialize()
            log["server_info"] = init.serverInfo.model_dump(exclude_none=True); log["protocol_version"] = init.protocolVersion
            json.dump(log, open(logp, "w"), indent=2, default=str)
            while True:
                if os.path.exists(os.path.join(inbox, "STOP")): break
                pend = sorted(f for f in os.listdir(inbox) if f.endswith(".json") and f not in done)
                if not pend: await asyncio.sleep(0.5); continue
                f = pend[0]; done.add(f); await asyncio.sleep(0.2)
                c = json.load(open(os.path.join(inbox, f)))
                args = resolve(c.get("arguments", {}))
                entry = {"request": f, "tool": c["tool"], "arguments": summ(args), "at": now()}
                t = time.time(); st = None; txt = None
                try:
                    res = await s.call_tool(c["tool"], args)
                    st = res.structuredContent
                    txt = "".join(x.text for x in res.content if getattr(x, "type", "") == "text")
                    entry["isError"] = res.isError
                    if res.isError: entry["error_text"] = txt[:4000]
                except Exception as e:
                    entry["error"] = repr(e)
                entry["elapsed_ms"] = round((time.time() - t) * 1000)
                if isinstance(st, dict) and "status" in st: entry["result_status"] = st.get("status")
                json.dump({"call": entry, "arguments": args, "structured": st, "text": txt if st is None else None},
                          open(os.path.join(outdir, f), "w"), indent=2, default=str)
                log["calls"].append(entry); json.dump(log, open(logp, "w"), indent=2, default=str)
    log["finished_at"] = now(); json.dump(log, open(logp, "w"), indent=2, default=str)
asyncio.run(main(*sys.argv[1:5]))
