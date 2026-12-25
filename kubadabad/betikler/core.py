import bpy,math,random,numpy as np,os
from manifold3d import Manifold,CrossSection,Mesh as MMesh
from mathutils import Matrix,Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));TX=ROOT+'/t/'
# malzeme: (doku, metre/tekrar, puruzluluk, bump, metal)
MAT={}
def img(p,nc=False):
    i=bpy.data.images.load(p,check_existing=True)
    if nc:i.colorspace_settings.name='Non-Color'
    return i
def mat(name,tex=None,s=2.0,rough=None,nstr=1.0,col=None,metal=0,vcol=False,emis=None,trans=0,dbl=True,coat=0,sheen=0,sub=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];m['s']=s
    def I(f,nc):
        n=nt.nodes.new('ShaderNodeTexImage');n.image=img(TX+f,nc);return n
    if tex:
        d=I(tex+'_d.jpg',False);out=d.outputs[0]
        if vcol:
            a=nt.nodes.new('ShaderNodeVertexColor');a.layer_name='Renk';x=nt.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1
            nt.links.new(d.outputs[0],x.inputs[6]);nt.links.new(a.outputs[0],x.inputs[7]);out=x.outputs[2]
        nt.links.new(out,b.inputs['Base Color'])
        if os.path.exists(TX+tex+'_n.jpg') and nstr:
            n=I(tex+'_n.jpg',True);k=nt.nodes.new('ShaderNodeNormalMap');k.inputs[0].default_value=nstr;nt.links.new(n.outputs[0],k.inputs[1]);nt.links.new(k.outputs[0],b.inputs['Normal'])
        if rough is None and os.path.exists(TX+tex+'_r.jpg'):nt.links.new(I(tex+'_r.jpg',True).outputs[0],b.inputs['Roughness'])
    if col:b.inputs['Base Color'].default_value=(*[(c/255)**2.2 for c in col],1)
    if rough is not None:b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal
    if emis:b.inputs['Emission Color'].default_value=(*emis[:3],1);b.inputs['Emission Strength'].default_value=emis[3]
    if trans:b.inputs['Transmission Weight'].default_value=trans
    if sheen:b.inputs['Sheen Weight'].default_value=sheen
    if sub:b.inputs['Subsurface Weight'].default_value=sub;b.inputs['Subsurface Radius'].default_value=(.02,.01,.005)
    MAT[name]=m;return m
def materials():
    mat('moloz','moloz',2.6);mat('istinat','istinat',3.0);mat('kesme','kesme',2.4);mat('siva','siva',3.2);mat('dissiva','dissiva',4.0)
    mat('taszemin','taszemin',2.6,nstr=1.3);mat('tuglazemin','tuglazemin',1.9);mat('tuglasira','tuglasira',2.6);mat('tugla','tugla',1.25,nstr=1.2);mat('ahsap','ahsap',1.6);mat('kapi','kapi',1.5);mat('tekne','tekne',1.2)
    mat('dam','dam',3.0);mat('mermer','mermer',2.2,rough=.45);mat('tepe',col=(232,220,196),rough=.9)
    for k in('cini_sir','cini_lus','cini_kar'):mat(k,k,.96,nstr=.8)
    mat('turkuaz',col=(24,128,136),rough=.14);mat('hali1','hali1',1,rough=.95,sheen=.4);mat('hali2','hali2',1,rough=.95,sheen=.4)
    mat('perde',col=(120,18,24),rough=.8,sheen=.6);mat('minder1',col=(134,26,26),rough=.85,sheen=.5);mat('minder2',col=(28,58,92),rough=.85,sheen=.5);mat('minder3',col=(188,140,52),rough=.8,sheen=.5)
    mat('altin',col=(212,160,74),rough=.28,metal=1);mat('demir',col=(46,40,36),rough=.6,metal=.6);mat('gecme','gecme',1.1,nstr=1.4);mat('dolap','dolap',1,rough=.8)
    mat('alev',col=(255,170,70),rough=1,emis=(1,.42,.10,60));mat('mum',col=(238,222,186),rough=.6,sub=.3)
    mat('arazi','cim',5.0,vcol=True,nstr=1.0);mat('kaya','kiyi',3.0,nstr=1.4);mat('govde',col=(84,64,48),rough=.95)
    for n,c in(('servi',(38,58,32)),('yaprak',(84,104,52)),('cicek',(240,196,204)),('cicek2',(246,236,226)),('saz',(122,132,66)),('ot',(116,132,62)),('ot2',(168,156,92))):
        m=mat(n,col=c,rough=.75);b=m.node_tree.nodes['Principled BSDF'];b.inputs['Subsurface Weight'].default_value=0
    for i,c in enumerate(((190,30,24),(20,70,170),(230,150,20),(24,140,90),(20,150,170))):
        m=mat(f'cam{i}',col=c,rough=.1);nt=m.node_tree;t=nt.nodes.new('ShaderNodeBsdfTransparent');t.inputs[0].default_value=(*[min(1,(v/255)**1.5*1.25) for v in c],1);m['vitray']=1
        g=nt.nodes.new('ShaderNodeBsdfGlossy');g.inputs[1].default_value=.1;x=nt.nodes.new('ShaderNodeMixShader');x.inputs[0].default_value=.06;nt.links.new(t.outputs[0],x.inputs[1]);nt.links.new(g.outputs[0],x.inputs[2]);nt.links.new(x.outputs[0],nt.nodes['Material Output'].inputs[0])
    su=mat('havuzsu',col=(40,130,136),rough=.03);su.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.55
COL={}
def col(n,parent=None):
    if n not in COL:
        c=bpy.data.collections.new(n);(COL[parent] if parent else bpy.context.scene.collection).children.link(c);COL[n]=c
    return COL[n]
def boxuv(me,scales,rot=None):
    me.calc_loop_triangles();n=len(me.polygons);N=np.empty(n*3,np.float32);me.polygons.foreach_get('normal',N);N=N.reshape(-1,3)
    lt=np.empty(n,np.int32);ls=np.empty(n,np.int32);mi=np.empty(n,np.int32);me.polygons.foreach_get('loop_total',lt);me.polygons.foreach_get('loop_start',ls);me.polygons.foreach_get('material_index',mi)
    li=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',li);V=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',V);V=V.reshape(-1,3)[li]
    f=np.empty(len(me.loops),np.int32)
    o=np.argsort(ls);f=np.repeat(o,lt[o]);A=np.abs(N[f]);s=np.array(scales,np.float32)[mi[f]]
    hz=A[:,2]>.75;xd=A[:,0]>=A[:,1]
    nh=N[f][:,:2];L=np.maximum(np.hypot(nh[:,0],nh[:,1]),1e-6)
    ang=(np.minimum(A[:,0],A[:,1])>.12)&~hz  # egik duvarlar
    u=np.where(hz,V[:,0],np.where(xd,V[:,1],V[:,0]));u=np.where(ang,(-nh[:,1]*V[:,0]+nh[:,0]*V[:,1])/L,u);v=np.where(hz,V[:,1],V[:,2])
    uv=me.uv_layers.new(name='UV') if not me.uv_layers else me.uv_layers[0];uv.data.foreach_set('uv',np.stack([u/s,v/s],1).astype(np.float32).ravel())
def mesh(name,V,F,mats,c,mi=None,uv='box',uvs=None,parent=None,smooth=False,M=None):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(map(float,v)) for v in V],[],[tuple(map(int,f)) for f in F]);
    if isinstance(mats,str):mats=[mats]
    for m in mats:me.materials.append(MAT[m])
    if mi is not None:me.polygons.foreach_set('material_index',np.asarray(mi,np.int32))
    me.update()
    if uvs is not None:
        l=me.uv_layers.new(name='UV');l.data.foreach_set('uv',np.asarray(uvs,np.float32).ravel())
    elif uv=='box':boxuv(me,[MAT[m]['s'] for m in mats])
    if smooth:me.shade_smooth()
    o=bpy.data.objects.new(name,me);col(c).objects.link(o)
    if parent:o.parent=parent
    if M is not None:o.matrix_local=M
    return o
# ---- plan yardimcilari: g=(gx,gy) plan metresi -> yerel (gx,-gy)
def rect(x0,y0,x1,y1):return [(x0,-y1),(x1,-y1),(x1,-y0),(x0,-y0)]
def ext(p,z0,z1):
    a=sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))
    return Manifold.extrude(CrossSection([p if a>0 else p[::-1]]),z1-z0).translate((0,0,z0))
def B(x0,y0,x1,y1,z0,z1):return ext(rect(x0,y0,x1,y1),z0,z1)
def archpts(w,hs,k=.72,n=14):# sivri kemer: genislik, uzengi, yaricap orani
    r=k*w;cx=w/2-r;a1=math.acos(max(-1,min(1,(0-cx)/r)));R=[(cx+r*math.cos(a),hs+r*math.sin(a)) for a in np.linspace(0,a1,n)]
    return R+[(-x,z) for x,z in R[::-1][1:]]
def archh(w,k=.72):r=k*w;c=w/2-r;return math.sqrt(r*r-c*c)
def opening(x0,y0,x1,y1,z0,h,ax,k=None,e=.02):
    """ax: gecis yonu ('x' ya da 'y'); h: dikdortgende yukseklik, kemerde uzengi"""
    w=(y1-y0) if ax=='x' else (x1-x0);d=(x1-x0) if ax=='x' else (y1-y0)
    p=[(-w/2,0),(w/2,0)]+(archpts(w,h,k) if k else [(w/2,h),(-w/2,h)])
    m=Manifold.extrude(CrossSection([p]),d+2*e).rotate((90,0,0)) # (s,z) duzlemi; derinlik -y
    m=m.translate((0,d/2+e,0))
    if ax=='x':m=m.rotate((0,0,90))
    return m.translate(((x0+x1)/2,-(y0+y1)/2,z0))
def emit(name,m,mats,c,cls=None,parent=None,smooth=False):
    g=m.to_mesh();V=np.array(g.vert_properties)[:,:3];F=np.array(g.tri_verts)
    if not len(F):return None
    mi=None
    if cls:
        a,b,d=V[F[:,0]],V[F[:,1]],V[F[:,2]];N=np.cross(b-a,d-a);L=np.linalg.norm(N,axis=1);k=L>1e-9;F=F[k];N=N[k]/L[k][:,None];ce=((a+b+d)/3)[k];mi=[cls(p,n) for p,n in zip(ce,N)]
    return mesh(name,V,F,mats,c,mi,parent=parent,smooth=smooth)
def box(name,x0,y0,x1,y1,z0,z1,m,c,parent=None):return emit(name,B(x0,y0,x1,y1,z0,z1),m,c,parent=parent)
def union(L):
    from manifold3d import OpType
    return Manifold.batch_boolean(L,OpType.Add)
def lathe(prof,n=24):
    V=[];F=[]
    for r,z in prof:V+=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for i in range(n)]
    for j in range(len(prof)-1):
        for i in range(n):F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    return V,F
def light(name,kind,loc,energy,color,c,size=.1,rot=None,parent=None):
    l=bpy.data.lights.new(name,kind);l.energy=energy;l.color=color
    if kind=='AREA':l.size=size
    elif kind=='POINT':l.shadow_soft_size=size
    o=bpy.data.objects.new(name,l);col(c).objects.link(o);o.location=loc
    if rot:o.rotation_euler=rot
    if parent:o.parent=parent
    return o
