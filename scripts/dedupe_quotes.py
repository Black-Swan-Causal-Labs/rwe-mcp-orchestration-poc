#!/usr/bin/env python3
"""Second sanitization pass: keep verbatim article/supplement excerpts only in canonical files.

Usage: python -I dedupe_quotes.py STAGES_DIR ARTICLE_TXT SUPPLEMENT_TXT REPORT_JSON

The article (CC BY-NC-ND 4.0) is not redistributed. Short evidence quotations are kept, each
in at most two places per stage: the server's artifact of record and the structured payload
needed to reproduce the server result. Everywhere else (raw logs, session logs, scorer
batches, provenance call arguments) a verbatim excerpt is replaced by a pointer, and embedded
base64 renders that duplicate a committed artifact are replaced by their sha256.
Verdicts, judgements, statuses, timings and error texts are never changed.
"""
import base64, hashlib, json, os, re, sys

STAGES, ART, SUP, REPORT = sys.argv[1:5]
CANONICAL = {
    "02-target/checklist_results.json", "02-target/TARGET_checklist.PMC13341337.html",
    "02-target/tte_spec.json", "01-pubmed/article_record.json",
    "05-robins/ROBINS-I_V2_report.UTI1y_ITT.html",
    *{f"05-robins/inputs/submit_d{i}.json" for i in range(1, 7)},
    "04-review/ratified_inputs.json", "04-review/ratified_inputs.md",
    "05-robins/inputs/specify_result.json", "05-robins/inputs/p1_confounders.json",
    "02-target/scaffold/rescore_6h.json",  # preserves the superseded 6h verdict (orchestrator intervention)
}
REMOVE_DUPLICATES = {  # server renders duplicating the HTML artifact of record
    "02-target/TARGET_checklist.PMC13341337.md": "same stamped checklist as the .html (server render)",
    "02-target/TARGET_checklist.PMC13341337.docx": "same checklist, enriched view (render_checklist_docx); call succeeded, see raw/05",
}
def norm(s): return re.sub(r"\s+", " ", s)
SRC = norm(open(ART, encoding="utf-8").read()) + " ␞ " + norm(open(SUP, encoding="utf-8").read())
SH = {SRC[i:i + 60] for i in range(len(SRC) - 60)}
def verbatim_runs(s):
    """Character spans of s (normalized) covered by 60-char runs found in the source."""
    s = norm(s); cov = [False] * len(s)
    for i in range(len(s) - 59):
        if s[i:i + 60] in SH:
            for j in range(i, i + 60): cov[j] = True
    return s, cov
stats = {"removed": [], "pointers": 0, "base64_replaced": [], "by_file": {}}

def pointer(n_words, where):
    return f"[verbatim excerpt omitted here ({n_words} words); kept in {where}]"
def stage_canon(rel):
    st = rel.split("/")[0]
    return ", ".join(sorted(c for c in CANONICAL if c.startswith(st))) or "the source article (not redistributed)"

def clean_str(s, rel):
    # embedded base64 renders
    if len(s) > 5000 and re.fullmatch(r"[A-Za-z0-9+/=\s]+", s[:5000]):
        h = hashlib.sha256(s.encode()).hexdigest()
        stats["base64_replaced"].append({"file": rel, "chars": len(s), "sha256": h})
        return f"[base64 render omitted: {len(s)} chars, sha256 {h}; see docs/dedupe_report.json]"
    if len(s) < 60: return s
    ns, cov = verbatim_runs(s)
    if not any(cov): return s
    frac = sum(cov) / len(ns)
    if frac > 0.6 and len(ns) < 2000:
        stats["pointers"] += 1; stats["by_file"][rel] = stats["by_file"].get(rel, 0) + 1
        return pointer(len(ns.split()), stage_canon(rel))
    # replace each covered run inside a longer string (e.g. markdown/html renders, prompts)
    out, i = [], 0
    while i < len(ns):
        if cov[i]:
            j = i
            while j < len(ns) and cov[j]: j += 1
            out.append(pointer(len(ns[i:j].split()), stage_canon(rel))); i = j
            stats["pointers"] += 1; stats["by_file"][rel] = stats["by_file"].get(rel, 0) + 1
        else:
            out.append(ns[i]); i += 1
    return "".join(out)

def walk(o, rel):
    if isinstance(o, str): return clean_str(o, rel)
    if isinstance(o, list): return [walk(v, rel) for v in o]
    if isinstance(o, dict): return {k: walk(v, rel) for k, v in o.items()}
    return o

for dp, dn, fn in os.walk(STAGES):
    for f in sorted(fn):
        p = os.path.join(dp, f); rel = os.path.relpath(p, STAGES)
        if rel in REMOVE_DUPLICATES:
            h = hashlib.sha256(open(p, "rb").read()).hexdigest()
            stats["removed"].append({"file": rel, "bytes": os.path.getsize(p), "sha256": h, "why": REMOVE_DUPLICATES[rel]})
            os.remove(p); continue
        if rel in CANONICAL: continue
        if f.endswith(".json"):
            d = json.load(open(p, encoding="utf-8"))
            json.dump(walk(d, rel), open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        elif f.endswith((".md", ".txt", ".html")):
            t = open(p, encoding="utf-8").read()
            # line-wise, so markdown layout survives
            new = "\n".join(clean_str(line, rel) if len(line) >= 60 else line for line in t.split("\n"))
            if new != t: open(p, "w", encoding="utf-8").write(new)
json.dump(stats, open(REPORT, "w"), indent=1)
print("removed", len(stats["removed"]), "pointers", stats["pointers"], "base64", len(stats["base64_replaced"]))
for k, v in sorted(stats["by_file"].items(), key=lambda x: -x[1]): print(f"{v:4d} {k}")
