#!/usr/bin/env python3
"""Builds popes_all.json (2026-12-24): every Roman Pontiff of crpdr (seeded from the Holy See's table on vatican.va, Q7540)
that Cathopedia still lacks, and the «papa» type (P1 Q722) for the Popes already there as Martyrology persons.
argv[1]: crpdr data/pontiffs.json; argv[2]: Wikidata SPARQL result (P39 Q19546 with P1545 ordinal, labels in 7 languages);
argv[3]: match.json (crpdr id -> Wikidata id; crpdr id -> Cathopedia items with that P3).
Labels follow the 29 Popes of 2026-12-20 («Pio XII papa», «Pope Pius XII», «Pius XII papa», «Pío XII papa», «Pie XII pape»,
«Papst Pius XII.», «Pio XII papa»); descriptions «<secular name>, papa dal A al B» (the name only where crpdr gives one)."""
import json, re, sys, collections
L = ["it", "en", "la", "es", "fr", "de", "pt"]
CR = json.load(open(sys.argv[1], encoding="utf-8"))["entries"]
W = [{k: v["value"].replace("http://www.wikidata.org/entity/", "") for k, v in x.items()} for x in json.load(open(sys.argv[2]))["results"]["bindings"]]
M = json.load(open(sys.argv[3]))
wd = {}
for w in W: wd.setdefault(w["p"], w)
def name(l, w, e):
    s = (w.get("l_" + l) or "").strip()
    s = re.sub(r"^(papa|Papa|Pope|pope|Pape|pape|Papst|Papież)\s+", "", s); s = re.sub(r"\s+(papa|pape)$", "", s)
    return s
F = {"it": ("papa dal {a} al {b}", "papa dal {a}", "papa nel {a}", "papa tre volte tra il {a} e il {b}"),
     "en": ("pope from {a} to {b}", "pope since {a}", "pope in {a}", "pope three times between {a} and {b}"),
     "la": ("papa ab anno {a} ad {b}", "papa ab anno {a}", "papa anno {a}", "ter papa inter annos {a} et {b}"),
     "es": ("papa de {a} a {b}", "papa desde {a}", "papa en {a}", "papa tres veces entre {a} y {b}"),
     "fr": ("pape de {a} à {b}", "pape depuis {a}", "pape en {a}", "pape à trois reprises entre {a} et {b}"),
     "de": ("Papst von {a} bis {b}", "Papst seit {a}", "Papst im Jahr {a}", "dreimal Papst zwischen {a} und {b}"),
     "pt": ("papa de {a} a {b}", "papa desde {a}", "papa em {a}", "papa três vezes entre {a} e {b}")}
# the Holy See's English table gives a few names in English or with alternatives: the forms of their neighbours instead
FIX = {"Q58571": "Brunone di Carinzia", "Q178799": "Teofilatto dei conti di Tuscolo", "Q170654": "Guido di Borgogna",
       "Q58563": "Gebhard von Dollnstein-Hirschberg", "Q172916": "Pedro Julião", "Q227719": "Simon de Brie",
       "Q131587": "Giovanni Vincenzo Antonio Ganganelli"}
def yr(iso, raw): return int(iso[:4]) if iso else int(re.findall(r"\d{3,4}", raw or "")[-1])
out = {"languages": L, "create": [], "type": []}
for e in CR:
    q = M["per"][e["id"]]; w = wd[q]; nums = [pp["number"] for pp in e["pontificates"]]
    loc = "n. " + ", ".join(map(str, nums))
    if e["id"] in M["have"]:
        out["type"].append({"id": M["have"][e["id"]][0], "rp": e["id"], "loc": loc}); continue
    ps = e["pontificates"]; a = yr(ps[0].get("start") or ps[0].get("start_elected"), ps[0]["start_raw"])
    b = None if ps[-1]["end_raw"] is None else yr(ps[-1].get("end"), ps[-1]["end_raw"])
    k = 3 if len(ps) > 1 else 1 if b is None else 2 if a == b else 0
    sec = FIX.get(q, e["secular_name"])
    desc = {l: (f"{sec}, " if sec else "") + F[l][k].format(a=a, b=b) for l in L}
    desc = {l: v[0].upper() + v[1:] if not sec else v for l, v in desc.items()}
    n = {l: name(l, w, e) for l in L}; n["en"] = e["label_en"]
    n["la"] = e["name_la"] + (" " + e["roman"].upper() if e["roman"] and e["label_en"].split()[-1] == e["roman"].upper() else "")
    lab = {"it": f"{n['it']} papa", "en": f"Pope {n['en']}", "la": f"{n['la']} papa", "es": f"{n['es']} papa", "fr": f"{n['fr']} pape",
           "de": f"Papst {n['de']}", "pt": f"{n['pt']} papa"}
    out["create"].append({"rp": e["id"], "p3": q, "loc": loc, "labels": lab, "descriptions": desc})
json.dump(out, open("popes_all.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out["create"]), "to create;", len(out["type"]), "existing Popes to type")
