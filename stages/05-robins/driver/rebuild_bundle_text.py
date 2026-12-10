import hashlib, sys
from robins_i_mcp import server as srv
r = srv.parse_document(document="stages/01-pubmed/fulltext.PMC13341337.txt", manuscript_id="PMC13341337", supplements=["stages/01-pubmed/supplements/DOM-28-7367-s001.docx"], supplement_status="user_provided")
sm = srv._resolve_bundle(r["text_sha256"])
t = sm.full_text if hasattr(sm,"full_text") else sm.text
print(r["text_sha256"], hashlib.sha256(t.encode()).hexdigest(), len(t))
open(sys.argv[1], "w").write(t)
