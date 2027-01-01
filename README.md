# cathopedia-ontology

Scripts, approved drafts and consistency rules used to populate
[data.cathopedia.org](https://data.cathopedia.org/), the Wikibase repository of
[Cathopedia](https://it.cathopedia.org/), the Italian Catholic encyclopedia.

The repository holds the foundations of Catholic doctrine (God and the Trinity,
the sacraments, the virtues, Mary, the Church), the whole General Roman Calendar,
every person commemorated in the 2004 Roman Martyrology, and every Roman Pontiff.
The persons carry their canonization status, step by step, each with its date,
the conferring pope and the act as published in the *Acta Apostolicae Sedis*.

**Report:** [Cathopedia as data](https://catholicos.github.io/cathopedia-ontology/report/en/) in English, and
[Cathopedia in dati](https://catholicos.github.io/cathopedia-ontology/report/) in Italian (source: [`report/`](report/)),
describes what the repository contains, the method, the sources and what remains to be done.

## How the data were written

Each group of items was drafted with its sources, reviewed and approved by a
human editor, and only then written by the bot `CRMEDRBot`. Drafts and scripts
were prepared with the help of an AI model (Claude).

Every write script:

- runs as a **dry run** unless given `--apply`;
- overlays the planned changes on the live repository and runs the consistency
  rules (`check_rules.py`, `rules.json`) before writing; it refuses to write
  anything that breaks a rule;
- reads its writes back and reports any difference.

## Layout

| Path | What it is |
|---|---|
| `create_foundation.py` | The `Api` class (login, guarded `wbeditentity` calls) used by the other scripts |
| `check_rules.py`, `rules.json` | Consistency rules for the whole repository (closed classes, forbidden statements, allowed subjects and values of properties, qualifiers); `python3 check_rules.py` checks the live data. The repository is downloaded once into `report/cache/claims.json`; later loads read again only the entities `recentchanges` lists since, and those the scripts wrote |
| `test_rules.py` | Offline tests of the rules |
| `foundation*.json`, `draft*.txt`, `doc*.md`, `defs.tsv`, `support*.tsv` | Approved drafts: labels and descriptions in seven languages, statements and their sources |
| `create_*.py`, `enter_*.py`, `link_*.py`, `fix_*.py` | The scripts that wrote each group, in the order of their creation |
| `build_*.py` | Builders of the larger batches (Martyrology persons, canonization status, popes) |
| `OntologyRules/` | A small MediaWiki extension that applies the same rules to every save, manual edits included. Not installed yet. Its `rules.json` must be a copy of the root `rules.json` (the tests fail otherwise); it checks every rule kind except `max_subjects`, which needs a count over the whole repository. `php OntologyRules/tests/run.php report/cache/entities.json` runs its tests against a dump |
| `report/` | The public report: `fetch.py` downloads all entities; `build.py` computes every figure and fills `tpl.html` into `index.html` (Italian), `build.py en` fills `tpl.en.html` into `en/index.html` (English) |

## Running

Python 3, standard library only. Scripts that write log in with the bot
credentials read from `~/.config/cathopedia/bot.env`
(`CATHOPEDIA_BOT_USER`, `CATHOPEDIA_BOT_PASSWORD`); dry runs need no login.

```sh
python3 check_rules.py                 # check the live repository
cd report && python3 fetch.py && python3 build.py && python3 build.py en   # rebuild both reports
```

## Not included

Some working files are kept out of this repository because they contain
copyrighted text: Catechism paragraphs, liturgical norms, dumps of Cathopedia
articles, and names or passages extracted from the editions of the Roman
Martyrology (the 2004 Latin edition and the Italian edition of the CEI). The
scripts that read them are included. Caches and logs are left out too.

## Licence

- **Code** (`*.py`, the OntologyRules extension, the report builder):
  GPL-2.0-or-later, see [`LICENSE`](LICENSE).
- **Content** (the approved drafts and data tables, the rules' explanations,
  the report): CC BY-SA 4.0, see [`LICENSE-content`](LICENSE-content). The same
  content is published on data.cathopedia.org under CC BY-SA 3.0.
