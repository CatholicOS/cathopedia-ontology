#!/usr/bin/env python3
"""Builds martyrology_persons.json: the Martyrology persons not yet in Cathopedia (by P3), with labels (Wikidata; Latin fallback = the 2004 printed name),
formulaic descriptions (the eulogy days; Wikidata ID appended where label+description would repeat) and claims (P1 Q32 stated Q962|day for humans; P3)."""
import json, collections, unicodedata, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); CR = os.path.expanduser("~/development/CatholicOS_org/crmedr/data/")
N = lambda s: unicodedata.normalize("NFC", " ".join(s.split()))
HON = {"it": r"(?:San|Santo|Santa|Sant['’]|Beato|Beata|Beati|Venerabile)", "en": r"(?:Saint|St\.?|Blessed|Venerable)", "la": r"(?:Sanctus|Sancta|Beatus|Beata)",
       "es": r"(?:San|Santo|Santa|Beato|Beata)", "fr": r"(?:Saint|Sainte|Bienheureux|Bienheureuse)", "de": r"(?:Heiliger|Heilige|Sankt|Seliger|Selige|Hl\.|Sel\.)",
       "pt": r"(?:São|Santo|Santa|Beato|Beata)"}
STRIPPED = []
def H(l, s):
    t = re.sub(r"^(?:" + "|".join(HON.values()) + ")" + r"(?:\s+|(?<=['’]))(?=\S)", "", s)
    if s in ("Beato Angelico",): return s
    if t != s: STRIPPED.append((l, s, t))
    return t[0].upper() + t[1:] if t != s else t
L = "it en la es fr de pt".split()
W = json.load(open(HERE + "/martyrology_wd.json", encoding="utf-8"))
C = json.load(open(CR + "persons_commemorated.json", encoding="utf-8"))["items"]
PI = json.load(open(CR + "person_items.json", encoding="utf-8"))["persons"]
latin = {}
for eu, names in PI.items():
    for name, v in names.items():
        if v.get("wikidata") and v.get("status") in ("auto", "reviewed"): latin.setdefault(v["wikidata"], name)
MON = {"it": "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre",
       "en": "January February March April May June July August September October November December",
       "la": "ianuarii februarii martii aprilis maii iunii iulii augusti septembris octobris novembris decembris",
       "es": "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre",
       "fr": "janvier février mars avril mai juin juillet août septembre octobre novembre décembre",
       "de": "Januar Februar März April Mai Juni Juli August September Oktober November Dezember",
       "pt": "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro"}
MON = {l: s.split() for l, s in MON.items()}
HEAD = {"it": "Martirologio Romano, ", "en": "Roman Martyrology, ", "la": "Martyrologium Romanum, ", "es": "Martirologio romano, ",
        "fr": "Martyrologe romain, ", "de": "Römisches Martyrologium, ", "pt": "Martirológio Romano, "}
AND = {"it": " e ", "en": " and ", "la": " et ", "es": " y ", "fr": " et ", "de": " und ", "pt": " e "}
def day(l, md):
    m, d = int(md[:2]), int(md[2:])
    return {"it": f"{d} {MON['it'][m-1]}", "en": f"{d} {MON['en'][m-1]}", "la": f"{d} {MON['la'][m-1]}", "es": f"{d} de {MON['es'][m-1]}",
            "fr": f"{d} {MON['fr'][m-1]}", "de": f"{d}. {MON['de'][m-1]}", "pt": f"{d} de {MON['pt'][m-1]}"}[l]
def days(l, mds):
    x = [day(l, md) for md in mds]; s = x[0] if len(x) == 1 else ", ".join(x[:-1]) + AND[l] + x[-1]
    return ("die " if len(x) == 1 else "diebus ") + s if l == "la" else s
# already in Cathopedia without P3 (apostles, evangelists: Cathopedia item <- Wikidata item)
EXISTING = {"Q170": "Q33923", "Q171": "Q43399", "Q172": "Q43999", "Q173": "Q44015", "Q174": "Q43675", "Q175": "Q43982", "Q176": "Q43669", "Q177": "Q43600",
            "Q178": "Q3245490", "Q179": "Q43945", "Q180": "Q12871", "Q181": "Q44020", "Q183": "Q9200", "Q184": "Q185856", "Q185": "Q31966", "Q186": "Q128538"}
# Marian titles, mysteries and feasts: Cathopedia models them as Marian items, not persons
MARIAN = {"Q208542", "Q21532387", "Q719524", "Q691810", "Q1065053", "Q162691", "Q1358870", "Q501107", "Q1537037", "Q1196075", "Q54875", "Q1124234", "Q185606", "Q31877"}
P = []
for q, w in W.items():
    if q in MARIAN or q in EXISTING.values(): continue
    mds = sorted({e[3:7] for e in C[q]})
    lab = {l: H(l, N(w["labels"][l])) for l in L if l in w["labels"]}
    if "la" not in lab and q in latin: lab["la"] = N(latin[q])
    P.append({"wikidata": q, "days": mds, "eulogies": C[q], "human": True, "labels": lab,
              "descriptions": {l: HEAD[l] + days(l, mds) for l in L}, "cathopedia": w["P12288"]})
P.sort(key=lambda p: (p["days"][0], sorted(p["eulogies"])[0], p["wikidata"]))
# label+description must be unique per language: append the Wikidata ID to every language of a colliding person
seen = collections.Counter((l, p["labels"][l], p["descriptions"][l]) for p in P for l in p["labels"])
for p in P:
    if any(seen[(l, p["labels"][l], p["descriptions"][l])] > 1 for l in p["labels"]):
        p["descriptions"] = {l: f"{v} ({p['wikidata']})" for l, v in p["descriptions"].items()}; p["disambiguated"] = True
for p in P:
    loc = " ; ".join(f"Q962|{day('it', md)}" for md in p["days"])
    p["rows"] = ([["P1", "Q32", "stated", loc]] if p["human"] else []) + [["P3", "s:" + p["wikidata"], "", ""]]
assert all(p["labels"] for p in P)
json.dump({"languages": L, "persons": P}, open(HERE + "/martyrology_persons.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(STRIPPED), "honorifics stripped", [x for x in STRIPPED[:8]]); print(len(P), "persons;", sum(p.get("disambiguated", False) for p in P), "disambiguated;", 
      collections.Counter(p["days"][0][:2] for p in P))
