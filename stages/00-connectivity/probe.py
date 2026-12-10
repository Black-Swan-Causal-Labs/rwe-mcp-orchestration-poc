import asyncio, json, sys, time
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main(cfg_path, out_path):
    cfg = json.load(open(cfg_path))
    params = StdioServerParameters(command=cfg["command"], args=cfg["args"], cwd=cfg.get("cwd"), env=cfg.get("env"))
    rec = {"launch": cfg}
    t0 = time.time()
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as s:
            init = await s.initialize()
            rec["initialize_ms"] = round((time.time()-t0)*1000)
            rec["protocol_version"] = init.protocolVersion
            rec["server_info"] = init.serverInfo.model_dump(exclude_none=True)
            rec["capabilities"] = init.capabilities.model_dump(exclude_none=True)
            rec["instructions"] = init.instructions
            tl = await s.list_tools()
            rec["tools"] = [{"name": t.name, "description": t.description, "inputSchema": t.inputSchema,
                             "outputSchema": t.outputSchema, "annotations": t.annotations.model_dump(exclude_none=True) if t.annotations else None} for t in tl.tools]
            rec["smoke_calls"] = []
            for sc in cfg.get("smoke", []):
                t1 = time.time()
                try:
                    res = await s.call_tool(sc["tool"], sc.get("arguments", {}))
                    txt = "".join(c.text for c in res.content if getattr(c, "type", "") == "text")
                    rec["smoke_calls"].append({"tool": sc["tool"], "arguments": sc.get("arguments", {}), "isError": res.isError,
                        "elapsed_ms": round((time.time()-t1)*1000), "response_chars": len(txt),
                        "structured": res.structuredContent, "text_head": txt[:20000]})
                except Exception as e:
                    rec["smoke_calls"].append({"tool": sc["tool"], "error": repr(e)})
    json.dump(rec, open(out_path, "w"), indent=2, default=str)
    print(rec["server_info"], rec["protocol_version"], len(rec["tools"]), [t["name"] for t in rec["tools"]])
    for sc in rec["smoke_calls"]:
        print(sc["tool"], sc.get("isError"), sc.get("error"), sc.get("elapsed_ms"), (sc.get("text_head") or "")[:400])
asyncio.run(main(sys.argv[1], sys.argv[2]))
