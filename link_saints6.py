#!/usr/bin/env python3
"""Links items to Italian Cathopedia articles one at a time, testing a FRESH rendering of each; unlinks at once if it fails."""
import json, sys, time, urllib.parse, urllib.request
from create_foundation import Api
LINKS = [('Q888', "Sant'Elisabetta del Portogallo"), ('Q889', "Sant'Antonio Maria Zaccaria"), ('Q890', 'Santa Maria Goretti'), ('Q891', "Sant'Agostino Zhao Rong"), ('Q892', 'San Benedetto da Norcia'), ('Q893', "Sant'Enrico II"), ('Q894', 'San Camillo De Lellis'), ('Q895', 'San Bonaventura da Bagnoregio'), ('Q896', "Sant'Apollinare di Ravenna"), ('Q897', 'San Lorenzo da Brindisi'), ('Q898', 'Santa Brigida di Svezia'), ('Q899', 'San Charbel Makhlouf'), ('Q900', 'San Pietro Crisologo'), ('Q901', "Sant'Ignazio di Loyola"), ('Q902', "Sant'Alfonso Maria de' Liguori"), ('Q903', "Sant'Eusebio di Vercelli"), ('Q904', 'San Pietro Giuliano Eymard'), ('Q905', 'San Giovanni Maria Vianney'), ('Q906', 'Papa Sisto II'), ('Q907', 'San Gaetano di Thiene'), ('Q908', 'San Domenico di Guzmán'), ('Q909', 'Santa Teresa Benedetta della Croce'), ('Q910', 'San Lorenzo'), ('Q911', "Santa Chiara d'Assisi"), ('Q912', 'Santa Giovanna Francesca de Chantal'), ('Q913', 'Papa Ponziano'), ('Q914', "Sant'Ippolito di Roma"), ('Q915', 'San Massimiliano Maria Kolbe'), ('Q916', "Santo Stefano d'Ungheria"), ('Q917', 'San Giovanni Eudes'), ('Q918', 'San Bernardo di Chiaravalle'), ('Q919', 'Papa Pio X'), ('Q920', 'Santa Rosa da Lima'), ('Q921', 'San Ludovico'), ('Q922', 'San Giuseppe Calasanzio'), ('Q923', 'Santa Monica'), ('Q924', "Sant'Agostino d'Ippona")]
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
