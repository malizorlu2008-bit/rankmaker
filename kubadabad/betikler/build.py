import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from core import *
bpy.ops.wm.read_factory_settings(use_empty=True);materials();mat('yelken',col=(232,220,196),rough=.9)
for c in('BuyukSaray','BS_Tam','BS_Kesit','BS_Cati','BS_Hamam','BS_Teras','Detay','DetayHafif','KucukSaray','Kayikhane','Kayiklar','Surlar','TaliYapilar','Cevre','Su','Uzak','Agaclar','Bitki_Kaynak','UzakAgac','Cimen','Sazlik','Isiklar'):col(c)
import buyuk,kucuk,kayik,arazi
def E(n,c,M):e=bpy.data.objects.new(n,None);col(c).objects.link(e);e.matrix_world=M;return e
import cmath
buyuk.build(E('BUYUK_SARAY','BuyukSaray',Matrix.Translation((0,0,arazi.GSZ))))
kucuk.build(E('KUCUK_SARAY','KucukSaray',Matrix.Translation((arazi.KSt.real,arazi.KSt.imag,arazi.KSZ))@Matrix.Rotation(cmath.phase(arazi.KSk),4,'Z')))
kayik.build(E('KAYIKHANE','Kayikhane',Matrix.Translation((*arazi.KHo,0))@Matrix.Rotation(arazi.KHa,4,'Z')))
arazi.build();bpy.context.view_layer.update()
print('nesne',len(bpy.data.objects),'ucgen',sum(len(m.loop_triangles) if m.loop_triangles else len(m.polygons) for m in bpy.data.meshes));bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/work/saray.blend')
print('KS',arazi.ks(0,0),arazi.ks(22,24),'KH',arazi.kh(25,0),arazi.kh(25,25),arazi.kh(0,12))
