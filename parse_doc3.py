import re,html,json,sys,glob
r=open(sys.argv[1],encoding='utf8').read()
i=r.index('Texts in seven languages'); r=r[i:r.index("heading='2'",i)]
r=r.replace('\\"','"')
out={}; cur=None
for p in re.findall(r"<paragraph [^>]*>(.*?)</paragraph>",r,re.S):
    t=html.unescape(re.sub(r'<[^>]+>','',p)).strip()
    m=re.fullmatch(r'([PQ]\d+)( \((item|date)\))?',t)
    if m: cur=m[1]; out[cur]={"id":cur,"datatype":{"item":"wikibase-item","date":"time",None:None}[m[3]],"labels":{},"descriptions":{}}; continue
    m=re.match(r'(it|en|la|es|fr|de|pt) (.+?): (.+)$',t,re.S)
    if m and cur: out[cur]["labels"][m[1]]=m[2].strip(); out[cur]["descriptions"][m[1]]=m[3].strip()
L=["it","en","la","es","fr","de","pt"]
P=[e for k,e in out.items() if k[0]=='P']; Q=[e for k,e in out.items() if k[0]=='Q']
assert [e["id"] for e in P]==["P30","P31","P32"] and [e["id"] for e in Q]==[f"Q{n}" for n in range(37,63)],out.keys()
for e in P+Q:
    assert set(e["labels"])==set(L)==set(e["descriptions"]),e
    for l in L: assert len(e["descriptions"][l])<=250 and '\\' not in e["descriptions"][l]+e["labels"][l] and '<' not in e["descriptions"][l],e
json.dump({"languages":L,"properties":P,"items":Q},open("foundation4.json","w"),ensure_ascii=False,indent=1)
print(len(P),len(Q)); print(Q[3]); print(P[2]); print(Q[14])
