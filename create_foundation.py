#!/usr/bin/env python3
"""Creates the first items of data.cathopedia.org: Q1 to Q4, in order, from foundation.json. Default: dry run (no login, no write).

--apply: logs in as the bot, requires an empty repository, creates one item at a time and stops at the first unexpected ID or error.
Properties and statements are a later step, after the model is approved."""
import argparse, http.cookiejar, json, os, sys, urllib.parse, urllib.request, uuid
API = "https://data.cathopedia.org/w/api.php"
HERE = os.path.dirname(os.path.abspath(__file__))

class Api:
    def __init__(self):
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    def guard(self, k):
        """Refuses a write that would break rules.json, before it is sent."""
        a = k.get("action")
        if a == "wbcreateredirect":
            f = self.call(action="wbgetentities", ids=k["from"], props="labels|descriptions|aliases|claims|sitelinks")["entities"][k["from"]]
            if any(f.get(x) for x in ("labels", "descriptions", "aliases", "claims", "sitelinks")):
                raise SystemExit("refused: wbcreateredirect only from an entity already emptied with wbeditentity")
            return
        if a in ("wbcreateclaim", "wbsetclaim", "wbsetclaimvalue", "wbremoveclaims", "wbmergeitems", "wbcreateredirect", "wblremovesenses"):
            raise SystemExit(f"refused: {a} bypasses the consistency rules; use wbeditentity")
        if a != "wbeditentity" or API != "https://data.cathopedia.org/w/api.php":
            return
        d = json.loads(k.get("data", "{}"))
        if not d.get("claims") and not k.get("clear"):
            return
        if k.get("clear"):
            raise SystemExit("refused: clear bypasses the consistency rules")
        import check_rules as C
        E = C.load(self)
        new = [x for x in C.check(C.overlay(E, k.get("id", "NEW"), d)) if x not in set(C.check(E))]
        if new:
            raise SystemExit("refused by the consistency rules: " + "; ".join(new))
    def call(self, post=False, **k):
        k["format"] = "json"
        if post:
            self.guard(k)
        if not post:
            k["requestid"] = uuid.uuid4().hex  # a cache in front of the wiki repeats old answers for the same address
        d = urllib.parse.urlencode(k)
        r = urllib.request.Request(API if post else API + "?" + d, data=d.encode() if post else None,
                                   headers={"User-Agent": "wikibase-tools/1.0"})
        out = json.load(self.op.open(r, timeout=60))
        if "error" in out:
            raise SystemExit(f"API error: {out['error'].get('code')}: {out['error'].get('info', '')[:200]}")
        if post and API == "https://data.cathopedia.org/w/api.php" and k.get("action", "").startswith("wb"):
            import check_rules as C  # the written entities are read again at the next load of the cached repository
            try:
                for q in {k.get(x) for x in ("id", "from", "to", "fromid", "toid")} | {(out.get("entity") or {}).get("id")}:
                    C.mark_written(q)
            except (OSError, ValueError) as x:  # the write went through: report it, and drop the copy that missed it
                print(f"warning: the cached repository could not be marked ({x}); it is downloaded again next time", file=sys.stderr)
                try: C.forget()
                except OSError: pass
        return out
    def existing(self, ns):
        return [p["title"] for p in self.call(action="query", list="allpages", apnamespace=ns, aplimit=10)["query"]["allpages"]]
    def login(self):
        env = {}
        for line in open(os.path.expanduser("~/.config/cathopedia/bot.env"), encoding="utf-8"):
            k, _, v = line.strip().partition("=")
            env[k] = v.strip().strip("\"'")
        t = self.call(action="query", meta="tokens", type="login")["query"]["tokens"]["logintoken"]
        r = self.call(True, action="login", lgname=env["CATHOPEDIA_BOT_USER"], lgpassword=env["CATHOPEDIA_BOT_PASSWORD"], lgtoken=t)["login"]
        if r["result"] != "Success":
            raise SystemExit("login refused: " + r["result"])
        return self.call(action="query", meta="tokens")["query"]["tokens"]["csrftoken"]

def check(model):
    langs, seen = set(model["languages"]), set()
    for n, e in enumerate(model["items"], 1):
        assert e["id"] == f"Q{n}", f"{e['id']} is not Q{n}"
        assert set(e["labels"]) == langs and set(e["descriptions"]) == langs, f"{e['id']}: a language is missing"
        for l in langs:
            lab, des = e["labels"][l], e["descriptions"][l]
            assert lab == lab.strip() and des == des.strip() and 0 < len(lab) <= 250 and 0 < len(des) <= 250, f"{e['id']} {l}: text"
            assert lab != des and (l, lab, des) not in seen, f"{e['id']} {l}: label and description"
            seen.add((l, lab, des))
            al = e["aliases"].get(l, [])
            assert len(al) == len(set(al)) and lab not in al, f"{e['id']} {l}: aliases"

def entity(e):
    return {"labels": {l: {"language": l, "value": v} for l, v in e["labels"].items()},
            "descriptions": {l: {"language": l, "value": v} for l, v in e["descriptions"].items()},
            "aliases": {l: [{"language": l, "value": x} for x in v] for l, v in e["aliases"].items()}}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", metavar="WORD", help="the literal word CREATE-Q1-TO-Q4")
    a = ap.parse_args()
    model = json.load(open(os.path.join(HERE, "foundation.json"), encoding="utf-8"))
    check(model)
    api = Api()
    items, props = api.existing(120), api.existing(122)
    print(f"repository now: {len(items)} items, {len(props)} properties")
    for e in model["items"]:
        print(f"{'would create' if not a.apply else 'create'} {e['id']}: " + " | ".join(f"{l}: {e['labels'][l]}" for l in model["languages"]))
    if items:
        raise SystemExit(f"refused: the repository is not empty ({items[0]} …)")
    if not a.apply:
        print("Dry run: nothing written, no login.")
        return
    if a.apply != "CREATE-Q1-TO-Q4":
        raise SystemExit("refused: --apply needs the literal word CREATE-Q1-TO-Q4")
    token = api.login()
    for e in model["items"]:
        r = api.call(True, action="wbeditentity", new="item", data=json.dumps(entity(e), ensure_ascii=False), token=token,
                     bot=1, summary="Foundation items", **{"assert": "bot"})
        got = r["entity"]["id"]
        print("created", got)
        if got != e["id"]:
            raise SystemExit(f"STOPPED: expected {e['id']}, got {got}; nothing more is created")
    print("DONE")

if __name__ == "__main__":
    main()
