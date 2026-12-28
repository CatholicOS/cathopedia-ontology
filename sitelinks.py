#!/usr/bin/env python3
"""Links items of data.cathopedia.org to their Italian Cathopedia articles, one at a time, testing a FRESH rendering of
each article (its own wikitext parsed anew, never the parser cache) before and after the link.

Used by link_heresies.py and link_councils.py, each passing (item, article title, the item's expected Italian label);
link_articles.py and the other early link scripts keep their own code.

- Dry run unless --apply: no login, no write.
- Before anything is written, every pair is checked against the live state: the item must have the expected Italian
  label, and either no it.cathopedia link or already this one; the article must not be linked to another item. A
  mismatch stops the run before the first write.
- A pair already linked is not written again, but its article is rendered fresh too (a link from an earlier run may
  never have been checked); if that fails, the run stops and names it, without undoing a link it did not set.
- Both writes carry the item's revision as just checked (baserevid), so a concurrent edit makes them fail instead of
  being overwritten or removed. If a link write's answer is lost, the live item decides whether it went in; if no read shows the link within
  about a minute (a failed read counts as unknown, not as absence), the outcome is reported as unknown, and a rerun verifies any link that appears later.
- After each link, the article is fetched again and rendered fresh (so an edit made to it meanwhile is what is
  checked); if it fails, or the render cannot be done (a timeout, an
  interruption), the link is taken out, but only if it is still the one this run set, so the item returns to what it
  was before (no link); "UNDONE" is printed only once a read confirms it, and a read or write that fails along the
  way is reported as UNKNOWN, naming the item, for a rerun to check. --one stops after the first pair processed."""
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
    """the item's Italian label, its it.cathopedia link and its current revision"""
    e = api.call(action="wbgetentities", ids=q, props="info|labels|sitelinks", languages="it")["entities"][q]
    return e.get("labels", {}).get("it", {}).get("value"), e.get("sitelinks", {}).get(SITE, {}).get("title"), e["lastrevid"]


def verified(q, t):
    """(True, "") if the article, fetched now, renders fresh and reads item q; else (False, why). Never raises: a fetch
    that fails, a timeout or an interruption is a failed check."""
    try:
        ok, n, x = fresh(t, source(t))
        if ok and not x.get("wikibase_error") and x.get("item") == q: return True, ""
        return False, f"render: {ok} {n} {x}"
    except (Exception, KeyboardInterrupt) as e:
        return False, f"render not checked: {e!r}"


def read(api, q):
    """state(), or None when the read itself fails (a timeout, an API error): an unknown, never evidence of absence"""
    try:
        return state(api, q)
    except (Exception, SystemExit):
        return None


def live_link(api, q, t, waits=(4, 15, 45)):
    """True as soon as a read shows the link; False if no read did within the waits (some reads may have failed)"""
    for wait in waits:
        time.sleep(wait)
        r = read(api, q)
        if r and r[1] == t: return True
    return False


def undo(api, tok, q, t, why):
    """Take out the link this run set, guarded by the revision just read; every exit names the item and what is known."""
    try:
        r = read(api, q)
    except KeyboardInterrupt:
        r = None
    if r is None:
        sys.exit(f"UNKNOWN: {q} {t} ({why}); the item could not be read, so the link may still be set: a rerun checks it")
    if r[1] != t:
        sys.exit(f"STOPPED: {q} {t} ({why}); its link has changed since, so it was left as it is")
    try:
        api.call(True, action="wbsetsitelink", id=q, linksite=SITE, baserevid=r[2], token=tok, bot=1,
                 summary="Link taken out: the article does not render", **B)
    except SystemExit as e:  # refused (an edit conflict among others): nothing removed
        sys.exit(f"UNKNOWN: {q} {t} ({why}); taking the link out was refused ({e}): a rerun checks it")
    except (Exception, KeyboardInterrupt) as e:  # no answer: confirm before saying it was undone
        pass
    try:
        for wait in (0, 4, 15):
            time.sleep(wait)
            r = read(api, q)
            if r and r[1] is None: sys.exit(f"UNDONE: {q} {t} ({why})")
    except KeyboardInterrupt:  # interrupted while confirming: what is live is unknown
        pass
    sys.exit(f"UNKNOWN: {q} {t} ({why}); the link could not be confirmed as taken out: a rerun checks it")


def linked_to(api, t):
    r = api.call(action="wbgetentities", sites=SITE, titles=t, props="info")["entities"]
    return next((k for k in r if not k.startswith("-")), None)


def run(links):
    apply = "--apply" in sys.argv
    api = Api()
    todo, done = [], []
    for q, t, label in links:  # every pair is checked before the first write
        have_label, have_link, rev = state(api, q)
        other = linked_to(api, t)
        if have_label != label:
            sys.exit(f"STOPPED: {q} is «{have_label}», not «{label}»; nothing written")
        if have_link not in (None, t):
            sys.exit(f"STOPPED: {q} is already linked to «{have_link}»; nothing written")
        if other not in (None, q):
            sys.exit(f"STOPPED: «{t}» is linked to {other}, not {q}; nothing written")
        (done if have_link == t else todo).append((q, t, rev))
    # a link already in place (from an earlier run, perhaps one interrupted before its check) is verified too
    for q, t, _ in done:
        good, why = verified(q, t)
        print(q, t, "already linked:", "verified" if good else why)
        if not good:
            sys.exit(f"STOPPED: {q} {t} is linked but does not render ({why}); this run did not set it, so check it by hand")
    print("to link:", [(q, t) for q, t, _ in todo] or "none")
    if not todo or not apply:
        sys.exit(0 if not todo else "Dry run: nothing written.")
    tok = api.login()
    for q, t, rev in todo:
        try:
            ok0, n0, _ = fresh(t, source(t))
        except Exception as e:
            sys.exit(f"STOPPED: {t}: not fetched or rendered before linking ({e!r}); nothing written for it")
        if not ok0: sys.exit(f"{t}: fails even before linking: {n0}")
        try:  # baserevid: an edit made since the check is an edit conflict, never overwritten
            api.call(True, action="wbsetsitelink", id=q, linksite=SITE, linktitle=t, baserevid=rev, token=tok, bot=1, summary="Link to the article", **B)
        except SystemExit:  # the API refused it (an edit conflict among others): nothing of this pair was written
            raise
        except (Exception, KeyboardInterrupt) as e:  # no answer: the write may still commit, so the live item decides
            try:
                seen = live_link(api, q, t)
            except KeyboardInterrupt:  # interrupted while polling: still unknown
                seen = False
            if not seen:
                sys.exit(f"UNKNOWN: {q} {t}: the link write got no answer ({e!r}) and has not been seen live; it may still "
                         "appear: a rerun verifies it (or links it) and names it if its article does not render")
            print(q, t, f"the link write got no answer ({e!r}) but is live; checking it")
        try:  # the wait, the fetch and the render, all under recovery: the link must not stay unchecked
            time.sleep(4)
            good, why = verified(q, t)
        except KeyboardInterrupt as e:
            good, why = False, f"interrupted: {e!r}"
        print(t, "| before", n0, "| linked:", "verified" if good else why)
        if not good:
            undo(api, tok, q, t, why)
        if "--one" in sys.argv: break
    print("DONE")
