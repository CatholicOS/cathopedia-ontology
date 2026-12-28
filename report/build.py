"""Build the public report on data.cathopedia.org from cache/entities.json (written by fetch.py).
`build.py` writes the Italian report, index.html, from tpl.html; `build.py en` the English one, en/index.html, from
tpl.en.html. Run fetch.py first. Every figure in the page is computed here; the prose is in the templates."""
import html, json, re, sys, urllib.parse, datetime
from collections import Counter
from fam import E, L, ids, S, n, pre, mart, fam
LANG = sys.argv[1] if len(sys.argv) > 1 else 'it'
assert LANG in ('it', 'en'), 'usage: build.py [en]'
EN = LANG == 'en'
tr = lambda it, en: en if EN else it
# text from the data, escaped as HTML and as this builder's own notation ([[...]] links, {{...}} placeholders), so that
# no later step can expand it
e = lambda s: html.escape(s).replace('[', '&#91;').replace('{', '&#123;')
D = "https://data.cathopedia.org/wiki/"; I = "https://it.cathopedia.org/wiki/"
f = lambda x: f"{x:,}" if EN else f"{x:,}".replace(',', '.')
def LB(i):  # label shown in the page: in the page's language, else Italian
    ls = E.get(i, {}).get('labels', {}); return (ls.get(LANG) or ls.get('it') or ls.get('la') or {}).get('value', i)
q = lambda i, t=None: f'<a href="{D}{"Property" if i[0] == "P" else "Item"}:{i}">{e(t or LB(i))}</a>'
w = lambda t, s=None: f'<a href="{I}{urllib.parse.quote(t.replace(" ", "_"))}">{e(s or t)}</a>'
art = lambda i: (E[i].get('sitelinks') or {}).get('itcathopedia', {}).get('title')
desc = lambda i: (E[i].get('descriptions', {}).get(LANG) or E[i].get('descriptions', {}).get('it') or {}).get('value', '')
cl = lambda i: E[i].get('claims') or {}
val = lambda s: s.get('mainsnak', s).get('datavalue', {}).get('value', {})
Q = sorted([i for i in E if i[0] == 'Q'], key=n); P = sorted([i for i in E if i[0] == 'P'], key=n)
ST = [(i, p, s) for i in Q for p, ss in cl(i).items() for s in ss]
refd = lambda s: {y['datavalue']['value']['id'] for r in s.get('references', []) for y in r['snaks'].get('P4', [])}
EXT = {p for p in P if E[p].get('datatype') == 'external-id'}
POPE = next(i for i in Q if L(i) == 'Romano Pontefice')

# groups for the report: the families of fam.py, the people of the Martyrology, the popes, the groups of saints
G = {k: list(v) for k, v in fam.items()}
G['mart'], G['menz'], G['papi'], G['gruppi'] = [], [], [], []
EXTRA = {**{x: 'persone' for x in S('7533-7538,7596,7787,7945,7946')}, **{x: 'fonti' for x in S('7539,7540,7789,7790,7941,7944,7947,7958,7959,7972-7985')}, **{x: 'eresie' for x in S('7960-7971')}, **{x: 'menz' for x in S('7986-8292')},
         **{x: 'maria' for x in S('7570-7578')}, 7786: 'uomo', 7788: 'chiesa', 7942: 'mod', 7943: 'mod', 7955: 'mod', 7956: 'mod'}
# the ranges above are the IDs the creation scripts were given; each must still be there, of its class
for xs, c in [(S('7986-8292'), 'Q32'), (S('7958,7959'), 'Q83'), (S('7960-7971'), 'Q150'), (S('7974-7985'), 'Q84')]:
    active = lambda i: [val(x).get('id') for x in cl(i).get('P1', []) if x.get('rank') != 'deprecated']
    wrong = [x for x in xs if f'Q{x}' not in E or c not in active(f'Q{x}')]
    assert not wrong, f"not instances of {c}: {wrong}"
assert [E[i]['labels']['it']['value'] for i in ('Q7972', 'Q7973')] == ['Geschichte der Kirche in ideengeschichtlicher Betrachtung', 'Historia de la Iglesia en la perspectiva de la historia del pensamiento']
# and the catalogue is complete, not cut short by an interrupted run: its last writes, the two P56 distinctions
assert {('Q7962', 'Q7963'), ('Q7963', 'Q7962')} <= {(i, v) for i in ('Q7962', 'Q7963') for v in ids(i, 'P56')}, 'P56 of Q7962/Q7963 missing'
cur = lambda i, p: [val(x).get('id') for x in cl(i).get(p, []) if x.get('rank') != 'deprecated']  # current statements only, as the rules read them
councils = [i for i in Q if 'Q84' in cur(i, 'P1')]  # the 21, each with the popes it sat under (create_councils.py's last kind of write)
assert not [x for x in S('7986-8292') if cl(f'Q{x}').get('P72')], 'a mentioned person has a canonization status'  # create_mentioned.py gives none
assert len(councils) == 21 and all(cur(i, 'P30') for i in councils), [i for i in councils if not cur(i, 'P30')]
for i in mart:
    p1 = ids(i, 'P1')
    if n(i) in EXTRA: k = EXTRA[n(i)]
    elif POPE in p1 and n(i) >= 7541: k = 'papi'
    elif 'Q32' in p1: k = 'mart'
    elif any(L(x).startswith('gruppo di') for x in p1): k = 'gruppi'
    else: sys.exit(f"no group for {i} {L(i)}")
    G[k].append(i)
FAM = [('mart', tr('Persone del Martirologio Romano', 'Persons of the Roman Martyrology'), tr('Le persone commemorate nell’edizione del 2004: nome, elogio, identificativo, stato di canonizzazione; per alcune, nome religioso e secolare.', 'The persons commemorated in the 2004 edition: name, eulogy, identifier, canonization status; for some, religious and secular name.')),
 ('menz', tr('Persone menzionate nel Martirologio Romano', 'Persons mentioned in the Roman Martyrology'), tr('Le persone che gli elogi nominano senza commemorarle, come persecutori, sovrani e figure bibliche: nome, identificativo Wikidata e identificativo nel Martirologio con il ruolo di persona menzionata; nessuno stato di canonizzazione.', 'The persons the eulogies name without commemorating them, such as persecutors, rulers and biblical figures: name, Wikidata identifier and Martyrology identifier with the role of mentioned person; no canonization status.')),
 ('papi', tr('Romani Pontefici', 'Roman Pontiffs'), tr('Tutti i papi dell’elenco della Santa Sede che non erano già tra le persone del Martirologio.', 'All the popes of the Holy See’s list who were not already among the persons of the Martyrology.')),
 ('gruppi', tr('Gruppi di santi e di martiri', 'Groups of saints and martyrs'), tr('I gruppi commemorati in un solo elogio, come i martiri di una stessa persecuzione, con i loro membri.', 'The groups commemorated in a single eulogy, such as the martyrs of one persecution, with their members.')),
 ('cel', tr('Celebrazioni e giorni liturgici', 'Celebrations and liturgical days'), tr('Domeniche, solennità, feste, memorie e ferie proprie, con grado, precedenza, colore e titolo nel Messale.', 'Sundays, solemnities, feasts, memorials and proper weekdays, with rank, precedence, colour and title in the Missal.')),
 ('persone', tr('Apostoli, santi del Calendario, classi di persone', 'Apostles, saints of the Calendar, classes of persons'), tr('Le persone celebrate nel Calendario romano generale; classi come vescovo, vergine, dottore della Chiesa; gli stati di canonizzazione; alcune cariche.', 'The persons celebrated in the General Roman Calendar; classes such as bishop, virgin, Doctor of the Church; the canonization statuses; some offices.')),
 ('morale', tr('Grazia, vita morale, preghiera', 'Grace, moral life, prayer'), tr('Virtù, peccati, Decalogo, giustificazione, forme di preghiera.', 'Virtues, sins, the Decalogue, justification, forms of prayer.')),
 ('cat', tr('Categorie di Cathopedia', 'Cathopedia categories'), tr('Ogni pagina di categoria, con l’argomento di cui tratta e la classe di cose che contiene.', 'Every category page, with the subject it treats and the class of things it contains.')),
 ('sacr', tr('Sacramenti e liturgia', 'Sacraments and liturgy'), tr('I sette sacramenti, i gradi dell’Ordine, tempi, gradi e colori liturgici, i libri liturgici come concetto.', 'The seven sacraments, the grades of Holy Orders, liturgical seasons, ranks and colours, liturgical books as a concept.')),
 ('dio', tr('Dio, la Trinità, Gesù Cristo', 'God, the Trinity, Jesus Christ'), tr('Le tre Persone, relazioni e missioni divine, attributi, titoli e misteri della vita di Cristo.', 'The three Persons, divine relations and missions, attributes, titles and mysteries of the life of Christ.')),
 ('fonti', tr('Fonti, concili, documenti, codici', 'Sources, councils, documents, codes'), tr('Le opere citate come fonte sono anch’esse elementi: così ogni riferimento è un collegamento.', 'The works cited as sources are items too, so every reference is a link.')),
 ('chiesa', tr('Chiesa, Rivelazione, Bibbia', 'Church, Revelation, Bible'), tr('Note della Chiesa, Magistero, Tradizione, stati di vita, nozioni bibliche, basiliche.', 'Marks of the Church, Magisterium, Tradition, states of life, biblical notions, basilicas.')),
 ('disc', tr('Discipline teologiche e filosofiche', 'Theological and philosophical disciplines'), tr('Teologia, filosofia, diritto canonico e le loro parti.', 'Theology, philosophy, canon law and their parts.')),
 ('uomo', tr('Creazione, uomo, novissimi', 'Creation, man, the last things'), tr('Natura e persona, angeli, morte, giudizio, vita eterna.', 'Nature and person, angels, death, judgment, eternal life.')),
 ('maria', tr('Maria', 'Mary'), tr('La Madre di Dio, i dogmi mariani, misteri della sua vita, titoli e apparizioni.', 'The Mother of God, the Marian dogmas, mysteries of her life, titles and apparitions.')),
 ('eresie', tr('Eresie e dottrine condannate', 'Heresies and condemned doctrines'), tr('Ciascuna con l’atto del Magistero che la condanna, quando è registrato; non giudica le persone.', 'Each with the act of the Magisterium that condemns it, when recorded; it does not judge persons.')),
 ('mod', tr('Elementi di servizio', 'Service items'), tr('«Affermato», «derivato», la classe delle categorie, testo e nota dell’elogio.', '“Stated”, “derived”, the class of categories, text and footnote of the eulogy.'))]
assert set(G) == {k for k, _, _ in FAM}, set(G) ^ {k for k, _, _ in FAM}
assert sum(len(G[k]) for k, _, _ in FAM) == len(Q)

def bar(k, t, d):
    n_ = len(G[k]); a = sum(bool(art(i)) for i in G[k])
    return f'<li><div><h3><a href=#c-{k}>{t}</a></h3><p>{d}</p></div><div class=m><b>{f(n_)}</b><span class=t><i style="width:{100*a/n_:.1f}%"></i></span><small>{f(a)} {tr("con voce su Cathopedia", "with a Cathopedia article")}</small></div></li>'

SRC = [(tr('Martirologio Romano, 2004', 'Roman Martyrology, 2004'), {'Q962'}, tr('Il giorno e l’elogio di ogni persona, il nome latino, lo stato di santo o beato nel 2004.', 'The day and eulogy of each person, the Latin name, the status of saint or blessed in 2004.')),
 (tr('Martirologio Romano, edizione italiana della CEI', 'Roman Martyrology, Italian edition of the CEI'), {'Q7944'}, tr('I nomi italiani, religiosi e secolari, delle persone commemorate.', 'The Italian names, religious and secular, of the persons commemorated.')),
 (tr('Acta Apostolicae Sedis e Acta Sanctae Sedis', 'Acta Apostolicae Sedis and Acta Sanctae Sedis'), {'Q7789', 'Q7790'}, tr('Beatificazioni e canonizzazioni, con la data e il papa che le ha celebrate.', 'Beatifications and canonizations, with the date and the pope who celebrated them.')),
 (tr('Bollettino della Sala Stampa della Santa Sede', 'Bulletin of the Holy See Press Office'), {'Q7941'}, tr('Le canonizzazioni più recenti, finché il volume degli Acta non è pubblicato.', 'The most recent canonizations, until the volume of the Acta is published.')),
 (tr('I Romani Pontefici, elenco della Santa Sede', 'The Roman Pontiffs, list of the Holy See'), {'Q7540'}, tr('Ogni papa, con le date del pontificato.', 'Every pope, with the dates of the pontificate.')),
 (tr('Calendario romano generale e decreti di aggiornamento', 'General Roman Calendar and decrees updating it'), {'Q534', 'Q567', 'Q694', 'Q729', 'Q824', 'Q963', 'Q964', 'Q965'}, tr('Grado delle celebrazioni, titolo dei santi, giorno.', 'Rank of the celebrations, title of the saints, day.')),
 (tr('Messale Romano: latino 2002, italiano 2020, inglese 2011', 'Roman Missal: Latin 2002, Italian 2020, English 2011'), {'Q635', 'Q1095', 'Q1096'}, tr('Titolo stampato di ogni celebrazione, con la pagina; note storiche sui santi.', 'Printed title of each celebration, with the page; historical notes on the saints.')),
 (tr('Norme generali per l’ordinamento dell’anno liturgico', 'Universal Norms on the Liturgical Year'), {'Q511'}, tr('Precedenza (tabella del n. 59), tempi liturgici.', 'Precedence (table of no. 59), liturgical seasons.')),
 (tr('Ordinamento generale del Messale Romano', 'General Instruction of the Roman Missal'), {'Q533'}, tr('Colori liturgici (n. 346).', 'Liturgical colours (no. 346).')),
 (tr('Catechismo della Chiesa Cattolica', 'Catechism of the Catholic Church'), {'Q19'}, tr('Fonte principale per la dottrina; citato per numero.', 'Main source for doctrine; cited by paragraph number.')),
 (tr('Sacra Scrittura', 'Sacred Scripture'), {'Q18'}, tr('Citata per capitolo e versetto.', 'Cited by chapter and verse.')),
 (tr('Concili, documenti pontifici, codici canonici', 'Councils, papal documents, canonical codes'), {'Q23', 'Q24', 'Q25', 'Q26', 'Q27', 'Q28', 'Q30', 'Q7958', 'Q7959', 'Q34', 'Q76', 'Q77', 'Q156', 'Q157', 'Q158', 'Q159', 'Q160', 'Q187', 'Q190', 'Q197', 'Q198', 'Q202', 'Q203', 'Q240', 'Q261', 'Q427', 'Q512', 'Q60'}, tr('Da Efeso a Dei Verbum e Lumen gentium; Veritatis gaudium per le discipline; i Codici del 1917, 1983 e delle Chiese orientali.', 'From Ephesus to Dei Verbum and Lumen gentium; Veritatis gaudium for the disciplines; the Codes of 1917, 1983 and of the Eastern Churches.')),
 (tr('Summa Theologiae', 'Summa Theologiae'), {'Q20'}, tr('Relazioni e nozioni divine, linguaggio analogico, virtù.', 'Divine relations and notions, analogical language, virtues.')),
 (tr('Denzinger, Enchiridion symbolorum', 'Denzinger, Enchiridion symbolorum'), {'Q21', 'Q22'}, tr('Indicato accanto al concilio o al documento, con il numero DB o DS.', 'Given beside the council or document, with the DB or DS number.')),
 (tr('Joseph Lortz, Storia della Chiesa (edizione spagnola)', 'Joseph Lortz, History of the Church (Spanish edition)'), {'Q7973'}, tr('Il papa sotto cui si tenne un concilio, quando Denzinger non lo indica; citata per volume e paragrafo.', 'The pope under whom a council sat, where Denzinger does not give him; cited by volume and section.')),
 (tr('Hạnh các Thánh Tử đạo Việt Nam', 'Hạnh các Thánh Tử đạo Việt Nam'), {'Q7947'}, tr('Le vite dei martiri del Vietnam della Conferenza episcopale vietnamita: le cariche civili di alcuni di loro.', 'The lives of the martyrs of Vietnam by the Vietnamese Bishops’ Conference: the civil offices of some of them.'))]
used = set().union(*(refd(s) for _, _, s in ST)); listed = set().union(*[s for _, s, _ in SRC])
assert used <= listed, used - listed
srcs = lambda S_: sum(bool(refd(s) & S_) for _, _, s in ST)
sv = sorted([(srcs(s), t, d) for t, s, d in SRC], reverse=True); mx = sv[1][0]
src = ''.join(f'<li><div><h3>{t}</h3><p>{d}</p></div><div class=m><b>{f(c)}</b><span class="t s{" cut" if c > mx else ""}"><i style="width:{min(100, 100*c/mx):.1f}%"></i></span></div></li>' for c, t, d in sv if c)
RATIO = round(sv[0][0] / sv[1][0])

PG = [(tr('Modello generale', 'General model'), S('1-4,24,28,29,39,40,45,55,56,64,74')), (tr('Dio, le Persone divine, la creazione', 'God, the divine Persons, creation'), S('5-23,33-36,41')),
      (tr('Vita di Cristo ed eventi', 'Life of Christ and events'), S('25-27,30-32,38')), (tr('Chiesa, sacramenti, dottrina', 'Church, sacraments, doctrine'), S('37,42-44,52,62,75,83')),
      (tr('Santi, papi e persone del Martirologio', 'Saints, popes and persons of the Martyrology'), S('71-73,76-82')), (tr('Diritto e documenti', 'Law and documents'), S('46-51,67,68')),
      (tr('Celebrazioni e libri liturgici', 'Celebrations and liturgical books'), S('57-61,63,65,66,69,70')), (tr('Categorie', 'Categories'), S('53,54'))]
assert sorted(x for _, s in PG for x in s) == [n(i) for i in P], set(n(i) for i in P) ^ {x for _, s in PG for x in s}
props = ''.join(f'<details><summary>{t} <span>{len(s)}</span></summary><ul class=cat>' + ''.join(f'<li>{q("P%d" % x)} <small>P{x}</small> {e(desc("P%d" % x))}</li>' for x in sorted(s)) + '</ul></details>' for t, s in PG)
def row(i): a = art(i); return f'<li>{q(i)} <small>{i}</small> {e(desc(i))}' + (f' <em>{tr("Voce", "Cathopedia article")}: {w(a)}</em>' if a else '') + '</li>'
cat = ''; nlisted = 0
for k, t, _ in FAM:
    v = G[k]; extra = ''
    if k == 'mart':
        v = [i for i in G[k] if art(i)]
        extra = '<p class=n>' + tr(f'Sono elencate qui le sole {f(len(v))} persone già collegate a una voce. Tutte le altre si trovano con la ricerca del <a href="https://data.cathopedia.org/wiki/Special:Search">repository</a>.',
                                   f'Only the {f(len(v))} persons already linked to an article are listed here. All the others can be found with the <a href="https://data.cathopedia.org/wiki/Special:Search">repository’s search</a>.') + '</p>'
    nlisted += len(v)
    cat += f'<details id=c-{k}><summary>{t} <span>{f(len(G[k]))}</span></summary>{extra}<ul class=cat>' + ''.join(map(row, v)) + '</ul></details>'

linked = {art(i) for i in Q if art(i)}
cand = {i: h for i, h in json.load(open('cand.json')).items()
        if i in E and not art(i) and h not in linked and re.match(r"(San |Santa |Sant'|Santo |Beato |Beata |Papa )", h)}
C = sorted(cand, key=n)
cl_ = ''.join(f'<li>{q(i)} <small>{i}, {e(re.sub(r"^(Martirologio Romano|Roman Martyrology), ", "", desc(i)))}</small> → {w(cand[i])}</li>' for i in C)
con = ['dio', 'maria', 'chiesa', 'sacr', 'uomo', 'disc', 'morale', 'eresie', 'fonti']
na = [i for k in con for i in G[k] if not art(i)]; conc = sum(len(G[k]) for k in con)
new = [('Peccato originale', 'Q132'), ('Sacra Tradizione', 'Q131'), ('Carità (virtù)', 'Q130'), ('Fortezza', 'Q133'), ('Temperanza', 'Q134'), ('Giustificazione', 'Q224'), ('Misericordia', 'Q225'), ('Attributi di Dio', 'Q331'), ('Dogmi mariani', 'Q330'), ('Vita consacrata', 'Q436')]
red = [('Giustizia di Dio', 'Q223'), ('Mariologia', 'Q238')]
for t, i in new + red: assert art(i) == t, (i, art(i))
wl = lambda v: ', '.join(f'{w(t)} ({q(i, i)})' for t, i in v)

# canonization status
yr = lambda s: [x['datavalue']['value']['time'][1:5] for x in s.get('qualifiers', {}).get('P32', [])]
P72 = {i: cl(i)['P72'] for i in Q if 'P72' in cl(i)}
cur = Counter(L(val(s)['id']) for ss in P72.values() for s in ss if s['rank'] == 'preferred')
hist = [i for i, ss in P72.items() if any(s['rank'] == 'normal' for s in ss)]
def raised(i):  # beato in the 2004 edition, canonized afterwards
    ss = P72[i]
    return any(L(val(s)['id']) == 'beato' and yr(s) == ['2004'] for s in ss) and any(s['rank'] == 'preferred' and L(val(s)['id']) == 'santo canonizzato' for s in ss)
NRAISED = sum(map(raised, P72))
ex = next(i for i in P72 if L(i) == 'Damiano de Veuster' and raised(i))
exs = sorted(((L(val(s)['id']), yr(s), [L(x['datavalue']['value']['id']) for x in s.get('qualifiers', {}).get('P73', [])]) for s in P72[ex]), key=lambda x: x[1])
assert [a for a, _, _ in exs] == ['beato', 'beato', 'santo canonizzato'] and exs[2][2], exs
EXPOPE = next(x['datavalue']['value']['id'] for s in P72[ex] if s['rank'] == 'preferred' for x in s.get('qualifiers', {}).get('P73', []))
exr = sorted(((yr(s), [y['datavalue']['value'] for r in s.get('references', []) for y in r['snaks'].get('P28', [])]) for s in P72[ex]))
assert exr[0][1][0].startswith('88 (1996)') and exr[2][1][0].startswith('104 (2012)'), exr
cnt = lambda p: sum(p_ == p for _, p_, _ in ST); ppl = lambda *ps: len({i for i, p_, _ in ST if p_ in ps})
P76C = [(i, s) for i, p_, s in ST if p_ == 'P76' and s.get('rank') != 'deprecated']  # current P76, as the rules count them
P77 = Counter(L(val(x)['id']) for _, s in P76C for x in s.get('qualifiers', {}).get('P77', []))
P82 = Counter(tuple(val(x)['id'] for x in s.get('qualifiers', {}).get('P82', [])) for _, s in P76C)
assert set(P82) <= {('Q7955',), ('Q7956',)}, {k: c for k, c in P82.items() if k not in {('Q7955',), ('Q7956',)}}  # every current P76: exactly one role
mn = lambda i, p, l: next(val(s)['text'] for s in cl(i)[p] if val(s)['language'] == l)
cer = next(i for i in Q if L(i) == 'Paola Elisabetta Cerioli')
assert (mn(cer, 'P78', 'it'), mn(cer, 'P79', 'it')) == ('Paola Elisabetta', 'Costanza Cerioli')
kham, ta, thin = 'Q1288', 'Q1287', 'Q1289'
for i, o in ((kham, 'án sát'), (ta, 'cai tổng'), (thin, 'cai tổng')): assert [L(x) for x in ids(i, 'P81')] == [o], i
noref = sum(1 for _, p_, s in ST if p_ not in EXT and not s.get('references'))

V = dict(DATE=datetime.date.today().strftime('%-d %B %Y'), NITEMS=f(len(Q)), NPROPS=f(len(P)), NREF=f(sum(bool(s.get('references')) for _, _, s in ST)),
    NST=f(len(ST)), NLINK=f(len(linked)), NCATL=f(sum(bool(art(i)) for i in G['cat'])), NWD=f(cnt('P3')), NEXT=f(sum(p_ in EXT for _, p_, _ in ST)),
    NNOREF=f(noref), NNOCL=f(sum(not cl(i) for i in Q)), NAFF=f(sum(1 for _, _, s in ST for x in s.get('qualifiers', {}).get('P29', []) if val(x).get('id') == 'Q35')),
    NDER=f(sum(1 for _, _, s in ST for x in s.get('qualifiers', {}).get('P29', []) if val(x).get('id') == 'Q36')),
    NMART=f(len(G['mart'])), NMENZ=f(len(G['menz'])), NPAPI=f(sum(POPE in ids(i, 'P1') for i in Q)), NPAPINEW=f(len(G['papi'])), NGRUPPI=f(len(G['gruppi'])),
    NP72=f(sum(map(len, P72.values()))), NP72P=f(len(P72)), NSANTI=f(cur['santo'] + cur['santo canonizzato']), NCANON=f(cur['santo canonizzato']),
    NBEATI=f(cur['beato']), NHIST=f(len(hist)), NRAISED=f(NRAISED), NBULL=f(srcs({'Q7941'})),
    EXB1=exs[0][1][0], EXB2=exs[1][1][0], EXC=exs[2][1][0], EXCP=LB(EXPOPE) if EN else re.sub(r'^(.*) papa$', r'papa \1', exs[2][2][0]), EXQ=ex,
    NP71=f(cnt('P71')), NP76=f(len(P76C)), NP76P=f(len({i for i, _ in P76C})), NTEXT=f(P77["testo dell'elogio"]), NNOTE=f(P77["nota dell'elogio"]), NCOMM=f(P82[('Q7955',)]), NMENT=f(P82[('Q7956',)]),
    NNAMEP=f(ppl('P78', 'P79')), NNAMEV=f(cnt('P78') + cnt('P79')), NP80=f(cnt('P80')), NP80P=f(ppl('P80')), CER=cer,
    NHUM=f(sum('Q32' in ids(i, 'P1') for i in Q)), NCUR=f(len(G['mart']) + len(G['gruppi'])), NPRE=f(len(pre)),
    BARS=''.join(bar(*x) for x in FAM), SRC=src, RATIO=str(RATIO), PROPS=props, CAT=cat, CAND=cl_, NCAND=f(len(C)), NOART=''.join(row(i) for i in na),
    NNA=f(len(na)), NCON=f(conc), NEW=wl(new), RED=wl(red), NLISTED=f(nlisted))
MESI = tr('gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre',
           'January February March April May June July August September October November December').split()
d = datetime.date.today(); V['DATE'] = f'{d.day} {MESI[d.month-1]} {d.year}'
script = open('script.part').read()
if EN: script = script.replace("'1 elemento trovato'", "'1 item found'").replace("' elementi trovati'", "' items found'")
t = open(tr('tpl.html', 'tpl.en.html')).read().replace('{{STYLE}}', open('style.part').read()).replace('{{SCRIPT}}', script)
# the values built as HTML go in as they are; every other value is text, from the data or not, and is escaped
HTML = {'BARS', 'SRC', 'PROPS', 'CAT', 'CAND', 'NOART', 'NEW', 'RED'}
t = re.sub(r'\{\{(\w+)\}\}', lambda m: V[m[1]] if m[1] in HTML else e(V[m[1]]), t)  # one pass: what goes in is not scanned again
t = re.sub(r'\[\[([QP]\d+)\|([^\]]+)\]\]', lambda m: q(m[1], m[2]), t); t = re.sub(r'\[\[w:([^\]|]+)(?:\|([^\]]+))?\]\]', lambda m: w(m[1], m[2]), t)
assert '{{' not in t and '[[' not in t, re.findall(r'\{\{\w+\}\}|\[\[[^\]]*\]\]', t)[:5]
import os; out = tr('index.html', 'en/index.html'); os.makedirs(os.path.dirname(out) or '.', exist_ok=True); open(out, 'w').write(t)
print(len(t), {k: v for k, v in V.items() if len(v) < 40})
