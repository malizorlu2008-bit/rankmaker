"""Kesit/plan altligi: modeli duzlemden ayirip arkasini ortografik goruntuler (vektor kesit bunun ustune biner)."""
import sys,os,math;sys.path.insert(0,'work')
import bpy,bmesh,numpy as np
from mathutils import Vector,Matrix
from kes import KE,MIM
bpy.ops.wm.open_mainfile(filepath='work/final.blend')
from_=sys.argv[1].split(',');DP=float(sys.argv[2])
s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=int(sys.argv[3]);c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.diffuse_bounces=3;c.max_bounces=5;s.render.threads_mode='FIXED';s.render.threads=2;s.render.film_transparent=True
s.view_settings.view_transform='Standard';s.view_settings.look='None'
org={o.name:o.data for o in bpy.data.objects if o.type=='MESH'}
for k in from_:
    P0,N,U,V,u0,u1,v0,v1,C=KE[k];P0,N,U,V=(Vector(q) for q in(P0,N,U,V));plan=V[2]!=1
    izin=set(MIM if k!='ks_plan' else ('KucukSaray',))
    if k=='bs_plan':izin={'BuyukSaray','BS_Tam','BS_Hamam','BS_Teras','Surlar'}
    for cl in bpy.data.collections:cl.hide_render=False
    for o in bpy.data.objects:
        if o.type=='LIGHT':o.hide_render=True;continue
        if o.type!='MESH':continue
        cs=[q.name for q in o.users_collection];o.data=org[o.name];o.hide_render=not any(q in izin for q in cs)
        if o.hide_render:continue
        d=[(o.matrix_world@Vector(b)-P0).dot(N) for b in o.bound_box]
        if min(d)>0:o.hide_render=True;continue
        if max(d)<=0:continue
        me=o.data.copy();bm=bmesh.new();bm.from_mesh(me);i=o.matrix_world.inverted();bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=i@P0,plane_no=(i.to_3x3()@N).normalized(),clear_outer=True);bm.to_mesh(me);bm.free();o.data=me
    wd=bpy.data.worlds.new('W');s.world=wd;wd.use_nodes=True;bg=wd.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.93,.97,1.0,1);bg.inputs[1].default_value=.75
    L=bpy.data.lights.new('G','SUN');L.energy=2.1;L.angle=.05;L.color=(1,.96,.9);g=bpy.data.objects.new('G',L);s.collection.objects.link(g)
    d=(N*1.0+V*.75-U*.75).normalized() if not plan else (N*1.0-U*.55+V*.55).normalized();g.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    W,H=u1-u0,v1-v0;cam=bpy.data.cameras.new('K');co=bpy.data.objects.new('K',cam);s.collection.objects.link(co);s.camera=co;cam.type='ORTHO';cam.ortho_scale=max(W,H);cam.clip_end=600
    M=Matrix((U,V,N)).transposed().to_4x4();M.translation=P0+U*(u0+u1)/2+V*(v0+v1)/2+N*60;co.matrix_world=M
    s.render.resolution_x=int(W*DP);s.render.resolution_y=int(H*DP);s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.filepath=os.path.abspath(f'r/al_{k}.png')
    bpy.ops.render.render(write_still=True);bpy.data.objects.remove(g);bpy.data.objects.remove(co)
