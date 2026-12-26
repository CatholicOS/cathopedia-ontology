#!/usr/bin/env python3
"""The 12 acts of the status pass's review list, approved 2026-12-24 after reading each act in the local AAS/ASS copies
(scratchpad aaschk/). Dates are the acts' own: Sarnelli's brief misprints its year «MCMXCV» (regnal year 18 and its text
give 12 May 1996); Rafols's brief, in AAS 87 (1995), is dated 16 Oct 1994 (the index has 1996); Postel's brief is dated
22 Jan 1908. Angela's canonization (AAS 96) and Beyzym (AAS 95) are not held locally: from the AAS index.
Adds P72 statements; the preferred rank moves to a canonization act where one is added. Dry run unless --apply.
Resumable: a statement whose reference locator is already on the item is not added again."""
import json, sys, time
import check_rules as C
from create_foundation import Api
AAS, ASS = "Q7789", "Q7790"
P = {"JP2": "Q1004", "P6": "Q842", "P11": "Q7542", "P12": "Q7541", "P10": "Q919"}
ACTS = [  # item, kind, date, pope, series, locator
    ("Q2075", "beat", "1982-11-05", "JP2", AAS, "75 I (1983), p. 300"),
    ("Q2075", "canon", "2003-05-04", "JP2", AAS, "96 (2004), p. 249: «Verbum enim crucis»"),
    ("Q3321", "canon", "1950-07-09", "P12", AAS, "43 (1951), p. 413: «Lilia spinis»"),
    ("Q1893", "canon", "1975-05-25", "P6", AAS, "68 (1976), p. 97: «Divini verba Salvatoris»"),
    ("Q2883", "beat", "1993-05-16", "JP2", AAS, "86 (1994), p. 561: «Laudabo Dominum»"),
    ("Q5522", "beat", "1998-03-15", "JP2", AAS, "91 (1999), p. 90: «Et si exaltatus»"),
    ("Q6164", "beat", "2002-08-18", "JP2", AAS, "95 (2003), p. 821: «Nam si evangelizavero»"),
    ("Q5893", "beat", "1925-07-05", "P11", AAS, "17 (1925), p. 366: «E Christi latere»"),
    ("Q5781", "beat", "1976-11-14", "P6", AAS, "69 (1977), p. 252: «Omnia et in omnibus»"),
    ("Q3875", "beat", "1996-05-12", "JP2", AAS, "89 (1997), p. 157: «Docete omnes»"),
    ("Q5265", "beat", "1994-10-16", "JP2", AAS, "87 (1995), p. 987: «In hoc cognovimus»"),
    ("Q4300", "beat", "1908-01-22", "P10", ASS, "41 (1908), p. 748"),
]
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
    print(it, cur[it]["labels"]["it"]["value"], "| adds", [(c["mainsnak"]["datavalue"]["value"]["id"], c["qualifiers"]["P32"][0]["datavalue"]["value"]["time"][1:11], c["rank"]) for c in new], "| demotes" if canon else "")
E = C.load(api); base = set(C.check(E)); X = E
for it, d in pay.items(): X = C.overlay(X, it, d)
bad = [b for b in C.check(X) if b not in base]
if bad: sys.exit("refused by the consistency rules: " + "; ".join(bad))
print(f"rules: everything passes; {len(pay)} items, {sum(1 for a in ACTS)} acts")
if "--apply" not in sys.argv: sys.exit("Dry run: nothing written.")
tok = api.login()
for it, d in pay.items():   # each write is checked again by the guard
    api.call(True, token=tok, bot=1, **{"assert": "bot"}, action="wbeditentity", id=it, data=json.dumps(d, ensure_ascii=False),
             summary="Canonization status (P72): acts in the Acta Apostolicae Sedis / Acta Sanctae Sedis, checked on the page")
    print("written", it, flush=True); time.sleep(0.5)
time.sleep(3); F = api.call(action="wbgetentities", ids="|".join(its), props="claims")["entities"]
for it in its:
    cl = F[it]["claims"]["P72"]; pref = [c for c in cl if c["rank"] == "preferred"]
    missing = [a[5] for a in ACTS if a[0] == it and a[5] not in set().union(*map(locs, cl))]
    print(it, len(cl), "statements; preferred:", [(c["mainsnak"]["datavalue"]["value"]["id"], c["qualifiers"]["P32"][0]["datavalue"]["value"]["time"][1:11]) for c in pref], "| missing:", missing)
