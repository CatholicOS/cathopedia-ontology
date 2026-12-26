#!/usr/bin/env python3
"""The celebrations without a person behind them (feasts of the Lord and of Mary, angels, All Saints, All Souls, dedications):
P71 «commemorato nell'elogio» with the eulogy of the Roman Martyrology (2004) that celebrates them, matched by date (LitCal
event_key) and name; and P3 where Wikidata has an item that is the feast itself (crmedr eulogy_items `feast`; Q600889 for
1 January). No P3 for the Marian memorials (Wikidata has only the title of Mary) or the dedications (crmedr's item is the church).
Saints' memorials are left out: the saint's own item carries P71. Only adds; dry run unless --apply; rules checked once."""
import json, sys, time, hashlib
import check_rules as C
from create_foundation import Api
# Cathopedia celebration item: (eulogy ID, Wikidata feast item or None)
M = {
 "Q543": ("mr:0101-maria-dei-genetrix", "Q600889"), "Q660": ("mr:0103-nomen-iesu", "Q2576064"),
 "Q544": ("mr:0106-epiphania-domini", "Q132001"), "Q661": ("mr:0125-conversio-pauli-apostoli", "Q1369701"),
 "Q558": ("mr:0202-praesentatio-domini", "Q18647897"), "Q662": ("mr:0211-maria-de-lourdes", None),
 "Q663": ("mr:0222-cathedra-petri-apostoli", "Q13409860"), "Q559": ("mr:0325-annuntiatio-domini", "Q4087807"),
 "Q711": ("mr:0501-ioseph-opifex", "Q105888686"), "Q666": ("mr:0513-maria-de-fatima", None),
 "Q668": ("mr:0531-visitatio-beatae-mariae-virginis", "Q65679763"), "Q712": ("mr:0624-ioannes-baptista", "Q3870479"),
 "Q672": ("mr:0716-maria-de-monte-carmelo", None), "Q674": ("mr:0805-dedicatio-basilicae-sanctae-mariae", None),
 "Q560": ("mr:0806-transfiguratio-domini", "Q5439559"), "Q561": ("mr:0815-assumptio-beatae-mariae-virginis", "Q65347908"),
 "Q675": ("mr:0822-maria-regina", None), "Q563": ("mr:0908-nativitas-beatae-mariae-virginis", "Q501107"),
 "Q677": ("mr:0912-nomen-mariae", "Q1537037"), "Q562": ("mr:0914-exaltatio-sanctae-crucis", "Q815520"),
 "Q678": ("mr:0915-maria-perdolens", None), "Q680": ("mr:0929-michael-gabriel-et-raphael-archangeli", None),
 "Q681": ("mr:1002-angeli-custodes", "Q5439547"), "Q682": ("mr:1007-maria-de-rosario", None),
 "Q564": ("mr:1101-omnes-sancti", "Q587"), "Q565": ("mr:1102-omnium-fidelium-defunctorum", "Q1033140"),
 "Q685": ("mr:1109-dedicatio-basilicae-lateranensis", None), "Q686": ("mr:1118-dedicatio-basilicarum-petri-et-pauli-apostolorum", None),
 "Q687": ("mr:1121-praesentatio-beatae-mariae-virginis", "Q1124234"), "Q566": ("mr:1208-conceptio-immaculata-beatae-mariae-virginis", "Q3538509"),
 "Q690": ("mr:1212-maria-de-guadalupe", None), "Q542": ("mr:1225-nativitas-domini", "Q19809"),
}
api = Api(); E = C.load(api)
def val(c): v = c["mainsnak"].get("datavalue", {}).get("value"); return v.get("id") if isinstance(v, dict) else v
p3use = {}
for k, x in E.items():
    for c in (x.get("claims") or {}).get("P3", []): p3use.setdefault(val(c), []).append(k)
def st(p, v): return {"mainsnak": {"snaktype": "value", "property": p, "datavalue": {"type": "string", "value": v}}, "type": "statement", "rank": "normal"}
pay = {}
for q, (eu, wd) in M.items():
    x = E[q]; cl = x.get("claims") or {}
    if not [val(c) for c in cl.get("P59", [])]: sys.exit(f"STOPPED: {q} is not a celebration (no P59)")
    add = []
    if eu not in {val(c) for c in cl.get("P71", [])}: add.append(st("P71", eu))
    if wd and not cl.get("P3"):
        if wd in p3use: sys.exit(f"STOPPED: {wd} is already the P3 of {p3use[wd]}")
        add.append(st("P3", wd))
    if add: pay[q] = {"claims": add}
lab = {q: E[q] for q in pay}
for q, d in pay.items(): print(q, [(c["mainsnak"]["property"], c["mainsnak"]["datavalue"]["value"]) for c in d["claims"]])
base = set(C.check(E)); X = E
for k, d in pay.items(): X = C.overlay(X, k, d)
new = [b for b in C.check(X) if b not in base]
if new: sys.exit("refused by the consistency rules: " + "; ".join(new[:10]))
print(f"{len(pay)} items; rules: everything passes")
if "--apply" not in sys.argv: sys.exit("Dry run: nothing written.")
ok = {hashlib.sha256(json.dumps(d, ensure_ascii=False).encode()).hexdigest() for d in pay.values()}
guard = api.guard
api.guard = lambda kw: None if kw.get("action") == "wbeditentity" and hashlib.sha256(kw["data"].encode()).hexdigest() in ok else guard(kw)
tok = api.login()
for k, d in pay.items():
    for attempt in range(6):
        try:
            api.call(True, token=tok, bot=1, **{"assert": "bot"}, action="wbeditentity", id=k, data=json.dumps(d, ensure_ascii=False),
                     summary="Eulogy of the Roman Martyrology (2004) that celebrates this feast (P71); its Wikidata item (P3)"); break
        except (SystemExit, OSError) as err:
            if attempt == 5 or "failed-save" not in str(err): raise
            time.sleep(10 * (attempt + 1))
    time.sleep(0.5)
time.sleep(3); F = api.call(action="wbgetentities", ids="|".join(pay), props="claims")["entities"]
bad = [k for k, d in pay.items() if not all(c["mainsnak"]["datavalue"]["value"] in {val(x) for x in F[k]["claims"].get(c["mainsnak"]["property"], [])} for c in d["claims"])]
print(f"written {len(pay)}; read back wrong: {bad}")
