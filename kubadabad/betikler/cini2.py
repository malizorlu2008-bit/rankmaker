"""Kubadabad sir alti cinileri icin kendi cizimlerim: firca konturu, birikmis boya, catlak sir. Birim: yildiz yaricapi=1, y yukari."""
import cv2,numpy as np,math;cv2.setNumThreads(1)
from textures import noise,nrm,star,W
def sp(p,closed=False,n=14):
    p=np.array(p,float);N=len(p);o=[]
    for i in range(N if closed else N-1):
        a,b,c,d=(p[(i+k)%N] if closed else p[min(max(i+k,0),N-1)] for k in(-1,0,1,2))
        for t in np.linspace(0,1,n,endpoint=False):o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    if not closed:o.append(p[-1])
    return np.array(o)
INK=np.array((30,26,34.));KOB=np.array((26,42,108.));TUR=np.array((18,132,146.));MOR=np.array((84,48,82.));SIR=np.array((233,232,220.));KIR=np.array((176,128,100.))
class T:
    def __init__(s,n,seed,bg=SIR):
        s.n=n;s.r=np.random.default_rng(seed);s.im=np.ones((n,n,3))*bg;s.nz=cv2.resize(noise(512,6,seed),(n,n),interpolation=cv2.INTER_CUBIC);s.nz2=cv2.resize(noise(512,5,seed+77),(n,n),interpolation=cv2.INTER_CUBIC)
    def P(s,p):return ((np.array(p)*(1,-1)*.5+.5)*s.n*16).round().astype(np.int32)
    def mask(s,p):m=np.zeros((s.n,s.n),np.uint8);cv2.fillPoly(m,[s.P(p)],255,cv2.LINE_AA,4);return m/255.
    def kut(s,q,pay):
        x=(np.array(q)[:,0]*.5+.5)*s.n;y=(-np.array(q)[:,1]*.5+.5)*s.n;return np.s_[max(0,int(y.min()-pay)):min(s.n,int(y.max()+pay)+2),max(0,int(x.min()-pay)):min(s.n,int(x.max()+pay)+2)]
    def mur(s,q,c,a=1.,birik=.35):# boya: kenarda birikir, icte acilir
        k=max(3,s.n/90);z=s.kut(q,3);oy,ox=z[0].start,z[1].start;m=np.zeros((z[0].stop-oy,z[1].stop-ox),np.uint8)
        if m.size==0:return
        cv2.fillPoly(m,[s.P(q)-np.array((ox*16,oy*16),np.int32)],255,cv2.LINE_AA,4);m=m/255.;b=cv2.GaussianBlur(m,(0,0),k);e=np.clip((1-b)*2,0,1)*m;d=np.clip(1-.20*s.nz[z]-.10*s.nz2[z],0.6,1.3);v=np.clip(m*a*(.80+birik*.55*e+.16*s.nz[z]),0,1)[...,None];s.im[z]=s.im[z]*(1-v)+(np.array(c)*d[...,None])*v
    def sil(s,q):# altta kalan boyayi sir rengiyle kapat
        z=s.kut(q,3);m=np.zeros((z[0].stop-z[0].start,z[1].stop-z[1].start),np.uint8)
        if m.size:
            cv2.fillPoly(m,[s.P(q)-np.array((z[1].start*16,z[0].start*16),np.int32)],255,cv2.LINE_AA,4);v=(m/255.)[...,None];s.im[z]=s.im[z]*(1-v)+SIR*v
    def dol(s,p,c,closed=True,smooth=True,a=1.):
        q=sp(p,True) if smooth else np.array(p);s.sil(q);s.mur(q+s.r.normal(0,.0025,2),c,a);return q
    def cz(s,p,w=.016,c=INK,closed=False,smooth=True,uc=.35):# degisken kalinlikli firca cizgisi
        q=sp(p,closed) if smooth else np.array(p,float);z=s.kut(q,w*s.n+3);of=np.array((z[1].start*16,z[0].start*16),np.int32);m=np.zeros((z[0].stop-z[0].start,z[1].stop-z[1].start),np.uint8);N=len(q);ph=s.r.uniform(0,6);
        for i in range(N-(0 if closed else 1)):
            t=i/max(1,N-1);k=1 if closed else uc+(1-uc)*math.sin(math.pi*min(1,max(0,t)))**.6;ww=w*k*(1+.16*math.sin(i*.33+ph));cv2.line(m,tuple((s.P(q[i])-of).tolist()),tuple((s.P(q[(i+1)%N])-of).tolist()),255,max(1,int(round(ww*s.n/2))),cv2.LINE_AA,4)
        v=(m/255.*np.clip(.93+.13*s.nz2[z],0,1))[...,None];s.im[z]=s.im[z]*(1-v)+np.array(c)*v
    def nk(s,x,y,r,c=INK,a=1.):t=np.linspace(0,2*math.pi,18,endpoint=False);rr=r*(1+.10*np.sin(t*3+s.r.uniform(0,6)));s.mur(np.stack([x+rr*np.cos(t),y+rr*np.sin(t)],1),c,a)
def yaprak(c,x,y,a,L,w,col=INK):
    d=np.array((math.cos(a),math.sin(a)));n=np.array((-d[1],d[0]));o=np.array((x,y));c.dol([o,o+d*L*.35+n*w,o+d*L*.8+n*w*.45,o+d*L,o+d*L*.7-n*w*.6,o+d*L*.3-n*w*.7],col)
def dal(c,p,col=INK,n=7,L=.10,w=.034,nar=False,k=.014):# yaprakli dal
    q=sp(p);c.cz(p,k,col)
    for i in range(n):
        j=int((i+.7)/(n+.4)*(len(q)-2));t=q[min(j+1,len(q)-1)]-q[j];a=math.atan2(t[1],t[0]);s=1 if i%2 else -1
        if nar and i%3==1:c.nk(*(q[j]+np.array((-math.sin(a),math.cos(a)))*s*.055),.034,col)
        else:yaprak(c,*q[j],a+s*.85,L,w,col)
def cerceve(c,A=INK,ic=.90):
    c.cz([(x*.955,y*.955) for x,y in star()],.030,A,True,False);c.cz([(x*.875,y*.875) for x,y in star()],.011,INK,True,False)
def halka(c,poly,step=.115,r=.030,seed=0,koy=SIR):
    m=c.mask(poly);m=cv2.erode((m*255).astype(np.uint8),np.ones((max(3,int(c.n*.022)),)*2))
    for j in range(-9,10):
        for i in range(-9,10):
            x,y=(i+.5*(j%2))*step+c.r.normal(0,.006),j*step*.88+c.r.normal(0,.006);u,v=int((x*.5+.5)*c.n),int((-y*.5+.5)*c.n)
            if 0<=u<c.n and 0<=v<c.n and m[v,u]>200:c.nk(x,y,r,koy);c.nk(x,y,r*.36,INK)
def bas(c,x,y,h,yon=0,hale=True,A=KOB):
    f=1 if yon>=0 else -1;X=lambda u,v:(x+u*h*(f if yon else 1),y+v*h)
    if hale:c.cz([X(1.08*math.cos(t),.10+1.12*math.sin(t)) for t in np.linspace(0,2*math.pi,16,endpoint=False)],.020,A,True)
    # sac: iki yanda orgu
    c.dol([X(-.62,.35),X(-.45,.80),X(0,.98),X(.45,.80),X(.62,.35),X(.70,-.25),X(.80,-.80),X(.62,-.86),X(.52,-.40),X(-.52,-.40),X(-.62,-.86),X(-.80,-.80),X(-.70,-.25)],INK)
    yz=[X(-.46,.42),X(0,.62),X(.46,.42),X(.52,-.05),X(.32,-.52),X(0,-.72),X(-.32,-.52),X(-.52,-.05)];c.dol(yz,np.array((240,234,218.)));c.cz(yz,.009,closed=True)
    d=.10 if yon else 0
    for s in(-1,1):
        ex=.23*s+d;c.cz([X(ex-.17,.06),X(ex,.13),X(ex+.18,.05)],.012);c.cz([X(ex-.15,.04),X(ex,-.01),X(ex+.16,.04)],.007);c.nk(*X(ex+.02,.055),.055*h,INK);c.cz([X(ex-.19,.24),X(ex,.33),X(ex+.19,.25)],.012)
    c.cz([X(.04+d,.10),X(.09+d,-.18),X(-.04+d,-.22)],.008);c.cz([X(-.12+d,-.40),X(d,-.36),X(.12+d,-.40)],.013);c.cz([X(-.06+d,-.47),X(.06+d,-.47)],.007)
    for s in(-1,1):c.nk(*X(.36*s+d*.4,-.24),.035*h,INK) # ben
    # tac / borke
    tc=[X(-.50,.50),X(-.58,.82),X(-.24,.74),X(0,1.22),X(.24,.74),X(.58,.82),X(.50,.50),X(0,.66)];c.dol(tc,A,smooth=False);c.cz(tc,.010,closed=True,smooth=False);c.nk(*X(0,.86),.08*h,SIR)
def oturan(c,A=KOB,B=TUR,f=1):# bagdas kurmus, elinde nar
    X=lambda u,v:(u*f,v)
    dal(c,[X(-.60,-.16),X(-.68,.10),X(-.56,.36),X(-.36,.50)],n=8,nar=True);dal(c,[X(.60,-.12),X(.70,.12),X(.58,.0+.34)],n=5)
    diz=[X(-.10,-.26),X(-.40,-.20),X(-.66,-.34),X(-.62,-.54),X(-.30,-.60),X(0,-.54),X(.30,-.60),X(.62,-.54),X(.66,-.34),X(.40,-.20),X(.10,-.26)];q=c.dol(diz,A);halka(c,q);c.cz(diz,.015,closed=True)
    gv=[X(-.13,.12),X(-.34,.05),X(-.40,-.12),X(-.27,-.34),X(0,-.40),X(.27,-.34),X(.38,-.12),X(.33,.05),X(.13,.12)];q=c.dol(gv,A);halka(c,q);c.cz(gv,.015,closed=True)
    # kollar
    k1=[X(-.32,.06),X(-.46,-.10),X(-.42,-.28),X(-.16,-.27),X(-.15,-.17),X(-.31,-.16),X(-.26,-.02)];q=c.dol(k1,A);halka(c,q,.1,.026);c.cz(k1,.013,closed=True)
    k2=[X(.27,.06),X(.44,-.06),X(.50,.10),X(.47,.26),X(.38,.24),X(.38,.09),X(.28,-.10)];q=c.dol(k2,A);halka(c,q,.1,.026);c.cz(k2,.013,closed=True)
    for p in([X(-.20,-.17),X(-.09,-.15),X(-.05,-.21),X(-.13,-.28),X(-.20,-.26)],[X(.37,.25),X(.38,.35),X(.46,.36),X(.48,.26)]):c.dol(p,np.array((240,234,218.)));c.cz(p,.008,closed=True)
    for t in((-.39,-.02,-.30,.03),(.33,.02,.41,-.02)):c.cz([X(t[0],t[1]),X((t[0]+t[2])/2,t[1]-.0+.012),X(t[2],t[3])],.024,B,uc=.9) # tiraz
    c.nk(*X(.43,.44),.075,B);c.cz([X(.43+.075*math.cos(a),.44+.075*math.sin(a)) for a in np.linspace(0,6.28,12,endpoint=False)],.010,closed=True);c.cz([X(.40,.55),X(.43,.51),X(.46,.56)],.012)
    c.cz([X(-.13,.12),X(0,-.02),X(.10,.12)],.020,B);c.cz([X(0,-.02),X(.03,-.22),X(0,-.38)],.012,SIR,uc=.8);kus=[X(-.27,-.33),X(0,-.40),X(.27,-.33)];c.cz(kus,.030,B,uc=.9);c.cz([X(-.22,-.42),X(-.10,-.52),X(.22,-.45),X(.45,-.52)],.012)
    bas(c,.0,.37,.225,f,A=A)
def tavuslar(c,A=KOB,B=TUR,f=1):# hayat agacinin iki yaninda tavus
    dal(c,[(0,-.74),(.012,-.3),(0,.30)],n=13,L=.12,w=.04,nar=True,k=.022)
    for i,a in enumerate(np.linspace(.35,math.pi-.35,7)):yaprak(c,0,.26,a,.34 if i%2 else .26,.055)
    c.nk(0,.29,.055,B)
    for s in(-1,1):
        X=lambda u,v:(s*u,v)
        ku=[X(.34,-.02),X(.48,-.06),X(.56,-.24),X(.57,-.46),X(.50,-.64),X(.44,-.58),X(.45,-.40),X(.38,-.22),X(.28,-.14)];c.dol(ku,A)
        for t in np.linspace(0,1,4):c.cz([X(.35+.10*t,-.10+.02*t),X(.44+.08*t,-.30),X(.44+.09*t,-.56)],.009,SIR,uc=.6);
        for i in range(4):c.nk(*X(.475+.022*i,-.30-.09*i),.026,B);c.nk(*X(.475+.022*i,-.30-.09*i),.010)
        gv=[X(.20,.22),X(.27,.27),X(.31,.20),X(.36,.06),X(.44,-.06),X(.38,-.20),X(.27,-.20),X(.19,-.08),X(.20,.08)];c.dol(gv,A);c.cz(gv,.012,closed=True)
        kn=[X(.28,.02),X(.38,.0),X(.45,-.14),X(.34,-.13)];c.dol(kn,B);c.cz(kn,.009,closed=True);[c.cz([X(.31+.03*i,.0-.015*i),X(.38+.02*i,-.10)],.006) for i in range(3)]
        c.dol([X(.21,.24),X(.12,.20),X(.20,.19)],INK,smooth=False);c.nk(*X(.245,.235),.016,SIR);c.nk(*X(.245,.235),.008);[c.cz([X(.25,.27),X(.24+.03*i,.36)],.007) or c.nk(*X(.24+.03*i,.37),.014) for i in(-1,0,1)]
        [c.cz([X(.29+.05*i,-.20),X(.27+.05*i,-.32),X(.22+.05*i,-.34)],.010) for i in(0,1)];dal(c,[X(.66,.30),X(.60,.10),X(.64,-.06)],n=4,L=.08,w=.026)
def kartal(c,A=KOB,B=TUR,f=1):# cift basli kartal
    for s in(-1,1):
        X=lambda u,v:(s*u,v)
        kn=[X(.12,.16),X(.34,.36),X(.52,.30),X(.60,.06),X(.56,-.22),X(.47,-.42),X(.36,-.26),X(.22,-.16),X(.13,-.10)];c.dol(kn,A);c.cz(kn,.015,closed=True);c.cz([X(.13,.10),X(.34,.18),X(.58,.06)],.030,SIR,uc=.7);c.cz([X(.13,.06),X(.34,.13),X(.58,.01)],.010)
        for i in range(6):t=i/5;c.cz([X(.19+.35*t,.06+.02*t),X(.21+.31*t,-.10),X(.22+.27*t,-.17-.19*t)],.010,SIR,uc=.6)
        by=[X(.02,.14),X(.05,.34),X(.13,.48),X(.23,.47),X(.25,.38),X(.17,.30),X(.13,.12)];c.dol(by,A);c.cz(by,.012,closed=True);c.dol([X(.22,.47),X(.36,.42),X(.31,.33),X(.24,.38)],B,smooth=False);c.cz([X(.22,.47),X(.35,.42),X(.31,.34)],.010);c.nk(*X(.185,.42),.024,SIR);c.nk(*X(.19,.42),.011);c.cz([X(.12,.48),X(.09,.57),X(.13,.60)],.016)
        c.cz([X(.08,-.30),X(.20,-.44),X(.28,-.40)],.022);[c.cz([X(.24,-.43),X(.30+.03*k,-.47+.06*k)],.011) for k in(-1,0,1)];dal(c,[X(.30,-.66),X(.42,-.60),X(.56,-.62)],n=3,L=.07,w=.025);dal(c,[X(.42,.60),X(.55,.48),X(.68,.42)],n=4,L=.08,w=.028)
    ky=[(-.07,-.28),(-.22,-.62),(-.12,-.70),(0,-.76),(.12,-.70),(.22,-.62),(.07,-.28)];c.dol(ky,A);c.cz(ky,.013,closed=True);[c.cz([(x*.3,-.36),(x,-.66)],.009,SIR) for x in(-.13,-.045,.045,.13)]
    g=[(0,.24),(.14,.08),(.15,-.14),(0,-.36),(-.15,-.14),(-.14,.08)];c.dol(g,B);c.cz(g,.016,closed=True);i=[(0,.14),(.09,.02),(.08,-.12),(0,-.24),(-.08,-.12),(-.09,.02)];c.dol(i,SIR);c.cz(i,.009,closed=True);c.cz([(-.05,.03),(.05,.01),(-.04,-.05),(.05,-.09),(0,-.17)],.012)
def balik(c,A=KOB,B=TUR,f=1):
    for (o,s,col) in((.17,1,A),(-.19,-1,B)):
        X=lambda u,v:(u*s*f,v+o);g=[X(-.56,.0),X(-.36,.12),X(-.05,.16),X(.28,.09),X(.42,.02),X(.60,.13),X(.54,0),X(.60,-.13),X(.42,-.03),X(.28,-.09),X(-.05,-.14),X(-.36,-.10)];q=c.dol(g,col);c.cz(g,.015,closed=True)
        c.cz([X(-.34,.12),X(-.27,0),X(-.34,-.10)],.018,SIR,uc=.8);c.cz([X(-.31,.12),X(-.24,0),X(-.31,-.10)],.009);c.nk(*X(-.43,.025),.030,SIR);c.nk(*X(-.43,.025),.013)
        for i in range(6):
            for j in(-1,0,1):x=-.16+.085*i;y=j*.062*(1-.09*i);c.cz([X(x-.02,y+.028),X(x+.022,y),X(x-.02,y-.028)],.008,SIR,uc=.7)
        for k in(-1,1):c.dol([X(-.08,.15*k),X(.02,.24*k),X(.14,.12*k)],INK);
        [c.cz([X(.46,0),X(.57,.09*k)],.007,SIR) for k in(-1,0,1)]
    dal(c,[(-.50,.46),(-.2,.52),(.1,.47),(.45,.52)],n=9);dal(c,[(-.46,-.52),(-.1,-.46),(.2,-.53),(.5,-.46)],n=9)
def kosan(c,A=KOB,B=TUR,f=1,tav=False):# kosan av hayvani
    X=lambda u,v:(u*f,v);dal(c,[X(-.62,-.10),X(-.56,.22),X(-.26,.46),X(.06,.42),X(.24,.56)],n=11,nar=True);dal(c,[X(-.52,-.56),X(-.1,-.62),X(.36,-.58),X(.60,-.44)],n=9);dal(c,[X(.62,.36),X(.66,.12),X(.60,-.06)],n=4,L=.08)
    for p in([(-.30,-.02),(-.46,-.16),(-.62,-.26),(-.60,-.33),(-.42,-.28),(-.20,-.16)],[(-.22,-.10),(-.32,-.28),(-.42,-.44),(-.34,-.46),(-.20,-.32),(-.08,-.16)],[(.16,-.08),(.36,-.18),(.52,-.34),(.58,-.28),(.42,-.10),(.26,.04)],[(.08,-.10),(.20,-.26),(.30,-.44),(.38,-.40),(.30,-.22),(.20,-.04)]):q=[X(*k) for k in p];c.dol(q,A);c.cz(q,.012,closed=True)
    g=[X(-.40,.02),X(-.32,.16),X(-.10,.13),X(.12,.12),X(.24,.22),X(.32,.32),X(.42,.34),X(.56,.24),X(.55,.17),X(.42,.16),X(.33,.04),X(.22,-.10),X(-.02,-.10),X(-.24,-.12),X(-.38,-.08)];q=c.dol(g,A);halka(c,q,.095,.020);c.cz(g,.015,closed=True);c.nk(*X(.43,.26),.024,SIR);c.nk(*X(.435,.26),.011);c.cz([X(.55,.19),X(.48,.195)],.008)
    for k in(0,1):e=[X(.33-.06*k,.31),X(.22-.10*k,.50),X(.17-.08*k,.54),X(.25-.07*k,.34)] if tav else [X(.35-.05*k,.32),X(.32-.06*k,.43),X(.40-.05*k,.36)];c.dol(e,B);c.cz(e,.010,closed=True)
    if tav:c.nk(*X(-.44,.10),.05,SIR);c.cz([X(-.40,.06),X(-.47,.15),X(-.40,.15)],.012)
    else:c.cz([X(-.38,.08),X(-.54,.10),X(-.58,.26),X(-.44,.32)],.040,A,uc=.7);c.nk(*X(-.43,.32),.04,B)
def siren(c,A=KOB,B=TUR,f=1):
    X=lambda u,v:(u*f,v);dal(c,[X(-.60,.0),X(-.62,.24),X(-.40,.44)],n=6);dal(c,[X(.58,-.50),X(.66,-.16),X(.60,.16),X(.44,.38)],n=9,nar=True)
    for i in range(6):t=i/5;p=[X(-.20,-.20),X(-.40-.10*t,-.10-.26*t),X(-.62+.12*t,-.02-.50*t),X(-.56+.14*t,-.10-.50*t),X(-.34,-.26-.14*t)];c.dol(p,B if i%2 else A);c.cz(p,.010,closed=True);c.nk(*X(-.55+.11*t,-.07-.49*t),.024,SIR);c.nk(*X(-.55+.11*t,-.07-.49*t),.010)
    g=[X(.04,.16),X(.24,.08),X(.32,-.10),X(.24,-.32),X(.02,-.42),X(-.18,-.34),X(-.24,-.16),X(-.10,.02)];q=c.dol(g,A);halka(c,q,.10,.022);c.cz(g,.015,closed=True)
    k=[X(.04,.10),X(-.14,.0),X(-.36,.16),X(-.46,.34),X(-.24,.30),X(-.02,.20)];c.dol(k,B);c.cz(k,.012,closed=True);[c.cz([X(-.02-.06*i,.12-.02*i),X(-.18-.07*i,.18+.03*i)],.009,SIR) for i in range(4)]
    [c.cz([X(.0+.12*i,-.40),X(.02+.12*i,-.56),X(.10+.12*i,-.60)],.016) for i in(0,1)];c.cz([X(-.02,.12),X(.12,.06),X(.24,.12)],.022,SIR,uc=.8);bas(c,.12*f,.36,.20,f,A=A)
def bitkisel(c,A=KOB,B=TUR,f=1):
    for i in range(8):
        a=i*math.pi/4;R=lambda u,v:(u*math.cos(a)-v*math.sin(a),u*math.sin(a)+v*math.cos(a));p=[R(.14,0),R(.30,.11),R(.50,.06),R(.64 if i%2==0 else .52,0),R(.50,-.06),R(.30,-.11)];c.dol(p,A if i%2 else B);c.cz(p,.012,closed=True);c.cz([R(.20,0),R(.46,0)],.012,SIR)
        yaprak(c,*R(.60,.12),a+1.0,.11,.03);yaprak(c,*R(.60,-.12),a-1.0,.11,.03)
    c.nk(0,0,.13,INK);c.nk(0,0,.085,SIR);[c.nk(.05*math.cos(t),.05*math.sin(t),.016) for t in np.arange(0,6.2,1.05)]
def geo(c,A=KOB,B=TUR,f=1):# altigen ag (Otto-Dorn arsivinde gorulen tip)
    s=.155
    for j in range(-5,6):
        for i in range(-5,6):
            x,y=(i+.5*(j%2))*s*1.732,j*s*1.5
            if max(abs(x)+abs(y)-.18*0,0)<1.02 and math.hypot(x,y)<.80:c.cz([(x+s*.98*math.cos(k*math.pi/3+.5236),y+s*.98*math.sin(k*math.pi/3+.5236)) for k in range(6)],.013,INK,True,False);c.nk(x,y,.036,A if (i+j)%3 else B)
MO=dict(oturan=oturan,tavuslar=tavuslar,kartal=kartal,balik=balik,kosan=kosan,siren=siren,bitkisel=bitkisel,geo=geo)
def luster(im,bg=SIR):# ayni cizim, perdah tonlarinda
    g=im.mean(2)/232.;g=np.clip(g,0,1)[...,None];return np.array((112,66,22.))*(1-g)+np.array((226,198,136.))*g
def bitir(c,seed,catlak=True):
    n=c.n;im=c.im*(1+.05*c.nz+.02*c.nz2)[...,None];im=im*np.array((1,1.0,1.0))
    if catlak: # ince sir catlagi: voronoi sinirlari
        r=np.random.default_rng(seed+9);k=70;pt=r.uniform(0,n,(k,2));sm=np.zeros((n,n),np.uint8);sub=cv2.Subdiv2D((0,0,n,n));[sub.insert((float(a),float(b))) for a,b in pt];fc,_=sub.getVoronoiFacetList([])
        for q in fc:cv2.polylines(sm,[(q*16).astype(np.int32)],True,255,max(1,n//900),cv2.LINE_AA,4)
        w=np.roll(sm,3,0)*0+sm;w=cv2.remap(w,(np.tile(np.arange(n),(n,1))+c.nz*n*.02).astype(np.float32),(np.tile(np.arange(n)[:,None],(1,n))+c.nz2*n*.02).astype(np.float32),cv2.INTER_LINEAR)/255.;im=im*(1-.20*w*(c.nz>-.15))[...,None]
    return np.clip(im,0,255)
def yildiz(m,n,seed,A=KOB,B=TUR,f=1,lus=False,tav=False):
    c=T(n,seed);MO[m](c,A,B,f,tav) if m=='kosan' else MO[m](c,A,B,f);g=c.mask([(x*.86,y*.86) for x,y in star()])[...,None];c.im=c.im*g+SIR*(1-g);cerceve(c,A);im=bitir(c,seed);return luster(im) if lus else im
def hac(n,seed,kind):
    bg,ln=dict(kob=(KOB,np.array((176,196,220.))),tur=(TUR,INK),lus=(np.array((52,30,20.)),np.array((190,140,70.))))[kind];c=T(n,seed,bg*1.0);c.im*=(1+.16*c.nz)[...,None]
    for q in range(4):
        a=q*math.pi/2;R=lambda p:[(x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a)) for x,y in p]
        for s in(-1,1):c.cz(R([(0,.10),(.15*s,.26),(.17*s,.42),(.03*s,.58),(0,.80)]),.024 if kind=='tur' else .017,ln);c.cz(R([(.12*s,.30),(.02*s,.36),(0,.48)]),.020 if kind=='tur' else .013,ln);c.cz(R([(.06*s,.12),(.24*s,.22),(.22*s,.10)]),.018,ln)
        c.dol(R([(0,.52),(.05,.62),(0,.74),(-.05,.62)]),ln)
    c.nk(0,0,.09,ln);c.nk(0,0,.045,bg);return bitir(c,seed)
def panel(out,liste,hk,seed=1,N=4,S=512):
    n=N*S;im=np.zeros((n,n,3));hg=np.zeros((n,n));r=np.random.default_rng(seed);pal=[(KOB,TUR),(TUR,KOB),(KOB,MOR),(KOB,TUR)]
    for i in range(N):
        for j in range(N):im[i*S:i*S+S,j*S:j*S+S]=hac(S,seed*50+i*N+j,hk[(i+j)%len(hk)])*r.uniform(.88,1.08)
    # yildiz donuk {8/2}: uclar eksenlerde; 45 derece ucgenler icin aynisi
    for i in range(N):
        for j in range(N):
            m=liste[(i*N+j)%len(liste)];A,B=pal[r.integers(4)];lus=hk[0]=='lus';s=yildiz(m,S*2,seed*100+i*N+j,A,B,1 if (i+j)%2 else -1,lus,(i*j)%2==0);s=cv2.resize(s,(S,S),interpolation=cv2.INTER_AREA)*r.uniform(.93,1.04)
            c=T(S*2,1);mk=cv2.resize(c.mask([(x*.985,y*.985) for x,y in star()]),(S,S),interpolation=cv2.INTER_AREA);g=np.zeros((S*2,S*2),np.uint8);cv2.polylines(g,[c.P([(x*.992,y*.992) for x,y in star()])],True,255,15,cv2.LINE_AA,4);g=cv2.resize(g,(S,S),interpolation=cv2.INTER_AREA)/255.
            ix=np.ix_(np.arange(i*S-S//2,i*S+S//2)%n,np.arange(j*S-S//2,j*S+S//2)%n);t=im[ix];t=t*(1-mk[...,None])+s*mk[...,None];im[ix]=t*(1-g[...,None])+np.array((176,170,156.))*g[...,None];hg[ix]=np.maximum(hg[ix],g)
    W(out+'_d',im[...,::-1],93);h=cv2.GaussianBlur((1-hg).astype(np.float32),(0,0),2.2)+.09*noise(n,5,seed+5);nrm(h.astype(np.float32),2.2,out+'_n');W(out+'_r',np.dstack([24+170*hg+14*noise(n,7,seed)]*3))
def kesmetas():# duzgun yonu kesme tas
    n=2048;r=np.random.default_rng(4);s=2.4;d=np.zeros((n,n,3));h=np.ones((n,n),np.float32);y=0;rows=[]
    hs=r.uniform(.30,.42,7);hs*=s/hs.sum();a=noise(n,8,31,.62);f=noise(n,9,33,.9)
    for k,q in enumerate(hs):
        y0,y1=int(y/s*n),int((y+q)/s*n);y+=q;L=r.uniform(.42,.86,4);L*=s/L.sum();x=r.uniform(0,s)
        for l in L:
            x0=int(x/s*n);x1=int((x+l)/s*n);x+=l;xs=np.arange(x0,x1)%n;c=np.array((212,200,176.))*r.uniform(.95,1.04)*np.array((1,r.uniform(.99,1.01),r.uniform(.965,1.015)));d[np.ix_(np.arange(y0,min(y1,n)),xs)]=c;h[np.ix_(np.arange(y0,min(y1,n)),xs)]=1+r.uniform(-.10,.10)
            h[y0:min(y0+5,n),xs]=.15;d[y0:min(y0+5,n),xs]*=.74;h[y0:y1,np.arange(x0,x0+5)%n]=.15;d[y0:y1,np.arange(x0,x0+5)%n]*=.74
    d=cv2.GaussianBlur(d,(0,0),.9)*(1+.10*a+.05*f)[...,None];W('kesme_d',d[...,::-1]);nrm((cv2.GaussianBlur(h,(0,0),1.6)*1.2+.30*a+.10*f).astype(np.float32),1.7,'kesme_n');W('kesme_r',np.dstack([205+30*a]*3))
def sivalar():
    from textures import plaster
    plaster('siva',(232,224,206),.045,11,1.1);plaster('dissiva',(208,188,154),.13,21,2.6)
if __name__=='__main__':
    import sys
    from concurrent.futures import ProcessPoolExecutor as X
    with X(4) as x:
        q=[x.submit(panel,'cini_sir',['oturan','tavuslar','kosan','kartal','balik','siren','bitkisel','oturan','kartal','kosan','oturan','geo','siren','balik','tavuslar','kosan'],['kob'],3),x.submit(panel,'cini_lus',['oturan','kosan','bitkisel','siren','kosan','oturan','geo','balik'],['lus'],8),x.submit(panel,'cini_kar',['bitkisel','geo','kosan','balik','geo','bitkisel','tavuslar'],['tur'],5),x.submit(kesmetas),x.submit(sivalar)]
        [k.result() for k in q]
