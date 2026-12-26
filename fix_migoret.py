#!/usr/bin/env python3
"""Q1416, François Migoret-Lamberdière (approved 2026-12-25). The preferred form is Angot's, Dictionnaire historique ... de la
Mayenne III, «Migoret-Lamberdière» (family and four members); the printed forms are kept as aliases: «Franciscus Migoret
Lambeardière» (brief of beatification, AAS 47 (1955) p. 448), «Franciscus Migoret Lambardière» (Notitiae 276-277 (1989);
Martyrologium Romanum 2004, 21 January, footnote), «Francesco Migoret Lambardière» (CEI 2004). Sources: crmedr edition note."""
import json, sys
from create_foundation import Api
d = {"labels": {"it": {"language": "it", "value": "Francesco Migoret-Lamberdière"},
                "en": {"language": "en", "value": "François Migoret-Lamberdière"}},
     "aliases": {"it": [{"language": "it", "value": "Francesco Migoret Lambardière", "add": ""}],
                 "la": [{"language": "la", "value": "Franciscus Migoret Lambardière", "add": ""},
                        {"language": "la", "value": "Franciscus Migoret Lambeardière", "add": ""}]}}
api = Api(); tok = api.login()
api.call(True, token=tok, bot=1, **{"assert": "bot"}, action="wbeditentity", id="Q1416", data=json.dumps(d, ensure_ascii=False),
         summary="Name: Migoret-Lamberdière (Angot, Dictionnaire de la Mayenne III); printed forms of 1955, 1989, 2004 as aliases")
v = api.call(action="wbgetentities", ids="Q1416", props="labels|aliases")["entities"]["Q1416"]
print({l: x["value"] for l, x in v["labels"].items()}); print({l: [a["value"] for a in x] for l, x in v["aliases"].items()})
