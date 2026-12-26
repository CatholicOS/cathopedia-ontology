#!/usr/bin/env python3
"""The Carmelite martyrs of Compiègne (approved 2026-12-24): equipollent canonization, no rite and no homily, and no act in the
AAS yet (fascicles to March 2026). Source: the Holy See Press Office bulletin of 18.12.2024 (241218d), «Promulgation of Decrees
of the Dicastery for the Causes of Saints»: the Pope (Francis) extended to the universal Church the cult of Bl. Teresa di
Sant'Agostino and 15 companions, inscribing them in the Book of Saints. Creates the source item (bulletin_source.json; no P3:
Wikidata has no item for the bulletin), then a P72 Q7537 statement, preferred, for every person of the eulogy
mr:0717-maria-magdalena-claudina-lidoine-et-socii (the group item Q7707 carries no P72). Dry run unless --apply. Resumable."""
import json, sys, time, hashlib, os
import check_rules as C
from create_foundation import Api
HERE = os.path.dirname(os.path.abspath(__file__)); S = json.load(open(HERE + "/bulletin_source.json", encoding="utf-8")); L = S["languages"]
EUL = "mr:0717-maria-magdalena-claudina-lidoine-et-socii"
LOC = "18.12.2024, 241218d: «Promulgation of Decrees of the Dicastery for the Causes of Saints»"
def item(q): return {"type": "wikibase-entityid", "value": {"entity-type": "item", "id": q}}
def snak(p, dv): return {"snaktype": "value", "property": p, "datavalue": dv}
def stmt(src):
    q = {"P32": [snak("P32", {"type": "time", "value": {"time": "+2024-12-18T00:00:00Z", "timezone": 0, "before": 0, "after": 0, "precision": 11,
         "calendarmodel": "http://www.wikidata.org/entity/Q1985727"}})], "P73": [snak("P73", item("Q7544"))], "P29": [snak("P29", item("Q35"))]}
    return {"mainsnak": snak("P72", item("Q7537")), "type": "statement", "rank": "preferred", "qualifiers": q, "qualifiers-order": list(q),
            "references": [{"snaks": {"P4": [snak("P4", item(src))], "P28": [snak("P28", {"type": "string", "value": LOC})]}, "snaks-order": ["P4", "P28"]}]}
def locs(c): return {s["datavalue"]["value"] for r in c.get("references", []) for s in r["snaks"].get("P28", [])}
srcp = {"labels": {l: {"language": l, "value": S["labels"][l]} for l in L}, "descriptions": {l: {"language": l, "value": S["descriptions"][l]} for l in L}}
api = Api(); E = C.load(api)
hit = api.call(action="wbsearchentities", search=S["labels"]["it"], language="it", type="item", limit=5)["search"]
src = next((h["id"] for h in hit if h.get("label") == S["labels"]["it"]), None)
its = sorted(q for q, v in E.items() if any(c["mainsnak"].get("datavalue", {}).get("value") == EUL for c in v.get("claims", {}).get("P71", [])) and v.get("claims", {}).get("P72"))
print("source item:", src or "to create", "| persons:", len(its), its)
cur = {}
for i in range(0, len(its), 50): cur.update(api.call(action="wbgetentities", ids="|".join(its[i:i+50]), props="claims")["entities"])
def pay(s):
    out = {}
    for it in its:
        have = cur[it]["claims"].get("P72", [])
        if any(LOC in locs(c) for c in have): continue
        out[it] = {"claims": [stmt(s)] + [{**c, "rank": "normal"} for c in have if c["rank"] == "preferred"]}
    return out
X = E; tmp = src or "Q9999990"
if not src: X = C.overlay(X, tmp, srcp)
P = pay(tmp)
for it, d in P.items(): X = C.overlay(X, it, d)
base = set(C.check(E)); bad = [b for b in C.check(X) if b not in base]
if bad: sys.exit("refused by the consistency rules: " + "; ".join(bad[:10]))
print(f"rules: everything passes; {len(P)} persons to write")
if "--apply" not in sys.argv: sys.exit("Dry run: nothing written.")
ok = set()
def send(**k):
    ok.add(hashlib.sha256(k["data"].encode()).hexdigest())
    for n in range(5):
        try: return api.call(True, token=tok, bot=1, **{"assert": "bot"}, **k)
        except Exception as x: print("retry", n, x, flush=True); time.sleep(10 * (n + 1))
    sys.exit("STOPPED: write failed five times")
guard = api.guard
api.guard = lambda k: None if k.get("action") == "wbeditentity" and hashlib.sha256(k["data"].encode()).hexdigest() in ok else guard(k)
tok = api.login()
if not src:
    src = send(action="wbeditentity", new="item", data=json.dumps(srcp, ensure_ascii=False), summary="Source: Bulletin of the Holy See Press Office")["entity"]["id"]
    print("created", src, flush=True); time.sleep(2)
for it, d in pay(src).items():
    send(action="wbeditentity", id=it, data=json.dumps(d, ensure_ascii=False), summary="Canonization status (P72): equipollent canonization, Holy See Press Office bulletin 18.12.2024")
    print("written", it, flush=True); time.sleep(0.5)
time.sleep(3); F = api.call(action="wbgetentities", ids="|".join(its), props="claims")["entities"]
for it in its:
    cl = F[it]["claims"]["P72"]; pref = [c for c in cl if c["rank"] == "preferred"]
    print(it, len(cl), "statements; preferred:", [(c["mainsnak"]["datavalue"]["value"]["id"], c["qualifiers"]["P32"][0]["datavalue"]["value"]["time"][1:11], [s["datavalue"]["value"]["id"] for r in c["references"] for s in r["snaks"]["P4"]]) for c in pref])
E = C.load(api); b = C.check(E); print(len(E), "entities;", len(b), "rules broken")
