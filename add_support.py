#!/usr/bin/env python3
"""P29 and Q34-Q36; the qualifier P29 on the 44 statements, three references; Mary's two statements. Dry run unless --apply; repeatable."""
import json, sys, time
from create_foundation import Api, HERE
m = json.load(open(HERE + "/foundation3.json", encoding="utf-8")); L = m["languages"]; B = {"assert": "bot"}
api = Api()
def exists(i): return "missing" not in api.call(action="wbgetentities", ids=i, props="info")["entities"][i]
def item(q): return {"type": "wikibase-entityid", "value": {"entity-type": "item", "id": q}}
def snak(p, dv): return {"snaktype": "value", "property": p, "datavalue": dv}
def ref(src, loc): return {"snaks": {"P4": [snak("P4", item(src))], "P28": [snak("P28", {"type": "string", "value": loc})]}, "snaks-order": ["P4", "P28"]}
def rkey(r): return sorted((p, json.dumps(s["datavalue"]["value"].get("id") if isinstance(s["datavalue"]["value"], dict) else s["datavalue"]["value"])) for p, l in r["snaks"].items() for s in l)
KIND = {"stated": "Q35", "derived": "Q36"}
rows = [l.rstrip("\n").split("\t") for l in open(HERE + "/support.tsv", encoding="utf-8")]
assert len(rows) == 44 and sum(r[3] == "derived" for r in rows) == 2
MORE = {("Q9", "P15", "Q1"): [("Q20", "I, q. 3, a. 3")], ("Q9", "P1", "Q8"): [("Q19", "481")]}
for q in ("Q2", "Q3", "Q4"): MORE[(q, "P1", "Q6")] = [("Q19", "252")]
NEW = [("Q5", "P1", "Q13", "stated", [("Q34", "53"), ("Q20", "III, q. 25, a. 5")]), ("Q5", "P1", "Q32", "derived", [("Q34", "53"), ("Q34", "56"), ("Q20", "III, q. 25, a. 5")])]
def vid(c): v = c["mainsnak"]["datavalue"]["value"]; return v.get("id") or "la:" + v["text"]
def build():
    ids = sorted({r[0] for r in rows} | {"Q5"}); out = {}; n = [0, 0, 0]
    E = api.call(action="wbgetentities", ids="|".join(ids), props="claims")["entities"]
    for s, p, v, k, _ in rows:
        c = [c for c in E[s]["claims"].get(p, []) if vid(c) == v]
        if len(c) != 1: sys.exit(f"STOPPED: {s} {p} {v}: found {len(c)} times")
        c = c[0]; ch = False
        have = [x["datavalue"]["value"]["id"] for x in c.get("qualifiers", {}).get("P29", [])]
        if have and have != [KIND[k]]: sys.exit(f"STOPPED: {s} {p} {v} has {have}")
        if not have:
            c.setdefault("qualifiers", {})["P29"] = [snak("P29", item(KIND[k]))]; c.setdefault("qualifiers-order", []).append("P29"); ch = True; n[0] += 1
        for r in MORE.get((s, p, v), []):
            if rkey(ref(*r)) not in [rkey(x) for x in c["references"]]: c["references"].append(ref(*r)); ch = True; n[1] += 1
        if ch: out.setdefault(s, []).append(c)
    for s, p, v, k, rs in NEW:
        if not any(vid(c) == v for c in E[s]["claims"].get(p, [])):
            out.setdefault(s, []).append({"mainsnak": snak(p, item(v)), "type": "statement", "rank": "normal", "qualifiers": {"P29": [snak("P29", item(KIND[k]))]}, "references": [ref(*r) for r in rs]}); n[2] += 1
    print("qualifiers", n[0], "references", n[1], "new statements", n[2]); return out
todo = build(); made = [e["id"] for e in m["properties"] + m["items"] if not exists(e["id"])]; print("to create:", made)
if "--apply" not in sys.argv: sys.exit("Dry run: nothing written.")
tok = api.login()
for kind, lst in (("property", m["properties"]), ("item", m["items"])):
    for e in lst:
        if e["id"] not in made: continue
        d = {k: {l: {"language": l, "value": e[k][l]} for l in L} for k in ("labels", "descriptions")}
        if kind == "property": d["datatype"] = e["datatype"]
        got = api.call(True, action="wbeditentity", new=kind, data=json.dumps(d, ensure_ascii=False), token=tok, bot=1, summary="Foundation of the ontology", **B)["entity"]["id"]
        if got != e["id"]: sys.exit(f"STOPPED: expected {e['id']}, got {got}")
        print("created", got); time.sleep(1)
for s, cl in todo.items():
    api.call(True, action="wbeditentity", id=s, data=json.dumps({"claims": cl}, ensure_ascii=False), token=tok, bot=1, summary="Kind of support; sources", **B); print(s, len(cl)); time.sleep(1)
print("DONE")
