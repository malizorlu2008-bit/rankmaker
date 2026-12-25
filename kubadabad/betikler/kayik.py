from core import *
K='Kayikhane'
L=25.;W=[(0,1.6),(13.2,1.8),(26.6,1.7)] # duvar sol kenari, kalinlik
def build(parent):
    """yerel: x=0 kara (bati) duvari, x=L gol cephesi; y 0..24.9 kuzeyden guneye; z=0 gol. Iki tonozlu goz."""
    P=dict(parent=parent);T=7.0;tot=24.9
    S=B(0,0,L,tot,-3.2,T);bays=[(1.6,11.5),(13.3,23.3)];fl=[(.55,-1.5),(.05,-1.9)] # guney gozun tabani daha alcak
    for a,b in bays:
        S=S-opening(1.5,a,L-1.7,b,-3.0,4.1,'x',.56,e=0)-opening(L-1.75,(a+b)/2-4.1,L,(a+b)/2+4.1,-3.0,4.0,'x',.62,e=.05)
    S=S-opening(0,2.9,1.5,4.5,.55,2.0,'x',.7,e=.05)-opening(3.6,11.5,5.2,13.3,.30,1.95,'y',.7,e=.7)-opening(0,17.9,1.6,18.7,3.0,.9,'x',.7,e=.05)-opening(0,7.9,1.6,8.7,3.0,.9,'x',.7,e=.05)
    def cls(p,n):
        if n[2]>.9:return 2 if p[2]>5 else 0
        y=-p[1]
        if 1.45<p[0]<L-.03 and p[2]>1.05 and n[2]<-.03 and any(a-.05<y<b+.05 for a,b in bays):return 1
        return 0
    emit('KH_Duvar',S,['istinat','tugla','tepe'],K,cls,**P)
    ko=[]
    for a,b in bays:
        c=(a+b)/2;w=8.2;t=.5
        m=(Manifold.extrude(CrossSection([[(-w/2-t,-1.5),(w/2+t,-1.5)]+archpts(w+2*t,1.0,.62)]),.08)-Manifold.extrude(CrossSection([[(-w/2,-3),(w/2,-3)]+archpts(w,1.0,.62)]),1).translate((0,0,-.4))).rotate((90,0,90)).translate((L-.03,-c,0));ko.append(m.trim_by_plane((0,0,1),.9))
    emit('KH_KemerHalka',union(ko),'tugla',K,**P)
    for (a,b),(z0,z1) in zip(bays,fl):
        V=[(1.4,-a,z0),(1.4,-b,z0),(L+3,-b,z1),(L+3,-a,z1),(7,-a,z0),(7,-b,z0)];mesh('KH_Zemin',V,[(0,1,5,4),(4,5,2,3)],'taszemin',K,**P)
    # kuzey gozu bolen alcak duvar (belgeli)
    emit('KH_BolmeDuvar',ext([(5.5,-6.9),(L-1.8,-6.9),(L-1.8,-6.2),(5.5,-6.2)],-2.6,.95),'istinat',K,**P)
    emit('KH_Dam',B(-.1,-.1,L+.1,tot+.1,T,T+.28),'dam',K,**P)
    emit('KH_Sokl',B(-.18,-.18,L+.0,tot+.18,-3.2,.95)-B(0,0,L+1,tot,-4,2)-B(-1,2.9,.5,4.5,.4,3),'kesme',K,**P) # yuksek kaide
    emit('KH_Payanda',union([ext([(x-.8,-tot),(x+.8,-tot),(x+.5,-tot-1.3),(x-.5,-tot-1.3)],-3.2,3.6) for x in(4,12,20)]),'istinat',K,**P)
    for x,y in((6,6.5),(16,6.5),(6,18.3),(16,18.3)):light('Isik_Oda','POINT',(x,-y,3.4),60,(1,.78,.54),'Isiklar',.3,**P)
    kayik('Kayik_1',(16.0,-3.9,-.28),180,P);kayik('Kayik_2',(16.5,-18.3,-.28),181,P)
def kayik(n,loc,rot,P,LL=6.2,BW=1.75,c='Kayiklar',yelken=False,tilt=0):
    N,M=28,9;V=[];F=[];e=bpy.data.objects.new(n,None);col(c).objects.link(e)
    if P and P.get('parent'):e.parent=P['parent']
    e.matrix_local=Matrix.Translation(loc)@Matrix.Rotation(math.radians(rot),4,'Z')@Matrix.Rotation(math.radians(tilt),4,'Y');Q=dict(parent=e)
    def hull(s,off):
        VV=[]
        for i in range(N+1):
            u=2*i/N-1;b=(BW/2-off)*(1-abs(u)**2.6)+.02;sh=.72+.42*abs(u)**2.6;ke=.02+.30*abs(u)**3.5+off
            for j in range(2*M+1):
                t=j/M-1;a=abs(t);x=u*LL/2*(1-.02*(1-a));y=math.copysign(b*math.sin(min(1,a*1.02)*math.pi/2)**.8,t);z=ke+(sh-ke)*a**2.3;VV.append((x,y,z))
        return VV
    O,I=hull(0,0),hull(0,.05);m=2*M+1;V=O+I;k=len(O);U=[]
    for i in range(N):
        for j in range(2*M):a=i*m+j;F+=[(a,a+m,a+m+1,a+1),(k+a,k+a+1,k+a+m+1,k+a+m)]
        for j in(0,2*M):a=i*m+j;F.append((a,a+m,k+a+m,k+a) if j else (a,k+a,k+a+m,a+m))
    mesh('Govde',V,F,'tekne',c,smooth=True,**Q)
    pt=[]
    for x in(-1.7,-.3,1.2):
        w=BW/2*(1-abs(2*x/LL)**2.6)-.05;pt.append(Manifold.cube((.26,2*w,.045)).translate((x,-w,.46)))
    for i in range(N): # kupeste
        for s in(0,2*M):
            a,b=O[i*m+s],O[(i+1)*m+s];d=np.subtract(b,a);l=np.linalg.norm(d);pt.append(Manifold.cube((l+.03,.09,.06),True).rotate((0,-math.degrees(math.asin(d[2]/l)),math.degrees(math.atan2(d[1],d[0])))).translate(tuple((np.array(a)+b)/2+(0,0,.02))))
    for s in(1,-1):pt.append((Manifold.cylinder(3.0,.028,.028,8)+Manifold.cube((.16,.03,.62),True).translate((0,0,3.2))).rotate((0,84,s*9)).translate((-1.9,s*.38,.55)))
    emit('Donanim',union(pt),'ahsap',c,**Q)
    if yelken:
        emit('Direk',Manifold.cylinder(4.6,.06,.04,10).translate((.5,0,.1))+Manifold.cylinder(5.2,.04,.03,8).rotate((0,52,0)).translate((-1.6,.06,2.1)),'ahsap',c,**Q)
        A,Bb,C_=np.array((-1.5,.1,2.15)),np.array((2.4,.1,5.2)),np.array((-1.9,.3,.9));V=[];F=[];n_=12
        for i in range(n_+1):
            for j in range(n_+1):
                u,v=i/n_,j/n_;p=(A*(1-u)+Bb*u)*(1-v)+(C_*(1-u)+np.array((1.2,.3,1.0))*u)*v;p=p+np.array((0,.55*math.sin(u*math.pi)*math.sin(v*math.pi*.9),0));V.append(p)
        for i in range(n_):
            for j in range(n_):a=i*(n_+1)+j;F.append((a,a+1,a+n_+2,a+n_+1))
        mesh('Yelken',V,F,'yelken',c,smooth=True,**Q)
    return e
