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

The script is `create_mentioned.py`, following create_councils.py:

- the whole plan is checked first, and every write goes through the rules guard;
- existing items are found by P3 and by label and description;
- creates are never retried;
- a read-back compares every P76 (value, P77, P82) exactly;
- `--verify` runs the read-back only.

The report is rebuilt afterwards. The count of mentioned persons with a P76 should then be 735 + 883 = 1,618, and the rules check should pass.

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
- **Still unlinked:** 16 of 1,654 mentioned persons, the 6 fathers and the 10 of group B.
