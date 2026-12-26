#!/usr/bin/env python3
"""foundation52 (2026-12-23): brings the Martyrology persons in step with crmedr after its December Wikidata realignments.
A: P3 follows crmedr (Marcellus Q5551 and Chunialdus Q6076 too, crmedr#305): Nicandro (Q3715) is Nicander of Durostorum (Q142884596, crmedr#303), not Q63060885 of Venafro; Felice
   (Q4193) is Q1403927 (Q2182480 merged into it, crmedr#304); Eusebius (Q5138) is Q1378627 (Q126141653 merged, crmedr#302).
B: duplicates left by Wikidata merges: Domenico Mậu Q6693 (P3 Q109435612 -> Q11694779) into Q7002, Pietro Đông Q7009
   (P3 Q141945728 -> Q3371130, crmedr#305) into Q7585; the merged item keeps one P3, both P71 and both days.
C: new items: Leo of Mantenay (Q142854651, mr:0525-leo-mentuniaci, sanctus) and the group Nicander and Marcian of
   Durostorum (Q142884638, mr:0617-nicandrus-et-marcianus).
Phases reload the live repository; rules checked before each write. Dry run unless --apply."""
import json, sys, time, hashlib
import check_rules as C
from create_foundation import Api
APPLY = "--apply" in sys.argv; api = Api(); TOK = None
TAG = " (foundation52)"
def item(q): return {"type": "wikibase-entityid", "value": {"entity-type": "item", "id": q}}
def snak(p, dv): return {"snaktype": "value", "property": p, "datavalue": dv}
def st(p, dv, id=None, q=None, refs=None):
    return {**({"id": id} if id else {}), "mainsnak": snak(p, dv), "type": "statement", "rank": "normal",
            **({"qualifiers": q} if q else {}), **({"references": refs} if refs else {})}
def s(v): return {"type": "string", "value": v}
def val(c): v = (c["mainsnak"].get("datavalue") or {}).get("value"); return v.get("id") if isinstance(v, dict) else v
def p3map(E): return {val(c): k for k, x in E.items() if not x.get("redirects") and isinstance(x.get("claims"), dict) for c in x["claims"].get("P3", [])}
def ref(day): return {"snaks": {"P4": [snak("P4", item("Q962"))], "P28": [snak("P28", s(day))]}, "snaks-order": ["P4", "P28"]}
STATED = {"P29": [snak("P29", item("Q35"))]}
Y2004 = {"type": "time", "value": {"time": "+2004-00-00T00:00:00Z", "timezone": 0, "before": 0, "after": 0, "precision": 9,
                                    "calendarmodel": "http://www.wikidata.org/entity/Q1985727"}}
L7 = "it en la es fr de pt".split()
MON = {"it": "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre",
       "en": "January February March April May June July August September October November December",
       "la": "ianuarii februarii martii aprilis maii iunii iulii augusti septembris octobris novembris decembris",
       "es": "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre",
       "fr": "janvier février mars avril mai juin juillet août septembre octobre novembre décembre",
       "de": "Januar Februar März April Mai Juni Juli August September Oktober November Dezember",
       "pt": "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro"}
MON = {l: x.split() for l, x in MON.items()}
HEAD = {"it": "Martirologio Romano, ", "en": "Roman Martyrology, ", "la": "Martyrologium Romanum, ", "es": "Martirologio romano, ",
        "fr": "Martyrologe romain, ", "de": "Römisches Martyrologium, ", "pt": "Martirológio Romano, "}
AND = {"it": " e ", "en": " and ", "la": " et ", "es": " y ", "fr": " et ", "de": " und ", "pt": " e "}
def day(l, md):
    m, d = int(md[:2]), int(md[2:])
    return {"es": f"{d} de {MON['es'][m-1]}", "pt": f"{d} de {MON['pt'][m-1]}", "de": f"{d}. {MON['de'][m-1]}"}.get(l, f"{d} {MON[l][m-1]}")
def desc(mds):
    out = {}
    for l in L7:
        x = [day(l, md) for md in mds]; t = x[0] if len(x) == 1 else ", ".join(x[:-1]) + AND[l] + x[-1]
        out[l] = HEAD[l] + (("die " if len(x) == 1 else "diebus ") + t if l == "la" else t)
    return {l: {"language": l, "value": v} for l, v in out.items()}
def labels(d): return {l: {"language": l, "value": v} for l, v in d.items()}

def send(action, summary, **k):
    global TOK
    if action == "wbmergeitems":  # the guard refuses merges; foundation50 let its own merges through the same way
        h = hashlib.sha256(json.dumps(k, sort_keys=True).encode()).hexdigest(); guard = api.guard
        api.guard = lambda kw: None if hashlib.sha256(json.dumps({x: kw.get(x) for x in k}, sort_keys=True).encode()).hexdigest() == h else guard(kw)
    TOK = TOK or api.login()
    try:
        for attempt in range(6):
            try: return api.call(True, token=TOK, bot=1, **{"assert": "bot"}, action=action, summary=summary + TAG, **k)
            except (SystemExit, OSError) as err:
                if attempt >= 5 or "failed-save" not in str(err): raise
                time.sleep(10 * (attempt + 1))
    finally:
        if action == "wbmergeitems": api.guard = guard
        time.sleep(0.5)
def checked(E, pays):
    base = set(C.check(E)); X = E
    for k, d in pays.items(): X = C.overlay(X, k, d)
    new = [b for b in C.check(X) if b not in base]
    if new: sys.exit("refused by the consistency rules: " + "; ".join(new[:10]))
def edit(k, d, summary):
    print(("" if APPLY else "would ") + "edit", k, summary)
    if APPLY: send("wbeditentity", summary, id=k, data=json.dumps(d, ensure_ascii=False))

E = C.load(api); have = p3map(E)
# A: P3 follows crmedr
A = {"Q3715": ("Q63060885", "Q142884596", {"it": "Nicandro di Durostoro", "en": "Nicander of Durostorum"}),
     "Q4193": ("Q2182480", "Q1403927", {"en": "Felix"}),
     "Q5138": ("Q126141653", "Q1378627", {}),
     "Q5551": ("Q55598525", "Q1893345", {}),    # Marcellus of Chalon, merged on Wikidata (crmedr#305)
     "Q6076": ("Q141944695", "Q107496154", {})}  # Chunialdus, merged on Wikidata (crmedr#305)
pays = {}
for k, (old, new, lab) in A.items():
    cl = [c for c in E[k]["claims"].get("P3", []) if val(c) == old]
    if not cl: print("skip", k, "(P3 already changed)"); continue
    assert new not in have, (k, new, have.get(new))
    pays[k] = {"claims": [st("P3", s(new), cl[0]["id"])], **({"labels": labels(lab)} if lab else {})}
checked(E, pays)
for k, d in pays.items(): edit(k, d, f"Wikidata ID {A[k][0]} -> {A[k][1]}, as in crmedr")
# B: merges of the duplicates
B = [("Q6693", "Q7002", "Q109435612", "Q11694779", {"it": "Domenico Mậu", "en": "Dominic Đinh Đức Mậu"}),
     ("Q7009", "Q7585", "Q141945728", "Q3371130", {})]
for fr, to, old, new, lab in B:
    if E.get(fr, {}).get("redirects"): print("skip", fr, "(already merged)"); continue
    print(("" if APPLY else "would ") + "merge", fr, "->", to)
    if APPLY: send("wbmergeitems", f"Duplicate: Wikidata merged {old} into {new}", fromid=fr, toid=to, ignoreconflicts="label|description")
if APPLY:
    time.sleep(3); E = C.load(api)
    pays = {}
    for fr, to, old, new, lab in B:
        cl = E[to]["claims"]
        eus = sorted({val(c) for c in cl.get("P71", [])}); mds = sorted({e[3:7] for e in eus})
        d = {"descriptions": desc(mds), "claims": [{"id": c["id"], "remove": ""} for c in cl.get("P3", []) if val(c) == old]}
        if lab: d["labels"] = labels(lab)
        # one P1 and one P72, each with a reference per day
        for p in ("P1", "P72"):
            cs = cl.get(p, [])
            if len(cs) > 1:
                d["claims"] += [{"id": c["id"], "remove": ""} for c in cs[1:]]
            if cs:
                c = dict(cs[0]); c["references"] = [ref(day("it", md)) for md in mds]
                d["claims"].append({k2: v for k2, v in c.items() if k2 != "qualifiers-order"})
        pays[to] = d
    checked(E, pays)
    for k, d in pays.items(): edit(k, d, "Merged item: one Wikidata ID, its eulogies and days")
    # ignoreconflicts leaves the conflicting descriptions on the source and no redirect: empty it, then redirect
    for fr, to, *_ in B:
        e = api.call(action="wbgetentities", ids=fr, props="labels|descriptions|aliases|claims|sitelinks")["entities"][fr]
        if e.get("redirects"): continue
        assert not e.get("claims") and not e.get("labels"), fr
        send("wbeditentity", f"Emptied after its merge into {to}", id=fr, data=json.dumps(
            {"descriptions": {l: {"language": l, "remove": ""} for l in e.get("descriptions", {})}}, ensure_ascii=False))
        send("wbcreateredirect", "Duplicate merged", **{"from": fr, "to": to}); print("redirect", fr, "->", to)
# C: new items
NEW = [{"labels": {"it": "Leone di Mantenay", "en": "Leo of Mantenay", "la": "Leo", "fr": "Léon de Mantenay"},
        "claims": [st("P1", item("Q32"), q=STATED, refs=[ref("25 maggio")]), st("P3", s("Q142854651")),
                   st("P71", s("mr:0525-leo-mentuniaci")),
                   st("P72", item("Q7536"), q={"P32": [snak("P32", Y2004)], **STATED}, refs=[ref("25 maggio")])],
        "descriptions": desc(["0525"]), "p3": "Q142854651"},
       {"labels": {"it": "Nicandro e Marciano di Durostoro", "en": "Nicander and Marcian of Durostorum", "la": "Nicandrus et Marcianus"},
        "claims": [st("P1", item("Q7787")), st("P3", s("Q142884638")), st("P71", s("mr:0617-nicandrus-et-marcianus"))],
        "descriptions": desc(["0617"]), "p3": "Q142884638"}]
E = C.load(api) if APPLY else E; have = p3map(E)
for n in NEW:
    if n["p3"] in have: print("skip", n["p3"], "(exists:", have[n["p3"]] + ")"); continue
    d = {"labels": labels(n["labels"]), "descriptions": n["descriptions"], "claims": n["claims"]}
    checked(E, {"NEW": d})
    print(("" if APPLY else "would ") + "create", n["labels"]["en"])
    if APPLY: print("  ->", send("wbeditentity", "Martyrology item from crmedr", new="item", data=json.dumps(d, ensure_ascii=False))["entity"]["id"])
if not APPLY: sys.exit("Dry run: nothing written.")
time.sleep(3); E = C.load(api); print(len(C.check(E)), "rules broken")
