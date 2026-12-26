#!/usr/bin/env python3
"""Links items to Italian Cathopedia articles one at a time, testing a FRESH rendering of each; unlinks at once if it fails."""
import json, sys, time, urllib.parse, urllib.request
from create_foundation import Api
from create_foundation import HERE
_P = json.load(open(HERE + "/martyrology_persons.json", encoding="utf-8"))["persons"]
_C = {l.split("\t")[1]: l.split("\t")[0] for l in open(HERE + "/martyrology_persons_created.tsv", encoding="utf-8") if l.strip()}
LINKS = [(_C[p["wikidata"]], p["cathopedia"][0].replace("_", " ")) for p in _P if p["cathopedia"] and p["wikidata"] in _C]
api = Api(); B = {"assert": "bot"}
def plan():
    """keeps a link only when the page exists (redirects followed to the target) and no item already has it"""
    out = []
    for q, t in LINKS:
        r = it_q(t)
        if r is None: print("NO PAGE", q, t); continue
        x = api.call(action="wbgetentities", sites="itcathopedia", titles=r, props="info")["entities"]
        if any(k.startswith("Q") for k in x): print("ALREADY LINKED", q, r, list(x)); continue
        e = api.call(action="wbgetentities", ids=q, props="sitelinks")["entities"][q]
        if e.get("sitelinks"): continue
        out.append((q, r))
    return out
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
def it_q(t):
    p = list(it(action="query", titles=t, redirects=1)["query"]["pages"].values())[0]
    return None if "missing" in p or "invalid" in p else p["title"]
LINKS = plan(); print(len(LINKS), "to link")
if "--apply" not in sys.argv: sys.exit("Dry run")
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
