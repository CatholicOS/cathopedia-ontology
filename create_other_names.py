#!/usr/bin/env python3
"""«altro nome» (approved 2026-12-26): a monolingualtext property, P80, for the other bracketed forms the Roman
Martyrology prints beside a name that are not a secular name (see create_names.py): a nickname or alias (the
Vietnamese «Đoàn», «Nam»), the name in the person's own language («Vojtech», «Lorcan Ua Tuathail»), a former name
(«Zaida») (the Vietnamese titles «Cai» and «Án» are
not names and are left out of it, for a property of their own). Values as both editions print them, Italian from the
CEI edition (Q7944), Latin from the 2004 typical edition (Q962, put into the nominative), each citing its edition with
the person's own eulogy as locator. Dry run unless --apply."""
import json, sys, time, hashlib
import check_rules as C
from create_foundation import Api

PID = "P80"
L = ["it", "en", "la", "es", "fr", "de", "pt"]
LABELS = {"it": "altro nome", "en": "other name", "la": "aliud nomen", "es": "otro nombre", "fr": "autre nom",
          "de": "anderer Name", "pt": "outro nome"}
DESC = {
    "it": "un altro nome o appellativo con cui la fonte indica la persona (soprannome, nome nella sua lingua o nome precedente), nella lingua della fonte",
    "en": "another name or appellation by which the source refers to the person (nickname, name in their own language or former name), in the language of the source",
    "la": "aliud nomen vel appellatio qua fons personam designat (cognomentum, nomen lingua propria vel nomen prius), lingua fontis",
    "es": "otro nombre o apelativo con que la fuente designa a la persona (apodo, nombre en su lengua o nombre anterior), en la lengua de la fuente",
    "fr": "autre nom ou appellation par lequel la source désigne la personne (surnom, nom dans sa langue ou nom antérieur), dans la langue de la source",
    "de": "anderer Name oder Beiname, mit dem die Quelle die Person bezeichnet (Spitzname, Name in ihrer Sprache oder früherer Name), in der Sprache der Quelle",
    "pt": "outro nome ou apelativo com que a fonte designa a pessoa (alcunha, nome na sua língua ou nome anterior), na língua da fonte"}
SRC = {"it": "Q7944", "la": "Q962"}
# item, own eulogy, Latin value, Italian value (None: the CEI prints no bracket)
VALUES = [("Q1444", "0123-andreas-chong-hwa-gyong", "Tyong", "Tyong"),
          ("Q797", "0423-adalbertus-pragensis", "Vojtech", "Vojtech"),
          ("Q1489", "0126-eystein-erlandsson", "Eystein", None),
          ("Q5741", "0911-daniel-bancorensis", "Deiniol Wyn", "Deiniol Wyn"),
          ("Q6839", "1114-laurentius-o-toole", "Lorcan Ua Tuathail", "Lorcan Ua Tuathail"),
          ("Q5075", "0821-bernardus-et-socii", "Zaida", "Zaida"),
          ("Q6697", "1105-gomidas-keumurgian", "Cosmas de Carboniano", "Cosma da Carboniano"),
          ("Q5690", "0910-sebastianus-kimura-et-socii", "Bosio", "Bosio"),
          ("Q7016", "1126-thomas-dinh-viet-du-et-dominicus-nguyen-van-xuyen", "Đoàn", "Đoàn"),
          ("Q4681", "0801-dominicus-nguyen-van-hanh-et-bernardus-vu-van-due", "Diêu", "Diêu"),
          ("Q5079", "0821-iosephus-dang-dinh-vien", "Niên", "Niên"),
          ("Q4231", "0715-andreas-nguyen-kim-thong-nam", "Nam Thuông", "Nam Thuông"),
          ("Q4117", "0710-antonius-nguyen-huu-quynh-et-petrus-nguyen-khac-tu", "Nam", "Nam"),
          ("Q4172", "0712-agnes-le-thi-thanh", "Đê", "Đê")]

def item_snak(p, q): return {"snaktype": "value", "property": p, "datavalue": {"type": "wikibase-entityid", "value": {"entity-type": "item", "numeric-id": int(q[1:]), "id": q}}}
def str_snak(p, v): return {"snaktype": "value", "property": p, "datavalue": {"type": "string", "value": v}}
def name_st(lang, text, eul):
    return {"mainsnak": {"snaktype": "value", "property": PID, "datavalue": {"type": "monolingualtext", "value": {"text": text, "language": lang}}},
            "type": "statement", "rank": "normal",
            "references": [{"snaks": {"P4": [item_snak("P4", SRC[lang])], "P28": [str_snak("P28", "mr:" + eul)]}, "snaks-order": ["P4", "P28"]}]}
def have(e): return {(c["mainsnak"]["datavalue"]["value"]["language"], c["mainsnak"]["datavalue"]["value"]["text"])
                     for c in (e.get("claims") or {}).get(PID, []) if "datavalue" in c["mainsnak"]}

api = Api(); E = C.load(api)
if PID in E:
    lab = api.call(action="wbgetentities", ids=PID, props="labels")["entities"][PID]["labels"].get("it", {}).get("value")
    if lab != LABELS["it"]: sys.exit(f"STOPPED: {PID} exists as {lab!r}")
elif 1 + max(int(k[1:]) for k in E if k[0] == "P") != int(PID[1:]):
    sys.exit("STOPPED: the next property ID is not " + PID)
make = PID not in E
pay = {}
for q, eul, la, it in VALUES:
    cl = [name_st(lang, v, eul) for lang, v in (("la", la), ("it", it)) if v and (lang, v) not in have(E.get(q, {}))]
    if cl: pay[q] = {"claims": cl}
print("P80:", "to create" if make else "exists", ";", len(pay), "items,", sum(len(d["claims"]) for d in pay.values()), "values")
X = E
for q, d in pay.items(): X = C.overlay(X, q, d)
base = set(C.check(E)); bad = [b for b in C.check(X) if b not in base]
if bad: sys.exit("refused by the consistency rules: " + "; ".join(bad[:10]))
print("rules: everything passes")
if "--apply" not in sys.argv: sys.exit("Dry run: nothing written.")

ok = set(); guard = api.guard
api.guard = lambda k: None if k.get("action") == "wbeditentity" and hashlib.sha256(k["data"].encode()).hexdigest() in ok else guard(k)
tok = api.login()
def send(**k):
    ok.add(hashlib.sha256(k["data"].encode()).hexdigest())
    for attempt in range(6):
        try: return api.call(True, token=tok, bot=1, **{"assert": "bot"}, **k)
        except (SystemExit, OSError) as err:
            if attempt == 5 or not any(s in str(err) for s in ("failed-save", "timed out", "Connection", "unreachable", "502", "503", "504")): raise
            print("retry", attempt, k.get("id"), err, flush=True); time.sleep(10 * (attempt + 1))
if make:
    got = send(action="wbeditentity", new="property", summary="Other name: nicknames, native forms and former names the Roman Martyrology prints in brackets",
               data=json.dumps({"labels": {l: {"language": l, "value": LABELS[l]} for l in L},
                                "descriptions": {l: {"language": l, "value": DESC[l]} for l in L}, "datatype": "monolingualtext"}, ensure_ascii=False))["entity"]["id"]
    print("created", got)
    if got != PID: sys.exit(f"STOPPED: expected {PID}, got {got}")
    time.sleep(2)
for q, d in pay.items():
    send(action="wbeditentity", id=q, data=json.dumps(d, ensure_ascii=False),
         summary="Other name, as the Roman Martyrology prints it in brackets (CEI and 2004 Latin editions)")
    time.sleep(0.4)
time.sleep(3)
F = api.call(action="wbgetentities", ids="|".join(v[0] for v in VALUES), props="claims")["entities"]
wrong = [(q, lang, v) for q, eul, la, it in VALUES for lang, v in (("la", la), ("it", it)) if v and (lang, v) not in have(F[q])]
print("read back:", len(VALUES), "people, wrong or missing:", wrong)
