from core import *
# ==== BUYUK SARAY — Acioglu cizim 1'den okunan plan olculeri (m) ====
K='BuyukSaray';Zt=.35
ODA=[# ad, x0,y0,x1,y1, tavan, zemin, zemin_malz, duvar_malz, cini(doku,yuk)
('avlu',7.6,1.4,21.5,31.7,99,0,'taszemin','dissiva',None),
('giris',22.7,8.4,26.6,16.9,4.1,0,'taszemin','siva',None),
('nobet',23.5,1.4,29.6,7.3,4.1,0,'tuglazemin','siva',None),
('cinili_oda',30.9,1.4,38.1,7.3,4.1,0,'tuglazemin','siva',('cini_sir',1.92)),
('yan_oda',39.1,1.4,48.1,7.4,4.1,0,'tuglazemin','siva',None),
('kuzey1',49.7,2.0,53.5,5.1,3.6,0,'tuglazemin','siva',None),('kuzey2',54.8,2.0,57.9,5.2,3.6,0,'tuglazemin','siva',None),
('salon',27.8,8.5,40.5,17.0,5.95,0,'taszemin','siva',('cini_sir',1.92)),
('gecit',41.4,16.1,42.5,17.95,4.1,0,'taszemin','siva',None),
('islak1',22.7,17.9,26.6,21.6,4.1,0,'taszemin','siva',None),('islak2',27.8,17.9,34.4,21.7,4.1,0,'taszemin','siva',('cini_kar',1.44)),
('harem1',23.5,23.3,28.6,31.8,4.1,0,'tuglazemin','siva',None),('harem2',29.6,23.3,35.2,31.8,4.1,0,'tuglazemin','siva',('cini_sir',1.92)),
('sofa',36.4,17.9,42.4,24.9,4.1,0,'taszemin','siva',None),('harem_eyvani',36.4,24.9,42.4,31.9,9,0,'tuglazemin','siva',None),
('R',43.8,16.6,48.1,22.5,4.1,0,'tuglazemin','siva',None),('S',44.1,23.8,47.9,31.9,4.1,0,'tuglazemin','siva',None)]
HUCRE=[(1.4,4.0),(5.5,8.5),(9.8,13.4),(14.7,18.1),(19.3,22.9),(24.1,27.2),(28.4,31.7)]
ODA+=[(f'hucre{i+1}',1.45,a,6.0,b,3.3,.2,'tuglazemin','siva',None) for i,(a,b) in enumerate(HUCRE)]
# kapilar: x0,y0,x1,y1,z0,uzengi,yon,kemer,kanat
KAPI=[(12.9,0,15.0,1.4,0,2.0,'y',.72,0),(20.2,8.0,22.7,10.5,0,2.55,'x',.72,2),(24.1,7.3,25.6,8.4,0,1.95,'y',.7,1),(26.6,9.3,27.8,10.9,0,2.2,'x',.7,0),
(36.6,7.3,38.1,8.5,0,2.0,'y',.7,0),(39.1,7.4,40.5,8.5,0,2.0,'y',.7,0),(48.1,1.6,49.7,2.8,0,1.9,'x',None,0),(53.5,3.0,54.8,4.1,0,1.9,'x',None,0),
(48.1,12.3,49.7,13.55,Zt,2.0,'x',.7,0),(30.0,17.0,31.2,17.9,0,2.0,'y',.7,0),(24.0,16.9,25.4,17.9,0,2.0,'y',.7,0),(40.5,16.1,41.45,17.0,0,2.3,'x',.7,0),
(28.6,23.3,29.6,24.3,0,2.05,'x',None,0),(35.2,23.3,36.4,24.3,0,2.05,'x',None,0),(42.4,21.2,43.8,22.5,0,2.0,'x',.7,0),(42.4,23.85,44.1,25.2,0,2.0,'x',.7,0),
(29.45,31.8,30.55,33.4,0,2.05,'y',.7,1),(38.6,31.8,39.9,33.4,0,2.1,'y',.7,1)]
KAPI+=[(6.0,(a+b)/2-.5,7.6,(a+b)/2+.5,.2,1.75,'x',.7,1) for a,b in HUCRE]
# pencereler: x0,y0,x1,y1,z0,yuk,yon,kemer,tur(sebeke/vitray)
PEN=[(21.4,3.6,23.5,4.6,1.3,1.4,'x',None,'s'),(21.4,13.2,22.7,14.2,1.3,1.4,'x',None,'s'),(21.4,18.6,22.7,19.5,1.5,1.2,'x',None,'s'),
(48.1,4.4,49.7,5.0,2.3,.8,'x',.7,'v'),(48.1,18.1,49.7,19.1,1.2,1.5,'x',None,'s'),(48.1,20.2,49.7,21.0,1.2,1.5,'x',None,'s'),(48.1,18.25,49.7,18.95,3.0,.45,'x',.7,'v'),
(47.9,26.0,49.7,27.0,1.2,1.4,'x',None,'s'),(47.9,29.0,49.7,30.0,1.2,1.4,'x',None,'s'),(45.4,31.9,46.4,33.5,1.2,1.4,'y',None,'s'),
(25.9,31.8,26.9,33.4,1.2,1.4,'y',None,'s'),(32.0,31.8,33.0,33.4,1.2,1.4,'y',None,'s'),(33.6,31.8,34.6,33.4,1.2,1.4,'y',None,'s'),(40.7,31.9,41.7,33.4,1.2,1.4,'y',None,'s'),(36.8,31.9,37.8,33.4,1.2,1.4,'y',None,'s'),
(48.1,9.5,49.7,10.7,1.5,1.5,'x',.7,'s')]
# kabul salonu ust pencereleri (vitray)
PEN+=[(x-.45,7.2,x+.45,8.5,4.85,.3,'y',.7,'v') for x in(30.2,33.0,35.8,38.4)]+[(x-.45,17.0,x+.45,18.0,4.85,.3,'y',.7,'v') for x in(30.2,33.0,35.8,38.4)]
PROC={}
def duvar():
    G=[B(0,0,49.7,33.4,-.6,4.4),B(49.7,0,59.2,6.2,-.6,3.9)]
    S=union(G)-B(-1,-1,7.61,33.6,3.6,9)              # hucreler alcak
    S=S-B(7.6,31.65,21.45,34,3.6,9)-B(20.4,24.0,21.4,34,-.0,9)
    S=S-B(49.71,6.21,60,34,-1,9)
    S=S+B(26.6,7.3,40.6,18.0,-.6,6.3)+B(40.5,16.0,41.7,18.0,-.6,6.3)+B(39.6,7.3,49.7,16.05,-.6,7.7)+B(35.3,23.9,43.7,33.4,-.6,6.9) # kabul salonu + eyvan kutlesi
    S=S-B(-1,33.2,49.8,33.21,-1,-.99)
    R=[B(x0,y0,x1,y1,z-.13,min(t,20)) for n,x0,y0,x1,y1,t,z,*_ in ODA if n not in('salon','harem_eyvani')]
    R+=[B(27.8,8.5,40.6,17.0,-.13,5.95),opening(36.4,24.8,42.4,31.9,-.13,2.45,'y',.62,e=0)]
    S=S-union(R)
    # avlu dogu odalari
    S=S+(B(9.1,24.0,16.4,25.1,-.6,3.6)+B(15.6,25.1,16.4,31.7,-.6,3.6)+B(17.4,24.0,20.4,25.2,-.6,3.6)+B(19.5,25.2,20.4,33.2,-.6,3.6)+B(16.4,24.0,17.4,25.1,2.3,3.6))
    S=S+(B(23.5,29.7,25.5,31.8,-.6,4.4)-B(23.5,30.9,24.4,31.7,2,5))+B(45.8,29.6,47.9,29.9,-.6,2.6)
    # tackapi kutlesi
    S=S+B(19.9,6.9,21.5,11.6,-.6,5.7)+B(21.5,6.9,22.6,11.6,4.3,5.7)
    # taht eyvani: sivri tugla tonoz
    S=S-opening(40.5,8.6,48.1,15.0,Zt,2.75,'x',.62,e=.0)-B(40.5,8.6,48.1,15.0,-.13,Zt+.01)
    for d in KAPI:S=S-opening(*d[:8])-B(d[0]-.02,d[1]-.02,d[2]+.02,d[3]+.02,d[4]-.13,d[4]+.01)*(1 if 0 else 1) if False else S-opening(*d[:8])-B(d[0],d[1],d[2],d[3],d[4]-.13,d[4]+.01)
    for i,(r,dx) in enumerate(((3.1,.0),(2.8,.32))):S=S-opening(19.9,9.25-r/2,20.25+dx,9.25+r/2,0,2.75,'x',.72,e=.0)-B(19.8,9.25-r/2,20.25+dx,9.25+r/2,-.13,.01)
    for d in PEN:S=S-opening(*d[:8])
    return S
def odabul(x,y):
    for o in ODA:
        if o[1]-.01<x<o[3]+.01 and o[2]-.01<y<o[4]+.01:return o
def build(parent):
    P=dict(parent=parent);S=duvar();mats=['dissiva','siva','tepe','tugla','kesme','mermer']
    def cls(p,n):
        x,y=p[0]+n[0]*.06,-(p[1]+n[1]*.06)
        if n[2]>.9:return 2
        if 40.4<p[0]<48.2 and 8.5<-p[1]<15.1 and p[2]>3.1 and abs(n[0])<.6:return 1
        if 19.8<p[0]<21.45 and 6.8<-p[1]<11.7:return 4
        o=odabul(x,y)
        if (o and o[0]!='avlu') or (27.7<x<40.75 and 8.4<y<17.1) or (40.4<x<48.2 and 8.5<y<15.1):return 1
        if not o:
            for d in KAPI+PEN:
                if d[0]+.03<p[0]<d[2]-.03 and d[1]+.03<-p[1]<d[3]-.03 and abs(n[2])<.99:return 1
        return 0
    emit('BS_Duvar',S,mats,'BS_Tam',cls,**P)
    emit('BS_DuvarKesit',S.trim_by_plane((0,0,-1),-2.45),mats,'BS_Kesit',cls,**P)
    # taban: tas soklu kaide
    socle=union([B(-.12,-.12,49.82,33.52,-1.5,.75),B(49.7,-.12,59.32,6.32,-1.5,.75)])-union([B(.0,.0,49.7,33.4,-2,2),B(49.0,0,59.2,6.2,-2,2)])
    socle=socle-B(49.71,6.33,60,34,-3,3)
    for d in KAPI:socle=socle-opening(d[0]-.4,d[1]-.4 if d[6]=='y' else d[1],d[2]+.4,d[3]+.4 if d[6]=='y' else d[3],d[4],2.5,d[6])
    socle=socle-B(20.4,33,21.4,34,0,3)
    emit('BS_Sokl',socle,'moloz',K,**P)
    # avlu soklu + koseler
    # zeminler
    for n,x0,y0,x1,y1,t,z,fm,wm,_ in ODA:box('Zemin_'+n,x0,y0,x1,y1,z-.12,z+.0,fm,K,**P)
    box('Zemin_gecitler',5.9,.0,49.75,33.4,-.14,-.004,'taszemin',K,**P);box('Zemin_kuzey',49.6,0,58,5.3,-.14,-.004,'taszemin',K,**P)
    for d in KAPI:
        box('Esik',d[0],d[1],d[2],d[3],d[4]-.13,d[4]-.002,'taszemin',K,**P)
    # taht sekisi: 35 cm, on yuzu luster cini
    # zemin kaplama ayrintilari: Campaigne 1965/67 zemin plani (I-g, I-i, I-k)
    box('Zemin_Sira',39.1,1.4,48.1,2.5,-.05,.012,'tuglasira',K,**P);box('Zemin_Sira',39.1,2.5,40.5,7.4,-.05,.012,'tuglasira',K,**P);box('Divan_Seki',40.5,2.5,48.1,7.4,-.05,.11,'tuglazemin',K,**P)
    box('Zemin_Sira',44.1,23.8,47.9,29.3,-.05,.012,'tuglasira',K,**P)
    box('Zemin_Tas',29.6,23.3,35.2,24.6,-.05,.012,'taszemin',K,**P);box('Zemin_Tas',29.6,24.6,30.85,31.8,-.05,.012,'taszemin',K,**P)
    emit('Zemin_Tekne',(Manifold.cylinder(.05,.36,.36,28)-Manifold.cylinder(.1,.27,.27,28).translate((0,0,.02))).translate((30.2,-30.1,0)),'kesme',K,**P)
    box('Taht_Seki',40.5,8.6,49.7,15.0,0,Zt,'tuglazemin',K,**P);
    pan(K,'Taht_On',(40.49,8.6),(40.49,15.0),.02,Zt-.03,'cini_lus',(-1,0),P);box('Taht_Kenar',40.42,8.6,40.66,15.0,Zt-.03,Zt+.02,'taszemin',K,**P)
    # avlu sekisi
    box('Avlu_Seki',7.6,1.4,9.7,20.0,0,.45,'moloz',K,**P);box('Avlu_SekiUst',7.6,1.4,9.78,20.05,.45,.53,'taszemin',K,**P)
    # cini kaplamalar
    for o in ODA:
        if o[9]:dado(o,*o[9],P)
    for a,b,n in(((40.6,8.6),(48.1,8.6),(0,1)),((40.6,15.0),(48.1,15.0),(0,-1))):border(K,a,b,n,Zt,1.92,'cini_lus',P,[])
    border(K,(48.1,8.6),(48.1,15.0),(-1,0),Zt,1.92,'cini_lus',P,[(12.3,13.55,9),(9.5,10.7,1.5-Zt)])
    sebeke(P);cati(P);kapilar(P);ic(P);tackapi(P);hamam(P);teras(P)
def pan(c,name,a,b,z0,h,m,n,P,off=.015):
    a=np.array((a[0],-a[1]),float);b=np.array((b[0],-b[1]),float);n=np.array((n[0],-n[1]),float);a+=n*off;b+=n*off
    L=np.linalg.norm(b-a);V=[(*a,z0),(*b,z0),(*b,z0+h),(*a,z0+h)];s=MAT[m]['s'];q=[(0,0),(L/s,0),(L/s,h/s),(0,h/s)]
    d=(b-a)/L
    if d[1]*n[0]-d[0]*n[1]>0:F=[(0,1,2,3)];u=q
    else:F=[(3,2,1,0)];u=[q[3],q[2],q[1],q[0]]
    # normal kontrolu
    fn=np.cross(np.subtract(V[F[0][1]],V[F[0][0]]),np.subtract(V[F[0][2]],V[F[0][1]]))
    if fn[0]*n[0]+fn[1]*n[1]<0:F=[F[0][::-1]];u=u[::-1]
    return mesh(name,V,F,m,c,uvs=u,**P)
def border(c,a,b,n,z,h,m,P,cuts):
    """cuts: (t0,t1,alt) kenar boyunca kesilecek araliklar (degisen koordinatta)"""
    i=0 if a[1]==b[1] else 1;t0,t1=a[i],b[i];ks=[t0]+[v for q in sorted(cuts) for v in q[:2]]+[t1]
    seg=[(ks[k],ks[k+1],h) for k in range(0,len(ks),2)]+[(q[0],q[1],q[2]) for q in cuts if .2<q[2]<h]+[(q[0],q[1],h) for q in cuts if h<=q[2]<9]
    mk=lambda t:(t,a[1]) if i==0 else (a[0],t)
    for s0,s1,hh in seg:
        if s1-s0<.12:continue
        pan(c,'Cini',mk(s0),mk(s1),z,hh,m,n,P)
        for zz in(z,z+hh-.1):pan(c,'Bordur',mk(s0),mk(s1),zz,.1,'turkuaz',n,P,.022)
        pan(c,'Bordur',mk(s0),mk(s0+.1),z,hh,'turkuaz',n,P,.022);pan(c,'Bordur',mk(s1-.1),mk(s1),z,hh,'turkuaz',n,P,.022)
def dado(o,m,h,P):
    n,x0,y0,x1,y1,t,z=o[:7]
    for ax,c0,nn in(('y',y0,(0,1)),('y',y1,(0,-1)),('x',x0,(1,0)),('x',x1,(-1,0))):
        if n=='salon' and ax=='x' and c0==x1:
            border(K,(40.5,15.0),(40.5,16.1),nn,z,h,'cini_lus',P,[]);continue
        cuts=[]
        for d in KAPI+PEN:
            if d[6]!=ax:continue
            lo,hi=(d[1],d[3]) if ax=='y' else (d[0],d[2])
            if lo-.12<=c0<=hi+.12:
                a,b=(d[0],d[2]) if ax=='y' else (d[1],d[3]);l,r=(x0,x1) if ax=='y' else (y0,y1)
                if b>l and a<r:cuts.append((max(a,l),min(b,r),d[4]-z if d in PEN else 0))
        cuts=[q if q[2]>.2 or True else q for q in cuts];cuts=[(a,b,k if k>.2 else 9.) for a,b,k in cuts]
        border(K,(x0,c0) if ax=='y' else (c0,y0),(x1,c0) if ax=='y' else (c0,y1),nn,z,h,m,P,cuts)
def sebeke(P):
    cam=[[],[],[],[],[]];dem=[];alci=[];ler=[]
    for x0,y0,x1,y1,z0,h,ax,k,tur in PEN:
        w=(x1-x0) if ax=='y' else (y1-y0);xm,ym=(x0+x1)/2,(y0+y1)/2
        if tur=='s': # ahsap/demir parmaklik + tas sove
            n=int(w/.16);m=int((h+(archh(w,k) if k else 0))/.2)
            H=h+(archh(w,k)*.55 if k else 0)
            for i in range(1,n):
                t=-w/2+i*w/n
                dem.append(B(xm+t-.012,ym-.012,xm+t+.012,ym+.012,z0,z0+H) if ax=='y' else B(xm-.012,ym+t-.012,xm+.012,ym+t+.012,z0,z0+H))
            for j in range(1,m):
                if j*.2<h:dem.append(B(xm-w/2,ym-.014,xm+w/2,ym+.014,z0+j*.2,z0+j*.2+.022) if ax=='y' else B(xm-.014,ym-w/2,xm+.014,ym+w/2,z0+j*.2,z0+j*.2+.022))
            if 0:
                for s in(-1,1): # sove
                    e=.07
                    if ax=='x':xx=x0 if s<0 else x1;ler.append(B(xx-.04,y0-.16,xx+.04,y1+.16,z0-.14,z0+h+.18)-B(xx-1,y0,xx+1,y1,z0,z0+h))
                    else:yy=y0 if s<0 else y1;ler.append(B(x0-.16,yy-.04,x1+.16,yy+.04,z0-.14,z0+h+.18)-B(x0,yy-1,x1,yy+1,z0,z0+h))
        else: # revzen: alci levhada fil gozu delikler, renkli cam
            top=h+archh(w,k);pl=opening(*( (x0,ym-.03,x1,ym+.03) if ax=='y' else (xm-.03,y0,xm+.03,y1)),z0,h,ax,k,e=0)
            cx=[];r=.058;rows=int(top/.135)
            for j in range(rows):
                for i in range(-4,5):
                    t=(i+(.5 if j%2 else 0))*.145;z=.09+j*.135
                    lim=w/2-.075 if z<h else max(0,(w/2-.06)*(1-((z-h)/(top-h))**1.5)-.03)
                    if abs(t)>lim:continue
                    cy=Manifold.cylinder(.2,r,r,14,True).rotate((90,0,0))
                    if ax=='x':cy=cy.rotate((0,0,90))
                    cx.append(cy.translate((xm+t,-ym,z0+z) if ax=='y' else (xm,-(ym+t),z0+z)))
                    ci=(j+abs(i)*2)%5;q=[(math.cos(a)*r*1.05,math.sin(a)*r*1.05) for a in np.linspace(0,2*math.pi,12,endpoint=False)]
                    cam[ci].append([(xm+t+u,-ym,z0+z+v) for u,v in q] if ax=='y' else [(xm,-(ym+t)+u,z0+z+v) for u,v in q])
            alci.append(pl-union(cx))
    emit('BS_Parmaklik',union(dem),'ahsap','BS_Tam',**P);emit('BS_Revzen',union(alci),'siva','BS_Tam',**P);
    for i,c in enumerate(cam):
        V=[v for p in c for v in p];mesh(f'BS_Cam{i}',V,[list(range(k*12,k*12+12)) for k in range(len(c))],f'cam{i}','BS_Tam',**P)
def cati(P):
    """duz toprak damlar; eyvan kutleleri Akok 1968 kesit gorunusundeki gibi yuksek ve duz bitisli"""
    C='BS_Cati';o=.16
    def dam(n,L,z,cut=()):
        m=union([B(a-o,b-o,c+o,d+o,z,z+.13) for a,b,c,d in L]);u=union([B(a-.06,b-.06,c+.06,d+.06,z+.13,z+.34) for a,b,c,d in L])
        for q in cut:m=m-B(*q,z-1,z+2);u=u-B(*q,z-1,z+2)
        emit('Dam_Alt_'+n,m,'ahsap',C,**P);emit('Dam_'+n,u,'dam',C,**P)
    dam('ana',[(21.45,0,49.7,33.4)],4.4,[(26.6,7.3,40.6,18.0),(40.5,16.05,41.7,18.0),(39.6,7.3,49.7,16.05),(35.3,23.9,43.7,33.6),(19,6.9,22.6,11.6)])
    dam('kuzey',[(49.9,0,59.2,6.2)],3.9);dam('hucre',[(0,0,7.6,33.4)],3.6);dam('avluoda',[(9.1,24.0,20.35,33.4)],3.6)
    dam('salon',[(26.6,7.3,39.45,18.0),(39.0,16.25,41.7,18.0)],6.3);dam('eyvan',[(39.6,7.3,49.7,16.05)],7.7);dam('harem',[(35.3,23.9,43.7,33.4)],6.9);dam('portal',[(19.9,6.9,22.6,11.6)],5.7)
    # ic tavanlar: kirisler + tahta
    ic=[]
    for n,x0,y0,x1,y1,t,z,*_ in ODA:
        if n in('avlu','harem_eyvani'):continue
        w,h=x1-x0,y1-y0;big=n=='salon';d=.30 if big else .17;s=1.06 if big else .62
        box('Tavan_'+n,x0+.0,y0+.0,x1-.0,y1-.0,t-.05,t+(.36 if big else .31),'ahsap',C,**P)
        if w>=h:
            k=int(w/s);ic+=[B(x0+(i+.5)*w/k-d/2,y0,x0+(i+.5)*w/k+d/2,y1,t-.05-d*1.15,t-.04) for i in range(k)]
        else:
            k=int(h/s);ic+=[B(x0,y0+(i+.5)*h/k-d/2,x1,y0+(i+.5)*h/k+d/2,t-.05-d*1.15,t-.04) for i in range(k)]
    emit('BS_Kirisler',union(ic),'ahsap',C,**P)
def leaf(name,w,h,P,piv,ang,c=K,arch=None):
    m=union([Manifold.cube((w,.06,h))]+[Manifold.cube((w-.06,.035,.14)).translate((.03,.055,z)) for z in(.25,h*.5,h-.4)])
    o=emit(name,m,'kapi',c,**P);o.matrix_local=Matrix.Translation(piv)@Matrix.Rotation(math.radians(ang),4,'Z')
    V,F=lathe([(.0,.03),(.05,.02),(.06,0),(.05,-.02)],16);h_=mesh('Tokmak',[(w-.16+x,-.01-z*1.0,h*.45+y) for x,y,z in V],F,'altin',c,smooth=True,**P);h_.matrix_local=o.matrix_local;return o
def kapilar(P):
    r=random.Random(2)
    for i,(x0,y0,x1,y1,z,h,ax,k,n) in enumerate(KAPI):
        w=(y1-y0) if ax=='x' else (x1-x0);H=h+(archh(w,k)*.0 if k else 0)
        if n==2:
            leaf('Tackapi_Kanat',w/2,h+.05,P,(22.45,-y0-.02,z),8);leaf('Tackapi_Kanat',w/2,h+.05,P,(22.45,-y1+.08,z),-6)
        elif n==1 and ax=='x':leaf('Kapi',w,h,P,(x0+.12,-y0-.02,z),180+r.uniform(-4,60) if False else -r.uniform(168,176)+8)
        elif n==1:leaf('Kapi',w,h,P,(x0+.02,-y0-.12,z),-86)
def tackapi(P):
    """bezeme izi bulunmadigi icin sade: dikdortgen cerceve + sivri tugla kemer"""
    y=9.25;fr=B(19.78,6.9,19.95,11.6,0,5.7)-B(19.5,7.35,20.1,11.15,-1,5.25);emit('Tackapi_Cerceve',fr,'kesme','BS_Tam',**P);ko=[]
    for w,t,x in((3.1,.24,19.89),(2.5,.13,20.2)):
        out=[(-w/2-t,2.0),(w/2+t,2.0)]+archpts(w+2*t,2.75 if w>3 else 2.55,.72);inn=[(-w/2,-.1),(w/2,-.1)]+archpts(w,2.75 if w>3 else 2.55,.72)
        ko.append((Manifold.extrude(CrossSection([out]),.06)-Manifold.extrude(CrossSection([inn]),1).translate((0,0,-.4))).rotate((90,0,0)).rotate((0,0,-90)).translate((x+.03,-y,0)))
    emit('Tackapi_Kemer',union(ko),'tugla','BS_Tam',**P)
def isik(x,y,z,e,r=.25,P={}):light('Isik_Oda','POINT',(x,-y,z),e,(1,.78,.54),'Isiklar',r,**P)
def ic(P):
    """mobilya yok: kazi yalniz yapiyi ve kaplamayi verdi. Gorunmez aksam isiklari + alci dolap"""
    for q in((31.5,12.7,3.6,120),(37.5,12.7,3.6,120),(45,11.8,3.6,110),(34.4,4.2,3.0,50),(32.4,27.5,3.0,50),(26,27,3,40),(39.4,28.5,3.6,70),(39.4,21,3,45),(24.6,12.6,3,45),(26.5,4.3,3,40),(43.6,4.3,3,40),(46,28,3,40)):isik(*q,P=P)
    for a,b in HUCRE:isik(3.7,(a+b)/2,2.4,22,P=P)
    dolap(P)
def vazo(n,loc,r,h,m,c,P):
    V,F=lathe([(0,0),(r*.45,0),(r*.8,h*.2),(r,h*.45),(r*.9,h*.7),(r*.5,h*.88),(r*.48,h*.93),(r*.6,h),(r*.5,h),(r*.4,h*.9),(0,h*.6)],28)
    return mesh(n,[(a+loc[0],b+loc[1],d+loc[2]) for a,b,d in V],F,m,c,smooth=True,**P)
def minder(n,cx,cy,z,l,w,h,m,P,c=K,rot=0,tilt=0):
    N=14;V=[];F=[]
    for j in range(N+1):
        for i in range(N+1):
            u,v=2*i/N-1,2*j/N-1;e=(1-abs(u)**4)*(1-abs(v)**4);V.append((u*l/2*(1-.06*v*v),v*w/2*(1-.06*u*u),h*.5+h*.5*e**.45))
    k=len(V);V+=[(x,y,h-zz) for x,y,zz in V];q=lambda i,j:j*(N+1)+i
    for j in range(N):
        for i in range(N):F+=[(q(i,j),q(i+1,j),q(i+1,j+1),q(i,j+1)),(k+q(i,j),k+q(i,j+1),k+q(i+1,j+1),k+q(i+1,j))]
    o=mesh(n,V,F,m,c,smooth=True,**P);o.matrix_local=Matrix.Translation((cx,-cy,z))@Matrix.Rotation(rot,4,'Z')@Matrix.Rotation(tilt,4,'Y');return o
def bolster(n,cx,cy,z,L,r,m,P,rot=0,c=K):
    V,F=lathe([(0,-L/2-.02),(r*.5,-L/2-.015),(r*.92,-L/2+.02),(r,-L/2+.07),(r,L/2-.07),(r*.92,L/2-.02),(r*.5,L/2+.015),(0,L/2+.02)],24)
    o=mesh(n,V,F,m,c,smooth=True,**P);o.matrix_local=Matrix.Translation((cx,-cy,z+r))@Matrix.Rotation(rot,4,'Z')@Matrix.Rotation(math.pi/2,4,'Y')
    return o
def hali(n,x0,y0,x1,y1,z,m,P,c=K):
    N=20;L=(x1-x0)>(y1-y0);V=[];F=[];U=[]
    r=np.random.default_rng(5)
    for j in range(N+1):
        for i in range(N+1):V.append((x0+(x1-x0)*i/N,-(y0+(y1-y0)*j/N),z+.012+.004*math.sin(i*1.9+j*.7)))
    for j in range(N):
        for i in range(N):
            f=[j*(N+1)+i,(j+1)*(N+1)+i,(j+1)*(N+1)+i+1,j*(N+1)+i+1];F.append(f)
            for a,b in((i,j),(i,j+1),(i+1,j+1),(i+1,j)):U.append((b/N,a/N) if L else (a/N,1-b/N))
    return mesh(n,V,F,m,c,uvs=U,smooth=True,**P)
def perde(n,x,ya,yb,z0,z1,P,s=1,c='BS_Tam',ax='y',tie=1.25):
    """yana toplanmis perde: ya=kenar, yb=ortaya dogru ust uc"""
    N,Mz=70,40;V=[];F=[]
    for j in range(Mz+1):
        z=z0+(z1-z0)*j/Mz;t=(z-z0)
        if t<tie:w=.30+.16*((tie-t)/tie)**1.2
        else:q=(z-z0-tie)/(z1-z0-tie);w=.30+(abs(yb-ya)-.30)*q**1.7
        for i in range(N+1):
            u=i/N;amp=.075*(1-.35*(w/abs(yb-ya)));f=math.sin(u*math.pi*17)*amp+.02*math.sin(u*41+z)
            y=ya+math.copysign(w*u,yb-ya);V.append((x+f,-y,z) if ax=='y' else (y,-(x+f),z))
    for j in range(Mz):
        for i in range(N):F.append((j*(N+1)+i,j*(N+1)+i+1,(j+1)*(N+1)+i+1,(j+1)*(N+1)+i))
    return mesh(n,V,F,'perde',c,smooth=True,**P)
def samdan(x,y,z,P,c=K,h=1.1,e=14):
    V,F=lathe([(0,0),(.17,0),(.18,.03),(.10,.09),(.035,.16),(.03,h*.45),(.055,h*.5),(.03,h*.55),(.026,h*.9),(.08,h*.95),(.085,h),(0,h)],20);mesh('Samdan',[(a+x,b-y,d+z) for a,b,d in V],F,'altin',c,smooth=True,**P)
    V,F=lathe([(0,0),(.022,0),(.022,.2),(0,.205)],10);mesh('Mum',[(a+x,b-y,d+z+h) for a,b,d in V],F,'mum',c,smooth=True,**P)
    V,F=lathe([(0,0),(.011,.015),(.013,.03),(.006,.06),(0,.08)],10);mesh('Alev',[(a+x,b-y,d+z+h+.21) for a,b,d in V],F,'alev',c,smooth=True,**P)
    light('Isik_Mum','POINT',(x,-y,z+h+.34),e,(1,.80,.58),'Isiklar',.05,**P)
def kandil(x,y,z,ztop,P,c=K,e=20):
    V,F=lathe([(0,-.2),(.05,-.19),(.13,-.1),(.15,0),(.11,.09),(.075,.13),(.12,.24),(.125,.25)],24);mesh('Kandil',[(a+x,b-y,d+z) for a,b,d in V],F,'altin','BS_Tam' if c==K else c,smooth=True,**P)
    V,F=lathe([(0,.0),(.03,.02),(.035,.06),(.015,.12),(0,.16)],10);mesh('Alev',[(a+x,b-y,d+z+.2) for a,b,d in V],F,'alev','BS_Tam' if c==K else c,smooth=True,**P)
    for k in range(3):
        a=k*2.094;p=(x+.12*math.cos(a),-y+.12*math.sin(a),z+.25);q=(x,-y,z+.75);d=.004
        mesh('Zincir',[(p[0]-d,p[1],p[2]),(p[0]+d,p[1],p[2]),(q[0]+d,q[1],q[2]),(q[0]-d,q[1],q[2])],[(0,1,2,3)],'altin','BS_Cati' if c==K else c,**P)
    box('Zincir',x-.006,y-.006,x+.006,y+.006,z+.75,ztop,'demir','BS_Cati' if c==K else c,**P)
    light('Isik_Kandil','POINT',(x,-y,z+.42),e,(1,.80,.58),'Isiklar',.08,**P)
def sedir(x0,y0,x1,y1,z,P,m='minder1',yast='minder2',back=None,c=K):
    box('Sedir',x0,y0,x1,y1,z,z+.34,'ahsap',c,**P);cx,cy=(x0+x1)/2,(y0+y1)/2;minder('Sedir_Minder',cx,cy,z+.33,(x1-x0)*.99,(y1-y0)*.97,.17,m,P,c)
    L=(x1-x0) if back in('u','d') else (y1-y0);n=max(1,int(L/.85))
    for i in range(n):
        t=(i+.5)*L/n
        if back=='u':minder('Yastik',x0+t,y0+.13,z+.70,.62,.42,.17,yast if i%2 else 'minder3',P,c).matrix_basis@=Matrix.Rotation(math.radians(72),4,'X')
        elif back=='d':minder('Yastik',x0+t,y1-.13,z+.70,.62,.42,.17,yast if i%2 else 'minder3',P,c).matrix_basis@=Matrix.Rotation(math.radians(72),4,'X')
        elif back=='l':minder('Yastik',x0+.13,y0+t,z+.70,.42,.62,.17,yast if i%2 else 'minder3',P,c).matrix_basis@=Matrix.Rotation(math.radians(72),4,'Y')
        elif back=='r':minder('Yastik',x1-.13,y0+t,z+.70,.42,.62,.17,yast if i%2 else 'minder3',P,c).matrix_basis@=Matrix.Rotation(math.radians(72),4,'Y')
def dolap(P):
    """R odasi alci dolabi: 215 cm yuksek, 32 cm derin (Acioglu 2014)"""
    H=np.load(TX+'dolap_h.npy');O=np.load(TX+'dolap_op.npy');h,w=H.shape;st=3;W,Hh=1.95,2.15;x=43.8;y0=16.72;d=.32
    ys=np.arange(0,h,st);xs=np.arange(0,w,st);A=H[np.ix_(ys,xs)];Q=O[np.ix_(ys,xs)]>127;ny,nx=A.shape
    def P3(j,i,off):return (x+d+off,-(y0+xs[i]/1000),Hh-ys[j]/1000)
    V=[P3(j,i,.022*A[j,i]) for j in range(ny) for i in range(nx)];F=[];U=[]
    for j in range(ny-1):
        for i in range(nx-1):
            if Q[j:j+2,i:i+2].all():continue
            f=(j*nx+i,(j+1)*nx+i,(j+1)*nx+i+1,j*nx+i+1);F.append(f);U+=[(xs[k%nx]/w,1-ys[k//nx]/h) for k in f]
    m=MAT['dolap'];m.node_tree.nodes['Principled BSDF']
    hi=mesh('R_Dolap_Kabartma',V,F,'dolap','Detay',uvs=U,smooth=True,**P)
    # hafif surum (oyun/GLB): duz yuzey + normal harita, ayni kemer
    import cv2
    ct,_=cv2.findContours(O,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE);holes=[]
    G=B(x+.0,y0,x+d,y0+W,0,Hh)
    ho=[]
    for c in ct:
        e=cv2.approxPolyDP(c,2.0,True)[:,0,:]/1000.;p=[(-(y0+a),Hh-b) for a,b in e];s=sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)));p=p if s>0 else p[::-1]
        ho.append(Manifold.extrude(CrossSection([p]),d).rotate((90,0,90)).translate((x+.02,0,0)))
    G=G-union(ho);emit('R_Dolap_Govde',G,'siva',K,**P)
    pl=Manifold.extrude(CrossSection([[(-(y0+W),0),(-y0,0),(-y0,Hh),(-(y0+W),Hh)]]),.012).rotate((90,0,90)).translate((x+d,0,0))-union([q.translate((.05,0,0)) for q in ho])
    g=pl.to_mesh();V=np.array(g.vert_properties)[:,:3];F=np.array(g.tri_verts);U=[((-V[k][1]-y0)/W,V[k][2]/Hh) for f in F for k in f]
    mesh('R_Dolap_Hafif',V,F,'dolap','DetayHafif',uvs=U,**P)
def hamam(P):
    C='BS_Hamam';g=.0
    S=B(5.2,33.4,21.76,41.9,-.6,3.3)
    R=[('soyun',5.6,33.4,8.6,41.3),('ilik',9.3,33.8,11.4,41.3),('halvet',12.0,33.7,16.4,38.2),('sicak',12.0,38.8,21.0,41.3),('su',17.1,33.4,20.1,38.1),('kor',20.4,33.0,21.7,37.6)]
    zf=.25
    for n,a,b,c,d in R:S=S-B(a,b,c,d,(zf if n!='kor' else 0)-.13,2.9)
    S=S-B(14.9,38.1,16.4,38.9,zf,2.2)
    for q in((8.6,36.8,9.3,38.0,zf,1.9,'x',.7),(11.4,39.4,12.0,40.5,zf,1.9,'x',.7),(20.0,38.2,21.1,38.9,zf,1.9,'y',.7),(5.1,37,5.7,38.2,zf,1.9,'x',.7)):S=S-opening(*q)
    S=S-B(21.0,37.5,21.7,39.0,0,2.2)-B(20.9,38.6,22.9,39.8,0,2.2)
    # kubbeli ortu: halvet + sicaklik; fil gozleri
    dome=[]
    for cx,cy,r,z in((14.2,35.95,2.15,2.93),(14.2,40.05,1.2,2.93),(18.2,40.05,1.2,2.93)):
        o=(Manifold.sphere(r+.22,40)-Manifold.sphere(r,40)).scale((1,1,.72)).trim_by_plane((0,0,1),0.)
        ey=[]
        for ring,n in((0,1),(.55,6)):
            for i in range(n):
                a=i*2*math.pi/max(n,1)+ring;t=ring*1.05;ey.append(Manifold.cylinder(r*2,.075,.075,12).rotate((0,math.degrees(t),math.degrees(a))))
        dome.append((o-union(ey)).translate((cx,-cy,z)));S=S-Manifold.cylinder(1.5,r,r,40).translate((cx,-cy,2.6))
    def cls(p,n):
        x,y=p[0]+n[0]*.06,-(p[1]+n[1]*.06)
        if n[2]>.9:return 2
        for q in R:
            if q[1]-.01<x<q[3]+.01 and q[2]-.01<y<q[4]+.01:return 1 if p[2]<2.05 else 3
        return 0
    M=['tugla','siva','tepe','siva'];emit('Hamam_Duvar',S,M,C,cls,**P);emit('Hamam_DuvarKesit',S.trim_by_plane((0,0,-1),-2.45),M,'BS_Kesit',cls,**P)
    dm=B(5.05,33.45,21.74,42.05,3.3,3.5)
    for cx,cy,q in((14.2,35.95,2.36),(14.2,40.05,1.4),(18.2,40.05,1.4)):dm=dm-Manifold.cylinder(3,q,q,40).translate((cx,-cy,2))
    emit('Hamam_Dam',dm,'dam','BS_Cati',**P)
    emit('Hamam_Kubbe',union(dome),['tugla','siva'],'BS_Cati',lambda p,n:0,**P)
    box('Hamam_Zemin',5.3,33.4,21.9,41.8,zf-.12,zf+.004,'taszemin',K,**P);box('Koridor_Zemin',20.3,24,23,43,-.12,-.002,'taszemin',K,**P)
    ku=[]
    for x,y in((12.35,34.5),(16.05,35.6),(12.35,37.2)):ku.append((x,y))
    for x,y in ku:
        emit('Kurna',(Manifold.cylinder(.62,.24,.34,8)-Manifold.cylinder(.5,.2,.28,24).translate((0,0,.36))).translate((x,-y,zf)),'mermer',K,**P);V,F=lathe([(0,0),(.25,0)],20);mesh('Kurna_Su',[(a+x,b-y,zf+.54) for a,b,_ in V],F,'havuzsu',K,**P)
    emit('Su_Haznesi',B(17.1,33.5,20.1,35.6,zf,zf+.95)-B(17.35,33.7,19.85,35.35,zf+.1,2),'siva',K,**P);box('Havuz_Su',17.3,33.65,19.9,35.4,zf+.5,zf+.7,'havuzsu',K,**P)
    box('Sedir_Tas',5.6,38.4,6.5,41.3,zf,zf+.45,'taszemin',K,**P)
    for a,b,n,cut in(((12.0,33.7),(16.4,33.7),(0,1),[]),((12.0,33.7),(12.0,38.2),(1,0),[]),((16.4,33.7),(16.4,38.2),(-1,0),[]),((12.0,41.3),(21.0,41.3),(0,-1),[]),((17.1,33.4),(20.1,33.4),(0,1),[])):border(K,a,b,n,zf,1.44,'cini_kar',P,cut)
    isik(14.2,35.95,2.6,40,P=P);isik(18.2,40.05,2.5,26,P=P);isik(10.3,37,2.5,22,P=P);isik(7,37,2.5,22,P=P)
    # sekili yol (Buyuk Saray'a baglanan) duvari
    box('BS_YolDuvar',21.77,34.4,22.8,43.0,-.6,3.45,'moloz',K,**P)
def teras(P):
    C='BS_Teras'
    ic=[(22.3,-44.4),(75.0,-43.3),(74.5,-5.5),(72.7,-1.3),(59.0,-.9),(49,-6),(49,-33),(22.3,-33)]
    dis=[(-.2,-46.1),(22.3,-46.0),(76.9,-44.7),(75.9,-5.8),(73.6,.2),(59.0,.2),(59.0,-1.2),(72.5,-1.2),(74.5,-5.5),(75.0,-43.3),(22.3,-44.4),(-.2,-45.0)]
    from manifold3d import CrossSection as CS
    pav=CS([ic]) ;emit('Teras_Doseme',Manifold.extrude(pav,.5).translate((0,0,-.503)),'taszemin',C,**P)
    core=[(22.3,-45.2),(76,-44.2),(75.3,-5.6),(73,-.4),(59,-.4),(49,-4),(49,-33),(22.3,-33)]
    emit('Teras_Dolgu',ext(core,-9,-.05),'istinat',C,**P)
    W=ext(dis,-9.5,.95);emit('Teras_Istinat',W,'istinat',C,**P)
    # harpusta
    cp=[]
    for (a,b,t) in(((22.3,-45.2),(76.0,-44.0),1.25),((76.0,-44.0),(75.25,-5.7),1.15),((75.25,-5.7),(73.2,-.5),1.1),((73.2,-.5),(59.0,-.5),1.45),((-.2,-45.55),(22.3,-45.2),1.25)):
        a,b=np.array(a),np.array(b);d=(b-a)/np.linalg.norm(b-a);n=np.array((-d[1],d[0]))*(t/2+.12);a=a-d*.1;b=b+d*.1;cp.append(ext([tuple(a-n),tuple(b-n),tuple(b+n),tuple(a+n)],.95,1.13))
    emit('Teras_Harpusta',union(cp),'kesme',C,**P)
    # ucgen payandalar
    py=[]
    for y in(8,16.5,25,33.5,42):x=75.9+(y-5.8)*.026;py.append(ext([(x-.2,-y+1.5),(x+2.3,-y),(x-.2,-y-1.5)],-9.5,-.35))
    for x in(30,44,58,70):y=46.0-(x-22.3)*.024;py.append(ext([(x-1.4,-y+.2),(x+1.4,-y+.2),(x,-y-2.0)],-9.5,-.6))
    emit('Teras_Payanda',union(py),'istinat',C,**P)
