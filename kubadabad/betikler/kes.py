"""Modeli duzlemle keser: gercek plan/kesit poligonlari -> fin/cizim.json"""
import bpy,sys,json,math,time
import numpy as np
from shapely.geometry import LineString,Polygon,mapping
from shapely.ops import polygonize,unary_union
from shapely import set_precision
sys.path.insert(0,'work')
bpy.ops.wm.open_mainfile(filepath='work/final.blend')
dg=bpy.context.evaluated_depsgraph_get()
ATLA=('Dag','Bitki','Cim','Agac','Ot','Isik','Kaya','Kamis','Cali','Servi','Su_','Gol')
O=[]
for o in bpy.data.objects:
    if o.type!='MESH' or len(o.data.polygons)==0:continue
    cs=[c.name for c in o.users_collection];n=o.name
    m=o.data;v=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',v);v=v.reshape(-1,3);M=np.array(o.matrix_world);v=v@M[:3,:3].T+M[:3,3]
    m.calc_loop_triangles();t=np.empty(len(m.loop_triangles)*3,np.int32);m.loop_triangles.foreach_get('vertices',t);O.append((n,cs,v,t.reshape(-1,3)))
def kes(P0,N,U,V,sec,lim=None):
    P0,N,U,V=(np.array(q,float) for q in(P0,N,U,V));out={}
    for n,cs,v,t in O:
        if not sec(n,cs):continue
        d=(v-P0)@N
        if d.min()>0 or d.max()<0:continue
        d=np.where(np.abs(d)<1e-5,1e-5,d);s=d[t]>0;k=s.any(1)&~s.all(1);T=t[k]
        if not len(T):continue
        L=[]
        for a in T:
            p=[]
            for i,j in((0,1),(1,2),(2,0)):
                x,y=a[i],a[j]
                if (d[x]>0)!=(d[y]>0):w=d[x]/(d[x]-d[y]);q=v[x]+(v[y]-v[x])*w-P0;p.append((round(float(q@U),3),round(float(q@V),3)))
            if len(p)==2 and p[0]!=p[1]:L.append(LineString(p))
        if not L:continue
        g=unary_union(L)
        ps=list(polygonize(g));
        if ps:
            sg_=np.array([l.coords for l in L]);x1,y1,x2,y2=sg_[:,0,0],sg_[:,0,1],sg_[:,1,0],sg_[:,1,1]
            for p in ps:
                r=p.representative_point();k=(y1>r.y)!=(y2>r.y);xx=x1[k]+(r.y-y1[k])*(x2[k]-x1[k])/(y2[k]-y1[k])
                if (xx>r.x).sum()%2:out.setdefault(n,[]).append([list(map(list,p.exterior.coords))]+[list(map(list,q.coords)) for q in p.interiors])
    return out

import cmath
from yerlesim import KSk,KSt
kr=lambda x,y,z:(lambda w:(w.real,w.imag,z))(KSk*(x-1j*y)+KSt)
ku=(KSk.real,KSk.imag,0);kv=(KSk.imag*-1,KSk.real,0) # yerel x ve +sol
MIM=('BuyukSaray','KucukSaray','TaliYapilar','Surlar','BS_Cati','BS_Tam','BS_Hamam','BS_Teras','Kayikhane')
khu=cmath.exp(-32.6j*math.pi/180)
KE={ # ad: P0,N,U,V, u0,u1,v0,v1 (metre), koleksiyonlar
 'bs_plan':((0,0,9.55),(0,0,1),(1,0,0),(0,1,0),-3,81,-50,3,('BuyukSaray','BS_Tam','BS_Hamam','BS_Teras','Surlar')),
 'bs_kesitA':((0,-11.75,0),(0,-1,0),(1,0,0),(0,0,1),-8,92,-2,17,MIM),
 'bs_kesitB':((37.2,0,0),(-1,0,0),(0,-1,0),(0,0,1),-14,86,-2,17,MIM),
 'ks_plan':((*kr(0,0,0)[:2],8.2),(0,0,1),ku,kv,-7,29,-29,4,('KucukSaray',)),
 'ks_kesit':((*kr(11.3,0,0)[:2],0),tuple(-q for q in ku),tuple(-q for q in kv),(0,0,1),-8,44,-1,17,MIM),
 'ks_kesit2':((*kr(0,12.3,0)[:2],0),tuple(-q for q in kv),tuple(q for q in ku),(0,0,1),-6,29,-1,17,('KucukSaray',)),
 'kh_kesit':((-90.2+(khu*(14-0j)).real,-142.6+(khu*(14-0j)).imag,0),(khu.real*-1,-khu.imag,0),(khu.imag,-khu.real,0),(0,0,1),-8,32,-4,10,MIM),
}
if __name__=='__main__':
    import arazi as A
    J={}
    for k,(P0,N,U,V,u0,u1,v0,v1,C) in KE.items():
        r=kes(P0,N,U,V,lambda n,cs:any(c in C for c in cs));r={n:[[[ (round(x,3),round(y,3)) for x,y in h] for h in p] for p in q] for n,q in r.items()}
        J[k]=dict(kutu=(u0,u1,v0,v1),p=r)
        if V[2]==1:
            t=np.linspace(u0,u1,500);J[k]['zemin']=[(float(a),float(b)) for a,b in zip(t,np.asarray(A.H(P0[0]+U[0]*t,P0[1]+U[1]*t)))]
        print(k,len(r),sorted(r)[:60])
    # vaziyet: izdusum
    from shapely.geometry import MultiPoint
    iz={}
    for n,cs,v,t in O:
        if not any(c in MIM for c in cs):continue
        tri=v[t][:,:,:2];nn=np.cross(v[t][:,1]-v[t][:,0],v[t][:,2]-v[t][:,0]);k=nn[:,2]>1e-4;tr=tri[k]
        if not len(tr):continue
        g=unary_union([Polygon(q).buffer(.004) for q in tr]).buffer(.03).buffer(-.03).simplify(.04)
        L=[g] if g.geom_type=='Polygon' else list(getattr(g,'geoms',[]));iz[n]=dict(c=cs[0],z=float(v[:,2].max()),p=[[[ (round(x,2),round(y,2)) for x,y in h.coords] for h in [p.exterior,*p.interiors]] for p in L if p.area>.05])
    J['vaziyet']=iz
    xs=np.arange(-520,130,1.5);ys=np.arange(-250,92,1.5);X,Y=np.meshgrid(xs,ys);Z=np.asarray(A.H(X,Y));import cv2
    import contourpy;cg=contourpy.contour_generator(xs,ys,cv2.GaussianBlur(Z.astype(np.float32),(0,0),1.2));J['es']={str(l):[[(round(float(a),1),round(float(b),1)) for a,b in q] for q in cg.lines(l)] for l in np.arange(-3,24,.5)}
    f,o=contourpy.contour_generator(xs,ys,cv2.GaussianBlur(Z.astype(np.float32),(0,0),1.0),fill_type='OuterOffset').filled(-99,0);J['gol']=[[[(round(float(a),1),round(float(b),1)) for a,b in q[c0:c1]] for c0,c1 in zip(k[:-1],k[1:])] for q,k in zip(f,o)]
    json.dump(J,open('work/cizim.json','w'));import os;print(os.path.getsize('work/cizim.json')/1e6,'MB')
