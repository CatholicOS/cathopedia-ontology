#!/usr/bin/env python3
"""Creates the Martyrology persons of one month (argv[1] = MM, by first eulogy day) from martyrology_persons.json: labels, descriptions, P1 Q32 (P29 Q35, ref Q962|day) and P3.
Dry run unless --apply. Resumable: a person whose Wikidata ID is already some item's P3 is skipped.
The rules are checked once for the whole month (every new item overlaid on the live repository) instead of per write; only payloads that passed are sent."""
import json, sys, time, hashlib, copy, urllib.error
import check_rules as C
from create_foundation import Api, HERE
M = sys.argv[1]; assert len(M) == 2 and 1 <= int(M) <= 12
D = json.load(open(HERE + "/martyrology_persons2.json", encoding="utf-8")); L = D["languages"]
api = Api()
def item(q): return {"type": "wikibase-entityid", "value": {"entity-type": "item", "id": q}}
def snak(p, dv): return {"snaktype": "value", "property": p, "datavalue": dv}
def ref(s):
    src, loc = [x.strip() for x in s.split("|")]
    return {"snaks": {"P4": [snak("P4", item(src))], "P28": [snak("P28", {"type": "string", "value": loc})]}, "snaks-order": ["P4", "P28"]}
def payload(p):
    cl = []
    for prop, v, k, rs in p["rows"]:
        dv = {"type": "string", "value": v[2:]} if v.startswith("s:") else item(v)
        cl.append({"mainsnak": snak(prop, dv), "type": "statement", "rank": "normal", "qualifiers": {"P29": [snak("P29", item("Q35"))]} if k == "stated" else {},
                   "references": [ref(x) for x in rs.split(" ; ")] if rs else []})
    return {"labels": {l: {"language": l, "value": v} for l, v in p["labels"].items()},
            "descriptions": {l: {"language": l, "value": v} for l, v in p["descriptions"].items()}, "claims": cl}
def p3map(E): return {c["mainsnak"]["datavalue"]["value"]: k for k, e in E.items() for c in e.get("claims", {}).get("P3", []) if "datavalue" in c["mainsnak"]}
E = C.load(api); have = p3map(E)
todo = [p for p in D["persons"] if p["days"][0][:2] == M and p["wikidata"] not in have]
done = [p for p in D["persons"] if p["days"][0][:2] == M and p["wikidata"] in have]
print(f"month {M}: {len(done)} already created, {len(todo)} to create")
base = set(C.check(E)); X = E
for i, p in enumerate(todo): X = C.overlay(X, f"NEW{i}", payload(p))
new = [b for b in C.check(X) if b not in base]
if new: sys.exit("refused by the consistency rules: " + "; ".join(new[:10]))
print("rules: the month passes")
if "--apply" not in sys.argv and todo: sys.exit("Dry run: nothing written.")
ok = {hashlib.sha256(json.dumps(payload(p), ensure_ascii=False).encode()).hexdigest() for p in todo}
guard = api.guard
api.guard = lambda k: None if k.get("action") == "wbeditentity" and k.get("new") == "item" and hashlib.sha256(k["data"].encode()).hexdigest() in ok else guard(k)
tok = api.login(); log = open(HERE + "/martyrology_persons2_created.tsv", "a", encoding="utf-8")
def recent():
    r = api.call(action="query", list="recentchanges", rcnamespace=120, rctype="new", rclimit=20, rcprop="title")["query"]["recentchanges"]
    ids = [x["title"].split(":")[-1] for x in r]
    return p3map(api.call(action="wbgetentities", ids="|".join(ids), props="claims")["entities"]) if ids else {}
for p in todo:
    data = json.dumps(payload(p), ensure_ascii=False)
    for attempt in range(30):
        try:
            got = api.call(True, action="wbeditentity", new="item", data=data, token=tok, bot=1, summary="Martyrology persons (Martyrologium Romanum 2004)", **{"assert": "bot"})["entity"]["id"]; break
        except SystemExit as e:
            if "no-automatic-entity-id" not in str(e) and "ratelimited" not in str(e): raise
            time.sleep(70); continue
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
            time.sleep(30); got = recent().get(p["wikidata"])
            if got: break
            try: tok = api.login()
            except Exception: pass
    else: sys.exit(f"STOPPED at {p['wikidata']}")
    log.write(f"{got}\t{p['wikidata']}\t{M}\n"); log.flush(); time.sleep(0.75)
print("created; verifying")
time.sleep(3); E = C.load(api); have = p3map(E); bad = []
mine = [x for x in D["persons"] if x["days"][0][:2] == M]; qs = [have[p["wikidata"]] for p in mine if p["wikidata"] in have]
F = {}
for i in range(0, len(qs), 50): F.update(api.call(action="wbgetentities", ids="|".join(qs[i:i+50]), props="labels|descriptions|claims")["entities"])
def dv(d): v = d["value"]; return v["id"] if isinstance(v, dict) and "id" in v else v
def norm(cl): return sorted(json.dumps([dv(c["mainsnak"]["datavalue"]), sorted((p, dv(v[0]["datavalue"])) for p, v in c.get("qualifiers", {}).items()), sorted(json.dumps(sorted((p, [dv(x["datavalue"]) for x in v]) for p, v in r["snaks"].items())) for r in c.get("references", []))], sort_keys=True) for c in cl)
for p in mine:
    q = have.get(p["wikidata"]); e = F.get(q); want = payload(p)
    if not e: bad.append(("missing", p["wikidata"])); continue
    if {l: v["value"] for l, v in e.get("labels", {}).items()} != p["labels"] or {l: v["value"] for l, v in e.get("descriptions", {}).items()} != p["descriptions"]: bad.append(("texts", q))
    if norm([c for x in e.get("claims", {}).values() for c in x]) != norm(want["claims"]): bad.append(("claims", q))
print(f"month {M}: right {len(mine) - len(bad)}, wrong/missing {len(bad)}", bad[:10])
b = C.check(E); print(len(E), "entities;", len(b), "rules broken"); [print("BROKEN", x) for x in b]
