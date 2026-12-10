import json, sys, time, os
name, tool = sys.argv[1], sys.argv[2]
args = json.loads(sys.argv[3]) if len(sys.argv) > 3 and not sys.argv[3].startswith("@") else (json.load(open(sys.argv[3][1:])) if len(sys.argv) > 3 else {})
out = f"stages/05-robins/raw/{name}.json"
json.dump({"tool": tool, "arguments": args}, open(f"$WORKDIR/inbox/{name}.json", "w"))
for _ in range(600):
    if os.path.exists(out):
        time.sleep(0.5); d = json.load(open(out)); c = d["call"]
        print(json.dumps({k: c.get(k) for k in ("tool","isError","error","error_text","elapsed_ms","result_status")}))
        break
    time.sleep(0.5)
else: print("TIMEOUT")
