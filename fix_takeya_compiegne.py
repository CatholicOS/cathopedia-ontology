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

def p80s(claims):
    """Each P80 as (language, text, rank, its references as sets of (property, value))."""
    def val(sn):
        v = sn.get("datavalue", {}).get("value")
        return v.get("id") if isinstance(v, dict) else v
    out = []
    for c in claims:
        v = c["mainsnak"].get("datavalue", {}).get("value", {})
        refs = [frozenset((p, val(sn)) for p, sns in r["snaks"].items() for sn in sns) for r in c.get("references", [])]
        out.append((v.get("language"), v.get("text"), c.get("rank", "normal"), refs))
    return out

def has(have, want):
    """An active P80 with the wanted text, each wanted reference found within one of its references (extra sources
    or snaks in a reference, and extra references, are allowed). A deprecated match does not count."""
    return any(hl == wl and ht == wt and hr != "deprecated" and all(any(w <= h for h in hrefs) for w in wrefs)
               for hl, ht, hr, hrefs in have for wl, wt, _, wrefs in [want])

def state(e, expect, data):
    """done: the edit is already in, labels kept and an active P80 citing the CEI edition and locator in one reference; pending: the item is as it
    was before it; conflict: anything else."""
    labels = {**expect, **{l: v["value"] for l, v in data.get("labels", {}).items()}}
    aliases = {(a["language"], a["value"]) for als in data.get("aliases", {}).values() for a in als}
    want_p = p80s(data.get("claims", []))
    have_l = {l: e["labels"].get(l, {}).get("value") for l in set(labels) | set(expect)}
    have_a = {(a["language"], a["value"]) for als in e.get("aliases", {}).values() for a in als}
    have_p = p80s(e.get("claims", {}).get("P80", []))
    if all(have_l[l] == v for l, v in labels.items()) and aliases <= have_a and all(has(have_p, w) for w in want_p):
        return "done"
    # A P80 with the wanted text in any rank (a deprecated one too) is not "before the edit": a conflict to review.
    if all(have_l[l] == v for l, v in expect.items()) and not ({t for _, t, _, _ in want_p} & {t for _, t, _, _ in have_p}):
        return "pending"
    return "conflict"

apply = "--apply" in sys.argv
api = Api()
tok = api.login() if apply else None
# Every item is read and classified before the first write: a conflict found then writes nothing, and an item
# already corrected by an earlier run is skipped. A write that fails later (an edit conflict, a lost response) stops
# the run and names the items already written; a rerun finishes the one left pending.
base, todo = {}, []
for q, (expect, _, data, summary) in EDITS.items():
    e = api.call(action="wbgetentities", ids=q, props="info|labels|aliases|claims")["entities"][q]
    st = state(e, expect, data)
    print(q, st, "->", json.dumps(data, ensure_ascii=False)[:200] if st == "pending" else "")
    if st == "conflict":
        raise SystemExit(f"{q}: neither as before the edit nor as after it; nothing written")
    if st == "pending":
        base[q] = e["lastrevid"]; todo.append(q)
done = []
for q in todo if apply else []:
    expect, _, data, summary = EDITS[q]
    try:
        api.call(True, token=tok, bot=1, **{"assert": "bot"}, action="wbeditentity", id=q, baserevid=base[q],
                 data=json.dumps(data, ensure_ascii=False), summary=summary)
    except (SystemExit, Exception) as x:
        raise SystemExit(f"{q}: {x}; written in this run: {done or 'nothing'}; rerun to finish")
    done.append(q)
if apply:
    unverified = []
    for q, (expect, _, data, summary) in EDITS.items():
        v = api.call(action="wbgetentities", ids=q, props="labels|aliases|claims")["entities"][q]
        st = state(v, expect, data); print(q, "read back:", st)
        if st != "done":
            unverified.append(q)
    if unverified:
        raise SystemExit(f"read-back does not show these as done: {unverified}")
