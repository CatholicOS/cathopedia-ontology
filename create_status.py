#!/usr/bin/env python3
"""Canonization-status pass (approved 2026-12-23), from status_dryrun.json (built by build_status.py):
1. the source items «Acta Apostolicae Sedis» and «Acta Sanctae Sedis» (status_sources.json; P3 to Wikidata, no P1, like Q7540);
2. P72 statements on each person: the 2004 status (cited to Q962), and the beatification and canonization acts in the AAS/ASS.
The placeholders Q90001/Q90002 of the dry run are replaced by the IDs the server gives the two source items.
Dry run unless --apply. Resumable: a source item already present (found by its P3) is reused; an item that already has P72
is skipped. The live repository is re-read and the rules checked once for everything; only payloads that passed are sent."""
import json, sys, time, hashlib, collections
import check_rules as C
from create_foundation import Api, HERE
S = json.load(open(HERE + "/status_sources.json", encoding="utf-8")); L = S["languages"]
D = json.load(open(HERE + "/status_dryrun.json", encoding="utf-8"))
api = Api(); E = C.load(api)
def val(c): v = (c["mainsnak"].get("datavalue") or {}).get("value"); return v.get("id") if isinstance(v, dict) else v
byp3 = collections.defaultdict(list)
for k, x in E.items():
    if k.startswith("Q"):
        for c in (x.get("claims") or {}).get("P3", []): byp3[val(c)].append(k)
def src_payload(e):
    return {"labels": {l: {"language": l, "value": e["labels"][l]} for l in L},
            "descriptions": {l: {"language": l, "value": e["descriptions"][l]} for l in L},
            "claims": [{"mainsnak": {"snaktype": "value", "property": "P3", "datavalue": {"type": "string", "value": e["p3"]}},
                        "type": "statement", "rank": "normal"}]}
src = {}
for e in S["items"]:
    have = byp3.get(e["p3"], [])
    if len(have) > 1: sys.exit(f"STOPPED: {e['p3']} is on several items {have}")
    src[e["key"]] = have[0] if have else None
print("source items:", {k: v or "to create" for k, v in src.items()})

def todo_claims(ids):
    out = {}
    for it, d in D["items"].items():
        if it not in E: print("  gone from the repository, skipped:", it); continue
        if (E[it].get("claims") or {}).get("P72"): continue
        s = json.dumps(d["claims"], ensure_ascii=False)
        for k, ph in D["placeholders"].items(): s = s.replace(f'"{ph}"', f'"{ids[k]}"')
        out[it] = {"claims": json.loads(s)}
    return out
# rules, once, on everything (placeholder IDs for source items not yet created)
X = dict(E); tmp = {}
for e in S["items"]:
    k = e["key"]; tmp[k] = src[k] or D["placeholders"][k]
    if not src[k]: X = C.overlay(X, tmp[k], src_payload(e))
base = set(C.check(E)); pay = todo_claims(tmp)
for it, d in pay.items(): X = C.overlay(X, it, d)
new = [b for b in C.check(X) if b not in base]
if new: sys.exit("refused by the consistency rules: " + "; ".join(new[:10]))
print(f"items to edit {len(pay)} (of {len(D['items'])} in the dry run), statements {sum(len(d['claims']) for d in pay.values())}")
print(f"rules: everything passes ({len(E)} entities now)")
if "--apply" not in sys.argv: sys.exit("Dry run: nothing written.")

ok = set()
def h(s): return hashlib.sha256(s.encode()).hexdigest()
guard = api.guard
api.guard = lambda k: None if k.get("action") == "wbeditentity" and h(k["data"]) in ok else guard(k)
tok = api.login()
def send(summary, **k):
    for attempt in range(6):
        try: return api.call(True, token=tok, bot=1, **{"assert": "bot"}, action="wbeditentity", summary=summary, **k)
        except (SystemExit, OSError) as err:  # failed-save and timeouts are passing server failures
            if attempt == 5 or not any(w in str(err) for w in ("failed-save", "timed out", "Connection", "502", "503", "504")): raise
            print(f"  retry after: {str(err)[:80]}", flush=True); time.sleep(10 * (attempt + 1))
for e in S["items"]:
    if src[e["key"]]: continue
    data = json.dumps(src_payload(e), ensure_ascii=False)
    src[e["key"]] = send("Source for the canonization-status pass", new="item", data=data)["entity"]["id"]   # checked by the guard
    print("created", src[e["key"]], e["labels"]["it"], flush=True); time.sleep(1)
pay = todo_claims(src)   # real IDs now
for d in pay.values(): ok.add(h(json.dumps(d, ensure_ascii=False)))
n = 0
for it, d in pay.items():
    send("Canonization status (P72): the 2004 Roman Martyrology, and the acts in the Acta Apostolicae Sedis / Acta Sanctae Sedis",
         id=it, data=json.dumps(d, ensure_ascii=False))
    n += 1
    if n % 250 == 0: print(f"  {n}/{len(pay)}", flush=True)
    time.sleep(0.3)

# read back
time.sleep(3); F = {}; ks = list(pay)
for i in range(0, len(ks), 50): F.update(api.call(action="wbgetentities", ids="|".join(ks[i:i+50]), props="claims")["entities"])
def dv(d): v = d["value"]; return v["id"] if isinstance(v, dict) and "id" in v else (v["time"] + str(v["precision"]) if isinstance(v, dict) else v)
def norm(cl): return sorted(json.dumps([c["mainsnak"]["property"], c["rank"], dv(c["mainsnak"]["datavalue"]), sorted((p, [dv(x["datavalue"]) for x in v]) for p, v in c.get("qualifiers", {}).items()), sorted(json.dumps(sorted((p, [dv(x["datavalue"]) for x in v]) for p, v in r["snaks"].items())) for r in c.get("references", []))]) for c in cl)
bad = [it for it in ks if norm(F[it].get("claims", {}).get("P72", [])) != norm(pay[it]["claims"])]
print(f"written {n}; source items {src}; read back: wrong on {len(bad)} {bad[:10]}")
E = C.load(api); b = C.check(E); print(len(E), "entities;", len(b), "rules broken"); [print("BROKEN", x) for x in b]
