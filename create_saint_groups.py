#!/usr/bin/env python3
"""foundation49: the class Q«gruppo di santi» (P3 Q125143602), then the 188 groups of saints of crmedr's eulogy_items that
Cathopedia lacks (P1 the class, P3 the Wikidata group). Resumable: a class or group whose Wikidata ID is already some
item's P3 is skipped. Rules checked once per step over the live repository; only payloads that passed are sent.
Dry run unless --apply. P71 follows with enter_p71.py."""
import json, sys, time, hashlib
import check_rules as C
from create_foundation import Api, HERE
F = json.load(open(HERE + "/foundation49.json", encoding="utf-8")); api = Api()
def item(q): return {"type": "wikibase-entityid", "value": {"entity-type": "item", "id": q}}
def st(p, dv): return {"mainsnak": {"snaktype": "value", "property": p, "datavalue": dv}, "type": "statement", "rank": "normal"}
def payload(e, cls=None):
    cl = ([st("P1", item(cls))] if cls else []) + [st("P3", {"type": "string", "value": e["p3"]})]
    return {"labels": {l: {"language": l, "value": v} for l, v in e["labels"].items()},
            "descriptions": {l: {"language": l, "value": v} for l, v in e["descriptions"].items()}, "claims": cl}
def p3map(E): return {c["mainsnak"]["datavalue"]["value"]: k for k, x in E.items() for c in (x.get("claims") or {}).get("P3", []) if "datavalue" in c["mainsnak"]}
def create(E, pays, summary):
    base = set(C.check(E)); X = E
    for i, p in enumerate(pays): X = C.overlay(X, f"NEW{i}", p)
    new = [b for b in C.check(X) if b not in base]
    if new: sys.exit("refused by the consistency rules: " + "; ".join(new[:10]))
    print(f"rules: {len(pays)} new items pass")
    if "--apply" not in sys.argv: sys.exit("Dry run: nothing written.")
    ok = {hashlib.sha256(json.dumps(p, ensure_ascii=False).encode()).hexdigest() for p in pays}
    guard = api.guard
    api.guard = lambda k: None if k.get("action") == "wbeditentity" and k.get("new") == "item" and hashlib.sha256(k["data"].encode()).hexdigest() in ok else guard(k)
    global TOK
    TOK = TOK or api.login(); tok = TOK; ids = []
    for p in pays:
        for attempt in range(40):
            try:
                r = api.call(True, token=tok, bot=1, **{"assert": "bot"}, action="wbeditentity", new="item",
                             data=json.dumps(p, ensure_ascii=False), summary=summary); break
            except (SystemExit, OSError) as err:
                if "no-automatic-entity-id" in str(err) and attempt < 39: print("  creation rate limit: waiting 90 s", flush=True); time.sleep(90); continue
                if attempt >= 5 or "failed-save" not in str(err): raise
                time.sleep(10 * (attempt + 1))
        ids.append(r["entity"]["id"]); time.sleep(0.4)
    api.guard = guard; return ids
TOK = None
E = C.load(api); have = p3map(E)
cls = have.get(F["class"]["p3"])
if not cls:
    cls = create(E, [payload(F["class"])], "Class: group of saints commemorated and celebrated together (foundation49)")[0]
    print("class", cls); time.sleep(3); E = C.load(api); have = p3map(E)
todo = [g for g in F["items"] if g["p3"] not in have]
print(f"class {cls}; {len(F['items']) - len(todo)} groups already there, {len(todo)} to create")
if todo:
    ids = create(E, [payload(g, cls) for g in todo], "Group of saints commemorated in the Roman Martyrology (2004), from crmedr (foundation49)")
    with open(HERE + "/saint_groups_created.tsv", "a", encoding="utf-8") as log:
        for g, k in zip(todo, ids): log.write(f"{k}\t{g['p3']}\n")
    time.sleep(3); E = C.load(api); have = p3map(E)
    print(f"read back: {sum(g['p3'] in have for g in F['items'])} of {len(F['items'])}; {len(C.check(E))} rules broken")
