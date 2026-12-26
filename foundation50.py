#!/usr/bin/env python3
"""foundation50 (2026-12-21): classes «arcangelo» (P2 Q353 angelo, P3 Q178342) and «gruppo di martiri» (P2 Q7596
gruppo di santi). Merges the duplicates foundation49 and the person batch made of items that had no P3 (the archangels
Q640-Q642, the Holy Innocents Q706, Lorenzo Ruiz and companions Q967); moves the archangels and the martyr groups into
the new classes (martyrs: the 2004 Latin text calls them martyrs, or describes their death, see MARTYRS); Sixtus II
(Q887) and Denis (Q968) and companions get the class and their eulogy. rules.json: «arcangelo» closed to Q640-Q642.
Phases reload the live repository; rules checked before each write. Dry run unless --apply."""
import json, sys, time, hashlib
import check_rules as C
from create_foundation import Api, HERE
APPLY = "--apply" in sys.argv; api = Api(); TOK = None
def item(q): return {"type": "wikibase-entityid", "value": {"entity-type": "item", "id": q}}
def st(p, dv, id=None): return {**({"id": id} if id else {}), "mainsnak": {"snaktype": "value", "property": p, "datavalue": dv}, "type": "statement", "rank": "normal"}
def s(v): return {"type": "string", "value": v}
def val(c): v = (c["mainsnak"].get("datavalue") or {}).get("value"); return v.get("id") if isinstance(v, dict) else v
def p3map(E): return {val(c): k for k, x in E.items() for c in (x.get("claims") or {}).get("P3", [])}
L7 = ("it", "en", "la", "es", "fr", "de", "pt")
CLASSES = {
 "arcangelo": {"p2": "Q353", "p3": "Q178342",
   "labels": dict(zip(L7, ("arcangelo", "archangel", "archangelus", "arcángel", "archange", "Erzengel", "arcanjo"))),
   "descriptions": dict(zip(L7, ("angelo che la Scrittura chiama per nome e a cui affida le missioni più alte: la Chiesa ne nomina tre, Michele, Gabriele e Raffaele",
     "angel whom Scripture names and entrusts with the highest missions: the Church names three, Michael, Gabriel and Raphael",
     "angelus quem Scriptura nomine appellat et cui summa munera committit: Ecclesia tres nominat, Michaelem, Gabrielem et Raphaelem",
     "ángel al que la Escritura llama por su nombre y confía las misiones más altas: la Iglesia nombra tres, Miguel, Gabriel y Rafael",
     "ange que l’Écriture appelle par son nom et à qui elle confie les plus hautes missions : l’Église en nomme trois, Michel, Gabriel et Raphaël",
     "Engel, den die Schrift beim Namen nennt und mit den höchsten Sendungen betraut: die Kirche nennt drei, Michael, Gabriel und Raphael",
     "anjo que a Escritura chama pelo nome e a quem confia as missões mais altas: a Igreja nomeia três, Miguel, Gabriel e Rafael")))},
 "gruppo di martiri": {"p2": "Q7596", "p3": None,
   "labels": dict(zip(L7, ("gruppo di martiri", "group of martyrs", "coetus martyrum", "grupo de mártires", "groupe de martyrs", "Märtyrergruppe", "grupo de mártires"))),
   "descriptions": dict(zip(L7, ("martiri commemorati e celebrati insieme, perché morti per la fede nello stesso luogo o nella stessa persecuzione",
     "martyrs commemorated and celebrated together, having died for the faith in the same place or the same persecution",
     "martyres qui una commemorantur et celebrantur, quia eodem loco vel eadem persecutione pro fide occubuerunt",
     "mártires conmemorados y celebrados juntos, por haber muerto por la fe en el mismo lugar o en la misma persecución",
     "martyrs commémorés et célébrés ensemble, morts pour la foi au même lieu ou dans la même persécution",
     "Märtyrer, die gemeinsam kommemoriert und gefeiert werden, weil sie am selben Ort oder in derselben Verfolgung für den Glauben starben",
     "mártires comemorados e celebrados juntos, por terem morrido pela fé no mesmo lugar ou na mesma perseguição")))}}
# foundation49 groups the 2004 text calls martyrs; the text of these does not use the word but describes their death
DIED = {"Q2061048", "Q110728452", "Q20002779", "Q2366673", "Q85977994", "Q18918005", "Q60594638", "Q3295958", "Q97256911"}
MARTYRS = {q for q, m in json.load(open(HERE + "/foundation50_martyr_text.json")).items() if m == "M"} | DIED
MERGES = [("Q45581", "Q640"), ("Q81989", "Q641"), ("Q56951", "Q642"), ("Q154005", "Q706"), ("Q669138", "Q967")]
OLD_GROUPS = {"Q887": "mr:0807-xystus-ii-et-socii", "Q968": "mr:1009-dionysius-et-socii"}
def send(action, summary, **k):
    global TOK
    data = k.get("data"); h = hashlib.sha256((data or json.dumps(k, sort_keys=True)).encode()).hexdigest()
    guard = api.guard; api.guard = lambda kw: None if hashlib.sha256((kw.get("data") or json.dumps({x: kw.get(x) for x in k}, sort_keys=True)).encode()).hexdigest() == h else guard(kw)
    TOK = TOK or api.login()
    for attempt in range(40):
        try: r = api.call(True, token=TOK, bot=1, **{"assert": "bot"}, action=action, summary=summary, **k); break
        except (SystemExit, OSError) as err:
            if "no-automatic-entity-id" in str(err) and attempt < 39: time.sleep(90); continue
            if attempt >= 5 or "failed-save" not in str(err): api.guard = guard; raise
            time.sleep(10 * (attempt + 1))
    api.guard = guard; time.sleep(0.5); return r
def checked(E, pays):
    base = set(C.check(E)); X = E
    for k, d in pays.items(): X = C.overlay(X, k, d)
    new = [b for b in C.check(X) if b not in base]
    if new: sys.exit("refused by the consistency rules: " + "; ".join(new[:10]))
# A: classes
E = C.load(api); have = p3map(E)
labels = {}
for k in [k for k in E if k.startswith("Q")]: pass
cls = {}
for name, c in CLASSES.items():
    found = have.get(c["p3"]) if c["p3"] else None
    if not found:
        r = api.call(action="wbsearchentities", search=c["labels"]["it"], language="it", limit=5)["search"]
        found = next((x["id"] for x in r if x.get("label") == c["labels"]["it"]), None)
    if found: cls[name] = found; continue
    d = {"labels": {l: {"language": l, "value": v} for l, v in c["labels"].items()}, "descriptions": {l: {"language": l, "value": v} for l, v in c["descriptions"].items()},
         "claims": [st("P2", item(c["p2"]))] + ([st("P3", s(c["p3"]))] if c["p3"] else [])}
    checked(E, {"NEW": d})
    if not APPLY: print("would create", name); cls[name] = "NEW_" + name; continue
    cls[name] = send("wbeditentity", f"Class «{name}» (foundation50)", new="item", data=json.dumps(d, ensure_ascii=False))["entity"]["id"]
print("classes", cls)
# B: merges
for p3, to in MERGES:
    fr = have.get(p3)
    if not fr or fr == to: continue
    print("merge", fr, "->", to, f"(P3 {p3})")
    if APPLY: send("wbmergeitems", "Duplicate of an item that had no Wikidata ID (foundation50)", fromid=fr, toid=to, ignoreconflicts="label|description")
if not APPLY: sys.exit("Dry run: nothing written.")
time.sleep(3); E = C.load(api); have = p3map(E)
# C: classes of the members; rule
R = json.load(open(HERE + "/rules.json"))
if not any(c["class"] == cls["arcangelo"] for c in R["closed_classes"]):
    R["closed_classes"].append({"class": cls["arcangelo"], "name": "archangel", "members": ["Q640", "Q641", "Q642"], "size": 3, "complete": True})
    json.dump(R, open(HERE + "/rules.json", "w"), ensure_ascii=False, indent=1); C.R.update(R)
pays = {}
def reclass(k, old, new):
    cl = [c for c in E[k]["claims"].get("P1", []) if val(c) == old]
    if not cl: return
    pays[k] = {"claims": [st("P1", item(new), cl[0]["id"])] + [{"id": c["id"], "remove": ""} for c in cl[1:]]}
for k in ("Q640", "Q641", "Q642"): reclass(k, "Q353", cls["arcangelo"])
for q in MARTYRS:
    if q in have: reclass(have[q], "Q7596", cls["gruppo di martiri"])
for k, eu in OLD_GROUPS.items():
    if not E[k]["claims"].get("P1"):
        pays[k] = {"claims": [st("P1", item(cls["gruppo di martiri"]))] + ([] if eu in [val(c) for c in E[k]["claims"].get("P71", [])] else [st("P71", s(eu))])}
checked(E, pays); print(f"rules pass; {len(pays)} items to reclass")
for k, d in pays.items(): send("wbeditentity", "Class of the item (foundation50)", id=k, data=json.dumps(d, ensure_ascii=False))
time.sleep(3); E = C.load(api)
print(len(C.check(E)), "rules broken;", {n: sum(cls[n] in [val(c) for c in x.get("claims", {}).get("P1", [])] for x in E.values()) for n in cls}, "members")
