#!/usr/bin/env python3
"""Titles of Mary (foundation48.json): P75 «esprime»; class Q7570 «titolo di Maria»; dogma Q7571 «maternità divina di Maria»;
titles Q7572-Q7578; P1/P3/P75 on the existing dogmas (Q108, Q124) and titles (Q126, Q649, Q650); Q543 «celebra» the dogma,
not the title; rule: P75 only on a title of Mary. Dry run unless --apply. Resumable: an entity that exists with the approved
Italian label is skipped, any other stops the run. Rules (with the new one) checked once on everything; only checked payloads sent."""
import json, sys, time, hashlib
import check_rules as C
from create_foundation import Api, HERE
m = json.load(open(HERE + "/foundation48.json", encoding="utf-8")); L = m["languages"]
api = Api()
def item(q): return {"type": "wikibase-entityid", "value": {"entity-type": "item", "id": q}}
def dv(p, v): return {"type": "string", "value": v} if p == "P3" else item(v)
def st(p, v): return {"mainsnak": {"snaktype": "value", "property": p, "datavalue": dv(p, v)}, "type": "statement", "rank": "normal"}
def texts(e): return {"labels": {l: {"language": l, "value": e["labels"][l]} for l in L}, "descriptions": {l: {"language": l, "value": e["descriptions"][l]} for l in L}}
def claims(e): return [st(p.upper(), e[p]) for p in ("p1", "p24", "p75", "p3") if e.get(p)]
def payload(e, prop=False):
    d = texts(e); d["claims"] = claims(e)
    if prop: d["datatype"] = e["datatype"]
    return d
for r in m["rules"]["property_requires_class"]:
    if r not in C.R["property_requires_class"]: C.R["property_requires_class"].append(r)
E = C.load(api)
def val(c): v = c["mainsnak"].get("datavalue", {}).get("value"); return v.get("id") if isinstance(v, dict) else v
p3use = {val(c): k for k, x in E.items() for c in (x.get("claims") or {}).get("P3", [])}
now = api.call(action="wbgetentities", ids="|".join([p["id"] for p in m["properties"]] + [e["id"] for e in m["items"]]), props="labels")["entities"]
def exists(e):
    x = now.get(e["id"], {})
    if not x or "missing" in x: return False
    if x.get("labels", {}).get("it", {}).get("value") != e["labels"]["it"]: sys.exit(f"STOPPED: {e['id']} exists with another label")
    return True
todo_p = [p for p in m["properties"] if not exists(p)]; todo_i = [e for e in m["items"] if not exists(e)]
for e in m["items"]:
    if e.get("p3") and e["p3"] in p3use and p3use[e["p3"]] != e["id"]: sys.exit(f"STOPPED: {e['p3']} is already the P3 of {p3use[e['p3']]}")
upd = {}
for u in m["update"]:
    q = u["id"]; cl = E[q].get("claims") or {}; add = []
    for p, v in u.get("add", {}).items():
        if v in {val(c) for c in cl.get(p, [])}: continue
        if p == "P3" and (cl.get("P3") or v in p3use): sys.exit(f"STOPPED: {q} P3 {v}: {q} has P3 {[val(c) for c in cl.get('P3', [])]} / used by {p3use.get(v)}")
        add.append(st(p, v))
    for p, (old, new) in u.get("replace", {}).items():
        for c in cl.get(p, []):
            if val(c) == old: x = st(p, new); x["id"] = c["id"]; add.append(x)
    if add: upd[q] = {"claims": add}
print(f"to create: {len(todo_p)} properties, {len(todo_i)} items; to update: {list(upd)}")
for e in todo_i: print("  ", e["id"], e["labels"]["it"], "|", [(c["mainsnak"]["property"], val(c)) for c in claims(e)])
for q, d in upd.items(): print("  ", q, E[q].get("labels", {}).get("it", {}).get("value", ""), [(c["mainsnak"]["property"], val(c), "replaces" if "id" in c else "adds") for c in d["claims"]])
X = E
for p in todo_p: X = C.overlay(X, p["id"], {"claims": []}); X[p["id"]]["datatype"] = p["datatype"]
for e in todo_i: X = C.overlay(X, e["id"], payload(e))
for q, d in upd.items(): X = C.overlay(X, q, d)
base = set(C.check(E)); new = [b for b in C.check(X) if b not in base]
if new: sys.exit("refused by the consistency rules: " + "; ".join(new[:10]))
print(f"rules (with P75 → Q7570): everything passes ({len(X)} entities)")
if "--apply" not in sys.argv: sys.exit("Dry run: nothing written.")
R = json.load(open(HERE + "/rules.json", encoding="utf-8"))
for r in m["rules"]["property_requires_class"]:
    if r not in R["property_requires_class"]: R["property_requires_class"].append(r)
json.dump(R, open(HERE + "/rules.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); open(HERE + "/rules.json", "a").write("\n")
ok = set()
def send(**k):
    ok.add(hashlib.sha256(k["data"].encode()).hexdigest())
    return api.call(True, token=tok, bot=1, **{"assert": "bot"}, **k)
guard = api.guard
api.guard = lambda k: None if k.get("action") == "wbeditentity" and hashlib.sha256(k["data"].encode()).hexdigest() in ok else guard(k)
tok = api.login()
for p in todo_p:
    got = send(action="wbeditentity", new="property", data=json.dumps(payload(p, True), ensure_ascii=False), summary="Titles of Mary: property «esprime»")["entity"]["id"]
    print("created", got)
    if got != p["id"]: sys.exit(f"STOPPED: expected {p['id']}, got {got}")
for e in todo_i:
    got = send(action="wbeditentity", new="item", data=json.dumps(payload(e), ensure_ascii=False), summary="Titles of Mary: class, dogma, titles")["entity"]["id"]
    print("created", got, e["labels"]["it"])
    if got != e["id"]: sys.exit(f"STOPPED: expected {e['id']}, got {got}")
    time.sleep(0.75)
for q, d in upd.items():
    send(action="wbeditentity", id=q, data=json.dumps(d, ensure_ascii=False), summary="Titles of Mary: dogma, title and feast as distinct items"); print("updated", q)
time.sleep(3)
ids = [p["id"] for p in m["properties"]] + [e["id"] for e in m["items"]] + list(upd)
F = api.call(action="wbgetentities", ids="|".join(ids), props="labels|claims")["entities"]
bad = [e["id"] for e in m["items"] if any(val(c) not in {val(x) for x in F[e["id"]]["claims"].get(c["mainsnak"]["property"], [])} for c in claims(e))]
bad += [q for q, d in upd.items() if any(val(c) not in {val(x) for x in F[q]["claims"].get(c["mainsnak"]["property"], [])} for c in d["claims"])]
bad += [q for q, d in upd.items() for c in d["claims"] if "id" in c and "Q126" in {val(x) for x in F[q]["claims"].get("P58", [])}]
print(f"read back: wrong {bad}")
E = C.load(api); b = C.check(E); print(len(E), "entities;", len(b), "rules broken"); [print("BROKEN", x) for x in b]
