import re
p='work/buyuk.py';s=open('work/eski/buyuk.py').read()
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,(a[:70]);s=s.replace(a,b) if n==0 else s.replace(a,b,n)
r("('salon',27.8,8.5,40.5,17.0,7.0,","('salon',27.8,8.5,40.5,17.0,5.95,");
r("('sofa',36.4,17.9,42.4,31.9,4.1,0,'taszemin','siva',None),","('sofa',36.4,17.9,42.4,24.9,4.1,0,'taszemin','siva',None),('harem_eyvani',36.4,24.9,42.4,31.9,9,0,'tuglazemin','siva',None),")
r("('cinili_oda',30.9","('cinili_oda',30.9")
s=re.sub(r"PEN\+=\[\(x-\.45.*\n","PEN+=[(x-.45,7.2,x+.45,8.5,4.85,.3,'y',.7,'v') for x in(30.2,33.0,35.8,38.4)]+[(x-.45,17.0,x+.45,18.0,4.85,.3,'y',.7,'v') for x in(30.2,33.0,35.8,38.4)]\n",s)
r("S=S+B(26.6,7.3,49.7,18.0,-.6,7.6)                    #","S=S+B(26.6,7.3,40.6,18.0,-.6,6.3)+B(39.6,7.3,49.7,16.05,-.6,7.7)+B(35.3,23.9,43.7,33.4,-.6,6.9) #")
r("if n not in('salon',)]","if n not in('salon','harem_eyvani')]");r("R+=[B(27.8,8.5,40.6,17.0,-.13,7.0)]","R+=[B(27.8,8.5,40.6,17.0,-.13,5.95),opening(36.4,24.8,42.4,31.9,-.13,2.45,'y',.62,e=0)]")
r("S=S+B(19.9,6.9,21.5,11.6,-.6,6.3)+B(21.5,6.9,22.6,11.6,4.3,6.3)","S=S+B(19.9,6.9,21.5,11.6,-.6,5.7)+B(21.5,6.9,22.6,11.6,4.3,5.7)")
r("return 3\n        if 19.8<p[0]<21.45 and 6.8<-p[1]<11.7:return 5","return 1\n        if 19.8<p[0]<21.45 and 6.8<-p[1]<11.7:return 4")
r("emit('BS_Sokl',socle,'kesme',K,**P)","emit('BS_Sokl',socle,'moloz',K,**P)")
r("box('Avlu_SekiUst',7.6,1.4,9.78,20.05,.45,.53,'kesme',K,**P)","box('Avlu_SekiUst',7.6,1.4,9.78,20.05,.45,.53,'taszemin',K,**P)")
r("sebeke(P);cati(P);kapilar(P);esya(P);","sebeke(P);cati(P);kapilar(P);ic(P);")
r("box('Esik',d[0],d[1],d[2],d[3],d[4]-.13,d[4]-.002,'mermer'","box('Esik',d[0],d[1],d[2],d[3],d[4]-.13,d[4]-.002,'taszemin'")
r("Zt-.03,Zt+.02,'mermer',K","Zt-.03,Zt+.02,'taszemin',K")
r("border(K,(40.5,15.0),(40.5,16.1),nn,z,h,m,P,[])","border(K,(40.5,15.0),(40.5,16.1),nn,z,h,'cini_lus',P,[])")
r("            if not k:\n                for s in(-1,1): # sove","            if 0:\n                for s in(-1,1): # sove")
r("emit('BS_Parmaklik',union(dem),'demir'","emit('BS_Parmaklik',union(dem),'ahsap'");r("emit('BS_Sove',union(ler),'mermer','BS_Tam',**P)","")
# cati
a=s.index("def cati(P):");b=s.index("    # ic tavanlar: kirisler + tahta")
s=s[:a]+'''def cati(P):
    """duz toprak damlar; eyvan kutleleri Akok 1968 kesit gorunusundeki gibi yuksek ve duz bitisli"""
    C='BS_Cati';o=.16
    def dam(n,L,z,cut=()):
        m=union([B(a-o,b-o,c+o,d+o,z,z+.13) for a,b,c,d in L]);u=union([B(a-.06,b-.06,c+.06,d+.06,z+.13,z+.34) for a,b,c,d in L])
        for q in cut:m=m-B(*q,z-1,z+2);u=u-B(*q,z-1,z+2)
        emit('Dam_Alt_'+n,m,'ahsap',C,**P);emit('Dam_'+n,u,'dam',C,**P)
    dam('ana',[(21.45,0,49.7,33.4)],4.4,[(26.6,7.3,40.6,18.0),(39.6,7.3,49.7,16.05),(35.3,23.9,43.7,33.6),(19,6.9,22.6,11.6)])
    dam('kuzey',[(49.9,0,59.2,6.2)],3.9);dam('hucre',[(0,0,7.6,33.4)],3.6);dam('avluoda',[(9.1,24.0,20.35,33.4)],3.6)
    dam('salon',[(26.6,7.3,39.45,18.0)],6.3);dam('eyvan',[(39.6,7.3,49.7,16.05)],7.7);dam('harem',[(35.3,23.9,43.7,33.4)],6.9);dam('portal',[(19.9,6.9,22.6,11.6)],5.7)
'''+s[b:]
r("    ic=[]\n    for n,x0,y0,x1,y1,t,z,*_ in ODA:\n        if n in('avlu',):continue","    ic=[]\n    for n,x0,y0,x1,y1,t,z,*_ in ODA:\n        if n in('avlu','harem_eyvani'):continue")
r("t-.05,t+(.62 if big else .32),'ahsap'","t-.05,t+(.36 if big else .31),'ahsap'")
a=s.index("            if big:\n                for i in range(k):");b=s.index("        else:\n            k=int(h/s);ic+=");s=s[:a]+s[b:]
# tackapi: sade kesme tas, iki kademeli cerceve
a=s.index("def tackapi(P):");b=s.index("def vazo(");
s=s[:a]+'''def tackapi(P):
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
'''+s[b:]
a=s.index("def esya(P):");b=s.index("def dolap(P):");s=s[:a]+s[b:]
a=s.index("    zz=[.13+0.02");b=s.index("def hamam(P):");s=s[:a]+s[b:]
# hamam
r("(14.2,40.05,1.2,2.93),(18.2,40.05,1.2,2.93),(18.6,35.75,1.45,2.93),(10.35,36,1.0,2.93),(10.35,39.4,1.0,2.93))","(14.2,40.05,1.2,2.93),(18.2,40.05,1.2,2.93))")
r("for ring,n in((0,1),(.42,6),(.74,10)):","for ring,n in((0,1),(.55,6)):")
r("M=['tugla','mermer','tepe','siva']","M=['tugla','siva','tepe','siva']")
r("box('Hamam_Zemin',5.3,33.4,21.9,41.8,zf-.12,zf+.004,'mermer'","box('Hamam_Zemin',5.3,33.4,21.9,41.8,zf-.12,zf+.004,'taszemin'")
a=s.index("        V,F=lathe([(0,0),(.03,0),(.035,.05)");b=s.index("    box('Sedir_Tas',5.6,38.4");s=s[:a]+'''    emit('Su_Haznesi',B(17.1,33.5,20.1,35.6,zf,zf+.95)-B(17.35,33.7,19.85,35.35,zf+.1,2),'siva',K,**P);box('Havuz_Su',17.3,33.65,19.9,35.4,zf+.5,zf+.7,'havuzsu',K,**P)
'''+s[b:]
r("box('Sedir_Tas',5.6,38.4,6.4,41.3,zf,zf+.45,'mermer',K,**P);box('Sedir_Tas',9.3,33.8,11.4,34.5,zf,zf+.45,'mermer',K,**P)","box('Sedir_Tas',5.6,38.4,6.5,41.3,zf,zf+.45,'taszemin',K,**P)")
r("kandil(14.2,35.95,2.35,3.9,P,e=26);kandil(18.2,40.05,2.2,3.5,P,e=16)","isik(14.2,35.95,2.6,40,P=P);isik(18.2,40.05,2.5,26,P=P);isik(10.3,37,2.5,22,P=P);isik(7,37,2.5,22,P=P)")
r("dome.append((o-union(ey)).translate((cx,-cy,z)))","dome.append((o-union(ey)).translate((cx,-cy,z)))")
a=s.index("    # tas banklar ve kandiller");s=s[:a]
open(p,'w').write(s)
