#!/usr/bin/env python3
"""Export the project workspace into this repository's stages/ folder, sanitized.

Usage: python -I sanitize_export.py SRC_MCP_STACK_DIR DEST_STAGES_DIR REPORT_JSON

What it does (and only this):
  1. Skips files that redistribute the article or its supplement (CC BY-NC-ND 4.0).
  2. In JSON files, replaces any string value that is substantially copied from the
     article/supplement (>30% of 80-char shingles, length >= 2000) with a placeholder
     that keeps its length and sha256, so hashes in provenance logs stay checkable.
  3. Rewrites sandbox paths to neutral placeholders and redacts e-mail addresses and
     platform conversation identifiers.
It never changes a verdict, judgement, status, timing or error text.
"""
import base64, hashlib, json, os, re, shutil, sys

SRC, DEST, REPORT = sys.argv[1:4]
EXCLUDE = {
    "01-pubmed/fulltext.PMC13341337.txt": "full article text (CC BY-NC-ND 4.0): link instead",
    "01-pubmed/raw/get_full_text_article.PMC13341337.json": "full article text (CC BY-NC-ND 4.0): link instead",
    "01-pubmed/supplements/DOM-28-7367-s001.docx": "publisher supplement: link instead",
    "02-target/supplement.DOM-28-7367-s001.txt": "supplement text: link instead",
    "02-target/scaffold/scaffold_user_content.txt": "server scaffold = article + supplement text",
    "05-robins/inputs/bundle_text.PMC13341337.txt": "server bundle = article + supplement text",
}
def norm(s): return re.sub(r"\s+", " ", s)
src_texts = [norm(open(os.path.join(SRC, p), encoding="utf-8").read()) for p in
             ("01-pubmed/fulltext.PMC13341337.txt", "02-target/supplement.DOM-28-7367-s001.txt")]
SH = set()
for t in src_texts:
    SH.update(t[i:i + 80] for i in range(0, len(t) - 80))

def copied_fraction(s):
    s = norm(s)
    if len(s) < 200: return 0.0
    sh = [s[i:i + 80] for i in range(0, len(s) - 80, 40)]
    return sum(x in SH for x in sh) / max(1, len(sh))

stats = {"excluded": [], "redacted_strings": [], "rewritten_files": []}
SUBS = [
    (re.compile(r"/mnt/project-files/mcp-stack/?"), "stages/"),
    (re.compile(r"/tmp/mcp/mcpvenv"), "$VENV"),
    (re.compile(r"/tmp/mcp"), "$MCP_HOME"),
    (re.compile(r"/tmp/[A-Za-z0-9_.-]+(?=/)"), "$WORKDIR"),
    (re.compile(r"/tmp/(?=[A-Za-z0-9_.-]+\.(?:docx|json|txt|ready))"), "$WORKDIR/"),
    (re.compile(r"/home/[A-Za-z0-9_.-]+"), "$HOME"),
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "[email redacted]"),
    (re.compile(r"\b(?:cmsg|cse|chan)_[A-Za-z0-9]{10,}"), "[conversation-id redacted]"),
]
def scrub(s):
    for rx, rep in SUBS: s = rx.sub(rep, s)
    return s

def walk(o, where):
    if isinstance(o, str):
        if len(o) >= 2000:
            probe = o
            if re.fullmatch(r"[A-Za-z0-9+/=\s]+", o[:4000]):
                try: probe = base64.b64decode(o).decode("utf-8", "ignore")
                except Exception: pass
            f = copied_fraction(probe)
            if f > 0.30:
                h = hashlib.sha256(o.encode("utf-8")).hexdigest()
                stats["redacted_strings"].append({"file": where, "chars": len(o), "copied_fraction": round(f, 2), "sha256": h})
                return f"[REDACTED: {len(o)} chars of article/supplement text (CC BY-NC-ND 4.0); sha256 {h}]"
        return scrub(o)
    if isinstance(o, list): return [walk(v, where) for v in o]
    if isinstance(o, dict): return {scrub(k): walk(v, where) for k, v in o.items()}
    return o

for dp, dn, fn in os.walk(SRC):
    dn[:] = sorted(d for d in dn if not (dp == SRC and d.startswith("06")))  # 06-* = publication outputs, not experiment data
    for f in sorted(fn):
        p = os.path.join(dp, f); rel = os.path.relpath(p, SRC)
        if rel in EXCLUDE:
            stats["excluded"].append({"file": rel, "reason": EXCLUDE[rel]}); continue
        out = os.path.join(DEST, rel); os.makedirs(os.path.dirname(out), exist_ok=True)
        if f.endswith(".json"):
            raw = open(p, encoding="utf-8").read()
            obj = json.loads(raw)
            if rel == "01-pubmed/raw/get_article_metadata.screen20.json":
                # screened candidates: keep bibliographic metadata, drop third-party abstracts
                for a in obj.get("articles", []):
                    if a.get("abstract"):
                        a["abstract"] = f"[abstract omitted: third-party copyright; {len(a['abstract'])} chars; see PubMed]"
                        stats.setdefault("abstracts_omitted", 0); stats["abstracts_omitted"] += 1
            new = json.dumps(walk(obj, rel), indent=1, ensure_ascii=False)
            open(out, "w", encoding="utf-8").write(new + "\n")
            stats["rewritten_files"].append(rel)
        elif f.endswith((".md", ".txt", ".py", ".R", ".dagitty", ".csv", ".html")):
            raw = open(p, encoding="utf-8").read(); new = scrub(raw)
            if f.endswith((".txt", ".md", ".html")) and copied_fraction(new) > 0.30:
                stats["excluded"].append({"file": rel, "reason": "substantially copied article text"}); continue
            open(out, "w", encoding="utf-8").write(new)
            if new != raw: stats["rewritten_files"].append(rel)
        else:
            shutil.copy2(p, out)
json.dump(stats, open(REPORT, "w"), indent=1)
print(len(stats["excluded"]), "excluded;", len(stats["redacted_strings"]), "strings redacted;", len(stats["rewritten_files"]), "files rewritten")
