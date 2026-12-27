#!/usr/bin/env python3
"""The Roman Martyrology person ID (approved 2026-12-25): a new external-id property, P76 «ID della persona nel
Martirologio Romano», with the formatter URL https://romanmartyrology.com/e/$1 (P74, as on P71); then, on every item
with P71 (the eulogy ID), one P76 statement per eulogy: the crmedr person ID (data/persons.json `id`,
`<eulogy ID>/<name folded>[-n]`) of the person of that eulogy whose Wikidata item (crmedr data/person_items.json) is
the item's P3 (also an archangel, or a Marian title or feast that crmedr names as the eulogy's person). A P71 of a human (P1 Q32) that matches no person, or more than one, is reported, never guessed.
Each P76 statement has the qualifier P77 «citato in» (named in, approved 2026-12-25): the item «testo dell'elogio»
when the eulogy's text prints the name, «nota dell'elogio» when only its footnote does (persons.json `where`).
P77 and the two items are created first, if absent (found by their Italian label and description).
Dry run unless --apply. Resumable: a P76 value already on an item is not sent again; one crmedr no longer gives
the item (a person renamed or renumbered) is reported as stale, never removed. The rules are checked once,
on everything overlaid on the live repository; only payloads that passed are sent.

Usage: create_person_ids.py [--apply] [path/to/crmedr]

Replaced on 2026-12-27 by create_person_roles.py, which also writes the role qualifier (P82) that every P76 now needs, and
the P76 of mentioned persons. Kept for the record of how P76, P77 and their values were made."""
import collections, hashlib, json, sys, time
sys.exit("Replaced by create_person_roles.py: every P76 now needs its role (P82).")
from pathlib import Path
import check_rules as C
from create_foundation import Api

CRMEDR = Path(next((a for a in sys.argv[1:] if not a.startswith("--")), Path.home() / "development/CatholicOS_org/crmedr"))
sys.path.insert(0, str(CRMEDR / "scripts"))
from persons_text import person_key  # noqa: E402

PID = "P76"
FORMATTER = "https://romanmartyrology.com/e/$1"
L = ["it", "en", "la", "es", "fr", "de", "pt"]
LABELS = {"it": "ID della persona nel Martirologio Romano", "en": "Roman Martyrology person ID",
          "la": "signum personae in Martyrologio Romano", "es": "ID de la persona en el Martirologio romano",
          "fr": "ID de la personne dans le Martyrologe romain", "de": "Personen-ID im Römischen Martyrologium",
          "pt": "ID da pessoa no Martirológio Romano"}
DESCRIPTIONS = {
    "it": "ID della persona commemorata o menzionata in un elogio del Martirologio Romano (edizione latina 2004): "
          "l'ID dell'elogio, «/» e il nome, con un numero se l'elogio ripete il nome",
    "en": "ID of the person commemorated or mentioned in a Roman Martyrology eulogy (2004 Latin edition): the eulogy's "
          "ID, \"/\" and the name, with a number when the eulogy repeats the name",
    "la": "signum personae in elogio Martyrologii Romani (editio Latina 2004) commemoratae vel memoratae: signum elogii, "
          "«/» et nomen, cum numero si nomen in elogio iteratur",
    "es": "ID de la persona conmemorada o mencionada en un elogio del Martirologio romano (edición latina de 2004): el "
          "ID del elogio, «/» y el nombre, con un número si el elogio repite el nombre",
    "fr": "ID de la personne commémorée ou mentionnée dans un éloge du Martyrologe romain (édition latine de 2004) : "
          "l'ID de l'éloge, « / » et le nom, avec un numéro si l'éloge répète le nom",
    "de": "ID der in einem Elogium des Römischen Martyrologiums (lateinische Ausgabe 2004) kommemorierten oder "
          "erwähnten Person: die ID des Elogiums, „/“ und der Name, mit einer Nummer, wenn das Elogium den Namen wiederholt",
    "pt": "ID da pessoa comemorada ou mencionada num elogio do Martirológio Romano (edição latina de 2004): o ID do "
          "elogio, «/» e o nome, com um número se o elogio repete o nome"}

WHERE_PID = "P77"
WHERE_LABELS = {"it": "citato in", "en": "named in", "la": "nominatus in", "es": "citado en", "fr": "cité dans",
                "de": "genannt in", "pt": "citado em"}
WHERE_DESCRIPTIONS = {
    "it": "dove il Martirologio Romano stampa il nome della persona: nel testo dell'elogio o nella sua nota",
    "en": "where the Roman Martyrology prints the person's name: in the eulogy's text or in its footnote",
    "la": "ubi Martyrologium Romanum nomen personae imprimit: in textu elogii vel in eius nota",
    "es": "dónde imprime el Martirologio romano el nombre de la persona: en el texto del elogio o en su nota",
    "fr": "où le Martyrologe romain imprime le nom de la personne : dans le texte de l'éloge ou dans sa note",
    "de": "wo das Römische Martyrologium den Namen der Person druckt: im Text des Elogiums oder in seiner Fußnote",
    "pt": "onde o Martirológio Romano imprime o nome da pessoa: no texto do elogio ou na sua nota"}
PLACES = {  # persons.json `where` -> the value item; placeholders until the items exist
    "text": {"placeholder": "Q90011",
             "labels": {"it": "testo dell'elogio", "en": "text of the eulogy", "la": "textus elogii",
                        "es": "texto del elogio", "fr": "texte de l'éloge", "de": "Text des Elogiums",
                        "pt": "texto do elogio"},
             "descriptions": {
                 "it": "il testo di un elogio del Martirologio Romano, distinto dalla nota che ne elenca i compagni",
                 "en": "the text of a Roman Martyrology eulogy, as distinct from the footnote that lists the companions",
                 "la": "textus elogii Martyrologii Romani, a nota distinctus quae socios enumerat",
                 "es": "el texto de un elogio del Martirologio romano, distinto de la nota que enumera a los compañeros",
                 "fr": "le texte d'un éloge du Martyrologe romain, distinct de la note qui en énumère les compagnons",
                 "de": "der Text eines Elogiums des Römischen Martyrologiums, im Unterschied zur Fußnote mit den Gefährten",
                 "pt": "o texto de um elogio do Martirológio Romano, distinto da nota que enumera os companheiros"}},
    "footnote": {"placeholder": "Q90012",
                 "labels": {"it": "nota dell'elogio", "en": "footnote of the eulogy", "la": "nota elogii",
                            "es": "nota del elogio", "fr": "note de l'éloge", "de": "Fußnote des Elogiums",
                            "pt": "nota do elogio"},
                 "descriptions": {
                     "it": "la nota a piè di pagina di un elogio del Martirologio Romano, che di solito elenca i compagni",
                     "en": "the footnote of a Roman Martyrology eulogy, which usually lists the companions",
                     "la": "nota ad calcem paginae elogii Martyrologii Romani, quae plerumque socios enumerat",
                     "es": "la nota a pie de página de un elogio del Martirologio romano, que suele enumerar a los compañeros",
                     "fr": "la note de bas de page d'un éloge du Martyrologe romain, qui en énumère d'ordinaire les compagnons",
                     "de": "die Fußnote eines Elogiums des Römischen Martyrologiums, die meist die Gefährten nennt",
                     "pt": "a nota de rodapé de um elogio do Martirológio Romano, que costuma enumerar os companheiros"}}}

def snak(p, v): return {"snaktype": "value", "property": p, "datavalue": {"type": "string", "value": v}}
def st(p, v): return {"mainsnak": snak(p, v), "type": "statement", "rank": "normal"}
def item_snak(p, q): return {"snaktype": "value", "property": p, "datavalue": {"type": "wikibase-entityid",
                             "value": {"entity-type": "item", "numeric-id": int(q[1:]), "id": q}}}
def id_st(i, place_q): return {**st(PID, i), "qualifiers": {WHERE_PID: [item_snak(WHERE_PID, place_q)]},
                               "qualifiers-order": [WHERE_PID]}
def vals(e, p): return [c["mainsnak"]["datavalue"]["value"] for c in (e.get("claims") or {}).get(p, []) if "datavalue" in c["mainsnak"]]

prop_payload = {"labels": {l: {"language": l, "value": LABELS[l]} for l in L},
                "descriptions": {l: {"language": l, "value": DESCRIPTIONS[l]} for l in L},
                "datatype": "external-id", "claims": [st("P74", FORMATTER)]}
where_payload = {"labels": {l: {"language": l, "value": WHERE_LABELS[l]} for l in L},
                 "descriptions": {l: {"language": l, "value": WHERE_DESCRIPTIONS[l]} for l in L},
                 "datatype": "wikibase-item"}
def place_payload(k): return {"labels": {l: {"language": l, "value": PLACES[k]["labels"][l]} for l in L},
                              "descriptions": {l: {"language": l, "value": PLACES[k]["descriptions"][l]} for l in L}}

# crmedr: (eulogy, Wikidata item) -> person IDs
persons = json.loads((CRMEDR / "data/persons.json").read_text(encoding="utf-8"))["editions"]["martyrologium_romanum_2004"]
items = json.loads((CRMEDR / "data/person_items.json").read_text(encoding="utf-8"))["persons"]
if not all("id" in p for ps in persons.values() for p in ps):
    sys.exit("STOPPED: this crmedr data/persons.json has no person IDs (crmedr PR #316)")
byq = collections.defaultdict(set)
where_of = {}  # person ID -> "text" or "footnote"
for mrid, ps in persons.items():
    for p in ps:
        where_of[p["id"]] = "text" if p["where"] == "text" else "footnote"
        q = (items.get(mrid, {}).get(person_key(p)) or {}).get("wikidata")
        if q:
            byq[(mrid, q)].add(p["id"])

api = Api()
E = C.load(api)  # claims only: labels are read here
def it_label(eid):
    e = api.call(action="wbgetentities", ids=eid, props="labels")["entities"].get(eid, {})
    return None if "missing" in e else e.get("labels", {}).get("it", {}).get("value")
for pid, want in ((PID, LABELS["it"]), (WHERE_PID, WHERE_LABELS["it"])):
    if pid in E and it_label(pid) != want:
        sys.exit(f"STOPPED: {pid} exists as {it_label(pid)!r}, not {want!r}")
make_prop, make_where = PID not in E, WHERE_PID not in E
def find_item(k):
    """The value item for `where` k, if it exists: Italian label and description both as ours."""
    lab, desc = PLACES[k]["labels"]["it"], PLACES[k]["descriptions"]["it"]
    hits = [r["id"] for r in api.call(action="wbsearchentities", search=lab, language="it", type="item", limit=50)["search"]
            if r.get("label") == lab and r.get("description") == desc]
    if len(hits) > 1:
        sys.exit(f"STOPPED: {lab!r} is on several items {hits}")
    return hits[0] if hits else None
place_q = {k: find_item(k) for k in PLACES}
print("value items:", {k: v or "to create" for k, v in place_q.items()})
tmp_q = {k: v or PLACES[k]["placeholder"] for k, v in place_q.items()}
todo, report = {}, collections.Counter()
problems, stale = [], []
for qid, e in sorted(E.items(), key=lambda kv: (kv[0][0], int(kv[0][1:]))):
    if qid[0] != "Q" or not vals(e, "P71"):
        continue
    have = set(vals(e, PID))
    want = set()
    for mrid in vals(e, "P71"):
        ids = sorted({i for q in vals(e, "P3") for i in byq.get((mrid, q), ())})
        if not ids and not any(v.get("id") == "Q32" for v in vals(e, "P1")):
            report["no person (a feast, a celebration, a group)"] += 1  # crmedr names no person by this item
            continue
        if len(ids) != 1:
            report["unmatched" if not ids else "ambiguous"] += 1
            problems.append((qid, mrid, vals(e, "P3"), ids))
            continue
        report["matched"] += 1
        want.add(ids[0])
        if ids[0] in have:
            report["already there"] += 1
        else:
            todo.setdefault(qid, []).append(ids[0])
    for i in sorted(have - want):  # crmedr renamed or renumbered the person: reported, never removed here
        stale.append((qid, i))
dup = [i for i, c in collections.Counter(i for v in todo.values() for i in v).items() if c > 1]
if dup:
    sys.exit(f"STOPPED: person IDs that would go on two items: {dup[:10]}")
print(f"{PID}: {'to create' if make_prop else 'exists'}; P71 statements: {dict(report)}; "
      f"items to write: {len(todo)}, values: {sum(map(len, todo.values()))}")
json.dump(problems, open("person_ids_unmatched.json", "w"), ensure_ascii=False, indent=0)
for p in problems[:30]:
    print("  not matched:", *p)
for q, i in stale:
    print(f"  stale: {q} has {PID} {i!r}, which crmedr no longer gives it (renamed or renumbered?)")
for q in list(todo)[:5]:
    print("  e.g.", q, E[q].get("labels", {}).get("it", {}).get("value"), todo[q])

base = set(C.check(E)); X = C.overlay(E, PID, {"claims": prop_payload["claims"]}) if make_prop else E
if make_where:
    X = C.overlay(X, WHERE_PID, {"claims": []})
for k, v in place_q.items():
    if not v:
        X = C.overlay(X, tmp_q[k], {"claims": []})
def payloads_for(qs): return {q: {"claims": [id_st(i, qs[where_of[i]]) for i in v]} for q, v in todo.items()}
payloads = payloads_for(tmp_q)
print("named in:", dict(collections.Counter(where_of[i] for v in todo.values() for i in v)))
for q, d in payloads.items():
    X = C.overlay(X, q, d)
new = [b for b in C.check(X) if b not in base]
if new:
    sys.exit("refused by the consistency rules: " + "; ".join(new[:10]))
print(f"rules: everything passes ({len(E)} entities now)")
if "--apply" not in sys.argv:
    sys.exit("Dry run: nothing written.")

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
log = open("create_person_ids.log", "a", encoding="utf-8")
if make_prop:
    got = send(action="wbeditentity", new="property", data=json.dumps(prop_payload, ensure_ascii=False),
               summary="Roman Martyrology person ID (crmedr), with its formatter URL")["entity"]["id"]
    print("created", got); log.write(f"created {got}\n")
    if got != PID:
        sys.exit(f"STOPPED: expected {PID}, got {got}")
    time.sleep(2)
if make_where:
    got = send(action="wbeditentity", new="property", data=json.dumps(where_payload, ensure_ascii=False),
               summary="Where the Roman Martyrology prints a person's name: the eulogy's text or its footnote")["entity"]["id"]
    print("created", got); log.write(f"created {got}\n")
    if got != WHERE_PID:
        sys.exit(f"STOPPED: expected {WHERE_PID}, got {got}")
    time.sleep(2)
for k in PLACES:
    if not place_q[k]:
        place_q[k] = send(action="wbeditentity", new="item", data=json.dumps(place_payload(k), ensure_ascii=False),
                          summary="Value of P77 «citato in»")["entity"]["id"]
        print("created", place_q[k], PLACES[k]["labels"]["it"]); log.write(f"created {place_q[k]} {k}\n")
        time.sleep(1)
payloads = payloads_for(place_q)  # the real item IDs now
for n, (q, d) in enumerate(payloads.items(), 1):
    send(action="wbeditentity", id=q, data=json.dumps(d, ensure_ascii=False),
         summary="Roman Martyrology person ID, from crmedr data/persons.json")
    log.write(f"{q} {' '.join(todo[q])}\n"); log.flush()
    if n % 250 == 0:
        print(n, "of", len(payloads), flush=True)
    time.sleep(0.4)

# read back
time.sleep(3)
bad = []
for i in range(0, len(todo), 50):
    got = api.call(action="wbgetentities", ids="|".join(list(todo)[i:i + 50]), props="claims")["entities"]
    for q, e in got.items():
        v = vals(e, PID)
        if not set(todo[q]) <= set(v) or len(v) != len(set(v)):
            bad.append((q, todo[q], v))
        for c in e.get("claims", {}).get(PID, []):
            i = c["mainsnak"]["datavalue"]["value"]
            if i in todo[q]:
                qual = [x["datavalue"]["value"]["id"] for x in c.get("qualifiers", {}).get(WHERE_PID, [])]
                if qual != [place_q[where_of[i]]]:
                    bad.append((q, i, "P77", qual))
f = api.call(action="wbgetentities", ids=PID, props="labels|claims|datatype")["entities"][PID]
if f.get("datatype") != "external-id" or vals(f, "P74") != [FORMATTER]:
    bad.append((PID, f.get("datatype"), vals(f, "P74")))
w = api.call(action="wbgetentities", ids=WHERE_PID, props="labels|datatype")["entities"][WHERE_PID]
if w.get("datatype") != "wikibase-item" or w.get("labels", {}).get("it", {}).get("value") != WHERE_LABELS["it"]:
    bad.append((WHERE_PID, w.get("datatype")))
print(f"read back: {len(todo)} items, {len(bad)} wrong"); [print("  WRONG", *b) for b in bad[:20]]
E2 = C.load(api); b2 = C.check(E2); print(len(E2), "entities;", len(b2), "rules broken")
