#!/usr/bin/env python3
"""P71 «commemorato nell'elogio» on every Cathopedia item whose Wikidata ID (P3) is commemorated in the 2004 Martyrology:
crmedr's persons_commemorated.json (never a eulogy that only mentions the person) and eulogy_items.json (groups, feasts,
dedications, translations; auto or reviewed).
Values are current (not deprecated) registry IDs, e.g. mr:0301-david. Only adds missing values; never removes.
Usage: enter_p71.py [--apply] [path/to/crmedr], the same checkout create_person_roles.py reads.
Dry run unless --apply. Rules checked once for everything; only payloads that passed are sent. Resumable."""
import json, sys, time, hashlib, os, collections
import check_rules as C
from create_foundation import Api
CR = os.path.join(next((a for a in sys.argv[1:] if not a.startswith("--")), os.path.expanduser("~/development/CatholicOS_org/crmedr")), "data", "")
ents = json.load(open(CR + "martyrology_ids.json", encoding="utf-8"))["entries"]
cur = {e["id"] for e in ents if not e.get("deprecated")}
want = collections.defaultdict(set)
for q, eus in json.load(open(CR + "persons_commemorated.json", encoding="utf-8"))["items"].items():
    want[q].update(e for e in eus if e in cur)
for eu, v in json.load(open(CR + "eulogy_items.json", encoding="utf-8"))["items"].items():
    if v.get("wikidata") and v.get("status") in ("auto", "reviewed") and eu in cur: want[v["wikidata"]].add(eu)
api = Api(); E = C.load(api)
def sval(c): return c["mainsnak"].get("datavalue", {}).get("value")
byp3 = collections.defaultdict(list)
for k, x in E.items():
    if k.startswith("Q"):
        for c in (x.get("claims") or {}).get("P3", []): byp3[sval(c)].append(k)
dup = {q: ks for q, ks in byp3.items() if len(ks) > 1 and q in want}
todo = {}
for q, eus in want.items():
    for k in byp3.get(q, []):
        have = {sval(c) for c in (E[k].get("claims") or {}).get("P71", [])}
        add = sorted(eus - have)
        if add: todo[k] = add
print(f"Wikidata IDs with eulogies: {len(want)}; on Cathopedia: {sum(1 for q in want if q in byp3)}; items to edit: {len(todo)}, values to add: {sum(map(len, todo.values()))}")
if dup: print("P3 shared by several items (each gets P71):", list(dup.items())[:10])
for k in list(todo)[:8]: print("  ", k, todo[k])
def st(v): return {"mainsnak": {"snaktype": "value", "property": "P71", "datavalue": {"type": "string", "value": v}}, "type": "statement", "rank": "normal"}
pay = {k: {"claims": [st(v) for v in vs]} for k, vs in todo.items()}
base = set(C.check(E)); X = E
for k, d in pay.items(): X = C.overlay(X, k, d)
new = [b for b in C.check(X) if b not in base]
if new: sys.exit("refused by the consistency rules: " + "; ".join(new[:10]))
print(f"rules: everything passes ({len(E)} entities)")
if "--apply" not in sys.argv: sys.exit("Dry run: nothing written.")
ok = {hashlib.sha256(json.dumps(d, ensure_ascii=False).encode()).hexdigest() for d in pay.values()}
guard = api.guard
api.guard = lambda kw: None if kw.get("action") == "wbeditentity" and hashlib.sha256(kw["data"].encode()).hexdigest() in ok else guard(kw)
tok = api.login(); n = 0
for k, d in pay.items():
    for attempt in range(6):
        try:
            api.call(True, token=tok, bot=1, **{"assert": "bot"}, action="wbeditentity", id=k, data=json.dumps(d, ensure_ascii=False), summary="Eulogies of the Roman Martyrology (2004) that commemorate this item (P71)")
            break
        except (SystemExit, OSError) as err:  # failed-save and timeouts are passing server failures
            if attempt == 5 or not any(w in str(err) for w in ("failed-save", "timed out", "Connection", "502", "503", "504")): raise
            print(f"  retry {k} after: {str(err)[:80]}", flush=True); time.sleep(10 * (attempt + 1))
    n += 1
    if n % 250 == 0: print(f"  {n}/{len(pay)}", flush=True)
    time.sleep(0.3)
time.sleep(3); F = {}; ks = list(pay)
for i in range(0, len(ks), 50): F.update(api.call(action="wbgetentities", ids="|".join(ks[i:i+50]), props="claims")["entities"])
bad = [k for k in ks if not set(todo[k]) <= {sval(c) for c in F[k].get("claims", {}).get("P71", [])}]
print(f"written {n}; read back: missing on {len(bad)} {bad[:10]}")
