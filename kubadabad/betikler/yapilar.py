"""Kulliyenin diger yapilari. Koordinatlar vaziyet planindan (goruntu pikseli) okunur; yukseklik ve ortu TAHMINDIR."""
import shapely.geometry as sg
from shapely.ops import unary_union
from yerlesim import px
I=lambda u,v:tuple(float(q) for q in px(2*u,2*v))
# ad: (dis poligon, [ic duvarlar], [kapi (u,v)], yukseklik, ortulu mu)
Y={
'Bina12_bati':([(473,231),(499,214.5),(508.5,228),(483,245)],[],[(487,222.5),(494.5,237)],3.4,1),
'Bina12_dogu':([(509.5,228.5),(524.5,223),(534.5,254),(519.5,259.5)],[],[(511.5,235)],3.4,1),
'Bina10':([(386.5,262.5),(414.5,254),(421.5,284.5),(393.5,289)],[[(388.5,271),(417,263)]],[(404,257.2),(402,267)],3.6,1),
'UcMekanli':([(622.5,198),(634,197.5),(653.5,239.5),(644.5,247)],[[(631,215),(641,210)],[(637.5,229),(647.5,223)],[(642.5,241.5),(652.5,236)]],[(628.5,211),(634.5,223),(640.5,236)],3.4,1),
'Ickale_Portali':([(684.5,247.5),(696,246.5),(697.5,269.5),(686,271)],[[(686,262),(697,261.5)]],[(690,247),(691,270.3),(690,261.8)],4.4,1),
'Kosklu_Hamam':([(641.5,252.5),(673,247.5),(675.5,258),(681.5,258),(682,266.5),(645,273.5)],[[(649.5,251.5),(653.5,272)],[(650.5,260),(676,257.5)],[(662.5,249),(666,269.5)],[(670.5,248),(674,268)],[(656,250.5),(657.5,259.5)]],[(681.7,262),(651.8,264.5),(664.8,262.5),(672.8,262.5),(653,259.8),(659.5,259.2),(668,258.4)],3.6,1),
'BuyukDikdortgen':([(607,307.5),(655,300),(664.5,300.5),(671.5,324.5),(613.5,333.5)],[[(611,318.5),(658,311),(659.5,315.5),(613,322)]],[(660,300.3)],3.4,1),
'Batikosku':([(556,336.5),(566,336.5),(577,336),(577.3,325),(587.5,325),(589,365.5),(556,365.5)],[[(566,336.5),(566,345.5)],[(577,336),(577.3,365.5)],[(556,345.5),(588,344)],[(566,345.5),(566.5,365.5)],[(577,335.8),(588,335.5)],[(577,354.5),(588.5,354.5)],[(556,356),(566,356)]],[(568,336.4),(566,341),(577.1,340),(571.5,345),(566.3,350),(577.2,350),(577.2,330),(577.2,360),(561.5,356)],4.2,1),
'BK_Hamam':([(558.5,366.5),(572,366.5),(572,383),(559,384.5)],[[(566,367),(566,384)]],[(569,366.5),(566,371)],3.0,1),
'Bina15':([(812.5,392.5),(837,384.5),(845,408.5),(820,417.5)],[[(819,391),(823,414)],[(821,402.5),(843,397.5)]],[(815.5,402),(821,398),(822,408)],3.8,1),
'BatiAvlu':([(410.5,362),(469,358),(472.5,397.5),(414.5,402.5)],[],[(411.5,380)],2.6,0),
'BatiAvlu_Kanat':([(445,360.5),(469,358.8),(472.3,397.3),(448,399)],[[(457.5,365),(460.5,398)]],[(445.8,372),(452,398.7)],3.2,1),
'Bina14':([(490,338.5),(499.5,336.5),(502.5,348.5),(490.5,352.5)],[],[(496,350.5)],3.2,1),
'YolOdasi1':([(306,153.5),(314.5,140.5),(325.5,144.5),(319,160)],[],[(322.5,152)],3.0,1),
'YolOdasi2':([(457.5,190.5),(460.5,180.5),(473.5,183.5),(470,195)],[],[(464,192.5)],3.0,1),
}
# baglanti duvarlari: (nokta dizisi, yukseklik, kalinlik)
D=[([(410.5,388),(396,385.5)],2.6,.9),([(472.5,397.5),(518,375),(546,364.5),(556,365.5)],3.0,1.),([(589,365.5),(612.5,333.5)],3.0,1.),([(530,345),(533,368)],2.4,.8),([(664.5,300),(680.5,268.5)],3.0,1.),
 ([(686,271),(686.5,293),(741,342),(780,399),(796,429),(821,420)],3.0,1.1),([(780,399),(812,392)],2.6,.9),([(653.5,240),(682,243.5),(685,257)],3.0,1.),([(466.5,326),(476,358.5),(516.5,345),(514,339)],2.4,.8),([(481,330),(490,352)],2.4,.8),([(458,104.5),(476,90)],2.2,.9)]
def poli(n):return sg.Polygon([I(*q) for q in Y[n][0]])
def kur(H):
    import math,numpy as np
    from core import mesh,emit,MAT,Manifold,CrossSection,col,bpy
    from mathutils import Matrix
    C='TaliYapilar';out=[]
    def cs(g):
        L=[g] if g.geom_type=='Polygon' else list(g.geoms);r=[]
        for p in L:
            r.append(list(sg.polygon.orient(p).exterior.coords)[:-1])
            r+=[list(q.coords)[:-1] for q in sg.polygon.orient(p).interiors]
        return CrossSection(r)
    ex=lambda g,a,b:Manifold.extrude(cs(g),b-a).translate((0,0,a))
    for n,(o,icd,kap,h,ort) in Y.items():
        P=poli(n);c=P.centroid;z=zemin(H,P);hat=unary_union([P.exterior.buffer(.42,cap_style=2,join_style=2)]+[sg.LineString([I(*q) for q in l]).buffer(.36,cap_style=2,join_style=2) for l in icd]);e=bpy.data.objects.new(n,None);col(C).objects.link(e)
        S=ex(hat,z-2.6,z+h);seg=[[I(*a),I(*b)] for a,b in zip(o,o[1:]+o[:1])]+[[I(*a),I(*b)] for l in icd for a,b in zip(l,l[1:])]
        def dik(p,w,z0,hh):
            q=sg.Point(p);s=min(seg,key=lambda t:sg.LineString(t).distance(q));a=math.atan2(s[1][1]-s[0][1],s[1][0]-s[0][0]);k=sg.LineString(s);pp=k.interpolate(k.project(q));return Manifold.cube((w,2.0,hh),True).translate((0,0,hh/2)).rotate((0,0,math.degrees(a))).translate((pp.x,pp.y,z0))
        for k in kap:S=S-dik(I(*k),1.15,z,2.05)
        if ort: # mazgal tipi dar isiklik (tahmin)
            for a,b in seg[:len(o)]:
                L=math.dist(a,b);m=int(L/5.5)
                for i in range(m):
                    t=(i+.5)/m;p=(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
                    if min([math.dist(p,I(*k)) for k in kap]+[9])>1.6:S=S-dik(p,.34,z+h-1.25,.65)
        emit(n+'_Duvar',S,['moloz' if not ort else 'dissiva','tepe'],C,lambda p,nn:1 if nn[2]>.9 else 0)
        if ort:
            emit(n+'_Zemin',ex(P,z-.3,z),'taszemin',C);emit(n+'_DamAlt',ex(P.buffer(.54,join_style=2),z+h,z+h+.12),'ahsap',C);emit(n+'_Dam',ex(P.buffer(.44,join_style=2),z+h+.12,z+h+.34),'dam',C);emit(n+'_Sokl',ex(P.buffer(.5,join_style=2).difference(P.buffer(.41,join_style=2)),z-2.6,z+.55)-Manifold.batch_boolean([dik(I(*k),1.15,z,2.05) for k in kap]+[Manifold.cube((.01,.01,.01))],__import__('manifold3d').OpType.Add),'moloz',C)
        out.append(P)
    return out
def zemin(H,P):
    import numpy as np;q=np.array(P.exterior.coords);return float(np.mean(H(q[:,0],q[:,1])))
