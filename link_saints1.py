#!/usr/bin/env python3
"""Links items to Italian Cathopedia articles one at a time, testing a FRESH rendering of each; unlinks at once if it fails."""
import json, sys, time, urllib.parse, urllib.request
from create_foundation import Api
LINKS = [('Q638', 'Apparizioni e altre manifestazioni mariane'), ('Q639', 'Basilica'), ('Q640', 'San Michele arcangelo'), ('Q641', 'San Gabriele arcangelo'), ('Q642', 'San Raffaele arcangelo'), ('Q643', 'Conversione di San Paolo'), ('Q644', 'Primato di Pietro'), ('Q654', 'Nostra Signora di Fatima'), ('Q656', 'Arcibasilica del Santissimo Salvatore e dei Santi Giovanni Battista ed Evangelista in Laterano (Roma)'), ('Q657', 'Basilica di Santa Maria Maggiore (Roma)'), ('Q658', 'Basilica di San Pietro in Vaticano'), ('Q659', 'Basilica di San Paolo fuori le Mura (Roma)'), ('Q660', 'Santissimo Nome di Gesù'), ('Q661', 'Conversione di San Paolo Apostolo'), ('Q662', 'Nostra Signora di Lourdes'), ('Q663', 'Cattedra di San Pietro Apostolo'), ('Q668', 'Visitazione della Beata Vergine Maria'), ('Q670', 'Santi Apostoli Pietro e Paolo'), ('Q672', 'Beata Vergine Maria del Monte Carmelo'), ('Q675', 'Beata Vergine Maria Regina'), ('Q677', 'Santissimo Nome della Beata Vergine Maria'), ('Q678', 'Beata Maria Vergine Addolorata'), ('Q682', 'Madonna del Rosario'), ('Q685', 'Dedicazione della Basilica Lateranense'), ('Q686', 'Dedicazione delle basiliche dei Santi Pietro e Paolo Apostoli'), ('Q687', 'Presentazione della Beata Vergine Maria'), ('Q689', 'Beata Vergine Maria di Loreto'), ('Q690', 'Nostra Signora di Guadalupe')]
api = Api(); B = {"assert": "bot"}
def it(post=False, **k):
    k["format"] = "json"; k.update({} if post else {"requestid": str(time.time())}); d = urllib.parse.urlencode(k); u = "https://it.cathopedia.org/w/api.php"
    return json.load(urllib.request.urlopen(urllib.request.Request(u if post else u + "?" + d, data=d.encode() if post else None, headers={"User-Agent": "wikibase-tools/1.0"}), timeout=120))
def source(t): return list(it(action="query", titles=t, prop="revisions", rvprop="content", rvslots="main")["query"]["pages"].values())[0]["revisions"][0]["slots"]["main"]["*"]
def fresh(t, text):
    """the article's own wikitext parsed anew (never the parser cache), plus a read of its own item"""
    r = it(True, action="parse", title=t, text=text + "\n{{#statements:P3}}", contentmodel="wikitext", prop="text|properties", disablelimitreport=1)
    if "error" in r: return False, r["error"].get("info", "")[:160], {}
    h = r["parse"]["text"]["*"]
    return True, len(h), {"wikibase_error": "wikibase-error" in h, "props": {p["name"]: p["*"] for p in r["parse"]["properties"] if p["name"].startswith("wikibase")}}
tok = api.login()
for q, t in LINKS:
    text = source(t); ok0, n0, _ = fresh(t, text)
    if not ok0: sys.exit(f"{t}: fails even before linking: {n0}")
    api.call(True, action="wbsetsitelink", id=q, linksite="itcathopedia", linktitle=t, token=tok, bot=1, summary="Link to the article", **B)
    time.sleep(4)
    ok, n, x = fresh(t, text)
    print(t, "| before", n0, "| linked, fresh:", ok, n, x)
    if not ok or x.get("wikibase_error"):
        api.call(True, action="wbsetsitelink", id=q, linksite="itcathopedia", token=tok, bot=1, summary="Link taken out: the article does not render", **B)
        sys.exit(f"UNDONE: {q} {t}")
    if "--one" in sys.argv: break
print("DONE")
