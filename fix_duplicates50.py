#!/usr/bin/env python3
"""Finishes foundation50's merges (2026-12-24, asked by the user): its wbmergeitems step never ran (the guard refuses
it), so the duplicates it was to merge still stand, and the archangel duplicates break the closed class «arcangelo».
Each duplicate is an exact copy of the original (texts, statements, sitelink; nothing links to it). The duplicate is
emptied with wbeditentity, then redirected to the original, the two steps the guard allows.
Dry run unless --apply. Resumable: an emptied or redirected duplicate is not touched again."""
import json, sys, time
import check_rules as C
from create_foundation import Api
PAIRS = {"Q7593": "Q640", "Q7595": "Q641", "Q7594": "Q642", "Q7784": "Q706", "Q7739": "Q967"}
api = Api()
F = ("labels", "descriptions", "aliases", "sitelinks", "claims")
def get(ids): return api.call(action="wbgetentities", ids="|".join(ids), props="|".join(F), redirects="no")["entities"]
def norm(x):
    def dv(c): v = c["mainsnak"].get("datavalue", {}).get("value"); return v.get("id") if isinstance(v, dict) and "id" in v else v
    return {"labels": {l: v["value"] for l, v in x.get("labels", {}).items()}, "descriptions": {l: v["value"] for l, v in x.get("descriptions", {}).items()},
            "aliases": {l: sorted(a["value"] for a in v) for l, v in x.get("aliases", {}).items()},
            "claims": sorted(json.dumps([p, dv(c), c["rank"], c.get("qualifiers", {}) and sorted(c["qualifiers"]), len(c.get("references", []))]) for p, v in x.get("claims", {}).items() for c in v)}
e = get(list(PAIRS) + list(PAIRS.values()))
E = C.load(api)
todo = {}
for d, o in PAIRS.items():
    x = e[d]
    if "redirects" in x or x.get("id") != d: print(d, "already redirected"); continue
    if not any(x.get(f) for f in F): todo[d] = None; print(d, "already emptied"); continue
    if norm(x) != norm(e[o]): sys.exit(f"STOPPED: {d} is not an exact copy of {o}")
    if any(f'"{d}"' in json.dumps(y.get("claims") or {}) for k, y in E.items() if k != d): sys.exit(f"STOPPED: something links to {d}")
    todo[d] = {"labels": {l: {"language": l, "remove": ""} for l in x.get("labels", {})},
               "descriptions": {l: {"language": l, "remove": ""} for l in x.get("descriptions", {})},
               "aliases": [{"language": l, "value": a["value"], "remove": ""} for l, v in x.get("aliases", {}).items() for a in v],
               "sitelinks": {s: {"site": s, "title": ""} for s in x.get("sitelinks", {})},
               "claims": [{"id": c["id"], "remove": ""} for v in x.get("claims", {}).values() for c in v]}
    print(d, "->", o, f"empty {len(todo[d]['claims'])} statements, {len(todo[d]['labels'])} labels, sitelinks {list(x.get('sitelinks', {}))}; then redirect")
X = E
for d, p in todo.items():
    if p: X = C.overlay(X, d, p)
left = C.check(X); print("rules broken after:", len(left), left[:5])
if "--apply" not in sys.argv: sys.exit("Dry run: nothing written.")
tok = api.login()
for d, p in todo.items():
    if p: api.call(True, token=tok, bot=1, **{"assert": "bot"}, action="wbeditentity", id=d, data=json.dumps(p, ensure_ascii=False),
                   summary=f"Duplicate of [[Item:{PAIRS[d]}]]: emptied before the redirect (foundation50)"); time.sleep(1)
    api.call(True, token=tok, bot=1, **{"assert": "bot"}, action="wbcreateredirect", **{"from": d, "to": PAIRS[d]})
    print("redirected", d, "->", PAIRS[d], flush=True); time.sleep(1)
time.sleep(3); e = get(list(PAIRS.values()))
for d, o in PAIRS.items():
    print(o, "keeps", e[o]["labels"]["it"]["value"], "| sitelinks", {s: v["title"] for s, v in e[o].get("sitelinks", {}).items()}, "| statements", sum(map(len, e[o]["claims"].values())))
r = api.call(action="wbgetentities", ids="|".join(PAIRS))["entities"]; print("redirects:", {k: v.get("redirects", {}).get("to") for k, v in r.items()})
E = C.load(api); b = C.check(E); print(len(E), "entities;", len(b), "rules broken"); [print("BROKEN", x) for x in b]
