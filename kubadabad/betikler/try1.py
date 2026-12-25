import sys;sys.path.insert(0,sys.path[0])
from core import *;import buyuk
bpy.ops.wm.read_factory_settings(use_empty=True);materials()
for c in('BuyukSaray',):col(c)
for c in('BS_Tam','BS_Kesit','BS_Cati','BS_Hamam','BS_Teras','Detay','DetayHafif','Isiklar'):col(c)
e=bpy.data.objects.new('BS',None);col('BuyukSaray').objects.link(e);buyuk.build(e)
print('nesne',len(bpy.data.objects),'ucgen',sum(len(m.polygons) for m in bpy.data.meshes));bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/work/t1.blend')
