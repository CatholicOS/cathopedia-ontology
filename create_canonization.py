#!/usr/bin/env python3
"""Canonization model (approved 2026-12-20), from foundation47.json:
P71 commemorato nell'elogio, P72 stato di canonizzazione, P73 conferito da, P74 URL di formattazione (each with P3 where it has one);
P32 relabelled «point in time» with P3 P585; Q7533-Q7538 status values; Q7539 Wikidata, Q7540 «I Romani Pontefici»; Q7541-Q7569 Popes;
then P74 on P71 and P3.
Dry run unless --apply. Resumable: an entity that already exists with the approved Italian label is skipped; any other stops the run.
The rules are checked once for everything (overlaid on the live repository); only payloads that passed are sent."""
import json, sys, time, hashlib
import check_rules as C
from create_foundation import Api, HERE
m = json.load(open(HERE + "/foundation47.json", encoding="utf-8")); L = m["languages"]
api = Api()
def item(q): return {"type": "wikibase-entityid", "value": {"entity-type": "item", "id": q}}
def snak(p, dv): return {"snaktype": "value", "property": p, "datavalue": dv}
def st(p, dv, src=None, loc=None, stated=False):
    c = {"mainsnak": snak(p, dv), "type": "statement", "rank": "normal"}
    if stated: c["qualifiers"] = {"P29": [snak("P29", item("Q35"))]}
    if src: c["references"] = [{"snaks": {"P4": [snak("P4", item(src))], "P28": [snak("P28", {"type": "string", "value": loc})]}, "snaks-order": ["P4", "P28"]}]
    return c
def texts(e): return {"labels": {l: {"language": l, "value": e["labels"][l]} for l in L}, "descriptions": {l: {"language": l, "value": e["descriptions"][l]} for l in L}}
def claims(e):
    cl = []
    if e["id"][0] == "Q" and int(e["id"][1:]) >= 7541:   # Popes
        loc = f"n. {e['number']}"
        cl += [st("P1", item("Q32"), "Q7540", loc, True), st("P1", item("Q722"), "Q7540", loc, True)]
    if e.get("p2"): cl.append(st("P2", item(e["p2"])))
    if e.get("p3"): cl.append(st("P3", {"type": "string", "value": e["p3"]}))
    return cl
def payload(e, prop=False):
    d = texts(e); d["claims"] = claims(e)
    if prop: d["datatype"] = e["datatype"]
    return d
fmt = {k: {"claims": [st("P74", {"type": "string", "value": v})]} for k, v in m["formatter"].items()}
rel = m["relabel"]; relp = {**texts(rel), "claims": claims(rel)}

# what exists already
ids = [p["id"] for p in m["properties"]] + [rel["id"]] + [e["id"] for e in m["items"]] + list(fmt)
now = {}
for i in range(0, len(ids), 50): now.update(api.call(action="wbgetentities", ids="|".join(ids[i:i+50]), props="labels|claims")["entities"])
def exists(e):
    x = now.get(e["id"], {})
    if "missing" in x or not x: return False
    if x.get("labels", {}).get("it", {}).get("value") != e["labels"]["it"]: sys.exit(f"STOPPED: {e['id']} exists with another label")
    return True
todo_p = [p for p in m["properties"] if not exists(p)]; todo_i = [e for e in m["items"] if not exists(e)]
rel_done = now["P32"]["labels"]["en"]["value"] == rel["labels"]["en"] and "P3" in now["P32"].get("claims", {})
fmt_todo = {k: v for k, v in fmt.items() if "P74" not in now.get(k, {}).get("claims", {})}
print(f"to create: {len(todo_p)} properties, {len(todo_i)} items; P32 relabel {'done' if rel_done else 'to do'}; P74 values to add on {list(fmt_todo)}")
for p in todo_p: print("  ", p["id"], p["datatype"], p["labels"]["it"], "| P3", p.get("p3"))
for e in todo_i: print("  ", e["id"], e["labels"]["it"], "|", e["descriptions"]["it"][:70], "|", [(c["mainsnak"]["property"], c["mainsnak"]["datavalue"]["value"] if c["mainsnak"]["datavalue"]["type"] == "string" else c["mainsnak"]["datavalue"]["value"]["id"]) for c in claims(e)])

# rules, once, on everything
E = C.load(api); base = set(C.check(E)); X = E
for e in todo_i: X = C.overlay(X, e["id"], payload(e))
new = [b for b in C.check(X) if b not in base]
if new: sys.exit("refused by the consistency rules: " + "; ".join(new[:10]))
print(f"rules: everything passes ({len(E)} entities now)")
if "--apply" not in sys.argv: sys.exit("Dry run: nothing written.")

ok = set()
def send(**k):
    ok.add(hashlib.sha256(k["data"].encode()).hexdigest())
    return api.call(True, token=tok, bot=1, **{"assert": "bot"}, **k)
guard = api.guard
api.guard = lambda k: None if k.get("action") == "wbeditentity" and hashlib.sha256(k["data"].encode()).hexdigest() in ok else guard(k)
tok = api.login()
for p in todo_p:
    got = send(action="wbeditentity", new="property", data=json.dumps(payload(p, True), ensure_ascii=False), summary="Canonization model: properties")["entity"]["id"]
    print("created", got)
    if got != p["id"]: sys.exit(f"STOPPED: expected {p['id']}, got {got}")
    time.sleep(1)
if not rel_done:
    send(action="wbeditentity", id="P32", data=json.dumps(relp, ensure_ascii=False), summary="«point in time», as Wikidata's P585"); print("relabelled P32")
for e in todo_i:
    got = send(action="wbeditentity", new="item", data=json.dumps(payload(e), ensure_ascii=False), summary="Canonization model: status values, sources, Popes")["entity"]["id"]
    print("created", got, e["labels"]["it"])
    if got != e["id"]: sys.exit(f"STOPPED: expected {e['id']}, got {got}")
    time.sleep(0.75)
for k, d in fmt_todo.items():
    send(action="wbeditentity", id=k, data=json.dumps(d, ensure_ascii=False), summary="Formatter URL"); print("P74 on", k)

# read back
time.sleep(3); F = {}
for i in range(0, len(ids), 50): F.update(api.call(action="wbgetentities", ids="|".join(ids[i:i+50]), props="labels|descriptions|claims|datatype")["entities"])
def dv(d): v = d["value"]; return v["id"] if isinstance(v, dict) and "id" in v else v
def norm(cl): return sorted(json.dumps([c["mainsnak"]["property"], dv(c["mainsnak"]["datavalue"]), sorted((p, dv(v[0]["datavalue"])) for p, v in c.get("qualifiers", {}).items()), sorted(json.dumps(sorted((p, [dv(x["datavalue"]) for x in v]) for p, v in r["snaks"].items())) for r in c.get("references", []))]) for c in cl)
bad = []
for e, extra in [(p, fmt.get(p["id"])) for p in m["properties"]] + [(rel, None)] + [(e, None) for e in m["items"]]:
    x = F[e["id"]]; want = claims(e) + (extra["claims"] if extra else [])
    if {l: v["value"] for l, v in x["labels"].items() if l in L} != e["labels"] or {l: v["value"] for l, v in x["descriptions"].items() if l in L} != e["descriptions"]: bad.append(("texts", e["id"]))
    if norm([c for v in x.get("claims", {}).values() for c in v]) != norm(want): bad.append(("claims", e["id"]))
    if e.get("datatype") and x.get("datatype") != e["datatype"]: bad.append(("datatype", e["id"]))
if norm(F["P3"].get("claims", {}).get("P74", [])) != norm(fmt["P3"]["claims"]): bad.append(("claims", "P3"))
print(f"read back: {len(m['properties']) + 1 + len(m['items'])} entities checked, wrong: {bad}")
E = C.load(api); b = C.check(E); print(len(E), "entities;", len(b), "rules broken"); [print("BROKEN", x) for x in b]
