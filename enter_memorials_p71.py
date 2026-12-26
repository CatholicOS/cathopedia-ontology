#!/usr/bin/env python3
"""P71 on the celebrations of saints: a celebration (P59) that «celebra» (P58) persons gets the eulogies of those persons
(their own P71) that fall on the celebration's day in the General Roman Calendar (LitCal month/day). A eulogy on another
day is the saint's dies natalis, not this celebration. Only adds. Dry run unless --apply; rules checked once."""
import json, sys, time, hashlib, urllib.request
import check_rules as C
from create_foundation import Api
ev = {e["event_key"]: e for e in json.load(urllib.request.urlopen(urllib.request.Request(
    "https://litcal.johnromanodorazio.com/api/dev/events", headers={"Accept-Language": "it"}), timeout=60))["litcal_events"]}
api = Api(); E = C.load(api)
def val(c): v = c["mainsnak"].get("datavalue", {}).get("value"); return v.get("id") if isinstance(v, dict) else v
def vals(k, p): return [val(c) for c in (E.get(k, {}).get("claims") or {}).get(p, [])]
pay, nodate, offday = {}, [], []
for k in E:
    keys = vals(k, "P59")
    if not keys or not k.startswith("Q"): continue
    e = next((ev[x] for x in keys if x in ev and ev[x].get("month") and ev[x].get("day")), None)
    if not e: nodate.append(k); continue
    md = f"{e['month']:02d}{e['day']:02d}"
    have = set(vals(k, "P71"))
    want = sorted({eu for t in vals(k, "P58") for eu in vals(t, "P71") if eu[3:7] == md} - have)
    if want: pay[k] = {"claims": [{"mainsnak": {"snaktype": "value", "property": "P71", "datavalue": {"type": "string", "value": v}},
                                   "type": "statement", "rank": "normal"} for v in want]}
    elif not have and any(vals(t, "P71") for t in vals(k, "P58")): offday.append(k)
print(f"{len(pay)} celebrations to edit, {sum(len(d['claims']) for d in pay.values())} values; {len(offday)} whose saints' eulogies fall on other days; {len(nodate)} without a fixed LitCal date")
for k in list(pay)[:8]: print("  ", k, [c["mainsnak"]["datavalue"]["value"] for c in pay[k]["claims"]])
X = E
for k, d in pay.items(): X = C.overlay(X, k, d)
new = [b for b in C.check(X) if b not in set(C.check(E))]
if new: sys.exit("refused by the consistency rules: " + "; ".join(new[:10]))
print("rules: everything passes")
if "--apply" not in sys.argv: sys.exit("Dry run: nothing written.")
ok = {hashlib.sha256(json.dumps(d, ensure_ascii=False).encode()).hexdigest() for d in pay.values()}
guard = api.guard
api.guard = lambda kw: None if kw.get("action") == "wbeditentity" and hashlib.sha256(kw["data"].encode()).hexdigest() in ok else guard(kw)
tok = api.login()
for k, d in pay.items():
    for attempt in range(6):
        try:
            api.call(True, token=tok, bot=1, **{"assert": "bot"}, action="wbeditentity", id=k, data=json.dumps(d, ensure_ascii=False),
                     summary="Eulogy of the Roman Martyrology (2004) for this celebration's saints, on its day (P71)"); break
        except (SystemExit, OSError) as err:
            if attempt == 5 or "failed-save" not in str(err): raise
            time.sleep(10 * (attempt + 1))
    time.sleep(0.4)
time.sleep(3); F = {}
ks = list(pay)
for i in range(0, len(ks), 50): F.update(api.call(action="wbgetentities", ids="|".join(ks[i:i+50]), props="claims")["entities"])
bad = [k for k in ks if not {c["mainsnak"]["datavalue"]["value"] for c in pay[k]["claims"]} <= {val(c) for c in F[k]["claims"].get("P71", [])}]
print(f"written {len(pay)}; read back wrong: {bad}")
