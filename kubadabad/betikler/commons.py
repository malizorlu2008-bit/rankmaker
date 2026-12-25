import json,urllib.request as U,urllib.parse as P,os,re
def api(**k):
    k.update(format='json',action='query');return json.load(U.urlopen(U.Request('https://commons.wikimedia.org/w/api.php?'+P.urlencode(k),headers={'User-Agent':'asset-fetch/1.0'}),timeout=40))
seen={}
def cat(c,d=1):
    r=api(list='categorymembers',cmtitle=c,cmlimit=200)
    for m in r['query']['categorymembers']:
        if m['ns']==6: seen[m['title']]=1
        elif m['ns']==14 and d: cat(m['title'],d-1)
for c in ('Category:Kubadabad Palace','Category:Kubadabad','Category:Kubadabad Palace tiles','Category:Tiles from Kubadabad Palace','Category:Kubad Abad Palace'):
    try:cat(c,2)
    except Exception as e:print(c,e)
for q in ('Kubad Abad Palace tile Karatay','Kubadabad tile','Kubadabad star tile','Kubadabad Sarayı çini'):
    for o in (0,50):
        for m in api(list='search',srsearch=q,srnamespace=6,srlimit=50,sroffset=o)['query']['search']: seen[m['title']]=1
T=[t for t in seen if t.lower().endswith(('jpg','jpeg','png'))];print(len(T))
os.makedirs('wk',exist_ok=True);meta={}
import concurrent.futures as F
for i in range(0,len(T),40):
    r=api(titles='|'.join(T[i:i+40]),prop='imageinfo',iiprop='url|extmetadata|size',iiurlwidth=640)
    for p in r['query']['pages'].values():
        if 'imageinfo' not in p: continue
        ii=p['imageinfo'][0];e=ii['extmetadata'];meta[p['title']]=dict(u=ii['thumburl'],lic=e.get('LicenseShortName',{}).get('value'),by=re.sub('<[^>]+>','',e.get('Artist',{}).get('value','')).strip()[:60])
L=[k for k in meta if re.search('ubad',k)]
def g(a):
    i,k=a
    try:
        open(f'wk/{i:03d}.jpg','wb').write(U.urlopen(U.Request(meta[k]['u'],headers={'User-Agent':'asset-fetch/1.0'}),timeout=60).read());return ''
    except Exception as e:return str(e)
with F.ThreadPoolExecutor(3) as x: er=[r for r in x.map(g,enumerate(L)) if r]
print(len(L),er[:3]);json.dump([(k,meta[k]) for k in L],open('wk/meta.json','w'))
for i,k in enumerate(L): print(i,k[5:75],meta[k]['lic'],'|',meta[k]['by'][:30])
