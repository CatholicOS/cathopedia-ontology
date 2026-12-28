# Persons mentioned in the Martyrology: items and links (plan, revision 1, approved 2026-12-28)

## 1. Where things stand

crmedr records 8,795 persons in the eulogies of the *Martyrologium Romanum* (2004), in the text or in a footnote. On data.cathopedia.org each one is linked to romanmartyrology.com through its person ID (P76, formatter `https://romanmartyrology.com/e/$1`), with the qualifiers P77 «citato in» (text or note) and P82 «ruolo nell'elogio» (commemorated or mentioned).

| | Text | Footnotes | With a P76 |
|---|---|---|---|
| Commemorated | 5,749 | 1,392 | all 7,141 |
| Mentioned | 1,640 | 14 | 735 |

There are 919 mentioned persons without a P76. The ID sits on the person's item, and these persons have no item on Cathopedia:

- 883 mentions with a Wikidata item, **288 distinct people**, mostly persecuting emperors, kings, governors and heretics. Diocletian alone is mentioned 71 times.
- 36 mentions with no Wikidata item (§ 5).

No rule stands in the way. P76 has no class restriction: 17 items already carry it without being persons (feasts, Marian titles, the archangels), and 45 have no P72 status. The plain person class already exists: **Q32 «persona umana»**, of which the saints are instances too.

## 2. The 288: one item each

### What goes on each item

- **P1** Q32.
- **P3** its Wikidata QID.
- **One P76 for each of its mentions**, each with P77 (Q7942 testo, or Q7943 nota) and P82 Q7956 (mentioned). Existing P76 statements carry no reference, so these won't either.
- **No P72**, since these people have no canonical status.

### Labels and descriptions

- **Italian label:** taken from Wikidata. 264 of the 288 have an Italian label; for the other 24 the English or Latin label is used, and these are listed for review.
- **Descriptions:** copied from Wikidata (CC0). Where Wikidata has no Italian description, it is «persona citata nel Martirologio Romano».

Label and description together must be unique on the wiki. The script checks this before writing.

### People who are already there

I matched the 288 against every Cathopedia label and alias and found 42 name collisions. All but one are different people with the same name, for example the 16 May martyr Diocleziano (Q3152) and the emperor. The one real duplicate:

- **Q182 «Giuda Iscariota»** (Q32, one of the Twelve, no P3). It gets P3 Q81018 and its P76 statement, and no new item is created.

The script lists the collisions again before writing and stops on any it hasn't been told about.

### Biblical figures

22 of the 288 are biblical figures, for example Zebedee, Clopas, Jesse, Herodias, Hezekiah and Adam. They are persons, so they get Q32 like the rest.

### A fix in crmedr first

The QID for Ananias in Pusicius's eulogy, `mr:0418-pusicius-persidis/ananias`, is Q141980786, which now redirects to Q59562131. This is a crmedr fix: `check_redirects.py`, then a PR. The Cathopedia item will use Q59562131.

## 3. Rules

None needed. P76's qualifiers (P77 and P82, exactly one each) are already enforced. Restricting P76 to Q32 is not possible, because of the 17 items listed in § 1.

## 4. How it runs

There are two scripts, run in this order.

1. **`create_mentioned.py` creates the items** (labels, descriptions, P1 and P3) and gives Q182 its P3. It follows create_martyrology_persons2.py:
   - the whole plan is checked against the rules first, and only the payloads that passed are sent;
   - existing items are found by their P3;
   - a create is never retried after its answer is lost;
   - its read-back compares the labels, descriptions, P1 and P3 of every item, pending or a target of an earlier run (from `create_mentioned_cohort.json`, tracked and written before the first write; `--verify` stops without it), including rank;
   - `--verify` runs the read-back only.
2. **`create_person_roles.py --apply` adds the P76 statements**, each with P77 and P82 Q7956. It finds the items by their P3, and its read-back requires every P76, P77 and P82 to be as crmedr gives them.

Then the report is rebuilt. The count of mentioned persons with a P76 should be 735 + 903 + 6 = 1,644: the 883 IDs of § 2, the 20 of § 5 and the 6 of § 8, whose P76 `create_mentioned.py` writes itself. The rules check should pass. (Before § 8 the result was 1,638.)

**Later, optional:** 224 of the 288 have an Italian Wikipedia article. Where it.cathopedia has an article of the same title, a separate run of `sitelinks.py` can link it, after you've reviewed the list.

## 5. The 36 without a Wikidata item

crmedr already researched each of these and marked it unresolved, with a curator's note. They fall into two groups.

### A. Known only from the eulogy or its passio (26)

These could get a Wikidata item:

- **Governors and officials:** Asclepiodotus (Amasea), Marcianus (Anazarbus), Priscillianus (Nicaea), Rufinus (Carthage), Lysias, Perennius (Iconium), Magnus (Antioch in Pisidia), Diogenianus (Seville), Antipater (Cyzicus), Seleucus (Cilicia), Priscus (Chalcedon), Sabinus, Maximus (Sebaste), Felix (Ancyra).
- **Others:**
  - Iustinus (Corinth), a successor;
  - Lucilla (Rome);
  - Winegardus, a local lord;
  - Gualterius, Theobald's companion;
  - Gratianus, the "tyrant" in Damasus's epigram;
  - Iacobus, "Judas of James" in Luke 6:16.
- **Fathers of martyrs:** Franciscus Dias iunior (Uruaçu, 1645), and Balži, Xodianin, K'uraži, Dimbalac and Ieremias (Armenia, 1895).

On Wikidata, each would be an instance of human (Q5), with labels in English, Italian and Latin. The description would say who they are and where they are named, for example "governor of Amasea in the passio of Cleonicus and Eutropius". P1343 "described by source" would point to the Roman Martyrology.

That meets Wikidata's notability criterion 2: a clearly identifiable person described in serious, public sources. The six fathers are the thinnest case, since each is known only as a father; you may prefer to leave them out. After the Wikidata items exist:

1. crmedr's `person_items.json` gets the QIDs and the curator notes are updated (a PR);
2. the Cathopedia items are created as in § 2.

### B. Identity not settled (10)

These should not get a new Wikidata item. An item exists for each candidate, so a new one could duplicate a real person:

- Ioannes (Pope John, for Bruno of Querfurt);
- Arrianus (Arianus of Antinoë?);
- Pontianus (of Spoleto, or the Pope?);
- Crocus (which Chrocus?);
- Maximianus (Galerius or Maximinus Daia?);
- Henricus Germanicus (a blend of Henry of Moravia and Herman the German);
- Aemilianus (Mussius Aemilianus?);
- Childebertus (Childebert II, or Chilperic I?);
- Servilius Paulus (Sergius Paullus?);
- Candace (a title, not a name).

They stay unlinked until each identity is settled, and crmedr's notes give the evidence.

## 6. Decisions for you

1. **The 288:** create them on Cathopedia as in § 2, with the Judas fix on Q182.
2. **The crmedr fix:** the Ananias redirect.
3. **Group A on Wikidata:** create the 26 items from your account, or the 20 without the fathers.
4. **Group B:** leave them unlinked.

## 7. Done (2026-12-28)

Decided: 1 and 2 yes; 3, the 20 without the fathers; 4, left unlinked.

- **crmedr:** PR 322 (Ananias: Q141980786 merged into Q59562131) is merged. PR 323 records the 20 new Wikidata items in `person_items.json`.
- **Wikidata**, from the user's account:
  - Q143237069–Q143237096, the 20 of group A. Each has labels in la/en/it, descriptions in en/it, P31 Q5, P21, P39 (Roman governor Q1190123, or proconsul Q2912782) and P1343 Q125252554 with P1810, each referenced P248 Q125252554.
- **Cathopedia**, by `create_mentioned.py`:
  - Q7986–Q8272, the 287 people with an older Wikidata item, and Q8273–Q8292, the 20 of group A;
  - P3 Q81018 on Q182, Judas Iscariot;
  - the read-back is all correct.
- **Cathopedia**, by `create_person_roles.py`: 903 P76 statements, each with role «persona menzionata».
- **Italian labels:** 24 people have no Italian label on Wikidata; the script supplies one (`IT_LABEL`), with biblical names in the CEI form.
- **Still unlinked:** 10 of 1,654 mentioned persons, the 10 of group B (the 6 fathers: § 8).

## 8. The six fathers: items with no Wikidata item (approved 2026-12-28)

The six fathers may not be notable for Wikidata, but they are for Cathopedia: each gets an item of its own with no P3. `create_mentioned.py` (`LOCAL`) creates them with:

- labels in Italian, English and Latin, the Italian as the Italian edition prints it (Francesco Dias giovane, K’urazi, Geremia);
- descriptions naming the blessed martyr each was the father of;
- P1 Q32, as for the other items;
- the P76 itself, with P77 and P82 Q7956.

Since `create_person_roles.py` finds mentioned persons by their P3, it now also accepts, on an item with no P3, the P76 of a mentioned person crmedr links to no Wikidata item. It no longer reports those as stale.

Created: Q8293–Q8298.

- Francisco Dias the Younger: father of a girl martyred at Uruaçu, 1645.
- Balži, father of John; Xodianin, father of K’adir; K’uraži, father of Cerun; Dimbalac, father of Vardavar; Ieremias, father of Paul: the Armenian martyrs of 1895.

All are read back correct, and `create_person_roles.py` finds nothing to edit. Mentioned persons linked: 1,644 of 1,654. The 10 of group B remain.
