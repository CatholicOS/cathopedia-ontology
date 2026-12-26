#!/usr/bin/env python3
"""Canonizations since 2004 still missing after the status pass (2026-12-24), from status_gap.json: 2004 beati whose
canonization act is in the Acta Apostolicae Sedis but was not matched by name. Found in two ways: (1) the companions named
in the text of group decretals (Otranto 2013, Brazil 2017), read in the monthly fascicles of 2013-2025; (2) acts whose date
equals a dated canonization (Wikidata or crmedr) and whose heading's names are in the person's own 2004 eulogy (religious
names: Teresa of Calcutta, Nicola Saggio, Rivier, Brando...). Dates are the decretals' own «Datum»; all by Pope Francis.
Adds a P72 Q7537 statement, preferred; the earlier preferred statement becomes normal. Dry run unless --apply. Resumable."""
import json, sys, time
import check_rules as C
from create_foundation import Api
AAS, ASS = "Q7789", "Q7790"
P = {"FR": "Q7544", "JP2": "Q1004", "P6": "Q842", "P11": "Q7542", "P12": "Q7541", "P10": "Q919"}
G = json.load(open(__import__("os").path.dirname(__file__) + "/status_gap.json", encoding="utf-8"))
ACTS = [(k, "canon", r["date"], "FR", AAS, f"{r['vol']} ({r['year']}), p. {r['page']}" + (f": «{r['incipit']}»" if r.get("incipit") else "")) for k, r in G.items()]
def item(q): return {"type": "wikibase-entityid", "value": {"entity-type": "item", "id": q}}
def snak(p, dv): return {"snaktype": "value", "property": p, "datavalue": dv}
def t(d): return {"type": "time", "value": {"time": f"+{d}T00:00:00Z", "timezone": 0, "before": 0, "after": 0, "precision": 11,
                                            "calendarmodel": "http://www.wikidata.org/entity/Q1985727"}}
def stmt(kind, d, pope, src, loc):
    q = {"P32": [snak("P32", t(d))], "P73": [snak("P73", item(P[pope]))], "P29": [snak("P29", item("Q35"))]}
    return {"mainsnak": snak("P72", item("Q7535" if kind == "beat" else "Q7537")), "type": "statement", "rank": "normal",
            "qualifiers": q, "qualifiers-order": list(q),
            "references": [{"snaks": {"P4": [snak("P4", item(src))], "P28": [snak("P28", {"type": "string", "value": loc})]}, "snaks-order": ["P4", "P28"]}]}
def locs(c): return {s["datavalue"]["value"] for r in c.get("references", []) for s in r["snaks"].get("P28", [])}
api = Api(); its = sorted({a[0] for a in ACTS})
cur = api.call(action="wbgetentities", ids="|".join(its), props="claims|labels", languages="it")["entities"]
pay = {}
for it in its:
    have = cur[it]["claims"].get("P72", [])
    seen = set().union(*map(locs, have)) if have else set()
    new = [stmt(*a[1:]) for a in ACTS if a[0] == it and a[5] not in seen]
    if not new: continue
    claims = new[:]
    canon = [c for c in new if c["mainsnak"]["datavalue"]["value"]["id"] == "Q7537"]
    if canon:   # the canonization act becomes the preferred statement
        canon[-1]["rank"] = "preferred"
        for c in have:
            if c["rank"] == "preferred": claims.append({**c, "rank": "normal"})
    pay[it] = {"claims": claims}
    print(it, (cur[it]["labels"].get("it") or {"value": "(no it label)"})["value"], "| adds", [(c["mainsnak"]["datavalue"]["value"]["id"], c["qualifiers"]["P32"][0]["datavalue"]["value"]["time"][1:11], c["rank"]) for c in new], "| demotes" if canon else "")
E = C.load(api); base = set(C.check(E)); X = E
for it, d in pay.items(): X = C.overlay(X, it, d)
bad = [b for b in C.check(X) if b not in base]
if bad: sys.exit("refused by the consistency rules: " + "; ".join(bad))
print(f"rules: everything passes; {len(pay)} items, {sum(1 for a in ACTS)} acts")
if "--apply" not in sys.argv: sys.exit("Dry run: nothing written.")
tok = api.login()
for it, d in pay.items():   # each write is checked again by the guard
    api.call(True, token=tok, bot=1, **{"assert": "bot"}, action="wbeditentity", id=it, data=json.dumps(d, ensure_ascii=False),
             summary="Canonization status (P72): the canonization act in the Acta Apostolicae Sedis")
    print("written", it, flush=True); time.sleep(0.5)
time.sleep(3); F = api.call(action="wbgetentities", ids="|".join(its), props="claims")["entities"]
for it in its:
    cl = F[it]["claims"]["P72"]; pref = [c for c in cl if c["rank"] == "preferred"]
    missing = [a[5] for a in ACTS if a[0] == it and a[5] not in set().union(*map(locs, cl))]
    print(it, len(cl), "statements; preferred:", [(c["mainsnak"]["datavalue"]["value"]["id"], c["qualifiers"]["P32"][0]["datavalue"]["value"]["time"][1:11]) for c in pref], "| missing:", missing)
