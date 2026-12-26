import sys,os,re,json; sys.dont_write_bytecode=True
sys.path.insert(0,".."); sys.path.insert(0,"/tmp/claude-1000/-home-johnrdorazio-development-CatholicOS-org-crmedr/38d81b85-689e-4fc2-99f9-e68d9a4be3a2/scratchpad")
import create_foundation as cf; from itq import q
cf.API="https://it.cathopedia.org/w/api.php"; a=cf.Api()
T=["Fortezza","Temperanza"]
for t in T:
    x=open(t+".wiki",encoding="utf-8").read(); r=a.call(True,action="parse",title=t,text=x,contentmodel="wikitext",prop="text|categories|links|templates")["parse"]
    h=r["text"]["*"]; print("##",t,len(x),[c["*"] for c in r["categories"]],"RED:",[l["*"] for l in r["links"] if "exists" not in l and l["ns"]==0],"noTpl:",[l["*"] for l in r["templates"] if "exists" not in l],"err:",re.findall(r'class="[^"]*error[^"]*"[^>]*>[^<]{0,150}',h))
if "--apply" in sys.argv:
    real=os.path.expanduser; cf.os.path.expanduser=lambda p: real(p.replace("bot.env","bot-it.env")); tok=a.login()
    for t in T:
        assert q(action="query",titles=t)["query"]["pages"][0].get("missing")
        print(a.call(True,action="edit",title=t,text=open(t+".wiki",encoding="utf-8").read(),createonly=1,summary="Nuova voce: Sacra Scrittura, Magistero, Catechismo, san Tommaso",token=tok,**{"assert":"user"})["edit"])
