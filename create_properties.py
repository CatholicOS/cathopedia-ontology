#!/usr/bin/env python3
"""Creates P1-P4 in order from foundation.json, stopping at an unexpected ID; then the Wikidata IDs (P3) on Q1-Q4. Dry run unless --apply."""
import json, sys
from create_foundation import Api, HERE
WD = {"Q1": ["Q190", "Q37090"], "Q2": ["Q186350"], "Q3": ["Q302", "Q1141210"], "Q4": ["Q58646537"]}
m = json.load(open(HERE + "/foundation.json", encoding="utf-8"))
api = Api()
ex = api.existing(122)
print("properties now:", ex)
for n, p in enumerate(m["properties"], 1):
    assert p["id"] == f"P{n}" and set(p["labels"]) == set(p["descriptions"]) == set(m["languages"]), p["id"]
    assert all(p["labels"][l] != p["descriptions"][l] for l in m["languages"])
    print(p["id"], p["datatype"], p["labels"]["it"], "|", p["labels"]["en"])
for l in m["languages"]: assert len({p["labels"][l] for p in m["properties"]}) == 4, l   # labels are unique per language
print(WD)
if ex: sys.exit("refused: there are properties already")
if "--apply" not in sys.argv: sys.exit("Dry run: nothing written.")
tok = api.login(); B = {"assert": "bot"}
for p in m["properties"]:
    d = {"datatype": p["datatype"], "labels": {l: {"language": l, "value": v} for l, v in p["labels"].items()},
         "descriptions": {l: {"language": l, "value": v} for l, v in p["descriptions"].items()}}
    got = api.call(True, action="wbeditentity", new="property", data=json.dumps(d, ensure_ascii=False), token=tok, bot=1, summary="Foundation properties", **B)["entity"]["id"]
    print("created", got)
    if got != p["id"]: sys.exit(f"STOPPED: expected {p['id']}")
for q, vals in WD.items():
    have = api.call(action="wbgetclaims", entity=q, property="P3")["claims"].get("P3", [])
    if have: sys.exit(f"STOPPED: {q} has P3 already")
    for v in vals:
        api.call(True, action="wbcreateclaim", entity=q, property="P3", snaktype="value", value=json.dumps(v), token=tok, bot=1, summary="Wikidata ID", **B)
        print(q, "P3", v)
print("DONE")
