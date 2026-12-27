#!/usr/bin/env python3
"""Creates the seven January companions that had no Wikidata item until 2026-12-26 (created there on the curator's
request, recorded in crmedr data/person_items.json): Melanippus of Nicaea, Blessed Victoire Gusteau, the three boys
martyred with Babylas, and John and Arcadius, sons of Xenophon and Maria; and Victor of Corinth (31 January), identified on
2026-12-27 with an existing Wikidata item. Each item has the shape of its companions'
items (create_martyrology_persons2.py, then the eulogy and status scripts): labels, the formulaic descriptions
(«Martirologio Romano, 18 gennaio»), P1 Q32 stated (ref Q962|day), P3, P71 (the eulogy) and P72 (the status in the
2004 Martyrology, P32 2004, stated, ref Q962|day; preferred, as the current status: see fix_status_rank.py). P76 is left to create_person_roles.py, which finds them by P3 and gives each its role.
Dry run unless --apply. Resumable: a person whose Wikidata ID is already some item's P3 is skipped. The rules are
checked once, on every new item overlaid on the live repository; only payloads that passed are sent.

Usage: create_companions.py [--apply]"""
import hashlib, json, sys, time
import check_rules as C
from create_foundation import Api

SAINT, BLESSED = "Q7536", "Q7535"  # «santo», «beato»
MONTHS = {"it": "gennaio", "en": "January", "la": "ianuarii", "es": "enero", "fr": "janvier", "de": "Januar", "pt": "janeiro"}
def descriptions(d):
    return {"it": f"Martirologio Romano, {d} gennaio", "en": f"Roman Martyrology, {d} January",
            "la": f"Martyrologium Romanum, die {d} ianuarii", "es": f"Martirologio romano, {d} de enero",
            "fr": f"Martyrologe romain, {d} janvier", "de": f"Römisches Martyrologium, {d}. Januar",
            "pt": f"Martirológio Romano, {d} de janeiro"}
# (Wikidata item, labels, day of January, eulogy ID, status in 2004)
PERSONS = [
    ("Q143123575", {"it": "Melanippo di Nicea", "en": "Melanippus of Nicaea", "la": "Melanippus"}, 18, "mr:0118-cosconius-et-socii", SAINT),
    ("Q143123596", {"it": "Vittoria Gusteau", "en": "Victoire Gusteau", "la": "Victoria Gusteau", "fr": "Victoire Gusteau"}, 18,
     "mr:0118-felicitas-pricet-et-socii", BLESSED),
    ("Q143123614", {"it": "Urbano di Antiochia", "en": "Urbanus of Antioch", "la": "Urbanus"}, 24, "mr:0124-babylas-antiochiae", SAINT),
    ("Q143123622", {"it": "Prilidano di Antiochia", "en": "Prilidanus of Antioch", "la": "Prilidanus"}, 24, "mr:0124-babylas-antiochiae", SAINT),
    ("Q143123630", {"it": "Epolono di Antiochia", "en": "Epolonus of Antioch", "la": "Epolonus"}, 24, "mr:0124-babylas-antiochiae", SAINT),
    ("Q143123638", {"it": "Giovanni", "en": "John", "la": "Ioannes"}, 26, "mr:0126-xenophon-et-maria", SAINT),
    ("Q143123647", {"it": "Arcadio", "en": "Arcadius", "la": "Arcadius"}, 26, "mr:0126-xenophon-et-maria", SAINT),
    # identified 2026-12-27 with an existing item (Orthodox feast 10 March Julian), as his companions Q1568-Q1573
    ("Q111345207", {"it": "Vittore di Corinto", "en": "Victor of Corinth", "la": "Victor"}, 31, "mr:0131-victorinus-et-socii", SAINT),
]

def item(q): return {"type": "wikibase-entityid", "value": {"entity-type": "item", "id": q}}
def string(s): return {"type": "string", "value": s}
def snak(p, dv): return {"snaktype": "value", "property": p, "datavalue": dv}
YEAR_2004 = {"type": "time", "value": {"time": "+2004-00-00T00:00:00Z", "timezone": 0, "before": 0, "after": 0, "precision": 9,
                                       "calendarmodel": "http://www.wikidata.org/entity/Q1985727"}}
def statement(p, dv, qualifiers=None, day=None, rank="normal"):
    s = {"mainsnak": snak(p, dv), "type": "statement", "rank": rank, "qualifiers": qualifiers or {}, "references": []}
    if qualifiers: s["qualifiers-order"] = list(qualifiers)
    if day: s["references"] = [{"snaks": {"P4": [snak("P4", item("Q962"))], "P28": [snak("P28", string(day))]}, "snaks-order": ["P4", "P28"]}]
    return s
def payload(wd, labels, d, eulogy, status):
    day = f"{d} gennaio"; stated = {"P29": [snak("P29", item("Q35"))]}
    return {"labels": {l: {"language": l, "value": v} for l, v in labels.items()},
            "descriptions": {l: {"language": l, "value": v} for l, v in descriptions(d).items()},
            "claims": [statement("P1", item("Q32"), stated, day), statement("P3", string(wd)), statement("P71", string(eulogy)),
                       statement("P72", item(status), {"P32": [snak("P32", YEAR_2004)], **stated}, day, "preferred")]}

def p3map(E): return {c["mainsnak"]["datavalue"]["value"]: k for k, e in E.items() for c in e.get("claims", {}).get("P3", []) if "datavalue" in c["mainsnak"]}
api = Api(); E = C.load(api); have = p3map(E)
todo = [p for p in PERSONS if p[0] not in have]
print(f"{len(PERSONS) - len(todo)} already created, {len(todo)} to create")
base = set(C.check(E)); print(f"rules: {len(base)} already broken in the repository"); X = E
for i, p in enumerate(todo): X = C.overlay(X, f"NEW{i}", payload(*p))
new = [b for b in C.check(X) if b not in base]
if new: sys.exit("refused by the consistency rules: " + "; ".join(new[:10]))
print("rules: the new items break no new rule")
for p in todo: print("  ", p[0], p[1]["it"], "|", descriptions(p[2])["it"], "| P71", p[3], "| P72", p[4])
if "--apply" not in sys.argv:
    print("Dry run: nothing written."); sys.exit(0)
ok = {hashlib.sha256(json.dumps(payload(*p), ensure_ascii=False).encode()).hexdigest() for p in todo}
guard = api.guard
api.guard = lambda k: None if k.get("action") == "wbeditentity" and k.get("new") == "item" and hashlib.sha256(k["data"].encode()).hexdigest() in ok else guard(k)
tok = api.login()
for p in todo:
    got = api.call(True, action="wbeditentity", new="item", data=json.dumps(payload(*p), ensure_ascii=False), token=tok, bot=1,
                   summary="Martyrology persons (Martyrologium Romanum 2004): companions identified on Wikidata", **{"assert": "bot"})["entity"]["id"]
    print("created", got, p[0], p[1]["it"]); time.sleep(1)
time.sleep(3); E = C.load(api); have = p3map(E)
missing = [p[0] for p in PERSONS if p[0] not in have]
print("missing:", missing or "none")
b = C.check(E); print(len(E), "entities;", len(b), "rules broken"); [print("BROKEN", x) for x in b]
if missing or b: sys.exit(1)
