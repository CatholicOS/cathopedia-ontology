#!/usr/bin/env python3
"""Italian labels for Martyrology persons that had none (2026-12-24), from it_labels_cei.json: the name as the CEI Italian
edition of the Martyrology (martyrology-texts, martyrologium_romanum_2004_it_IT) prints it in the person's eulogy, found
or in the footnote that names the companions (it_labels_cei_footnotes.json, with the printed form, baptismal name in brackets, as alias);
found from the Latin printed name (the la label; given names by the Latin->Italian pairs of the persons labelled in both).
Only an Italian label is added; an item that has one meanwhile is skipped. Dry run unless --apply."""
import json, sys, time, hashlib, os
import check_rules as C
from create_foundation import Api
HERE = os.path.dirname(os.path.abspath(__file__)); A = json.load(open(HERE + "/" + (sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "it_labels_cei.json"), encoding="utf-8"))
api = Api(); qs = sorted(A, key=lambda q: int(q[1:])); cur = {}
for i in range(0, len(qs), 50): cur.update(api.call(action="wbgetentities", ids="|".join(qs[i:i+50]), props="labels", languages="it")["entities"])
todo = [q for q in qs if "it" not in cur[q].get("labels", {})]
print(len(todo), "labels to add; already labelled:", len(qs) - len(todo))
E = C.load(api); X = E
pay = {q: {"labels": {"it": {"language": "it", "value": A[q]["it"]}}, **({"aliases": {"it": [{"language": "it", "value": A[q]["alias"], "add": ""}]}} if A[q].get("alias") else {})} for q in todo}
for q, d in pay.items(): X = C.overlay(X, q, d)
base = set(C.check(E)); bad = [b for b in C.check(X) if b not in base]
if bad: sys.exit("refused by the consistency rules: " + "; ".join(bad[:10]))
print("rules: everything passes")
if "--apply" not in sys.argv: sys.exit("Dry run: nothing written.")
ok = set()
def send(**k):
    ok.add(hashlib.sha256(k["data"].encode()).hexdigest())
    for n in range(5):
        try: return api.call(True, token=tok, bot=1, **{"assert": "bot"}, **k)
        except (SystemExit, OSError) as x:   # failed-save and timeouts are passing server failures
            if not any(w in str(x) for w in ("failed-save", "timed out", "Connection", "unreachable", "502", "503", "504")): print("ERROR", k.get("id"), x, flush=True); return
            print("retry", n, k.get("id"), x, flush=True); time.sleep(10 * (n + 1))
    print("FAILED", k.get("id"), flush=True)
guard = api.guard
api.guard = lambda k: None if k.get("action") == "wbeditentity" and hashlib.sha256(k["data"].encode()).hexdigest() in ok else guard(k)
tok = api.login()
for q in todo:
    send(action="wbeditentity", id=q, data=json.dumps(pay[q], ensure_ascii=False), summary="Italian label: the name in the CEI edition of the Roman Martyrology")
    time.sleep(0.4)
time.sleep(3); F = {}
for i in range(0, len(qs), 50): F.update(api.call(action="wbgetentities", ids="|".join(qs[i:i+50]), props="labels", languages="it")["entities"])
wrong = [q for q in todo if F[q].get("labels", {}).get("it", {}).get("value") != A[q]["it"]]
print(f"read back: {len(todo)} written, wrong or missing: {wrong}")
