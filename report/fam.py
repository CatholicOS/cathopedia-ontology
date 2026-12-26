import json
from collections import Counter,OrderedDict
E=json.load(open("cache/entities.json")); n=lambda i:int(i[1:])
def L(i,l='it'):
    ls=E.get(i,{}).get('labels',{}); return (ls.get(l) or ls.get('la') or ls.get('en') or {}).get('value',i)
def ids(i,p): return [s['mainsnak']['datavalue']['value']['id'] for s in (E[i].get('claims') or {}).get(p,[]) if 'datavalue' in s['mainsnak']]
def S(s):
    o=set()
    for x in s.replace(' ','').split(','):
        a,_,b=x.partition('-'); o|=set(range(int(a),int(b or a)+1))
    return o
pre=sorted([i for i in E if i[0]=='Q' and n(i)<1116],key=n); mart=sorted([i for i in E if i[0]=='Q' and n(i)>=1116],key=n)
fam=OrderedDict()
R=[('eresie',S('148-155,379,424,432,433')),
('mod',S('35,36,262')),
('dio',S('1-4,6,9,14-17,33,38-43,46,47,63-75,78,86,88,101,109,204-212,218,222,223,225,241,242,244-246,331,380,383-386,391,397,398,401,422,449-454,456,568-570,634,636')),
('maria',S('5,108,124-126,330,637,638,645-655')),
('fonti',S('18-31,34,59,60,76,77,79,80,82-85,156-160,187,188,190,192-198,201-203,240,261,427,511-513,533,534,567,635,694,729,824,961-965,1094-1096,1108-1115')),
('disc',S('87,191,227-239,249-260,325-329,342-346')),
('chiesa',S('45,48-53,61,103,105,106,122,123,127,128,131,199,200,213-217,219-221,243,247,248,378,381,382,387,392,394,395,417,423,428-431,434-440,444-448,455,466,499,639,643,644,656-659,1104-1107')),
('sacr',S('54,55,81,89-94,100,104,161-165,189,375,414,441-443,459,461-465,467-485,508,514-532,535-541,571,572,1093,1097-1103')),
('uomo',S('7,8,10-13,32,44,56-58,96-99,102,107,353-356,388,390,393,396,399,400,457,458,460')),
('morale',S('95,110-121,129,130,132-147,224,226,357-374,389,402,404-413,415,416,418-421,486-507,509,510')),
('persone',S('37,62,166-186,640-642,692,693,695-708,719-728'))]
for i in pre:
    if L(i).startswith('Categoria:'): f='cat'
    elif 'Q514' in ids(i,'P1') or i=='Q586': f='cel'
    else:
        f=next((k for k,s in R if n(i) in s),None)
        if not f and ('Q32' in ids(i,'P1') or 'compagni' in L(i) or n(i) in (731,827)): f='persone'
    fam.setdefault(f or '??',[]).append(i)
if __name__=='__main__':
    for k,v in fam.items(): print('##',k,len(v),'con voce',sum(bool(E[i].get('sitelinks')) for i in v),'\n','; '.join(i+' '+L(i) for i in v) if k not in('cel','cat') else '')
    print(sum(map(len,fam.values())))
    print('P84',[L(i) for i in pre if 'Q84' in ids(i,'P1')])
    cel=fam['cel']; print(Counter(L(x) for i in cel for x in ids(i,'P57')),Counter(L(x) for i in cel for x in ids(i,'P39')))
    per=[i for i in fam['persone'] if 'Q32' in ids(i,'P1')]; print('persone umane pre',len(per),'con voce',sum(bool(E[i].get('sitelinks')) for i in per))
    M='gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre'.split()
    c=Counter(); 
    for i in mart: c[next(m for m in (E[i]['descriptions']['it']['value'].split()) if m.strip(',') in M).strip(',')]+=1
    print([(m,c[m]) for m in M],sum(c.values()))
    print('mart descr special',[E[i]['descriptions']['it']['value'] for i in mart if 'Wikidata' in E[i]['descriptions']['it']['value']][:3],sum('Wikidata' in E[i]['descriptions']['it']['value'] for i in mart))
    print('mart label langs',Counter(l for i in mart for l in E[i]['labels']))
    print('pre label langs',Counter(l for i in pre for l in E[i]['labels']))
    print('P3 pre',sum('P3' in (E[i].get('claims') or {}) for i in pre),'mart',sum('P3' in (E[i].get('claims') or {}) for i in mart))
    print('linked mart',[L(i)+'->'+E[i]['sitelinks']['itcathopedia']['title'] for i in mart if E[i].get('sitelinks')][:80])
    print('unsourced P1 pre classes',Counter(L(ids(i,'P1')[k]) for i in pre for k,s in enumerate((E[i].get('claims') or {}).get('P1',[])) if not s.get('references')))
    for x in ('Q924','Q960'):
        for p,ss in E[x]['claims'].items():
            for s in ss:
                v=s['mainsnak']['datavalue']['value']; v=L(v['id']) if isinstance(v,dict) and 'id' in v else v.get('text') if isinstance(v,dict) else v
                print(x,p,L(p),'=',v,[(L(r['snaks']['P4'][0]['datavalue']['value']['id']),[y['datavalue']['value'] for y in r['snaks'].get('P28',[])]) for r in s.get('references',[])])
    for x in ('Q1','Q2','Q3','Q4','Q109','Q54','Q246','Q155','Q5'):
        print('==',x,L(x),'|',E[x]['descriptions']['it']['value'])
        for p,ss in E[x]['claims'].items():
            for s in ss:
                v=s['mainsnak']['datavalue']['value']; v=L(v['id']) if isinstance(v,dict) and 'id' in v else v.get('text') if isinstance(v,dict) else v
                print('  ',p,L(p),'=',v,'; '.join(L(r['snaks']['P4'][0]['datavalue']['value']['id'])+' '+','.join(y['datavalue']['value'] for y in r['snaks'].get('P28',[])) for r in s.get('references',[])),[L(q['datavalue']['value']['id']) for q in s.get('qualifiers',{}).get('P29',[])])
