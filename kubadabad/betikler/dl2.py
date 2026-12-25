import json,urllib.request as U,os,concurrent.futures as F
def j(a): return json.load(U.urlopen(U.Request(f'https://api.polyhaven.com/files/{a}',headers={'User-Agent':'asset-fetch'}),timeout=60))
def g(u,p):
    if os.path.exists(p) and os.path.getsize(p)>0: return
    os.makedirs(os.path.dirname(p),exist_ok=True)
    d=U.urlopen(U.Request(u,headers={'User-Agent':'asset-fetch'}),timeout=180).read();open(p,'wb').write(d)
T=[]
M=[]
H=["qwantani_night_puresky"]
def tex(a):
    try:
        d=j(a)
        for k,n in(('Diffuse','d'),('nor_gl','n'),('Rough','r')):
            if k in d: g(d[k]['2k']['jpg']['url'],f'tex/{a}_{n}.jpg')
        return a,'ok'
    except Exception as e:return a,repr(e)[:80]
def mod(a):
    try:
        d=j(a);r='1k';b=d['blend'][r]['blend'];g(b['url'],f'mod/{a}/{a}.blend');s=b['size']
        for p,i in b['include'].items(): g(i['url'],f'mod/{a}/{p}');s+=i['size']
        return a,s//1000000
    except Exception as e:return a,repr(e)[:80]
def hdr(a):
    try:
        d=j(a);g(d['hdri']['4k']['hdr']['url'],f'hdri/{a}.hdr');return a,'ok'
    except Exception as e:return a,repr(e)[:80]
with F.ThreadPoolExecutor(12) as x:
    for r in list(x.map(tex,T))+list(x.map(mod,M))+list(x.map(hdr,H)): print(*r,end=' | ')
