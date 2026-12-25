import bpy,numpy as np
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='work/final.blend')
for n in('BS_Tam','BS_Hamam','BS_Cati'):
    for c in bpy.data.collections[n].objects:c.hide_viewport=True
for o in bpy.data.objects:
    if 'BS_Kesit' in [k.name for k in o.users_collection]:o.hide_viewport=False
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();s=bpy.context.scene;L=None
for gx in np.arange(18.8,21.6,.04):
    h=s.ray_cast(dg,Vector((gx,-9.3,8)),Vector((0,0,-1)));k=h[0] and (round(h[1].z,3),h[4].name,round(h[2].z,1))
    if k!=L:print(round(gx,2),k);L=k
