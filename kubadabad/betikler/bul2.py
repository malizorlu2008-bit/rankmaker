import bpy
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='work/final.blend')
for o in bpy.data.objects:
    if o.type in('MESH','LIGHT') and o.matrix_world.translation.length<1.5 and o.type=='LIGHT':print(o.name)
import collections
c=collections.Counter()
for o in bpy.data.objects:
    if o.type!='MESH':continue
    if o.parent is None and any(k.name=='BuyukSaray' for k in o.users_collection):c[o.name.split('.')[0]]+=1
print(c)
dg=bpy.context.evaluated_depsgraph_get();s=bpy.context.scene
for n in('BS_Tam','BS_Hamam','BS_Cati'):
    for o in bpy.data.collections[n].objects:o.hide_set(True)
for gx in(20.0,20.4,20.8,21.2,21.6,22,22.4):
    for gy in(8.5,10.5):
        h=s.ray_cast(dg,Vector((gx,-gy,7.2)),Vector((0,0,-1)));print(gx,gy,h[0] and (round(h[1].z,2),h[4].name,[k.name for k in h[4].users_collection]))
