import json
G=["it","en","la","es","fr","de","pt"]; L=open("draft7.txt").read().strip().split("\n"); items=[]; md=[]
for h,b in zip(L[::2],L[1::2]):
    q,rest=h.split(" ",1); art,src=rest.split(" # "); f=b.split("|"); assert len(f)==14,(q,len(f))
    e={"id":q,"labels":dict(zip(G,f[::2])),"descriptions":dict(zip(G,f[1::2])),"article":art,"source":src}; assert all(len(d)<=250 for d in f); items.append(e)
    md.append(f"**{q}** · article *{art}* · {src}"+(" · class Q81 sacrament" if int(q[1:])<95 else "")+"\n\n| | Label | Definition |\n|---|---|---|\n"+"".join(f"| {l} | {e['labels'][l]} | {e['descriptions'][l]} |\n" for l in G))
assert [i["id"] for i in items]==[f"Q{n}" for n in range(89,109)]
json.dump({"languages":G,"properties":[],"items":items},open("foundation7.json","w"),ensure_ascii=False,indent=1)
open("doc7.md","w").write("\n".join(md)); print(len("\n".join(md)))
