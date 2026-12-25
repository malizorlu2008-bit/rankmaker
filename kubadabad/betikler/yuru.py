"""Yurunebilirlik testi: 1.70 m boy, 25 cm yaricapli oyuncu avludan baslayip nerelere ulasabiliyor?"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,math
from collections import deque
from mathutils import Vector;from mathutils.bvhtree import BVHTree
import views,buyuk,arazi
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=R+'/fin/Kubadabad_Sarayi.glb')
V=[];F=[];n=0
for o in bpy.data.objects:
    if o.type=='MESH' and o.get('carpisma'):
        M=o.matrix_world;k=len(V);V+=[M@v.co for v in o.data.vertices];F+=[tuple(i+k for i in p.vertices) for p in o.data.polygons];n+=1
T=BVHTree.FromPolygons(V,F);print('carpisma nesnesi',n,'yuz',len(F));dn=Vector((0,0,-1));st=.25
def floor(x,y,z):
    h=T.ray_cast(Vector((x,y,z+.62)),dn,1.6);return h[0].z if h[0] is not None else None
def free(x,y,z):
    for q in(.75,1.1,1.45):
        if T.find_nearest(Vector((x,y,z+q)),.25)[0] is not None:return False
    return T.ray_cast(Vector((x,y,z+.7)),Vector((0,0,1)),1.0)[0] is None
def flood(x,y,z,lim=900000):
    s={};q=deque([(round(x/st),round(y/st),z)]);s[(round(x/st),round(y/st),round(z))]=z
    while q and len(s)<lim:
        i,j,z=q.popleft()
        for a,b in((1,0),(-1,0),(0,1),(0,-1)):
            u,v=i+a,j+b
            if not(-115<u*st<80 and -186<v*st<9):continue
            f=floor(u*st,v*st,z)
            if f is None or abs(f-z)>.55 or f<-.6 or (u,v,round(f)) in s:continue
            if free(u*st,v*st,f):s[(u,v,round(f))]=f;q.append((u,v,f))
    return s
s=flood(10,-10,7.65);print('ulasilan hucre',len(s));P={}
for (i,j,_),z in s.items():P.setdefault((i,j),[]).append(z)
def var(poly,zz):
    x0,y0,x1,y1=poly;return sum(1 for (i,j),l in P.items() if x0<i*st<x1 and y0<j*st<y1 and any(abs(z-zz)<.9 for z in l))
yok=[]
for o in buyuk.ODA:
    c=var((o[1],-o[4],o[3],-o[2]),7.6)
    if c<4:yok.append(o[0])
for n_,a,b,c,d in(('taht_eyvani',40.8,9,45,14),('teras',52,10,70,40),('halvet',12,33.7,16.4,38.2),('ilik',9.3,33.8,11.4,41.3),('sicak',12,38.8,21,41.3),('avlu_D1',9,25.3,15.4,31.5),('avlu_D2',16.5,25.3,19.4,31.5),('koridor',20.4,24,21.4,33)):
    if var((a,-d,c,-b),7.6)<4:yok.append(n_)
def yakin(p,r=1.5):return any((i*st-p[0])**2+(j*st-p[1])**2<r*r and any(abs(z-p[2])<1.3 for z in l) for (i,j),l in P.items())
import kucuk
zI=lambda u,v:(lambda p:(p[0],p[1],float(arazi.H(p[0],p[1]))+.4))(views.I(u,v,0))
for r in kucuk.R:
    p=views.ks((r[1]+r[3])/2,(r[2]+r[4])/2,0)
    if not yakin(p):yok.append('KS_'+r[0])
for n_,p in(('KS_dam',views.ks(18.5,10,7.95)),('KS_bahce',views.ks(11.6,26.2,-.4)),('KS_guney_loca',views.ks(5.9,20.4,.84)),('KS_kuzey_loca',views.ks(17.3,20.4,.84)),('kayikhane_1',views.kh(4,6.5,.55)),('kayikhane_2',views.kh(4,18,.05)),('sekili_yol_A',zI(345,147.5)),('sekili_yol_B',zI(290,160)),('kopru_portal',zI(388,166))):
    if not yakin(p):yok.append(n_)
print('ULASILAMAYAN:',yok or 'yok')
if len(sys.argv)>1:
    names=[];fo=[]
    for o in bpy.data.objects:
        if o.type=='MESH' and o.get('carpisma'):fo+=[o.name]*len(o.data.polygons)
    for t,p in(('eyvan',(39.8,-11.8,6)),('eyvan2',(41.3,-11.8,6.35)),('H1kapi',(30.0,-32.5,6)),('H1once',(30.0,-31.2,6)),('H3kapi',(39.2,-32.5,6)),('teras',(39.2,-34.5,6)),('eyvankapi',(48.9,-12.9,6.35)),('sut',(39.2,-20,6))):
        x,y,z=p;f=floor(x,y,z);print(t,'zemin',f,'serbest',f is not None and free(x,y,f),[ (fo[h[2]],round(h[3],2)) for h in(T.find_nearest(Vector((x,y,(f or z)+q)),.3) for q in(.75,1.1,1.45)) if h[0] is not None],(x_:=round(x/st),round(y/st),round(f or 0)) in s)
