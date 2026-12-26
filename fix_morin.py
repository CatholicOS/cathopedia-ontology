#!/usr/bin/env python3
"""Q1417, Bl. Julien-François Morin de la Girardière (approved 2026-12-25). The acts of beatification have «Iulianus
Franciscus Morin de la Girardière» (brief, AAS 47 (1955) p. 447; decrees pp. 465, 469; index); the 2004 Latin and CEI
footnotes print «Morvin de la Gérardière», kept as aliases. Sources: crmedr PR #315 edition note."""
import json
from create_foundation import Api
d = {"labels": {"la": {"language": "la", "value": "Iulianus Franciscus Morin de la Girardière"},
                "it": {"language": "it", "value": "Giuliano Francesco Morin de la Girardière"}},
     "aliases": {"la": [{"language": "la", "value": "Iulianus Franciscus Morvin de la Gérardière", "add": ""}],
                 "it": [{"language": "it", "value": "Giuliano Francesco Morvin de la Gérardière", "add": ""}]}}
api = Api(); tok = api.login()
api.call(True, token=tok, bot=1, **{"assert": "bot"}, action="wbeditentity", id="Q1417", data=json.dumps(d, ensure_ascii=False),
         summary="Name: Morin de la Girardière (AAS 47 (1955) 447, 465, 469); the 2004 printed form as an alias")
v = api.call(action="wbgetentities", ids="Q1417", props="labels|aliases")["entities"]["Q1417"]
print({l: x["value"] for l, x in v["labels"].items()}); print({l: [a["value"] for a in x] for l, x in v["aliases"].items()})
