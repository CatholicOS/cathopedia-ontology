import sys,os,json; sys.dont_write_bytecode=True
sys.path.insert(0,"..")
import create_foundation as cf
cf.API="https://it.cathopedia.org/w/api.php"; a=cf.Api()
T="Teodicea"
r=a.call(action="query",titles=T,prop="revisions",rvprop="timestamp|ids|user|content",rvslots="main",formatversion=2)["query"]["pages"][0]["revisions"][0]
x=r["slots"]["main"]["content"]; print("live:",r["revid"],r["user"],r["timestamp"])
R=[("si indica la disciplina [[teologia|teologica]] che si occupa","si indica la disciplina [[filosofia|filosofica]] che si occupa"),
("È una branca della [[teologia naturale]].","È una branca della [[teologia naturale]], che è parte della [[metafisica]]. Si distingue dalla [[teologia]] della sacra dottrina, che procede dalla [[Rivelazione]]: la teologia che è parte della filosofia «differisce per genere» da essa<ref>[[San Tommaso d'Aquino|Tommaso d'Aquino]], ''[[Summa Theologiae]]'', I, q. 1, a. 1, ad 2: «theologia quae ad sacram doctrinam pertinet, differt secundum genus ab illa theologia quae pars philosophiae ponitur».</ref>."),
("* [[Ragione]]\n","* [[Ragione]]\n* [[Filosofia]]\n"),
("{{Sezioni accessorie fine}}","{{Sezione accessoria|Note}}\n<references/>\n\n{{Sezioni accessorie fine}}"),
("[[Categoria:Teologia]]","[[Categoria:Metafisica]]")]
for o,n in R:
    assert x.count(o)==1,o; x=x.replace(o,n)
open(T+".wiki","w").write(x)
p=a.call(True,action="parse",title=T,text=x,contentmodel="wikitext",prop="text|categories|links")["parse"]
print("cats",[c["*"] for c in p["categories"]],"red",[l["*"] for l in p["links"] if "exists" not in l and l["ns"]==0],"errors",p["text"]["*"].count('class="error"'))
if "--apply" in sys.argv:
    real=os.path.expanduser; cf.os.path.expanduser=lambda p: real(p.replace("bot.env","bot-it.env")); tok=a.login()
    print(a.call(True,action="edit",title=T,text=x,baserevid=r["revid"],basetimestamp=r["timestamp"],nocreate=1,summary="Disciplina filosofica, parte della teologia naturale e della metafisica (Summa Theologiae I, q. 1, a. 1, ad 2)",token=tok,**{"assert":"user"})["edit"])
