#!/usr/bin/env python3
"""Links items to Italian Cathopedia articles one at a time, testing a FRESH rendering of each; unlinks at once if it fails."""
import json, sys, time, urllib.parse, urllib.request
from create_foundation import Api
LINKS = [('Q263', 'Categoria:Teologia'), ('Q264', 'Categoria:Teologia dogmatica'), ('Q266', 'Categoria:Teologia fondamentale'), ('Q267', 'Categoria:Teologia spirituale'), ('Q268', 'Categoria:Antropologia teologica'), ('Q269', 'Categoria:Apologetica'), ('Q270', 'Categoria:Cristologia'), ('Q271', 'Categoria:Escatologia'), ('Q272', 'Categoria:Mariologia'), ('Q273', 'Categoria:Filosofia'), ('Q274', 'Categoria:Metafisica'), ('Q275', 'Categoria:Etica'), ('Q276', 'Categoria:Gnoseologia'), ('Q277', 'Categoria:Diritto canonico'), ('Q278', 'Categoria:Dio'), ('Q279', 'Categoria:Trinità'), ('Q280', 'Categoria:Spirito Santo'), ('Q281', 'Categoria:Gesù Cristo'), ('Q282', 'Categoria:Agnello di Dio'), ('Q283', 'Categoria:Passione di Gesù'), ('Q284', 'Categoria:Maria Vergine'), ('Q285', 'Categoria:Bibbia'), ('Q286', 'Categoria:Catechismo della Chiesa Cattolica'), ('Q287', 'Categoria:Rivelazione'), ('Q288', 'Categoria:Mistero'), ('Q289', 'Categoria:Chiesa'), ('Q290', 'Categoria:Fede'), ('Q291', 'Categoria:Grazia'), ('Q292', 'Categoria:Peccato'), ('Q293', 'Categoria:Doni dello Spirito Santo'), ('Q294', 'Categoria:Dieci comandamenti'), ('Q295', 'Categoria:Quinto comandamento'), ('Q296', 'Categoria:Battesimo'), ('Q297', 'Categoria:Eucaristia'), ('Q298', 'Categoria:Ordine Sacro'), ('Q299', 'Categoria:Matrimonio'), ('Q300', 'Categoria:Gerusalemme'), ('Q301', 'Categoria:Ponzio Pilato'), ('Q302', 'Categoria:San Pietro apostolo'), ('Q303', "Categoria:Sant'Andrea apostolo"), ('Q304', 'Categoria:San Giacomo il maggiore'), ('Q305', 'Categoria:San Giovanni evangelista'), ('Q306', 'Categoria:San Filippo apostolo'), ('Q307', 'Categoria:San Bartolomeo apostolo'), ('Q308', 'Categoria:San Tommaso apostolo'), ('Q309', 'Categoria:San Matteo'), ('Q310', 'Categoria:San Giacomo il Minore'), ('Q311', 'Categoria:San Giuda Taddeo'), ('Q312', 'Categoria:San Simone apostolo'), ('Q313', 'Categoria:Giuda Iscariota'), ('Q314', 'Categoria:San Paolo apostolo'), ('Q315', 'Categoria:San Barnaba'), ('Q316', 'Categoria:San Marco evangelista'), ('Q317', 'Categoria:San Luca evangelista'), ('Q318', 'Categoria:Virtù'), ('Q319', 'Categoria:Virtù teologali'), ('Q320', 'Categoria:Virtù cardinali'), ('Q321', 'Categoria:Sacramenti'), ('Q322', 'Categoria:Apostoli'), ('Q323', 'Categoria:Evangelisti'), ('Q324', 'Categoria:Concili ecumenici')]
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
