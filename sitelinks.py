#!/usr/bin/env python3
"""Links items of data.cathopedia.org to their Italian Cathopedia articles, one at a time, testing a FRESH rendering of
each article (its own wikitext parsed anew, never the parser cache) before and after the link.

Used by link_heresies.py and link_councils.py (link_articles.py and the other early link scripts keep their own code): each passes (item, article title, the item's expected Italian label).

- Dry run unless --apply: no login, no write.
- Before anything is written, every pair is checked against the live state: the item must have the expected Italian
  label, and either no it.cathopedia link or already this one; the article must not be linked to another item. A
  mismatch stops the run before the first write.
- A pair already linked is skipped. After each link, the article is rendered fresh; if it fails, or if the render
  cannot be done (a timeout, an interruption), the link is taken out, but only if it is still the one this run set,
  so the item returns to what it was before (no link). --one stops after the first pair processed."""
import json, sys, time, urllib.parse, urllib.request
from create_foundation import Api

SITE = "itcathopedia"
B = {"assert": "bot"}


def it(post=False, **k):
    k["format"] = "json"; k.update({} if post else {"requestid": str(time.time())}); d = urllib.parse.urlencode(k)
    u = "https://it.cathopedia.org/w/api.php"
    return json.load(urllib.request.urlopen(urllib.request.Request(u if post else u + "?" + d, data=d.encode() if post else None,
                                                                    headers={"User-Agent": "wikibase-tools/1.0"}), timeout=120))


def source(t):
    return list(it(action="query", titles=t, prop="revisions", rvprop="content", rvslots="main")["query"]["pages"].values())[0]["revisions"][0]["slots"]["main"]["*"]


def fresh(t, text):
    """the article's own wikitext parsed anew, plus a read of its own item: (ok, size or error, details)"""
    r = it(True, action="parse", title=t, text=text + "\n{{#statements:P3}}", contentmodel="wikitext", prop="text|properties", disablelimitreport=1)
    if "error" in r: return False, r["error"].get("info", "")[:160], {}
    h = r["parse"]["text"]["*"]
    return True, len(h), {"wikibase_error": "wikibase-error" in h,
                          "item": next((p["*"] for p in r["parse"]["properties"] if p["name"] == "wikibase_item"), None)}


def state(api, q):
    e = api.call(action="wbgetentities", ids=q, props="labels|sitelinks", languages="it")["entities"][q]
    return e.get("labels", {}).get("it", {}).get("value"), e.get("sitelinks", {}).get(SITE, {}).get("title")


def linked_to(api, t):
    r = api.call(action="wbgetentities", sites=SITE, titles=t, props="info")["entities"]
    return next((k for k in r if not k.startswith("-")), None)


def run(links):
    apply = "--apply" in sys.argv
    api = Api()
    todo = []
    for q, t, label in links:  # every pair is checked before the first write
        have_label, have_link = state(api, q)
        other = linked_to(api, t)
        if have_label != label:
            sys.exit(f"STOPPED: {q} is «{have_label}», not «{label}»; nothing written")
        if have_link not in (None, t):
            sys.exit(f"STOPPED: {q} is already linked to «{have_link}»; nothing written")
        if other not in (None, q):
            sys.exit(f"STOPPED: «{t}» is linked to {other}, not {q}; nothing written")
        if have_link == t:
            print(q, t, "already linked")
        else:
            todo.append((q, t))
    print("to link:", todo or "none")
    if not todo or not apply:
        sys.exit(0 if not todo else "Dry run: nothing written.")
    tok = api.login()
    for q, t in todo:
        text = source(t); ok0, n0, _ = fresh(t, text)
        if not ok0: sys.exit(f"{t}: fails even before linking: {n0}")
        api.call(True, action="wbsetsitelink", id=q, linksite=SITE, linktitle=t, token=tok, bot=1, summary="Link to the article", **B)
        try:
            time.sleep(4)
            ok, n, x = fresh(t, text)
            good = ok and not x.get("wikibase_error") and x.get("item") == q
            why = "" if good else f"render: {ok} {n} {x}"
        except (Exception, KeyboardInterrupt) as e:  # the render could not be checked: the link must not stay unverified
            good, why = False, f"render not checked: {e!r}"
        print(t, "| before", n0, "| linked:", "verified" if good else why)
        if not good:
            if state(api, q)[1] == t:  # only the link this run set, so the item goes back to having none
                api.call(True, action="wbsetsitelink", id=q, linksite=SITE, token=tok, bot=1, summary="Link taken out: the article does not render", **B)
                sys.exit(f"UNDONE: {q} {t} ({why})")
            sys.exit(f"STOPPED: {q} {t} ({why}); its link has changed since, so it was left as it is")
        if "--one" in sys.argv: break
    print("DONE")
