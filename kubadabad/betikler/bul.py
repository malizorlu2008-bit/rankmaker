import bpy,sys
bpy.ops.wm.open_mainfile(filepath='work/final.blend')
from mathutils import Vector
hid={'Cevre','Su','Uzak','Agaclar','Cimen','Sazlik','UzakAgac','KucukSaray','Kayikhane','Kayiklar','Surlar','TaliYapilar','BS_Tam','BS_Hamam','BS_Cati','DetayHafif','Bitki_Kaynak'}
for o in bpy.data.objects:
    if any(c.name in hid for c in o.users_collection):continue
    if o.type not in('MESH',):continue
    b=[o.matrix_world@Vector(v) for v in o.bound_box];x=[min(p[i] for p in b) for i in range(3)];y=[max(p[i] for p in b) for i in range(3)]
    if y[0]<.3 or x[1]>.3:print(o.name,[c.name for c in o.users_collection],[round(v,1) for v in x+y])
