#!/usr/bin/env python3
"""Religious and secular names (approved as drafted 2026-12-26): P78 «nome religioso» and P79 «nome secolare», in
Italian from the CEI edition (Q7944) and in Latin from the 2004 typical edition (Q962), from the bracketed forms
«religious name (secular name) surname» the editions print; reviewed in the artifact "Religious and secular names to
review". Each value cites its edition (P4) with the eulogy ID as locator (P28). A value already on the item (same
property, language and text) is not sent again. Dry run unless --apply."""
import json, sys, time, hashlib, os
import check_rules as C
from create_foundation import Api

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = json.load(open(HERE + "/names_review.json", encoding="utf-8"))
SRC = {"it": "Q7944", "la": "Q962"}
FIELDS = (("ri", "P78", "it"), ("si", "P79", "it"), ("rl", "P78", "la"), ("sl", "P79", "la"))

def item_snak(p, q): return {"snaktype": "value", "property": p, "datavalue": {"type": "wikibase-entityid", "value": {"entity-type": "item", "numeric-id": int(q[1:]), "id": q}}}
def str_snak(p, v): return {"snaktype": "value", "property": p, "datavalue": {"type": "string", "value": v}}
def name_st(p, lang, text, eul):
    return {"mainsnak": {"snaktype": "value", "property": p, "datavalue": {"type": "monolingualtext", "value": {"text": text, "language": lang}}},
            "type": "statement", "rank": "normal",
            "references": [{"snaks": {"P4": [item_snak("P4", SRC[lang])], "P28": [str_snak("P28", "mr:" + eul)]}, "snaks-order": ["P4", "P28"]}]}
def have(e, p): return {(c["mainsnak"]["datavalue"]["value"]["language"], c["mainsnak"]["datavalue"]["value"]["text"])
                        for c in (e.get("claims") or {}).get(p, []) if "datavalue" in c["mainsnak"]}

api = Api(); E = C.load(api)
pay = {}
for r in ROWS:
    e = E[r["q"]]; cl = []
    for f, p, lang in FIELDS:
        if r[f] and (lang, r[f]) not in have(e, p): cl.append(name_st(p, lang, r[f], r["e"]))
    if cl: pay[r["q"]] = {"claims": cl}
print(len(ROWS), "people;", len(pay), "items to write;", sum(len(d["claims"]) for d in pay.values()), "values")
X = E
for q, d in pay.items(): X = C.overlay(X, q, d)
base = set(C.check(E)); bad = [b for b in C.check(X) if b not in base]
if bad: sys.exit("refused by the consistency rules: " + "; ".join(bad[:10]))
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
            print("retry", attempt, k.get("id"), err, flush=True); time.sleep(10 * (attempt + 1))
for n, (q, d) in enumerate(pay.items(), 1):
    send(action="wbeditentity", id=q, data=json.dumps(d, ensure_ascii=False),
         summary="Religious and secular name, as the Roman Martyrology prints them (CEI and 2004 Latin editions)")
    if n % 50 == 0: print(n, "of", len(pay), flush=True)
    time.sleep(0.4)
time.sleep(3); F = {}
qs = [r["q"] for r in ROWS]
for i in range(0, len(qs), 50): F.update(api.call(action="wbgetentities", ids="|".join(qs[i:i+50]), props="claims")["entities"])
wrong = [(r["q"], f) for r in ROWS for f, p, lang in FIELDS if r[f] and (lang, r[f]) not in have(F[r["q"]], p)]
print(f"read back: {len(ROWS)} people, wrong or missing: {wrong}")
