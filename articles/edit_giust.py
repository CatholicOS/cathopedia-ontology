import sys,os; sys.dont_write_bytecode=True
sys.path.insert(0,"..")
import create_foundation as cf
cf.API="https://it.cathopedia.org/w/api.php"; a=cf.Api()
T="Giustificazione"; BASE="2026-11-25T21:17:24Z"
r=a.call(action="query",titles=T,prop="revisions",rvprop="timestamp|ids|user",formatversion=2)["query"]["pages"][0]["revisions"][0]
print("live:",r)
if r["timestamp"]!=BASE: sys.exit("STOPPED: the page changed since the version I corrected")
real=os.path.expanduser; cf.os.path.expanduser=lambda p: real(p.replace("bot.env","bot-it.env")); tok=a.login()
print(a.call(True,action="edit",title=T,text=open(T+".wiki",encoding="utf-8").read(),baserevid=r["revid"],basetimestamp=BASE,nocreate=1,summary="Verifica delle fonti: testo ufficiale italiano della Dichiarazione congiunta, rimandi WA, Agostino, Zwingli, adesioni successive",token=tok,**{"assert":"user"})["edit"])
