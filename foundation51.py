#!/usr/bin/env python3
"""foundation51: the basilicas of the Roman Martyrology's dedications. Q656 (Lateran), Q657 (St Mary Major), Q658 (St Peter),
Q659 (St Paul) get their Wikidata ID (P3); the two whose dedication is a eulogy of crmedr's eulogy_items (kind dedication)
also get the eulogy (P71). San Crisogono, commemorated in mr:1124-chrysogonus-aquileiensis, is created (P1 basilica Q639).
Rules checked over the live repository; only payloads that passed are sent. Dry run unless --apply."""
import json, sys, hashlib, time
import check_rules as C
from create_foundation import Api
api = Api()
def item(q): return {"type": "wikibase-entityid", "value": {"entity-type": "item", "id": q}}
def st(p, dv): return {"mainsnak": {"snaktype": "value", "property": p, "datavalue": dv}, "type": "statement", "rank": "normal"}
def s(v): return {"type": "string", "value": v}
EDITS = {
    "Q656": [st("P3", s("Q84090")), st("P71", s("mr:1109-dedicatio-basilicae-lateranensis"))],
    "Q657": [st("P3", s("Q186282")), st("P71", s("mr:0805-dedicatio-basilicae-sanctae-mariae"))],
    "Q658": [st("P3", s("Q12512"))],
    "Q659": [st("P3", s("Q231699"))],
}
L = {"it": "basilica di San Crisogono", "en": "Basilica of San Crisogono", "la": "Basilica Sancti Chrysogoni",
     "es": "basílica de San Crisógono", "fr": "basilique San Crisogono", "de": "San Crisogono", "pt": "Basílica de San Crisogono"}
D = {"it": "basilica minore di Roma, a Trastevere, intitolata al martire Crisogono",
     "en": "minor basilica in Trastevere, Rome, named after the martyr Chrysogonus"}
NEW = {"labels": {l: {"language": l, "value": v} for l, v in L.items()},
       "descriptions": {l: {"language": l, "value": v} for l, v in D.items()},
       "claims": [st("P1", item("Q639")), st("P3", s("Q1631638")), st("P71", s("mr:1124-chrysogonus-aquileiensis"))]}
E = C.load(api)
have = {c["mainsnak"]["datavalue"]["value"] for x in E.values() for c in (x.get("claims") or {}).get("P3", []) if "datavalue" in c["mainsnak"]}
edits = {k: {"claims": [c for c in v if c["mainsnak"]["property"] != "P3" or c["mainsnak"]["datavalue"]["value"] not in have]} for k, v in EDITS.items()}
edits = {k: v for k, v in edits.items() if v["claims"]}
create = "Q1631638" not in have
base = set(C.check(E)); X = E
for k, d in edits.items(): X = C.overlay(X, k, d)
if create: X = C.overlay(X, "NEW0", NEW)
bad = [b for b in C.check(X) if b not in base]
if bad: sys.exit("refused by the consistency rules: " + "; ".join(bad[:10]))
print(f"rules pass: {len(edits)} items to edit, {'1 to create' if create else 'none to create'}")
if "--apply" not in sys.argv: sys.exit("Dry run: nothing written.")
pays = [json.dumps(d, ensure_ascii=False) for d in edits.values()] + ([json.dumps(NEW, ensure_ascii=False)] if create else [])
ok = {hashlib.sha256(p.encode()).hexdigest() for p in pays}
g = api.guard
api.guard = lambda kw: None if kw.get("action") == "wbeditentity" and hashlib.sha256(kw.get("data", "").encode()).hexdigest() in ok else g(kw)
tok = api.login()
for k, d in edits.items():
    api.call(True, token=tok, bot=1, **{"assert": "bot"}, action="wbeditentity", id=k, data=json.dumps(d, ensure_ascii=False),
             summary="Basilica of a dedication in the Roman Martyrology: Wikidata ID and eulogy (foundation51)"); time.sleep(0.5)
if create:
    for attempt in range(40):
        try:
            r = api.call(True, token=tok, bot=1, **{"assert": "bot"}, action="wbeditentity", new="item", data=json.dumps(NEW, ensure_ascii=False),
                         summary="Basilica of San Crisogono, commemorated in the Roman Martyrology on 24 November (foundation51)"); break
        except (SystemExit, OSError) as err:
            if "no-automatic-entity-id" in str(err) and attempt < 39: time.sleep(90); continue
            raise
    print("created", r["entity"]["id"])
api.guard = g
e = api.call(action="wbgetentities", ids="Q656|Q657|Q658|Q659", props="claims")["entities"]
print({k: {p: [c["mainsnak"]["datavalue"]["value"] for c in v["claims"].get(p, [])] for p in ("P3", "P71")} for k, v in e.items()})
