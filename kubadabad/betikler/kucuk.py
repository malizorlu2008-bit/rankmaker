"""KUCUK SARAY. Plan ve kotlar: C. Campaigne 1967 olcusu (Otto-Dorn 1969); yukseklikler: Campaigne kuzey-guney kesiti;
dis merdiven, cesme, revzen, cini, kapi: Ceken-Yavas 2021. Yerel x: portalden kuzeye, y: batidan goler; z=0 kapi esigi (planda 0.00)."""
from core import *;import buyuk as BS
from buyuk import archh,border,pan,leaf,isik
K='KucukSaray';H=7.7;Hk=8.6;Hl=6.4;Ze=.30;Zh=.10;Zl=.84;MP=55.8
X=lambda u:(1320-u)/MP
Y=lambda v:(1388-v)/MP
def q(u0,v0,u1,v1):return (X(max(u0,u1)),Y(max(v0,v1)),X(min(u0,u1)),Y(min(v0,v1)))
GEN,DER,GOV=X(38),Y(40),Y(352) # genislik, toplam derinlik, ana govde derinligi
G=dict(giris=q(1015,1036,1320,1255),hol=q(455,1048,895,1232),oda1=q(150,988,371,1288),orta=q(510,528,832,962),eyvan=q(530,157,810,528),oda2=q(924,418,1199,790),oda2a=q(924,862,1198,950),oda3=q(152,430,415,743),oda3a=q(152,818,416,912),loca_g=q(910,153,1073,340),loca_k=q(273,153,434,347))
ZEM=dict(giris=-.13,hol=0,oda1=0,orta=Zh,eyvan=Ze,oda2=Zh,oda2a=Zh,oda3=Zh,oda3a=Zh,loca_g=Zl,loca_k=Zl)
R=[(n,*G[n]) for n in G]
def karar(w,rise):# istenen kemer yuksekligini veren yaricap orani
    return min(max((rise*rise+w*w/4)/(w*w),.5005),1.4)
TZ={# uzengi, tepe (kesitten okunan; kucuk hacimler plandaki kemer izinden)
 'hol':('x',2.9,4.9),'oda1':('y',3.4,6.2),'orta':('y',3.6,6.88),'eyvan':('y',3.05,5.65),'oda2':('y',3.4,6.3),'oda3':('y',3.4,6.3),'oda2a':('x',2.7,3.6),'oda3a':('x',2.7,3.6),'loca_g':('x',3.0,5.0),'loca_k':('x',3.0,5.0),'giris':('x',2.6,4.9)}
KAPI=[# yer, esik kotu, uzengi yuksekligi, yon
 (q(895,1095,950,1198),0,2.1,'x'),(q(949,1105,1016,1185),0,1.95,'x'),(q(371,1094,455,1160),0,1.95,'x'),(q(617,961,707,1049),.16,2.1,'y'),
 (q(830,530,925,596),.14,2.0,'x'),(q(410,527,511,582),Zh,2.0,'x'),(q(809,217,911,281),Zl,1.75,'x'),(q(433,217,531,281),Zl,1.75,'x'),
 (q(924,789,1001,863),Zh,2.0,'y'),(q(357,742,414,819),Zh,2.0,'y'),(q(633,39,709,158),Ze,2.62,'y')]
KP=[(*a,z,h,ax,.62) for a,z,h,ax in KAPI] # eski ad: kes/plan icin
def tonoz(a,b,c,d,z,sp,ax,k,nerv=0,t=.17,bw=.55):
    """sivri besik tonozlu hacim (bosluk). nerv: takviye kemeri sayisi (Kucuk Saray'da belgeli)"""
    v=opening(a,b,c,d,z,sp,ax,k,e=0)
    if nerv:
        i=opening(a+(t if ax=='y' else -1),b+(t if ax=='x' else -1),c-(t if ax=='y' else -1),d-(t if ax=='x' else -1),z,sp,ax,k,e=0);sh=v-i;L=(c-a) if ax=='x' else (d-b)
        for g in nerv:
            m=g*L;bx=B(a+m-bw/2,b,a+m+bw/2,d,z,z+20) if ax=='x' else B(a,b+m-bw/2,c,b+m+bw/2,z,z+20);v=v-(sh^bx)
    return v
NERV=dict(hol=(.13,.74),oda1=(.22,.78),orta=(.2,.74),eyvan=(.48,),oda2=(.25,.78),oda3=(.25,.78)) # kapi/nis onune gelmeyen yerler
# merdiven: vestibulun bati duvarinda; sahanlik +0.38, kuzeye cikar (planda alt basamaklar duruyor)
SM=q(710,1232,790,1338);NB=29;RB=.275;MX=X(716);MY=(Y(1338)+.0,Y(1283)-.12)
def bosluk():
    V=[]
    for n,(ax,sp,tp) in TZ.items():
        a=G[n];z=ZEM[n]-.13;w=(a[3]-a[1]) if ax=='x' else (a[2]-a[0]);a=(a[0]-(.3 if n=='giris' else 0),*a[1:]) if n=='giris' else a
        if n=='loca_g':a=(a[0]-.3,*a[1:])
        if n=='loca_k':a=(a[0],a[1],a[2]+.3,a[3])
        V.append(tonoz(*a,z,sp-z,ax,karar(w,tp-sp),NERV.get(n,())))
    V.append(B(*SM[:2],SM[2],SM[3]+.05,.25,2.75))
    for i in range(NB):x=MX+i*RB;z=.38+(i+1)*(H-.38)/NB;V.append(B(x-.01,MY[0],x+RB+.01,MY[1],z-.001,z+2.4))
    return V
PN=[(G['oda2'][0]-2.3,Y(602),G['oda2'][0]+.2,Y(554),2.6,.42,'x',.62,1),(G['oda3'][2]-.2,Y(602),GEN+.2,Y(554),2.6,.42,'x',.62,1),
    (G['oda2a'][0]-2.3,Y(884),G['oda2a'][0]+.2,Y(862),2.6,.4,'x',None,0),(G['oda3a'][2]-.2,Y(884),GEN+.2,Y(862),2.6,.4,'x',None,0)] # guneydekiler olculu, kuzeydekiler simetri
def build(parent):
    P=dict(parent=parent)
    lx0,lx1=X(1073),X(273);cx0,cx1=6.9,16.15;cy0=6.75
    S=B(0,0,GEN,GOV,-2.2,H)+B(lx0,GOV-.1,lx1,DER,-2.2,Hl)+B(cx0,cy0,cx1,DER,-2.2,Hk)
    S=S-union(bosluk())
    for *a,z,h,ax in [(*a,z,h,ax) for a,z,h,ax in KAPI]:S=S-opening(*a,z,h,ax,.62)-B(*a,z-.13,z+.01)
    for a in PN:S=S-opening(*a[:8])
    # nisler: hol yan duvarlari, oda II-h, kucuk hacimlerdeki duvar yuvalari (planda isaretli; yukseklik tahmin)
    for u0,v0,u1,v1,z,h in((831,713,846,773,1.0,.95),(496,713,511,773,1.0,.95),(1188+10,606,1199+12,657,1.0,.8),(1197,898,1216,916,.9,.5),(132,857,153,873,.9,.5)):S=S-opening(*q(u0,v0,u1,v1),z+Zh,h,'x',.62 if v1-v0>30 else None)
    # 0.84 esige iki adimda cikis: duvar kalinligi icinde ara basamak (yorum)
    lb=[(G['eyvan'][0]-.42,Y(281),G['eyvan'][0]+.03,Y(217)),(G['eyvan'][2]-.03,Y(281),G['eyvan'][2]+.42,Y(217))]
    for a in lb:S=S-B(*a,.57,1.2)
    S=S+B(*q(1015,1036,1320,1073),-.3,.5)+B(*q(1015,1218,1320,1255),-.3,.5) # portal eyvani sekileri +0.50
    def cls(p,n):
        if n[2]>.9 and p[2]>4.5:return 2
        x,y=p[0]+n[0]*.06,-(p[1]+n[1]*.06)
        for a in R:
            if a[1]-.02<x<a[3]+.02 and a[2]-.02<y<a[4]+.02 and a[0] not in('giris','loca_g','loca_k'):return 3 if p[2]<2.34 else 4 if p[2]<3.0 else 1
        return 0
    # ic yuz: kesme tas kaplama (Ceken-Yavas s.101), uzengi altinda tugla kusak (kesit), tonoz siva
    for i,(a,b) in enumerate(((-9,2.34),(2.34,3.0),(3.0,30))):emit('KS_Duvar'+str(i),S.trim_by_plane((0,0,1),a).trim_by_plane((0,0,-1),-b),['kesme','siva','tepe','kesme','tugla'],K,cls,**P)
    for n,a,b,c,d in R:
        z=ZEM[n];box('KS_Zemin',a-.02,b-.02,c+.02,d+.02,z-.13 if n[:4]!='loca' else -1.5,z,'taszemin' if n in('giris','hol') else 'tuglasira',K,**P)
    for a,z,h,ax in KAPI:
        a=list(a)
        if z==Zl:
            if a[0]<8:a[2]=lb[0][0]
            else:a[0]=lb[1][2]
        box('KS_Esik',*a,z-.13,z-.003,'taszemin',K,**P)
    for a in lb:box('KS_Esik',*a,.45,.572,'taszemin',K,**P)
    # goldeki aciklik onunde bahceye inen basamak (dogu)
    ex0,ex1=X(709),X(633)
    for i in range(3):box('KS_Basamak',ex0-.35,DER,ex1+.35,DER+.95-.32*i,-2.2,Ze-.02-(2-i)*.17-.17,'kesme',K,**P)
    def dam(n,m,z):emit('KS_Dam_'+n,m,'dam',K,**P)
    st=B(MX+NB*RB-3.4,MY[0],MX+NB*RB,MY[1],H-3,H+3)
    dam('alt',B(-.08,-.08,GEN+.08,GOV+.08,H,H+.2)-B(cx0,cy0,cx1,40,H-1,H+2)-st,H);dam('loca',B(lx0-.08,GOV,lx1+.08,DER+.08,Hl,Hl+.2)-B(cx0,cy0,cx1,40,0,9),5);dam('eyvan',B(cx0-.08,cy0-.08,cx1+.08,DER+.08,Hk,Hk+.22),Hk)
    # kuzeydogu dis merdiveni: ust kata cikis (Ceken-Yavas s.99); planda alt ucu ve yanindaki cesme
    s=[];n=30;L=.33;w0=GEN-.01
    for i in range(n):y=GOV-.2-i*L;s.append(B(w0,y-L,w0+1.35,y,-2.2,-.35+(i+1)*(H+.2+.35)/n))
    ys=GOV-.2-n*L;s.append(B(w0,ys-1.8,w0+1.35,ys+.01,-2.2,H+.2));emit('KS_Merdiven',union(s),'kesme',K,**P)
    c=q(50,265,145,347);emit('KS_Cesme',B(*c[:3],c[3]-.0,-2.2,1.5)-opening(c[0]+.3,c[3]-.35,c[2]-.3,c[3]+.1,-.1,.75,'y',.62),'kesme',K,**P)
    bz=Manifold.cylinder(.55,.48,.48,24)-Manifold.cylinder(1,.36,.36,24).translate((0,0,.22));emit('KS_CesmeTekne',bz.translate(((c[0]+c[2])/2,-c[3]-.05,-.75)),'kesme',K,**P)
    for i in range(NB):box('KS_IcBasamak',MX+i*RB,MY[0],MX+(i+1)*RB,MY[1],max(-.2,.38+(i-2)*(H-.38)/NB),.38+(i+1)*(H-.38)/NB-.002,'taszemin',K,**P)
    box('KS_Sahanlik',*SM,-.2,.38,'taszemin',K,**P);box('KS_Sahanlik',SM[0],SM[3]-.02,SM[2],SM[3]+.30,-.1,.19,'taszemin',K,**P)
    # revzenler: alci levha + yuvarlak delik + renkli cam (belgeli)
    cam=[[] for _ in range(5)];al=[]
    for x0,y0,x1,y1,z0,h,ax,k,cm in PN:
        if not cm:continue
        w=y1-y0;xm,ym=(x0+x1)/2,(y0+y1)/2;top=h+archh(w,k);pl=opening(xm-.03,y0,xm+.03,y1,z0,h,ax,k,e=0);r=.055;cx=[]
        for j in range(int(top/.13)):
            for i in range(-4,5):
                t=(i+(.5 if j%2 else 0))*.14;z=.09+j*.13;lim=w/2-.07 if z<h else max(0,(w/2-.06)*(1-((z-h)/(top-h))**1.5)-.03)
                if abs(t)>lim or z>top-.08:continue
                cx.append(Manifold.cylinder(.2,r,r,12,True).rotate((90,0,0)).rotate((0,0,90)).translate((xm,-(ym+t),z0+z)))
                cam[(j+abs(i)*2)%5].append([(xm,-(ym+t)+math.cos(a)*r*1.05,z0+z+math.sin(a)*r*1.05) for a in np.linspace(0,2*math.pi,12,endpoint=False)])
        al.append(pl-union(cx))
    emit('KS_Revzen',union(al),'siva',K,**P)
    for i,c in enumerate(cam):
        V=[v for p in c for v in p]
        if V:mesh(f'KS_Cam{i}',V,[list(range(k*12,k*12+12)) for k in range(len(c))],f'cam{i}',K,**P)
    # cini etek: hol + eyvan
    o,e=G['orta'],G['eyvan'];nz0,nz1=Y(773),Y(713)
    d1=(Y(596),Y(530));d2=(Y(582),Y(527));hk=X(707),X(617)
    border(K,(o[0],o[1]),(o[0],d1[0]-.02),(1,0),Zh,.86,'cini_sir',P,[]);border(K,(o[2],o[1]),(o[2],d2[0]-.02),(-1,0),Zh,.86,'cini_sir',P,[])
    border(K,(o[0],o[1]),(hk[0]-.04,o[1]),(0,1),Zh,.86,'cini_sir',P,[]);border(K,(hk[1]+.04,o[1]),(o[2],o[1]),(0,1),Zh,.86,'cini_sir',P,[])
    lk=(Y(281)-.03,Y(217)+.03)
    for x,n in((e[0],(1,0)),(e[2],(-1,0))):
        border(K,(x,e[1]+.05),(x,lk[0]),n,Ze,1.92,'cini_sir',P,[]);border(K,(x,lk[1]),(x,e[3]),n,Ze,1.92,'cini_sir',P,[])
    border(K,(e[0],e[3]),(ex0-.03,e[3]),(0,-1),Ze,1.92,'cini_sir',P,[]);border(K,(ex1+.03,e[3]),(e[2],e[3]),(0,-1),Ze,1.92,'cini_sir',P,[])
    ka=KAPI[1][0];xk=ka[2]-.12;leaf('KS_Kapi',.71,1.9,P,(xk+.1,-ka[1]-.02,0),-12,K);leaf('KS_Kapi',.71,1.9,P,(xk+.1,-ka[3]+.02,0),12,K)
    # tackapi: silmeli dikdortgen cerceve + gecme bordur (belgeli) + sivri kemer
    g=G['giris'];y0,y1=g[1],g[3];fr=B(-.16,y0-.75,.02,y1+.75,-.6,5.95)-B(-1,y0-.3,1,y1+.3,-1,5.45);emit('KS_KapiCerceve',fr,'kesme',K,**P)
    for a,b in((y0-.67,y0-.37),(y1+.37,y1+.67)):pan(K,'KS_KapiBordur',(-.16,a),(-.16,b),.25,5.2,'gecme',(-1,0),P,.012)
    pan(K,'KS_KapiBordur',(-.16,y0-.3),(-.16,y1+.3),5.54,.3,'gecme',(-1,0),P,.012)
    # portalin yanindaki L duvar (II-k; planda olculu, yukseklik tahmin)
    emit('KS_LDuvar',B(*q(1320,632,1640,694),-2.2,2.2)+B(*q(1567,632,1638,1030),-2.2,2.2),'moloz',K,**P)
    c=lambda n:((G[n][0]+G[n][2])/2,(G[n][1]+G[n][3])/2)
    for n,z,w in(('hol',3.6,45),('orta',4.6,75),('eyvan',4.0,70),('oda1',3.6,40),('oda2',3.6,40),('oda3',3.6,40)):isik(*c(n),z,w,P=P)
