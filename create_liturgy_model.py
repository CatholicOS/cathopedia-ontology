#!/usr/bin/env python3
"""Liturgical books, theological and normative aspects (approved 2026-11-28): creates P64-P70 and Q1097-Q1115 from foundation46.json. Dry run unless --apply; repeatable; refuses unexpected IDs."""
import json, sys, time
from create_foundation import Api, HERE
m = json.load(open(HERE + "/foundation46.json", encoding="utf-8")); L = m["languages"]
assert [p["id"] for p in m["properties"]] == [f"P{n}" for n in range(64, 71)] and [i["id"] for i in m["items"]] == [f"Q{n}" for n in range(1097, 1116)]
for e in m["properties"] + m["items"]:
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
fresh = items == [f"Q{n}" for n in range(1, 1097)] and props == [f"P{n}" for n in range(1, 64)]
done = items == [f"Q{n}" for n in range(1, 1116)] and props == [f"P{n}" for n in range(1, 71)]
if not (fresh or done): sys.exit("refused: unexpected IDs")
print("create:", "no (already)" if done else "P64-P70 + Q1097-Q1115")
if "--apply" not in sys.argv or done: sys.exit("Dry run: nothing written." if not done else "")
tok = api.login(); kw = dict(token=tok, bot=1, **{"assert": "bot"})
def make(kind, e):
    d = {"labels": {l: {"language": l, "value": e["labels"][l]} for l in L}, "descriptions": {l: {"language": l, "value": e["descriptions"][l]} for l in L}}
    if kind == "property": d["datatype"] = e["datatype"]
    got = api.call(True, action="wbeditentity", new=kind, data=json.dumps(d, ensure_ascii=False), summary="Liturgical books: theological and normative aspects", **kw)["entity"]["id"]
    if got != e["id"]: sys.exit(f"STOPPED: expected {e['id']}, got {got}")
    time.sleep(1)
for p in m["properties"]: make("property", p)
for i in m["items"]: make("item", i)
print("DONE")
