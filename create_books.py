#!/usr/bin/env python3
"""Liturgical books (approved 2026-11-28): creates P63 and Q1093-Q1096 from foundation45.json, relabels Q635, removes Q635/Q961 P1 Q85. Dry run unless --apply; repeatable."""
import json, sys, time
from create_foundation import Api, HERE
m = json.load(open(HERE + "/foundation45.json", encoding="utf-8")); L = m["languages"]
assert [p["id"] for p in m["properties"]] == ["P63"] and [i["id"] for i in m["items"]] == [f"Q{n}" for n in range(1093, 1097)]
for e in m["properties"] + m["items"] + [m["relabel"]["Q635"]]:
    assert set(e["labels"]) == set(e["descriptions"]) == set(L) and all(e["labels"][l] != e["descriptions"][l] and len(e["descriptions"][l]) <= 250 for l in L)
api = Api()
def ids(ns):
    out, k = [], {}
    while True:
        r = api.call(action="query", list="allpages", apnamespace=ns, aplimit="max", **k)
        out += [t["title"].split(":")[-1] for t in r["query"]["allpages"]]
        if "continue" not in r: break
        k = {"apcontinue": r["continue"]["apcontinue"]}
    return sorted(out, key=lambda x: int(x[1:]))
items, props = ids(120), ids(122); print(items[-1], props[-1])
fresh = items == [f"Q{n}" for n in range(1, 1093)] and props == [f"P{n}" for n in range(1, 63)]
done = items == [f"Q{n}" for n in range(1, 1097)] and props == [f"P{n}" for n in range(1, 64)]
if not (fresh or done): sys.exit("refused: unexpected IDs")
E = api.call(action="wbgetentities", ids="Q635|Q961", props="claims|labels|descriptions")["entities"]
drop = {s: [c["id"] for c in E[s]["claims"].get(p, []) if c["mainsnak"]["datavalue"]["value"]["id"] == v] for s, p, v in m["remove"]}
rel = {l: (E["Q635"]["labels"][l]["value"], m["relabel"]["Q635"]["labels"][l]) for l in L if E["Q635"]["labels"].get(l, {}).get("value") != m["relabel"]["Q635"]["labels"][l]}
print("create:", "no (already)" if done else "P63 + Q1093-Q1096"); print("relabel Q635:", rel); print("remove:", drop)
if "--apply" not in sys.argv: sys.exit("Dry run: nothing written.")
tok = api.login(); kw = dict(token=tok, bot=1, **{"assert": "bot"})
def make(kind, e):
    d = {"labels": {l: {"language": l, "value": e["labels"][l]} for l in L}, "descriptions": {l: {"language": l, "value": e["descriptions"][l]} for l in L}}
    if kind == "property": d["datatype"] = e["datatype"]
    got = api.call(True, action="wbeditentity", new=kind, data=json.dumps(d, ensure_ascii=False), summary="Liturgical books", **kw)["entity"]["id"]
    if got != e["id"]: sys.exit(f"STOPPED: expected {e['id']}, got {got}")
    time.sleep(1)
if fresh:
    for p in m["properties"]: make("property", p)
    for i in m["items"]: make("item", i)
r = m["relabel"]["Q635"]
api.call(True, action="wbeditentity", id="Q635", data=json.dumps({"labels": {l: {"language": l, "value": r["labels"][l]} for l in L}, "descriptions": {l: {"language": l, "value": r["descriptions"][l]} for l in L}}, ensure_ascii=False), summary="The Italian edition of the Roman Missal", **kw)
for s, g in drop.items():
    if g: api.call(True, action="wbeditentity", id=s, data=json.dumps({"claims": [{"id": c, "remove": ""} for c in g]}), summary="A liturgical book, not a document of the Magisterium", **kw); time.sleep(1)
print("DONE")
