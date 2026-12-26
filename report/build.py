"""Build index.html, the public report on data.cathopedia.org, from cache/entities.json (written by fetch.py).
Run fetch.py first, then this. Every figure in the page is computed here; the prose is in tpl.html."""
import html, json, re, sys, urllib.parse, datetime
from collections import Counter
from fam import E, L, ids, S, n, pre, mart, fam
e = html.escape
D = "https://data.cathopedia.org/wiki/"; I = "https://it.cathopedia.org/wiki/"
f = lambda x: f"{x:,}".replace(',', '.')
q = lambda i, t=None: f'<a href="{D}{"Property" if i[0] == "P" else "Item"}:{i}">{e(t or L(i))}</a>'
w = lambda t, s=None: f'<a href="{I}{urllib.parse.quote(t.replace(" ", "_"))}">{e(s or t)}</a>'
art = lambda i: (E[i].get('sitelinks') or {}).get('itcathopedia', {}).get('title')
desc = lambda i: E[i].get('descriptions', {}).get('it', {}).get('value', '')
cl = lambda i: E[i].get('claims') or {}
val = lambda s: s.get('mainsnak', s).get('datavalue', {}).get('value', {})
Q = sorted([i for i in E if i[0] == 'Q'], key=n); P = sorted([i for i in E if i[0] == 'P'], key=n)
ST = [(i, p, s) for i in Q for p, ss in cl(i).items() for s in ss]
refd = lambda s: {y['datavalue']['value']['id'] for r in s.get('references', []) for y in r['snaks'].get('P4', [])}
EXT = {p for p in P if E[p].get('datatype') == 'external-id'}
POPE = next(i for i in Q if L(i) == 'Romano Pontefice')

# groups for the report: the families of fam.py, the people of the Martyrology, the popes, the groups of saints
G = {k: list(v) for k, v in fam.items()}
G['mart'], G['papi'], G['gruppi'] = [], [], []
EXTRA = {**{x: 'persone' for x in S('7533-7538,7596,7787,7945,7946')}, **{x: 'fonti' for x in S('7539,7540,7789,7790,7941,7944,7947')},
         **{x: 'maria' for x in S('7570-7578')}, 7786: 'uomo', 7788: 'chiesa', 7942: 'mod', 7943: 'mod'}
for i in mart:
    p1 = ids(i, 'P1')
    if n(i) in EXTRA: k = EXTRA[n(i)]
    elif POPE in p1 and n(i) >= 7541: k = 'papi'
    elif 'Q32' in p1: k = 'mart'
    elif any(L(x).startswith('gruppo di') for x in p1): k = 'gruppi'
    else: sys.exit(f"no group for {i} {L(i)}")
    G[k].append(i)
FAM = [('mart', 'Persone del Martirologio Romano', 'Le persone commemorate nell’edizione del 2004: nome, elogio, identificativo, stato di canonizzazione; per alcune, nome religioso e secolare.'),
 ('papi', 'Romani Pontefici', 'Tutti i papi dell’elenco della Santa Sede che non erano già tra le persone del Martirologio.'),
 ('gruppi', 'Gruppi di santi e di martiri', 'I gruppi commemorati in un solo elogio, come i martiri di una stessa persecuzione, con i loro membri.'),
 ('cel', 'Celebrazioni e giorni liturgici', 'Domeniche, solennità, feste, memorie e ferie proprie, con grado, precedenza, colore e titolo nel Messale.'),
 ('persone', 'Apostoli, santi del Calendario, classi di persone', 'Le persone celebrate nel Calendario romano generale; classi come vescovo, vergine, dottore della Chiesa; gli stati di canonizzazione; alcune cariche.'),
 ('morale', 'Grazia, vita morale, preghiera', 'Virtù, peccati, Decalogo, giustificazione, forme di preghiera.'),
 ('cat', 'Categorie di Cathopedia', 'Ogni pagina di categoria, con l’argomento di cui tratta e la classe di cose che contiene.'),
 ('sacr', 'Sacramenti e liturgia', 'I sette sacramenti, i gradi dell’Ordine, tempi, gradi e colori liturgici, i libri liturgici come concetto.'),
 ('dio', 'Dio, la Trinità, Gesù Cristo', 'Le tre Persone, relazioni e missioni divine, attributi, titoli e misteri della vita di Cristo.'),
 ('fonti', 'Fonti, concili, documenti, codici', 'Le opere citate come fonte sono anch’esse elementi: così ogni riferimento è un collegamento.'),
 ('chiesa', 'Chiesa, Rivelazione, Bibbia', 'Note della Chiesa, Magistero, Tradizione, stati di vita, nozioni bibliche, basiliche.'),
 ('disc', 'Discipline teologiche e filosofiche', 'Teologia, filosofia, diritto canonico e le loro parti.'),
 ('uomo', 'Creazione, uomo, novissimi', 'Natura e persona, angeli, morte, giudizio, vita eterna.'),
 ('maria', 'Maria', 'La Madre di Dio, i dogmi mariani, misteri della sua vita, titoli e apparizioni.'),
 ('eresie', 'Eresie e dottrine condannate', 'Ciascuna con l’atto del Magistero che la condanna, quando è registrato; non giudica le persone.'),
 ('mod', 'Elementi di servizio', '«Affermato», «derivato», la classe delle categorie, testo e nota dell’elogio.')]
assert set(G) == {k for k, _, _ in FAM}, set(G) ^ {k for k, _, _ in FAM}
assert sum(len(G[k]) for k, _, _ in FAM) == len(Q)

def bar(k, t, d):
    n_ = len(G[k]); a = sum(bool(art(i)) for i in G[k])
    return f'<li><div><h3><a href=#c-{k}>{t}</a></h3><p>{d}</p></div><div class=m><b>{f(n_)}</b><span class=t><i style="width:{100*a/n_:.1f}%"></i></span><small>{f(a)} con voce su Cathopedia</small></div></li>'

SRC = [('Martirologio Romano, 2004', {'Q962'}, 'Il giorno e l’elogio di ogni persona, il nome latino, lo stato di santo o beato nel 2004.'),
 ('Martirologio Romano, edizione italiana della CEI', {'Q7944'}, 'I nomi italiani, religiosi e secolari, delle persone commemorate.'),
 ('Acta Apostolicae Sedis e Acta Sanctae Sedis', {'Q7789', 'Q7790'}, 'Beatificazioni e canonizzazioni, con la data e il papa che le ha celebrate.'),
 ('Bollettino della Sala Stampa della Santa Sede', {'Q7941'}, 'Le canonizzazioni più recenti, finché il volume degli Acta non è pubblicato.'),
 ('I Romani Pontefici, elenco della Santa Sede', {'Q7540'}, 'Ogni papa, con le date del pontificato.'),
 ('Calendario romano generale e decreti di aggiornamento', {'Q534', 'Q567', 'Q694', 'Q729', 'Q824', 'Q963', 'Q964', 'Q965'}, 'Grado delle celebrazioni, titolo dei santi, giorno.'),
 ('Messale Romano: latino 2002, italiano 2020, inglese 2011', {'Q635', 'Q1095', 'Q1096'}, 'Titolo stampato di ogni celebrazione, con la pagina; note storiche sui santi.'),
 ('Norme generali per l’ordinamento dell’anno liturgico', {'Q511'}, 'Precedenza (tabella del n. 59), tempi liturgici.'),
 ('Ordinamento generale del Messale Romano', {'Q533'}, 'Colori liturgici (n. 346).'),
 ('Catechismo della Chiesa Cattolica', {'Q19'}, 'Fonte principale per la dottrina; citato per numero.'),
 ('Sacra Scrittura', {'Q18'}, 'Citata per capitolo e versetto.'),
 ('Concili, documenti pontifici, codici canonici', {'Q24', 'Q25', 'Q27', 'Q28', 'Q30', 'Q34', 'Q76', 'Q77', 'Q156', 'Q157', 'Q158', 'Q159', 'Q160', 'Q187', 'Q190', 'Q197', 'Q198', 'Q202', 'Q203', 'Q240', 'Q261', 'Q427', 'Q512', 'Q60'}, 'Da Efeso a Dei Verbum e Lumen gentium; Veritatis gaudium per le discipline; i Codici del 1917, 1983 e delle Chiese orientali.'),
 ('Summa Theologiae', {'Q20'}, 'Relazioni e nozioni divine, linguaggio analogico, virtù.'),
 ('Denzinger, Enchiridion symbolorum', {'Q21', 'Q22'}, 'Indicato accanto al concilio o al documento, con il numero DB o DS.'),
 ('Hạnh các Thánh Tử đạo Việt Nam', {'Q7947'}, 'Le vite dei martiri del Vietnam della Conferenza episcopale vietnamita: le cariche civili di alcuni di loro.')]
used = set().union(*(refd(s) for _, _, s in ST)); listed = set().union(*[s for _, s, _ in SRC])
assert used <= listed, used - listed
srcs = lambda S_: sum(bool(refd(s) & S_) for _, _, s in ST)
sv = sorted([(srcs(s), t, d) for t, s, d in SRC], reverse=True); mx = sv[1][0]
src = ''.join(f'<li><div><h3>{t}</h3><p>{d}</p></div><div class=m><b>{f(c)}</b><span class="t s{" cut" if c > mx else ""}"><i style="width:{min(100, 100*c/mx):.1f}%"></i></span></div></li>' for c, t, d in sv if c)
RATIO = round(sv[0][0] / sv[1][0])

PG = [('Modello generale', S('1-4,24,28,29,39,40,45,55,56,64,74')), ('Dio, le Persone divine, la creazione', S('5-23,33-36,41')),
      ('Vita di Cristo ed eventi', S('25-27,30-32,38')), ('Chiesa, sacramenti, dottrina', S('37,42-44,52,62,75')),
      ('Santi, papi e persone del Martirologio', S('71-73,76-81')), ('Diritto e documenti', S('46-51,67,68')),
      ('Celebrazioni e libri liturgici', S('57-61,63,65,66,69,70')), ('Categorie', S('53,54'))]
assert sorted(x for _, s in PG for x in s) == [n(i) for i in P], set(n(i) for i in P) ^ {x for _, s in PG for x in s}
props = ''.join(f'<details><summary>{t} <span>{len(s)}</span></summary><ul class=cat>' + ''.join(f'<li>{q("P%d" % x)} <small>P{x}</small> {e(desc("P%d" % x))}</li>' for x in sorted(s)) + '</ul></details>' for t, s in PG)
def row(i): a = art(i); return f'<li>{q(i)} <small>{i}</small> {e(desc(i))}' + (f' <em>Voce: {w(a)}</em>' if a else '') + '</li>'
cat = ''
for k, t, _ in FAM:
    v = G[k]; extra = ''
    if k == 'mart':
        v = [i for i in G[k] if art(i)]
        extra = f'<p class=n>Sono elencate qui le sole {f(len(v))} persone già collegate a una voce. Tutte le altre si trovano con la ricerca del <a href="https://data.cathopedia.org/wiki/Special:Search">repository</a>.</p>'
    cat += f'<details id=c-{k}><summary>{t} <span>{f(len(G[k]))}</span></summary>{extra}<ul class=cat>' + ''.join(map(row, v)) + '</ul></details>'

linked = {art(i) for i in Q if art(i)}
cand = {i: h for i, h in json.load(open('cand.json')).items()
        if i in E and not art(i) and h not in linked and re.match(r"(San |Santa |Sant'|Santo |Beato |Beata |Papa )", h)}
C = sorted(cand, key=n)
cl_ = ''.join(f'<li>{q(i)} <small>{i}, {e(desc(i).replace("Martirologio Romano, ", ""))}</small> → {w(cand[i])}</li>' for i in C)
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
exr = sorted(((yr(s), [y['datavalue']['value'] for r in s.get('references', []) for y in r['snaks'].get('P28', [])]) for s in P72[ex]))
assert exr[0][1][0].startswith('88 (1996)') and exr[2][1][0].startswith('104 (2012)'), exr
cnt = lambda p: sum(p_ == p for _, p_, _ in ST); ppl = lambda *ps: len({i for i, p_, _ in ST if p_ in ps})
P77 = Counter(L(val(x)['id']) for _, p_, s in ST if p_ == 'P76' for x in s.get('qualifiers', {}).get('P77', []))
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
    NMART=f(len(G['mart'])), NPAPI=f(sum(POPE in ids(i, 'P1') for i in Q)), NPAPINEW=f(len(G['papi'])), NGRUPPI=f(len(G['gruppi'])),
    NP72=f(sum(map(len, P72.values()))), NP72P=f(len(P72)), NSANTI=f(cur['santo'] + cur['santo canonizzato']), NCANON=f(cur['santo canonizzato']),
    NBEATI=f(cur['beato']), NHIST=f(len(hist)), NRAISED=f(NRAISED), NBULL=f(srcs({'Q7941'})),
    EXB1=exs[0][1][0], EXB2=exs[1][1][0], EXC=exs[2][1][0], EXCP=re.sub(r'^(.*) papa$', r'papa \1', exs[2][2][0]), EXQ=ex,
    NP71=f(cnt('P71')), NP76=f(cnt('P76')), NP76P=f(ppl('P76')), NTEXT=f(P77["testo dell'elogio"]), NNOTE=f(P77["nota dell'elogio"]),
    NNAMEP=f(ppl('P78', 'P79')), NNAMEV=f(cnt('P78') + cnt('P79')), NP80=f(cnt('P80')), NP80P=f(ppl('P80')), CER=cer,
    NHUM=f(sum('Q32' in ids(i, 'P1') for i in Q)), NCUR=f(len(G['mart']) + len(G['gruppi'])), NPRE=f(len(pre)),
    BARS=''.join(bar(*x) for x in FAM), SRC=src, RATIO=str(RATIO), PROPS=props, CAT=cat, CAND=cl_, NCAND=f(len(C)), NOART=''.join(row(i) for i in na),
    NNA=f(len(na)), NCON=f(conc), NEW=wl(new), RED=wl(red), NLISTED=f(len(pre) + sum(bool(art(i)) for i in G['mart']) + len(G['papi']) + len(G['gruppi'])))
MESI = 'gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre'.split()
d = datetime.date.today(); V['DATE'] = f'{d.day} {MESI[d.month-1]} {d.year}'
t = open('tpl.html').read().replace('{{STYLE}}', open('style.part').read()).replace('{{SCRIPT}}', open('script.part').read())
for k, v in V.items(): t = t.replace('{{%s}}' % k, v)
t = re.sub(r'\[\[([QP]\d+)\|([^\]]+)\]\]', lambda m: q(m[1], m[2]), t); t = re.sub(r'\[\[w:([^\]]+)\]\]', lambda m: w(m[1]), t)
assert '{{' not in t and '[[' not in t, re.findall(r'\{\{\w+\}\}|\[\[[^\]]*\]\]', t)[:5]
open('index.html', 'w').write(t)
print(len(t), {k: v for k, v in V.items() if len(v) < 40})
