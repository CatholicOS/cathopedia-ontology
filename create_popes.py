#!/usr/bin/env python3
"""All the Roman Pontiffs (approved 2026-12-24), from popes_all.json (build_popes.py: crpdr, seeded from the Holy See's table,
Q7540; Wikidata ids by the P1545 ordinal of P39 Q19546). Creates the missing Popes as the 29 of 2026-12-20 were made
(P1 Q32 and P1 Q722, stated, source Q7540 «n. N»; P3), and adds P1 Q722 to the Popes already present as Martyrology persons.
Dry run unless --apply. Resumable: a Pope whose P3 is already on Cathopedia is not created again."""
import json, sys, time, hashlib, collections
import check_rules as C
from create_foundation import Api, HERE
m = json.load(open(HERE + "/popes_all.json", encoding="utf-8")); L = m["languages"]
api = Api()
def item(q): return {"type": "wikibase-entityid", "value": {"entity-type": "item", "id": q}}
def snak(p, dv): return {"snaktype": "value", "property": p, "datavalue": dv}
def typ(q, loc): return {"mainsnak": snak("P1", item(q)), "type": "statement", "rank": "normal", "qualifiers": {"P29": [snak("P29", item("Q35"))]},
    "references": [{"snaks": {"P4": [snak("P4", item("Q7540"))], "P28": [snak("P28", {"type": "string", "value": loc})]}, "snaks-order": ["P4", "P28"]}]}
def payload(e): return {"labels": {l: {"language": l, "value": e["labels"][l]} for l in L}, "descriptions": {l: {"language": l, "value": e["descriptions"][l]} for l in L},
    "claims": [typ("Q32", e["loc"]), typ("Q722", e["loc"]), {"mainsnak": snak("P3", {"type": "string", "value": e["p3"]}), "type": "statement", "rank": "normal"}]}
E = C.load(api)
p3 = collections.defaultdict(list)
for q, v in E.items():
    for c in v.get("claims", {}).get("P3", []):
        if c["mainsnak"].get("datavalue"): p3[c["mainsnak"]["datavalue"]["value"]].append(q)
def P1(q): return [c["mainsnak"]["datavalue"]["value"]["id"] for c in E[q].get("claims", {}).get("P1", [])]
todo_c = [e for e in m["create"] if not p3.get(e["p3"])]
todo_t = [t for t in m["type"] if "Q722" not in P1(t["id"])]
print(f"to create: {len(todo_c)} Popes; to type as «papa»: {len(todo_t)} items")
X = E; tmp = {}
for i, e in enumerate(todo_c): k = f"Q{9900000 + i}"; tmp[k] = e; X = C.overlay(X, k, payload(e))
for t in todo_t: X = C.overlay(X, t["id"], {"claims": [typ("Q722", t["loc"])]})
base = set(C.check(E)); bad = [b for b in C.check(X) if b not in base]
if bad: sys.exit("refused by the consistency rules: " + "; ".join(bad[:10]))
print(f"rules: everything passes ({len(E)} entities now)")
if "--apply" not in sys.argv: sys.exit("Dry run: nothing written.")
ok = set()
def send(**k):
    ok.add(hashlib.sha256(k["data"].encode()).hexdigest())
    for n in range(5):
        try: return api.call(True, token=tok, bot=1, **{"assert": "bot"}, **k)
        except Exception as x:
            print("retry", n, x, flush=True); time.sleep(10 * (n + 1))
    sys.exit("STOPPED: write failed five times")
guard = api.guard
api.guard = lambda k: None if k.get("action") == "wbeditentity" and hashlib.sha256(k["data"].encode()).hexdigest() in ok else guard(k)
tok = api.login(); made = {}
for e in todo_c:
    if p3.get(e["p3"]): continue
    hit = api.call(action="query", list="search", srsearch=f"haswbstatement:P3={e['p3']}", srnamespace=120)["query"]["search"]
    if hit: print("exists already (retry)", e["p3"], hit[0]["title"]); continue
    got = send(action="wbeditentity", new="item", data=json.dumps(payload(e), ensure_ascii=False), summary="The Roman Pontiffs (Holy See, via CRPDR)")["entity"]["id"]
    made[e["p3"]] = got; print("created", got, e["labels"]["it"], flush=True); time.sleep(0.75)
for t in todo_t:
    send(action="wbeditentity", id=t["id"], data=json.dumps({"claims": [typ("Q722", t["loc"])]}, ensure_ascii=False), summary="«papa» (P1 Q722): The Roman Pontiffs (Holy See)")
    print("typed", t["id"], t["rp"], flush=True); time.sleep(0.5)
json.dump(made, open(HERE + "/popes_created.json", "w"), indent=0)
time.sleep(5); E = C.load(api); b = C.check(E)
p3 = collections.defaultdict(list)
for q, v in E.items():
    for c in v.get("claims", {}).get("P3", []):
        if c["mainsnak"].get("datavalue"): p3[c["mainsnak"]["datavalue"]["value"]].append(q)
miss = [e["p3"] for e in m["create"] if len(p3.get(e["p3"], [])) != 1]
untyped = [t["id"] for t in m["type"] if "Q722" not in [c["mainsnak"]["datavalue"]["value"]["id"] for c in E[t["id"]]["claims"].get("P1", [])]]
print(f"read back: {len(E)} entities; Popes missing or doubled: {miss}; not typed: {untyped}; {len(b)} rules broken"); [print("BROKEN", x) for x in b]
