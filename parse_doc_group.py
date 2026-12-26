#!/usr/bin/env python3
"""parse_doc_group.py MARKER OUT.json: texts of a group from the document update in the session transcript (the texts as put in the document)."""
import json,re,os,sys
f=os.path.expanduser("~/.claude/projects/-home-johnrdorazio-development-CatholicOS-org-crmedr/38d81b85-689e-4fc2-99f9-e68d9a4be3a2.jsonl"); t=None
for l in open(f):
    if sys.argv[1] in l:
        try: m=json.loads(l)["message"]["content"]
        except Exception: continue
        for c in m if isinstance(m,list) else []:
            if c.get("type")=="tool_use" and "Docs__update" in c["name"]:
                p=c["input"]["payload"]; p=json.loads(p) if isinstance(p,str) else p; x=p["ops"][0].get("source",{}).get("from",{}).get("content","")
                if sys.argv[1] in x: t=x
G=["it","en","la","es","fr","de","pt"]; E=[]
for m in re.finditer(r"\*\*([PQ]\d+)\*\* · (.*)\n\n((?:- .*\n){7})",t):
    e={"id":m[1],"head":m[2],"labels":{},"descriptions":{}}
    for l in m[3].strip().split("\n"):
        x=re.match(r"- (\w\w) \*\*(.+?)\*\*: (.+)",l); e["labels"][x[1]]=x[2]; e["descriptions"][x[1]]=x[3]
    assert list(e["labels"])==G and all(len(v)<=250 for v in e["descriptions"].values())
    a=re.match(r"\*(.+?)\*",e["head"]); e["article"]=a[1] if a else None
    if e["id"][0]=="P": e["datatype"]="monolingualtext" if "text in a language" in e["head"] else "wikibase-item"
    E.append(e)
json.dump({"languages":G,"properties":[e for e in E if e["id"][0]=="P"],"items":[e for e in E if e["id"][0]=="Q"]},open(sys.argv[2],"w"),ensure_ascii=False,indent=1); print(len(E),E[0]["id"],E[-1]["id"])
