#!/usr/bin/env python3
"""Links items to Italian Cathopedia articles one at a time, testing a FRESH rendering of each; unlinks at once if it fails."""
import json, sys, time, urllib.parse, urllib.request
from create_foundation import Api
LINKS = [('Q966', 'Santi martiri coreani'), ('Q969', 'Santi martiri canadesi'), ('Q970', 'Papa Gregorio I'), ('Q971', 'Santa Teresa di Calcutta'), ('Q972', 'San Pietro Claver'), ('Q973', 'San Giovanni Crisostomo'), ('Q974', 'Papa Cornelio'), ('Q976', 'San Roberto Bellarmino'), ('Q977', "Sant'Ildegarda di Bingen"), ('Q978', 'San Gennaro'), ('Q979', "Sant'Andrea Kim Tae-gŏn"), ('Q981', 'San Pio da Pietrelcina'), ('Q984', "San Vincenzo de' Paoli"), ('Q985', 'San Venceslao'), ('Q986', 'San Lorenzo Ruiz'), ('Q987', 'San Girolamo'), ('Q988', 'Santa Teresa di Lisieux'), ('Q989', "San Francesco d'Assisi"), ('Q990', 'Santa Faustina Kowalska'), ('Q991', 'San Bruno di Colonia'), ('Q993', 'San Giovanni Leonardi'), ('Q994', 'San John Henry Newman'), ('Q995', 'Papa Giovanni XXIII'), ('Q996', 'Papa Callisto I'), ('Q997', "Santa Teresa d'Avila"), ('Q998', "Sant'Edvige di Andechs"), ('Q999', 'Santa Margherita Maria Alacoque'), ('Q1000', "Sant'Ignazio di Antiochia"), ('Q1001', 'San Giovanni di Brébeuf'), ('Q1002', "Sant'Isacco Jogues"), ('Q1003', 'San Paolo della Croce'), ('Q1004', 'Papa Giovanni Paolo II'), ('Q1005', 'San Giovanni da Capestrano'), ('Q1006', "Sant'Antonio María Claret y Clará"), ('Q1017', 'Santi Cosma e Damiano')]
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
