#!/usr/bin/env python3
"""Two label fixes (approved 2026-12-28).

Q1717, Cosmas Takeya: the label stays «Takeya», the form of the 2004 typical edition and of Wikidata. The Italian CEI
edition prints «Cosma Takeja» in the footnote of the 6 February eulogy, the older Italian spelling of the Japanese "y";
it is recorded as an «altro nome» (P80) citing the CEI edition (Q7944), and as an Italian alias for search.

Q7707, the Carmelite martyrs of Compiègne: canonized on 18 December 2024, so «Beate» and «Beatae» are out of date. The
Italian label becomes «Carmelitane di Compiègne», with no status, like the French one; the Latin label follows the eulogy
of the typical edition («Teresiae a Sancto Augustino ... Lidoine et quindecim sociarum»), in the nominative and with
the feminine «sociae». The former labels, and «Sante Carmelitane di Compiègne», are kept as aliases.

Dry run unless --apply. Every write passes the consistency rules (Api.guard)."""
import json, sys
from create_foundation import Api

MR = "mr:0206-paulus-miki-et-socii"
def item(q): return {"entity-type": "item", "numeric-id": int(q[1:]), "id": q}
def alias(lang, v): return {"language": lang, "value": v, "add": ""}

EDITS = {
    "Q1717": ({"it": "Cosma Takeya"}, {}, {
        "claims": [{"mainsnak": {"snaktype": "value", "property": "P80",
                                 "datavalue": {"value": {"text": "Cosma Takeja", "language": "it"}, "type": "monolingualtext"}},
                    "type": "statement", "rank": "normal",
                    "references": [{"snaks": {"P4": [{"snaktype": "value", "property": "P4", "datavalue": {"value": item("Q7944"), "type": "wikibase-entityid"}}],
                                              "P28": [{"snaktype": "value", "property": "P28", "datavalue": {"value": MR, "type": "string"}}]},
                                    "snaks-order": ["P4", "P28"]}]}],
        "aliases": {"it": [alias("it", "Cosma Takeja")]}},
        "Name: «Cosma Takeja», the CEI edition's form (6 February, footnote), as other name and alias"),
    "Q7707": ({"it": "Beate Carmelitane di Compiègne", "la": "Beatae Maria Magdalena Claudina Lidoine et socii"}, {}, {
        "labels": {"it": {"language": "it", "value": "Carmelitane di Compiègne"},
                   "la": {"language": "la", "value": "Teresia a Sancto Augustino Lidoine et sociae"}},
        "aliases": {"it": [alias("it", "Beate Carmelitane di Compiègne"), alias("it", "Sante Carmelitane di Compiègne")],
                    "la": [alias("la", "Beatae Maria Magdalena Claudina Lidoine et socii")]}},
        "Labels: canonized on 18 December 2024; former labels kept as aliases"),
}

apply = "--apply" in sys.argv
api = Api()
tok = api.login() if apply else None
# Every item is checked before the first write, so a failed check never leaves a partial update behind.
base = {}
for q, (expect, _, data, summary) in EDITS.items():
    e = api.call(action="wbgetentities", ids=q, props="info|labels|aliases|claims")["entities"][q]
    got = {l: e["labels"].get(l, {}).get("value") for l in expect}
    if got != expect:
        raise SystemExit(f"{q}: labels are {got}, expected {expect}; nothing written")
    if q == "Q1717" and e.get("claims", {}).get("P80"):
        raise SystemExit("Q1717 already has P80; nothing written")
    base[q] = e["lastrevid"]
    print(q, "->", json.dumps(data, ensure_ascii=False)[:300])
done = []
for q, (expect, _, data, summary) in EDITS.items():
    if not apply:
        break
    try:
        api.call(True, token=tok, bot=1, **{"assert": "bot"}, action="wbeditentity", id=q, baserevid=base[q],
                 data=json.dumps(data, ensure_ascii=False), summary=summary)
    except (SystemExit, Exception) as x:
        raise SystemExit(f"{q}: {x}; already written: {done or 'nothing'}")
    done.append(q)
if apply:
    for q in EDITS:
        v = api.call(action="wbgetentities", ids=q, props="labels|aliases|claims")["entities"][q]
        print(q, {l: x["value"] for l, x in v["labels"].items() if l in ("it", "la")},
              {l: [a["value"] for a in x] for l, x in v.get("aliases", {}).items()},
              [c["mainsnak"]["datavalue"]["value"] for c in v["claims"].get("P80", [])])
