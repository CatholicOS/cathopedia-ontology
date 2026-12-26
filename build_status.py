#!/usr/bin/env python3
"""Dry run of the canonization-status pass (P72 «stato di canonizzazione»), proposed 2026-12-23. Writes nothing to the wiki.

Per person commemorated in the 2004 Martyrology (crmedr persons_commemorated.json, item found by P3 on the live repository):
- the status the 2004 Latin edition gives (sanctus -> Q7536 santo, beatus -> Q7535 beato), read per name from the
  honorific that precedes it in the eulogy (footnote companions: the group's honorific); qualifiers P32 = 2004 (year
  precision) and P29 Q35; one reference per eulogy, P4 Q962 + P28 "<day> <month>". It is the status of that time.
- the acts of the Holy See found in the chronological indexes of the Acta Apostolicae Sedis (1909-2024) and in the Acta
  Sanctae Sedis entries cmddr reads, parsed by cmddr's own parser (tools/src/acta): a beatification (Q7535) or a
  canonization (Q7537; an equipollent one Q7536), qualifiers P32 = the act's date, P73 = the Pope, P29 Q35; reference
  P4 <AAS|ASS item> + P28 "<vol> (<year>), p. <page>: «<incipit>»".
- preferred rank on the latest stage (a canonization act over the 2004 status of the same person).
Wikidata is a cross-check only: its undated P411 values are not imported (it calls many blesseds saints).

Inputs (scratchpad of the session that built them): the per-name readings (honor.json), the acts per person
(acta/stages.json, acta/review.json), the live repository (wb/live.json). Output: status_dryrun.json, status_report.md."""
import json, os, sys, collections
import check_rules as C
SP = sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-1000/s/377385524252/scratchpad"
CR = os.path.expanduser("~/development/CatholicOS_org/crmedr/data/")
E = json.load(open(SP + "/wb/live.json"))
PC = json.load(open(CR + "persons_commemorated.json", encoding="utf-8"))["items"]
HON = json.load(open(SP + "/st/honor.json"))
ST = json.load(open(SP + "/acta/stages.json")); REV = json.load(open(SP + "/acta/review.json"))
AAS, ASS = "Q90001", "Q90002"   # placeholders for the two source items awaiting approval
NOT_A_STATUS = {"Q126", "Q640", "Q641", "Q642", "Q7593", "Q7594", "Q7595"}  # the Mother of God and the archangels: no canonization
BYHAND = {"Q1713095": "santo"}  # Iulius of Dorostorum: «sancti Iulii» in his own eulogy, «cum beato Iulio» in Hesychius's
MESI = "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split()
POPE = {"Ioannes Paulus II": "Q1004", "Paulus VI": "Q842", "Pius X": "Q919", "Ioannes XXIII": "Q995", "Pius XII": "Q7541",
        "Pius XI": "Q7542", "Leo XIII": "Q7543", "Franciscus": "Q7544", "Benedictus XVI": "Q7545", "Benedictus XV": "Q7549"}
def item(q): return {"type": "wikibase-entityid", "value": {"entity-type": "item", "id": q}}
def snak(p, dv): return {"snaktype": "value", "property": p, "datavalue": dv}
def s(v): return {"type": "string", "value": v}
def t(iso, prec): return {"type": "time", "value": {"time": iso, "timezone": 0, "before": 0, "after": 0, "precision": prec,
                                                   "calendarmodel": "http://www.wikidata.org/entity/Q1985727"}}
def day(eu): m, d = int(eu[3:5]), int(eu[5:7]); return f"{d} {MESI[m-1]}"
def val(c): v = (c["mainsnak"].get("datavalue") or {}).get("value"); return v.get("id") if isinstance(v, dict) else v
byp3 = collections.defaultdict(list)
for k, x in E.items():
    if k.startswith("Q"):
        for c in (x.get("claims") or {}).get("P3", []): byp3[val(c)].append(k)
def stmt(v, quals, refs, rank="normal"):
    return {"mainsnak": snak("P72", item(v)), "type": "statement", "rank": rank,
            "qualifiers": {p: [snak(p, dv) for dv in dvs] for p, dvs in quals.items()},
            "qualifiers-order": list(quals),
            "references": [{"snaks": {p: [snak(p, dv)] for p, dv in r}, "snaks-order": [p for p, _ in r]} for r in refs]}
out, report, skipped = {}, collections.Counter(), []
review = {(r[0], r[2]) for r in REV}
for q, eus in PC.items():
    items = byp3.get(q)
    if not items: report["not on Cathopedia"] += 1; continue
    if set(items) <= NOT_A_STATUS: report["not a canonization subject (Mary, archangels)"] += 1; continue
    if q not in HON: report["a feast or title of Mary, not a person"] += 1; continue
    got = HON.get(q, {}).get("got", [])
    mr = BYHAND.get(q) or (got[0] if len(got) == 1 else None)
    if not mr: skipped.append((q, items, eus, HON.get(q, {}).get("errs"))); report["2004 status unresolved"] += 1; continue
    claims = [{"v": "Q7536" if mr == "santo" else "Q7535", "date": "2004", "kind": "mr2004",
               "c": stmt("Q7536" if mr == "santo" else "Q7535", {"P32": [t("+2004-00-00T00:00:00Z", 9)], "P29": [item("Q35")]},
                         [[("P4", item("Q962")), ("P28", s(day(e)))] for e in sorted(eus)])}]
    for k, a in sorted(ST.get(q, {}).items()):
        if (q, k) in review: continue
        if k == "beat" and a["date"] > "2004-05-16": report["beatification after the edition: a namesake, dropped"] += 1; continue
        v = "Q7535" if k == "beat" else ("Q7536" if "aequipoll" in (a["description"] or "").lower() else "Q7537")
        d = a["date"]; iso, prec = (f"+{d}T00:00:00Z", 11) if len(d) == 10 else (f"+{d}-00T00:00:00Z", 10)
        loc = f"{a['volume']}{(' ' + a['part']) if a.get('part') else ''} ({a['year']}), p. {a['page']}" + (f": «{a['incipit']}»" if a.get("incipit") else "")
        quals = {"P32": [t(iso, prec)]}
        if a["pope"] in POPE: quals["P73"] = [item(POPE[a["pope"]])]
        else: report["Pope not mapped"] += 1
        quals["P29"] = [item("Q35")]
        claims.append({"v": v, "date": d, "kind": k, "c": stmt(v, quals, [[("P4", item(AAS if a["series"] == "AAS" else ASS)), ("P28", s(loc))]])})
    canon = [x for x in claims if x["kind"] == "canon"]
    best = canon[-1] if canon else max(claims, key=lambda x: (x["date"][:4], x["kind"] == "mr2004"))
    best["c"]["rank"] = "preferred"
    for it in items:
        if (E[it].get("claims") or {}).get("P72"): report["already has P72 (skipped)"] += 1; continue
        out[it] = {"p3": q, "eulogies": sorted(eus), "mr2004": mr, "stages": [{"kind": x["kind"], "v": x["v"], "date": x["date"], "rank": x["c"]["rank"]} for x in claims],
                   "claims": [x["c"] for x in claims]}
    report["persons"] += 1; report["2004 " + mr] += 1
    for x in claims[1:]: report[f"AAS/ASS {x['kind']}"] += 1
    if mr == "beato" and canon: report["blessed in 2004, canonized since (AAS)"] += 1
# rules over the live repository, with the two placeholder source items overlaid
X = dict(E)
for q, lab in ((AAS, "Acta Apostolicae Sedis"), (ASS, "Acta Sanctae Sedis")):
    X[q] = {"id": q, "labels": {"it": {"language": "it", "value": lab}}, "claims": {}}
base = set(C.check(X))
for it, d in out.items(): X = C.overlay(X, it, {"claims": d["claims"]})
new = [b for b in C.check(X) if b not in base]
json.dump({"placeholders": {"AAS": AAS, "ASS": ASS}, "items": out, "unresolved": skipped, "review": REV}, open("status_dryrun.json", "w"), ensure_ascii=False)
print(dict(report)); print("items to edit", len(out), "statements", sum(len(d["claims"]) for d in out.values()))
print("rules:", "everything passes" if not new else "REFUSED: " + "; ".join(new[:10]))
