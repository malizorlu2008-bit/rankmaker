import sys,os,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,math,json
from mathutils import Vector,Matrix
from views import V
def setup(blend,v,w,spp,load=True):
    if load:bpy.ops.wm.open_mainfile(filepath=blend)
    s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=v.get('nt',.02);c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE'
    c.max_bounces=v.get('b',8);c.diffuse_bounces=v.get('b',5);c.glossy_bounces=4;c.transparent_max_bounces=16;c.sample_clamp_indirect=v.get('clamp',8);c.caustics_reflective=False;c.caustics_refractive=False;c.use_light_tree=True
    s.render.use_persistent_data=True;s.render.resolution_x=w;s.render.resolution_y=int(w/v.get('ar',1.5));s.render.resolution_percentage=100
    s.view_settings.view_transform='AgX';s.view_settings.look=v.get('look','AgX - Medium High Contrast');s.view_settings.exposure=v.get('ev',0)
    if v.get('wb'):s.view_settings.use_white_balance=True;s.view_settings.white_balance_temperature=v['wb']
    hide=set(v.get('hide',()))|({'DetayHafif'} if 'light' not in v else {'Detay'})
    if not v.get('cut'):hide|={'BS_Kesit'}
    else:hide|={'BS_Tam','BS_Hamam','BS_Cati'}
    for k in bpy.data.collections:
        if k.name in hide:k.hide_render=True
        else:k.hide_render=False
    wd=bpy.data.worlds.new('W');s.world=wd;wd.use_nodes=True;nt=wd.node_tree;nt.nodes.clear();o=nt.nodes.new('ShaderNodeOutputWorld');bg=nt.nodes.new('ShaderNodeBackground');nt.links.new(bg.outputs[0],o.inputs[0])
    if v.get('hdri'):
        t=nt.nodes.new('ShaderNodeTexEnvironment');t.image=bpy.data.images.load(os.path.abspath(f'hdri/{v["hdri"]}_puresky.hdr'));m=nt.nodes.new('ShaderNodeMapping');g=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(g.outputs[3],m.inputs[0]);nt.links.new(m.outputs[0],t.inputs[0]);m.inputs[2].default_value=(0,0,math.radians(v.get('hr',0)));nt.links.new(t.outputs[0],bg.inputs[0])
        if v.get('tint'):
            zc,hc,e1=v['tint'];sp=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(g.outputs[0],sp.inputs[0]);mr=nt.nodes.new('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP';mr.inputs[1].default_value=0;mr.inputs[2].default_value=e1;nt.links.new(sp.outputs[2],mr.inputs[0])
            c1=nt.nodes.new('ShaderNodeMix');c1.data_type='RGBA';c1.inputs[6].default_value=(*hc,1);c1.inputs[7].default_value=(*zc,1);nt.links.new(mr.outputs[0],c1.inputs[0]);mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;nt.links.new(t.outputs[0],mx.inputs[6]);nt.links.new(c1.outputs[2],mx.inputs[7]);nt.links.new(mx.outputs[2],bg.inputs[0])
    else:bg.inputs[0].default_value=(*v.get('bg',(.5,.6,.7)),1)
    bg.inputs[1].default_value=v.get('hs',1)
    if v.get('sun'):
        az,el,st,co=v['sun'];l=bpy.data.lights.new('Gunes','SUN');l.energy=st;l.color=co;l.angle=math.radians(v.get('sa',.6));ob=bpy.data.objects.new('Gunes',l);s.collection.objects.link(ob)
        a,e=math.radians(az),math.radians(el);d=Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)));ob.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    lk=v.get('lamp',1)
    for ob in bpy.data.objects:
        if ob.type=='LIGHT' and ob.name.startswith('Isik'):ob.data.energy*=lk;ob.visible_glossy=False;ob.hide_render=lk==0
    if 'alev' in bpy.data.materials:bpy.data.materials['alev'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=v.get('alev',30)
    for L in v.get('extra',()):
        l=bpy.data.lights.new('Ek','AREA');l.energy=L[2];l.color=L[3];l.size=L[4];l.cycles.is_portal=False;ob=bpy.data.objects.new('Ek',l);s.collection.objects.link(ob);ob.location=L[0];ob.rotation_euler=(Vector(L[0])-Vector(L[1])).to_track_quat('Z','Y').to_euler();ob.visible_camera=False;ob.visible_glossy=False
    cam=bpy.data.cameras.new('K');co=bpy.data.objects.new('K',cam);s.collection.objects.link(co);s.camera=co;p,t=Vector(v['p']),Vector(v['t']);co.location=p;co.rotation_euler=(p-t).to_track_quat('Z','Y').to_euler()
    if v.get('ortho'):cam.type='ORTHO';cam.ortho_scale=v['ortho']
    else:cam.lens=v.get('lens',28)
    if v.get('roll') is not None:co.rotation_euler=(0,0,math.radians(v['roll']))
    cam.shift_y=v.get('sy',0);cam.shift_x=v.get('sx',0);cam.clip_end=9000;cam.clip_start=.05
    if v.get('dof'):cam.dof.use_dof=True;cam.dof.focus_distance=v['dof'][0];cam.dof.aperture_fstop=v['dof'][1]
    if 'pre' in v:v['pre'](bpy)
    return s,co
if __name__=='__main__':
    a=sys.argv[1:];blend,names,w,spp=a[0],a[1].split(','),int(a[2]),int(a[3]);tag=a[4] if len(a)>4 else ''
    for n in names:
        s,_=setup(blend,V[n],w,spp);s.render.filepath=os.path.abspath(f'r/{n}{tag}.png');s.render.threads_mode='FIXED';s.render.threads=int(a[5]) if len(a)>5 else 4
        t=time.time();sys.stdout.flush();o=os.dup(1);z=os.open(os.devnull,1);os.dup2(z,1);bpy.ops.render.render(write_still=True);os.dup2(o,1);print(n,round(time.time()-t),'s',flush=True)
