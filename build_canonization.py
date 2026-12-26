#!/usr/bin/env python3
"""Builds foundation47.json (canonization model, approved 2026-12-20) from the approved texts of the doc tab
"Martyrology persons" (section "Texts for approval: canonization status, eulogy link, Popes") and from crpdr.

argv[1]: the doc tab read as JSON (Claude Docs read result); argv[2]: crpdr data/pontiffs.json.
The Pope descriptions are given in the doc in Italian only, with the rule for the others; they are generated here
for all seven languages and the Italian one must equal the doc's."""
import html, json, re, sys
L = ["it", "en", "la", "es", "fr", "de", "pt"]
raw = open(sys.argv[1], encoding="utf-8").read(); raw = raw[raw.index('{"verdict"'):]
xml = json.JSONDecoder().raw_decode(raw)[0]["data"]["xml"]
xml = xml[xml.rfind("<paragraph", 0, xml.index("Texts for approval: canonization status")):]
txt = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s)).strip()
blocks = re.findall(r"<paragraph[^>]*>((?:(?!</paragraph>).)*)</paragraph>\s*(?:<list.*?</list>\s*)?<table[^>]*>(.*?)</table>", xml, re.S)
T = {}
for head, table in blocks:
    rows = [[txt(c) for c in re.findall(r"<cell[^>]*>(.*?)</cell>", r, re.S)] for r in re.findall(r"<row[^>]*>(.*?)</row>", table, re.S)]
    T[txt(head)] = rows
def lt(prefix):
    k = [h for h in T if h.startswith(prefix)]; assert len(k) == 1, (prefix, k)
    rows = T[k[0]]; assert rows[0][1:] == L, rows[0]
    d = {r[0]: dict(zip(L, r[1:])) for r in rows[1:]}; assert set(d) == {"label", "description"}, d.keys()
    return d["label"], d["description"]
def item(id_, prefix, **kw):
    lab, des = lt(prefix); return {"id": id_, "labels": lab, "descriptions": des, **kw}

props = [item("P71", "P71 «", datatype="external-id"),
         item("P72", "P72 «", datatype="wikibase-item", p3="P411"),
         item("P73", "P73 «", datatype="wikibase-item", p3="P1027"),
         item("P74", "P74 «", datatype="string", p3="P1630")]
relabel = item("P32", "P32 relabeled", p3="P585")
WD = {"Q7533": "Q869974", "Q7534": "Q51619", "Q7535": "Q2369287", "Q7536": "Q3464126", "Q7537": "Q123110154", "Q7538": "Q18344276"}
status = [item(q, q + " ", p3=w, p2=("Q7536" if q in ("Q7537", "Q7538") else None)) for q, w in WD.items()]
sources = [item("Q7539", "Q7539 ", p3="Q2013"), item("Q7540", "Q7540 ")]
for h in T:
    if h.startswith(("Q7533", "Q7537", "Q7538", "Q7539")): assert (re.search(r"· (Q\d+)", h) or [0, 0])[1] == {"Q7533": "Q869974", "Q7537": "Q123110154", "Q7538": "Q18344276", "Q7539": "Q2013"}[h[:5]], h

# Popes: the one table whose header row starts with "#"
pt = [rows for rows in T.values() if rows[0][0] == "#"]; assert len(pt) == 1
rows = pt[0]; assert rows[0] == ["#", "Wikidata", "crpdr"] + L + ["description (it)"], rows[0]
crp = {e["label_en"]: e for e in json.load(open(sys.argv[2], encoding="utf-8"))["entries"]}
F = {"it": ("{n}, papa dal {a} al {b}", "Papa dal {a} al {b}"), "en": ("{n}, pope from {a} to {b}", "Pope from {a} to {b}"),
     "la": ("{n}, papa ab anno {a} ad {b}", "Papa ab anno {a} ad {b}"), "es": ("{n}, papa de {a} a {b}", "Papa de {a} a {b}"),
     "fr": ("{n}, pape de {a} à {b}", "Pape de {a} à {b}"), "de": ("{n}, Papst von {a} bis {b}", "Papst von {a} bis {b}"),
     "pt": ("{n}, papa de {a} a {b}", "Papa de {a} a {b}")}
popes = []
for n, r in enumerate(rows[1:], 7541):
    q, wd, rp, *labs = r; doc_it = labs.pop()
    assert q == f"Q{n}", (q, n)
    en = labs[1]; assert en.startswith("Pope "); c = crp[en[5:]]
    assert len(c["pontificates"]) == 1, en
    pp = c["pontificates"][0]
    yr = lambda iso, rawv: int(iso[:4]) if iso else int(re.findall(r"\d{3,4}", rawv or "")[-1])
    a = yr(pp.get("start") or pp.get("start_elected"), pp["start_raw"]); b = yr(pp.get("end"), pp["end_raw"])
    m = re.fullmatch(r"(?:(.+), papa|Papa) dal (\d+) al (\d+)", doc_it); assert m and (int(m[2]), int(m[3])) == (a, b), (en, doc_it, a, b)
    name = m[1]   # the approved secular name (the doc's), not crpdr's current one
    if name != c["secular_name"]: print("note:", en, "approved name", repr(name), "crpdr now", repr(c["secular_name"]))
    desc = {l: (F[l][0].format(n=name, a=a, b=b) if name else F[l][1].format(a=a, b=b)) for l in L}
    assert desc["it"] == doc_it, (en, desc["it"], doc_it)
    popes.append({"id": q, "labels": dict(zip(L, labs)), "descriptions": desc, "p3": wd, "number": pp["number"]})
assert len(popes) == 29
out = {"languages": L, "properties": props, "relabel": relabel, "items": status + sources + popes,
       "formatter": {"P71": "https://romanmartyrology.com/e/$1", "P3": "https://www.wikidata.org/wiki/$1"}}
for e in props + [relabel] + out["items"]:
    assert set(e["labels"]) == set(e["descriptions"]) == set(L), e["id"]
    assert all(e["labels"][l] and e["descriptions"][l] and e["labels"][l] != e["descriptions"][l] and len(e["descriptions"][l]) <= 250 for l in L), e["id"]
json.dump(out, open("foundation47.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("written foundation47.json:", len(props), "properties, P32 relabel,", len(out["items"]), "items")
for p in popes: print(p["id"], p["p3"], p["labels"]["it"], "|", p["descriptions"]["en"], "| n.", p["number"])
