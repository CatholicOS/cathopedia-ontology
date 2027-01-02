#!/usr/bin/env python3
"""The text as printed (approved 2027-01-01, issue #10): P84 «testo come stampato», a monolingualtext qualifier of P76,
the form in which an edition of the Roman Martyrology prints the person, letter for letter and in its grammatical case:
la for the 2004 Latin edition, it for the CEI Italian edition («Petri de Alcántara (Lauréntii) Villanueva Larráyoz»,
«Pietro de Alcántara (Lorenzo) Villanueva Larráyoz»). Like Wikidata's P1932 (object named as).
Created if absent; found by its ID and Italian label. Dry run unless --apply. The values are written by enter_printed.py."""
import json, sys
import check_rules as C
from create_foundation import Api

L = ["it", "en", "la", "es", "fr", "de", "pt"]
P = "P84"
LABELS = {"it": "testo come stampato", "en": "text as printed", "la": "textus ut impressus", "es": "texto tal como se imprime",
          "fr": "texte tel qu'imprimé", "de": "Text wie gedruckt", "pt": "texto tal como impresso"}
DESCRIPTIONS = {
    "it": "qualificatore: la forma in cui l'edizione stampa la persona, lettera per lettera e nel suo caso grammaticale (la: l'edizione latina del 2004; it: l'edizione italiana CEI)",
    "en": "qualifier: the form in which the edition prints the person, letter for letter and in its grammatical case (la: the 2004 Latin edition; it: the Italian CEI edition)",
    "la": "qualificator: forma qua editio personam imprimit, ad litteram et suo casu (la: editio Latina anni 2004; it: editio Italica CEI)",
    "es": "calificador: la forma en que la edición imprime a la persona, letra por letra y en su caso gramatical (la: la edición latina de 2004; it: la edición italiana de la CEI)",
    "fr": "qualificatif : la forme sous laquelle l'édition imprime la personne, lettre pour lettre et dans son cas grammatical (la : l'édition latine de 2004 ; it : l'édition italienne de la CEI)",
    "de": "Qualifikator: die Form, in der die Ausgabe die Person druckt, buchstabengetreu und in ihrem grammatischen Fall (la: die lateinische Ausgabe von 2004; it: die italienische Ausgabe der CEI)",
    "pt": "qualificador: a forma em que a edição imprime a pessoa, letra por letra e no seu caso gramatical (la: a edição latina de 2004; it: a edição italiana da CEI)"}
multi = lambda d: {l: {"language": l, "value": d[l]} for l in L}
payload = {"labels": multi(LABELS), "descriptions": multi(DESCRIPTIONS), "datatype": "monolingualtext"}

api = Api()
E = C.load(api)
if P in E:
    lab = api.call(action="wbgetentities", ids=P, props="labels")["entities"][P].get("labels", {}).get("it", {}).get("value")
    sys.exit(f"{P} exists already" + ("" if lab == LABELS["it"] else f", as {lab!r}: STOPPED"))
nxt = 1 + max(int(k[1:]) for k in E if k[0] == "P")
if nxt != int(P[1:]):
    sys.exit(f"STOPPED: the next property ID is P{nxt}, not {P}")
print(f"to create: {P} «{LABELS['it']}» (monolingualtext)")
if "--apply" not in sys.argv: sys.exit("Dry run: nothing written.")
tok = api.login()
r = api.call(True, action="wbeditentity", new="property", data=json.dumps(payload, ensure_ascii=False), token=tok, bot=1,
             summary="P84 testo come stampato: the text as printed by an edition of the Roman Martyrology (issue #10)", **{"assert": "bot"})
got = r["entity"]["id"]
print("created", got)
if got != P: sys.exit(f"UNEXPECTED: created {got}, not {P}")
back = api.call(action="wbgetentities", ids=P, props="labels|descriptions|datatype")["entities"][P]
diff = [l for l in L if back["labels"][l]["value"] != LABELS[l] or back["descriptions"][l]["value"] != DESCRIPTIONS[l]]
print("read back:", back["datatype"], "differences:", diff or "none")
