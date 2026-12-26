#!/usr/bin/env python3
"""Widens Q727 abate's description to cover the Desert Fathers' "abba" (user, 2026-11-28). Dry run unless --apply."""
import json, sys
from create_foundation import Api
L = ["it", "en", "la", "es", "fr", "de", "pt"]
D = dict(zip(L, [
 "monaco che guida come padre una comunità di monaci, di norma eletto a capo di un monastero sui iuris secondo la regola; il titolo è dato anche ai padri del deserto",
 "a monk who leads a community of monks as a father, usually elected to head a monastery sui iuris according to the rule; the title is also given to the Desert Fathers",
 "monachus qui communitatem monachorum ut pater regit, plerumque electus ut monasterio sui iuris secundum regulam praesit; titulus etiam patribus deserti tribuitur",
 "monje que guía como padre una comunidad de monjes, por lo general elegido para presidir un monasterio sui iuris según la regla; el título se da también a los padres del desierto",
 "moine qui guide comme un père une communauté de moines, en général élu à la tête d’un monastère sui iuris selon la règle ; le titre est aussi donné aux Pères du désert",
 "Mönch, der eine Gemeinschaft von Mönchen als Vater leitet, in der Regel gewählt, um einem selbständigen Kloster nach der Regel vorzustehen; den Titel tragen auch die Wüstenväter",
 "monge que guia como pai uma comunidade de monges, em regra eleito para presidir a um mosteiro sui iuris segundo a regra; o título é dado também aos padres do deserto"]))
assert all(len(v) <= 250 for v in D.values())
api = Api()
cur = api.call(action="wbgetentities", ids="Q727", props="descriptions|labels")["entities"]["Q727"]
assert cur["labels"]["it"]["value"] == "abate"
for l in L: print(l, "|", cur["descriptions"][l]["value"], "\n   ->", D[l])
if "--apply" not in sys.argv: sys.exit("Dry run.")
tok = api.login()
api.call(True, action="wbeditentity", id="Q727", data=json.dumps({"descriptions": {l: {"language": l, "value": D[l]} for l in L}}, ensure_ascii=False), token=tok, bot=1, summary="Description: also the Desert Fathers' sense of abba", **{"assert": "bot"})
print("done")
