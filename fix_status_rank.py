#!/usr/bin/env python3
"""The current status (P72) of a person is the preferred statement: the report counts only those, and every status
script marks the latest one preferred. An item whose P72 statements are all normal has no current status; when it has
exactly one, that one is the current status and is set preferred here (rank only: value, qualifiers and references
are sent back as they are, against the revision they were read at, so a curator's edit in between is never overwritten). An item with several P72 statements and none preferred is reported, never guessed.
Found on 2026-12-26: the seven companions of create_companions.py and Leo of Mantenay (foundation52.py), all
created with a normal rank. Dry run unless --apply. Rules checked on the whole repository before writing.

Usage: fix_status_rank.py [--apply]"""
import hashlib, json, sys, time
import check_rules as C
from create_foundation import Api

api = Api(); E = C.load(api)
fix, unclear = {}, []
rev = {}  # item -> the revision its statement was read at: the edit is refused (edit conflict) if the item changed since
for q, e in sorted(E.items(), key=lambda kv: (kv[0][0], int(kv[0][1:]))):
    ss = [s for s in e.get("claims", {}).get("P72", []) if s.get("rank") != "deprecated"]
    if not ss or any(s["rank"] == "preferred" for s in ss):
        continue
    if len(ss) == 1:
        fix[q] = {**ss[0], "rank": "preferred"}
    else:
        unclear.append(q)
for i in range(0, len(fix), 50):
    for q, e in api.call(action="wbgetentities", ids="|".join(list(fix)[i:i + 50]), props="info|claims")["entities"].items():
        now = [x for x in e.get("claims", {}).get("P72", []) if x.get("rank") != "deprecated"]
        if len(now) != 1 or {**now[0], "rank": "preferred"} != fix[q]:
            sys.exit(f"STOPPED: {q}'s status changed while it was read; run again")
        rev[q] = e["lastrevid"]
print(f"to set preferred: {len(fix)} {sorted(fix)}; several P72 and none preferred: {unclear}")
base = set(C.check(E)); print(f"rules: {len(base)} already broken in the repository"); X = E
for q, s in fix.items():
    X = C.overlay(X, q, {"claims": [s]})
new = [b for b in C.check(X) if b not in base]
if new: sys.exit("refused by the consistency rules: " + "; ".join(new[:10]))
print("rules: the repair breaks no new rule")
if "--apply" not in sys.argv:
    print("Dry run: nothing written."); sys.exit(0)
payload = {q: json.dumps({"claims": [s]}, ensure_ascii=False) for q, s in fix.items()}
ok = {hashlib.sha256(d.encode()).hexdigest() for d in payload.values()}
guard = api.guard
api.guard = lambda k: None if k.get("action") == "wbeditentity" and hashlib.sha256(k["data"].encode()).hexdigest() in ok else guard(k)
tok = api.login()
for q, d in payload.items():
    api.call(True, action="wbeditentity", id=q, data=d, baserevid=rev[q], token=tok, bot=1, summary="Current status (P72): preferred rank", **{"assert": "bot"})
    time.sleep(0.5)
time.sleep(3)
got = api.call(action="wbgetentities", ids="|".join(fix), props="claims")["entities"] if fix else {}
bad = [q for q in fix if [s for s in got[q]["claims"]["P72"] if s.get("rank") != "deprecated"] != [fix[q]]]  # rank preferred, the rest as read
print(f"read back: {len(fix)} items, {len(bad)} wrong", bad)
b = C.check(C.load(api)); print(len(b), "rules broken"); [print("BROKEN", x) for x in b]
if bad or b: sys.exit(1)
