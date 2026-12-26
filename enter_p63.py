#!/usr/bin/env python3
"""Enters the P63 TSV given as argv[1] (m:<lang>:<text> values) (value, P29, references); editorial rows have neither P29 nor references. Dry run unless --apply; repeatable; verifies."""
import json, sys, time, re
from create_foundation import Api, HERE
api = Api(); KIND = {"stated": "Q35", "derived": "Q36"}
import unicodedata
rows = [unicodedata.normalize("NFC", l).rstrip("\n").split("\t") for l in open(HERE + "/" + sys.argv[1], encoding="utf-8")]
assert all(len(r) == 7 and r[1] == "P63" and r[2].startswith("m:") for r in rows) and len({tuple(r[:3]) for r in rows}) == len(rows)
for r in rows: assert not (r[1] == "P17" and r[0] in ("Q1", "Q2", "Q3", "Q4", "Q9")) and not (r[0] in ("Q1", "Q9") or (r[0] in ("Q3", "Q33") and r[2] == "Q32") or (r[1] == "P34" and r[2] == "Q2") or (r[0] == "Q69" and r[2] == "Q63")), r
def item(q): return {"type": "wikibase-entityid", "value": {"entity-type": "item", "id": q}}
def snak(p, dv): return {"snaktype": "value", "property": p, "datavalue": dv}
def ref(s):
    if "|" not in s: return {"snaks": {"P4": [snak("P4", item(s.strip()))]}, "snaks-order": ["P4"]}
    src, loc = [x.strip() for x in s.split("|")]; m = re.fullmatch(r"(D[BS] \d+(?:–\d+)?) \((Q\d+)\)", loc); sn = {"P4": [snak("P4", item(src))]}
    if m: sn["P4"].append(snak("P4", item(m[2]))); loc = m[1]
    sn["P28"] = [snak("P28", {"type": "string", "value": loc})]
    return {"snaks": sn, "snaks-order": ["P4", "P28"]}
def key(r): return sorted((p, s["datavalue"]["value"] if isinstance(s["datavalue"]["value"], str) else s["datavalue"]["value"]["id"]) for p, l in r["snaks"].items() for s in l)
def vid(c):
    v = c["mainsnak"]["datavalue"]["value"]
    if isinstance(v, dict) and "text" in v: return "m:" + v["language"] + ":" + v["text"]
    return v.get("id") or v.get("time", "")[1:11] if isinstance(v, dict) else v
def val(v): return {"type": "monolingualtext", "value": {"language": v.split(":")[1], "text": v.split(":", 2)[2]}} if v.startswith("m:") else {"type": "string", "value": v[2:]} if v.startswith("s:") else item(v) if v[0] == "Q" else {"type": "time", "value": {"time": f"+{v}T00:00:00Z", "timezone": 0, "before": 0, "after": 0, "precision": 11, "calendarmodel": "http://www.wikidata.org/entity/Q1985727"}}
def plan():
    need = sorted({x for r in rows for x in (r[0], r[1], r[2]) if x[0] in "QP" and not x.startswith("m:")} | {"Q9"} | {m for r in rows for m in re.findall(r"Q\d+(?=\|)", r[4])} | {"Q76", "Q21", "Q30"})
    E = {}
    for i in range(0, len(need), 50): E.update(api.call(action="wbgetentities", ids="|".join(need[i:i+50]), props="claims|labels")["entities"])
    miss = [x for x in need if "missing" in E[x]]
    if miss: print("missing entities:", miss)
    lab = lambda x: x if x not in E else E[x].get("labels", {}).get("en", {}).get("value", "?")
    todo = {}; ok = 0
    for s, p, v, k, rs, sense, repl in rows:
        want = [ref(x) for x in rs.split(" ; ")] if rs else []; assert bool(rs) == bool(k)
        c = [c for c in E[s].get("claims", {}).get(p, []) if vid(c) == (v[2:] if v.startswith("s:") else v)]
        if not c:
            print(f"+ {lab(s)} | {lab(p)} | {lab(v)} | {k} | {rs}")
            todo.setdefault(s, []).append({"mainsnak": snak(p, val(v)), "type": "statement", "rank": "normal", "qualifiers": {**({"P29": [snak("P29", item(KIND[k]))]} if k else {}), **({"P46": [snak("P46", item(repl))]} if repl else {}), **({"P45": [snak("P45", {"type": "monolingualtext", "value": {"language": sense[:2], "text": sense[3:]}})]} if sense else {})}, "references": want})
        else:
            same = len(c) == 1 and [x["datavalue"]["value"]["id"] for x in c[0].get("qualifiers", {}).get("P29", [])] == ([KIND[k]] if k else []) and sorted(map(key, c[0].get("references", []))) == sorted(map(key, want))
            if not same: sys.exit(f"STOPPED: {s} {p} {v} differs")
            ok += 1
    print("already right", ok, "to write", sum(map(len, todo.values()))); return todo, miss
todo, miss = plan()
if "--apply" not in sys.argv: sys.exit("Dry run: nothing written.")
if miss: sys.exit("refused")
tok = api.login()
for s, cl in todo.items():
    api.call(True, action="wbeditentity", id=s, data=json.dumps({"claims": cl}, ensure_ascii=False), token=tok, bot=1, summary="Statements with their sources", **{"assert": "bot"}); time.sleep(1)
time.sleep(3); plan(); print("DONE")
