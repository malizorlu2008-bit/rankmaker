import cmath
from yerlesim import KSk,KSt
import math
SUN=(1,.82,.60);D=(1,.93,.82);G=(1,.74,.46)
def ks(x,y,z):w=KSk*(x-1j*y)+KSt;return (w.real,w.imag,z+6.7)
def kh(x,y,z):w=cmath.exp(-32.6j*math.pi/180)*(x-1j*y)+complex(-90.2,-142.6);return (w.real,w.imag,z)
b=lambda x,y,z:(x,-y,z+7.6)
HR3=168
DISI=('Cevre','Su','Uzak','Agaclar','Cimen','Sazlik','UzakAgac','KucukSaray','Kayikhane','Kayiklar','Surlar','TaliYapilar')
def zemin(bpy):
    me=bpy.data.meshes.new('fon');me.from_pydata([(-900,-900,-.6),(900,-900,-.6),(900,900,-.6),(-900,900,-.6)],[],[(0,1,2,3)]);m=bpy.data.materials.new('fon');m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'];q.inputs['Base Color'].default_value=(.040,.135,.135,1);q.inputs['Roughness'].default_value=.8;me.materials.append(m);o=bpy.data.objects.new('fon',me);bpy.context.scene.collection.objects.link(o)
def gun(**k):d=dict(p=(-52,-196,9),t=(-34,-112,9.5),lens=27);d.update(k);return d
V={
'plan':dict(p=(-55,-73,500),t=(-55,-73,0),roll=180,ortho=340,hdri='kloofendal_43d_clear',hs=.8,sun=(-130,45,3.6,D),lamp=0,ev=.1),
'hava':dict(p=(-46,-262,72),t=(-34,-92,30),lens=25,hdri='qwantani_late_afternoon',hs=.7,sun=(-165,22,4.2,G),lamp=1,ev=-.1),
'hava2':dict(p=(128,-120,40),t=(20,-32,4),lens=30,hdri='kloofendal_48d_partly_cloudy',hs=.8,sun=(-60,28,3.6,G),lamp=0,ev=-.2),
'kesit':dict(p=(-30,-78,78),t=(36,-20.5,0),lens=44,cut=1,bg=(.62,.80,.86),hs=.55,sun=(200,46,3.8,D),lamp=.3,ev=0,hide=DISI,pre=zemin),
'ust':dict(p=(37.5,-22.7,200),t=(37.5,-22.7,0),roll=0,ortho=84,ar=1.6857,cut=1,bg=(.62,.80,.86),hs=.55,sun=(125,52,3.2,D),lamp=.3,ev=-.25,hide=DISI,pre=zemin),
'taht':dict(p=b(31.0,12.1,1.65),t=b(44,11.78,2.25),lens=23,hdri='kloofendal_43d_clear',hs=4,sun=(-112,36,14,SUN),lamp=.55,b=10,ev=1.45),
'avlu':dict(p=b(9.0,21.5,2.1),t=b(21,9.0,2.8),lens=22,hdri='kloofendal_48d_partly_cloudy',hs=.9,sun=(-150,38,3.2,D),lamp=0,ev=-.2),
'rodasi':dict(p=b(46.75,19.4,1.45),t=b(43.95,17.68,1.12),lens=27,hdri='kloofendal_43d_clear',hs=2,lamp=.3,b=8,ev=.85,extra=[(b(47.4,22.2,2.5),b(43.9,17.7,1.2),60,(1,.88,.72),.22),(b(47.2,17.2,3.4),b(44,17.7,1),5,(.8,.9,1),1.2)]),
'hamam':dict(p=b(12.35,37.75,1.9),t=b(15.2,34.8,1.45),lens=17,hdri='kloofendal_43d_clear',hs=3,sun=(-120,50,22,SUN),lamp=.9,b=10,ev=1.75),
'kdis':dict(p=ks(31,38,5.6),t=ks(11.5,12,2.4),lens=28,hdri='kloofendal_48d_partly_cloudy',hs=.9,sun=(-150,30,3.6,D),lamp=0,ev=-.2),
'kic':dict(p=ks(11.6,8.0,1.65),t=ks(11.0,22,1.7),lens=20,hdri='kloofendal_43d_clear',hs=1.6,sun=(-95,20,4,SUN),lamp=1,b=9,ev=.6),
'gecit':dict(p=ks(1.2,17.6,6.6),t=kh(24,16,-.5),lens=26,hdri='kloofendal_48d_partly_cloudy',hs=.9,sun=(-150,34,3.6,D),lamp=0),
'kayikhane':dict(p=(-34,-178,1.9),t=(-69,-160,3.7),lens=27,hdri='belfast_sunset',hs=.75,tint=((.72,.70,.98),(1.7,.88,.52),.42),sun=(-66,10,6.5,(1,.58,.30)),lamp=3,ev=.05),
'kayikic':dict(p=kh(4.5,3.4,2.2),t=kh(25,7.2,1.7),lens=20,hdri='qwantani_late_afternoon',hs=1.2,lamp=1.6,b=8,ev=.7),
'teras':dict(p=b(26.2,40.6,1.7),t=b(52,37.2,2.15),lens=22,hdri='qwantani_dusk_2',hs=.22,lamp=22,ev=.35),
'gun1':gun(hdri='qwantani_dusk_1',hs=.6,tint=((.85,.88,1.05),(1.55,.95,.78),.35),sun=(-62,9,4.2,(1,.60,.42)),lamp=2),
'gun2':gun(hdri='kloofendal_48d_partly_cloudy',hs=.9,sun=(-150,52,3.6,D),lamp=0,ev=-.2),
'gun3':gun(hdri='belfast_sunset',hs=.75,hr=100,tint=((.62,.60,.95),(1.9,.82,.36),.42),sun=(178,14,6.5,(1,.47,.17)),lamp=5,ev=0),
'gun4':gun(hdri='qwantani_night',hs=.10,tint=((.30,.52,1.25),(.55,.85,1.5),.5),sun=(-150,38,.16,(.50,.66,1)),lamp=5,ev=1.5),
}
from yerlesim import px as _px
I=lambda u,v,z:(*_px(2*u,2*v),z)
for _k in V:
    if _k not in('plan','ust'):V[_k]['ar']=2
V.update({
'harem':dict(p=b(39.4,18.5,1.65),t=b(39.4,31,2.5),lens=20,ar=2,hdri='kloofendal_43d_clear',hs=2.5,sun=(-80,24,9,SUN),lamp=1,b=9,ev=1.1),
'sekili':dict(p=I(371,157,7.6),t=I(323,138.5,7.0),lens=24,ar=2,hdri='kloofendal_48d_partly_cloudy',hs=.9,sun=(-120,42,3.4,D),lamp=0,ev=-.1),
'revak':dict(p=ks(-3,25.5,1.7),t=ks(14,14,2.8),lens=20,ar=2,hdri='kloofendal_48d_partly_cloudy',hs=.9,sun=(-110,34,3.4,D),lamp=0,ev=-.1),
'ickale':dict(p=(-300,-60,46),t=(-120,-50,4),lens=30,ar=2,hdri='kloofendal_48d_partly_cloudy',hs=.8,sun=(-120,34,3.4,D),lamp=0,ev=-.2),
})
V['_h1']=dict(p=(30,-62,26),t=(13,-37,8),lens=30,ar=1.6,hdri='kloofendal_48d_partly_cloudy',hs=.9,sun=(-80,40,3.4,D),lamp=0)
V['_h2']=dict(p=b(33,14,1.6),t=b(39.5,17,4.6),lens=24,ar=1.6,hdri='kloofendal_48d_partly_cloudy',hs=1.5,lamp=1,ev=.5)

for _k in('taht','harem','rodasi','hamam','kic','kayikic'):V[_k]['wb']=4700
V['taht'].update(lamp=.35,ev=1.55);V['kic'].update(lamp=.4,ev=.9);V['harem'].update(lamp=.4,ev=1.3);V['hamam'].update(lamp=.6,ev=1.7,p=b(12.4,37.9,1.75),t=b(15.4,34.6,1.65))
V['revak'].update(p=ks(35,25.2,1.75),t=ks(8,26.6,2.0),lens=21,sun=(-60,40,3.4,D))

V['revak'].update(p=I(266,81.0,3.5),t=I(330,62.4,4.6),lens=20,sun=(-60,40,3.4,D))
V['kapak']=dict(V['gun3'],p=(-60,-206,7),t=(-44,-112,13.5),lens=26)
V['kportal']=dict(p=ks(-13,1.0,1.7),t=ks(6,5.2,3.0),lens=24,ar=2,hdri='kloofendal_48d_partly_cloudy',hs=.9,sun=(165,38,3.4,D),lamp=0,ev=-.1)
V['_harabe']=dict(p=(6,-215,3),t=(-42,-128,11),lens=62,ar=2,hdri='kloofendal_48d_partly_cloudy',hs=.9,sun=(-150,38,3.4,D),lamp=0)
V['_golet']=dict(p=(-250,-230,62),t=(-235,-60,0),lens=24,ar=2,hdri='kloofendal_48d_partly_cloudy',hs=.9,sun=(-130,38,3.4,D),lamp=0)

V['sekili'].update(p=I(371,157,9.7),t=I(323,138.5,9.3))
V['_golet'].update(p=(-205,-262,38),t=(-262,-180,0),lens=22)
