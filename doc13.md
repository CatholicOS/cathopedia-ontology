# The 21 ecumenical councils: draft for review

Revision 1, 28 December 2026.

## What exists now

On data.cathopedia.org, nine of the 21 councils are instances of Q84 «concilio ecumenico»:

- Q23 Nicaea I
- Q24 Constantinople I
- Q25 Ephesus
- Q26 Chalcedon
- Q27 Constantinople II
- Q156 Constantinople III
- Q28 Lateran IV
- Q29 Lyon II
- Q30 Florence

None of the nine has a Wikidata ID (P3) or any statement beyond its class.

Q79 «Concilio di Basilea, Ferrara e Firenze» has no class, and Q30 is part of it (P39). Twelve councils have no item, although each has an article on it.cathopedia.

## Sources

| Source | What it gives | How it is used |
|---|---|---|
| COECDR, `data/councils.json` (CatholicOS/coecdr) | The list of 21 and a draft `oec:` identifier for each | The identifiers only (P83). The registry is licensed CC BY-NC-ND 4.0, so none of its prose is copied. |
| Denzinger-Bannwart 1911, Q21 | A heading for each council up to Vatican I, with its years and its place in the sequence (for example «Conc. NICAENUM II 787 (oecum. VII)»), under the heading of the reigning pope | Years for the descriptions; references for P30 |
| J. Lortz, *Historia de la Iglesia en la perspectiva de la historia del pensamiento*, 2 vols., Ediciones Cristiandad, Madrid 1982 (2003 printing), translated from the 23rd German edition (Aschendorff 1965) | The popes Denzinger does not head: Julius II, Julius III, Gregory XII, John XXIII and Paul VI, and all of Vatican II | References for P30, cited by volume and section (§). The text layer has no printed page numbers, and Lortz's sections are the same in every edition. |
| Wikidata | Q-ids, each checked by its itwiki sitelink against the Cathopedia article title | P3 |

## 1. A new property: P83 «ID COECDR del concilio»

| | |
|---|---|
| Datatype | external-id |
| it | label «ID COECDR del concilio»; description «identificativo del concilio ecumenico nel registro COECDR (Catholic Digital Commons Foundation); provvisorio fino alla pubblicazione definitiva del registro» |
| en | label "COECDR council ID"; description "identifier of the ecumenical council in the COECDR registry (Catholic Digital Commons Foundation); provisional until the registry is definitively published" |
| Other languages | la, es, fr, de, pt, translating the same text |
| Formatter URL (P74) | None for now: the registry has no page for each council. One can be added later. |

If the registry changes its identifiers (from English-based to Latin-based, say), we update the 21 values.

## 2. The twelve new items

Each new item gets:

- P1 Q84;
- labels and descriptions in seven languages, following the pattern of Q23 and Q28: «concilio ecumenico, 787», "ecumenical council, 787", «concilium oecumenicum anni 787» (for a range, «annorum 1311-1312»);
- P3 and P83;
- P30;
- a link to its article, made with the usual fresh-render test.

The years are those of the Denzinger heading; Vatican II's come from Lortz.

| Council | it label | en label | Years | Wikidata | COECDR |
|---|---|---|---|---|---|
| Nicaea II | Concilio di Nicea II | Second Council of Nicaea | 787 | Q187201 | oec:nicaea-ii |
| Constantinople IV | Concilio di Costantinopoli IV | Fourth Council of Constantinople | 869-870 | Q732816 ¹ | oec:constantinople-iv |
| Lateran I | Concilio Lateranense I | First Lateran Council | 1123 | Q221729 | oec:lateran-i |
| Lateran II | Concilio Lateranense II | Second Lateran Council | 1139 | Q243702 | oec:lateran-ii |
| Lateran III | Concilio Lateranense III | Third Lateran Council | 1179 | Q338611 | oec:lateran-iii |
| Lyon I | Concilio di Lione I | First Council of Lyon | 1245 | Q831522 | oec:lyon-i |
| Vienne | Concilio di Vienne | Council of Vienne | 1311-1312 | Q543076 | oec:vienne-i |
| Constance | Concilio di Costanza | Council of Constance | 1414-1418 | Q154001 | oec:constance-i |
| Lateran V | Concilio Lateranense V | Fifth Lateran Council | 1512-1517 | Q542845 | oec:lateran-v |
| Trent | Concilio di Trento | Council of Trent | 1545-1563 | Q172991 | oec:trent-i |
| Vatican I | Concilio Vaticano I | First Vatican Council | 1869-1870 | Q190857 | oec:vatican-i |
| Vatican II | Concilio Vaticano II | Second Vatican Council | 1962-1965 | Q169789 | oec:vatican-ii |

¹ Q732816's Italian article covers both the synod of 869–870 and that of 879–880. The item itself is the council of 869–870 ("8th ecumenical council of the Catholic Church; held in Constantinople 869 to 870").

Labels in the other languages, in the order la / es / fr / de / pt:

- **Nicaea II:** Concilium Nicaenum II / Concilio de Nicea II / Deuxième concile de Nicée / Zweites Konzil von Nicäa / Segundo Concílio de Niceia
- **Constantinople IV:** Concilium Constantinopolitanum IV / Concilio de Constantinopla IV / Quatrième concile de Constantinople / Viertes Konzil von Konstantinopel / Quarto Concílio de Constantinopla
- **Lateran I:** Concilium Lateranense I / Concilio de Letrán I / Premier concile du Latran / Erstes Laterankonzil / Primeiro Concílio de Latrão
- **Lateran II and III:** the same pattern: II, Deuxième, Zweites, Segundo; III, Troisième, Drittes, Terceiro
- **Lyon I:** Concilium Lugdunense I / Concilio de Lyon I / Premier concile de Lyon / Erstes Konzil von Lyon / Primeiro Concílio de Lyon
- **Vienne:** Concilium Viennense / Concilio de Vienne / Concile de Vienne / Konzil von Vienne / Concílio de Vienne
- **Constance:** Concilium Constantiense / Concilio de Constanza / Concile de Constance / Konzil von Konstanz / Concílio de Constança
- **Lateran V:** Concilium Lateranense V / Concilio de Letrán V / Cinquième concile du Latran / Fünftes Laterankonzil / Quinto Concílio de Latrão
- **Trent:** Concilium Tridentinum / Concilio de Trento / Concile de Trente / Konzil von Trient / Concílio de Trento
- **Vatican I:** Concilium Vaticanum I / Concilio Vaticano I / Premier concile du Vatican / Erstes Vatikanisches Konzil / Primeiro Concílio do Vaticano
- **Vatican II:** Concilium Vaticanum II / Concilio Vaticano II / Deuxième concile du Vatican / Zweites Vatikanisches Konzil / Segundo Concílio do Vaticano

Aliases:

| Council | Aliases |
|---|---|
| Vatican I | la «Concilium Vaticanum» (Denzinger's heading) |
| Vatican II | it «Vaticano II», en "Vatican II" |
| Trent | it «Concilio Tridentino», en "Tridentine Council" |

## 3. The nine existing items

Each of the nine existing items gets P3, P83 and P30, as in the table in section 4.

The table below also covers Q79 and two smaller changes:

| Item | Change |
|---|---|
| Q30 Florence | Description becomes «concilio ecumenico, 1438-1445» in all seven languages, from Denzinger's «Conc. FLORENTINUM 1438—1445 (oecum. XVII)». It is now «XV secolo». |
| Q30 Florence | No P3. Wikidata's Q321032 has the Italian article «Concilio di Basilea, Ferrara e Firenze» and the dates 1431–1445, so it matches Q79, not Q30. |
| Q30 Florence | P83 oec:florence-i. COECDR also dates the council from 1431, but its note gives ecumenical status to the assembly Eugene IV moved to Ferrara and Florence, which is Q30. |
| Q79 | P3 Q321032. It stays without a class and without P83. |
| Q29 Lyon II | Linked to the article «Concilio di Lione II». |

## 4. P30 «avvenuto sotto», with references

P30 means "ruler or magistrate under whom the event took place; it marks the time, not responsibility". A council that lasted through several pontificates gets one P30 for each legitimate pope it sat under.

Each reference is P4 (the source) with P28 (the locator):

- For Denzinger, the locator is the heading that opens the council's texts, written "DB n, intestazione", where n is its first number.
- For Lortz, it is the volume and section.

| Council | P30 | Reference |
|---|---|---|
| Q23 Nicaea I | Q1066 Silvestro I | DB 54, intestazione |
| Q24 Constantinople I | Q1060 Damaso I | DB 85, intestazione |
| Q25 Ephesus | Q4542 Celestino I | DB 112, intestazione |
| Q26 Chalcedon | Q1043 Leone Magno | DB 148, intestazione |
| Q27 Constantinople II | Q7799 Vigilio | DB 212, intestazione |
| Q156 Constantinople III | Q1241 Agatone | DB 289, intestazione |
| Nicaea II | Q7820 Adriano I | DB 302, intestazione |
| Constantinople IV | Q7827 Adriano II | DB 336, intestazione |
| Lateran I | Q7874 Callisto II | DB 359, intestazione |
| Lateran II | Q7876 Innocenzo II | DB 364, intestazione |
| Lateran III | Q7881 Alessandro III | DB 400, intestazione |
| Q28 Lateran IV | Q7558 Innocenzo III | DB 428, intestazione |
| Lyon I | Q7888 Innocenzo IV | DB, Index chronologicus («INNOC. IV 1243—1254: Conc. LUGDUN. I 1245») |
| Q29 Lyon II | Q1247 Gregorio X | DB 460, intestazione |
| Vienne | Q7899 Clemente V | DB 471, intestazione |
| Constance | Q7908 Gregorio XII | Lortz vol. I, § 66 |
| Constance | Q7909 Martino V | DB 581, intestazione |
| Q30 Florence | Q7910 Eugenio IV | DB 691, intestazione |
| Lateran V | Q7917 Giulio II | Lortz vol. II, § 74 |
| Lateran V | Q7918 Leone X | DB 738, intestazione |
| Trent | Q7921 Paolo III | DB 782, intestazione |
| Trent | Q7922 Giulio III | Lortz vol. II, § 78 |
| Trent | Q7925 Pio IV | DB, Index chronologicus («PIUS IV 1559—1565: Concilii conclusio») |
| Vatican I | Q1756 Pio IX | DB 1781, intestazione |
| Vatican II | Q995 Giovanni XXIII | Lortz vol. II, § 114 |
| Vatican II | Q842 Paolo VI | Lortz vol. II, § 108 |

Notes on particular councils:

- **Constance.** COECDR gives Gregory XII as the reigning pope. Denzinger heads the council under Martin V. Lortz (vol. I, § 66) records that Gregory XII resigned once the council had agreed to be convoked anew in his name. The Pisan claimant John XXIII is not a legitimate pope (Lortz's own note), so he gets no P30.
- **Constantinople III.** Agatho died during the council, in January 681. P30 marks the time, so Agatho stands alone, as in Denzinger. Leo II, who confirmed the council, is a confirmation, not a time.

## 5. New source items for Lortz

These follow the pattern of Q80 and Q21:

- **The work,** «Geschichte der Kirche in ideengeschichtlicher Betrachtung»: Joseph Lortz's history of the Church; Aschendorff, Münster.
- **The edition,** «Historia de la Iglesia (Lortz, edizione spagnola)». It is the Spanish translation of the 23rd German edition (1965), Ediciones Cristiandad, Madrid 1982, 2 volumes, ISBN 84-7057-308-X. It gets P40 «edizione di», pointing to the work.

P70 «traduzione di» is reserved for liturgical books (Q1093), so the edition doesn't use it. Both items are added to the sources listed in the report.

## 6. The rules

These go in rules.json and its copy in OntologyRules:

```json
"closed_classes": [ …, {"class": "Q84", "name": "ecumenical council",
  "members": ["Q23","Q24","Q25","Q26","Q27","Q156", "<Nicaea II>", "<Constantinople IV>",
              "<Lateran I>", "<Lateran II>", "<Lateran III>", "Q28", "<Lyon I>", "Q29",
              "<Vienne>", "<Constance>", "Q30", "<Lateran V>", "<Trent>", "<Vatican I>", "<Vatican II>"],
  "size": 21, "complete": true} ],
"class_requires":          [ …, {"classes": ["Q84"], "property": "P83"} ],
"property_requires_class": [ …, {"properties": ["P83"], "classes": ["Q84"]} ]
```

The closed class does two things:

- it blocks a 22nd instance of Q84, on a new item or an existing one, in the guard and in the extension;
- because it is `complete`, the global check fails if any of the 21 loses its class.

The rules are added after the twelve items exist, since the closed class names them by their ids. A test case for a new instance of Q84 joins those in `OntologyRules/tests/run.php`.

## Order of work

1. Create P83.
2. Create the two Lortz source items.
3. Create the twelve councils.
4. Edit the nine existing items and Q79.
5. Link the twelve new articles and Q29's.
6. Read everything back.
7. Add the rules and tests.
8. Rebuild the reports.
9. Open a PR.

The whole plan is checked against the current rules before any write.
