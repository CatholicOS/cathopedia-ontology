#!/usr/bin/env python3
"""Religious and secular names (approved 2026-12-26): two monolingualtext properties, P78 «nome religioso» (the name
taken at religious profession, without the surname; Wikidata P1635) and P79 «nome secolare» (the name before
profession, with the surname when the source prints one; Wikidata P1477), and the source item for the Italian values:
the CEI Italian edition of the Roman Martyrology (P1 Q1103 approved translation, P40 edition of Q961, P70 translation
of Q962, the 2004 Latin edition).
Each is created if absent; a property is found by its ID and Italian label, the item by its Italian label and
description. Dry run unless --apply. The values are written by create_names.py, after review."""
import json, sys, time, hashlib
import check_rules as C
from create_foundation import Api

L = ["it", "en", "la", "es", "fr", "de", "pt"]
PROPS = {
    "P78": {"labels": {"it": "nome religioso", "en": "religious name", "la": "nomen religiosum", "es": "nombre religioso",
                       "fr": "nom de religion", "de": "Ordensname", "pt": "nome religioso"},
            "descriptions": {
                "it": "nome assunto con la professione religiosa, senza il cognome, nella lingua della fonte",
                "en": "name taken at religious profession, without the surname, in the language of the source",
                "la": "nomen in professione religiosa assumptum, sine cognomine, lingua fontis",
                "es": "nombre tomado en la profesión religiosa, sin el apellido, en la lengua de la fuente",
                "fr": "nom pris à la profession religieuse, sans le nom de famille, dans la langue de la source",
                "de": "bei der Ordensprofess angenommener Name, ohne Familiennamen, in der Sprache der Quelle",
                "pt": "nome tomado na profissão religiosa, sem o apelido, na língua da fonte"}},
    "P79": {"labels": {"it": "nome secolare", "en": "secular name", "la": "nomen saeculare", "es": "nombre secular",
                       "fr": "nom séculier", "de": "bürgerlicher Name", "pt": "nome secular"},
            "descriptions": {
                "it": "nome della persona prima della professione religiosa (al secolo), con il cognome se la fonte lo riporta, nella lingua della fonte",
                "en": "the person's name before religious profession, with the surname when the source gives it, in the language of the source",
                "la": "nomen personae ante professionem religiosam, cum cognomine si fons id praebet, lingua fontis",
                "es": "nombre de la persona antes de la profesión religiosa, con el apellido si la fuente lo da, en la lengua de la fuente",
                "fr": "nom de la personne avant la profession religieuse, avec le nom de famille si la source le donne, dans la langue de la source",
                "de": "Name der Person vor der Ordensprofess, mit Familiennamen, wenn die Quelle ihn nennt, in der Sprache der Quelle",
                "pt": "nome da pessoa antes da profissão religiosa, com o apelido se a fonte o indica, na língua da fonte"}},
}
CEI = {"labels": {"it": "Martirologio Romano (edizione italiana CEI)", "en": "Roman Martyrology (Italian CEI edition)",
                  "la": "Martyrologium Romanum (editio Italica CEI)", "es": "Martirologio Romano (edición italiana de la CEI)",
                  "fr": "Martyrologe romain (édition italienne de la CEI)", "de": "Römisches Martyrologium (italienische Ausgabe der CEI)",
                  "pt": "Martirológio Romano (edição italiana da CEI)"},
       "descriptions": {
           "it": "traduzione italiana del Martirologio Romano del 2004, edita dalla Conferenza Episcopale Italiana con la Libreria Editrice Vaticana (ISBN 978-88-209-7925-6)",
           "en": "Italian translation of the 2004 Roman Martyrology, issued by the Italian Episcopal Conference with the Libreria Editrice Vaticana (ISBN 978-88-209-7925-6)",
           "la": "translatio Italica Martyrologii Romani anni 2004, a Conferentia Episcopali Italiae cum Libreria Editrice Vaticana edita (ISBN 978-88-209-7925-6)",
           "es": "traducción italiana del Martirologio Romano de 2004, editada por la Conferencia Episcopal Italiana con la Libreria Editrice Vaticana (ISBN 978-88-209-7925-6)",
           "fr": "traduction italienne du Martyrologe romain de 2004, éditée par la Conférence épiscopale italienne avec la Libreria Editrice Vaticana (ISBN 978-88-209-7925-6)",
           "de": "italienische Übersetzung des Römischen Martyrologiums von 2004, herausgegeben von der Italienischen Bischofskonferenz mit der Libreria Editrice Vaticana (ISBN 978-88-209-7925-6)",
           "pt": "tradução italiana do Martirológio Romano de 2004, editada pela Conferência Episcopal Italiana com a Libreria Editrice Vaticana (ISBN 978-88-209-7925-6)"}}

def item_snak(p, q): return {"snaktype": "value", "property": p, "datavalue": {"type": "wikibase-entityid", "value": {"entity-type": "item", "numeric-id": int(q[1:]), "id": q}}}
def ist(p, q): return {"mainsnak": item_snak(p, q), "type": "statement", "rank": "normal"}
def multi(d): return {l: {"language": l, "value": d[l]} for l in L}
prop_payload = {p: {"labels": multi(v["labels"]), "descriptions": multi(v["descriptions"]), "datatype": "monolingualtext"} for p, v in PROPS.items()}
cei_payload = {"labels": multi(CEI["labels"]), "descriptions": multi(CEI["descriptions"]), "claims": [ist("P1", "Q1103"), ist("P40", "Q961"), ist("P70", "Q962")]}

api = Api()
E = C.load(api)
def it_label(eid):
    e = api.call(action="wbgetentities", ids=eid, props="labels")["entities"].get(eid, {})
    return None if "missing" in e else e.get("labels", {}).get("it", {}).get("value")
for p, v in PROPS.items():
    if p in E and it_label(p) != v["labels"]["it"]:
        sys.exit(f"STOPPED: {p} exists as {it_label(p)!r}")
make = [p for p in PROPS if p not in E]
nxt = 1 + max(int(k[1:]) for k in E if k[0] == "P")
if make and nxt != int(make[0][1:]):
    sys.exit(f"STOPPED: the next property ID is P{nxt}, not {make[0]}")
lab, desc = CEI["labels"]["it"], CEI["descriptions"]["it"]
hits = [r["id"] for r in api.call(action="wbsearchentities", search=lab, language="it", type="item", limit=50)["search"]
        if r.get("label") == lab and r.get("description") == desc]
cei_q = hits[0] if hits else None
print("properties to create:", make or "none", "; CEI edition item:", cei_q or "to create")
X = C.overlay(E, "NEW", cei_payload) if not cei_q else E
new = [b for b in C.check(X) if b not in set(C.check(E))]
if new: sys.exit("refused by the consistency rules: " + "; ".join(new))
print("rules: everything passes")
if "--apply" not in sys.argv: sys.exit("Dry run: nothing written.")

ok = set(); guard = api.guard
api.guard = lambda k: None if k.get("action") == "wbeditentity" and hashlib.sha256(k["data"].encode()).hexdigest() in ok else guard(k)
tok = api.login()
def send(**k):
    ok.add(hashlib.sha256(k["data"].encode()).hexdigest())
    for attempt in range(6):
        try: return api.call(True, token=tok, bot=1, **{"assert": "bot"}, **k)
        except (SystemExit, OSError) as err:
            if attempt == 5 or not any(s in str(err) for s in ("failed-save", "timed out", "Connection", "unreachable", "502", "503", "504")): raise
            time.sleep(10 * (attempt + 1))
for p in make:
    got = send(action="wbeditentity", new="property", data=json.dumps(prop_payload[p], ensure_ascii=False),
               summary=f"{PROPS[p]['labels']['en']}: religious and secular names of the Martyrology's persons")["entity"]["id"]
    print("created", got)
    if got != p: sys.exit(f"STOPPED: expected {p}, got {got}")
    time.sleep(2)
if not cei_q:
    cei_q = send(action="wbeditentity", new="item", data=json.dumps(cei_payload, ensure_ascii=False),
                 summary="Source of the Italian names: the CEI edition of the Roman Martyrology")["entity"]["id"]
    print("created", cei_q, lab)
time.sleep(3)
F = api.call(action="wbgetentities", ids="|".join(list(PROPS) + [cei_q]), props="labels|datatype|claims")["entities"]
bad = [p for p in PROPS if F[p].get("datatype") != "monolingualtext" or F[p]["labels"]["it"]["value"] != PROPS[p]["labels"]["it"]]
c = F[cei_q]["claims"]
if [x["mainsnak"]["datavalue"]["value"]["id"] for x in c.get("P70", [])] != ["Q962"]: bad.append(cei_q)
print("read back:", "all correct" if not bad else f"WRONG {bad}", "; CEI edition item:", cei_q)
