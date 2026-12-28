#!/usr/bin/env python3
"""Items for the persons the Martyrology only mentions (doc14.md, revision 1, approved 2026-12-28).

crmedr (data/persons.json, role "mentioned"; data/person_items.json, status auto or reviewed) links each mentioned
person to a Wikidata item. Every such Wikidata item that is no Cathopedia item's P3 gets an item here:
- labels and descriptions in the seven languages, from Wikidata where it has them (CC0); an Italian label falls back
  to the English, then the Latin one (listed for review), an Italian description to «persona citata nel Martirologio
  Romano»;
- P1 Q32 «persona umana», P29 Q35 «affermato», referenced to the Martyrology (Q962) and the day of the first
  eulogy that mentions the person, as the commemorated persons are (create_martyrology_persons2.py);
- P3, the Wikidata item; no P72, since these persons have no canonical status.
Known items: the person is already on Cathopedia without a P3 (Judas Iscariot, Q182); that item gets the P3 instead.
The P76 IDs, with P77 and P82 Q7956, are then added by create_person_roles.py, which keeps every item's P76 in step
with crmedr by its P3.

Checks before any write: no Wikidata item may be a redirect; label and description together must be unique in each
language, on Cathopedia and in this batch; every name that matches an existing Cathopedia label or alias must be on
REVIEWED (a different person of the same name) or KNOWN, else the run stops; the whole plan, overlaid on the live
repository, must pass the rules, and only payloads that passed are sent. Resumable: an item whose Wikidata ID is
already some item's P3 is skipped. Creates are never retried after an answer is lost: the run then looks for the
item by its P3 among recent creations, and stops if it is not there. Dry run unless --apply; --verify reads back only:
each item, pending or a target of an earlier run (create_mentioned_cohort.json, tracked, written before
the first write; --verify stops without it), must carry exactly the planned labels,
descriptions, P1 and P3, at their planned rank. Labels and descriptions are compared with Wikidata as it is now: on
an item an earlier run created, a difference is reported for review (Wikidata may have changed since), not an error.

Usage: create_mentioned.py [--apply | --verify] [path/to/crmedr]"""
import collections, hashlib, json, sys, time, unicodedata, urllib.error, urllib.parse, urllib.request
from pathlib import Path
import check_rules as C
from create_foundation import Api

HERE = Path(__file__).resolve().parent
CRMEDR = Path(next((a for a in sys.argv[1:] if not a.startswith("--")), Path.home() / "development/CatholicOS_org/crmedr"))
sys.path.insert(0, str(CRMEDR / "scripts"))
from persons_text import person_key  # noqa: E402

L = ["it", "en", "la", "es", "fr", "de", "pt"]
KNOWN = {"Q81018": "Q182"}  # Wikidata item -> the Cathopedia item that already is this person, without a P3
# Wikidata items whose name matches a Cathopedia label or alias of a different person (checked 2026-12-28, doc14 § 2)
REVIEWED = set("""Q105105 Q106075464 Q137699169 Q1413 Q141980780 Q141980784 Q141980785 Q59562131 Q141980788 Q141980794
Q141980811 Q141980815 Q141980818 Q1423 Q1427 Q159369 Q162593 Q171724 Q172471 Q182070 Q18279107 Q183452 Q204843 Q212890
Q28480985 Q313065 Q31556 Q328804 Q347250 Q415483 Q41645 Q41852 Q43107 Q46750 Q46768 Q47036883 Q60199 Q63405917 Q671872
Q827676 Q95066394 Q184549""".split())
# the 20 Wikidata items created on 2026-12-28 for persons that had none (doc14 § 5, group A): new persons by construction;
# every Cathopedia item their names match has a P3 of its own (checked 2026-12-28)
REVIEWED |= set("""Q143237069 Q143237070 Q143237071 Q143237072 Q143237075 Q143237078 Q143237079 Q143237081 Q143237082
Q143237083 Q143237084 Q143237086 Q143237087 Q143237088 Q143237089 Q143237091 Q143237092 Q143237094 Q143237095 Q143237096""".split())
IT_LABEL = {  # Italian labels where Wikidata has none (biblical names in the CEI form)
    "Q135297": "Buzi", "Q390525": "Budoc", "Q540994": "Thiệu Trị", "Q704447": "Trịnh Sâm", "Q704455": "Trịnh Doanh",
    "Q1033974": "Nguyễn Quang Toản", "Q2466993": "Magno di Avignone", "Q2726638": "Kentigerna", "Q2885228": "Geltrude di Slesia",
    "Q2979581": "Cleopa", "Q3344859": "Nun", "Q4482458": "Felice di Rhuys", "Q4746955": "Amittai", "Q10565606": "Mizuno Morinobu",
    "Q11653868": "Hasegawa Gonroku", "Q16151379": "Etelvaldo dell'Anglia orientale", "Q18279107": "Ottato", "Q19788084": "Giudaele",
    "Q28480985": "Macario", "Q60449204": "Ugo III di Chalon-Arlay", "Q106075464": "Alfeo", "Q118770218": "Odila di Laon",
    "Q129167724": "Avito II di Clermont", "Q137699169": "Giona"}
# mentioned persons with no Wikidata item, notable for Cathopedia (doc14 § 8, approved 2026-12-28): an item of their own,
# with no P3 and its P76 written here; Italian names as the Italian edition prints them
F1895 = ("padre del beato {it}, martire armeno (1895)", "father of Blessed {en}, Armenian martyr (1895)", "pater beati {la}, martyris Armeni (1895)")
def _f(it, en, la): return dict(zip(("it", "en", "la"), (t.format(it=it, en=en, la=la) for t in F1895)))
LOCAL = {
    "mr:1003-ambrosius-franciscus-ferro-et-socii/franciscus-dias-iunior": (
        {"it": "Francesco Dias giovane", "en": "Francisco Dias the Younger", "la": "Franciscus Dias iunior"},
        {"it": "padre di una beata martire di Uruaçu (1645)", "en": "father of a blessed martyr of Uruaçu (1645)", "la": "pater beatae martyris de Uruaçu (1645)"}),
    "mr:1122-salvator-lilli-et-socii/balzi": ({"it": "Balži", "en": "Balži", "la": "Balži"}, _f("Giovanni", "John", "Ioannis")),
    "mr:1122-salvator-lilli-et-socii/xodianin": ({"it": "Xodianin", "en": "Xodianin", "la": "Xodianin"}, _f("K’adir", "K’adir", "K’adir")),
    "mr:1122-salvator-lilli-et-socii/k-urazi": ({"it": "K’urazi", "en": "K’uraži", "la": "K’uraži"}, _f("Cerun", "Cerun", "Cerun")),
    "mr:1122-salvator-lilli-et-socii/dimbalac": ({"it": "Dimbalac", "en": "Dimbalac", "la": "Dimbalac"}, _f("Vardavar", "Vardavar", "Vardavar")),
    "mr:1122-salvator-lilli-et-socii/ieremias": ({"it": "Geremia", "en": "Jeremiah", "la": "Ieremias"}, _f("Paolo", "Paul", "Pauli")),
}
REVIEWED.add("mr:1122-salvator-lilli-et-socii/ieremias")  # Geremia: the prophet and three martyrs of the name, other persons
DESC_IT = "persona citata nel Martirologio Romano"
MESI = "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split()
LOG = HERE / "create_mentioned.log"
COHORT = HERE / "create_mentioned_cohort.json"  # tracked: every Wikidata item / LOCAL person ID this script has planned for
APPLY, VERIFY = "--apply" in sys.argv, "--verify" in sys.argv

def item(q): return {"type": "wikibase-entityid", "value": {"entity-type": "item", "numeric-id": int(q[1:]), "id": q}}
def snak(p, dv): return {"snaktype": "value", "property": p, "datavalue": dv}
def p1(day): return {"mainsnak": snak("P1", item("Q32")), "type": "statement", "rank": "normal",
                     "qualifiers": {"P29": [snak("P29", item("Q35"))]}, "qualifiers-order": ["P29"],
                     "references": [{"snaks": {"P4": [snak("P4", item("Q962"))], "P28": [snak("P28", {"type": "string", "value": day})]},
                                     "snaks-order": ["P4", "P28"]}]}
def p76(i, where): return {"mainsnak": snak("P76", {"type": "string", "value": i}), "type": "statement", "rank": "normal",
                           "qualifiers": {"P77": [snak("P77", item({"text": "Q7942", "footnote": "Q7943"}[where]))], "P82": [snak("P82", item("Q7956"))]},
                           "qualifiers-order": ["P77", "P82"]}
def p3(w): return {"mainsnak": snak("P3", {"type": "string", "value": w}), "type": "statement", "rank": "normal"}
def norm(s): return unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower().strip()
def day(mrid): return f"{int(mrid[5:7])} {MESI[int(mrid[3:5]) - 1]}"  # mr:MMDD-...

# crmedr: the Wikidata item of every mentioned person, and the eulogies that mention it
persons = json.loads((CRMEDR / "data/persons.json").read_text(encoding="utf-8"))["editions"]["martyrologium_romanum_2004"]
items = json.loads((CRMEDR / "data/person_items.json").read_text(encoding="utf-8"))["persons"]
eulogies = collections.defaultdict(set); where_of = {}
for mrid, ps in persons.items():
    for p in ps:
        where_of[p["id"]] = "text" if p["where"] == "text" else "footnote"
        if p.get("role") != "mentioned": continue
        it = items.get(mrid, {}).get(person_key(p)) or {}
        if it.get("wikidata") and it.get("status") in ("auto", "reviewed"): eulogies[it["wikidata"]].add(mrid)

api = Api()
E = C.load(api)
def p3map(E): return {c["mainsnak"]["datavalue"]["value"]: k for k, e in E.items() for c in (e.get("claims") or {}).get("P3", [])
                      if "datavalue" in c["mainsnak"] and c.get("rank") != "deprecated"}
have = p3map(E)
want = sorted((w for w in eulogies if w not in have or w in KNOWN), key=lambda w: int(w[1:]))  # what may still need a write
# what the read-back checks: those, and every target of an earlier run, from the tracked cohort file, written before
# any write; so a resumed run, or --verify in a fresh checkout, still checks them all
# the file is tracked: a missing one is never an empty cohort, or an --apply would rewrite it without earlier targets
if not COHORT.exists(): sys.exit(f"STOPPED: {COHORT.name} is missing; restore it from Git (the read-back cannot know what to check)")
saved = json.loads(COHORT.read_text(encoding="utf-8"))
gone = [w for w in saved["wikidata"] if w not in eulogies]
if gone: sys.exit(f"STOPPED: crmedr no longer links a mentioned person to {gone[:10]}; reconcile the cohort file")
cohort = sorted(set(want) | set(saved["wikidata"]), key=lambda w: int(w[1:]))
if set(saved["local"]) - set(LOCAL): sys.exit(f"STOPPED: cohort persons no longer in LOCAL: {sorted(set(saved['local']) - set(LOCAL))}")

# Wikidata: labels and descriptions; no redirects
W = {}
for i in range(0, len(cohort), 50):
    u = "https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode({"action": "wbgetentities", "ids": "|".join(cohort[i:i + 50]),
        "props": "labels|descriptions|info", "languages": "|".join(L), "format": "json"})
    W.update(json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "wikibase-tools/1.0"}), timeout=60))["entities"])
    time.sleep(1)
red = [(w, W[w].get("redirects", {}).get("to")) for w in cohort if W[w].get("redirects") or "missing" in W[w]]
if red: sys.exit(f"STOPPED: redirected or deleted Wikidata items; fix them in crmedr first: {red}")

def texts(w):
    e = W[w]
    lab = {l: v["value"] for l, v in e.get("labels", {}).items() if l in L}
    des = {l: v["value"] for l, v in e.get("descriptions", {}).items() if l in L}
    fb = None
    if "it" not in lab and w in IT_LABEL: lab["it"] = IT_LABEL[w]
    if "it" not in lab: fb = next(l for l in ("en", "la") + tuple(L) if l in lab); lab["it"] = lab[fb]
    des.setdefault("it", DESC_IT)
    return lab, des, fb
def payload(w):
    lab, des, _ = texts(w)
    return {"labels": {l: {"language": l, "value": lab[l]} for l in L if l in lab},
            "descriptions": {l: {"language": l, "value": des[l]} for l in L if l in des},
            "claims": [p1(day(min(eulogies[w]))), p3(w)]}
def known_payload(w): return {"claims": [p3(w)]}
def local_payload(i):
    lab, des = LOCAL[i]
    return {"labels": {l: {"language": l, "value": v} for l, v in lab.items()}, "descriptions": {l: {"language": l, "value": v} for l, v in des.items()},
            "claims": [p1(day(i.split("/")[0])), p76(i, where_of[i])]}
for i in LOCAL:  # still a mentioned person crmedr links to no Wikidata item
    it = items.get(i.split("/")[0], {}).get(next(person_key(p) for p in persons[i.split("/")[0]] if p["id"] == i)) or {}
    if it.get("wikidata"): sys.exit(f"STOPPED: crmedr now links {i} to {it['wikidata']}; give it a P3 instead")
p76map = {c["mainsnak"]["datavalue"]["value"]: k for k, e in E.items() for c in (e.get("claims") or {}).get("P76", [])
          if "datavalue" in c["mainsnak"] and c.get("rank") != "deprecated"}
local = [i for i in LOCAL if i not in p76map]

new = [w for w in want if w not in KNOWN and w not in have]
fix = [w for w in want if w in KNOWN and w not in have]
print(f"mentioned persons' Wikidata items: {len(eulogies)}; on Cathopedia already: {len(eulogies) - len(new) - len(fix)};"
      f" to create: {len(new)} + {len(local)} with no Wikidata item; existing items to give their P3: {fix and [(w, KNOWN[w]) for w in fix] or 'none'}")
print("Italian label taken from another language (review):", [(w, texts(w)[2], texts(w)[0]["it"]) for w in new if texts(w)[2]])

# labels and aliases on Cathopedia (labels|descriptions|aliases are not in C.load): uniqueness and name collisions
T = {}
ids = [k for k in E if k[0] == "Q"]
for i in range(0, len(ids), 50): T.update(api.call(action="wbgetentities", ids="|".join(ids[i:i + 50]), props="labels|descriptions|aliases")["entities"])
names = collections.defaultdict(set); pairs = set()
for k, e in T.items():
    for l, v in e.get("labels", {}).items():
        names[norm(v["value"])].add(k)
        if l in e.get("descriptions", {}): pairs.add((l, v["value"], e["descriptions"][l]["value"]))
    for al in e.get("aliases", {}).values():
        for a in al: names[norm(a["value"])].add(k)
clash, coll, seen = [], [], set()
for w in new:
    lab, des, _ = texts(w)
    for l in L:
        if l in lab and l in des:
            if (l, lab[l], des[l]) in pairs or (l, lab[l], des[l]) in seen: clash.append((w, l, lab[l], des[l]))
            seen.add((l, lab[l], des[l]))
    hit = sorted({k for l in ("it", "en", "la") if l in lab for k in names.get(norm(lab[l]), ())})
    if hit and w not in REVIEWED: coll.append((w, lab["it"], hit))
for i in local:
    lab, des = LOCAL[i]
    for l in lab:
        if (l, lab[l], des[l]) in pairs or (l, lab[l], des[l]) in seen: clash.append((i, l, lab[l], des[l]))
        seen.add((l, lab[l], des[l]))
    hit = sorted({k for l in lab for k in names.get(norm(lab[l]), ())})
    if hit and i not in REVIEWED: coll.append((i, lab["it"], hit))
if clash: sys.exit(f"STOPPED: label and description not unique: {clash[:10]}")
if coll: sys.exit(f"STOPPED: names matching Cathopedia items, not reviewed: {coll[:10]}")
print(f"labels and descriptions: unique; name collisions: {len([w for w in new if w in REVIEWED])}, all reviewed as different persons")

# the whole plan against the rules
base = set(C.check(E)); X = E
for i, w in enumerate(new): X = C.overlay(X, f"NEW{i}", payload(w))
for w in fix: X = C.overlay(X, KNOWN[w], known_payload(w))
for i, x in enumerate(local): X = C.overlay(X, f"LOCAL{i}", local_payload(x))
bad = [b for b in C.check(X) if b not in base]
if bad: sys.exit("refused by the consistency rules: " + "; ".join(bad[:10]))
print("rules: everything passes")
if not APPLY and not VERIFY: sys.exit("Dry run: nothing written.")

def log(line):
    with open(LOG, "a", encoding="utf-8") as f: f.write(time.strftime("%Y-%m-%dT%H:%M:%S ") + line + "\n")
if APPLY:  # the cohort is on disk before the first write
    COHORT.write_text(json.dumps({"$comment": "create_mentioned.py: the targets its read-back checks (doc14)", "wikidata": cohort,
                                  "local": sorted(set(saved["local"]) | set(LOCAL))}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    ok = {hashlib.sha256(json.dumps(payload(w), ensure_ascii=False).encode()).hexdigest() for w in new}
    ok |= {hashlib.sha256(json.dumps(local_payload(i), ensure_ascii=False).encode()).hexdigest() for i in local}
    guard = api.guard  # payloads that passed above go out unchecked again; anything else is checked live
    api.guard = lambda k: None if k.get("action") == "wbeditentity" and k.get("new") == "item" and hashlib.sha256(k["data"].encode()).hexdigest() in ok else guard(k)
    tok = api.login()
    def recent():
        r = api.call(action="query", list="recentchanges", rcnamespace=120, rctype="new", rclimit=20, rcprop="title")["query"]["recentchanges"]
        qs = [x["title"].split(":")[-1] for x in r]
        if not qs: return {}
        F_ = api.call(action="wbgetentities", ids="|".join(qs), props="claims")["entities"]
        return {**p3map(F_), **{c["mainsnak"]["datavalue"]["value"]: k for k, e in F_.items() for c in (e.get("claims") or {}).get("P76", []) if "datavalue" in c["mainsnak"]}}
    for w in fix:
        e = api.call(action="wbgetentities", ids=KNOWN[w], props="info|claims")["entities"][KNOWN[w]]
        if any(c["mainsnak"].get("datavalue", {}).get("value") == w for c in e.get("claims", {}).get("P3", [])): continue
        log(f"editing {KNOWN[w]} P3 {w}")
        api.call(True, action="wbeditentity", id=KNOWN[w], baserevid=e["lastrevid"], data=json.dumps(known_payload(w), ensure_ascii=False),
                 token=tok, bot=1, summary=f"Wikidata: {w} (doc14)", **{"assert": "bot"})
        log(f"edited {KNOWN[w]}"); print("edited", KNOWN[w], w)
    jobs = [(w, payload(w)) for w in new] + [(i, local_payload(i)) for i in local]
    for n, (w, pl) in enumerate(jobs, 1):
        data = json.dumps(pl, ensure_ascii=False)
        log(f"creating {w}")
        for attempt in range(30):
            try:
                got = api.call(True, action="wbeditentity", new="item", data=data, token=tok, bot=1,
                               summary="Person mentioned in the Martyrology (doc14)", **{"assert": "bot"})["entity"]["id"]; break
            except SystemExit as e:  # refused before any item was made: safe to send again
                if "no-automatic-entity-id" not in str(e) and "ratelimited" not in str(e): raise
                time.sleep(70)
            except (urllib.error.URLError, TimeoutError, ConnectionError, OSError):
                time.sleep(30); got = recent().get(w)  # the answer was lost: never sent again
                if got: break
                sys.exit(f"STOPPED at {w}: the answer was lost and no new item has its P3; look before rerunning")
        else: sys.exit(f"STOPPED at {w}")
        log(f"created {got} {w}"); print(f"{n}/{len(jobs)} created {got} {w}"); time.sleep(0.75)

# read back: every planned item, exactly as planned
time.sleep(3); E = C.load(api); have = p3map(E); wrong, drift = [], []
qs = [have.get(w) for w in cohort]
if None in qs: wrong.append(("missing", [w for w in cohort if w not in have]))
F = {}
qs = [q for q in qs if q]
for i in range(0, len(qs), 50): F.update(api.call(action="wbgetentities", ids="|".join(qs[i:i + 50]), props="labels|descriptions|claims")["entities"])
def dv(d): v = d["value"]; return v["id"] if isinstance(v, dict) and "id" in v else v
def shape(c): return json.dumps([c.get("rank", "normal"), dv(c["mainsnak"]["datavalue"]), sorted((p, [dv(x["datavalue"]) for x in v]) for p, v in c.get("qualifiers", {}).items()),
                                 sorted(json.dumps(sorted((p, [dv(x["datavalue"]) for x in v]) for p, v in r["snaks"].items())) for r in c.get("references", []))])
for w in cohort:
    q = have.get(w); e = F.get(q)
    if not e: continue
    if w in KNOWN:
        if [shape(c) for c in e["claims"].get("P3", []) if c.get("rank") != "deprecated"] != [shape(p3(w))]: wrong.append(("P3", q))
        continue
    pl = payload(w)
    # texts come from Wikidata as it is now: a difference on an item an earlier run created may be a later Wikidata edit
    # (reported, for review); on an item this run created it is an error
    for kind in ("labels", "descriptions"):
        if {l: v["value"] for l, v in e.get(kind, {}).items()} != {l: v["value"] for l, v in pl[kind].items()}:
            (wrong if w in new else drift).append((kind, q, w))
    for p in ("P1", "P3"):
        if sorted(shape(c) for c in e["claims"].get(p, [])) != sorted(shape(c) for c in pl["claims"] if c["mainsnak"]["property"] == p): wrong.append((p, q))
p76map = {c["mainsnak"]["datavalue"]["value"]: k for k, e in E.items() for c in (e.get("claims") or {}).get("P76", [])
          if "datavalue" in c["mainsnak"] and c.get("rank") != "deprecated"}
lq = [p76map[i] for i in LOCAL if i in p76map]
wrong += [("missing", i) for i in LOCAL if i not in p76map]
if lq: F.update(api.call(action="wbgetentities", ids="|".join(lq), props="labels|descriptions|claims")["entities"])
for i in LOCAL:
    e = F.get(p76map.get(i))
    if not e: continue
    pl = local_payload(i); q = p76map[i]
    if {l: v["value"] for l, v in e.get("labels", {}).items()} != LOCAL[i][0]: wrong.append(("labels", q))
    if {l: v["value"] for l, v in e.get("descriptions", {}).items()} != LOCAL[i][1]: wrong.append(("descriptions", q))
    if "P3" in e["claims"]: wrong.append(("P3", q))
    for p in ("P1", "P76"):
        if sorted(shape(c) for c in e["claims"].get(p, [])) != sorted(shape(c) for c in pl["claims"] if c["mainsnak"]["property"] == p): wrong.append((p, q))
print(f"read back: {len(cohort)} planned, {len(LOCAL)} with no Wikidata item;", "all correct" if not wrong else f"WRONG {wrong[:20]}")
b = C.check(E); print(len(E), "entities;", len(b), "rules broken"); [print("BROKEN", x) for x in b]
if drift: print("differs from Wikidata now (a later Wikidata edit? review):", drift)
if wrong or b: sys.exit(1)
