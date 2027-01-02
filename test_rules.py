import check_rules as C
from create_foundation import Api
E=C.load(Api()); base=C.check(E)
def s(p,v): return {"mainsnak":{"snaktype":"value","property":p,"datavalue":{"value":{"id":v}}},"rank":"normal","id":"x"+p+v+"!"}
def t(q,*c): return [x for x in C.check(C.overlay(E,q,{"claims":[{k:v for k,v in s(*k2).items() if k!="id"} for k2 in c]})) if x not in base]
for q,c in [("Q109",("P1","Q32")),("Q109",("P1","Q6")),("Q109",("P25","Q5")),("Q109",("P12","Q10")),("NEW",("P1","Q6")),("Q5",("P1","Q6")),("Q3",("P1","Q32")),("Q3",("P1","Q13")),("Q1",("P1","Q8")),("Q1",("P10","Q2")),("NEW",("P2","Q6")),("Q33",("P1","Q32")),("NEW",("P1","Q81")),("NEW",("P1","Q111")),("Q4",("P41","Q109")),("Q2",("P39","Q1")),("Q2",("P10","Q3")),("NEW",("P1","Q112")),("NEW",("P5","Q1"))]:
    r=t(q,c); print("caught" if r else "MISSED",q,c,r[:1]); assert r
assert not t("NEW",("P1","Q32")); print("allowed cases pass")  # Q84 (ecumenical council) is a closed class since the councils were entered
import json
def refused(q,c):
    try: Api().guard({"action":"wbeditentity","id":q,"data":json.dumps({"claims":[{k:v for k,v in s(*c).items() if k!="id"}]})}); return None
    except SystemExit as e: return str(e)
assert refused("Q109",("P1","Q32")) and refused("Q5",("P1","Q6")) and not refused("Q61",("P24","Q48")); print("guard works:",refused("Q109",("P1","Q32")))
for q,c in [("NEW",("P1","Q168")),("Q183",("P39","Q167")),("Q184",("P39","Q169")),("Q3",("P1","Q166")),("Q109",("P1","Q166"))]:
    r=t(q,c); print("caught" if r else "MISSED",q,c,r[:1]); assert r
assert not t("NEW",("P1","Q166")); print("apostle stays open")
for q,c in [("NEW",("P44","Q93")),("NEW",("P48","Q5")),("Q196",("P50","Q190")),("Q227",("P53","Q1")),("Q1",("P17","Q130")),("Q9",("P17","Q222")),("Q3",("P17","Q222")),("Q246",("P24","Q9")),("Q246",("P23","Q135")),("Q252",("P39","Q227")),("Q252",("P1","Q87")),("Q227",("P52","Q249"))]:
    r=[x for x in t(q,c)]; print("caught" if r else "not caught",q,c,r[:1]); assert r
# P77 «citato in» qualifies each P76 exactly once, with Q7942 (text) or Q7943 (footnote).
def qst(p,v,quals=None):
    x={"mainsnak":{"snaktype":"value","property":p,"datavalue":{"value":v}},"rank":"normal"}
    if quals: x["qualifiers"]={qp:[{"snaktype":"value","property":qp,"datavalue":{"value":{"id":q}}} for q in qs] for qp,qs in quals.items()}
    return x
def q77(cl): return [x for x in C.check({"Q1":{"claims":cl}}) if "P77" in x]
assert not q77({"P76":[qst("P76","a/b",{"P77":["Q7942"]})]})
for n,cl in [("none",{"P76":[qst("P76","a/b")]}),("two",{"P76":[qst("P76","a/b",{"P77":["Q7942","Q7943"]})]}),("wrong value",{"P76":[qst("P76","a/b",{"P77":["Q5"]})]}),("on P71",{"P71":[qst("P71","mr:x",{"P77":["Q7942"]})]}),("main statement",{"P77":[qst("P77",{"id":"Q7942"})]})]:
    r=q77(cl); print("caught" if r else "MISSED","P77",n,r[:1]); assert r
# P84 «testo come stampato» qualifies P76 with any monolingual text, in la or it only.
def mt(t,l): return {"snaktype":"value","property":"P84","datavalue":{"value":{"text":t,"language":l},"type":"monolingualtext"}}
def p84(cl): return [x for x in C.check({"Q1":{"claims":cl}}) if "P84" in x]
ok=qst("P76","a/b",{"P77":["Q7942"]}); ok["qualifiers"]["P84"]=[mt("Petri (Lauréntii) X","la"),mt("Pietro (Lorenzo) X","it")]
assert not p84({"P76":[ok]})
en=qst("P76","a/b",{"P77":["Q7942"]}); en["qualifiers"]["P84"]=[mt("Peter X","en")]
on71=qst("P71","mr:x"); on71["qualifiers"]={"P84":[mt("X","la")]}
sv=qst("P76","a/b",{"P77":["Q7942"]}); sv["qualifiers"]["P84"]=[{"snaktype":"somevalue","property":"P84"}]
nv=qst("P76","a/b",{"P77":["Q7942"]}); nv["qualifiers"]["P84"]=[{"snaktype":"novalue","property":"P84"}]
for n,cl in [("in en",{"P76":[en]}),("somevalue",{"P76":[sv]}),("novalue",{"P76":[nv]}),("on P71",{"P71":[on71]}),("main statement",{"P84":[qst("P84",{"text":"X","language":"la"})]})]:
    r=p84(cl); print("caught" if r else "MISSED","P84",n,r[:1]); assert r
def e84(*t):
    st=qst("P76","a/b",{"P77":["Q7942"]}); st["qualifiers"]["P84"]=[mt(x,"en") for x in t]; return {"Q1":{"claims":{"P76":[st]}}}
new84=lambda a,b: [x for x in C.check(a) if x not in set(C.check(b))]
assert new84(e84("Peter","Paul"),e84("Peter")), "MISSED a second en P84 added beside one"
assert not new84(e84("Peter"),e84("Peter","Paul")) and not new84(e84("Peter"),e84("Peter")), "WRONG P84 repair or unchanged"
def two(a,b):
    sts=[]
    for n,t in (("1",a),("2",b)):
        st=qst("P76","a/"+n,{"P77":["Q7942"]}); st["id"]="Q1$"+n; st["qualifiers"]["P84"]=[mt(x,"en") for x in t]; sts.append(st)
    return {"Q1":{"claims":{"P76":sts}}}
assert new84(two(["Peter"],["Peter"]),two(["Peter"],[])), "MISSED the same en P84 added on another statement"
assert not new84(two(["Peter"],[]),two(["Peter"],[])), "WRONG unchanged en P84 on two statements"
print("P84 passes")
