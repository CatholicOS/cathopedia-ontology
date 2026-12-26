import json,os,urllib.request,urllib.parse,time
A="https://data.cathopedia.org/w/api.php"
RUN=str(int(time.time()))  # a cache in front of the API serves a repeated URL as it was: each run asks with its own
def get(**p):
    p.update(format="json",formatversion="2",maxlag="5",_=RUN)
    for i in range(6):
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request(A+"?"+urllib.parse.urlencode(p),headers={"User-Agent":"cathopedia-report/1.0"}),timeout=90))
            if 'error' in d: raise Exception(d['error'])
            return d
        except Exception as e: err=e; time.sleep(3*(i+1))
    raise err
ids=[]
for ns in (120,122):
    c={}
    while True:
        d=get(action="query",list="allpages",apnamespace=ns,aplimit=500,apfilterredir="nonredirects",**c)
        ids+=[p['title'].split(':')[1] for p in d['query']['allpages']]
        if 'continue' not in d: break
        c=d['continue']
print(len(ids))
out={}
for i in range(0,len(ids),50):
    out.update(get(action="wbgetentities",ids="|".join(ids[i:i+50]))['entities']); time.sleep(.3)
os.makedirs("cache",exist_ok=True)
json.dump(out,open("cache/entities.json","w"))
print(len(out))
