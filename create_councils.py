#!/usr/bin/env python3
"""The 21 ecumenical councils (doc13.md, revision 1, approved 2026-12-28).

1. P83 «ID COECDR del concilio», external-id: the council's draft `oec:` ID in the COECDR registry (CatholicOS/coecdr,
   data/councils.json). Only the identifiers are taken; the registry's prose is CC BY-NC-ND and is not copied.
2. Two source items for Joseph Lortz's history of the Church: the work (German original, Aschendorff) and the Spanish
   edition (Ediciones Cristiandad, Madrid 1982), P40 «edizione di» the work, as Q21 is of Q80.
3. The twelve councils with no item, P1 Q84, with labels and descriptions in seven languages after Q23 and Q28.
4. On all 21: P3 (Wikidata, each checked by its itwiki sitelink against the Cathopedia article), P83, and P30
   «avvenuto sotto», one per legitimate pope the council sat under, P29 «affermato», citing the Denzinger-Bannwart
   heading that opens the council's texts (Q21, "DB n, intestazione") or Lortz's Spanish edition by volume and section.
5. Q30 Florence: description «concilio ecumenico, 1438-1445» (DB: «Conc. FLORENTINUM 1438—1445»), and no P3, since
   Wikidata's Q321032 (itwiki «Concilio di Basilea, Ferrara e Firenze», 1431–1445) is Q79, which gets it.

Items are found by Italian label and description, and the property by its Italian label, so a rerun creates nothing
twice; creates are never retried. A statement already on an item (same property and value) is not sent again. The
rules are checked on the whole result before the first write, and by Api.guard on each write, against the live
repository at that moment. The read-back requires every planned statement to be live exactly as planned: value, evidence
(P29) and references, none missing, none extra and none twice. Dry run unless --apply; --verify runs only the read-back.
Article links are a separate step (link_councils.py); the closed class of the 21 goes into rules.json after this run."""
import collections, json, sys, time
from pathlib import Path
import check_rules as C
from create_foundation import Api

LOG = Path(__file__).resolve().with_name("create_councils.log")
L = ["it", "en", "la", "es", "fr", "de", "pt"]
AFF, DB = "Q35", "Q21"

PROP = {"labels": {"it": "ID COECDR del concilio", "en": "COECDR council ID", "la": "signum concilii in COECDR",
                   "es": "ID COECDR del concilio", "fr": "ID COECDR du concile", "de": "COECDR-Konzils-ID",
                   "pt": "ID COECDR do concílio"},
        "descriptions": {
            "it": "identificativo del concilio ecumenico nel registro COECDR (Catholic Digital Commons Foundation); provvisorio fino alla pubblicazione definitiva del registro",
            "en": "identifier of the ecumenical council in the COECDR registry (Catholic Digital Commons Foundation); provisional until the registry is definitively published",
            "la": "signum concilii oecumenici in indice COECDR (Catholic Digital Commons Foundation); ad tempus, donec index definitive edatur",
            "es": "identificador del concilio ecuménico en el registro COECDR (Catholic Digital Commons Foundation); provisional hasta la publicación definitiva del registro",
            "fr": "identifiant du concile œcuménique dans le registre COECDR (Catholic Digital Commons Foundation) ; provisoire jusqu’à la publication définitive du registre",
            "de": "Kennung des ökumenischen Konzils im COECDR-Register (Catholic Digital Commons Foundation); vorläufig bis zur endgültigen Veröffentlichung des Registers",
            "pt": "identificador do concílio ecuménico no registo COECDR (Catholic Digital Commons Foundation); provisório até à publicação definitiva do registo"}}

WORK_T = "Geschichte der Kirche in ideengeschichtlicher Betrachtung"
ED_T = "Historia de la Iglesia en la perspectiva de la historia del pensamiento"
SOURCES = {
  "work": {"labels": {l: WORK_T for l in L}, "descriptions": {
      "it": "storia della Chiesa di Joseph Lortz, edita da Aschendorff a Münster",
      "en": "history of the Church by Joseph Lortz, published by Aschendorff in Münster",
      "la": "historia Ecclesiae a Iosepho Lortz conscripta, Monasterii apud Aschendorff edita",
      "es": "historia de la Iglesia de Joseph Lortz, publicada por Aschendorff en Münster",
      "fr": "histoire de l’Église de Joseph Lortz, publiée par Aschendorff à Münster",
      "de": "Kirchengeschichte von Joseph Lortz, erschienen bei Aschendorff in Münster",
      "pt": "história da Igreja de Joseph Lortz, publicada por Aschendorff em Münster"}},
  "edition": {"labels": {l: ED_T for l in L}, "descriptions": {
      "it": "traduzione spagnola della 23ª edizione tedesca (1965) della storia della Chiesa di Joseph Lortz, Ediciones Cristiandad, Madrid 1982, 2 volumi (ISBN 84-7057-308-X)",
      "en": "Spanish translation of the 23rd German edition (1965) of Joseph Lortz's history of the Church, Ediciones Cristiandad, Madrid 1982, 2 volumes (ISBN 84-7057-308-X)",
      "la": "versio Hispanica editionis Germanicae XXIII (1965) historiae Ecclesiae Iosephi Lortz, Ediciones Cristiandad, Matriti 1982, voluminibus II (ISBN 84-7057-308-X)",
      "es": "traducción española de la 23.ª edición alemana (1965) de la historia de la Iglesia de Joseph Lortz, Ediciones Cristiandad, Madrid 1982, 2 volúmenes (ISBN 84-7057-308-X)",
      "fr": "traduction espagnole de la 23e édition allemande (1965) de l’histoire de l’Église de Joseph Lortz, Ediciones Cristiandad, Madrid 1982, 2 volumes (ISBN 84-7057-308-X)",
      "de": "spanische Übersetzung der 23. deutschen Auflage (1965) der Kirchengeschichte von Joseph Lortz, Ediciones Cristiandad, Madrid 1982, 2 Bände (ISBN 84-7057-308-X)",
      "pt": "tradução espanhola da 23.ª edição alemã (1965) da história da Igreja de Joseph Lortz, Ediciones Cristiandad, Madrid 1982, 2 volumes (ISBN 84-7057-308-X)"}}}

def desc(years):
    rng = "-" in years
    return {"it": f"concilio ecumenico, {years}", "en": f"ecumenical council, {years.replace('-', '–')}",
            "la": f"concilium oecumenicum {'annorum' if rng else 'anni'} {years}", "es": f"concilio ecuménico, {years}",
            "fr": f"concile œcuménique, {years}", "de": f"ökumenisches Konzil, {years.replace('-', '–')}",
            "pt": f"concílio ecuménico, {years}"}

# key: (labels it/en/la/es/fr/de/pt, years, aliases, Wikidata, COECDR); existing items are keyed by their QID
NEW = {
  "nicaea2": (["Concilio di Nicea II", "Second Council of Nicaea", "Concilium Nicaenum II", "Concilio de Nicea II", "Deuxième concile de Nicée", "Zweites Konzil von Nicäa", "Segundo Concílio de Niceia"], "787", {}, "Q187201", "oec:nicaea-ii"),
  "const4": (["Concilio di Costantinopoli IV", "Fourth Council of Constantinople", "Concilium Constantinopolitanum IV", "Concilio de Constantinopla IV", "Quatrième concile de Constantinople", "Viertes Konzil von Konstantinopel", "Quarto Concílio de Constantinopla"], "869-870", {}, "Q732816", "oec:constantinople-iv"),
  "lat1": (["Concilio Lateranense I", "First Lateran Council", "Concilium Lateranense I", "Concilio de Letrán I", "Premier concile du Latran", "Erstes Laterankonzil", "Primeiro Concílio de Latrão"], "1123", {}, "Q221729", "oec:lateran-i"),
  "lat2": (["Concilio Lateranense II", "Second Lateran Council", "Concilium Lateranense II", "Concilio de Letrán II", "Deuxième concile du Latran", "Zweites Laterankonzil", "Segundo Concílio de Latrão"], "1139", {}, "Q243702", "oec:lateran-ii"),
  "lat3": (["Concilio Lateranense III", "Third Lateran Council", "Concilium Lateranense III", "Concilio de Letrán III", "Troisième concile du Latran", "Drittes Laterankonzil", "Terceiro Concílio de Latrão"], "1179", {}, "Q338611", "oec:lateran-iii"),
  "lyon1": (["Concilio di Lione I", "First Council of Lyon", "Concilium Lugdunense I", "Concilio de Lyon I", "Premier concile de Lyon", "Erstes Konzil von Lyon", "Primeiro Concílio de Lyon"], "1245", {}, "Q831522", "oec:lyon-i"),
  "vienne": (["Concilio di Vienne", "Council of Vienne", "Concilium Viennense", "Concilio de Vienne", "Concile de Vienne", "Konzil von Vienne", "Concílio de Vienne"], "1311-1312", {}, "Q543076", "oec:vienne-i"),
  "constance": (["Concilio di Costanza", "Council of Constance", "Concilium Constantiense", "Concilio de Constanza", "Concile de Constance", "Konzil von Konstanz", "Concílio de Constança"], "1414-1418", {}, "Q154001", "oec:constance-i"),
  "lat5": (["Concilio Lateranense V", "Fifth Lateran Council", "Concilium Lateranense V", "Concilio de Letrán V", "Cinquième concile du Latran", "Fünftes Laterankonzil", "Quinto Concílio de Latrão"], "1512-1517", {}, "Q542845", "oec:lateran-v"),
  "trent": (["Concilio di Trento", "Council of Trent", "Concilium Tridentinum", "Concilio de Trento", "Concile de Trente", "Konzil von Trient", "Concílio de Trento"], "1545-1563", {"it": ["Concilio Tridentino"], "en": ["Tridentine Council"]}, "Q172991", "oec:trent-i"),
  "vat1": (["Concilio Vaticano I", "First Vatican Council", "Concilium Vaticanum I", "Concilio Vaticano I", "Premier concile du Vatican", "Erstes Vatikanisches Konzil", "Primeiro Concílio do Vaticano"], "1869-1870", {"la": ["Concilium Vaticanum"]}, "Q190857", "oec:vatican-i"),
  "vat2": (["Concilio Vaticano II", "Second Vatican Council", "Concilium Vaticanum II", "Concilio Vaticano II", "Deuxième concile du Vatican", "Zweites Vatikanisches Konzil", "Segundo Concílio do Vaticano"], "1962-1965", {"it": ["Vaticano II"], "en": ["Vatican II"]}, "Q169789", "oec:vatican-ii"),
}
OLD = {"Q23": ("Q133331", "oec:nicaea-i"), "Q24": ("Q179826", "oec:constantinople-i"), "Q25": ("Q184332", "oec:ephesus-i"),
       "Q26": ("Q170531", "oec:chalcedon-i"), "Q27": ("Q205227", "oec:constantinople-ii"), "Q156": ("Q208037", "oec:constantinople-iii"),
       "Q28": ("Q719992", "oec:lateran-iv"), "Q29": ("Q10951", "oec:lyon-ii"), "Q30": (None, "oec:florence-i")}
ARTICLE = {"Q23": "Concilio di Nicea I", "Q24": "Concilio di Costantinopoli I", "Q25": "Concilio di Efeso", "Q26": "Concilio di Calcedonia",
           "Q27": "Concilio di Costantinopoli II", "Q156": "Concilio di Costantinopoli III", "Q28": "Concilio Lateranense IV",
           "Q29": "Concilio di Lione II", "Q79": "Concilio di Basilea, Ferrara e Firenze", **{k: v[0][0] for k, v in NEW.items()}}
# council -> [(pope, source, locator)]; source "DB" is Q21, "ED" is the Lortz edition
P30 = {"Q23": [("Q1066", "DB", "DB 54, intestazione")], "Q24": [("Q1060", "DB", "DB 85, intestazione")],
       "Q25": [("Q4542", "DB", "DB 112, intestazione")], "Q26": [("Q1043", "DB", "DB 148, intestazione")],
       "Q27": [("Q7799", "DB", "DB 212, intestazione")], "Q156": [("Q1241", "DB", "DB 289, intestazione")],
       "nicaea2": [("Q7820", "DB", "DB 302, intestazione")], "const4": [("Q7827", "DB", "DB 336, intestazione")],
       "lat1": [("Q7874", "DB", "DB 359, intestazione")], "lat2": [("Q7876", "DB", "DB 364, intestazione")],
       "lat3": [("Q7881", "DB", "DB 400, intestazione")], "Q28": [("Q7558", "DB", "DB 428, intestazione")],
       "lyon1": [("Q7888", "DB", "DB, Index chronologicus: «INNOC. IV 1243—1254: Conc. LUGDUN. I 1245»")],
       "Q29": [("Q1247", "DB", "DB 460, intestazione")], "vienne": [("Q7899", "DB", "DB 471, intestazione")],
       "constance": [("Q7908", "ED", "vol. I, § 66"), ("Q7909", "DB", "DB 581, intestazione")],
       "Q30": [("Q7910", "DB", "DB 691, intestazione")],
       "lat5": [("Q7917", "ED", "vol. II, § 74"), ("Q7918", "DB", "DB 738, intestazione")],
       "trent": [("Q7921", "DB", "DB 782, intestazione"), ("Q7922", "ED", "vol. II, § 78"),
                 ("Q7925", "DB", "DB, Index chronologicus: «PIUS IV 1559—1565: Concilii conclusio»")],
       "vat1": [("Q1756", "DB", "DB 1781, intestazione")],
       "vat2": [("Q995", "ED", "vol. II, § 114"), ("Q842", "ED", "vol. II, § 108")]}
Q30_DESC = desc("1438-1445")
Q79_P3 = "Q321032"

def multi(d): return {l: {"language": l, "value": v} for l, v in d.items()}
def isnak(p, q): return {"snaktype": "value", "property": p, "datavalue": {"type": "wikibase-entityid", "value": {"entity-type": "item", "numeric-id": int(q[1:]), "id": q}}}
def ssnak(p, v): return {"snaktype": "value", "property": p, "datavalue": {"type": "string", "value": v}}
def sst(p, v): return {"mainsnak": ssnak(p, v), "type": "statement", "rank": "normal"}
def ist(p, q): return {"mainsnak": isnak(p, q), "type": "statement", "rank": "normal"}
def p30(pope, src, loc):
    return {**ist("P30", pope), "qualifiers": {"P29": [isnak("P29", AFF)]}, "qualifiers-order": ["P29"],
            "references": [{"snaks": {"P4": [isnak("P4", src)], "P28": [ssnak("P28", loc)]}, "snaks-order": ["P4", "P28"]}]}

api = Api(); E = C.load(api)
def search(text, kind="item"):
    """every page of wbsearchentities, so an existing exact match is never missed"""
    out, k = [], {}
    while True:
        r = api.call(action="wbsearchentities", search=text, language="it", type=kind, limit=50, **k)
        out += r["search"]
        if "search-continue" not in r: return out
        k = {"continue": r["search-continue"]}
def find(labels, d):
    for wait in (0, 5, 15):  # an item created by a run whose answer was lost may take a moment to reach the search
        time.sleep(wait)
        hits = [r["id"] for r in search(labels["it"]) if r.get("label") == labels["it"] and r.get("description") == d]
        if hits or "--apply" not in sys.argv: break
    if len(hits) > 1: sys.exit(f"STOPPED: {labels['it']!r} matches {hits}")
    return hits[0] if hits else None
pid = next((r["id"] for r in search(PROP["labels"]["it"], "property") if r.get("label") == PROP["labels"]["it"]), None)
q = {k: find(v["labels"], v["descriptions"]["it"]) for k, v in SOURCES.items()}
q.update({k: find(dict(zip(L, v[0])), desc(v[1])["it"]) for k, v in NEW.items()})
print("P83:", pid or "to create", "| found:", {k: v for k, v in q.items() if v} or "none", "| to create:", [k for k, v in q.items() if not v])

# Wikidata: every P3 must have its itwiki article named as the Cathopedia article (Q732816 covers 869-870 and 879-880)
import urllib.parse, urllib.request
wd = {**{k: v[3] for k, v in NEW.items()}, **{k: v[0] for k, v in OLD.items() if v[0]}, "Q79": Q79_P3}
u = "https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode({"action": "wbgetentities", "ids": "|".join(wd.values()), "props": "sitelinks", "sitefilter": "itwiki", "format": "json"})
W = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "wikibase-tools/1.0"}), timeout=60))["entities"]
bad = [(k, w, W[w].get("sitelinks", {}).get("itwiki", {}).get("title")) for k, w in wd.items()
       if W[w].get("sitelinks", {}).get("itwiki", {}).get("title") not in ((ARTICLE[k], "Concili di Costantinopoli dell'869-870 e dell'879-880") if k == "const4" else (ARTICLE[k],))]
if bad: sys.exit(f"STOPPED: Wikidata items whose itwiki article is not ours: {bad}")

def new_payload(k, ed, P):
    labels, years, al, w, oec = NEW[k]
    d = {"labels": multi(dict(zip(L, labels))), "descriptions": multi(desc(years)),
         "claims": [ist("P1", "Q84"), sst("P3", w), sst(P, oec)] + [p30(p, DB if s == "DB" else ed, loc) for p, s, loc in P30[k]]}
    if al: d["aliases"] = {l: [{"language": l, "value": a} for a in v] for l, v in al.items()}
    return d
def has(e, p, v):
    """a statement of p with the value v: a string (P3, P83) or an item ID"""
    def val(c):
        x = c["mainsnak"].get("datavalue", {}).get("value")
        return x.get("id") if isinstance(x, dict) else x
    return any(val(c) == v for c in (e.get("claims") or {}).get(p, []))
def old_payload(k, e, ed, P):
    """only what the item still lacks"""
    w, oec = OLD.get(k, (Q79_P3, None))
    cl = []
    if w and not has(e, "P3", w): cl.append(sst("P3", w))
    if oec and not has(e, P, oec): cl.append(sst(P, oec))
    cl += [p30(p, DB if s == "DB" else ed, loc) for p, s, loc in P30.get(k, []) if not has(e, "P30", p)]
    d = {"claims": cl} if cl else {}
    if k == "Q30" and any(e.get("descriptions", {}).get(l, {}).get("value") != v for l, v in Q30_DESC.items()):
        d["descriptions"] = multi(Q30_DESC)
    return d

# The whole plan, overlaid on the live repository, must pass the rules before anything is written.
P = pid or "P90083"
tmp = {k: v or f"Q{90200 + i}" for i, (k, v) in enumerate(q.items())}
X = E
if not pid: X = {**X, P: {"type": "property", "datatype": "external-id", "claims": {}}}
for k in SOURCES:
    if not q[k]: X = C.overlay(X, tmp[k], {"claims": [ist("P40", tmp["work"])] if k == "edition" else []})
for k in NEW:
    if not q[k]: X = C.overlay(X, tmp[k], new_payload(k, tmp["edition"], P))
full = api.call(action="wbgetentities", ids="|".join(list(OLD) + ["Q79"]), props="info|descriptions|claims")["entities"]
for k in list(OLD) + ["Q79"]:
    d = old_payload(k, full[k], tmp["edition"], P)
    if d.get("claims"): X = C.overlay(X, k, d)
base = set(C.check(E)); bad = [x for x in C.check(X) if x not in base]
if bad: sys.exit("refused by the consistency rules: " + "; ".join(bad[:10]))
todo = {k: old_payload(k, full[k], tmp["edition"], P) for k in list(OLD) + ["Q79"]}
print(f"to create: property {0 if pid else 1}, items {sum(1 for v in q.values() if not v)}; existing items to edit: "
      f"{sum(1 for d in todo.values() if d)} ({sum(len(d.get('claims', [])) for d in todo.values())} statements); rules: everything passes")
for k, d in todo.items():
    if d: print(" ", k, [c["mainsnak"]["property"] for c in d.get("claims", [])], "+ descriptions" if "descriptions" in d else "")
VERIFY = "--verify" in sys.argv  # read back only: any write that would still be needed stops the run
if "--apply" not in sys.argv and not VERIFY: sys.exit("Dry run: nothing written.")

tok = None if VERIFY else api.login()  # every write still goes through Api.guard, which checks it against the live repository as it is then
def log(line):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%dT%H:%M:%S ") + line + "\n"); f.flush(); __import__("os").fsync(f.fileno())
def send(**k):
    if VERIFY: sys.exit(f"--verify: a write is still needed ({k.get('summary')}); nothing written")
    return api.call(True, token=tok, bot=1, **{"assert": "bot"}, **k)  # never retried: a lost create must not repeat
if not pid:
    log("creating P83")
    pid = send(action="wbeditentity", new="property", data=json.dumps({"labels": multi(PROP["labels"]), "descriptions": multi(PROP["descriptions"]),
               "datatype": "external-id"}, ensure_ascii=False), summary="COECDR council ID (doc13)")["entity"]["id"]
    log(f"created {pid}"); print("created", pid)
    if pid != "P83": print(f"note: the property is {pid}, not P83")
for k in SOURCES:
    if q[k]: continue
    d = {"labels": multi(SOURCES[k]["labels"]), "descriptions": multi(SOURCES[k]["descriptions"])}
    if k == "edition": d["claims"] = [ist("P40", q["work"])]
    log(f"creating {k}"); q[k] = send(action="wbeditentity", new="item", data=json.dumps(d, ensure_ascii=False), summary="Source: Lortz, history of the Church")["entity"]["id"]
    log(f"created {k} {q[k]}"); print("created", q[k], ED_T if k == "edition" else WORK_T); time.sleep(1)
for k in NEW:
    if q[k]: continue
    log(f"creating {k}")
    q[k] = send(action="wbeditentity", new="item", data=json.dumps(new_payload(k, q["edition"], pid), ensure_ascii=False),
                summary="Ecumenical council (doc13): Wikidata, COECDR ID, the popes it sat under (DB 1911, Lortz)")["entity"]["id"]
    log(f"created {k} {q[k]}"); print("created", q[k], NEW[k][0][0]); time.sleep(1)
full = api.call(action="wbgetentities", ids="|".join(list(OLD) + ["Q79"]), props="info|descriptions|claims")["entities"]
for k in list(OLD) + ["Q79"]:
    d = old_payload(k, full[k], q["edition"], pid)
    if not d: continue
    log(f"editing {k}")
    send(action="wbeditentity", id=k, baserevid=full[k]["lastrevid"], data=json.dumps(d, ensure_ascii=False),
         summary="Ecumenical council (doc13): Wikidata, COECDR ID, the popes it sat under (DB 1911, Lortz)" if k != "Q79" else "Wikidata: Q321032 (itwiki: Concilio di Basilea, Ferrara e Firenze)")
    log(f"edited {k}"); print("edited", k); time.sleep(1)

time.sleep(3)
allq = [q[k] for k in NEW] + list(OLD)
F = api.call(action="wbgetentities", ids="|".join(allq + ["Q79", q["edition"]]), props="descriptions|claims")["entities"]
def shape(c):
    """a statement as value, P29 and references (each a set of property-value pairs), to compare with the plan"""
    def v(sn):
        x = sn.get("datavalue", {}).get("value"); return x.get("id") if isinstance(x, dict) else x
    return (v(c["mainsnak"]), tuple(sorted(v(sn) for sn in c.get("qualifiers", {}).get("P29", []))),
            frozenset(frozenset((p, v(sn)) for p, sns in r["snaks"].items() for sn in sns) for r in c.get("references", [])))
def live(e, p): return collections.Counter(shape(c) for c in e["claims"].get(p, []) if c.get("rank") != "deprecated")  # duplicates count
wrong = []
for k in list(NEW) + list(OLD):  # each statement as planned: value, evidence (P29) and references
    e = F[q.get(k, k)]
    w, oec = (NEW[k][3], NEW[k][4]) if k in NEW else OLD[k]
    want = [ist("P1", "Q84"), sst(pid, oec)] + ([sst("P3", w)] if w else []) + [p30(p, DB if s_ == "DB" else q["edition"], loc) for p, s_, loc in P30[k]]
    for p in {c["mainsnak"]["property"] for c in want}:  # exactly the planned statements: none missing, none extra
        if collections.Counter(shape(c) for c in want if c["mainsnak"]["property"] == p) != live(e, p): wrong.append(f"{k} {p}")
if F["Q30"]["descriptions"]["it"]["value"] != Q30_DESC["it"] or "P3" in F["Q30"]["claims"]: wrong.append("Q30")
if live(F[q["edition"]], "P40") != collections.Counter([shape(ist("P40", q["work"]))]): wrong.append("edition P40")
if live(F["Q79"], "P3") != collections.Counter([shape(sst("P3", Q79_P3))]): wrong.append("Q79 P3")
# the IDs the rules, the linker and the report are written against: these records, and no others, must be the ones found
FIXED = {"property": "P83", "work": "Q7972", "edition": "Q7973", **{k: f"Q{n}" for k, n in zip(NEW, range(7974, 7986))}}
wrong += [f"{k} is {v}, expected {FIXED[k]}" for k, v in {"property": pid, **q}.items() if v != FIXED[k]]
print("read back:", "all correct" if not wrong else f"WRONG {wrong}")
print(json.dumps({"property": pid, **q}))
if wrong: sys.exit(1)
