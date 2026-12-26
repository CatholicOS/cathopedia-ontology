#!/usr/bin/env python3
"""Labels of Q3 (God the Son) and Q4 (God the Holy Spirit); the former labels become aliases. Dry run unless --apply."""
import json,sys,time
from create_foundation import Api
N={"Q3":{"it":"Dio Figlio","en":"God the Son","la":"Deus Filius","es":"Dios Hijo","fr":"Dieu le Fils","de":"Gott Sohn","pt":"Deus Filho"},
"Q4":{"it":"Dio Spirito Santo","en":"God the Holy Spirit","la":"Deus Spiritus Sanctus","es":"Dios Espíritu Santo","fr":"Dieu le Saint-Esprit","de":"Gott Heiliger Geist","pt":"Deus Espírito Santo"}}
W={"it":"Verbo di Dio","en":"the Word of God","la":"Verbum Dei","es":"Verbo de Dios","fr":"Verbe de Dieu","de":"Wort Gottes","pt":"Verbo de Deus"}
api=Api()
def plan():
    E=api.call(action="wbgetentities",ids="Q3|Q4",props="labels|aliases|descriptions")["entities"]; D={}
    for q,n in N.items():
        e=E[q]; d={"labels":{},"aliases":{}}
        for l,x in n.items():
            old=e["labels"][l]["value"]; al=[a["value"] for a in e["aliases"].get(l,[])]
            new=[a for a in ([old] if old!=x else [])+al if a!=x]
            if q=="Q3" and W[l] not in new: new.append(W[l])
            assert e["descriptions"][l]["value"]!=x
            if old!=x: d["labels"][l]={"language":l,"value":x}
            if new!=al: d["aliases"][l]=[{"language":l,"value":a} for a in new]
            print(q,l,old,"->",x,"|",al,"->",new)
        if d["labels"] or d["aliases"]: D[q]=d
    return D
D=plan()
if "--apply" not in sys.argv: sys.exit("dry run")
t=api.login()
for q,d in D.items(): api.call(True,action="wbeditentity",id=q,data=json.dumps(d,ensure_ascii=False),token=t,bot=1,summary="Labels of the divine Persons",**{"assert":"bot"}); time.sleep(1)
time.sleep(3); print("LEFT",plan())
