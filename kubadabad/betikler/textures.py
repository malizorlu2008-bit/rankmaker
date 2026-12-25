import cv2,numpy as np,math,random
from concurrent.futures import ProcessPoolExecutor
rd=lambda a,k='d':cv2.imread(f'tex/{a}_{k}.jpg').astype(np.float32)
W=lambda n,i,q=90:cv2.imwrite(f't/{n}.jpg',np.clip(i,0,255).astype(np.uint8),[1,q])
def grade(a,out,rgb,con=1.0,sat=1.0,flat=0.0,size=2048):
    d=rd(a);
    if flat: # genis lekeleri duzle
        lo=cv2.GaussianBlur(np.tile(d,(1,1,1)),(0,0),160,borderType=cv2.BORDER_WRAP if False else cv2.BORDER_REFLECT);d=d-flat*(lo-lo.mean((0,1)))
    m=d.mean((0,1));g=d.mean(2,keepdims=True);c=(d-m);cg=(g-g.mean());c=cg+(c-cg)*sat
    W(out+'_d',cv2.resize(np.array(rgb[::-1],np.float32)+c*con,(size,size),interpolation=cv2.INTER_AREA))
    for k in'nr':W(out+'_'+k,cv2.resize(rd(a,k),(size,size),interpolation=cv2.INTER_AREA))
def nrm(h,s,out):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*s;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*s
    n=np.dstack([-gx,gy,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2,keepdims=True)
    W(out,(n[...,::-1]*.5+.5)*255,95)
def noise(n,oct=6,seed=0,p=.55):
    r=np.random.default_rng(seed);o=np.zeros((n,n),np.float32);a=1
    for k in range(oct):
        s=4*2**k;g=r.random((s,s)).astype(np.float32);g=np.pad(g,2,mode='wrap')
        f=n/s;q=cv2.resize(g,None,fx=f,fy=f,interpolation=cv2.INTER_CUBIC);b=int(2*f);o+=a*(q[b:b+n,b:b+n]-.5);a*=p
    return o/np.abs(o).max()
def plaster(out,rgb,amp,seed,h):
    n=2048;a=noise(n,8,seed,.62);b=noise(n,4,seed+1);f=noise(n,9,seed+2,.9)
    d=np.array(rgb[::-1],np.float32)*(1+amp*a+amp*.8*b+.02*f)[...,None];d[...,0]*=1-.10*np.clip(b,0,1)
    W(out+'_d',d);nrm(cv2.GaussianBlur(a*.6+f*.25,(0,0),1.2),h,out+'_n');W(out+'_r',np.dstack([215+25*a]*3))
# ---- cizim yardimcilari
def cr(p,n=10,closed=True):
    p=np.array(p,float);N=len(p);o=[]
    for i in range(N if closed else N-1):
        a,b,c,d=(p[(i+k)%N] if closed else p[min(max(i+k,0),N-1)] for k in(-1,0,1,2))
        for t in np.linspace(0,1,n,endpoint=False):o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.array(o)
class C:
    def __init__(s,n,bg):s.n=n;s.im=np.full((n,n,3),bg[::-1],np.uint8)
    def T(s,p):return np.int32(np.round((np.array(p)*.5+.5)*s.n*16))
    def poly(s,p,c,smooth=True):cv2.fillPoly(s.im,[s.T(cr(p) if smooth else p)],c[::-1],cv2.LINE_AA,4)
    def line(s,p,c,w,smooth=True,closed=False):cv2.polylines(s.im,[s.T(cr(p,closed=closed) if smooth else p)],closed,c[::-1],max(1,int(w*s.n/2)),cv2.LINE_AA,4)
    def dot(s,x,y,r,c):cv2.circle(s.im,tuple(int(v) for v in s.T((x,y))),int(r*s.n*8),c[::-1],-1,cv2.LINE_AA,4)
def scroll(c,col,seed):
    r=random.Random(seed)
    pts=[]
    for i in range(400):
        x,y=r.uniform(-.95,.95),r.uniform(-.95,.95)
        if all((x-a)**2+(y-b)**2>.047 for a,b in pts):pts.append((x,y))
    for x,y in pts:
        a=r.uniform(0,6.3);s=r.choice((-1,1));q=[(x+.115*(1-t/9)*math.cos(a+s*t*.72),y+.115*(1-t/9)*math.sin(a+s*t*.72)) for t in range(9)]
        c.line(q,col,.017)
        for t in(0,3):
            u,v=q[t];d=a+s*t*.72;c.poly([(u,v),(u+.06*math.cos(d-.5),v+.06*math.sin(d-.5)),(u+.10*math.cos(d),v+.10*math.sin(d)),(u+.05*math.cos(d+.7),v+.05*math.sin(d+.7))],col)
mir=lambda p:[(-x,y) for x,y in p]
def peacock(c,A,B,L,f=1):
    g=lambda p:[(f*x,y) for x,y in p]
    for i in range(9):
        a=math.radians(100+i*17);x,y=.02+.62*math.cos(a),.12-.62*math.sin(a)
        c.poly(g([(.02,.12),(x*.6-.07*math.sin(a),y*.6+.05-.07*math.cos(a)),(x,y),(x*.6+.07*math.sin(a),y*.6+.05+.07*math.cos(a))]),A if i%2 else B);c.dot(f*x*.93,y*.93+.01,.055,L);c.dot(f*x*.93,y*.93+.01,.03,B)
    c.poly(g([(-.2,.12),(0,-.02),(.2,-.12),(.26,-.36),(.34,-.46),(.45,-.42),(.43,-.32),(.38,-.1),(.3,.18),(.1,.32),(-.1,.27)]),A);c.poly(g([(.43,-.42),(.56,-.37),(.43,-.35)]),B,False);c.dot(f*.38,-.4,.018,L)
    for k in(-.06,.02,.1):c.line(g([(.35,-.46),(.36+k,-.6)]),B,.018,False);c.dot(f*(.36+k),-.61,.022,B)
    c.line(g([(-.08,.12),(.05,.02),(.2,.05)]),L,.022);c.line(g([(-.1,.2),(.05,.12),(.2,.13)]),L,.022)
    for k in(0,.14):c.line(g([(.06+k,.28),(.05+k,.5),(.15+k,.52)]),B,.024,False)
def eagle(c,A,B,L):
    for s in(1,-1):
        g=lambda p:[(s*x,y) for x,y in p]
        c.poly(g([(.1,-.2),(.3,-.38),(.56,-.36),(.66,-.12),(.62,.3),(.5,.12),(.45,.34),(.36,.14),(.3,.34),(.22,.12),(.1,.12)]),A)
        for k in range(4):c.line(g([(.2+.09*k,-.2-.02*k),(.24+.1*k,.06)]),L,.02,False)
        c.poly(g([(0,-.1),(.02,-.4),(.1,-.56),(.24,-.56),(.27,-.48),(.2,-.42),(.16,-.2)]),A);c.poly(g([(.24,-.54),(.38,-.46),(.25,-.45)]),B,False);c.dot(s*.18,-.5,.02,L)
        c.poly(g([(.04,.3),(.14,.46),(.3,.62),(.12,.58),(0,.66)]),A);c.line(g([(.12,.3),(.26,.42),(.36,.4)]),B,.03)
    c.poly([(-.14,-.2),(0,-.28),(.14,-.2),(.16,.15),(0,.36),(-.16,.15)],B);c.line([(-.08,-.02),(0,-.1),(.08,-.02),(0,.08)],L,.025,closed=True)
def fish(c,A,B,L):
    for s in(1,-1):
        g=lambda p:[(s*x,s*y) for x,y in p]
        c.poly(g([(-.55,.12),(-.3,.02),(.1,.02),(.36,.14),(.5,.02),(.56,.32),(.36,.24),(.1,.36),(-.3,.32)]),A if s>0 else B)
        c.line(g([(-.32,.05),(-.27,.17),(-.32,.29)]),L,.022)
        for k in range(5):
            for j in range(2):c.dot(s*(-.18+.1*k),s*(.13+.11*j),.022,L)
        c.dot(s*-.42,s*.13,.024,L)
def lion(c,A,B,L,f=1,hare=False):
    g=lambda p:[(f*x,y) for x,y in p]
    c.line(g([(-.42,-.02),(-.6,-.2),(-.52,-.44),(-.34,-.4)]),A,.055 if not hare else .02);c.dot(f*-.34,-.4,.06,B)
    c.poly(g([(-.46,-.06),(-.2,-.14),(.12,-.1),(.3,-.02),(.32,.16),(.1,.16),(-.2,.14),(-.44,.2)]),A)
    for x,b in((-.42,-.05),(-.28,.06),(.14,-.03),(.28,.1)):c.poly(g([(x-.05,.06),(x+.08,.06),(x+.05+b,.34),(x+.12+b,.52),(x-.02+b,.52),(x-.02+b*.5,.32)]),A)
    c.poly(g([(.1,-.04),(.12,-.32),(.28,-.48),(.46,-.42),(.52,-.24),(.44,-.08),(.3,.02)]),A if hare else B);c.dot(f*.38,-.3,.12,A);c.dot(f*.43,-.33,.022,L);c.line(g([(.4,-.22),(.48,-.23)]),L,.02,False)
    for q in(.22,.34):c.poly(g([(q-.04,-.42),(q,-.72 if hare else -.56),(q+.06,-.42)]),A)
    for x,y in((-.3,-.02),(-.12,.03),(.04,-.02),(.16,.06),(-.2,.08)):c.dot(f*x,y,.03,L)
def bagdas(c,A,B,L,f=1):
    c.dot(0,-.4,.27,L);cv2.circle(c.im,tuple(int(v) for v in c.T((0,-.4))),int(.27*c.n*8),B[::-1],max(2,c.n//90),cv2.LINE_AA,4)
    c.poly([(-.62,.5),(-.55,.26),(-.2,.2),(0,.28),(.2,.2),(.55,.26),(.62,.5),(.3,.6),(0,.5),(-.3,.6)],A)
    c.poly([(-.2,-.2),(.2,-.2),(.34,-.02),(.28,.3),(0,.36),(-.28,.3),(-.34,-.02)],A)
    c.line([(f*-.26,-.08),(f*-.44,.1),(f*-.3,.24)],A,.13);c.line([(f*.26,-.08),(f*.44,-.02),(f*.42,-.24)],A,.12);c.dot(f*.42,-.32,.07,B);c.dot(f*.42,-.43,.035,B)
    c.poly([(-.13,-.5),(0,-.56),(.13,-.5),(.13,-.34),(0,-.22),(-.13,-.34)],(238,222,194));c.poly([(-.17,-.3),(-.17,-.52),(0,-.66),(.17,-.52),(.17,-.3),(.12,-.48),(0,-.53),(-.12,-.48)],B)
    for x in(-.055,.055):c.dot(x,-.42,.016,B)
    c.line([(-.03,-.31),(.03,-.31)],B,.014,False);c.line([(-.16,-.18),(0,.05),(.16,-.18)],L,.03,False)
    for x in np.arange(-.5,.51,.17):
        for y in(.02,.14,.36,.48):
            if abs(x)<(.26 if y<.2 else .5):c.dot(x+(.08 if y in(.14,.48) else 0),y,.032,L)
def floral(c,A,B,L):
    for i in range(8):
        a=i*math.pi/4;r=lambda d,b:(d*math.cos(a+b),d*math.sin(a+b));c.poly([r(.12,0),r(.36,-.28),r(.62,0),r(.36,.28)],A if i%2 else B);c.line([r(.16,0),r(.48,0)],L,.03,False)
    c.dot(0,0,.14,B);c.dot(0,0,.07,L)
M=[peacock,eagle,fish,lion,bagdas,floral]
def star(R=1.,ro=0):# {8/2} yildiz
    o=[];ri=R*math.cos(math.pi/4)/math.cos(math.pi/8)
    for i in range(16):a=i*math.pi/8+ro;q=R if i%2==0 else ri;o.append((q*math.cos(a),q*math.sin(a)))
    return o
def cini(out,kind,N=4,S=512,seed=1):
    rn=random.Random(seed);n=N*S;im=np.zeros((n,n,3),np.uint8);hgt=np.zeros((n,n),np.float32)
    if kind=='lus':cz,cl,sz,scr=(38,24,30),(92,62,36),(222,190,120),(150,100,38)
    else:cz,cl,sz,scr=(30,150,158),(10,42,58),(236,230,212),(52,62,74)
    k=C(S*2,cz) # hac zemini (periyot basina 1 hac, yildiz koselerde merkezli)
    for q in range(4):
        a=q*math.pi/2;rt=lambda p:[(x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a)) for x,y in p]
        k.poly(rt([(0,.1),(.16,.34),(.12,.58),(0,.84),(-.12,.58),(-.16,.34)]),cl);k.poly(rt([(0,.26),(.07,.4),(0,.66),(-.07,.4)]),cz);k.line(rt([(.2,.12),(.24,.34),(.13,.46)]),cl,.035);k.line(rt([(-.2,.12),(-.24,.34),(-.13,.46)]),cl,.035)
    k.dot(0,0,.12,cl);k.dot(0,0,.06,cz)
    kc=cv2.resize(k.im,(S,S),interpolation=cv2.INTER_AREA)
    order=[0,4,1,3, 5,2,4,0, 1,3,5,4, 4,0,2,5] if kind!='kar' else [1,5,1,1,5,1,1,5]*2
    for i in range(N):
        for j in range(N):im[i*S:i*S+S,j*S:j*S+S]=np.clip(kc.astype(float)*rn.uniform(.86,1.1),0,255)
    im=np.roll(im,(0,0),(0,1))
    # yildizlar: merkez (i,j)*S
    for i in range(N):
        for j in range(N):
            c=C(S*2,sz)
            if kind=='lus':
                A,B,L=rn.choice([((116,70,24),(140,88,30),sz),((104,58,22),(124,76,26),sz)])
            else:A,B,L=rn.choice([((28,58,140),(34,34,58),sz),((24,128,150),(26,40,92),sz),((58,42,92),(26,92,138),sz),((30,66,150),(18,120,140),sz)])
            scroll(c,scr,seed*100+i*N+j);m=order[(i*N+j)%16];cc=C(S*2,sz)
            f=rn.choice((1,-1))
            for hx in(0,1): # hale
                if m in(0,4):M[m](c,A,B,L,f)
                elif m==3:lion(c,A,B,L,f,(i+j)%2==0)
                else:M[m](c,A,B,L)
            for q,co,w in((.965,sz,.07),(.985,A,.035),(.88,scr,.014)):c.line(star(q),co,w,False,True)
            s=cv2.resize(c.im,(S,S),interpolation=cv2.INTER_AREA).astype(np.float32)*rn.uniform(.9,1.05)
            mk=np.zeros((S*2,S*2),np.uint8);cv2.fillPoly(mk,[c.T(star(.985))],255,cv2.LINE_AA,4);mk=cv2.resize(mk,(S,S),interpolation=cv2.INTER_AREA)/255.
            ys=np.arange(i*S-S//2,i*S+S//2)%n;xs=np.arange(j*S-S//2,j*S+S//2)%n;ix=np.ix_(ys,xs)
            gr=np.zeros((S*2,S*2),np.uint8);cv2.polylines(gr,[c.T(star(.992))],True,255,15,cv2.LINE_AA,4);gr=cv2.resize(gr,(S,S),interpolation=cv2.INTER_AREA)/255.
            t=im[ix].astype(np.float32);t=t*(1-mk[...,None])+s*mk[...,None];g3=gr[...,None];t=t*(1-g3)+np.array((168,184,194),np.float32)*g3;im[ix]=np.clip(t,0,255)
            hgt[ix]=np.maximum(hgt[ix],gr)
    im=im[...,:].astype(np.float32);nz=noise(n,7,seed);im*=(1+.08*nz)[...,None]
    W(out+'_d',im,92);h=1-hgt;h=cv2.GaussianBlur(h,(0,0),2.2)+.10*noise(n,5,seed+5);nrm(h.astype(np.float32),2.2,out+'_n');W(out+'_r',np.dstack([26+170*hgt+14*nz]*3))
def carpet(out,g,b,seed):
    w,h=1024,1536;im=np.zeros((h,w,3),np.uint8);im[:]=b[::-1];cr_=(226,204,160)
    def R(x0,y0,x1,y1,c):cv2.rectangle(im,(x0,y0),(x1,y1),c[::-1],-1)
    def kuf(x,y,a,c): # kufi sus birimi
        u=[(0,0,96,14),(0,0,14,96),(41,0,55,80),(82,0,96,96),(20,96,40,84),(60,96,80,84)]
        for q in u:
            p=np.array([(q[0],q[1]),(q[2],q[1]),(q[2],q[3]),(q[0],q[3])],float)-48
            for _ in range(a):p=np.stack([-p[:,1],p[:,0]],1)
            cv2.fillPoly(im,[np.int32(p+(x,y))],c[::-1])
    for x in range(64,w,128):kuf(x,64,2,cr_);kuf(x,h-64,0,cr_)
    for y in range(192,h-128,128):kuf(64,y,1,cr_);kuf(w-64,y,3,cr_)
    R(128,128,w-129,h-129,cr_);R(140,140,w-141,h-141,g)
    k=0
    for y in range(210,h-180,124):
        for x in range(212+(62 if k%2 else 0),w-170,124):
            p=lambda r,o=math.pi/8:np.int32([(x+r*math.cos(o+i*math.pi/4),y+r*math.sin(o+i*math.pi/4)) for i in range(8)])
            cv2.fillPoly(im,[p(52)],b[::-1]);cv2.polylines(im,[p(52)],True,cr_[::-1],5);cv2.fillPoly(im,[np.int32([(x+a*30*c_,y+b_*30) for a,b_,c_ in((1,0,1),(0,1,1),(-1,0,1),(0,-1,1))])],cr_[::-1]);cv2.rectangle(im,(x-11,y-11),(x+11,y+11),g[::-1],-1)
            for a in range(4):cv2.line(im,(x,y),(x+int(42*math.cos(a*math.pi/2+.785)),y+int(42*math.sin(a*math.pi/2+.785))),cr_[::-1],4)
        k+=1
    f=im.astype(np.float32);r=np.random.default_rng(seed);f*=1+.07*cv2.GaussianBlur(r.normal(size=(h,w)).astype(np.float32),(0,0),1)[...,None]*2;f*=(1+.10*cv2.resize(r.random((12,1)).astype(np.float32)-.5,(w,h)))[...,None]
    W(out+'_d',f)
def relief(): # R odasi alci dolabi: yukseklik haritasi 1.95 x 2.15 m
    px=1000;w,h=int(1.95*px),int(2.15*px);H=np.zeros((h,w),np.float32);op=np.zeros((h,w),np.uint8)
    def st(x,y,r,v,a=16,ri=.62):
        p=np.int32([((x+(r if i%2==0 else r*ri)*math.cos(i*math.pi/a))*16,(y+(r if i%2==0 else r*ri)*math.sin(i*math.pi/a))*16) for i in range(2*a)]);cv2.fillPoly(H,[p],v,cv2.LINE_AA,4)
    def ros(x,y,r,v,lb):
        for i in range(lb):cv2.circle(H,(int(x+r*.6*math.cos(i*2*math.pi/lb)),int(y+r*.6*math.sin(i*2*math.pi/lb))),max(1,int(r*.36)),v,-1,cv2.LINE_AA)
        cv2.circle(H,(int(x),int(y)),max(1,int(r*.32)),v*.6,-1,cv2.LINE_AA)
    # uc bordur: rozet seritli / 12 kollu yildiz / yildiz-hac
    B=(62,58,54);o=0
    for bi,bw in enumerate(B):
        x0,y0,x1,y1=o,o,w-o,h-o;cv2.rectangle(H,(x0,y0),(x1-1,y1-1),(.5,.18,.5)[bi],-1);cv2.rectangle(H,(x0,y0),(x1-1,y1-1),1,5)
        def al(L):
            n=max(1,round(L/bw));return [(i+.5)*L/n for i in range(n)]
        P=[(x0+t,y0+bw/2) for t in al(x1-x0)]+[(x0+t,y1-bw/2) for t in al(x1-x0)]+[(x0+bw/2,y0+t) for t in al(y1-y0)]+[(x1-bw/2,y0+t) for t in al(y1-y0)]
        for x,y in P:
            if bi==0:st(x,y,bw*.42,.25,8,.95);ros(x,y,bw*.38,1.,8)
            elif bi==1:st(x,y,bw*.46,.9,12,.7);st(x,y,bw*.33,.2,12,.8);ros(x,y,bw*.24,1.,12)
            else:st(x,y,bw*.47,.05,8,.76);st(x,y,bw*.38,.95,8,.76);ros(x,y,bw*.2,.3,8)
        o+=bw
    iw=(w-2*o);cw=iw/2;rh=(h-2*o)/2;cv2.rectangle(H,(o,o),(w-o,h-o),.35,-1)
    def bird(cx,cy,s,f):
        def g(p):return np.int32([((cx+f*x*s)*16,(cy+y*s)*16) for x,y in p])
        for i in range(10):
            a=math.radians(96+i*13);L=.98+.12*math.sin(i);tx,ty=L*math.cos(a),-L*math.sin(a)
            q=[(0,.05),(tx*.55-.09*math.sin(a),ty*.55-.09*math.cos(a)),(tx,ty),(tx*.55+.09*math.sin(a),ty*.55+.09*math.cos(a))]
            cv2.fillPoly(H,[g(cr(q))],.72+.025*(i%2)*6,cv2.LINE_AA,4);cv2.polylines(H,[g(cr(q))],True,.45,3,cv2.LINE_AA,4);cv2.circle(H,(int(cx+f*tx*.88*s),int(cy+ty*.88*s)),int(.055*s),1.,-1,cv2.LINE_AA)
        cv2.fillPoly(H,[g(cr([(-.22,.14),(.0,-.02),(.2,-.1),(.26,-.36),(.34,-.48),(.46,-.44),(.44,-.32),(.38,-.08),(.28,.2),(.08,.3)]))],1.,cv2.LINE_AA,4);cv2.fillPoly(H,[g([(.44,-.45),(.6,-.38),(.44,-.36)])],.95,cv2.LINE_AA,4)
        for k in(-.07,.02,.11):cv2.line(H,tuple(int(v/16) for v in g([(.36,-.46)])[0]),tuple(int(v/16) for v in g([(.36+k,-.66)])[0]),.95,4,cv2.LINE_AA)
        cv2.circle(H,(int(cx+f*.39*s),int(cy-.42*s)),4,.3,-1);cv2.polylines(H,[g(cr([(-.1,.14),(.06,.04),(.24,.08)],closed=False))],False,.5,4,cv2.LINE_AA,4)
        for k in(.02,.14):cv2.line(H,tuple(int(v/16) for v in g([(k,.26)])[0]),tuple(int(v/16) for v in g([(k-.02,.46)])[0]),.9,6,cv2.LINE_AA)
    rn=random.Random(4)
    for r in range(2):
        for c in range(2):
            x0,y0=o+c*cw,o+r*rh;x1,y1=x0+cw,y0+rh
            for t in range(int(y0)+34,int(y1),34):
                for xx in(x0+17,x1-17):st(xx,t,14,.85,8,.76)
            for t in range(int(x0)+40,int(x1)-20,34):st(t,y0+20,14,.85,8,.76)
            cv2.rectangle(H,(int(x0),int(y0)),(int(x1),int(y1)),1,5);cv2.rectangle(H,(int(x0)+36,int(y0)+40),(int(x1)-36,int(y1)),.95,5)
            cx=(x0+x1)/2;hw=cw/2-78;ys=y0+rh*.50;yt=y0+rh*.155 # uc dilimli, tepesi duz kemer
            q=[(-hw,y1+9),(-hw,ys)]+[(-hw+.02*hw+ .30*hw*(1-math.cos(a)),ys-.115*rh*math.sin(a)-0) for a in np.linspace(0,1.45,10)]+[(-hw*.60+.27*hw*(1-math.cos(a)),ys-.135*rh-.12*rh*math.sin(a)) for a in np.linspace(0,1.5,10)]+[(-hw*.28,ys-.27*rh),(-hw*.24,yt)]
            q=q+[(-a,b) for a,b in q[::-1]];pp=np.int32([((cx+a)*16,b*16) for a,b in q])
            msk=np.zeros_like(op);cv2.fillPoly(msk,[pp],255,cv2.LINE_AA,4)
            # rumi zemin
            for _ in range(130):
                x,y=rn.uniform(x0+50,x1-50),rn.uniform(y0+52,ys+10)
                if msk[int(y),int(x)]==0:
                    a=rn.uniform(0,6);s=rn.choice((-1,1));p=[(x+26*(1-t/8)*math.cos(a+s*t*.75),y+26*(1-t/8)*math.sin(a+s*t*.75)) for t in range(8)];cv2.polylines(H,[np.int32(np.array(cr(p,closed=False))*16)],False,.7,5,cv2.LINE_AA,4)
            bird(x0+138,y0+rh*.31,172,1);bird(x1-138,y0+rh*.31,172,-1)
            cv2.polylines(H,[pp],True,1.,20,cv2.LINE_AA,4);cv2.polylines(H,[pp],True,.55,6,cv2.LINE_AA,4);cv2.fillPoly(op,[pp],255,cv2.LINE_AA,4)
    H=cv2.GaussianBlur(H,(0,0),1.6);n=noise(2560,7,9)[:h,:w];np.save('t/dolap_h.npy',(H+.06*n).astype(np.float32));np.save('t/dolap_op.npy',op)
    nrm((H+.05*n).astype(np.float32),3.,'dolap_n');W('dolap_d',np.array((158,186,212),np.float32)*(.80+.22*H+.06*n)[...,None]);W('dolap_onizle',np.where(op>0,20,H*200+40))
def gecme(out): # tackapi geometrik gecme bordur
    n=1024;H=np.zeros((n,n),np.float32);s=n//4
    for i in range(-1,5):
        for j in range(-1,5):
            for ox,oy in((0,0),(s/2,s/2)):
                x,y=j*s+ox,i*s+oy
                for q,v,t in((.52,1.,16),(.30,1.,10)):cv2.polylines(H,[np.int32([((x+a*s*q)*16,(y+b*s*q)*16) for a,b in star()])],True,v,t,cv2.LINE_AA,4)
                cv2.circle(H,(int(x),int(y)),int(s*.09),.9,-1,cv2.LINE_AA)
    H=cv2.GaussianBlur(H,(0,0),2);z=noise(n,7,3);nrm(H+.12*z,3.2,out+'_n');W(out+'_d',np.array((150,182,206),np.float32)*(.72+.30*H+.10*z)[...,None]);W(out+'_r',np.full((n,n,3),215.))
J=[(grade,('old_stone_wall','moloz',(172,152,122),1.15,.9,.5)),(grade,('old_stone_wall','istinat',(150,134,110),1.25,.9,.4)),(grade,('white_sandstone_blocks_02','kesme',(198,178,144),1.,.8,.3)),
(grade,('stone_pavers','taszemin',(176,160,134),1.35,.8,.6)),(grade,('terracotta_floor_tiles','tuglazemin',(172,100,68),1.3,.9,.3)),(grade,('medieval_red_brick','tugla',(170,104,74),.95,.85,.3)),
(grade,('wood_planks','ahsap',(112,72,42),.9,.9,.5)),(grade,('medieval_wood','kapi',(104,66,40),.9,.6,.2)),(grade,('oak_wood_planks','tekne',(126,84,50),1.1,.8,.2)),
(grade,('rocky_terrain_02','cim',(138,140,132),1.1,.5,.8)),(grade,('coast_sand_rocks_02','kiyi',(150,140,120),1.,.5,.6)),(grade,('clay_plaster','dam',(170,146,112),1.6,.6,.5)),(grade,('large_sandstone_blocks_01','mermer',(206,196,178),.7,.5,.6)),
(plaster,('siva',(224,202,168),.07,11,1.4)),(plaster,('dissiva',(206,178,138),.20,21,2.6)),
(cini,('cini_sir','sir',4,512,3)),(cini,('cini_lus','lus',4,512,8)),(cini,('cini_kar','kar',4,512,5)),
(carpet,('hali1',(150,34,28),(28,44,78),1)),(carpet,('hali2',(34,52,92),(142,40,30),2)),(relief,()),(gecme,('gecme',))]
if __name__=='__main__':
    with ProcessPoolExecutor(3) as x:
        for f in [x.submit(a,*b) for a,b in J]:f.result()
