#!/usr/bin/env python3
"""Heresies of the early councils (doc12.md, revision 2, approved 2026-12-28): two source councils, the Council of Rome
of 382 (the Tome of Damasus, DB 58-82) and the Council of Frankfurt of 794 (DB 311-314), and twelve heretical
doctrines, modelled on Q152 «monotelismo».

Each doctrine is P1 Q150 «dottrina eretica» (P29 «derivato», citing its first condemnation) and has one P42
«condannato da» per condemning council. Each P42 has its own P29: Q35 «affermato» when the text names the heresy, its
group or its author (or the CCC says whom the council condemned), Q36 «derivato» when the text condemns the
proposition without the name. Each P42 cites the council and Denzinger-Bannwart (Q21, 11th edition, 1911) with the DB
number as locator, and, where the CCC names the condemnation, the CCC (Q19) with its paragraph. Semi-Arianism and
Pneumatomachianism are P56 «distinto da» each other (derivato: canon 1 of Constantinople I joins the two groups).

Items are found by Italian label and description before any create, so a rerun creates nothing twice. Creates are
never retried. The consistency rules are checked on the whole result before the first write, and by Api.guard on each
write, against the live repository at that moment. The read-back requires every P1, P42 and P56, and the two councils'
P1, to be exactly as planned: value, evidence (P29) and references, none missing, none extra and
none twice; P56 is checked on all twelve doctrines. Dry run unless --apply; --verify runs only the read-back. Article links are a separate step (link_heresies.py)."""
import collections, json, sys, time
from pathlib import Path
import check_rules as C
from create_foundation import Api

LOG = Path(__file__).resolve().with_name("create_heresies.log")
AFF, DER = "Q35", "Q36"
DB, CCC = "Q21", "Q19"
NICAEA, CONST1, EPHESUS, CHALCEDON, FLORENCE = "Q23", "Q24", "Q25", "Q26", "Q30"

COUNCILS = {
  "rome382": {
    "labels": {"it": "Concilio di Roma del 382", "en": "Council of Rome of 382", "la": "Concilium Romanum anni 382",
               "es": "Concilio de Roma de 382", "fr": "concile de Rome de 382", "de": "Römische Synode von 382",
               "pt": "Concílio de Roma de 382"},
    "descriptions": {
      "it": "concilio romano sotto papa Damaso I; il suo Tomo condanna gli errori sulla Trinità e sull’Incarnazione",
      "en": "Roman council under Pope Damasus I; its Tome condemns the errors on the Trinity and the Incarnation",
      "la": "concilium Romanum sub Damaso I papa; eius Tomus errores de Trinitate et Incarnatione damnat",
      "es": "concilio romano bajo el papa Dámaso I; su Tomo condena los errores sobre la Trinidad y la Encarnación",
      "fr": "concile romain sous le pape Damase Ier ; son Tome condamne les erreurs sur la Trinité et l’Incarnation",
      "de": "römische Synode unter Papst Damasus I.; ihr Tomus verurteilt die Irrtümer über die Dreifaltigkeit und die Menschwerdung",
      "pt": "concílio romano sob o papa Dâmaso I; o seu Tomo condena os erros sobre a Trindade e a Encarnação"},
    "aliases": {"it": ["Tomo di Damaso"], "la": ["Tomus Damasi"]}},
  "frankfurt794": {
    "labels": {"it": "Concilio di Francoforte del 794", "en": "Council of Frankfurt of 794",
               "la": "Concilium Francofordiense anni 794", "es": "Concilio de Fráncfort de 794",
               "fr": "concile de Francfort de 794", "de": "Synode von Frankfurt von 794", "pt": "Concílio de Frankfurt de 794"},
    "descriptions": {
      "it": "concilio franco del 794; insegna che Cristo è Figlio di Dio per natura e non per adozione",
      "en": "Frankish council of 794; it teaches that Christ is Son of God by nature and not by adoption",
      "la": "concilium Francorum anni 794; docet Christum Filium Dei esse natura, non adoptione",
      "es": "concilio franco de 794; enseña que Cristo es Hijo de Dios por naturaleza y no por adopción",
      "fr": "concile franc de 794 ; il enseigne que le Christ est Fils de Dieu par nature et non par adoption",
      "de": "fränkische Synode von 794; sie lehrt, dass Christus Sohn Gottes von Natur und nicht durch Adoption ist",
      "pt": "concílio franco de 794; ensina que Cristo é Filho de Deus por natureza e não por adoção"}}}

# key: labels, definitions, aliases, condemnations [(council, DB locator, CCC paragraph or None, evidence)]
H = {
  "arian": ({"it": "arianesimo", "en": "Arianism", "la": "arianismus", "es": "arrianismo", "fr": "arianisme", "de": "Arianismus", "pt": "arianismo"},
    {"it": "dottrina secondo cui il Figlio di Dio è una creatura, venuta all’essere dal nulla e di sostanza diversa da quella del Padre",
     "en": "doctrine that the Son of God is a creature, who came to be from nothing and is of another substance than the Father",
     "la": "doctrina secundum quam Filius Dei creatura est, ex nihilo factus et alterius substantiae quam Pater",
     "es": "doctrina según la cual el Hijo de Dios es una criatura, llegada a ser de la nada y de sustancia distinta de la del Padre",
     "fr": "doctrine selon laquelle le Fils de Dieu est une créature, venue à l’être du néant et d’une autre substance que le Père",
     "de": "Lehre, nach der der Sohn Gottes ein Geschöpf ist, aus dem Nichts geworden und von anderer Substanz als der Vater",
     "pt": "doutrina segundo a qual o Filho de Deus é uma criatura, vinda a ser do nada e de substância diferente da do Pai"},
    {}, [(NICAEA, "DB 54", "465", AFF), (CONST1, "DB 85", None, AFF), (FLORENCE, "DB 710", None, AFF)]),
  "eunomian": ({"it": "eunomianesimo", "en": "Eunomianism", "la": "eunomianismus", "es": "eunomianismo", "fr": "eunomianisme", "de": "Eunomianismus", "pt": "eunomianismo"},
    {"it": "dottrina ariana di Eunomio, detta anche anomea, secondo cui il Figlio e lo Spirito Santo sono creature",
     "en": "Arian doctrine of Eunomius, also called Anomoean, that the Son and the Holy Spirit are creatures",
     "la": "doctrina Ariana Eunomii, quae et Anomoea dicitur, secundum quam Filius et Spiritus Sanctus creaturae sunt",
     "es": "doctrina arriana de Eunomio, llamada también anomea, según la cual el Hijo y el Espíritu Santo son criaturas",
     "fr": "doctrine arienne d’Eunome, dite aussi anoméenne, selon laquelle le Fils et l’Esprit Saint sont des créatures",
     "de": "arianische Lehre des Eunomius, auch anhomöisch genannt, nach der der Sohn und der Heilige Geist Geschöpfe sind",
     "pt": "doutrina ariana de Eunómio, chamada também anomeia, segundo a qual o Filho e o Espírito Santo são criaturas"},
    {"it": ["anomeismo"], "en": ["Anomoeanism"]}, [("rome382", "DB 61", None, AFF), (CONST1, "DB 85", None, AFF)]),
  "semiarian": ({"it": "semiarianesimo", "en": "Semi-Arianism", "la": "semiarianismus", "es": "semiarrianismo", "fr": "semi-arianisme", "de": "Semiarianismus", "pt": "semiarianismo"},
    {"it": "dottrina secondo cui il Figlio è simile al Padre secondo l’essenza (homoiousios), e non consustanziale a lui",
     "en": "doctrine that the Son is like the Father according to essence (homoiousios), and not consubstantial with him",
     "la": "doctrina secundum quam Filius Patri similis est secundum essentiam (homoiousios), non autem ei consubstantialis",
     "es": "doctrina según la cual el Hijo es semejante al Padre según la esencia (homoiousios), y no consustancial a él",
     "fr": "doctrine selon laquelle le Fils est semblable au Père selon l’essence (homoiousios), et non consubstantiel à lui",
     "de": "Lehre, nach der der Sohn dem Vater dem Wesen nach ähnlich (homoiousios) und nicht wesensgleich ist",
     "pt": "doutrina segundo a qual o Filho é semelhante ao Pai segundo a essência (homoiousios), e não consubstancial a ele"},
    {"it": ["omeusianesimo"], "en": ["Homoiousianism"]}, [(CONST1, "DB 85, testo greco", None, AFF)]),
  "pneumatomachian": ({"it": "pneumatomachismo", "en": "Pneumatomachianism", "la": "pneumatomachismus", "es": "pneumatomaquismo", "fr": "pneumatomachisme", "de": "Pneumatomachianismus", "pt": "pneumatomaquismo"},
    {"it": "dottrina secondo cui lo Spirito Santo è una creatura e non è della stessa sostanza divina del Padre e del Figlio",
     "en": "doctrine that the Holy Spirit is a creature and not of the same divine substance as the Father and the Son",
     "la": "doctrina secundum quam Spiritus Sanctus creatura est neque eiusdem divinae substantiae ac Pater et Filius",
     "es": "doctrina según la cual el Espíritu Santo es una criatura y no es de la misma sustancia divina que el Padre y el Hijo",
     "fr": "doctrine selon laquelle l’Esprit Saint est une créature et n’est pas de la même substance divine que le Père et le Fils",
     "de": "Lehre, nach der der Heilige Geist ein Geschöpf ist und nicht von derselben göttlichen Substanz wie der Vater und der Sohn",
     "pt": "doutrina segundo a qual o Espírito Santo é uma criatura e não é da mesma substância divina que o Pai e o Filho"},
    {"it": ["macedonianesimo", "eresia dei pneumatomachi"], "en": ["Macedonianism"], "la": ["haeresis Macedoniana"]},
    [("rome382", "DB 62, 74", None, AFF), (CONST1, "DB 85", None, AFF)]),
  "sabellian": ({"it": "sabellianesimo", "en": "Sabellianism", "la": "sabellianismus", "es": "sabelianismo", "fr": "sabellianisme", "de": "Sabellianismus", "pt": "sabelianismo"},
    {"it": "dottrina secondo cui Padre, Figlio e Spirito Santo non sono Persone distinte, così che il Padre è lo stesso che il Figlio",
     "en": "doctrine that the Father, the Son and the Holy Spirit are not distinct Persons, so that the Father is the same as the Son",
     "la": "doctrina secundum quam Pater, Filius et Spiritus Sanctus personae distinctae non sunt, ita ut idem sit Pater qui Filius",
     "es": "doctrina según la cual el Padre, el Hijo y el Espíritu Santo no son Personas distintas, de modo que el Padre es el mismo que el Hijo",
     "fr": "doctrine selon laquelle le Père, le Fils et l’Esprit Saint ne sont pas des Personnes distinctes, de sorte que le Père est le même que le Fils",
     "de": "Lehre, nach der Vater, Sohn und Heiliger Geist keine verschiedenen Personen sind, sodass der Vater derselbe ist wie der Sohn",
     "pt": "doutrina segundo a qual o Pai, o Filho e o Espírito Santo não são Pessoas distintas, de modo que o Pai é o mesmo que o Filho"},
    {"it": ["modalismo"], "en": ["Modalism"]}, [("rome382", "DB 60", None, AFF), (CONST1, "DB 85", None, AFF)]),
  "marcellian": ({"it": "marcellianesimo", "en": "Marcellianism", "la": "marcellianismus", "es": "marcelianismo", "fr": "marcellianisme", "de": "Markellianismus", "pt": "marcelianismo"},
    {"it": "dottrina di Marcello di Ancira, secondo cui il Verbo è un’estensione del Padre, senza sussistenza propria, destinata ad avere fine",
     "en": "doctrine of Marcellus of Ancyra that the Word is an extension of the Father, without subsistence of its own, and will have an end",
     "la": "doctrina Marcelli Ancyrani secundum quam Verbum extensio Patris est, insubstantivum et finem habiturum",
     "es": "doctrina de Marcelo de Ancira según la cual el Verbo es una extensión del Padre, sin subsistencia propia, destinada a tener fin",
     "fr": "doctrine de Marcel d’Ancyre selon laquelle le Verbe est une extension du Père, sans subsistance propre, destinée à prendre fin",
     "de": "Lehre des Markell von Ankyra, nach der das Wort eine Ausdehnung des Vaters ist, ohne eigenes Bestehen und mit einem Ende",
     "pt": "doutrina de Marcelo de Ancira segundo a qual o Verbo é uma extensão do Pai, sem subsistência própria, destinada a ter fim"},
    {}, [(CONST1, "DB 85", None, AFF), ("rome382", "DB 66", None, DER)]),
  "photinian": ({"it": "fotinianesimo", "en": "Photinianism", "la": "photinianismus", "es": "fotinianismo", "fr": "photinianisme", "de": "Photinianismus", "pt": "fotinianismo"},
    {"it": "dottrina di Fotino, secondo cui Gesù Cristo è un puro uomo, che ebbe origine solo da Maria",
     "en": "doctrine of Photinus that Jesus Christ is a mere man, who had his origin only from Mary",
     "la": "doctrina Photini secundum quam Iesus Christus purus homo est, tantum ex Maria ortus",
     "es": "doctrina de Fotino según la cual Jesucristo es un mero hombre, que tuvo origen solo de María",
     "fr": "doctrine de Photin selon laquelle Jésus-Christ est un pur homme, qui n’a d’autre origine que Marie",
     "de": "Lehre des Photinus, nach der Jesus Christus ein bloßer Mensch ist, der seinen Ursprung nur aus Maria hat",
     "pt": "doutrina de Fotino segundo a qual Jesus Cristo é um mero homem, que teve origem só de Maria"},
    {}, [("rome382", "DB 63", None, AFF), (CONST1, "DB 85", None, AFF), (FLORENCE, "DB 710", None, AFF)]),
  "apollinarian": ({"it": "apollinarismo", "en": "Apollinarianism", "la": "apollinarismus", "es": "apolinarismo", "fr": "apollinarisme", "de": "Apollinarismus", "pt": "apolinarismo"},
    {"it": "dottrina di Apollinare di Laodicea, secondo cui in Cristo il Verbo divino prese il posto dell’anima razionale umana",
     "en": "doctrine of Apollinarius of Laodicea that in Christ the divine Word took the place of the rational human soul",
     "la": "doctrina Apollinaris Laodiceni secundum quam in Christo Verbum divinum locum animae rationalis humanae tenuit",
     "es": "doctrina de Apolinar de Laodicea según la cual en Cristo el Verbo divino ocupó el lugar del alma racional humana",
     "fr": "doctrine d’Apollinaire de Laodicée selon laquelle dans le Christ le Verbe divin a pris la place de l’âme raisonnable humaine",
     "de": "Lehre des Apollinaris von Laodicea, nach der in Christus das göttliche Wort die Stelle der vernünftigen menschlichen Seele einnahm",
     "pt": "doutrina de Apolinário de Laodiceia segundo a qual em Cristo o Verbo divino tomou o lugar da alma racional humana"},
    {}, [("rome382", "DB 65", None, DER), (CONST1, "DB 85", None, AFF), (FLORENCE, "DB 710", None, AFF)]),
  "nestorian": ({"it": "nestorianesimo", "en": "Nestorianism", "la": "nestorianismus", "es": "nestorianismo", "fr": "nestorianisme", "de": "Nestorianismus", "pt": "nestorianismo"},
    {"it": "dottrina che considera Cristo una persona umana unita alla Persona divina del Figlio di Dio, e nega perciò che Maria sia Madre di Dio",
     "en": "doctrine that regards Christ as a human person joined to the divine Person of the Son of God, and so denies that Mary is the Mother of God",
     "la": "doctrina quae Christum habet personam humanam divinae Personae Filii Dei coniunctam, ideoque negat Mariam esse Dei Genetricem",
     "es": "doctrina que considera a Cristo una persona humana unida a la Persona divina del Hijo de Dios, y niega por ello que María sea Madre de Dios",
     "fr": "doctrine qui considère le Christ comme une personne humaine unie à la Personne divine du Fils de Dieu, et nie donc que Marie soit Mère de Dieu",
     "de": "Lehre, die Christus als eine menschliche Person ansieht, die mit der göttlichen Person des Sohnes Gottes verbunden ist, und daher leugnet, dass Maria Gottesmutter ist",
     "pt": "doutrina que considera Cristo uma pessoa humana unida à Pessoa divina do Filho de Deus, e nega por isso que Maria seja Mãe de Deus"},
    {}, [(EPHESUS, "DB 113–124", "466", AFF), (FLORENCE, "DB 710", None, AFF)]),
  "monophysite": ({"it": "monofisismo", "en": "Monophysitism", "la": "monophysismus", "es": "monofisismo", "fr": "monophysisme", "de": "Monophysitismus", "pt": "monofisismo"},
    {"it": "dottrina secondo cui in Cristo la natura umana cessò di esistere come tale quando la Persona divina del Figlio la assunse, così che in lui vi è una sola natura",
     "en": "doctrine that in Christ the human nature ceased to exist as such when the divine Person of the Son assumed it, so that in him there is a single nature",
     "la": "doctrina secundum quam in Christo natura humana, cum eam divina Persona Filii assumpsit, ut talis esse desiit, ita ut in eo una tantum natura sit",
     "es": "doctrina según la cual en Cristo la naturaleza humana dejó de existir como tal cuando la Persona divina del Hijo la asumió, de modo que en él hay una sola naturaleza",
     "fr": "doctrine selon laquelle dans le Christ la nature humaine a cessé d’exister comme telle quand la Personne divine du Fils l’a assumée, de sorte qu’il n’y a en lui qu’une seule nature",
     "de": "Lehre, nach der in Christus die menschliche Natur als solche zu bestehen aufhörte, als die göttliche Person des Sohnes sie annahm, sodass in ihm nur eine Natur ist",
     "pt": "doutrina segundo a qual em Cristo a natureza humana deixou de existir como tal quando a Pessoa divina do Filho a assumiu, de modo que nele há uma só natureza"},
    {"it": ["eutichianesimo"], "en": ["Eutychianism"], "la": ["eutychianismus"]},
    [(CHALCEDON, "DB 143–144, 148", "467", AFF), (FLORENCE, "DB 710", None, AFF)]),
  "adoptionist": ({"it": "adozionismo", "en": "Adoptionism", "la": "adoptianismus", "es": "adopcionismo", "fr": "adoptianisme", "de": "Adoptianismus", "pt": "adocionismo"},
    {"it": "dottrina secondo cui Cristo, in quanto uomo, è Figlio di Dio per adozione e non per natura",
     "en": "doctrine that Christ, as man, is Son of God by adoption and not by nature",
     "la": "doctrina secundum quam Christus, secundum quod homo, Filius Dei est adoptione, non natura",
     "es": "doctrina según la cual Cristo, en cuanto hombre, es Hijo de Dios por adopción y no por naturaleza",
     "fr": "doctrine selon laquelle le Christ, en tant qu’homme, est Fils de Dieu par adoption et non par nature",
     "de": "Lehre, nach der Christus als Mensch Sohn Gottes durch Adoption und nicht von Natur ist",
     "pt": "doutrina segundo a qual Cristo, enquanto homem, é Filho de Deus por adoção e não por natureza"},
    {"it": ["adozianismo"]}, [("frankfurt794", "DB 311–314", None, AFF)]),
  "docetist": ({"it": "docetismo", "en": "Docetism", "la": "docetismus", "es": "docetismo", "fr": "docétisme", "de": "Doketismus", "pt": "docetismo"},
    {"it": "dottrina secondo cui il Figlio di Dio non assunse un vero corpo umano, ma un corpo solo apparente",
     "en": "doctrine that the Son of God did not assume a true human body, but a merely apparent one",
     "la": "doctrina secundum quam Filius Dei non verum corpus humanum, sed phantasticum tantum assumpsit",
     "es": "doctrina según la cual el Hijo de Dios no asumió un verdadero cuerpo humano, sino un cuerpo solo aparente",
     "fr": "doctrine selon laquelle le Fils de Dieu n’a pas assumé un vrai corps humain, mais un corps seulement apparent",
     "de": "Lehre, nach der der Sohn Gottes keinen wahren menschlichen Leib annahm, sondern einen bloßen Scheinleib",
     "pt": "doutrina segundo a qual o Filho de Deus não assumiu um verdadeiro corpo humano, mas um corpo só aparente"},
    {}, [(FLORENCE, "DB 710", None, DER)]),
}
DISTINCT = [("semiarian", "pneumatomachian"), ("pneumatomachian", "semiarian")]  # P56, derivato, DB 85

def multi(d): return {l: {"language": l, "value": v} for l, v in d.items()}
def aliases(d): return {l: [{"language": l, "value": a} for a in al] for l, al in d.items()}
def isnak(p, q): return {"snaktype": "value", "property": p, "datavalue": {"type": "wikibase-entityid", "value": {"entity-type": "item", "numeric-id": int(q[1:]), "id": q}}}
def ssnak(p, v): return {"snaktype": "value", "property": p, "datavalue": {"type": "string", "value": v}}
def refs(council, loc, ccc):
    r = [{"snaks": {"P4": [isnak("P4", council), isnak("P4", DB)], "P28": [ssnak("P28", loc)]}, "snaks-order": ["P4", "P28"]}]
    if ccc:
        r.append({"snaks": {"P4": [isnak("P4", CCC)], "P28": [ssnak("P28", ccc)]}, "snaks-order": ["P4", "P28"]})
    return r
def st(p, value, evidence, references):
    return {"mainsnak": isnak(p, value), "type": "statement", "rank": "normal",
            "qualifiers": {"P29": [isnak("P29", evidence)]}, "qualifiers-order": ["P29"], "references": references}

def council_payload(k):
    v = COUNCILS[k]; d = {"labels": multi(v["labels"]), "descriptions": multi(v["descriptions"]),
                          "claims": [{"mainsnak": isnak("P1", "Q83"), "type": "statement", "rank": "normal"}]}
    if "aliases" in v: d["aliases"] = aliases(v["aliases"])
    return d
def heresy_payload(k, q):
    """q: key or QID -> QID, for the councils and for the other heresies."""
    labels, defs, al, cond = H[k]
    c0, loc0, ccc0, _ = cond[0]
    claims = [st("P1", "Q150", DER, refs(q.get(c0, c0), loc0, ccc0))]
    claims += [st("P42", q.get(c, c), ev, refs(q.get(c, c), loc, ccc)) for c, loc, ccc, ev in cond]
    d = {"labels": multi(labels), "descriptions": multi(defs), "claims": claims}
    if al: d["aliases"] = aliases(al)
    return d
def distinct_payload(a, b, q):
    return {"claims": [st("P56", q[b], DER, refs(CONST1, "DB 85, testo greco", None))]}

api = Api(); E = C.load(api)
def search(text, kind="item"):
    """every page of wbsearchentities, so an existing exact match is never missed"""
    out, k = [], {}
    while True:
        r = api.call(action="wbsearchentities", search=text, language="it", type=kind, limit=50, **k)
        out += r["search"]
        if "search-continue" not in r: return out
        k = {"continue": r["search-continue"]}
def find(labels, desc):
    for wait in (0, 5, 15):  # an item created by a run whose answer was lost may take a moment to reach the search
        time.sleep(wait)
        hits = [r["id"] for r in search(labels["it"]) if r.get("label") == labels["it"] and r.get("description") == desc]
        if hits or "--apply" not in sys.argv: break
    if len(hits) > 1: sys.exit(f"STOPPED: {labels['it']!r} matches {hits}")
    return hits[0] if hits else None
q = {k: find(v["labels"], v["descriptions"]["it"]) for k, v in COUNCILS.items()}
q.update({k: find(v[0], v[1]["it"]) for k, v in H.items()})
print("found:", {k: v for k, v in q.items() if v} or "none", "; to create:", [k for k, v in q.items() if not v])
for k in q:  # an item made by an earlier run must look as this script makes it
    if q[k] and k in H:
        got = {c["mainsnak"]["datavalue"]["value"]["id"] for c in E[q[k]]["claims"].get("P42", [])}
        if not got: sys.exit(f"STOPPED: {k} ({q[k]}) exists without P42")

tmp = {k: v or f"Q{90100 + i}" for i, (k, v) in enumerate(q.items())}
X = E
for k in COUNCILS:
    if not q[k]: X = C.overlay(X, tmp[k], council_payload(k))
for k in H:
    if not q[k]: X = C.overlay(X, tmp[k], heresy_payload(k, tmp))
def todo_distinct(q, E):
    return [(a, b) for a, b in DISTINCT if not (q[a] and q[b] and q[a] in E and q[b] in C.vals(E[q[a]], "P56"))]
for a, b in todo_distinct(q, E): X = C.overlay(X, tmp[a], distinct_payload(a, b, tmp))
base = set(C.check(E)); bad = [x for x in C.check(X) if x not in base]
if bad: sys.exit("refused by the consistency rules: " + "; ".join(bad[:10]))
n = sum(len(H[k][3]) + 1 for k in H if not q[k])
print(f"items to create: {sum(1 for v in q.values() if not v)}; statements on new heresies: {n}; P56 to add: {len(todo_distinct(q, E))}; rules: everything passes")
VERIFY = "--verify" in sys.argv  # read back only: any write that would still be needed stops the run
if "--apply" not in sys.argv and not VERIFY: sys.exit("Dry run: nothing written.")

tok = None if VERIFY else api.login()  # every write still goes through Api.guard, which checks it against the live repository as it is then
def log(line):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%dT%H:%M:%S ") + line + "\n"); f.flush(); __import__("os").fsync(f.fileno())
def send(**k):
    if VERIFY: sys.exit(f"--verify: a write is still needed ({k.get('summary')}); nothing written")
    return api.call(True, token=tok, bot=1, **{"assert": "bot"}, **k)  # never retried: a lost create must not repeat
for k in list(COUNCILS) + list(H):
    if q[k]: continue
    d = council_payload(k) if k in COUNCILS else heresy_payload(k, q)
    log(f"creating {k}")
    q[k] = send(action="wbeditentity", new="item", data=json.dumps(d, ensure_ascii=False),
                summary="Council, source of condemnations" if k in COUNCILS else "Heretical doctrine, with its conciliar condemnations (DB 1911)")["entity"]["id"]
    log(f"created {k} {q[k]}"); print("created", q[k], (COUNCILS.get(k) or {"labels": H[k][0]})["labels"]["it"]); time.sleep(1)
time.sleep(2); E = C.load(api)
for a, b in todo_distinct(q, E):
    e = api.call(action="wbgetentities", ids=q[a], props="info|claims")["entities"][q[a]]
    if q[b] in C.vals(e, "P56"):  # already on the very revision the edit would be based on
        continue
    log(f"adding P56 {q[a]} -> {q[b]}")
    send(action="wbeditentity", id=q[a], baserevid=e["lastrevid"], data=json.dumps(distinct_payload(a, b, q), ensure_ascii=False),
         summary="Distinct from: canon 1 of Constantinople I joins the two groups (DB 85, Greek)")
time.sleep(3)
F = api.call(action="wbgetentities", ids="|".join(q.values()), props="labels|claims")["entities"]
def shape(c):
    """a statement as value, P29 and references (each a set of property-value pairs), to compare with the plan"""
    def v(sn):
        x = sn.get("datavalue", {}).get("value"); return x.get("id") if isinstance(x, dict) else x
    return (v(c["mainsnak"]), tuple(sorted(v(sn) for sn in c.get("qualifiers", {}).get("P29", []))),
            frozenset(frozenset((p, v(sn)) for p, sns in r["snaks"].items() for sn in sns) for r in c.get("references", [])))
def planned(d, p): return collections.Counter(shape(c) for c in d["claims"] if c["mainsnak"]["property"] == p)
def live(e, p): return collections.Counter(shape(c) for c in e["claims"].get(p, []) if c.get("rank") != "deprecated")  # duplicates count
wrong = []
for k in H:  # each P1 and P42 as planned: value, evidence (P29) and references
    d = heresy_payload(k, q)
    for p in ("P1", "P42"):  # exactly the planned statements: none missing, none extra
        if planned(d, p) != live(F[q[k]], p): wrong.append(f"{k} {p}")
for k in COUNCILS:  # the two councils' class as well
    if planned(council_payload(k), "P1") != live(F[q[k]], "P1"): wrong.append(f"{k} P1")
for k in H:  # P56 on all twelve: the planned distinctions, and none elsewhere
    want = sum((planned(distinct_payload(a, b, q), "P56") for a, b in DISTINCT if a == k), collections.Counter())
    if want != live(F[q[k]], "P56"): wrong.append(f"P56 {k}")
print("read back:", "all correct" if not wrong else f"WRONG {wrong}"); print(json.dumps(q))
if wrong: sys.exit(1)
