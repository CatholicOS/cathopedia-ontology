#!/usr/bin/env python3
"""Creates Q262-Q324 and P53-P54 in order from foundation20.json (texts only). Dry run unless --apply; stops at an unexpected ID."""
import json, sys, time
from create_foundation import Api, HERE
m = json.load(open(HERE + "/foundation20.json", encoding="utf-8"))
L = m["languages"]
assert [p["id"] for p in m["properties"]] == [f"P{n}" for n in range(53, 55)] and [i["id"] for i in m["items"]] == [f"Q{n}" for n in range(262, 325)]
for e in m["properties"] + m["items"]:
    assert set(e["labels"]) == set(e["descriptions"]) == set(L)
    assert all(e["labels"][l] != e["descriptions"][l] and len(e["descriptions"][l]) <= 250 for l in L), e["id"]
api = Api()
def ids(ns): return sorted((t["title"].split(":")[-1] for t in api.call(action="query", list="allpages", apnamespace=ns, aplimit="max")["query"]["allpages"]), key=lambda x: int(x[1:]))
items, props = ids(120), ids(122)
print(items[-1], props[-1])
if items != [f"Q{n}" for n in range(1,262)] or props != [f"P{n}" for n in range(1,53)]: sys.exit("refused: not exactly Q1-Q261 and P1-P52")
old = {**api.call(action="wbgetentities", ids="|".join(f"P{n}" for n in range(1,27)), props="labels")["entities"], **api.call(action="wbgetentities", ids="|".join(f"P{n}" for n in range(27,53)), props="labels")["entities"]}
for l in L: assert not {o["labels"][l]["value"] for o in old.values()} & {p["labels"][l] for p in m["properties"]}, l
if "--apply" not in sys.argv: sys.exit(f"Dry run: {len(m['properties'])} properties and {len(m['items'])} items would be created; nothing written.")
tok = api.login()
def make(kind, e):
    d = {"labels": {l: {"language": l, "value": e["labels"][l]} for l in L}, "descriptions": {l: {"language": l, "value": e["descriptions"][l]} for l in L}}
    if kind == "property": d["datatype"] = e["datatype"]
    got = api.call(True, action="wbeditentity", new=kind, data=json.dumps(d, ensure_ascii=False), token=tok, bot=1, summary="Foundation of the ontology", **{"assert": "bot"})["entity"]["id"]
    if got != e["id"]: sys.exit(f"STOPPED: expected {e['id']}, got {got}")
    time.sleep(1)
for p in m["properties"]: make("property", p)
print("properties done")
for i in m["items"]: make("item", i)
print("DONE")
