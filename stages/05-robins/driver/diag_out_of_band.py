import json
from robins_i_mcp import server as srv
P=json.load(open('stages/05-robins/inputs/p1_confounders.json'))
R=json.load(open('stages/05-robins/inputs/specify_result.json'))
srv.parse_document(document="stages/01-pubmed/fulltext.PMC13341337.txt", manuscript_id="PMC13341337", supplements=["stages/01-pubmed/supplements/DOM-28-7367-s001.docx"], supplement_status="user_provided")
srv.set_prespecified_confounders(**P); srv.specify_result(**R)
def nones(o, p=""):
    if o is None: print("NONE at", p)
    elif isinstance(o, dict): [nones(v, f"{p}.{k}") for k, v in o.items()]
    elif isinstance(o, list): [nones(v, f"{p}[{i}]") for i, v in enumerate(o)]
for d in (0,1,2,3,4,5,6):
    out = srv.assess_result(R["result_id"], d); print("domain", d); nones(out)
