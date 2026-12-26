#!/usr/bin/env python3
"""Links items to Italian Cathopedia articles one at a time, testing a FRESH rendering of each; unlinks at once if it fails."""
import json, sys, time, urllib.parse, urllib.request
from create_foundation import Api
LINKS = [('Q828', "Sant'Atanasio il Grande"), ('Q829', "San Giovanni d'Avila"), ('Q832', 'San Pancrazio'), ('Q833', 'Papa Giovanni I'), ('Q834', 'San Bernardino da Siena'), ('Q835', 'San Cristoforo Magallanes'), ('Q836', 'Santa Rita da Cascia'), ('Q837', 'San Beda il Venerabile'), ('Q838', 'Papa Gregorio VII'), ('Q839', "Santa Maria Maddalena de' Pazzi"), ('Q840', 'San Filippo Neri'), ('Q841', "Sant'Agostino di Canterbury"), ('Q842', 'Papa Paolo VI'), ('Q843', 'San Giustino Martire'), ('Q846', 'San Carlo Lwanga'), ('Q847', 'San Bonifacio vescovo'), ('Q848', 'San Norberto di Magdeburgo'), ('Q850', "Sant'Antonio di Padova"), ('Q851', 'San Romualdo'), ('Q852', 'San Luigi Gonzaga'), ('Q853', 'San Paolino di Nola'), ('Q854', 'San Giovanni Fisher'), ('Q855', 'San Tommaso Moro'), ('Q856', 'San Cirillo di Alessandria'), ('Q857', "Sant'Ireneo di Lione"), ('Q873', 'Santi Marcellino e Pietro'), ('Q885', 'Santi Primi martiri della santa Chiesa di Roma')]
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
