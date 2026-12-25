"""Oyuna hazir GLB: gercek geometri + doku; carpisma ve baslangic noktalari ekli."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,json,math
from mathutils import Matrix,Vector
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));bpy.ops.wm.open_mainfile(filepath=R+'/work/final.blend')
for n in('BS_Kesit','Detay','UzakAgac','Cimen','Sazlik','Bitki_Kaynak'):
    c=bpy.data.collections.get(n)
    for o in list(c.objects):bpy.data.objects.remove(o)
    bpy.data.collections.remove(c)
for n in('Gol',):# basit su
    o=bpy.data.objects[n];m=bpy.data.materials.new('su_glb');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.015,.075,.085,1);b.inputs['Roughness'].default_value=.06;b.inputs['Alpha'].default_value=.86;o.data.materials[0]=m
for i in range(5):
    m=bpy.data.materials[f'cam{i}'];nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Alpha'].default_value=.65;b.inputs['Emission Color'].default_value=b.inputs['Base Color'].default_value;b.inputs['Emission Strength'].default_value=.6;nt.links.new(b.outputs[0],nt.nodes['Material Output'].inputs[0])
for im in bpy.data.images:
    if im.size[0]>1024 and im.type!='RENDER_RESULT':
        k=1024/im.size[0];im.scale(1024,int(im.size[1]*k))
# agaclar: gercek zamanli icin sadelesmis kopya (yapraklarin ucte biri, buyutulmus)
import numpy as np
sc=bpy.context.scene
for me in {o.data for o in bpy.data.collections['Agaclar'].objects}:
    if len(me.polygons)<3000:continue
    n=len(me.polygons);mi=np.empty(n,np.int32);me.polygons.foreach_get('material_index',mi);lf=[i for i,m in enumerate(me.materials) if m.name!='govde']
    F=[tuple(p.vertices) for p in me.polygons];V=[v.co.copy() for v in me.vertices];K=[];Mi=[];r=np.random.default_rng(1);keep=r.random(n)<.075
    for i,f in enumerate(F):
        if mi[i] in lf and len(f)==4:
            if not keep[i]:continue
            c=sum((V[k] for k in f),Vector())/4
            if (V[f[0]]-c).length<.4:
                for k in f:V[k]=c+(V[k]-c)*2.9
        K.append(f);Mi.append(mi[i])
    us=sorted({k for f in K for k in f});mp={k:i for i,k in enumerate(us)};nm=bpy.data.meshes.new(me.name+'_lod');nm.from_pydata([V[k] for k in us],[],[[mp[k] for k in f] for f in K])
    for m in me.materials:nm.materials.append(m)
    nm.polygons.foreach_set('material_index',np.array(Mi,np.int32));nm.update()
    for o in list(bpy.data.collections['Agaclar'].objects):
        if o.data==me:o.data=nm
# dag rengi: dugum zinciri GLB'ye gecmez, kose rengi dogrudan baglanir
nt=bpy.data.materials['dag'].node_tree;p=nt.nodes['Principled BSDF'];a=[n for n in nt.nodes if n.type=='VERTEX_COLOR'][0]
for l in list(p.inputs['Normal'].links):nt.links.remove(l)
nt.links.new(a.outputs[0],p.inputs['Base Color'])
# uzak daglar: gercek zaman icin seyrelt
for o in [o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Daglar')]:
    o.data=o.data.copy();m=o.modifiers.new('S','DECIMATE');m.ratio=.06;dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();o.data=me;print('dag',len(me.vertices))
for me in bpy.data.meshes:me.validate()
# isiklar: gercek zamanda makul siddet
for o in bpy.data.objects:
    if o.type=='LIGHT':o.data.energy*=.6;o.data.use_shadow=False
# baslangic noktalari
import views,arazi
YZ=float(arazi.H(*views.I(323,138.5,0)[:2]))+.6
S=dict(avlu=((10,-10,7.6),0),taht_salonu=((29.5,-12.5,7.6),0),teras=((56,-20,7.6),-90),hamam=((13,-37.5,7.85),45),harem=((39.4,-21,7.6),-90))
for k,(p,a) in S.items():
    e=bpy.data.objects.new('BASLANGIC_'+k,None);sc.collection.objects.link(e);e.location=p;e.rotation_euler=(0,0,math.radians(a));e['oyuncu_boyu']=1.7
for k,p in(('kucuk_saray',views.ks(11.6,10,.1)),('sekili_yol',views.I(323,138.5,YZ)),('kayikhane',views.kh(4,6.5,.55))):
    e=bpy.data.objects.new('BASLANGIC_'+k,None);sc.collection.objects.link(e);e.location=p;e['oyuncu_boyu']=1.7
SOLID=('Duvar','Zemin','Seki','Sokl','Teras','Dam','Merdiven','Korkuluk','Sur_','Govde','Arazi','Baca','Payanda','Kemerler','Kaide','Esik','Sedir','Dolap_Govde','Bank','Yalak','Kurna','Gobektasi','Havuz','Parapet','Basamak','UstKat','Iskele','Koridor','Yol','Kanat','Kapi','Parmaklik','Revzen','DamKorkuluk','Ayak','Haznesi','Cerceve','Yol_')
k=0
for o in bpy.data.objects:
    if o.type=='MESH':
        s=any(t in o.name for t in SOLID) and not any(t in o.name for t in('Bordur','Hafif','_Ust','Su','Minder'));o['carpisma']=bool(s);k+=s
print('kati nesne',k)
out=R+'/fin/Kubadabad_Sarayi.glb'
bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',export_extras=True,export_lights=True,export_yup=True,export_image_format='WEBP',export_image_quality=80,export_apply=False,export_vertex_color='MATERIAL',export_draco_mesh_compression_enable=False)
print(os.path.getsize(out)/1e6,'MB')
