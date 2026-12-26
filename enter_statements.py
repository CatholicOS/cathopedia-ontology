#!/usr/bin/env python3
"""Creates Q33 (the humanity of Christ) and enters statements1.tsv with qualifiers and references. Dry run unless --apply. Repeatable: what is there is skipped."""
import json, sys, time, re
from create_foundation import Api, HERE
LG = ["it", "en", "la", "es", "fr", "de", "pt"]
Q33 = {"labels": ["umanità di Cristo", "humanity of Christ", "humanitas Christi", "humanidad de Cristo", "humanité du Christ", "Menschheit Christi", "humanidade de Cristo"],
       "descriptions": ["natura umana individuale assunta dal Figlio; il suo soggetto è la Persona divina del Figlio, non è una persona", "individual human nature assumed by the Son; its subject is the divine Person of the Son, it is not a person", "natura humana individua a Filio assumpta; subiectum eius est Persona divina Filii, ipsa non est persona", "naturaleza humana individual asumida por el Hijo; su sujeto es la Persona divina del Hijo, no es una persona", "nature humaine individuelle assumée par le Fils ; son sujet est la Personne divine du Fils, elle n’est pas une personne", "vom Sohn angenommene individuelle menschliche Natur; ihr Subjekt ist die göttliche Person des Sohnes, sie ist keine Person", "natureza humana individual assumida pelo Filho; o seu sujeito é a Pessoa divina do Filho, não é uma pessoa"]}
api = Api()
rows = [l.rstrip("\n").split("\t") for l in open(HERE + "/statements1.tsv", encoding="utf-8") if l.strip() and l[0] != "#"]
rows = [r for r in rows if "choose" not in r[4]]
for r in rows:
    if r[:3] == ["Q3", "P13", "Q10"]: r[2], r[4] = "Q33", r[4] + " ; Q20|III, q. 2, a. 2 ad 3"
rows.append(["Q33", "P1", "Q10", "", "Q20|III, q. 2, a. 2 ad 3"])
ORIGIN = {"P9", "P10", "P11"}
for r in rows:
    assert not (r[0] in ("Q1", "Q9") and r[1] in ORIGIN) and not (r[0] in ("Q3", "Q33") and r[1:3] == ["P1", "Q32"]) and not (r[0] == "Q1" and r[1] == "P1") and not (r[0] == "Q33" and r[1] in ("P25", "P26", "P27")), r
def item(q): return {"type": "wikibase-entityid", "value": {"entity-type": "item", "id": q}}
def snak(p, dv): return {"snaktype": "value", "property": p, "datavalue": dv}
def val(v): return {"type": "monolingualtext", "value": {"language": v[:2], "text": v[3:]}} if v.startswith("la:") else item(v)
def ref(s):
    src, loc = [x.strip() for x in s.split("|")]
    m = re.fullmatch(r"(DB \d+) \((Q\d+)\)", loc)
    sn = {"P4": [snak("P4", item(src))]}
    if m: sn["P4"].append(snak("P4", item(m[2]))); loc = m[1]
    sn["P28"] = [snak("P28", {"type": "string", "value": loc})]
    return {"snaks": sn, "snaks-order": ["P4", "P28"]}
def claim(r):
    c = {"mainsnak": snak(r[1], val(r[2])), "type": "statement", "rank": "normal", "references": [ref(x) for x in r[4].split(" ; ")]}
    if r[3]:
        p, q = r[3].split("="); c["qualifiers"] = {p: [snak(p, item(q))]}; c["qualifiers-order"] = [p]
    return c
ids = sorted({r[0] for r in rows}, key=lambda x: int(x[1:]))
ents = api.call(action="wbgetentities", ids="|".join(ids), props="claims")["entities"]
def same(a, b):
    a, b = a["value"], b["value"]
    return (a.get("id") == b.get("id")) if "id" in b else (a.get("text"), a.get("language")) == (b["text"], b["language"])
todo = {}
for r in rows:
    have = [] if "missing" in ents.get(r[0], {}) else ents[r[0]].get("claims", {}).get(r[1], [])
    if not any(same(h["mainsnak"]["datavalue"], val(r[2])) for h in have): todo.setdefault(r[0], []).append(claim(r))
print({k: len(v) for k, v in todo.items()}, "total", sum(map(len, todo.values())), "| Q33 exists:", "missing" not in ents["Q33"])
if "--apply" not in sys.argv: sys.exit("Dry run: nothing written.")
tok = api.login(); B = {"assert": "bot"}
if "missing" in ents["Q33"]:
    got = api.call(True, action="wbeditentity", new="item", data=json.dumps({k: {l: {"language": l, "value": v} for l, v in zip(LG, Q33[k])} for k in Q33}, ensure_ascii=False), token=tok, bot=1, summary="Foundation of the ontology", **B)["entity"]["id"]
    if got != "Q33": sys.exit(f"STOPPED: expected Q33, got {got}")
    print("created Q33")
for q, cl in todo.items():
    api.call(True, action="wbeditentity", id=q, data=json.dumps({"claims": cl}, ensure_ascii=False), token=tok, bot=1, summary="Statements with their sources", **B)
    print(q, len(cl)); time.sleep(1)
print("DONE")
