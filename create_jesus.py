#!/usr/bin/env python3
"""P41 and Q109 Jesus Christ, the two P41 statements, the new definition of Q3, Wikidata Q302 moved to Q109, articles relinked with a fresh-render test."""
import json,sys,time
from create_foundation import Api
G=["it","en","la","es","fr","de","pt"]; L=open("draft9.txt",encoding="utf-8").read().strip().split("\n"); T={}
for h,b in zip(L[::2],L[1::2]):
    f=b.split("|"); assert len(f)==14; T[h.split()[0]]=(dict(zip(G,f[::2])),dict(zip(G,f[1::2])))
assert list(T)==["P41","Q109"]
D3={"it":"seconda Persona della Santissima Trinità, eternamente generato dal Padre, vero Dio e vero uomo","en":"Second Person of the Most Holy Trinity, eternally begotten of the Father, true God and true man","la":"secunda Persona Sanctissimae Trinitatis, a Patre aeternaliter genitus, verus Deus et verus homo","es":"segunda Persona de la Santísima Trinidad, eternamente engendrado del Padre, verdadero Dios y verdadero hombre","fr":"deuxième Personne de la Très Sainte Trinité, éternellement engendré du Père, vrai Dieu et vrai homme","de":"zweite Person der Heiligsten Dreifaltigkeit, ewig vom Vater gezeugt, wahrer Gott und wahrer Mensch","pt":"segunda Pessoa da Santíssima Trindade, eternamente gerado do Pai, verdadeiro Deus e verdadeiro homem"}
api=Api()
def ids(ns): return sorted((t["title"].split(":")[-1] for t in api.call(action="query",list="allpages",apnamespace=ns,aplimit="max")["query"]["allpages"]),key=lambda x:int(x[1:]))
assert ids(120)==[f"Q{n}" for n in range(1,109)] and ids(122)==[f"P{n}" for n in range(1,41)]
def it(q): return {"type":"wikibase-entityid","value":{"entity-type":"item","id":q}}
def sn(p,v): return {"snaktype":"value","property":p,"datavalue":v}
def s(x): return {"type":"string","value":x}
def same(q): return {"mainsnak":sn("P41",it(q)),"type":"statement","rank":"normal","qualifiers":{"P29":[sn("P29",it("Q35"))]},"references":[
 {"snaks":{"P4":[sn("P4",it("Q19"))],"P28":[sn("P28",s("468"))]},"snaks-order":["P4","P28"]},
 {"snaks":{"P4":[sn("P4",it("Q27")),sn("P4",it("Q21"))],"P28":[sn("P28",s("DB 215"))]},"snaks-order":["P4","P28"]}]}
e3=api.call(action="wbgetentities",ids="Q3",props="claims|sitelinks")["entities"]["Q3"]
wd=[c for c in e3["claims"]["P3"] if c["mainsnak"]["datavalue"]["value"]=="Q302"]; assert len(wd)==1 and e3["sitelinks"]["itcathopedia"]["title"]=="Gesù Cristo"
print("guards ok")
if "--apply" not in sys.argv: sys.exit("dry run")
src=open("link_rest.py",encoding="utf-8").read(); ns={"__name__":"x"}; exec(src[:src.index("tok =")],ns); source,fresh=ns["source"],ns["fresh"]
tok=api.login(); B={"assert":"bot","bot":1,"token":tok}
def ed(**k): r=api.call(True,action="wbeditentity",**k,**B); time.sleep(1); return r["entity"]["id"]
def txt(t): return {"labels":{l:{"language":l,"value":t[0][l]} for l in G},"descriptions":{l:{"language":l,"value":t[1][l]} for l in G}}
J=lambda d: json.dumps(d,ensure_ascii=False)
assert ed(new="property",data=J({**txt(T["P41"]),"datatype":"wikibase-item"}),summary="is the same Person as")=="P41"
assert ed(new="item",data=J(txt(T["Q109"])),summary="Jesus Christ")=="Q109"
c={k:v for k,v in wd[0].items() if k!="id"}
ed(id="Q109",data=J({"claims":[same("Q3"),c]}),summary="The same Person as God the Son")
ed(id="Q3",data=J({"descriptions":{l:{"language":l,"value":D3[l]} for l in G},"claims":[same("Q109"),{"id":wd[0]["id"],"remove":""}]}),summary="The same Person as Jesus Christ; definition; Q302 moved to Q109")
tx={t:source(t) for t in ("Gesù Cristo","Figlio di Dio")}
for t in tx: assert fresh(t,tx[t])[0],t
def link(q,t):
    k=dict(id=q,linksite="itcathopedia",token=tok,bot=1,summary="Link to the article",**{"assert":"bot"})
    if t: k["linktitle"]=t
    api.call(True,action="wbsetsitelink",**k)
link("Q3",None); link("Q109","Gesù Cristo"); link("Q3","Figlio di Dio"); time.sleep(6)
for t in tx: print(t,fresh(t,tx[t]))
