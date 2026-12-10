"""Drive one stdio MCP server through a sequence of tool calls in ONE session, logging every call.

Usage:  python -I mcp_session.py <server.json> <calls.json> <log.json>
server.json: {"command": ..., "args": [...], "cwd": ...}
calls.json:  [{"tool": "name", "arguments": {...}}, ...]
             A string argument of the form "@file:/abs/path" is replaced by that file's text.
             "$prev.<key>" is replaced by that key of the previous call's structured result.
The servers keep state (text_sha256 caches, result_ids) in-process, so a whole stage must run in one session.
Requires the `mcp` Python SDK (>=1.9,<2); any of the three server venvs has it.
"""
import asyncio, json, sys, time, datetime
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

def resolve(v, prev):
    if isinstance(v, str) and v.startswith("@file:"): return open(v[6:]).read()
    if isinstance(v, str) and v.startswith("$prev.") and prev: return prev.get(v[6:])
    if isinstance(v, dict): return {k: resolve(x, prev) for k, x in v.items()}
    if isinstance(v, list): return [resolve(x, prev) for x in v]
    return v

async def main(srv, calls, out):
    cfg = json.load(open(srv)); seq = json.load(open(calls))
    log = {"server": cfg, "started_at": datetime.datetime.now(datetime.timezone.utc).isoformat(), "calls": []}
    p = StdioServerParameters(command=cfg["command"], args=cfg.get("args", []), cwd=cfg.get("cwd"), env=cfg.get("env"))
    async with stdio_client(p) as (r, w):
        async with ClientSession(r, w) as s:
            init = await s.initialize()
            log["server_info"] = init.serverInfo.model_dump(exclude_none=True); log["protocol_version"] = init.protocolVersion
            prev = None
            for c in seq:
                args = resolve(c.get("arguments", {}), prev); t = time.time()
                entry = {"tool": c["tool"], "arguments": args, "at": datetime.datetime.now(datetime.timezone.utc).isoformat()}
                try:
                    res = await s.call_tool(c["tool"], args)
                    entry.update(isError=res.isError, structured=res.structuredContent,
                                 text="".join(x.text for x in res.content if getattr(x, "type", "") == "text"))
                    prev = res.structuredContent
                except Exception as e:
                    entry["error"] = repr(e)
                entry["elapsed_ms"] = round((time.time() - t) * 1000); log["calls"].append(entry)
                print(c["tool"], "ERROR" if entry.get("error") or entry.get("isError") else "ok", entry["elapsed_ms"], "ms", file=sys.stderr)
    log["finished_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    json.dump(log, open(out, "w"), indent=2, default=str)

asyncio.run(main(*sys.argv[1:4]))
