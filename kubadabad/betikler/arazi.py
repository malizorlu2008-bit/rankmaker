from core import *;from yerlesim import px,KSk,KSt
import shapely,shapely.geometry as sg,cmath
from shapely.ops import unary_union
import yapilar
from yapilar import I as IM
rng=np.random.default_rng(7)
import topo
LAND=topo.LAND # yuksek su cizgisi: Campaigne haritasi
KSM=(KSk,KSt);KSZ=6.7;GSZ=7.6 # zeminler harita kotlarindan (yuksek su = 0)
KHa=math.radians(-32.6);KHo=(-90.2,-142.6)
def ks(x,y):w=KSk*(x-1j*y)+KSt;return (w.real,w.imag)
def kh(x,y):w=cmath.exp(1j*KHa)*(x-1j*y)+complex(*KHo);return (w.real,w.imag)
gs=lambda x,y:(x,-y)
Rk=lambda f,x0,y0,x1,y1:sg.Polygon([f(x0,y0),f(x1,y0),f(x1,y1),f(x0,y1)])
TERAS=sg.Polygon([(22.5,-45),(76,-44),(75,-5.6),(73,-.4),(59,0),(49,-4),(49,-33),(22.5,-33)])
PADS=[(Rk(gs,-1.5,-9,60,34),GSZ-.18,14),(Rk(gs,-4,33,22,45),GSZ-.18,2.5),(Rk(ks,-3,-3,25,27),KSZ-.38,7),(Rk(kh,-6,2,0,23),.42,8)]
PADS.insert(2,(sg.Polygon([px(690,110),px(728,153),px(795,232),px(793,296),ks(-3,-3),ks(25,-3),px(525,168),px(515,160)]).buffer(-.8),KSZ-.45,3.2)) # avlu duzlugu (harabe hava fotografinda da duz)
KHIC=Rk(kh,1.0,1.0,24.6,24)
KANAL=Rk(kh,23.5,1.5,48,23.5)
GOLET=sg.Polygon([topo.M(*p) for p in((980,435),(1002,372),(1060,350),(1120,355),(1160,400),(1138,442),(1062,454))]) # Gurlevi
def nz(x,y,s,seed):
    r=np.random.default_rng(seed);G=r.random((64,64));u,v=x/s+500,y/s+500;i,j=np.floor(u).astype(int),np.floor(v).astype(int);a,b=u-i,v-j;a=a*a*(3-2*a);b=b*b*(3-2*b);g=lambda p,q:G[p%64,q%64]
    return (g(i,j)*(1-a)+g(i+1,j)*a)*(1-b)+(g(i,j+1)*(1-a)+g(i+1,j+1)*a)*b-.5
def H(X,Y):
    X,Y=np.asarray(X,float),np.asarray(Y,float);P=shapely.points(X,Y);b=LAND.boundary;d=shapely.distance(P,b);d=d+nz(X,Y,9,3)*3.0;inn=shapely.contains(LAND,P);d=np.where(inn,np.maximum(d,0),-np.abs(d))
    h=np.where(d>0,1.5*(1-np.exp(-np.maximum(d,0)/9))+2.9*(1-np.exp(-np.maximum(d,0)/40)),-.12-1.9*(1-np.exp(np.minimum(d,0)/16))+np.minimum(d,0)*.012)
    k_,w_=topo.kot(X,Y);u_=np.clip(-shapely.distance(P,GOLET)/6+1,0,1);k_=np.where((u_<=0)&(d>0),np.maximum(k_,.45),k_)+np.clip(d/12,0,1)*(1-u_)*(nz(X,Y,7,2)*.35+nz(X,Y,19,1)*.5)
    uz=h+np.clip(d/25,0,1)*(nz(X,Y,22,1)*1.6)+np.clip((Y-90)/200,0,1)*14*(1+nz(X,Y,60,8))
    h=np.where(d>0,uz*(1-w_)+k_*w_,h+nz(X,Y,8,5)*.25)
    for poly,z,f in PADS:
        q=shapely.distance(P,poly);w=np.clip(1-q/f,0,1);w=w*w*(3-2*w);h=h*(1-w)+z*w
    h=np.where(shapely.contains(TERAS.buffer(-.4),P),np.minimum(h,GSZ-.8),h)
    q=shapely.distance(P,TERAS);w=np.clip(1-q/9,0,1)*np.clip((X-14)/14,0,1);w=w*w*(3-2*w);h=np.where(q>0,h*(1-w)+np.minimum(h,1.0)*w,h) # gol cephesi istinadi acik kalsin
    q=shapely.distance(P,KHIC);w=np.clip(1-q/1.0,0,1);h=h*(1-w)+np.minimum(h,-2.7)*w
    q=shapely.distance(P,KANAL);w=np.clip(1-q/6,0,1);w=w*w*(3-2*w);h=h*(1-w)+np.minimum(h,-1.7)*w
    return h
YOL=[[(14,14),(14,30),(-30,38),(-70,8)],[(-3,-43.8),px(430,505),px(634,285),px(770,335)],[px(780,350),px(790,430),px(860,520),px(960,560),px(1180,520),px(1290,530)],[px(780,300),px(740,290),ks(-1,4)],[ks(-1,4),ks(-8,14),kh(-4,6.5)],[kh(-4,6.5),kh(-4,18)],[px(790,430),(-70,8),(-90,90),(-70,230)]]
YOLG=unary_union([sg.LineString(l) for l in YOL])
def _yastik():
    z={n:(yapilar.poli(n).buffer(1.2),yapilar.zemin(H,yapilar.poli(n))-.12) for n in yapilar.Y if n!='BatiAvlu'}
    for n,(p,q) in z.items():PADS.append((p,q,4.5))
    global _once;_once={n:q+.12 for n,(p,q) in z.items()}
_yastik()
def ribbon(name,pts,h,t,m,c,step=2.0,cap='kesme',parent=None,base=None,gaps=(),yum=4):
    """arazi izleyen duvar; gaps: (mesafe0,mesafe1) bosluk"""
    L=sg.LineString(pts);n=max(2,int(L.length/step));S=sorted(set(list(np.linspace(0,L.length,n))+[g for q in gaps for g in q]+[L.project(sg.Point(p)) for p in pts]))
    P=[L.interpolate(s) for s in S];X=np.array([(p.x,p.y) for p in P]);T=np.gradient(X,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];N=np.stack([-T[:,1],T[:,0]],1);G=H(X[:,0],X[:,1])
    top=np.convolve(np.pad(np.maximum(G,.2),yum,mode='edge'),np.ones(2*yum+1)/(2*yum+1),'valid')+h if base is None else np.full(len(S),base+h)
    def tube(w,z0,z1,uvm,nm,s):
        V=[];F=[];U=[]
        for i in range(len(S)):
            for a,z in((-w/2,z0[i]),(-w/2,z1[i]),(w/2,z1[i]),(w/2,z0[i])):V.append((*(X[i]+N[i]*a),z))
        for i in range(len(S)-1):
            if any(g0-.01<=S[i] and S[i+1]<=g1+.01 for g0,g1 in gaps):continue
            a,b=i*4,i*4+4;u0,u1=S[i]/s,S[i+1]/s
            for (p,q),fl in(((0,1),0),((1,2),0),((2,3),0),((3,0),0)):
                F.append((a+p,a+q,b+q,b+p));U+=[(u0,V[a+p][2]/s if (p,q)!=(1,2) else 0),(u0,V[a+q][2]/s if (p,q)!=(1,2) else w/s),(u1,V[b+q][2]/s if (p,q)!=(1,2) else w/s),(u1,V[b+p][2]/s if (p,q)!=(1,2) else 0)]
            for e in(a,b):F.append((e,e+1,e+2,e+3));U+=[(0,0),(0,h/s),(w/s,h/s),(w/s,0)]
        o=mesh(nm,V,F,uvm,c,uvs=U,parent=parent);import bmesh;bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();return o
    tube(t,np.minimum(G,G.min()+99)-1.4,top,m,name,MAT[m]['s']);
    if cap:tube(t+.28,top,top+.16,cap,name+'_Harpusta',MAT[cap]['s'])
# ----- bitkiler
def cards(pos,nor,size,r):
    n=len(pos);a=np.cross(nor,r.normal(size=(n,3)));a/=np.linalg.norm(a,axis=1)[:,None]+1e-9;b=np.cross(nor,a);s=(size*r.uniform(.6,1.3,n))[:,None];V=np.stack([pos-a*s,pos-b*s*.45,pos+a*s,pos+b*s*.45],1).reshape(-1,3);return V,np.arange(4*n).reshape(-1,4)
def bitki(name,parts,c):
    """parts: [(V,F,mat,smooth)]"""
    Vs=[];Fs=[];M=[];o=0;ms=[]
    for V,F,m in parts:
        if m not in ms:ms.append(m)
        Vs+=[tuple(v) for v in V];Fs+=[tuple(int(i)+o for i in f) for f in F];M+=[ms.index(m)]*len(F);o+=len(V)
    return mesh(name,Vs,Fs,ms,c,M,uv=None)
def tube(p,q,r0,r1,n=6):
    p,q=np.array(p),np.array(q);d=q-p;d/=np.linalg.norm(d)+1e-9;a=np.cross(d,(.3,.5,.8));a/=np.linalg.norm(a);b=np.cross(d,a);A=np.arange(n)*2*math.pi/n;V=[p+r0*(math.cos(t)*a+math.sin(t)*b) for t in A]+[q+r1*(math.cos(t)*a+math.sin(t)*b) for t in A];return V,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
def konik(name,h,R,m,n,seed,c,prof=.8):
    r=np.random.default_rng(seed);z=r.beta(1.15,1.35,n);pr=np.sin(np.clip(z*.96+.05,0,1)**prof*math.pi)**.75*R+.06;a=r.uniform(0,2*math.pi,n);bul=1+.16*np.sin(a*5+z*9+seed)+.10*np.sin(z*31+a*2);rad=pr*bul*r.uniform(.62,1.04,n)**.5
    pos=np.stack([rad*np.cos(a),rad*np.sin(a),z*h*.95+.5],1);nor=np.stack([np.cos(a),np.sin(a),r.uniform(-.1,.6,n)],1)+r.normal(size=(n,3))*.45;nor/=np.linalg.norm(nor,axis=1)[:,None]
    V,F=cards(pos,nor,.15 if m=='servi' else .13,r);co=[(pr_*.72,zz*h*.95+.5) for zz,pr_ in((t,math.sin(min(1,t*.96+.05)**prof*math.pi)**.75*R) for t in np.linspace(0.02,.97,12))];cv,cf=lathe(co,9)
    return bitki(name,[(V,F,m),(cv,cf,m),(*tube((0,0,-.4),(0,0,1),.14,.11),'govde')],c)
def agac(name,h,m,nl,seed,c,ls=.07,spread=1.0):
    r=np.random.default_rng(seed);parts=[];tips=[]
    def br(p,d,L,R,k):
        q=p+d*L;m2=(p+q)/2+r.normal(size=3)*L*.06;parts.append((*tube(p,m2,R,R*.86),'govde'));parts.append((*tube(m2,q,R*.86,R*.68),'govde'))
        if k<=1:tips.append((q,L))
        if k<=2:tips.append((m2,L))
        if k==0:return
        for i in range(3 if k>2 else 3):
            a=r.uniform(0,2*math.pi)*.35+i*2.1+seed;t=r.uniform(.45,.85)*spread;u=np.cross(d,(.1,.9,.3));u/=np.linalg.norm(u);w=np.cross(d,u);e=d*math.cos(t)+(u*math.cos(a)+w*math.sin(a))*math.sin(t);e[2]+=.10;e/=np.linalg.norm(e);br(q,e,L*r.uniform(.66,.84),R*.64,k-1)
    br(np.array((0,0,-.3)),np.array((.05,.03,1.))/1.002,h*.27,h*.024,4)
    T=np.array([t[0] for t in tips]);i=r.integers(0,len(T),nl);sc=h*(.044 if 'cicek' in str(m) else .06);pos=T[i]+r.normal(size=(nl,3))*sc;nor=r.normal(size=(nl,3))+(0,0,.5);nor/=np.linalg.norm(nor,axis=1)[:,None]
    ms=m if isinstance(m,(list,tuple)) else [m];sp=np.array_split(np.arange(nl),[int(nl*.72)] if len(ms)>1 else [])
    for mm,ix in zip(ms,sp):parts.append((*cards(pos[ix],nor[ix],ls,r),mm))
    return bitki(name,parts,c)
def cim(name,n,h,m,seed,c,rad=.32,lean=.35,w=.012,bas=None):
    r=np.random.default_rng(seed);V=[];F=[];parts=[]
    for i in range(n):
        a=r.uniform(0,6.28);q=rad*math.sqrt(r.random());x,y=q*math.cos(a),q*math.sin(a);H_=h*r.uniform(.55,1.1);b=r.uniform(0,6.28);l=lean*H_*r.uniform(.2,1);d=np.array((math.cos(b),math.sin(b),0));s=np.array((-d[1],d[0],0))*w;p=np.array((x,y,-.05));k=len(V);m1=p+d*l*.35+(0,0,H_*.6);t=p+d*l+(0,0,H_)
        V+=[p-s,p+s,m1+s*.8,m1-s*.8,t];F+=[(k,k+1,k+2,k+3),(k+3,k+2,k+4)]
        if bas and r.random()<bas[1]:
            bv,bf=(lathe([(0,0),(.022,.01),(.022,.16),(0,.18)],6) if bas[0]=='kapi' else lathe([(0,0),(bas[2],.012),(0,.02)],5));parts.append((np.array(bv)+t-(0,0,.02),bf,bas[0]))
    return bitki(name,[(V,F,m)]+parts,c)
def scatter(n,box_,bad,dmin,seed,ok=lambda h,x,y:True):
    r=np.random.default_rng(seed);out=[];X=r.uniform(box_[0],box_[2],n*30);Y=r.uniform(box_[1],box_[3],n*30);Z=H(X,Y);P=shapely.points(X,Y);b=shapely.contains(bad,P)
    for x,y,z,q in zip(X,Y,Z,b):
        if q or not ok(z,x,y):continue
        if dmin and any((x-a)**2+(y-c)**2<dmin**2 for a,c,_ in out[-400:]):continue
        out.append((x,y,z))
        if len(out)>=n:break
    return out
def yuzeyinst(name,pts,kids,smin,smax,c,seed):
    """yuz-orneklemeli bitki (tek nesne, binlerce kopya)"""
    r=np.random.default_rng(seed);k=len(kids);idx=r.integers(0,k,len(pts))
    for j,kid in enumerate(kids):
        V=[];F=[]
        for (x,y,z),i in zip(pts,idx):
            if i!=j:continue
            s=r.uniform(smin,smax)/2;a=r.uniform(0,6.28);q=[(x+s*math.cos(a+t),y+s*math.sin(a+t),z) for t in(0,math.pi/2,math.pi,3*math.pi/2)];o=len(V);V+=q;F.append((o,o+1,o+2,o+3))
        e=mesh(f'{name}_{j}',V,F,'arazi',c,uv=None);e.instance_type='FACES';e.use_instance_faces_scale=True;e.instance_faces_scale=1/math.sqrt(1.0)/ .7071*.7071;e.show_instancer_for_render=False;kid.parent=e
def terrain():
    def ax(a,b,c,d,f,o):return np.unique(np.concatenate([np.arange(a,b,o),np.arange(b,c,f),np.arange(c,d+o,o)]))
    x=ax(-420,-190,100,300,1.3,7);y=ax(-420,-196,70,420,1.3,7);X,Y=np.meshgrid(x,y);Z=H(X.ravel(),Y.ravel());nx=len(x);V=np.stack([X.ravel(),Y.ravel(),Z],1);i=np.arange(len(V)).reshape(len(y),nx);F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
    o=mesh('Arazi',V,F,'arazi','Cevre',smooth=True);g=np.gradient(Z.reshape(X.shape),y,x);sl=np.hypot(*g).ravel();P=shapely.points(V[:,0],V[:,1])
    n1,n2,n3=nz(V[:,0],V[:,1],14,21)+.5,nz(V[:,0],V[:,1],4,22)+.5,nz(V[:,0],V[:,1],45,23)+.5
    G=np.array((.26,.40,.13));Dr=np.array((.62,.56,.28));To=np.array((.66,.52,.36));Ka=np.array((.62,.56,.46));Wt=np.array((.30,.27,.18));Dp=np.array((.10,.20,.17))
    mix=lambda C,c,w:C*(1-w[:,None])+c*w[:,None]
    C=np.tile(G,(len(V),1))*(.72+.5*n2)[:,None];C=mix(C,Dr,np.clip(n1*.75+n3*.6-.42,0,.85));C=mix(C,Ka,np.clip((sl-.45)*2.2,0,.9));dy=shapely.distance(P,YOLG);C=mix(C,To,np.clip(1.5-dy/1.7+(n2-.5),0,.95))
    C=mix(C,To*1.02,np.clip(1-shapely.distance(P,unary_union([p for p,_,_ in PADS]))/3.5,0,1)*.55);C=mix(C,Wt,np.clip(1-(Z-.05)/.45,0,1));C=mix(C,Dp,np.clip(-Z/2.2,0,.9))
    a=o.data.color_attributes.new('Renk','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.concatenate([np.clip(C,0,1),np.ones((len(C),1))],1).astype(np.float32).ravel())
    # goL yuzeyi
    xw=np.unique(np.concatenate([np.arange(-190,130,2.),[-9000,-5000,-2500,-1400,-800,-420,-300,180,300,600,1200,2500,5000,9000]]));yw=np.unique(np.concatenate([np.arange(-240,10,2.),[-12000,-6000,-3000,-1500,-800,-500,-330,60,200,800]]));A,Bb=np.meshgrid(xw,yw);h=H(A.ravel(),Bb.ravel());V=np.stack([A.ravel(),Bb.ravel(),0*h],1);i=np.arange(len(V)).reshape(len(yw),len(xw));F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);k=(h[F].min(1)<.25);F=F[k]
    s=mesh('Gol',V,F,'su','Su',smooth=True,uv='box');a=s.data.attributes.new('derin','FLOAT','POINT');a.data.foreach_set('value',np.clip(-h,0,30).astype(np.float32))
def su_malz():
    m=bpy.data.materials.new('su');m.use_nodes=True;m['s']=6.;MAT['su']=m;nt=m.node_tree;nt.nodes.clear();N=nt.nodes.new;L=nt.links.new
    o=N('ShaderNodeOutputMaterial');at=N('ShaderNodeAttribute');at.attribute_name='derin';mr=N('ShaderNodeMapRange');mr.inputs[1].default_value=0;mr.inputs[2].default_value=1.9;mr.inputs[3].default_value=.10;mr.inputs[4].default_value=.97;L(at.outputs[2],mr.inputs[0])
    rp=N('ShaderNodeValToRGB');rp.color_ramp.elements[0].color=(.10,.26,.24,1);rp.color_ramp.elements[1].color=(.010,.046,.058,1);e=rp.color_ramp.elements.new(.45);e.color=(.022,.100,.105,1);L(mr.outputs[0],rp.inputs[0])
    df=N('ShaderNodeBsdfDiffuse');L(rp.outputs[0],df.inputs[0]);tr=N('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.74,.90,.86,1);x=N('ShaderNodeMixShader');L(mr.outputs[0],x.inputs[0]);L(tr.outputs[0],x.inputs[1]);L(df.outputs[0],x.inputs[2])
    gl=N('ShaderNodeBsdfGlossy');gl.inputs[1].default_value=.035;fr=N('ShaderNodeFresnel');fr.inputs[0].default_value=1.33;y=N('ShaderNodeMixShader');L(fr.outputs[0],y.inputs[0]);L(x.outputs[0],y.inputs[1]);L(gl.outputs[0],y.inputs[2]);L(y.outputs[0],o.inputs[0])
    g=N('ShaderNodeNewGeometry');prev=None
    for i,(s,st,di) in enumerate(((.16,.55,.35),(.75,.40,.09),(3.2,.30,.022))):
        mp=N('ShaderNodeMapping');mp.inputs[3].default_value=(1,.55,1);mp.inputs[2].default_value=(0,0,.5+i*.7);L(g.outputs[0],mp.inputs[0]);t=N('ShaderNodeTexNoise');t.inputs['Scale'].default_value=s;t.inputs['Detail'].default_value=3;L(mp.outputs[0],t.inputs[0]);b=N('ShaderNodeBump');b.name=f'Dalga{i}';b.inputs['Strength'].default_value=st;b.inputs['Distance'].default_value=di;L(t.outputs[0],b.inputs['Height'])
        if prev:L(prev.outputs[0],b.inputs['Normal'])
        prev=b
    for n in(gl,fr):L(prev.outputs[0],n.inputs['Normal'])
def daglar():
    def ring(name,r0,r1,h,seed,col_,a0,a1,base=-6,rough=1.):
        n,m=620,64;V=[];C=[];r=np.random.default_rng(seed);ph=r.uniform(0,6.28,12)
        for j in range(m+1):
            for i in range(n+1):
                a=math.radians(a0+(a1-a0)*i/n);t=j/m;R=r0+(r1-r0)*t;x,y=R*math.cos(a),R*math.sin(a);e=min(1,min(i,n-i)/66);prof=math.sin(min(1,t*1.12)*math.pi/2)**1.3
                q=sum(math.sin(a*f*7+ph[k])/f for k,f in enumerate((1,1.9,3.1,4.7,7.3)))*.22+.62;fr=float(nz(np.array(x),np.array(y),(r1-r0)*.16,seed))*.55+float(nz(np.array(x),np.array(y),(r1-r0)*.055,seed+1))*.28*rough+float(nz(np.array(x),np.array(y),(r1-r0)*.02,seed+2))*.10*rough
                rg=sum((1-abs(2*float(nz(np.array(x),np.array(y),(r1-r0)*f_,seed+5+k_))))**2*g_ for k_,(f_,g_) in enumerate(((.13,.30),(.06,.16),(.028,.09),(.013,.05))));z=base+h*e*max(.0,prof*(q*.72+(fr*.5+rg*.6-.08)*prof));V.append((x,y,z));C.append(np.array(col_)*(0.62+.45*fr+.55*rg)+np.array((.05,.05,.07))*min(1,z/max(h,1)))
        F=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(m) for i in range(n)];o=mesh(name,V,F,'dag','Uzak',smooth=True,uv=None);a=o.data.color_attributes.new('Renk','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.concatenate([np.clip(C,0,1),np.ones((len(C),1))],1).astype(np.float32).ravel())
    m=mat('dag',col=(120,125,130),rough=1);nt=m.node_tree;a=nt.nodes.new('ShaderNodeVertexColor');a.layer_name='Renk';nt.links.new(a.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
    ring('Dag_On',700,2100,260,4,(.12,.15,.08),2,178);ring('Dag_Anamas',2400,6200,1150,9,(.19,.22,.26),-14,194);ring('Dag_Dogu',7800,10500,620,14,(.24,.30,.38),194,346);ring('Dag_Kuzey',5200,8200,700,19,(.22,.28,.35),-50,12);ring('Dag_Guney',4200,7600,760,23,(.20,.25,.31),168,232)
    # adalar (Kiz Kalesi adasi dahil temsili)
    for k,(x,y,R,h) in enumerate(((620,-1350,170,46),(-350,-2300,320,80),(1500,-2600,420,95),(-1500,-3200,520,110),(330,-3900,600,90))):
        n,m_=40,14;V=[];C=[]
        for j in range(m_+1):
            for i in range(n):
                a=2*math.pi*i/n;t=j/m_;q=R*(1-t)*(1+.25*math.sin(2*a+k)+.12*math.sin(5*a+k*2));xx,yy=x+q*1.5*math.cos(a),y+q*math.sin(a);z=-3+h*(1-(1-t)**1.7)*(.75+.5*float(nz(np.array(xx),np.array(yy),R*.3,k)));V.append((xx,yy,z));C.append((.20+.03*t,.22,.15) if R<200 else (.21,.25,.24))
        F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m_) for i in range(n)];o=mesh('Ada',V,F,'dag','Uzak',smooth=True,uv=None);a=o.data.color_attributes.new('Renk','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.concatenate([np.clip(C,0,1),np.ones((len(C),1))],1).astype(np.float32).ravel())
def build():
    su_malz();terrain();daglar();S='Surlar'
    W1=[px(*p) for p in((357,472),(515,160),(690,110),(728,153),(795,232),(793,296))];ribbon('Sur_KucukSaray',W1,2.9,1.05,'moloz',S,yum=14)
    # SEKILI YOL: kara tarafi yuksek, gol tarafi alcak iki duvar arasinda tas doseli yukseltilmis yol
    GD=[(-.2,-45.55)]+[IM(*p) for p in((316,134),(390,158.5),(440,171.5),(475,179),(570,174.5),(584,180),(603,188),(622,196.5))]
    KD=[(4.5,-42.6)]+[IM(*p) for p in((302,157.5),(316,140.5),(323,141.5),(358,157),(381,163.5),(408,168.5),(440,175),(475,183.5),(570,178.5),(596,186.5),(622,199))]
    kap=lambda L,u,v,w:(lambda q:(q-w,q+w))(sg.LineString(L).project(sg.Point(IM(u,v))))
    ribbon('Sur_YolGol',GD,1.75,.9,'moloz',S,gaps=[kap(GD,388.5,158.5,2.9)]);ribbon('Sur_YolKara',KD,4.2,1.2,'moloz',S,gaps=[kap(KD,388.5,165,2.9)])
    ort=[]
    g_,k_=sg.LineString(GD),sg.LineString(KD)
    for d in np.linspace(3,g_.length-3,150):
        p=g_.interpolate(d);q=k_.interpolate(k_.project(p));w=p.distance(q)
        if 1.2<w<6:ort.append((((p.x+q.x)/2,(p.y+q.y)/2),w))
    ys=sg.LineString([o[0] for o in ort]).simplify(.15);yg=kap(list(ys.coords),388.5,162,3.4);ribbon('Yol_Seki',list(ys.coords),.42,2.15,'kesme',S,gaps=[yg],cap='taszemin')
    ribbon('Sur_Kayikhane',[kh(3,24.6),px(915,210),px(890,345)],2.9,1.1,'moloz',S);ribbon('Sur_Gecit',[ks(-3.6,16.4),ks(-14.1,18.3)],2.0,.9,'moloz',S)
    for i,(l,h_,t_) in enumerate(yapilar.D):ribbon(f'Sur_Bag{i}',[IM(*q) for q in l],h_,t_,'moloz',S)
    # Gurlevi goleti: ceviren duvar + gole uzanan duvar (Campaigne haritasi; 163 m Otto-Dorn; yukseklik tahmin)
    GU=[topo.M(*p) for p in topo.GURLEVI];ribbon('Gurlevi_Duvar',[IM(653.5,240)]+GU+[IM(843,392)],2.2,1.1,'moloz',S)
    a,b=np.array(topo.M(*topo.GOLDUVAR[0])),np.array(topo.M(*topo.GOLDUVAR[1]));b=a+(b-a)/np.linalg.norm(b-a)*163;ribbon('Gol_Duvari',[tuple(a),tuple(b)],.7,1.7,'moloz',S,base=0)
    # surun bati yuzundeki ucgen payandalar (vaziyet planinda isaretli)
    for i,(u,v) in enumerate(((366,161),(407.5,170.5),(360.5,68),(391.5,109.5),(495,185),(530,184))):
        L=k_ if v>150 else sg.LineString(W1);p=sg.Point(IM(u,v));q=L.interpolate(L.project(p));n=np.array((p.x-q.x,p.y-q.y));n/=np.linalg.norm(n)+1e-9;t=np.array((-n[1],n[0]));o=np.array((q.x,q.y));z=float(H(*(o+n)));emit('Sur_Payanda',ext([tuple(o-t*1.1),tuple(o+n*1.9),tuple(o+t*1.1)],z-1.5,z+2.6),'moloz',S)
    # Kucuk Saray avlu portali: eyvan bicimli, kesme tas (yukseklik tahmin)
    a=np.array(IM(382.5,166));b=np.array(IM(393.5,167.5));c=(a+b)/2;ang=math.atan2(*(b-a)[::-1]);e=bpy.data.objects.new('AnaKapi',None);col(S).objects.link(e);z=float(H(*IM(389,163)));e.matrix_local=Matrix.Translation((*c,z))@Matrix.Rotation(ang,4,'Z');P=dict(parent=e)
    k=B(-3.6,-5.2,3.6,5.2,-2,5.2)-opening(-2.1,-5.2,2.1,-.5,0,2.4,'y',.62)-opening(-2.1,.5,2.1,5.2,0,2.4,'y',.62)-opening(-1.2,-.7,1.2,.7,0,2.2,'y',.7);emit('AnaKapi_Govde',k,['kesme','tepe'],S,lambda p,n:1 if n[2]>.9 and p[2]>5 else 0,**P);box('AnaKapi_Dam',-3.7,-5.3,3.7,5.3,5.2,5.45,'dam',S,**P);box('AnaKapi_Yol',-2.1,-5.6,2.1,5.6,-.3,.03,'taszemin',S,**P)
    from buyuk import leaf
    leaf('AnaKapi_Kanat',1.15,2.2,P,(-1.18,.45,.03),94,S);leaf('AnaKapi_Kanat',1.15,2.2,P,(1.18,.45,.03),86,S)
    # avluya giren tek sira yari acik revak: dogu (gol) ve guney kenar (ayak yerleri Arik planindaki izlerden, ortu tahmin)
    def revak(name,L,ds,h=2.7):
        A=sg.LineString(L);F_=[];kir=[];n=max(2,int(A.length/3.1));pts=[A.interpolate(i*A.length/n) for i in range(n+1)];zz=[float(H(p.x,p.y)) for p in pts];zt=max(np.mean(zz),0)+h
        for p,z in zip(pts,zz):F_.append(Manifold.cube((.55,.55,zt-z+.6),True).translate((p.x,p.y,(zt+z-.6)/2)))
        W=sg.LineString(L).parallel_offset(abs(ds),'left' if ds>0 else 'right',join_style=2);kc=list(W.coords)
        if sg.Point(kc[0]).distance(sg.Point(L[0]))>sg.Point(kc[-1]).distance(sg.Point(L[0])):kc=kc[::-1]
        po=sg.Polygon(list(L)+kc[::-1]).buffer(0);po=po if po.geom_type=='Polygon' else max(po.geoms,key=lambda g:g.area);pc=sg.polygon.orient(po.buffer(.28,join_style=2));E_=lambda g,a_,b_:ext([tuple(q) for q in list(sg.polygon.orient(g).exterior.coords)[:-1]],a_,b_)
        emit(name+'_Ayak',union(F_),'kesme',S);kr=sg.LineString(L).buffer(.17,cap_style=2,join_style=2);emit(name+'_Kiris',E_(kr,zt,zt+.26),'ahsap',S);emit(name+'_Alt',E_(pc,zt+.26,zt+.36),'ahsap',S);emit(name+'_Dam',E_(pc,zt+.36,zt+.56),'dam',S);return po
    w=lambda *q:[ks(*p) for p in q]
    REV=[]
    for nme,seg_ in(('Revak_Dogu',(1,2)),('Revak_Guney1',(3,4)),('Revak_Guney2',(4,5))):
        a_,b_=np.array(W1[seg_[0]]),np.array(W1[seg_[1]]);cx=np.array(ks(11,10));d_=(b_-a_)/np.linalg.norm(b_-a_);n_=np.array((-d_[1],d_[0]));n_=n_ if n_@(cx-a_)>0 else -n_;u=3.2 if nme=='Revak_Dogu' else 2.2;p_,q_=a_+d_*u+n_*3.0,b_-d_*u+n_*3.0
        ds=sg.LineString([p_,q_]).parallel_offset(2.4,'left');ds=2.4 if sg.LineString([a_,b_]).distance(ds.interpolate(.5,True))<1.2 else -2.4;REV.append(revak(nme,[tuple(p_),tuple(q_)],ds))
    # avlunun guneydogu kosesindeki tek oda
    from core import CrossSection as CS_
    od=sg.Polygon([IM(*q) for q in((349.5,90),(366,81),(372.5,90.5),(353,99))]);zo=yapilar.zemin(H,od);kk=od.exterior.buffer(.42,cap_style=2,join_style=2);m_=Manifold.extrude(CS_([list(sg.polygon.orient(kk).exterior.coords)[:-1],[tuple(q) for q in list(sg.polygon.orient(kk).interiors[0].coords)[:-1]]]),5.2).translate((0,0,zo-2));q0=np.array(IM(371,87.6));m_=m_-Manifold.cube((2.4,2.4,2),True).translate((*q0,zo+1.02));emit('KS_Oda_Duvar',m_,['kesme','tepe'],S,lambda p,n:1 if n[2]>.9 else 0);EX=lambda g,a_,b_:ext([tuple(q) for q in list(sg.polygon.orient(g).exterior.coords)[:-1]],a_,b_);emit('KS_Oda_Dam',EX(od.buffer(.5,join_style=2),zo+3.2,zo+3.45),'dam',S);emit('KS_Oda_Zemin',EX(od,zo-.2,zo+.02),'tuglazemin',S);ribbon('Sur_Oda',[ks(.3,13.6),IM(349.5,90)],2.4,.9,'moloz',S)
    E=yapilar.kur(lambda x,y:H(x,y)+.12)+REV+[od.buffer(1)]
    MS=GD
    BIN=unary_union(E+[Rk(gs,-1.5,-1.5,60.5,35),TERAS.buffer(1.5),Rk(gs,-3,33,23,47),Rk(ks,-1,-1,26,25),Rk(kh,-1,-2,37,27)]+[sg.LineString(q).buffer(1.6) for q in(W1,GD,KD,[kh(3,24.6),px(915,210),px(890,345)])]);BAD=BIN.union(YOLG.buffer(1.7))
    # bitki
    D='Bitki_Kaynak';T='Agaclar';servi=[konik(f'Servi_{i}',9+i*1.6,.95+.1*i,'servi',5200,i,D) for i in range(3)];kav=[konik(f'Kavak_{i}',13+i*2,1.7,'yaprak',6500,20+i,D,.72) for i in range(2)]
    cic=[agac(f'Badem_{i}',4.6+.5*i,('cicek' if i%2==0 else 'cicek2','yaprak'),15000,30+i,D,.036) for i in range(4)];agc=[agac(f'Agac_{i}',7.2+i,'yaprak',11000,40+i,D,.10) for i in range(3)];cal=[agac(f'Cali_{i}',1.9,'yaprak',2600,50+i,D,.06,1.5) for i in range(3)]
    r=random.Random(3)
    def put(src,x,y,z=None,s=1):
        o=bpy.data.objects.new(src.name+'_k',src.data);col(T).objects.link(o);z=float(H(x,y)) if z is None else z;o.location=(x,y,z);o.rotation_euler=(0,0,r.uniform(0,6.28));o.scale=(s*r.uniform(.9,1.1),)*2+(s*r.uniform(.88,1.12),);return o
    from shapely.geometry import Point
    for x,y,z in scatter(60,(-190,-190,95,60),BAD.buffer(3),7,13,lambda h,x,y:.35<h<2.6):put(agc[r.randrange(3)],x,y,z,r.uniform(.6,1.05))
    for x,y,z in scatter(90,(-300,40,220,300),BAD.buffer(4),12,14,lambda h,x,y:h>2):put((agc+kav+servi)[r.randrange(8)],x,y,z,r.uniform(.8,1.3))
    for x,y,z in scatter(260,(-170,-170,90,60),BAD.buffer(.4),2.5,15,lambda h,x,y:.4<h):put(cal[r.randrange(3)],x,y,z,r.uniform(.45,1.15))
    X,Y=np.random.default_rng(77).uniform(-420,300,5200),np.random.default_rng(78).uniform(70,420,5200);Z=H(X,Y);k=(nz(X,Y,70,51)+(Y-70)/520>.12)&(~shapely.contains(YOLG.buffer(4),shapely.points(X,Y)));uz=[agac(f'UzakAgac_{i}',7.5+i,'yaprak',1500,70+i,'UzakAgac',.30) for i in range(3)]+[konik('UzakAgac_s',11,1.2,'servi',900,75,'UzakAgac')];yuzeyinst('OrmanAlan',list(zip(X[k],Y[k],Z[k])),uz,.6,1.15,'UzakAgac',9)
    G='Cimen';ot=[cim('Ot_0',46,.34,'ot',1,G),cim('Ot_1',40,.42,'ot2',2,G),cim('Ot_2',30,.30,'ot',3,G,bas=('cicek2',.18,.022)),cim('Ot_3',26,.34,'ot',4,G,bas=('cicek2',.10,.02))]
    pts=scatter(1,(0,0,1,1),sg.Point(0,0),0,1) if False else None
    q=np.random.default_rng(16);X,Y=q.uniform(-150,85,95000),q.uniform(-172,40,95000);Z=H(X,Y);b=shapely.contains(BAD,shapely.points(X,Y));k=(~b)&(Z>.35);yuzeyinst('CimenAlan',list(zip(X[k],Y[k],Z[k]-.02)),ot,.7,1.5,G,5)
    Z_='Sazlik';sz=[cim(f'Saz_{i}',60,2.1+.3*i,'saz',60+i,Z_,.55,.22,.014,('kapi',.22)) for i in range(3)]
    X,Y=q.uniform(-190,130,90000),q.uniform(-215,-20,90000);Z=H(X,Y);kn=unary_union([KANAL.buffer(3),Rk(kh,30,-6,80,32)]);b=shapely.contains(kn,shapely.points(X,Y));cl=nz(X,Y,13,31)+nz(X,Y,5,32)*.5;k=(~b)&(Z<.12)&(Z>-1.35)&(cl>.09);yuzeyinst('SazAlan',list(zip(X[k],Y[k],np.minimum(Z[k],0)))[:5200],sz,.75,1.2,Z_,6)
    # kiyi kayalari
    rk=[]
    for i in range(3):
        m=Manifold.sphere(.5,14);V=np.array(m.to_mesh().vert_properties)[:,:3];F=np.array(m.to_mesh().tri_verts);rr=np.random.default_rng(i);V=V*(1+.35*(nz(V[:,0]*3+i*7,V[:,1]*3+V[:,2]*2,1,40+i)))[:,None]*(1.3,1,.65);rk.append(mesh(f'Kaya_{i}',V,F,'kaya',D))
    for x,y,z in scatter(420,(-180,-200,110,-20),BIN.difference(TERAS.buffer(9)).union(KANAL.buffer(2)),0,18,lambda h,x,y:-.35<h<.5):o=put(rk[r.randrange(3)],x,y,z-.05,r.choice((.5,.7,.9,1.4)))
    for o in bpy.data.collections[D].objects:o.location=(0,0,-500)
