#!/usr/bin/env python3
"""The role of a person in a eulogy (approved 2026-12-26): a new qualifier of P76, «ruolo nell'elogio», with two
value items, «persona commemorata» (the eulogy commemorates the person) and «persona menzionata» (it names the
person without commemorating them, as Germanicus's eulogy names Polycarp, his teacher, commemorated in his own
eulogy). The role is crmedr's (data/persons.json `role`; a curator's decision moves a person between
persons_curated.json and persons_mentioned.json). Every P76 gets exactly one role (rules.json).
This script then keeps P76 in step with crmedr, on every item:
- commemorated persons: one P76 per eulogy in the item's P71, as create_person_ids.py did (which this replaces);
- mentioned persons: one P76 per eulogy that names the item's P3 (data/person_items.json), with P77 as for the
  commemorated (text or footnote);
- each P76 statement carries P77 and the role crmedr gives its ID; a wrong role is corrected;
- a P71 value is removed where crmedr only mentions the item's person in that eulogy: enter_p71.py's sources
  (persons_commemorated.json, eulogy_items.json) no longer give it.
A P76 value crmedr no longer gives is reported, never removed. The property and the two items are created first,
if absent (found by their Italian labels and descriptions). Dry run unless --apply. Resumable. Each item is read
again just before its edit and planned afresh: if that plan differs from the checked one, the script stops; the edit
carries the revision read (baserevid), so a change made in between makes it fail instead of being overwritten. The rules are
checked once, on everything overlaid on the live repository; only payloads that passed are sent.

Usage: create_person_roles.py [--apply] [path/to/crmedr]"""
import collections, hashlib, json, sys, time
from pathlib import Path
import check_rules as C
from create_foundation import Api

CRMEDR = Path(next((a for a in sys.argv[1:] if not a.startswith("--")), Path.home() / "development/CatholicOS_org/crmedr"))
sys.path.insert(0, str(CRMEDR / "scripts"))
from persons_text import person_key  # noqa: E402

ID_PID, WHERE_PID, ROLE_PID = "P76", "P77", "P82"
WHERE_Q = {"text": "Q7942", "footnote": "Q7943"}
L = ["it", "en", "la", "es", "fr", "de", "pt"]
ROLE_PROP = {
    "labels": {"it": "ruolo nell'elogio", "en": "role in the eulogy", "la": "munus in elogio", "es": "papel en el elogio",
               "fr": "rôle dans l'éloge", "de": "Rolle im Elogium", "pt": "papel no elogio"},
    "descriptions": {
        "it": "se l'elogio del Martirologio Romano commemora la persona o soltanto la menziona",
        "en": "whether the Roman Martyrology eulogy commemorates the person or only mentions them",
        "la": "utrum elogium Martyrologii Romani personam commemoret an tantum memoret",
        "es": "si el elogio del Martirologio romano conmemora a la persona o solo la menciona",
        "fr": "si l'éloge du Martyrologe romain commémore la personne ou la mentionne seulement",
        "de": "ob das Elogium des Römischen Martyrologiums die Person kommemoriert oder nur erwähnt",
        "pt": "se o elogio do Martirológio Romano comemora a pessoa ou apenas a menciona"}}
ROLES = {
    "commemorated": {"placeholder": "Q7955",
        "labels": {"it": "persona commemorata", "en": "commemorated person", "la": "persona commemorata",
                   "es": "persona conmemorada", "fr": "personne commémorée", "de": "kommemorierte Person", "pt": "pessoa comemorada"},
        "descriptions": {
            "it": "ruolo di una persona in un elogio del Martirologio Romano: l'elogio la commemora",
            "en": "role of a person in a Roman Martyrology eulogy: the eulogy commemorates them",
            "la": "munus personae in elogio Martyrologii Romani: elogium eam commemorat",
            "es": "papel de una persona en un elogio del Martirologio romano: el elogio la conmemora",
            "fr": "rôle d'une personne dans un éloge du Martyrologe romain : l'éloge la commémore",
            "de": "Rolle einer Person in einem Elogium des Römischen Martyrologiums: das Elogium kommemoriert sie",
            "pt": "papel de uma pessoa num elogio do Martirológio Romano: o elogio comemora-a"}},
    "mentioned": {"placeholder": "Q7956",
        "labels": {"it": "persona menzionata", "en": "mentioned person", "la": "persona memorata",
                   "es": "persona mencionada", "fr": "personne mentionnée", "de": "erwähnte Person", "pt": "pessoa mencionada"},
        "descriptions": {
            "it": "ruolo di una persona in un elogio del Martirologio Romano: l'elogio la nomina senza commemorarla",
            "en": "role of a person in a Roman Martyrology eulogy: the eulogy names them without commemorating them",
            "la": "munus personae in elogio Martyrologii Romani: elogium eam nominat nec commemorat",
            "es": "papel de una persona en un elogio del Martirologio romano: el elogio la nombra sin conmemorarla",
            "fr": "rôle d'une personne dans un éloge du Martyrologe romain : l'éloge la nomme sans la commémorer",
            "de": "Rolle einer Person in einem Elogium des Römischen Martyrologiums: das Elogium nennt sie, ohne sie zu kommemorieren",
            "pt": "papel de uma pessoa num elogio do Martirológio Romano: o elogio nomeia-a sem a comemorar"}}}

def lv(d): return {l: {"language": l, "value": d[l]} for l in L}
def item_dv(q): return {"type": "wikibase-entityid", "value": {"entity-type": "item", "numeric-id": int(q[1:]), "id": q}}
def item_snak(p, q): return {"snaktype": "value", "property": p, "datavalue": item_dv(q)}
def vals(e, p): return [c["mainsnak"]["datavalue"]["value"] for c in (e.get("claims") or {}).get(p, [])
                        if "datavalue" in c["mainsnak"] and c.get("rank") != "deprecated"]
def qual_ids(st, p): return [x.get("datavalue", {}).get("value", {}).get("id") for x in st.get("qualifiers", {}).get(p, [])]
def with_role(st, role_q):
    """The statement with exactly one role qualifier; every other qualifier kept as it is."""
    q = {k: v for k, v in (st.get("qualifiers") or {}).items() if k != ROLE_PID}
    q[ROLE_PID] = [item_snak(ROLE_PID, role_q)]
    order = [k for k in st.get("qualifiers-order", list(q)) if k != ROLE_PID and k in q] + [ROLE_PID]
    return {**{k: v for k, v in st.items() if k not in ("qualifiers", "qualifiers-order")}, "qualifiers": q, "qualifiers-order": order}
def new_id_st(i, where_q, role_q):
    return {"mainsnak": {"snaktype": "value", "property": ID_PID, "datavalue": {"type": "string", "value": i}}, "type": "statement",
            "rank": "normal", "qualifiers": {WHERE_PID: [item_snak(WHERE_PID, where_q)], ROLE_PID: [item_snak(ROLE_PID, role_q)]},
            "qualifiers-order": [WHERE_PID, ROLE_PID]}

# crmedr
persons = json.loads((CRMEDR / "data/persons.json").read_text(encoding="utf-8"))["editions"]["martyrologium_romanum_2004"]
items = json.loads((CRMEDR / "data/person_items.json").read_text(encoding="utf-8"))["persons"]
eulogy_items = json.loads((CRMEDR / "data/eulogy_items.json").read_text(encoding="utf-8"))
role_of, where_of = {}, {}
commemorated = collections.defaultdict(set)   # (eulogy, Wikidata item) -> commemorated person IDs
mentioned = collections.defaultdict(set)      # Wikidata item -> mentioned person IDs
for mrid, ps in persons.items():
    for p in ps:
        role_of[p["id"]] = p.get("role", "commemorated")
        where_of[p["id"]] = "text" if p["where"] == "text" else "footnote"
        it = items.get(mrid, {}).get(person_key(p)) or {}
        q = it.get("wikidata") if it.get("status") in ("auto", "reviewed") else None
        if q:
            (commemorated[(mrid, q)] if role_of[p["id"]] == "commemorated" else mentioned[q]).add(p["id"])
p71_wanted = collections.defaultdict(set)  # Wikidata item -> eulogies, exactly as enter_p71.py gives P71
for q, eus in json.loads((CRMEDR / "data/persons_commemorated.json").read_text(encoding="utf-8"))["items"].items():
    p71_wanted[q].update(eus)
for eu, v in eulogy_items["items"].items():
    if v.get("wikidata") and v.get("status") in ("auto", "reviewed"): p71_wanted[v["wikidata"]].add(eu)

api = Api()
E = C.load(api)
def find_item(labels, desc):
    hits = [r["id"] for r in api.call(action="wbsearchentities", search=labels["it"], language="it", type="item", limit=50)["search"]
            if r.get("label") == labels["it"] and r.get("description") == desc["it"]]
    if len(hits) > 1: sys.exit(f"STOPPED: {labels['it']!r} is on several items {hits}")
    return hits[0] if hits else None
def exists(eid): return "missing" not in api.call(action="wbgetentities", ids=eid, props="info")["entities"].get(eid, {"missing": ""})
def it_label(eid):
    e = api.call(action="wbgetentities", ids=eid, props="labels")["entities"].get(eid, {})
    return None if "missing" in e else e.get("labels", {}).get("it", {}).get("value")
if ROLE_PID in E or it_label(ROLE_PID):
    if it_label(ROLE_PID) != ROLE_PROP["labels"]["it"]: sys.exit(f"STOPPED: {ROLE_PID} exists as {it_label(ROLE_PID)!r}")
    make_prop = False
else:
    make_prop = True
role_q = {k: find_item(v["labels"], v["descriptions"]) for k, v in ROLES.items()}
for k, v in role_q.items():  # the placeholders are the IDs rules.json names: they must be free, or be these items
    if v and v != ROLES[k]["placeholder"]: sys.exit(f"STOPPED: {k} is {v}, but rules.json names {ROLES[k]['placeholder']}; reconcile them first")
    if not v and exists(ROLES[k]["placeholder"]): sys.exit(f"STOPPED: {ROLES[k]['placeholder']} is taken; update rules.json")
print(f"{ROLE_PID}: {'to create' if make_prop else 'exists'}; value items:", {k: v or "to create" for k, v in role_q.items()})
tmp_q = {k: v or ROLES[k]["placeholder"] for k, v in role_q.items()}

def plan_item(qid, e, rq, report, stale, removed, unlinked=None):
    """The wbeditentity claims that bring one item in step with crmedr (None: nothing to do)."""
    p3 = vals(e, "P3"); p71 = vals(e, "P71")
    want = {}
    for mrid in p71:
        ids = {i for q in p3 for i in commemorated.get((mrid, q), ())}
        if len(ids) == 1: want.update({i: "commemorated" for i in ids})
        elif len(ids) > 1: report["ambiguous commemoration (left alone)"] += 1
    for q in p3:
        for i in mentioned.get(q, ()): want[i] = "mentioned"
    claims = []
    have = {}
    for st in e.get("claims", {}).get(ID_PID, []):
        i = st["mainsnak"].get("datavalue", {}).get("value"); have[i] = st
        role = want.get(i) or (role_of.get(i) if i in role_of else None)
        if i not in want: stale.append((qid, i)); report["stale P76 (reported)"] += 1
        if role is None: continue
        if role == "commemorated" and unlinked is not None and not any(i.startswith(m + "/") for m in p71):
            unlinked.append((qid, i))  # commemorated, but its eulogy is not in P71: enter_p71.py restores it
        if qual_ids(st, ROLE_PID) != [rq[role]]:
            claims.append(with_role(st, rq[role])); report[f"role set: {role}"] += 1
    for i, role in sorted(want.items()):
        if i not in have:
            claims.append(new_id_st(i, WHERE_Q[where_of[i]], rq[role])); report[f"new P76: {role}"] += 1
    for st in e.get("claims", {}).get("P71", []):
        mrid = st["mainsnak"].get("datavalue", {}).get("value")
        if not isinstance(mrid, str) or st.get("rank") == "deprecated": continue  # somevalue / novalue / deprecated: left alone
        only_mentioned = any(i.startswith(mrid + "/") for q in p3 for i in mentioned.get(q, ()))
        if only_mentioned and not any(mrid in p71_wanted.get(q, ()) for q in p3):
            claims.append({"id": st["id"], "remove": ""}); removed.append((qid, mrid)); report["P71 removed"] += 1
    return {"claims": claims} if claims else None
def plan(rq):
    """Per item, the wbeditentity claims that bring it in step with crmedr."""
    out, report, stale, removed, unlinked = {}, collections.Counter(), [], [], []
    for qid, e in E.items():
        if qid[0] == "Q" and (d := plan_item(qid, e, rq, report, stale, removed, unlinked)): out[qid] = d
    return out, report, stale, removed, unlinked

payloads, report, stale, removed, unlinked = plan(tmp_q)
print(f"items to edit: {len(payloads)}; {dict(report)}")
for q, m in removed: print("  P71 removed:", q, E[q].get("labels", {}).get("it", {}).get("value"), m)
for q, i in stale[:20]: print("  stale:", q, i)
for q, i in unlinked[:20]: print("  COMMEMORATED WITHOUT P71 (run enter_p71.py):", q, i)
dup = [i for i, c in collections.Counter(c["mainsnak"]["datavalue"]["value"] for d in payloads.values() for c in d["claims"]
                                         if "mainsnak" in c and "id" not in c).items() if c > 1]
if dup: sys.exit(f"STOPPED: person IDs that would go on two items: {dup[:10]}")
def owners(E):
    o = collections.defaultdict(set)
    for q, e in E.items():
        for i in vals(e, ID_PID): o[i].add(q)
    return o
def added(payloads): return {(q, c["mainsnak"]["datavalue"]["value"]) for q, d in payloads.items() for c in d["claims"] if "mainsnak" in c and "id" not in c}
taken = [(q, i, sorted(owners(E)[i])) for q, i in sorted(added(payloads)) if owners(E)[i] - {q}]
if taken: sys.exit(f"STOPPED: person IDs already on another item; reconcile them first: {taken[:10]}")
base = set(C.check(E)); X = E
if make_prop: X = C.overlay(X, ROLE_PID, {"claims": []})
for k, v in role_q.items():
    if not v: X = C.overlay(X, tmp_q[k], {"claims": []})
for q, d in payloads.items(): X = C.overlay(X, q, d)
new = [b for b in C.check(X) if b not in base]
if new: sys.exit("refused by the consistency rules: " + "; ".join(new[:10]))
still = [b for b in C.check(X) if f" {ROLE_PID}" in b]
if still: sys.exit(f"STOPPED: role rule still broken after the plan: {still[:5]}")
print(f"rules: everything passes, every {ID_PID} with exactly one role ({len(E)} entities)")
if "--apply" not in sys.argv:
    print("Dry run: nothing written."); sys.exit(0)

ok = set()
guard = api.guard
api.guard = lambda k: None if k.get("action") == "wbeditentity" and hashlib.sha256(k["data"].encode()).hexdigest() in ok else guard(k)
tok = api.login()
def send(**k):
    ok.add(hashlib.sha256(k["data"].encode()).hexdigest())
    for attempt in range(6):
        try:
            return api.call(True, token=tok, bot=1, **{"assert": "bot"}, **k)
        except (SystemExit, OSError) as err:
            if attempt == 5 or not any(s in str(err) for s in ("failed-save", "timed out", "Connection", "unreachable", "502", "503", "504")):
                raise
            time.sleep(10 * (attempt + 1))
log = open("create_person_roles.log", "a", encoding="utf-8")
if make_prop:
    got = send(action="wbeditentity", new="property", data=json.dumps({"labels": lv(ROLE_PROP["labels"]), "descriptions": lv(ROLE_PROP["descriptions"]),
               "datatype": "wikibase-item"}, ensure_ascii=False), summary="Role of a person in a Roman Martyrology eulogy")["entity"]["id"]
    print("created", got); log.write(f"created {got}\n")
    if got != ROLE_PID: sys.exit(f"STOPPED: expected {ROLE_PID}, got {got}")
    time.sleep(2)
for k, v in ROLES.items():
    if not role_q[k]:
        role_q[k] = send(action="wbeditentity", new="item", data=json.dumps({"labels": lv(v["labels"]), "descriptions": lv(v["descriptions"])},
                         ensure_ascii=False), summary=f"Value of {ROLE_PID} «ruolo nell'elogio»")["entity"]["id"]
        print("created", role_q[k], v["labels"]["it"]); log.write(f"created {role_q[k]} {k}\n"); time.sleep(1)
if role_q != {k: v["placeholder"] for k, v in ROLES.items()}:
    sys.exit(f"STOPPED before any statement: the value items are {role_q}; rules.json names Q7955 and Q7956")
payloads, *_ = plan(role_q)
new_ids = added(payloads)
for n, (q, d) in enumerate(payloads.items(), 1):  # each item read again just before its edit; the edit is bound to that revision
    fresh = api.call(action="wbgetentities", ids=q, props="info|claims")["entities"][q]
    if plan_item(q, fresh, role_q, collections.Counter(), [], []) != d:
        sys.exit(f"STOPPED at {q}: it changed since it was read; run again ({n - 1} of {len(payloads)} done)")
    send(action="wbeditentity", id=q, baserevid=fresh["lastrevid"], data=json.dumps(d, ensure_ascii=False),
         summary="Roman Martyrology: role of the person in the eulogy (crmedr)")
    log.write(f"{q} {len(d['claims'])}\n"); log.flush()
    if n % 500 == 0: print(n, "of", len(payloads), flush=True)
    time.sleep(0.3)
time.sleep(3)
E = C.load(api); b = C.check(E)
left, _, stale_now, _, unlinked = plan(role_q)
print(f"read back: {len(left)} items still to edit"); [print("  LEFT", q, d) for q, d in list(left.items())[:10]]
obsolete = sorted(new_ids & set(stale_now)); [print("  ADDED, NO LONGER WANTED", q, i) for q, i in obsolete]
[print("  COMMEMORATED WITHOUT P71 (run enter_p71.py)", q, i) for q, i in unlinked[:10]]
shared = {i: sorted(o) for i, o in owners(E).items() if len(o) > 1}; [print("  ON SEVERAL ITEMS", i, o) for i, o in list(shared.items())[:10]]
print(len(E), "entities;", len(b), "rules broken"); [print("BROKEN", x) for x in b[:20]]
if left or b or obsolete or shared or unlinked: sys.exit(1)
