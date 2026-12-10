"""Variant of 00-connectivity/mcp_session.py that keeps ONE stdio session open across a
pause, so an in-process cache (TARGET text_sha256) survives while the caller does work
outside the server (e.g. scaffold scoring by subagents).
Extra features over mcp_session.py:
  {"wait_for": "/abs/path"}  on a call: block until that file exists before running it.
  "@json:/abs/path"          argument value replaced by that file's parsed JSON (read lazily).
  "$call[i].key"             value of `key` from call i's structured result.
The log is rewritten after every call (partial logs survive a crash). Each call's full
structured result is also written to <outdir>/<NN>_<tool>.json.
Usage: python -I mcp_session_wait.py server.json calls.json log.json outdir
"""
import asyncio, json, sys, time, datetime, os, re
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
now = lambda: datetime.datetime.now(datetime.timezone.utc).isoformat()

def resolve(v, results):
    if isinstance(v, str):
        if v.startswith("@file:"): return open(v[6:]).read()
        if v.startswith("@json:"): return json.load(open(v[6:]))
        m = re.fullmatch(r"\$call\[(\d+)\]\.(\w+)", v)
        if m: return (results[int(m.group(1))] or {}).get(m.group(2))
        return v
    if isinstance(v, dict): return {k: resolve(x, results) for k, x in v.items()}
    if isinstance(v, list): return [resolve(x, results) for x in v]
    return v

def summarize_args(a):
    if isinstance(a, str) and len(a) > 300: return f"<str len={len(a)}>"
    if isinstance(a, dict): return {k: summarize_args(x) for k, x in a.items()}
    if isinstance(a, list): return [summarize_args(x) for x in a] if len(a) <= 50 else f"<list len={len(a)}>"
    return a

async def main(srv, calls, out, outdir):
    cfg = json.load(open(srv)); seq = json.load(open(calls)); os.makedirs(outdir, exist_ok=True)
    log = {"driver": "mcp_session_wait.py", "server": cfg, "started_at": now(), "calls": []}
    p = StdioServerParameters(command=cfg["command"], args=cfg.get("args", []), cwd=cfg.get("cwd"), env=cfg.get("env"))
    results = []
    async with stdio_client(p) as (r, w):
        async with ClientSession(r, w) as s:
            init = await s.initialize()
            log["server_info"] = init.serverInfo.model_dump(exclude_none=True); log["protocol_version"] = init.protocolVersion
            for i, c in enumerate(seq):
                entry = {"index": i, "tool": c["tool"]}
                if c.get("wait_for"):
                    entry["waited_from"] = now(); print("waiting for", c["wait_for"], file=sys.stderr, flush=True)
                    while not os.path.exists(c["wait_for"]): await asyncio.sleep(2)
                    await asyncio.sleep(1); entry["waited_until"] = now()
                args = resolve(c.get("arguments", {}), results); t = time.time()
                entry.update(arguments=summarize_args(args), at=now())
                res_struct = None
                try:
                    res = await s.call_tool(c["tool"], args)
                    res_struct = res.structuredContent
                    txt = "".join(x.text for x in res.content if getattr(x, "type", "") == "text")
                    entry["isError"] = res.isError
                    if res.isError: entry["error_text"] = txt[:4000]
                except Exception as e:
                    entry["error"] = repr(e)
                entry["elapsed_ms"] = round((time.time() - t) * 1000)
                fn = os.path.join(outdir, f"{i:02d}_{c['tool']}.json")
                json.dump({"call": entry, "structured": res_struct, "arguments": args}, open(fn, "w"), indent=2, default=str)
                entry["raw_file"] = os.path.basename(fn)
                results.append(res_struct); log["calls"].append(entry)
                json.dump(log, open(out, "w"), indent=2, default=str)
                print(i, c["tool"], "ERROR" if entry.get("error") or entry.get("isError") else "ok", entry["elapsed_ms"], "ms", file=sys.stderr, flush=True)
    log["finished_at"] = now(); json.dump(log, open(out, "w"), indent=2, default=str)

asyncio.run(main(*sys.argv[1:5]))
