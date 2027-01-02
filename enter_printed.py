#!/usr/bin/env python3
"""P84 «testo come stampato» (issue #10): on each P76 statement, the person as the 2004 Latin (la) and the CEI Italian
(it) print them, from crmedr's marks (data/mentions.json: offsets into martyrology-texts). A mark is the person's whole
printed name, in its case: «Petri de Alcántara (Lauréntii) Villanueva Larráyoz». A P76 whose mark is missing in an
edition gets no value in that language. The statement keeps its ID, value, qualifiers and references.
Usage: enter_printed.py [--only Q1,Q2] [--apply]. Dry run unless --apply; --only limits the items. One edit every PAUSE
seconds at most: the wiki is a small one."""
import json, os, sys, time, unicodedata
import check_rules as C
from create_foundation import Api
HERE = os.path.dirname(os.path.abspath(__file__))
CRMEDR = os.path.join(HERE, "..", "crmedr"); TEXTS = os.path.join(HERE, "..", "martyrology-texts")
sys.path.insert(0, os.path.join(CRMEDR, "scripts"))
from pathlib import Path
import extract_mentions as M
PAUSE = 2
EDS = {"la": "martyrologium_romanum_2004", "it": "martyrologium_romanum_2004_it_IT"}

def printed_forms():
    """{person ID: {lang: printed}}, from the first mark of each person in each edition."""
    persons = json.load(open(os.path.join(CRMEDR, "data", "persons.json")))["editions"][EDS["la"]]
    mentions = json.load(open(os.path.join(CRMEDR, "data", "mentions.json")))["editions"]
    out = {}
    for lang, ed in EDS.items():
        texts, notes = M.load_edition(Path(TEXTS), ed)
        for e, ps in persons.items():
            marks = [m for m in mentions.get(ed, {}).get(e, []) if m["kind"] == "person"]
            for p in ps:
                m = next((m for m in marks if m["name"] == p["name"] and m.get("n") == p.get("n")
                          and m["where"] == p["where"]), None)
                if not m: continue
                src = texts.get(e) if m["where"] == "text" else (notes.get(e) or [None] * 99)[m["where"]["footnote"] - 1]
                if not src: continue
                b = src.encode("utf-16-le")
                # NFC, as the wiki stores it: the texts may write «ḥ» as h and a combining dot below
                out.setdefault(p["id"], {})[lang] = unicodedata.normalize("NFC", b[2 * m["start"]:2 * m["end"]].decode("utf-16-le"))
    return out

def texts(st):
    """{lang: text} of a statement's P84 values."""
    return {x["datavalue"]["value"]["language"]: x["datavalue"]["value"]["text"] for x in st.get("qualifiers", {}).get("P84", []) if x["snaktype"] == "value"}

def q84(lang, text): return {"snaktype": "value", "property": "P84", "datavalue": {"type": "monolingualtext", "value": {"text": text, "language": lang}}}

if __name__ == "__main__":
    only = next((a.split("=", 1)[1] if "=" in a else sys.argv[sys.argv.index(a) + 1] for a in sys.argv if a.startswith("--only")), None)
    only = set(only.split(",")) if only else None
    F = printed_forms()
    class Patient(Api):
        """Rides out the network dropping: a read, or an edit that sets the same values again, is safe to repeat."""
        def call(self, *a, **k):
            for n in range(8):
                try: return super().call(*a, **k)
                except OSError as x:  # URLError is an OSError
                    print("network:", x, "- retry", n + 1, flush=True); time.sleep(min(300, 15 * 2 ** n))
            raise SystemExit("the network stayed down")
    api = Patient(); E = C.load(api)
    plan = {}
    for q, e in E.items():
        if only and q not in only: continue
        for st in e.get("claims", {}).get("P76", []):
            pid = st["mainsnak"].get("datavalue", {}).get("value")
            want = F.get(pid, {})
            have = texts(st)
            merged = {**have, **want}  # a value in a language with no mark (added by hand) stays
            if want and merged != have: plan.setdefault(q, []).append((st["id"], pid, want, have))
    n = sum(len(v) for v in plan.values())
    print(f"{len(plan)} items, {n} P76 statements to qualify; persons with a printed form: {len(F)}")
    for q in list(plan)[:5]:
        for sid, pid, want, have in plan[q]: print(" ", q, pid, want, ("replacing " + str(have)) if have else "")
    if "--apply" not in sys.argv: sys.exit("Dry run: nothing written.")
    tok = api.login(); failed = []
    for q, sts in plan.items():
        e = api.call(action="wbgetentities", ids=q, props="claims|info")["entities"][q]
        claims, done = [], []
        for c in e["claims"].get("P76", []):
            s = next((s for s in sts if s[0] == c["id"]), None)
            if not s: continue
            if c["mainsnak"].get("datavalue", {}).get("value") != s[1]:  # the statement now names another person
                print(q, "SKIPPED", c["id"], "is now", c["mainsnak"].get("datavalue", {}).get("value"), "not", s[1], flush=True); continue
            merged = {**texts(c), **s[2]}
            c.setdefault("qualifiers", {})["P84"] = [q84(l, t) for l, t in merged.items()]
            order = c.get("qualifiers-order", [p for p in c["qualifiers"] if p != "P84"])
            c["qualifiers-order"] = [p for p in order if p != "P84"] + ["P84"]
            claims.append(c); done.append((c["id"], s[1], merged))
        if not claims: print(q, "nothing to write (the statements have gone)", flush=True); continue
        r = api.call(True, action="wbeditentity", id=q, data=json.dumps({"claims": claims}, ensure_ascii=False), token=tok,
                     baserevid=e["lastrevid"], bot=1, summary="P84 testo come stampato: the person as the 2004 Latin and the CEI print them (issue #10)", **{"assert": "bot"})
        back = {c["id"]: texts(c) for c in api.call(action="wbgetentities", ids=q, props="claims")["entities"][q]["claims"]["P76"]}
        bad = [pid for sid, pid, merged in done if back.get(sid) != merged]
        if bad: failed.append((q, bad))
        print(q, "rev", r["entity"]["lastrevid"], ("READ BACK DIFFERS: " + str(bad)) if bad else "ok", flush=True)
        time.sleep(PAUSE)
    if failed: sys.exit(f"{len(failed)} items read back otherwise: {failed}")
