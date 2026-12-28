# Draft 12: heresies of the early councils

Draft for review, 28 December 2026, revision 2. Nothing below has been created yet.

**Revision 2.** This revision takes in the review of the first draft, checked against our texts:
- **Evidence per statement.** Each «condannato da» carries its own P29:
  - **Q35 «affermato»** when the text names the heresy, its group or its author. The CCC counts when it says which council condemned whom (CCC 465–467).
  - **Q36 «derivato»** when the text condemns the proposition without the name, so the identification is ours.
  - This adds two «derivato» statements: the Tome of Damasus for Marcellianism (DB 66) and for Apollinarianism (DB 65).
- **Semi-Arianism** is now its own item, H3. Its definition is drawn from Athanasius, *De synodis* 41, and Hilary, *De synodis*, which gives the anathemas of Ancyra, 358.
- **Docetism:** Ignatius of Antioch, *To the Smyrnaeans* 2, is added to the sources of its definition.
- **Florence's date:** DB dates the bull *Cantate Domino* «4 Febr. 1441», Florentine style, which is 4 February 1442. The 1439 in the review is the decree for the Greeks.
- **Not taken up yet** (see the end): new properties «confutato da» (refuted by) and «avversato da» (opposed by); a third P29 value; separate items for each condemned proposition.
- **Not verified:** the claim that the DS edition's note attributes the Tome's chapters to Diodore, Apollinaris and Marcellus. DB 1911 has no such note, and the DS edition (1965) is not on hand.

**Model.** The model follows Q152 «monotelismo»:
- **Class:** every doctrine is P1 «istanza di» Q150 «dottrina eretica». Qualifier P29 = Q36 «derivato», and the reference is the condemning council with its Denzinger number.
- **Condemnation:** every doctrine has P42 «condannato da» → the council. Qualifier P29 = Q35 «affermato», and the reference is the council itself (P4) with Q21 Enchiridion symbolorum, DB numbering (P4) and the DB number (P28).
- **Required:** the rules (class_requires) require P42 on every instance of Q150.
- **Definitions:** each definition is taken from the sources named in its header.
- **Sources:**
  - Catechism of the Catholic Church: CCC (Q19);
  - Summa Theologiae: STh (Q20), read on corpusthomisticum.org;
  - Denzinger-Bannwart: DB (Q21), 11th edition, 1911. Read in the archive.org OCR (identifier enchiridionsymbo00denz).
- **Not included:** P3 (Wikidata ID) is left out, as on Q152 and the council items.

**Sources checked.**
- **Council of Rome of 382, the Tome of Damasus.** DB 58–82. DB dates it «380 (382?)».
  - 60: Sabellius
  - 61: Arius and Eunomius
  - 62: Macedonians
  - 63: Photinus
  - 65: those who put the Word in place of the rational soul
  - 66: the Word «by extension or contraction, … unsubstantial and to have an end»
  - 74: the Holy Spirit of the divine substance
- **Nicaea I.** DB 54, the creed and its anathema.
- **Constantinople I, canon 1.** DB 85.
  - Greek: Eunomians or Anomoeans; Arians or Eudoxians; *Semi-Arians, that is Pneumatomachi*; Sabellians, Marcellians, Photinians, Apollinarians.
  - The Latin version of Dionysius has «Macedonianorum vel Spiritui Sancto resistentium» where the Greek has the Semi-Arians.
- **Ephesus.** DB 113–124, Cyril's anathemas against Nestorius.
- **Chalcedon.** DB 148, the definition of the two natures. Leo's Tome is DB 143 f.
- **Hadrian I against the Adoptionists.** DB 299 and 309–310.
- **Frankfurt 794.** DB 311–314, «De Christo Filio Dei naturali, non adoptivo».
- **Florence, the decree for the Jacobites (bull *Cantate Domino*, 4 February 1442; DB «1441», Florentine style).** DB 710 condemns:
  - Ebion, Cerinthus, Marcion, Paul of Samosata, Photinus («purum hominem»);
  - Manichaeus («non verum corpus, sed phantasticum») and Valentinus («corpus coeleste»);
  - Arius and Apollinaris;
  - Theodore of Mopsuestia and Nestorius;
  - Eutyches;
  - Macarius of Antioch.
- **CCC 465–471** name Docetism, Paul of Samosata (adoption), Arius, Nestorius, the Monophysites and Apollinarius.
- **The Summa:**
  - I q. 27 a. 1 co.: Arius, Sabellius
  - III q. 2 a. 6 co.: Nestorius; Eutyches and Dioscorus
  - III q. 2 a. 11 co.: Photinus
  - III q. 5 a. 1–2 co.: a phantasmal body (Manichaeus), a heavenly body (Valentinus)
  - III q. 5 a. 3–4 co.: Arius and Apollinaris
  - III q. 23 a. 4 co.: Christ not an adoptive son

**Changes from the plan proposed in chat:**
- **New source items: two instead of five.** Only the Council of Rome of 382 and the Council of Frankfurt of 794 are new. Leo's Tome, Cyril's letter and the creed of 325 are cited through their council and DB number, as Q152 cites the Lateran Council of 649.
- **Docetism gets a «condannato da».** Florence (DB 710) condemns it, so the rule is met.
- **Adoptionism is one item.** CCC 465 already joins the third-century form (Paul of Samosata, Antioch) and Frankfurt's form under the single error «Son of God by adoption, not by nature». Photinianism («a mere man, only from Mary») stays separate.

---

## New source items

**N1 · Concilio di Roma del 382** · article *Concilio di Roma (382)* · DB 58–82

| | Label | Description |
|---|---|---|
| it | Concilio di Roma del 382 | concilio romano sotto papa Damaso I; il suo Tomo condanna gli errori sulla Trinità e sull’Incarnazione |
| en | Council of Rome of 382 | Roman council under Pope Damasus I; its Tome condemns the errors on the Trinity and the Incarnation |
| la | Concilium Romanum anni 382 | concilium Romanum sub Damaso I papa; eius Tomus errores de Trinitate et Incarnatione damnat |
| es | Concilio de Roma de 382 | concilio romano bajo el papa Dámaso I; su Tomo condena los errores sobre la Trinidad y la Encarnación |
| fr | concile de Rome de 382 | concile romain sous le pape Damase Ier ; son Tome condamne les erreurs sur la Trinité et l’Incarnation |
| de | Römische Synode von 382 | römische Synode unter Papst Damasus I.; ihr Tomus verurteilt die Irrtümer über die Dreifaltigkeit und die Menschwerdung |
| pt | Concílio de Roma de 382 | concílio romano sob o papa Dâmaso I; o seu Tomo condena os erros sobre a Trindade e a Encarnação |

P1 Q83 «concilio». Alias: it «Tomo di Damaso», la «Tomus Damasi». The DB heading dates it «380 (382?)», so the year in the label follows the Cathopedia article.

**N2 · Concilio di Francoforte del 794** · article *Concilio di Francoforte (794)* · DB 311–314

| | Label | Description |
|---|---|---|
| it | Concilio di Francoforte del 794 | concilio franco del 794; insegna che Cristo è Figlio di Dio per natura e non per adozione |
| en | Council of Frankfurt of 794 | Frankish council of 794; it teaches that Christ is Son of God by nature and not by adoption |
| la | Concilium Francofordiense anni 794 | concilium Francorum anni 794; docet Christum Filium Dei esse natura, non adoptione |
| es | Concilio de Fráncfort de 794 | concilio franco de 794; enseña que Cristo es Hijo de Dios por naturaleza y no por adopción |
| fr | concile de Francfort de 794 | concile franc de 794 ; il enseigne que le Christ est Fils de Dieu par nature et non par adoption |
| de | Synode von Frankfurt von 794 | fränkische Synode von 794; sie lehrt, dass Christus Sohn Gottes von Natur und nicht durch Adoption ist |
| pt | Concílio de Frankfurt de 794 | concílio franco de 794; ensina que Cristo é Filho de Deus por natureza e não por adoção |

P1 Q83 «concilio».

---

## Heresies

**H1 · arianesimo** · article *Arianesimo* · CCC 465; DB 54, 61, 85, 710; STh I q. 27 a. 1

| | Label | Definition |
|---|---|---|
| it | arianesimo | dottrina secondo cui il Figlio di Dio è una creatura, venuta all’essere dal nulla e di sostanza diversa da quella del Padre |
| en | Arianism | doctrine that the Son of God is a creature, who came to be from nothing and is of another substance than the Father |
| la | arianismus | doctrina secundum quam Filius Dei creatura est, ex nihilo factus et alterius substantiae quam Pater |
| es | arrianismo | doctrina según la cual el Hijo de Dios es una criatura, llegada a ser de la nada y de sustancia distinta de la del Padre |
| fr | arianisme | doctrine selon laquelle le Fils de Dieu est une créature, venue à l’être du néant et d’une autre substance que le Père |
| de | Arianismus | Lehre, nach der der Sohn Gottes ein Geschöpf ist, aus dem Nichts geworden und von anderer Substanz als der Vater |
| pt | arianismo | doutrina segundo a qual o Filho de Deus é uma criatura, vinda a ser do nada e de substância diferente da do Pai |

- P42 → Q23 Nicea I · DB 54, and CCC 465 («condemned Arius») · affermato
- P42 → Q24 Costantinopoli I · DB 85 · affermato
- P42 → Q30 Firenze · DB 710 · affermato

**H2 · eunomianesimo** · CCC —; DB 61, 85; STh III q. 10 a. 2 ad 1

| | Label | Definition |
|---|---|---|
| it | eunomianesimo | dottrina ariana di Eunomio, detta anche anomea, secondo cui il Figlio e lo Spirito Santo sono creature |
| en | Eunomianism | Arian doctrine of Eunomius, also called Anomoean, that the Son and the Holy Spirit are creatures |
| la | eunomianismus | doctrina Ariana Eunomii, quae et Anomoea dicitur, secundum quam Filius et Spiritus Sanctus creaturae sunt |
| es | eunomianismo | doctrina arriana de Eunomio, llamada también anomea, según la cual el Hijo y el Espíritu Santo son criaturas |
| fr | eunomianisme | doctrine arienne d’Eunome, dite aussi anoméenne, selon laquelle le Fils et l’Esprit Saint sont des créatures |
| de | Eunomianismus | arianische Lehre des Eunomius, auch anhomöisch genannt, nach der der Sohn und der Heilige Geist Geschöpfe sind |
| pt | eunomianismo | doutrina ariana de Eunómio, chamada também anomeia, segundo a qual o Filho e o Espírito Santo são criaturas |

Aliases: it «anomeismo», en «Anomoeanism».
- P42 → N1 Roma 382 · DB 61 · affermato
- P42 → Q24 Costantinopoli I · DB 85 · affermato

**H3 · semiarianesimo** · DB 85 (Greek); Athanasius, *De synodis* 41; Hilary, *De synodis* (anathemas of Ancyra, 358)

| | Label | Definition |
|---|---|---|
| it | semiarianesimo | dottrina secondo cui il Figlio è simile al Padre secondo l’essenza (homoiousios), e non consustanziale a lui |
| en | Semi-Arianism | doctrine that the Son is like the Father according to essence (homoiousios), and not consubstantial with him |
| la | semiarianismus | doctrina secundum quam Filius Patri similis est secundum essentiam (homoiousios), non autem ei consubstantialis |
| es | semiarrianismo | doctrina según la cual el Hijo es semejante al Padre según la esencia (homoiousios), y no consustancial a él |
| fr | semi-arianisme | doctrine selon laquelle le Fils est semblable au Père selon l’essence (homoiousios), et non consubstantiel à lui |
| de | Semiarianismus | Lehre, nach der der Sohn dem Vater dem Wesen nach ähnlich (homoiousios) und nicht wesensgleich ist |
| pt | semiarianismo | doutrina segundo a qual o Filho é semelhante ao Pai segundo a essência (homoiousios), e não consubstancial a ele |

Aliases: it «omeusianesimo», en «Homoiousianism».
- P42 → Q24 Costantinopoli I · DB 85, Greek text («Semi-Arians, that is Pneumatomachi») · affermato
- P56 «distinto da» → H4 · derivato: the canon joins the two groups; the doctrines are about the Son and about the Spirit

The two patristic works support the definition only; Cathopedia has no items for them, and none are proposed. Athanasius (§ 41) treats as «brothers» those who accept Nicaea but say «like according to essence» instead of «coessential». That is why the definition names no further error about the Son.

**H4 · pneumatomachismo** · article *Pneumatomachi* · DB 62, 74, 85

| | Label | Definition |
|---|---|---|
| it | pneumatomachismo | dottrina secondo cui lo Spirito Santo è una creatura e non è della stessa sostanza divina del Padre e del Figlio |
| en | Pneumatomachianism | doctrine that the Holy Spirit is a creature and not of the same divine substance as the Father and the Son |
| la | pneumatomachismus | doctrina secundum quam Spiritus Sanctus creatura est neque eiusdem divinae substantiae ac Pater et Filius |
| es | pneumatomaquismo | doctrina según la cual el Espíritu Santo es una criatura y no es de la misma sustancia divina que el Padre y el Hijo |
| fr | pneumatomachisme | doctrine selon laquelle l’Esprit Saint est une créature et n’est pas de la même substance divine que le Père et le Fils |
| de | Pneumatomachianismus | Lehre, nach der der Heilige Geist ein Geschöpf ist und nicht von derselben göttlichen Substanz wie der Vater und der Sohn |
| pt | pneumatomaquismo | doutrina segundo a qual o Espírito Santo é uma criatura e não é da mesma substância divina que o Pai e o Filho |

Aliases: it «macedonianesimo», «eresia dei pneumatomachi»; en «Macedonianism»; la «haeresis Macedoniana».
- P42 → N1 Roma 382 · DB 62, 74 · affermato (DB 62 names the Macedonians)
- P42 → Q24 Costantinopoli I · DB 85 · affermato (Latin «Macedonianorum vel Spiritui Sancto resistentium», Greek «Pneumatomachi»)
- P56 «distinto da» → H3

**H5 · sabellianesimo** · DB 60, 85; STh I q. 27 a. 1

| | Label | Definition |
|---|---|---|
| it | sabellianesimo | dottrina secondo cui Padre, Figlio e Spirito Santo non sono Persone distinte, così che il Padre è lo stesso che il Figlio |
| en | Sabellianism | doctrine that the Father, the Son and the Holy Spirit are not distinct Persons, so that the Father is the same as the Son |
| la | sabellianismus | doctrina secundum quam Pater, Filius et Spiritus Sanctus personae distinctae non sunt, ita ut idem sit Pater qui Filius |
| es | sabelianismo | doctrina según la cual el Padre, el Hijo y el Espíritu Santo no son Personas distintas, de modo que el Padre es el mismo que el Hijo |
| fr | sabellianisme | doctrine selon laquelle le Père, le Fils et l’Esprit Saint ne sont pas des Personnes distinctes, de sorte que le Père est le même que le Fils |
| de | Sabellianismus | Lehre, nach der Vater, Sohn und Heiliger Geist keine verschiedenen Personen sind, sodass der Vater derselbe ist wie der Sohn |
| pt | sabelianismo | doutrina segundo a qual o Pai, o Filho e o Espírito Santo não são Pessoas distintas, de modo que o Pai é o mesmo que o Filho |

Alias: it «modalismo», en «Modalism».
- P42 → N1 Roma 382 · DB 60 · affermato
- P42 → Q24 Costantinopoli I · DB 85 · affermato

**H6 · marcellianesimo** · DB 66, 85

| | Label | Definition |
|---|---|---|
| it | marcellianesimo | dottrina di Marcello di Ancira, secondo cui il Verbo è un’estensione del Padre, senza sussistenza propria, destinata ad avere fine |
| en | Marcellianism | doctrine of Marcellus of Ancyra that the Word is an extension of the Father, without subsistence of its own, and will have an end |
| la | marcellianismus | doctrina Marcelli Ancyrani secundum quam Verbum extensio Patris est, insubstantivum et finem habiturum |
| es | marcelianismo | doctrina de Marcelo de Ancira según la cual el Verbo es una extensión del Padre, sin subsistencia propia, destinada a tener fin |
| fr | marcellianisme | doctrine de Marcel d’Ancyre selon laquelle le Verbe est une extension du Père, sans subsistance propre, destinée à prendre fin |
| de | Markellianismus | Lehre des Markell von Ankyra, nach der das Wort eine Ausdehnung des Vaters ist, ohne eigenes Bestehen und mit einem Ende |
| pt | marcelianismo | doutrina de Marcelo de Ancira segundo a qual o Verbo é uma extensão do Pai, sem subsistência própria, destinada a ter fim |

- P42 → Q24 Costantinopoli I · DB 85 · affermato: the canon names the Marcellians
- P42 → N1 Roma 382 · DB 66 · derivato: chapter 8 of the Tome condemns the proposition without naming Marcellus

Canon 1 names the Marcellians without stating their doctrine, and DB 66 states a doctrine without a name. The identification of the two is ours, hence «derivato» on the second statement.

**H7 · fotinianesimo** · DB 63, 85, 710; STh III q. 2 a. 11

| | Label | Definition |
|---|---|---|
| it | fotinianesimo | dottrina di Fotino, secondo cui Gesù Cristo è un puro uomo, che ebbe origine solo da Maria |
| en | Photinianism | doctrine of Photinus that Jesus Christ is a mere man, who had his origin only from Mary |
| la | photinianismus | doctrina Photini secundum quam Iesus Christus purus homo est, tantum ex Maria ortus |
| es | fotinianismo | doctrina de Fotino según la cual Jesucristo es un mero hombre, que tuvo origen solo de María |
| fr | photinianisme | doctrine de Photin selon laquelle Jésus-Christ est un pur homme, qui n’a d’autre origine que Marie |
| de | Photinianismus | Lehre des Photinus, nach der Jesus Christus ein bloßer Mensch ist, der seinen Ursprung nur aus Maria hat |
| pt | fotinianismo | doutrina de Fotino segundo a qual Jesus Cristo é um mero homem, que teve origem só de Maria |

- P42 → N1 Roma 382 · DB 63 · affermato
- P42 → Q24 Costantinopoli I · DB 85 · affermato
- P42 → Q30 Firenze · DB 710 · affermato

**H8 · apollinarismo** · article *Apollinarismo* · CCC 471; DB 65, 85, 710; STh III q. 5 a. 3–4

| | Label | Definition |
|---|---|---|
| it | apollinarismo | dottrina di Apollinare di Laodicea, secondo cui in Cristo il Verbo divino prese il posto dell’anima razionale umana |
| en | Apollinarianism | doctrine of Apollinarius of Laodicea that in Christ the divine Word took the place of the rational human soul |
| la | apollinarismus | doctrina Apollinaris Laodiceni secundum quam in Christo Verbum divinum locum animae rationalis humanae tenuit |
| es | apolinarismo | doctrina de Apolinar de Laodicea según la cual en Cristo el Verbo divino ocupó el lugar del alma racional humana |
| fr | apollinarisme | doctrine d’Apollinaire de Laodicée selon laquelle dans le Christ le Verbe divin a pris la place de l’âme raisonnable humaine |
| de | Apollinarismus | Lehre des Apollinaris von Laodicea, nach der in Christus das göttliche Wort die Stelle der vernünftigen menschlichen Seele einnahm |
| pt | apolinarismo | doutrina de Apolinário de Laodiceia segundo a qual em Cristo o Verbo divino tomou o lugar da alma racional humana |

- P42 → N1 Roma 382 · DB 65 · derivato: chapter 7 condemns the proposition without naming Apollinaris
- P42 → Q24 Costantinopoli I · DB 85 · affermato
- P42 → Q30 Firenze · DB 710 · affermato: «Apollinarem quoque…»

**H9 · nestorianesimo** · CCC 466; DB 113–124, 710; STh III q. 2 a. 6

| | Label | Definition |
|---|---|---|
| it | nestorianesimo | dottrina che considera Cristo una persona umana unita alla Persona divina del Figlio di Dio, e nega perciò che Maria sia Madre di Dio |
| en | Nestorianism | doctrine that regards Christ as a human person joined to the divine Person of the Son of God, and so denies that Mary is the Mother of God |
| la | nestorianismus | doctrina quae Christum habet personam humanam divinae Personae Filii Dei coniunctam, ideoque negat Mariam esse Dei Genetricem |
| es | nestorianismo | doctrina que considera a Cristo una persona humana unida a la Persona divina del Hijo de Dios, y niega por ello que María sea Madre de Dios |
| fr | nestorianisme | doctrine qui considère le Christ comme une personne humaine unie à la Personne divine du Fils de Dieu, et nie donc que Marie soit Mère de Dieu |
| de | Nestorianismus | Lehre, die Christus als eine menschliche Person ansieht, die mit der göttlichen Person des Sohnes Gottes verbunden ist, und daher leugnet, dass Maria Gottesmutter ist |
| pt | nestorianismo | doutrina que considera Cristo uma pessoa humana unida à Pessoa divina do Filho de Deus, e nega por isso que Maria seja Mãe de Deus |

- P42 → Q25 Efeso · DB 113–124 (Cyril's anathemas «contra Nestorium»), and CCC 466 · affermato
- P42 → Q30 Firenze · DB 710 · affermato

**H10 · monofisismo** · article *Monofisismo* · CCC 467; DB 148, 710; STh III q. 2 a. 6

| | Label | Definition |
|---|---|---|
| it | monofisismo | dottrina secondo cui in Cristo la natura umana cessò di esistere come tale quando la Persona divina del Figlio la assunse, così che in lui vi è una sola natura |
| en | Monophysitism | doctrine that in Christ the human nature ceased to exist as such when the divine Person of the Son assumed it, so that in him there is a single nature |
| la | monophysismus | doctrina secundum quam in Christo natura humana, cum eam divina Persona Filii assumpsit, ut talis esse desiit, ita ut in eo una tantum natura sit |
| es | monofisismo | doctrina según la cual en Cristo la naturaleza humana dejó de existir como tal cuando la Persona divina del Hijo la asumió, de modo que en él hay una sola naturaleza |
| fr | monophysisme | doctrine selon laquelle dans le Christ la nature humaine a cessé d’exister comme telle quand la Personne divine du Fils l’a assumée, de sorte qu’il n’y a en lui qu’une seule nature |
| de | Monophysitismus | Lehre, nach der in Christus die menschliche Natur als solche zu bestehen aufhörte, als die göttliche Person des Sohnes sie annahm, sodass in ihm nur eine Natur ist |
| pt | monofisismo | doutrina segundo a qual em Cristo a natureza humana deixou de existir como tal quando a Pessoa divina do Filho a assumiu, de modo que nele há uma só natureza |

Aliases: it «eutichianesimo», en «Eutychianism», la «eutychianismus».
- P42 → Q26 Calcedonia · DB 143–144, 148 (Leo's Tome and the definition), and CCC 467 · affermato
- P42 → Q30 Firenze · DB 710 (Eutyches) · affermato

**H11 · adozionismo** · CCC 465; DB 299, 309–314; STh III q. 23 a. 4

| | Label | Definition |
|---|---|---|
| it | adozionismo | dottrina secondo cui Cristo, in quanto uomo, è Figlio di Dio per adozione e non per natura |
| en | Adoptionism | doctrine that Christ, as man, is Son of God by adoption and not by nature |
| la | adoptianismus | doctrina secundum quam Christus, secundum quod homo, Filius Dei est adoptione, non natura |
| es | adopcionismo | doctrina según la cual Cristo, en cuanto hombre, es Hijo de Dios por adopción y no por naturaleza |
| fr | adoptianisme | doctrine selon laquelle le Christ, en tant qu’homme, est Fils de Dieu par adoption et non par nature |
| de | Adoptianismus | Lehre, nach der Christus als Mensch Sohn Gottes durch Adoption und nicht von Natur ist |
| pt | adocionismo | doutrina segundo a qual Cristo, enquanto homem, é Filho de Deus por adoção e não por natureza |

Alias: it «adozianismo».
- P42 → N2 Francoforte 794 · DB 311–314 («De Christo Filio Dei naturali, non adoptivo»; DB's heading «De erroribus Adoptianorum») · affermato

The CCC 465 Council of Antioch, against Paul of Samosata, has no item and is not in DB 1911. CCC 465 goes in the definition's sources.

**H12 · docetismo** · article *Docetismo* · CCC 465; DB 710; STh III q. 5 a. 1–2; Ignatius, *To the Smyrnaeans* 2 («not, as certain unbelievers maintain, that He only seemed to suffer»)

| | Label | Definition |
|---|---|---|
| it | docetismo | dottrina secondo cui il Figlio di Dio non assunse un vero corpo umano, ma un corpo solo apparente |
| en | Docetism | doctrine that the Son of God did not assume a true human body, but a merely apparent one |
| la | docetismus | doctrina secundum quam Filius Dei non verum corpus humanum, sed phantasticum tantum assumpsit |
| es | docetismo | doctrina según la cual el Hijo de Dios no asumió un verdadero cuerpo humano, sino un cuerpo solo aparente |
| fr | docétisme | doctrine selon laquelle le Fils de Dieu n’a pas assumé un vrai corps humain, mais un corps seulement apparent |
| de | Doketismus | Lehre, nach der der Sohn Gottes keinen wahren menschlichen Leib annahm, sondern einen bloßen Scheinleib |
| pt | docetismo | doutrina segundo a qual o Filho de Deus não assumiu um verdadeiro corpo humano, mas um corpo só aparente |

- P42 → Q30 Firenze · DB 710, with qualifier P29 = Q36 «derivato» instead of Q35, since the text does not use the word "Docetism"

DB 710 condemns Manichaeus («phantasticum») and Valentinus («corpus coeleste») by name. The «condemned by» claim is ours: Docetism is the error those two hold, as CCC 465 and STh III q. 5 a. 2 join them.

---

## Decisions for you

1. **Semi-Arianism as its own item (H3).** Do you agree?
2. **Article links.** These articles exist on it.cathopedia and would be linked: *Arianesimo*, *Pneumatomachi*, *Apollinarismo*, *Monofisismo*, *Docetismo*, *Concilio di Roma (382)* and *Concilio di Francoforte (794)*. The others have no article yet.

## Suggestions from the review, not taken up yet

- **A third evidence value**, "affermato per la dottrina" (a proposition condemned without the name). Q36 «derivato» is defined as «segue da ciò che dicono le fonti, date le definizioni qui adottate», which already covers it. A third value would be a model change, to decide on its own.
- **New properties «confutato da» and «avversato da»** for a Father or a theologian who refutes an error (Ignatius, Irenaeus, Thomas). Today these works are cited as the sources of the definitions. Nothing is lost without the properties, and they can be added later. Adding them would mean new items for each patristic work.
- **Separate items for each condemned proposition, apart from the heresy.** This is the most thorough model, but a large change: the class «dottrina eretica» (Q150) already treats the doctrine as the proposition. For the groups there is already «movimento ereticale» (Q151), if they are wanted later.
