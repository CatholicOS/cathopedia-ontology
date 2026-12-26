import sys,os; sys.dont_write_bytecode=True
sys.path.insert(0,"..")
import create_foundation as cf
cf.API="https://it.cathopedia.org/w/api.php"; a=cf.Api()
real=os.path.expanduser; cf.os.path.expanduser=lambda p: real(p.replace("bot.env","bot-it.env")); tok=a.login()
for T in ["Mariologia","Categoria:Dogmi mariani"]:
    r=a.call(action="query",titles=T,prop="revisions",rvprop="timestamp|ids|content",rvslots="main",formatversion=2)["query"]["pages"][0]["revisions"][0]
    x=r["slots"]["main"]["content"]; o="[[Categoria:Dogmatica| ]]"; assert x.count(o)==1 and "Categoria:Teologia dogmatica" not in x
    x=x.replace(o,"[[Categoria:Teologia dogmatica| ]]")
    print(T, a.call(True,action="edit",title=T,text=x,baserevid=r["revid"],basetimestamp=r["timestamp"],nocreate=1,summary="Categoria:Dogmatica è un redirect a Categoria:Teologia dogmatica",token=tok,**{"assert":"user"})["edit"])
