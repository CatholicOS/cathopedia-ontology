#!/usr/bin/env python3
"""Links items to Italian Cathopedia articles one at a time, testing a FRESH rendering of each; unlinks at once if it fails."""
import json, sys, time, urllib.parse, urllib.request
from create_foundation import Api
LINKS = [('Q378', 'Alleanza'), ('Q379', 'Anatema'), ('Q380', 'Autocoscienza di Gesù'), ('Q381', 'Canone di Vincenzo di Lérins'), ('Q382', 'Casta meretrix'), ('Q383', "Prove dell'esistenza di Dio"), ('Q384', 'Cinque vie'), ('Q385', 'Comunione trinitaria'), ('Q386', 'Condiscendenza'), ('Q387', 'Gerarchia delle verità'), ('Q388', 'Già e non ancora'), ('Q389', 'Indurimento'), ('Q390', 'Katéchon'), ('Q391', 'Kenosis'), ('Q392', 'Loci theologici'), ('Q393', 'Miracolo'), ('Q394', 'Mistero della Chiesa'), ('Q395', 'Mistero della fede'), ('Q396', 'Mistero (paganesimo)'), ('Q397', 'Monoteismo'), ('Q398', 'Enoteismo'), ('Q399', 'Novissimi'), ('Q400', 'Salvezza'), ('Q401', 'Teandrico'), ('Q402', 'Categoria:Novissimi'), ('Q403', 'Categoria:Miracoli'), ('Q404', 'Atto intrinsecamente cattivo'), ('Q405', 'Volontario indiretto'), ('Q406', 'Opzione fondamentale'), ('Q407', 'Restrizione mentale'), ('Q408', 'Libertà'), ('Q409', 'Innocente'), ('Q410', 'Onore'), ('Q411', "Comandamento dell'amore"), ('Q412', 'Prossimo'), ('Q413', 'Rinnegamento di sé'), ('Q414', 'Culto'), ('Q415', 'Voto di castità'), ('Q416', 'Discernimento'), ('Q417', 'Clericalismo'), ('Q418', 'Innamoramento'), ('Q419', 'Parresia'), ('Q420', 'Paura'), ('Q421', 'Oggi'), ('Q422', 'Nube'), ('Q423', 'Pentarchia'), ('Q424', 'Alumbrados'), ('Q425', 'Categoria:Discernimento'), ('Q426', 'Categoria:Voto di castità')]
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
