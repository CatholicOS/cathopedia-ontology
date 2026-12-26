#!/usr/bin/env python3
"""Links items to Italian Cathopedia articles one at a time, testing a FRESH rendering of each; unlinks at once if it fails."""
import json, sys, time, urllib.parse, urllib.request
from create_foundation import Api
LINKS = [('Q330', 'Dogmi mariani'), ('Q331', 'Attributi di Dio'), ('Q343', 'Storia del Cristianesimo'), ('Q346', 'Dottrina della Chiesa cattolica'), ('Q347', 'Categoria:Storia della Chiesa'), ('Q348', 'Categoria:Morale sessuale'), ('Q349', 'Categoria:Iniziazione cristiana'), ('Q350', 'Categoria:Dottrina della Chiesa cattolica'), ('Q351', 'Categoria:Dottrina cristiana'), ('Q352', 'Categoria:Teologia cristiana'), ('Q353', 'Angelo'), ('Q354', 'Angelo custode'), ('Q355', 'Serafino'), ('Q356', 'Diavolo'), ('Q357', 'Vizi capitali'), ('Q358', 'Superbia'), ('Q359', 'Avarizia'), ('Q360', 'Invidia'), ('Q361', 'Ira'), ('Q362', 'Lussuria'), ('Q363', 'Gola'), ('Q364', 'Accidia'), ('Q365', 'Ira santa'), ('Q366', 'Bestemmia contro lo Spirito Santo'), ('Q367', 'Peccati contro lo Spirito Santo'), ('Q368', 'Materia grave'), ('Q369', 'Pentimento'), ('Q370', 'Sobrietà'), ('Q371', 'Timore di Dio'), ('Q372', 'Odio'), ('Q373', 'Legittima difesa'), ('Q374', 'Giuramento'), ('Q375', 'Precetto festivo'), ('Q376', 'Categoria:Vizi capitali'), ('Q377', 'Categoria:Angeli')]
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
