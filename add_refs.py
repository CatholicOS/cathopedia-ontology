#!/usr/bin/env python3
"""Adds references (biblical, DS) to statements that exist. Dry run unless --apply; repeatable."""
import json, sys, time
from create_foundation import Api
api = Api()
B = "Q18"
REFS = [("Q1","P22","la:Qui est",B,"Ex 3, 14"),("Q1","P18","Q13",B,"Gen 1, 1"),("Q1","P18","Q13",B,"1 Cor 8, 6"),("Q3","P5","Q1",B,"Io 1, 1"),("Q3","P10","Q2",B,"Io 1, 14"),
 ("Q2","P9","Q3",B,"Io 1, 14"),("Q3","P13","Q33",B,"Io 1, 14"),("Q3","P13","Q33",B,"Phil 2, 6-7"),("Q4","P11","Q2",B,"Io 15, 26"),("Q3","P26","Q16",B,"Phil 2, 8"),("Q3","P27","Q17",B,"1 Cor 15, 4"),
 ("Q17","P21","Q3",B,"Io 10, 17-18"),
 ("Q4","P11","Q2","Q30+Q22","DS 1300-1301"),("Q4","P11","Q3","Q30+Q22","DS 1300-1301"),("Q9","P15","Q1","Q28+Q22","DS 804"),("Q3","P26","Q16","Q27+Q22","DS 432"),
 ("Q3","P8","Q2","Q24+Q22","DS 150"),("Q3","P10","Q2","Q24+Q22","DS 150"),("Q4","P11","Q2","Q24+Q22","DS 150")]
def item(q): return {"type": "wikibase-entityid", "value": {"entity-type": "item", "id": q}}
def snak(p, dv): return {"snaktype": "value", "property": p, "datavalue": dv}
def ref(src, loc): return {"snaks": {"P4": [snak("P4", item(x)) for x in src.split("+")], "P28": [snak("P28", {"type": "string", "value": loc})]}, "snaks-order": ["P4", "P28"]}
def key(r): return sorted((p, s["datavalue"]["value"] if isinstance(s["datavalue"]["value"], str) else s["datavalue"]["value"]["id"]) for p, l in r["snaks"].items() for s in l)
def vid(c): v = c["mainsnak"]["datavalue"]["value"]; return v.get("id") or "la:" + v["text"]
E = api.call(action="wbgetentities", ids="|".join(sorted({r[0] for r in REFS})), props="claims")["entities"]; todo = {}; n = 0
for s, p, v, src, loc in REFS:
    c = [c for c in E[s]["claims"].get(p, []) if vid(c) == v]
    if len(c) != 1: sys.exit(f"STOPPED: {s} {p} {v}: {len(c)}")
    if key(ref(src, loc)) not in [key(x) for x in c[0]["references"]]:
        c[0]["references"].append(ref(src, loc)); n += 1
        if c[0] not in todo.setdefault(s, []): todo[s].append(c[0])
print("references to add:", n, {k: len(v) for k, v in todo.items()})
if "--apply" not in sys.argv: sys.exit("Dry run: nothing written.")
tok = api.login()
for s, cl in todo.items():
    api.call(True, action="wbeditentity", id=s, data=json.dumps({"claims": cl}), token=tok, bot=1, summary="References: Bible, DS", **{"assert": "bot"}); time.sleep(1)
print("DONE")
