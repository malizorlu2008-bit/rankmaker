"""Uzak arazi: gercek vadi/sirt dokusu icin akarsu asinimi (stream-power) cozulmus yukseklik alani."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,math
from numba import njit
from scipy.ndimage import gaussian_filter,zoom,map_coordinates
D=22.;X0,X1,Y0,Y1=-10500,10500,-11000,8600
def fbm(sh,s,seed,oc=5):
    r=np.random.default_rng(seed);o=np.zeros(sh);a=1
    for k in range(oc):
        n=(int(sh[0]*D/s)+4,int(sh[1]*D/s)+4);g=r.standard_normal(n);yy,xx=np.mgrid[0:sh[0],0:sh[1]];o+=a*map_coordinates(g,[yy*D/s+1,xx*D/s+1],order=3,mode='nearest');a*=.5;s/=2
    return o/o.std()
@njit(cache=True)
def asin(h,U,fix,n,dt,K,m,cell):
    N,M=h.shape;S=N*M;rec=np.zeros(S,np.int64);dl=np.zeros(S)
    for it in range(n):
        h+=U*dt;f=h.ravel()
        for i in range(N):
            for j in range(M):
                p=i*M+j;rec[p]=p;dl[p]=cell
                if fix[i,j]:continue
                b=0.
                for a in(-1,0,1):
                    for c in(-1,0,1):
                        if(a or c)and 0<=i+a<N and 0<=j+c<M:
                            L=cell*(1.41421 if a and c else 1.);s=(h[i,j]-h[i+a,j+c])/L
                            if s>b:b=s;rec[p]=(i+a)*M+j+c;dl[p]=L
        od=np.argsort(f);A=np.full(S,cell*cell)
        for q in range(S-1,-1,-1):
            p=od[q]
            if rec[p]!=p:A[rec[p]]+=A[p]
        for q in range(S):
            p=od[q];r=rec[p]
            if r!=p:
                F=K*dt*A[p]**m/dl[p];f[p]=(f[p]+F*f[r])/(1+F)
        # yamac dengesi
        T=.95*cell
        for i in range(1,N-1):
            for j in range(1,M-1):
                if fix[i,j]:continue
                for a,c in((0,1),(1,0),(0,-1),(-1,0)):
                    d=h[i,j]-h[i+a,j+c]
                    if d>T:h[i,j]-=(d-T)*.25;h[i+a,j+c]+=(d-T)*.25*(0 if fix[i+a,j+c] else 1)
    return h
def alan():
    x=np.arange(X0,X1,D);y=np.arange(Y0,Y1,D);X,Y=np.meshgrid(x,y);sh=X.shape
    w=fbm(sh,2600,5,3)*230;R=np.hypot(X,Y)
    # kiyi: bati karasi + golu cevreleyen uzak daglar
    ky=150+.00006*np.abs(X)**2*.06+w*.55*np.clip((np.abs(X)-420)/900,0,1);bati=Y-ky
    kuz=X-(5000+w*1.6-.10*(Y+6000)*0);gun=-X-(4300+w*1.6);dogu=-Y-(7600+w*1.8)
    d=np.maximum.reduce([bati,kuz,gun,dogu]);kara=d>0
    ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
    n1=fbm(sh,3000,11,5);n2=fbm(sh,900,12,4)
    U=.05+.55*ss(550,1700,bati)+3.6*ss(2300,3900,bati)+2.2*ss(300,1900,np.maximum.reduce([kuz,gun,dogu]))
    U*=np.clip(1+.34*n1+.12*n2,.12,2.2)
    fix=~kara;h=np.where(kara,np.clip(d,0,900)*.02+n2*2,-4.);h=asin(h.copy(),U*kara,fix,140,1.,.0125,.45,D)
    h=np.where(kara,h,-4.)
    print('asinim',h.max());h*=1180/h.max()
    h+=np.where(kara,ss(0,160,d)*(6+fbm(sh,420,13,4)*4*ss(100,600,d)),0)
    return x,y,h,d
def renk(x,y,h,d):
    gy,gx=np.gradient(h,D);s=np.hypot(gx,gy);lap=gaussian_filter(h,3)-h;X,Y=np.meshgrid(x,y);sh=h.shape;n=fbm(sh,300,21,4);n2=fbm(sh,90,22,2);ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
    ot=np.array((.17,.21,.085));kuru=np.array((.33,.29,.16));mese=np.array((.045,.075,.028));kaya=np.array((.36,.34,.31));kar=np.array((.86,.89,.93))
    M=lambda C,c,w:C*(1-w[...,None])+c*w[...,None]
    C=np.tile(ot,(*sh,1));C=M(C,kuru,np.clip(.35+.3*n,0,.9));orm=np.clip(.55+.35*n+.45*n2+lap*.05,0,1)*ss(18,60,h)*(1-ss(520,800,h+n*70));C=M(C,mese,orm*.92)
    C=M(C,kaya*1.0,np.clip(ss(.55,.85,s)+ss(560,860,h+n*60)*.85,0,1));C=C*(1+.12*n2-.0*s)[...,None];C=M(C,kar,ss(640,860,h+n*55+lap*3)*(1-ss(.85,1.15,s))*.95)
    # hava perspektifi (albedo'ya islenir: her isikta calisir)
    R=np.hypot(X,Y+60);w=1-np.exp(-np.maximum(R-500,0)/6500);C=M(np.clip(C,.02,1),np.array((.40,.50,.60)),w*.85);return np.clip(C,0,1)
def nesne(bpy,x,y,h,C,d,step=1,name='Daglar',lim=None):
    sl=np.s_[::step,::step];xx,yy,hh,CC,dd=x[::step],y[::step],h[sl],C[sl],d[sl];X,Y=np.meshgrid(xx,yy);n=len(xx);i=np.arange(X.size).reshape(X.shape);F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
    ok=(hh.ravel()[F].max(1)>-3.5);cx,cy=X.ravel()[F].mean(1),Y.ravel()[F].mean(1);ok&=~((cx>-395)&(cx<280)&(cy<398)&(cy>-400));F=F[ok];u,inv=np.unique(F,return_inverse=True);F=inv.reshape(-1,4);V=np.stack([X.ravel(),Y.ravel(),hh.ravel()],1)[u]
    me=bpy.data.meshes.new(name);me.vertices.add(len(V));me.vertices.foreach_set('co',V.astype(np.float32).ravel());me.loops.add(F.size);me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype=np.int32));me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));me.update(calc_edges=True)
    a=me.color_attributes.new('Renk','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.concatenate([CC.reshape(-1,3)[u],np.ones((len(u),1))],1).astype(np.float32).ravel());me.materials.append(bpy.data.materials['dag']);o=bpy.data.objects.new(name,me);bpy.data.collections['Uzak'].objects.link(o);print(name,len(V),'nokta');return o
def malz(bpy):
    nt=bpy.data.materials['dag'].node_tree;N=nt.nodes.new;L=nt.links.new;p=nt.nodes['Principled BSDF'];a=[n for n in nt.nodes if n.type=='VERTEX_COLOR'][0];g=N('ShaderNodeNewGeometry')
    t=N('ShaderNodeTexNoise');t.inputs['Scale'].default_value=.035;t.inputs['Detail'].default_value=9;t.inputs['Roughness'].default_value=.62;L(g.outputs[0],t.inputs[0])
    b=N('ShaderNodeBump');b.inputs['Strength'].default_value=.8;b.inputs['Distance'].default_value=14;L(t.outputs[0],b.inputs['Height']);L(b.outputs[0],p.inputs['Normal'])
    r=N('ShaderNodeMapRange');r.inputs[1].default_value=.3;r.inputs[2].default_value=.7;r.inputs[3].default_value=.62;r.inputs[4].default_value=1.32;L(t.outputs[0],r.inputs[0]);m=N('ShaderNodeVectorMath');m.operation='SCALE';L(a.outputs[0],m.inputs[0]);L(r.outputs[0],m.inputs[3]);L(m.outputs[0],p.inputs['Base Color']);p.inputs['Specular IOR Level'].default_value=.1
def agac_ek(bpy,x,y,h,d,seed=5,n=26000):
    r=np.random.default_rng(seed);X=r.uniform(-1900,1900,n*3);Y=r.uniform(60,1900,n*3);j,i=(Y-Y0)/D,(X-X0)/D;Z=map_coordinates(h,[j,i],order=1);dd=map_coordinates(d,[j,i],order=1);cl=map_coordinates(fbm(h.shape,300,21,4),[j,i],order=1)
    k=(dd>25)&(cl+r.uniform(-.7,.7,len(X))>.0)&~((X>-430)&(X<312)&(Y<428));k&=r.random(len(X))<np.clip(1.25-np.hypot(X,Y)/2300,.15,1);X,Y,Z=X[k][:n],Y[k][:n],Z[k][:n]
    ks=sorted([o for o in bpy.data.objects if o.name.startswith('OrmanAlan')],key=lambda o:o.name);w=r.choice(len(ks),len(X),p=[.31,.31,.31,.07] if len(ks)==4 else None)
    for q,o in enumerate(ks):
        me=o.data;V=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',V);V=V.reshape(-1,3);m=w==q;s=r.uniform(.6,1.25,m.sum())/2;a=r.uniform(0,6.28,m.sum())
        Q=np.stack([np.stack([X[m]+s*np.cos(a+t),Y[m]+s*np.sin(a+t),Z[m]-.2],1) for t in(0,math.pi/2,math.pi,1.5*math.pi)],1).reshape(-1,3);W=np.concatenate([V,Q.astype(np.float32)])
        F=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',F);F=np.concatenate([F,np.arange(len(V),len(W))]).astype(np.int32);ne=bpy.data.meshes.new(o.name);ne.vertices.add(len(W));ne.vertices.foreach_set('co',W.ravel());ne.loops.add(len(F));ne.loops.foreach_set('vertex_index',F);ne.polygons.add(len(F)//4);ne.polygons.foreach_set('loop_start',np.arange(0,len(F),4,dtype=np.int32));ne.update(calc_edges=True)
        for mt in me.materials:ne.materials.append(mt)
        o.data=ne
    print('ek agac',len(X))
if __name__=='__main__':
    import bpy;A=sys.argv;bpy.ops.wm.open_mainfile(filepath=A[1]);x,y,h,d=alan();C=renk(x,y,h,d);np.savez_compressed('work/dag.npz',x=x,y=y,h=h.astype(np.float32),d=d.astype(np.float32),C=C.astype(np.float32))
    for o in list(bpy.data.objects):
        if o.name.startswith('Dag_') or o.name.startswith('Ada'):
            if o.name.startswith('Dag_'):bpy.data.objects.remove(o)
    malz(bpy);nesne(bpy,x,y,h,C,d);agac_ek(bpy,x,y,h,d);bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A[2]));print('KAYIT')
