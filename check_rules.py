#!/usr/bin/env python3
"""Consistency rules of rules.json. `check_rules.py` reads the whole live repository (read only); exit 1 when a rule is broken."""
import json,os,sys,time
HERE=os.path.dirname(os.path.abspath(__file__)); R=json.load(open(HERE+"/rules.json",encoding="utf-8"))
def vals(e,p):
    o=[]
    for c in e.get("claims",{}).get(p,[]):
        if c.get("rank")=="deprecated": continue
        v=c["mainsnak"].get("datavalue",{}).get("value"); o.append(v.get("id") if isinstance(v,dict) and "id" in v else (v if isinstance(v,str) else json.dumps(v) if v is not None else c["mainsnak"]["snaktype"]))
    return o
def check(E):
    """E: {id: entity}; returns the broken rules. Transitive over P2."""
    bad=[]; up={k:vals(e,"P2") for k,e in E.items()}
    def anc(x):
        s=set(); st=[x]
        while st:
            y=st.pop()
            for z in up.get(y,[]):
                if z not in s: s.add(z); st.append(z)
        return s
    for k,e in E.items():
        p1=vals(e,"P1"); classes=set(p1).union(*[anc(c) for c in p1])
        for c in R["closed_classes"]:
            if c["class"] in classes and k not in c["members"]: bad.append(f"{k}: instance of {c['class']} {c['name']}, which is closed to {', '.join(c['members'])}")
        for x in up[k]:
            if x in R["no_subclass_of"]: bad.append(f"{k}: subclass of {x} is forbidden")
        if len(p1)!=len(set(p1)): bad.append(f"{k}: the same class twice")
        if k in anc(k): bad.append(f"{k}: subclass of itself")
        for w in R["closed_parts"]:
            if w["whole"] in vals(e,"P39") and k not in w["members"]: bad.append(f"{k}: parts of {w['name']} ({w['whole']}) are closed")
        for q in R["class_requires"]:
            if classes&set(q["classes"]) and not vals(e,q["property"]): bad.append(f"{k}: class {sorted(classes&set(q['classes']))} requires {q['property']}")
        for q in R["property_requires_class"]:
            for p in q["properties"]:
                if vals(e,p) and not classes&set(q["classes"]): bad.append(f"{k}: {p} requires an instance of {', '.join(q['classes'])}")
        for q in R["property_requires_property"]:
            if vals(e,q["property"]) and not vals(e,q["requires"]): bad.append(f"{k}: {q['property']} requires {q['requires']}")
        for q in R["property_excludes_class"]:
            if vals(e,q["property"]) and q["class"] in classes: bad.append(f"{k}: {q['property']} excludes instance of {q['class']}")
        only=R["only_properties"].get(k)
        if only is not None:
            for p in e.get("claims",{}):
                if p not in only: bad.append(f"{k}: property {p} is not allowed (only {', '.join(only)})")
                elif only[p] and set(vals(e,p))-set(only[p]): bad.append(f"{k}: {p} may only have {only[p]}")
        for f in R["forbidden"]:
            if k not in f["items"]: continue
            for p in ([f["property"]] if isinstance(f["property"],str) else f["property"]):
                v=set(vals(e,p)); v=v-set(f["allowed"]) if "allowed" in f else v&set(f["not"]) if "not" in f else v
                if p=="P1" and "not" in f: v|=classes&set(f["not"])
                if v: bad.append(f"{k}: {p} {sorted(v)}: {f['why']}")
        for p,s in R["property_subjects"].items():
            if vals(e,p) and k not in s: bad.append(f"{k}: {p} may be used only on {', '.join(s)}")
        for p,s in R["property_values"].items():
            if set(vals(e,p))-set(s): bad.append(f"{k}: {p} may have only {', '.join(s)}")
        for p,x in R["exact_values"].get(k,{}).items():
            if set(vals(e,p))-set(x): bad.append(f"{k}: {p} may be only {x}")
            elif p in ("P9","P10","P11") and set(vals(e,p))!=set(x): bad.append(f"{k}: {p} must be {x}")
        for p,q in R.get("qualifiers",{}).items():
            if vals(e,p): bad.append(f"{k}: {p} is a qualifier only (of {', '.join(q['of'])})")
            for sp,sts in e.get("claims",{}).items():
                for i,st in enumerate(sts):
                    if st.get("rank")=="deprecated": continue
                    qv=[x.get("datavalue",{}).get("value",{}).get("id",x["snaktype"]) for x in st.get("qualifiers",{}).get(p,[])]
                    if qv and sp not in q["of"]: bad.append(f"{k}: {p} qualifies only {', '.join(q['of'])}, not {sp}")
                    elif sp in q["of"]:
                        if "values" in q and set(qv)-set(q["values"]): bad.append(f"{k}: {p} on {sp} may be only {', '.join(q['values'])}, not {sorted(set(qv)-set(q['values']))}")
                        if "languages" in q:
                            # one diagnostic per offending value, with its text, so an added one is never taken for one already there;
                            # a value with no language (somevalue, novalue, another type) is never in the list
                            for x in st.get("qualifiers",{}).get(p,[]):
                                v=x.get("datavalue",{}).get("value") if x["snaktype"]=="value" else None
                                l=v.get("language") if isinstance(v,dict) else None
                                if l not in q["languages"]:
                                    what=f"{l} {json.dumps(v.get('text'),ensure_ascii=False)}" if l else f"(no language: {x['snaktype'] if v is None else json.dumps(v,ensure_ascii=False)})"
                                    # the statement too: the same value on another statement is another violation
                                    sid=st.get("id") or f"{json.dumps(st.get('mainsnak',{}).get('datavalue',{}).get('value'),ensure_ascii=False)} #{i}"
                                    bad.append(f"{k}: {p} on {sp} {sid} may be only in {', '.join(q['languages'])}, not {what}")
                        if q.get("exactly_one") and len(qv)!=1: bad.append(f"{k}: each {sp} needs exactly one {p} ({len(qv)} on {vals({'claims':{sp:[st]}},sp)})")
    for p,n in R["max_subjects"].items():
        if sum(bool(vals(e,p)) for e in E.values())>n: bad.append(f"{p}: more than {n} items have it")
    for c in R["closed_classes"]:
        have={k for k,e in E.items() if c["class"] in vals(e,"P1")}
        if c["complete"] and have!=set(c["members"]): bad.append(f"{c['class']} {c['name']}: members are {sorted(have)}, not {c['members']}")
    return bad
CACHE=os.path.join(os.path.dirname(os.path.abspath(__file__)),"report","cache","claims.json")
OVERLAP=600      # seconds: recentchanges is asked again from this long before the last read, for rows that appear late
FULL_EVERY=7*86400  # a full download at least this often, for changes later than the overlap
def _fetch(api,ids,E):
    """Reads the claims of ids into E: an id the wiki no longer has (deleted, or now a redirect) leaves E."""
    for i in range(0,len(ids),50):
        part=ids[i:i+50]
        got=api.call(action="wbgetentities",ids="|".join(part),props="claims|info")["entities"]
        for q in part: E.pop(q,None)
        for q,e in got.items():
            if "missing" not in e and "redirects" not in e: E[q]=e
def _now(api):
    return api.call(action="query",curtimestamp=1)["curtimestamp"]
def _before(ts,seconds):
    import datetime
    t=datetime.datetime.strptime(ts,"%Y-%m-%dT%H:%M:%SZ")-datetime.timedelta(seconds=seconds)
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")
class _locked:
    """One process at a time reads, refreshes or saves the cache."""
    def __enter__(self):
        import fcntl
        os.makedirs(os.path.dirname(CACHE),exist_ok=True)
        self.f=open(CACHE+".lock","w"); fcntl.flock(self.f,fcntl.LOCK_EX); return self
    def __exit__(self,*x):
        self.f.close()
def _save(c):
    import tempfile
    fd,tmp=tempfile.mkstemp(dir=os.path.dirname(CACHE),prefix="claims.",suffix=".tmp")
    with os.fdopen(fd,"w") as f: json.dump(c,f)
    os.replace(tmp,CACHE)
def load(api):
    """The claims of every item and property. One full download, kept in report/cache/claims.json; after that
    only the entities recentchanges lists since the last read (less a margin), and those this client wrote
    (mark_written), are read again; a full download again every FULL_EVERY. Reading the whole repository at
    every write is a burden on the wiki."""
    with _locked():
        c=None
        if os.path.exists(CACHE):
            try:
                with open(CACHE) as f: c=json.load(f)
            except ValueError: c=None
            if c and time.time()-c.get("full",0)>FULL_EVERY: c=None
        if c is None:
            ts=_now(api); E={}; ids=[]
            for ns in (120,122):
                k={}
                while True:
                    r=api.call(action="query",list="allpages",apnamespace=ns,apfilterredir="nonredirects",aplimit="max",**k); ids+=[t["title"].split(":")[-1] for t in r["query"]["allpages"]]
                    if "continue" not in r: break
                    k={"apcontinue":r["continue"]["apcontinue"]}
            _fetch(api,ids,E); full=time.time()
        else:
            E=c["entities"]; full=c["full"]
            ts=_now(api); changed=set(c.get("written",[])); k={}
            while True:
                r=api.call(action="query",list="recentchanges",rcnamespace="120|122",rcstart=_before(c["ts"],OVERLAP),rcdir="newer",rcprop="title|ids",rctype="edit|new|log",rclimit="max",**k)
                # a revision the copy already has is not read again (the overlap lists the recent ones twice)
                changed|={q for x in r["query"]["recentchanges"] for q in [x["title"].split(":")[-1]]
                          if not x.get("revid") or x["revid"]>E.get(q,{}).get("lastrevid",0)}
                if "continue" not in r: break
                k={"rccontinue":r["continue"]["rccontinue"]}
            _fetch(api,sorted(changed),E)
        _save({"ts":ts,"full":full,"written":[],"entities":E})
        return E
def mark_written(qid):
    """An entity this client just wrote: read again at the next load, whatever recentchanges says."""
    if not qid: return
    with _locked():
        if not os.path.exists(CACHE): return
        with open(CACHE) as f: c=json.load(f)
        c["written"]=sorted(set(c.get("written",[]))|{qid}); _save(c)
def forget():
    """Drops the cache: the next load downloads everything again."""
    with _locked():
        if os.path.exists(CACHE): os.remove(CACHE)
def overlay(E,qid,data):
    """E with the claims of a wbeditentity call applied to qid ('NEW' for a new entity)."""
    import copy
    e=copy.deepcopy(E.get(qid,{"claims":{}})); cl=e.get("claims") or {}; 
    if isinstance(cl,list): cl={}
    add=data.get("claims",[]); add=[c for x in add.values() for c in x] if isinstance(add,dict) else add
    for c in add:
        if "id" in c:
            for p in list(cl):
                cl[p]=[x for x in cl[p] if x.get("id")!=c["id"]]
                if not cl[p]: del cl[p]
        if "remove" in c: continue
        cl.setdefault(c["mainsnak"]["property"],[]).append(c)
    e["claims"]=cl; return {**E,qid:e}
if __name__=="__main__":
    from create_foundation import Api
    E=load(Api()); b=check(E); print(len(E),"entities;",len(b),"rules broken"); [print("BROKEN",x) for x in b]
    for c in R["closed_classes"]:
        if not c["complete"]: print("open until complete:",c["name"],len(c["members"]),"of",c["size"])
    sys.exit(bool(b))
