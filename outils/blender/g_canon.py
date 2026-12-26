import bpy,math,sys,random
from mathutils import Vector as V,Matrix,Euler
from math import pi,sin,cos,radians as rad
random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
# ---- logo main noire
from PIL import Image,ImageDraw,ImageFilter
im=Image.new('L',(1024,1024),0);d=ImageDraw.Draw(im)
def fing(x0,y0,x1,y1,w):
    for i in range(60):
        t=i/59;r=w*(1-.18*t)/2;x=x0+(x1-x0)*t;y=y0+(y1-y0)*t;d.ellipse([x-r,y-r,x+r,y+r],fill=255)
d.ellipse([330,480,700,860],fill=255)
fing(375,560,265,265,98);fing(465,520,430,165,104);fing(560,520,600,170,102);fing(650,570,760,300,90);fing(380,740,170,560,104)
for _ in range(60):
    x,y=random.gauss(510,230),random.gauss(560,260);r=random.uniform(3,13);d.ellipse([x-r,y-r,x+r,y+r],fill=255)
for x,l in((420,130),(560,90),(610,170)):d.rounded_rectangle([x,800,x+18,850+l],9,fill=255)
im.filter(ImageFilter.GaussianBlur(3)).save('hand.png')
# ---- matériaux
def mat(name,base,metal=0,rough=.55,wear=.0,wcol=(.62,.58,.52),wmetal=1,dirt=.5,bump=.0,bscale=40,fabric=False,decal=None,emit=None,coat=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;N=nt.nodes;L=nt.links;p=N['Principled BSDF']
    if emit:
        p.inputs['Base Color'].default_value=(*base,1);p.inputs['Emission Color'].default_value=(*base,1);p.inputs['Emission Strength'].default_value=emit;return m
    tc=N.new('ShaderNodeTexCoord')
    def noise(s,det=4,src=None):
        n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=det;L.new(src or tc.outputs['Object'],n.inputs['Vector']);return n.outputs[0]
    def math_(op,a,b=None,clamp=False):
        n=N.new('ShaderNodeMath');n.operation=op;n.use_clamp=clamp
        for i,v in enumerate((a,b)):
            if v is None:continue
            if isinstance(v,(int,float)):n.inputs[i].default_value=v
            else:L.new(v,n.inputs[i])
        return n.outputs[0]
    def mr(v,a,b,c=0,e=1):
        n=N.new('ShaderNodeMapRange');L.new(v,n.inputs[0]);[setattr(n.inputs[i+1],'default_value',x) for i,x in enumerate((a,b,c,e))];return n.outputs[0]
    def mix(f,a,b):
        n=N.new('ShaderNodeMix');n.data_type='RGBA'
        if isinstance(f,(int,float)):n.inputs[0].default_value=f
        else:L.new(f,n.inputs[0])
        for i,v in((6,a),(7,b)):
            if isinstance(v,tuple):n.inputs[i].default_value=(*v,1)
            else:L.new(v,n.inputs[i])
        return n.outputs[2]
    dark=tuple(c*.62 for c in base);lite=tuple(min(1,c*1.25) for c in base)
    c=mix(mr(noise(5),.35,.65),dark,lite);c=mix(.45,c,base)
    met=metal;rg=mr(noise(14),.3,.7,rough-.1,rough+.1)
    if decal:
        o=N.new('ShaderNodeTexCoord');o.object=decal;im=N.new('ShaderNodeTexImage');im.image=bpy.data.images.load(bpy.path.abspath('//hand.png') if 0 else DIR+'/hand.png');im.extension='CLIP'
        L.new(o.outputs['Object'],im.inputs[0]);c=mix(math_('MULTIPLY',im.outputs[0],mr(noise(30),.3,.42)),c,(.012,.012,.014))
    ao=N.new('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=.07;ao.samples=6
    c=mix(math_('MULTIPLY',mr(ao.outputs['AO'],.75,.25),dirt),c,(.05,.032,.022))
    if wear:
        b=N.new('ShaderNodeBevel');b.inputs[0].default_value=.012;b.samples=6;g=N.new('ShaderNodeNewGeometry');vm=N.new('ShaderNodeVectorMath');vm.operation='DOT_PRODUCT'
        L.new(b.outputs[0],vm.inputs[0]);L.new(g.outputs['Normal'],vm.inputs[1])
        e=mr(vm.outputs['Value'],.985,.90);sc_=mr(noise(26,6),.62,.68)
        w=math_('MULTIPLY',math_('MAXIMUM',math_('MULTIPLY',e,mr(noise(18,5),.38,.55)),math_('MULTIPLY',sc_,.7)),wear,True)
        c=mix(w,c,wcol);met=mr(w,0,1,metal,wmetal);rg=math_('SUBTRACT',rg,math_('MULTIPLY',w,.15))
    L.new(c,p.inputs['Base Color']);L.new(rg,p.inputs['Roughness'])
    if isinstance(met,(int,float)):p.inputs['Metallic'].default_value=met
    else:L.new(met,p.inputs['Metallic'])
    p.inputs['Coat Weight'].default_value=coat
    if fabric:p.inputs['Sheen Weight'].default_value=.35
    if bump:
        mp=N.new('ShaderNodeMapping');L.new(tc.outputs['Object'],mp.inputs[0]);mp.inputs['Scale'].default_value=(1,1,2.4) if fabric else (1,1,1)
        h=noise(bscale,3,mp.outputs[0])
        if fabric:
            h2=noise(7,2,mp.outputs[0]);h=math_('ADD',math_('MULTIPLY',h,.12),h2)
        bn=N.new('ShaderNodeBump');bn.inputs['Strength'].default_value=bump;bn.inputs['Distance'].default_value=.03;L.new(h,bn.inputs['Height']);L.new(bn.outputs[0],p.inputs['Normal'])
    return m
DIR=sys.argv[1]
dec=bpy.data.objects.new('dec',None);sc.collection.objects.link(dec)
M=dict(suit=mat('suit',(.075,.07,.068),rough=.8,bump=.55,fabric=True,dirt=.3),
 cloth=mat('cloth',(.20,.155,.105),rough=.9,bump=.6,fabric=True,dirt=.6),
 scarf=mat('scarf',(.62,.10,.028),rough=.85,bump=.5,fabric=True,dirt=.5),
 leather=mat('leather',(.10,.048,.026),rough=.5,bump=.18,bscale=70,wear=.5,wcol=(.26,.15,.09),wmetal=0),
 bone=mat('bone',(.62,.54,.40),rough=.45,wear=.9,wcol=(.30,.17,.10),wmetal=.4,dirt=.8,decal=dec,coat=.15),
 plate=mat('plate',(.055,.062,.072),metal=.55,rough=.42,wear=.9,dirt=.6),
 black=mat('black',(.016,.017,.02),metal=.35,rough=.32,wear=.7,wcol=(.42,.40,.38),coat=.3,dirt=.3),
 steel=mat('steel',(.27,.255,.24),metal=1,rough=.45,wear=.6,dirt=.9),
 rust=mat('rust',(.50,.13,.03),metal=.1,rough=.5,wear=1,dirt=.8),
 rubber=mat('rubber',(.022,.022,.024),rough=.65,dirt=.2),
 eye=mat('eye',(1,.012,.003),emit=.9),glow=mat('glow',(1,.13,.008),emit=2))
M['socle']=mat('socle',(.05,.20,.19),rough=.25,coat=.5,dirt=.1)
ROOT=[]
def add(me,name,mt,sub=0,bev=0,solid=0,smooth=True):
    o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);me.materials.append(M[mt])
    if smooth:me.shade_smooth()
    if solid:s=o.modifiers.new('s','SOLIDIFY');s.thickness=solid;s.offset=1
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=3;b.limit_method='ANGLE';b.angle_limit=rad(32);o.modifiers.new('w','WEIGHTED_NORMAL')
    if sub:s=o.modifiers.new('u','SUBSURF');s.levels=s.render_levels=sub
    ROOT.append(o);return o
def mesh(v,f):
    me=bpy.data.meshes.new('m');me.from_pydata([tuple(a) for a in v],[],f);me.update();return me
def frame(dirv,up=V((0,0,1))):
    z=V(dirv).normalized();u=up if abs(z.dot(up))<.97 else V((0,-1,0));x=u.cross(z).normalized();y=z.cross(x);return Matrix((x,y,z)).transposed()
def place(o,p,d=None,r=None,s=None):
    m=Matrix.Translation(V(p))
    if d is not None:m=m@frame(d).to_4x4()
    if r is not None:m=m@Euler([rad(a) for a in r]).to_matrix().to_4x4()
    if s is not None:m=m@Matrix.Diagonal((*s,1))
    o.matrix_world=m;return o
def loft(pts,name,mt,n=16,sub=1,pw=2.0,cap=True,**k):
    """pts: (pos, rx, ry) ; pw>2 = section plus carrée"""
    v=[];f=[];P=[V(p[0]) for p in pts]
    pm=None
    for i,p in enumerate(pts):
        t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]);m=frame(t,V((0,-1,0)))
        for j in range(n):
            a=2*pi*j/n;c,s=cos(a),sin(a);x=math.copysign(abs(c)**(2/pw),c)*p[1];y=math.copysign(abs(s)**(2/pw),s)*p[2];v.append(P[i]+m@V((x,y,0)))
        if i:
            for j in range(n):a,b=(i-1)*n+j,(i-1)*n+(j+1)%n;f.append((a,b,b+n,a+n))
    if cap:f.append(tuple(range(n))[::-1]);f.append(tuple((len(pts)-1)*n+j for j in range(n)))
    return add(mesh(v,f),name,mt,sub=sub,**k)
def box(p,s,mt,r=None,bev=.012,d=None,taper=1,name='box'):
    x,y,z=[a/2 for a in s];v=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z)]+[(a*taper,b*taper,z) for a,b in((-x,-y),(x,-y),(x,y),(-x,y))]
    return place(add(mesh(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]),name,mt,bev=bev),p,d,r)
def lathe(prof,mt,p,d=(0,0,1),n=32,bev=.006,arc=None,solid=0,s=None,r=None,name='lathe',sub=0):
    v=[];f=[];full=arc is None;a0,a1=(0,2*pi) if full else (rad(arc[0]),rad(arc[1]));k=n if full else n+1
    for (rr,z) in prof:
        for j in range(k):a=a0+(a1-a0)*j/n;v.append((rr*cos(a),rr*sin(a),z))
    for i in range(len(prof)-1):
        for j in range(n):b=(j+1)%k;f.append((i*k+j,i*k+b,(i+1)*k+b,(i+1)*k+j))
    return place(add(mesh(v,f),name,mt,bev=bev,solid=solid,sub=sub),p,d,r,s)
def cyl(p0,p1,r,mt,r2=None,n=24,bev=.006):
    p0,p1=V(p0),V(p1);h=(p1-p0).length;r2=r if r2 is None else r2;return lathe([(0,0),(r,0),(r2,h),(0,h)],mt,p0,p1-p0,n=n,bev=bev)
def bolt(p,d,r=.013,mt='steel'):lathe([(0,.0),(r,0),(r,.007),(r*.6,.012),(0,.012)],mt,p,d,n=6,bev=.002)
def spline(ps,k=8):
    ps=[V(p) for p in ps];o=[];q=[ps[0]*2-ps[1]]+ps+[ps[-1]*2-ps[-2]]
    for i in range(1,len(q)-2):
        for j in range(k):
            t=j/k;a,b,c,d=q[i-1:i+3];o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+[ps[-1]]
def hose(ps,r,mt='rubber',rib=True):
    s=spline(ps,14);loft([(p,r*(1.14 if rib and i%2 else 1),r*(1.14 if rib and i%2 else 1)) for i,p in enumerate(s)],'hose',mt,n=12,sub=1)
def ball(p,r,mt,s=(1,1,1),d=None):
    n=12;return lathe([(max(1e-4,r*sin(pi*i/n)),-r*cos(pi*i/n)) for i in range(n+1)],mt,p,d or (0,0,1),n=24,bev=0,s=s)
M['gold']=mat('gold',(.75,.45,.12),metal=1,rough=.3,dirt=.4)
def skew(i0,b,t,s,k=.026):
    inn=V((-t.y,t.x,0))*(-s)
    for o in ROOT[i0:]:
        if o.name.split('.')[0] in('botte','semelle','coque'):
            for v in o.data.vertices:
                d=(v.co-V((b.x,b.y,0))).dot(t)
                if d>0:v.co+=inn*k*(d/.25)**2

# ======== sculpture : champ de distance fondu, puis maillage. Tout se modélise côté gauche (x>0), le droit est son miroir.
import numpy as np
from skimage.measure import marching_cubes
from mathutils.bvhtree import BVHTree
class Champ:
    def __init__(s,lo,hi,pas):
        s.pas=pas;s.lo=np.array([-pas*2,lo[1],lo[2]],float);s.n=np.ceil((np.array(hi)-s.lo)/pas).astype(int)+1;s.d=np.full(s.n,.6,'f4')
    def boite(s,lo,hi):
        a=np.clip(np.floor((np.array(lo)-s.lo)/s.pas).astype(int),0,s.n-1);b=np.clip(np.ceil((np.array(hi)-s.lo)/s.pas).astype(int)+1,1,s.n)
        g=[s.lo[i]+s.pas*np.arange(a[i],b[i]) for i in range(3)];X,Y,Z=np.meshgrid(*g,indexing='ij');X=np.abs(X);return tuple(slice(a[i],b[i]) for i in range(3)),np.stack([X,Y,Z],-1).astype('f4')
    def fond(s,sl,d,k,op):
        o=s.d[sl]
        if op=='-':d=-d;h=np.clip(k-np.abs(o-d),0,None)/k;s.d[sl]=np.maximum(o,d)+h*h*k*.25
        else:h=np.clip(k-np.abs(o-d),0,None)/k;s.d[sl]=np.minimum(o,d)-h*h*k*.25
    def cap(s,a,b,ra,rb,k=.06,plat=None,op='+'):
        """capsule de a vers b ; plat=(axe,facteur) l'écrase le long de cet axe"""
        a,b=np.array(a,float),np.array(b,float);m=max(ra,rb)+k+s.pas*2;sl,P=s.boite(np.minimum(a,b)-m,np.maximum(a,b)+m)
        q=P-a;ab=b-a;t=np.clip((q@ab)/(ab@ab+1e-9),0,1);e=q-t[...,None]*ab;f=1
        if plat:
            u=np.array(plat[0],float);u/=np.linalg.norm(u);f=plat[1];c=e@u;e=e+(c/f-c)[...,None]*u
        s.fond(sl,(np.linalg.norm(e,axis=-1)-(ra+(rb-ra)*t))*min(1,f),k,op)
    def ell(s,c,r,k=.08,rot=None,op='+'):
        c,r=np.array(c,float),np.array(r,float);m=max(r)+k+s.pas*2;sl,P=s.boite(c-m,c+m);q=P-c
        if rot is not None:q=q@np.array(Euler([rad(a) for a in rot]).to_matrix())
        k0=np.linalg.norm(q/r,axis=-1);k1=np.linalg.norm(q/(r*r),axis=-1)+1e-6;s.fond(sl,k0*(k0-1)/k1,k,op)
    def chaine(s,ps,rs,k=.05,plat=None):
        for i in range(len(ps)-1):s.cap(ps[i],ps[i+1],rs[i],rs[i+1],k,plat)
    def bruit(s,amp,ech,graine=0):
        """relief fin, pour casser le lisse"""
        r=np.random.default_rng(graine);n=(np.array(s.n)*s.pas/ech).astype(int)+4;g=r.normal(size=n)
        from scipy.ndimage import map_coordinates
        bande=np.abs(s.d)<.05;i=np.argwhere(bande);s.d[bande]+=map_coordinates(g,(i*s.pas/ech+1).T,order=3,mode='nearest').astype('f4')*amp
    def maille(s,nom,mt,couleur,lisse=2,tordu=0):
        v,f,_,_=marching_cubes(s.d,0,spacing=(s.pas,)*3);v=v+s.lo;
        # moitié gauche, puis miroir soudé
        me=bpy.data.meshes.new(nom);me.from_pydata(v.tolist(),[],f[:,::-1].tolist());import bmesh;bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=(-1,0,0),clear_outer=True,dist=s.pas*.3)
        bmesh.ops.mirror(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],axis='X',merge_dist=s.pas*.4)
        for _ in range(lisse):bmesh.ops.smooth_vert(bm,verts=bm.verts[:],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(me);bm.free();me.update()
        if tordu:
            # la symétrie parfaite trahit la machine : on bosselle chaque côté différemment
            n=len(me.vertices);P=np.zeros(n*3);me.vertices.foreach_get('co',P);P=P.reshape(-1,3);N=np.zeros(n*3);me.vertices.foreach_get('normal',N);N=N.reshape(-1,3);P=P+N*((bru(P+7.3,.30)-.5)*tordu+(bru(P+3.1,.11)-.5)*tordu*.35)[:,None];me.vertices.foreach_set('co',P.ravel());me.update()
        o=add(me,nom,mt);peindre(o,couleur);s.bvh=BVHTree.FromPolygons([w.co for w in me.vertices],[p.vertices for p in me.polygons]);return o
def peindre(o,fn):
    me=o.data;n=len(me.vertices);P=np.zeros(n*3);me.vertices.foreach_get('co',P);P=P.reshape(-1,3);Nn=np.zeros(n*3);me.vertices.foreach_get('normal',Nn);Nn=Nn.reshape(-1,3)
    M4=np.array(o.matrix_world);P=P@M4[:3,:3].T+M4[:3,3];C=np.zeros((n,4),'f4');q=np.asarray(fn(P,Nn));C[:,:q.shape[1]]=np.clip(q,0,1)
    a=me.color_attributes.new('teinte','FLOAT_COLOR','POINT');a.data.foreach_set('color',C.ravel())
_G=np.random.default_rng(8).random((32,32,32))
def bru(P,e):
    from scipy.ndimage import map_coordinates
    return map_coordinates(_G,((P/e+100)%32).T,order=1,mode='wrap')
mel=lambda a,b,t:np.asarray(a)*(1-t[:,None])+np.asarray(b)*t[:,None]
pas_=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def matiere_peinte(nom,rough=.7,coat=0,bump=.35,ech=60,dirt=.6,spec=.3,emis=0):
    """peau dont la couleur vient de l'attribut peint, avec grain et creux sombres"""
    m=bpy.data.materials.new(nom);m.use_nodes=True;nt=m.node_tree;N=nt.nodes;L=nt.links;p=N['Principled BSDF'];a=N.new('ShaderNodeAttribute');a.attribute_name='teinte'
    tc=N.new('ShaderNodeTexCoord');no=N.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=ech;no.inputs['Detail'].default_value=5;L.new(tc.outputs['Object'],no.inputs['Vector'])
    mr=N.new('ShaderNodeMapRange');L.new(no.outputs[0],mr.inputs[0]);mr.inputs[1].default_value=.3;mr.inputs[2].default_value=.7;mr.inputs[3].default_value=.72;mr.inputs[4].default_value=1.18
    vm=N.new('ShaderNodeVectorMath');vm.operation='SCALE';L.new(a.outputs['Color'],vm.inputs[0]);L.new(mr.outputs[0],vm.inputs['Scale'])
    ao=N.new('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=.10;ao.samples=6;r2=N.new('ShaderNodeMapRange');L.new(ao.outputs['AO'],r2.inputs[0]);r2.inputs[1].default_value=.25;r2.inputs[2].default_value=.8;r2.inputs[3].default_value=dirt;r2.inputs[4].default_value=0
    mx=N.new('ShaderNodeMix');mx.data_type='RGBA';L.new(r2.outputs[0],mx.inputs[0]);L.new(vm.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(.018,.014,.016,1);L.new(mx.outputs[2],p.inputs['Base Color'])
    p.inputs['Roughness'].default_value=rough;p.inputs['Coat Weight'].default_value=coat;p.inputs['Specular IOR Level'].default_value=spec
    L.new(a.outputs['Color'],p.inputs['Emission Color'])
    if emis:p.inputs['Emission Strength'].default_value=emis
    else:ml=N.new('ShaderNodeMath');ml.operation='MULTIPLY';ml.inputs[1].default_value=1.5;L.new(a.outputs['Alpha'],ml.inputs[0]);L.new(ml.outputs[0],p.inputs['Emission Strength'])
    if bump:b=N.new('ShaderNodeBump');b.inputs['Strength'].default_value=bump;b.inputs['Distance'].default_value=.012;L.new(no.outputs[0],b.inputs['Height']);L.new(b.outputs[0],p.inputs['Normal'])
    return m
M['peau']=matiere_peinte('peau');M['poil']=matiere_peinte('poil',rough=.85,bump=.2,ech=90,dirt=.5)
M['verre']=mat('verre',(.10,.40,.36),rough=.12,wear=1,wcol=(.74,1.,.93),wmetal=0,dirt=.15,coat=1)
M['verreclair']=mat('verreclair',(.34,.72,.64),rough=.1,wear=1,wcol=(.9,1.,.97),wmetal=0,dirt=.1,coat=1)
M['ambre']=mat('ambre',(1,.52,.06),emit=1.6);M['noir']=mat('noir',(.012,.011,.013),rough=.25,coat=.6,dirt=0);M['corne']=mat('corne',(.34,.27,.19),rough=.4,wear=.6,wcol=(.62,.52,.38),wmetal=0,dirt=.8,coat=.2)
def cristal(nom,rough=.07,emis=.05):
    m=matiere_peinte(nom,rough=rough,coat=1,bump=0,ech=9,dirt=.25,spec=.8,emis=emis);nt=m.node_tree;N=nt.nodes;L=nt.links;p=N['Principled BSDF'];src=p.inputs['Base Color'].links[0].from_socket
    b=N.new('ShaderNodeBevel');b.inputs[0].default_value=.010;b.samples=6;g=N.new('ShaderNodeNewGeometry');v=N.new('ShaderNodeVectorMath');v.operation='DOT_PRODUCT';L.new(b.outputs[0],v.inputs[0]);L.new(g.outputs['Normal'],v.inputs[1])
    r=N.new('ShaderNodeMapRange');L.new(v.outputs['Value'],r.inputs[0]);r.inputs[1].default_value=.992;r.inputs[2].default_value=.93;x=N.new('ShaderNodeMix');x.data_type='RGBA';L.new(r.outputs[0],x.inputs[0]);L.new(src,x.inputs[6]);x.inputs[7].default_value=(.30,.66,.58,1);L.new(x.outputs[2],p.inputs['Base Color']);return m
M['cristal']=cristal('cristal')
V0,V1,V2=(.006,.050,.062),(.022,.185,.180),(.30,.74,.62)
def teinte_verre(o,t0,clair=0):
    """t0(P) : 0 à la racine, 1 à la pointe"""
    me=o.data;C=[]
    for p in me.polygons:
        for i in p.vertices:C.append(i)
    def fn(P,N):
        t=np.clip(t0(P)+clair,0,1);k=.82+.36*bru(P,.09)[:,None];return np.where(t[:,None]<.5,mel(np.tile(V0,(len(P),1)),V1,t*2),mel(np.tile(V1,(len(P),1)),V2,t*2-1))*k
    peindre(o,fn)
RG=random.Random(5)
def eclat(p,d,lon,larg,mt='verre',n=5,nom='eclat',enfonce=.18,plat=.72):
    """cristal à facettes, planté en p dans la direction d"""
    v=[];f=[];an=[2*pi*i/n+RG.uniform(-.25,.25) for i in range(n)];r=[larg*RG.uniform(.8,1.15) for _ in an]
    for z,e in((-enfonce,.75),(.42,1.),(.78,.55)):
        for a,q in zip(an,r):v.append((q*e*cos(a),q*e*sin(a)*plat,z*lon))
    v.append((larg*RG.uniform(-.25,.25),larg*RG.uniform(-.2,.2),lon));f.append(tuple(range(n))[::-1])
    for k in(0,1):
        for i in range(n):b=(i+1)%n;f.append((k*n+i,k*n+b,(k+1)*n+b,(k+1)*n+i))
    for i in range(n):f.append((2*n+i,2*n+(i+1)%n,3*n))
    v_=mt.startswith('verre');o=add(mesh(v,f),nom,'cristal' if v_ else mt,smooth=False);place(o,p,d,(0,0,RG.uniform(0,360)))
    if v_:z=V(d).normalized();q=V(p);teinte_verre(o,lambda P:((P-np.array(q))@np.array(z))/lon*.95+.06,.22 if mt=='verreclair' else 0)
    return o
PLAQUES=[]                      # (centre, normale, rayon) de chaque plaque, pour les ricochets
def plaque(p,nr,t,larg,mt='verre',ep=.03,n=6,nom='plaque',allonge=1.25):
    """écaille de verre irrégulière, posée sur la peau (normale nr, longueur le long de t)"""
    PLAQUES.append((tuple(V(p)),tuple(V(nr).normalized()),larg*(1+allonge)/2));z=V(nr).normalized();y=(V(t)-z*V(t).dot(z));y=y.normalized() if y.length>.01 else frame(z).col[1];x=y.cross(z);v=[];f=[]
    pts=[(larg*RG.uniform(.78,1.12)*cos(2*pi*i/n+.3),larg*allonge*RG.uniform(.78,1.12)*sin(2*pi*i/n+.3)) for i in range(n)]
    for h,e in((-ep*1.2,1.02),(ep*.55,1.),(ep*1.15,.72)):
        for a,b in pts:v.append(V(p)+(x*a+y*b)*e+z*h)
    c=V(p)+z*ep*1.45+x*larg*RG.uniform(-.2,.2)+y*larg*RG.uniform(-.2,.2);v.append(c)
    for k in(0,1):
        for i in range(n):b=(i+1)%n;f.append((k*n+i,k*n+b,(k+1)*n+b,(k+1)*n+i))
    for i in range(n):f.append((2*n+i,2*n+(i+1)%n,3*n))
    o=add(mesh(v,f),nom,'cristal',smooth=False);q=np.array(V(p));zz=np.array(z);yy=np.array(y);teinte_verre(o,lambda P:.30+((P-q)@zz)/ep*.10-((P-q)@yy)/larg*.18+RG.uniform(-.06,.06));return o
def ecailles(ch,centres,jeu=.085,rmax=.21,ep=.045,K=12):
    """carapace emboîtée : chaque plaque remplit sa case jusqu'à une fente de largeur jeu. centres = [(point, normale)], miroir compris"""
    C=np.array([c for c,_ in centres]);NN=np.array([n for _,n in centres])
    for i,(c,n) in enumerate(centres):
        c,n=V(c),V(n);m=frame(n);bord=[];voisins=(NN@np.array(n))>-.2;voisins[i]=False;O_=C[voisins]
        for k in range(K):
            a=2*pi*k/K+.2;d=m.col[0]*cos(a)+m.col[1]*sin(a);bon=c;r=.03
            while r<rmax:
                q,nq=touche(ch,c+d*r+n*.22,-n)
                if q is None or (q-c).length>r*1.9 or nq.dot(n)<.25:break
                if len(O_) and np.linalg.norm(O_-np.array(q),axis=1).min()<(q-c).length+jeu:break
                bon=q;r+=.010
            bord.append(bon)
        # une facette franche plutôt qu'un rond : on ne garde qu'un point sur deux, en gardant les coins
        rr=[(b-c).length for b in bord];garde=[k for k in range(K) if k%2==0 or rr[k]>max(rr[k-1],rr[(k+1)%K])*1.02];b=[bord[k] for k in garde];N_=len(b)
        if sum(rr)/K<.035:continue
        v=[p-n*.03 for p in b]+[p+n*ep*.55 for p in b]+[c.lerp(p,.74)+n*ep*1.15 for p in b]+[c+n*ep*1.4+m.col[0]*RG.uniform(-.02,.02)+m.col[1]*RG.uniform(-.02,.02)];f=[]
        for k in(0,1):
            for j in range(N_):q=(j+1)%N_;f.append((k*N_+j,k*N_+q,(k+1)*N_+q,(k+1)*N_+j))
        for j in range(N_):f.append((2*N_+j,2*N_+(j+1)%N_,3*N_))
        o=add(mesh(v,f),'plaque','cristal',smooth=False);t=RG.uniform(-.07,.07);cc=np.array(c);nn=np.array(n);yy=np.array(m.col[1]);R_=sum(rr)/K
        teinte_verre(o,lambda P:.34+t+((P-cc)@nn)/ep*.10+((P-cc)@yy)/R_*.13);PLAQUES.append((tuple(c),tuple(n),R_))
CROUTE=[]                       # plaques de la croûte : centre, normale, contour
def croute(ch,corps,densite,taille,graine=1,jeu=.05,plaies=.14):
    """croûte de verre brisé : cases de tailles très inégales, bords déchiquetés, dalles soulevées et de travers.
    densite(P,N) 0..1 : où elle pousse. taille(P) : rayon voulu. Rend (graines, rayons, ouvertes)."""
    q=np.random.default_rng(graine);me=corps.data;n=len(me.vertices);P=np.zeros(n*3);me.vertices.foreach_get('co',P);P=P.reshape(-1,3);N=np.zeros(n*3);me.vertices.foreach_get('normal',N);N=N.reshape(-1,3)
    D=densite(P,N);R=taille(P)*q.uniform(.62,1.45,n);S=[];Q=[];NS=[]
    for i in q.permutation(n)[:26000]:
        if D[i]<.5:continue
        if S:
            d=np.linalg.norm(np.array(S)-P[i],axis=1)
            if (d<(np.array(Q)+R[i])*.72).any():continue
        S.append(P[i]);Q.append(R[i]);NS.append(N[i])
    S,Q,NS=np.array(S),np.array(Q),np.array(NS);ouv=q.random(len(S))<np.where(Q<np.median(Q),plaies*1.7,plaies*.5)
    for i in range(len(S)):
        if ouv[i]:continue
        c,n_=V(S[i]),V(NS[i]).normalized();m=frame(n_);K=int(q.integers(9,15));an=np.sort((np.arange(K)+q.uniform(-.32,.32,K))*2*pi/K);bord=[]
        for a in an:
            d=m.col[0]*cos(a)+m.col[1]*sin(a);bon=c;r=.02;lim=Q[i]*q.uniform(.92,1.35)
            while r<lim:
                p,np_=touche(ch,c+d*r+n_*.2,-n_)
                if p is None or (p-c).length>r*2 or np_.dot(n_)<.12:break
                dd=np.linalg.norm(S-np.array(p),axis=1)/Q;moi=dd[i];dd[i]=9
                if dd.min()<moi+jeu/Q[i]:break
                bon=p;r+=.011
            bord.append(bon)
        rr=np.array([(b-c).length for b in bord])
        if rr.mean()<.032:continue
        # dalle de travers : un bord se soulève, l'autre s'enfonce dans la peau
        t=q.uniform(0,2*pi);pente=q.uniform(.10,.55);ep=(.030+.16*rr.mean())*q.uniform(.7,1.5);tn=(m.col[0]*cos(t)+m.col[1]*sin(t));ht=[ep*(.55+pente*1.6*((b-c).dot(tn)/rr.max())+q.uniform(-.12,.12)) for b in bord]
        k2=q.uniform(.80,.93,K);v=[b-n_*.035 for b in bord]+[b+n_*max(.008,h) for b,h in zip(bord,ht)]+[c.lerp(b,float(k))+n_*float(max(.012,h)+ep*.30) for b,h,k in zip(bord,ht,k2)];f=[]
        for k in(0,1):
            for j in range(K):b=(j+1)%K;f.append((k*K+j,k*K+b,(k+1)*K+b,(k+1)*K+j))
        # cassure : une arête traverse la dalle, avec un pan plus haut que l'autre
        j0=int(q.integers(0,K));j1=(j0+int(q.integers(3,K-2)))%K;arc=lambda a,b_:[(a+t)%K for t in range((b_-a)%K+1)];saut=float(ep*q.uniform(.0,.7))
        for w,(a,b_) in enumerate(((j0,j1),(j1,j0))):
            ar=arc(a,b_)
            if w and saut>ep*.2:
                n0=len(v);v+=[v[2*K+t]+n_*saut for t in ar];f.append(tuple(n0+t for t in range(len(ar))))
                for t in range(len(ar)-1):f.append((2*K+ar[t],2*K+ar[t+1],n0+t+1,n0+t))
                f.append((2*K+ar[-1],2*K+ar[0],n0,n0+len(ar)-1))
            else:f.append(tuple(2*K+t for t in ar))
        o=add(mesh(v,f),'plaque','cristal',smooth=False);cc,nn,tt=np.array(c),np.array(n_),np.array(tn);t0=q.uniform(-.16,.20);R_=rr.mean()
        teinte_verre(o,lambda P:.10+t0+((P-cc)@nn)/ep*.13+((P-cc)@tt)/R_*.20+(bru(P,.05)-.5)*.30);CROUTE.append((c,n_,[b+n_*max(.0,h) for b,h in zip(bord,ht)]))
    return S,Q,ouv,NS
def meche(p,nr,sens,lon,larg,cr,mt='poil',nom='meche',leve=.35,racine=None):
    """touffe : lame effilée couchée dans le sens du poil"""
    z=V(nr).normalized();s_=V(sens);s_=(s_-z*s_.dot(z)).normalized();x=s_.cross(z);v=[];f=[];p=V(p)
    for t,w,h in((-.10,.55,-.05),(.30,1.,leve*.40),(.68,.66,leve*.75)):
        c=p+s_*lon*t+z*lon*h;v+=[c-x*larg*w,c+z*larg*.30*w,c+x*larg*w]
    v.append(p+s_*lon+z*lon*leve*.72)
    for k in(0,1):
        a=k*3
        for i in range(3):b=(i+1)%3;f.append((a+i,a+b,a+3+b,a+3+i))
    for i in range(3):f.append((6+i,6+(i+1)%3,9))
    f.append((2,1,0));o=add(mesh(v,f),nom,mt);cr=np.array(cr)*RG.uniform(.8,1.15);q=np.array(p);ax=np.array(s_);rc=np.asarray(racine(np.array([V(p)]),np.array([V(nr)])))[0][:3] if racine else cr*.55;peindre(o,lambda P,N:rc+(cr*1.25-rc)*(np.clip((P-q)@ax/lon,0,1)**1.3)[:,None]);return o
def touffe(p,nr,sens,lon,larg,cr,leve=.2,racine=None):
    z=V(nr).normalized();s_=V(sens);s_=(s_-z*s_.dot(z)).normalized();x=s_.cross(z);p=V(p);v=[];f=[];cx=RG.uniform(-.25,.25)
    for t,w,h in((-.06,.62,-.03),(.42,1.,leve*.62)):
        for i in range(4):u=(i-1.5)/1.5;v.append(p+s_*lon*t+x*larg*(w*u+cx*t)+z*(lon*h+larg*(.34-.40*u*u)))
    for i in range(3):u=(i-1)*.80;l=lon*RG.uniform(.72,1.12);v.append(p+s_*l+x*larg*(u*1.25+cx*1.6+RG.uniform(-.2,.2))+z*(lon*leve*RG.uniform(.55,1.15)))
    n=len(v);v+=[q-z*larg*.16 for q in v]
    for i in range(3):f+=[(i,i+1,i+5,i+4),(i+4,i+5,8+i)];f+=[(n+i+1,n+i,n+i+4,n+i+5),(n+i+5,n+i+4,n+8+i)]
    for a,b in((0,4),(4,8),(8,5),(5,9),(9,6),(6,10),(10,7),(7,3)):f.append((a,b,n+b,n+a))
    o=add(mesh(v,f),'meche','poil');cr=np.array(cr)*RG.uniform(.75,1.2);q=np.array(p);ax=np.array(s_);xx=np.array(x);rc=np.asarray(racine(np.array([p]),np.array([V(nr)])))[0][:3] if racine else cr*.5
    peindre(o,lambda P,N:(rc+(cr*1.3-rc)*(np.clip((P-q)@ax/lon,0,1)**1.5)[:,None])*(.80+.45*(np.sin(((P-q)@xx)/larg*9)*.5+.5))[:,None]);return o
def sym(fn,*a,**k):
    """pose à gauche et à droite"""
    global RG
    for s_ in(1,-1):
        e=RG.getstate();n0=len(ROOT);m0=len(PLAQUES);fn(*a,**k)
        if s_<0:
            for o in ROOT[n0:]:
                o.data.transform(o.matrix_world);o.matrix_world=Matrix.Identity(4);o.data.transform(Matrix.Diagonal((-1,1,1,1)));o.data.flip_normals()
            for i in range(m0,len(PLAQUES)):p,n,r=PLAQUES[i];PLAQUES[i]=((-p[0],p[1],p[2]),(-n[0],n[1],n[2]),r)
        else:RG.setstate(e)
def touche(ch,o,d):
    """premier point de la peau vu depuis o dans la direction d"""
    h=ch.bvh.ray_cast(V(o),V(d).normalized());return (h[0],h[1]) if h[0] is not None else (None,None)

# ======== le canon-bras de Soren. L'axe va vers +Y (l'avant dans le jeu), Z en haut. Chaque pièce mobile a son os.
M['blanc']=mat('blanc',(.56,.57,.55),rough=.40,wear=.75,wcol=(.20,.19,.18),wmetal=.6,dirt=.55,coat=.25);M['jaune']=mat('jaune',(.78,.40,.018),rough=.42,wear=.7,wcol=(.22,.19,.16),wmetal=.7,dirt=.6,coat=.2)
M['nuit']=mat('nuit',(.030,.034,.042),metal=.35,rough=.38,wear=.85,wcol=(.36,.35,.33),dirt=.35,coat=.25);M['fonte']=mat('fonte',(.12,.125,.135),metal=.85,rough=.38,wear=.7,wcol=(.55,.53,.50),dirt=.6)
M['cuivre']=mat('cuivre',(.62,.24,.08),metal=1,rough=.28,wear=.3,wcol=(.9,.6,.4),dirt=.45);M['gomme']=mat('gomme',(.055,.057,.062),rough=.85,dirt=.2,bump=.25,bscale=160);M['core']=mat('core',(1,.72,.22),emit=1.);M['holo']=mat('holo',(1,.80,.40),emit=1.)
Y_=(0,1,0)
def os_(n,i0):
    for o in ROOT[i0:]:
        if 'bone' not in o:o['bone']=n
def anneau(y,r,e,l,mt,n=40,bev=.004,b='corps'):
    """bague : rayon extérieur r, épaisseur e, longueur l"""
    i=len(ROOT);lathe([(r-e,0),(r-.003,0),(r,.003),(r,l-.003),(r-.003,l),(r-e,l),(r-e,0)],mt,(0,y,0),Y_,n,bev);os_(b,i)
P_=lambda a,r,y:(r*cos(a),y,r*sin(a))
# --- avant-bras : coque nuit, manchette souple, sillons
i0=len(ROOT)
lathe([(.0,-.078),(.090,-.078),(.112,-.070),(.122,-.050),(.124,-.020),(.120,-.012),(0,-.012)],'gomme',(0,0,0),Y_,36,.004)
for k in range(3):anneau(-.066+.017*k,.129-.002*abs(k-1),.012,.010,'gomme',36,.003)
lathe([(.10,-.014),(.134,-.014),(.143,-.004),(.146,.012),(.146,.046),(.1415,.050),(.1415,.056),(.146,.060),(.145,.110),(.1405,.114),(.1405,.120),(.144,.124),(.139,.168),(.10,.172)],'nuit',(0,0,0),Y_,40,.003)
# rail du dessus, avec son témoin d'énergie
box((0,.070,.143),(.074,.172,.026),'blanc',bev=.008,taper=.86);box((0,.060,.1565),(.036,.118,.007),'nuit',bev=.002);box((0,.060,.1590),(.024,.104,.006),'holo',bev=.002)
for y in(-.002,.143):bolt((.026,y,.155),(0,0,1),.0065,'cuivre');bolt((-.026,y,.155),(0,0,1),.0065,'cuivre')
# flancs : plaques vissées, encoche, et la durite
for s in(1,-1):
    box((s*.143,.050,-.030),(.020,.128,.054),'blanc',(0,s*12,0),.006)
    for y in(.000,.050,.100):bolt((s*.1545,y,-.032),(s,0,-.2),.0085,'cuivre')
    hose([(s*.070,.135,-.120),(s*.092,.090,-.142),(s*.088,.020,-.150),(s*.060,-.045,-.108)],.0115,'gomme')
    cyl((s*.066,.128,-.112),(s*.073,.150,-.120),.016,'cuivre',n=16);cyl((s*.058,-.050,-.104),(s*.064,-.030,-.114),.016,'fonte',n=16)
box((0,.052,-.143),(.060,.120,.020),'fonte',bev=.005)
for k in range(5):box((0,.010+.021*k,-.1545),(.044,.009,.008),'nuit',bev=.002)
# sorties d'air : grille brillante sous un volet articulé
for s in(1,-1):
    a=rad(48) if s>0 else rad(132);n_=V((cos(a),0,sin(a)));t_=V((-sin(a),0,cos(a)))
    c=n_*.1435+V((0,.082,0));box(tuple(c),(.050,.064,.006),'nuit',d=tuple(n_),bev=.002)
    for k in range(4):box(tuple(n_*.1462+V((0,.060+.0145*k,0))),(.040,.0065,.005),'core',d=tuple(n_),bev=.001)
os_('corps',i0)
for s,b in((1,'voletD'),(-1,'voletG')):
    i=len(ROOT);a=rad(48) if s>0 else rad(132);n_=V((cos(a),0,sin(a)));box(tuple(n_*.1525+V((0,.082,0))),(.056,.074,.007),'blanc',d=tuple(n_),bev=.0025);box(tuple(n_*.1570+V((0,.082,0))),(.030,.040,.004),'jaune',d=tuple(n_),bev=.0015);cyl(tuple(n_*.150+V((0,.122,0))+V((-sin(a),0,cos(a)))*.026),tuple(n_*.150+V((0,.122,0))-V((-sin(a),0,cos(a)))*.026),.0052,'fonte',n=12,bev=0);os_(b,i)
# --- bague jaune crantée
i=len(ROOT);anneau(.170,.1505,.030,.046,'jaune',40,.005)
for k in range(10):a=2*pi*k/10+.31;box(P_(a,.1490,.193),(.022,.026,.010),'nuit',d=(cos(a),0,sin(a)),bev=.003)
# --- chambre : le tube d'énergie nu, ses longerons
lathe([(.0,.205),(.118,.205),(.126,.212),(.118,.222),(.050,.226),(0,.226)],'fonte',(0,0,0),Y_,36,.003);lathe([(0,.222),(.040,.222),(.045,.232),(.045,.352),(.040,.362),(0,.362)],'core',(0,0,0),Y_,24,0)
for k in range(3):
    a=rad(30+120*k);
    for d_ in(-.13,.13):cyl(P_(a+d_,.104,.206),P_(a+d_,.098,.372),.0072,'fonte',n=12,bev=0)
    box(P_(a,.112,.290),(.026,.060,.014),'blanc',d=(cos(a),0,sin(a)),bev=.004);bolt(P_(a,.1185,.290),(cos(a),0,sin(a)),.0065,'cuivre')
lathe([(.052,.356),(.100,.356),(.108,.363),(.108,.376),(.100,.382),(.052,.382),(.052,.356)],'fonte',(0,0,0),Y_,36,.003);os_('corps',i)
# --- bobines de cuivre : elles tournent pendant la charge
for k in range(3):
    i=len(ROOT);y=.247+.037*k;r=.071-.003*k;t=.0125;lathe([(r+t*cos(q*pi/5),t*sin(q*pi/5)) for q in range(11)],'cuivre',(0,y,0),Y_,32,0)
    for q in range(6):a=2*pi*q/6+k*.35;box(P_(a,r+.004,y),(.013,.030,.030),'fonte',d=(cos(a),0,sin(a)),bev=.003)
    os_(f'bobine{k+1}',i)
# --- fût : il recule au tir
i=len(ROOT);lathe([(.054,.372),(.086,.372),(.094,.380),(.0955,.412),(.092,.416),(.092,.421),(.0945,.425),(.090,.466),(.083,.476),(.066,.480),(.060,.474),(.058,.440),(.054,.372)],'blanc',(0,0,0),Y_,40,.003)
lathe([(.040,.474),(.066,.474),(.070,.480),(.066,.489),(.052,.491),(.045,.484),(.040,.474)],'cuivre',(0,0,0),Y_,36,.002);lathe([(.0,.436),(.058,.436),(.058,.470),(.050,.476),(.044,.462),(.030,.452),(0,.450)],'nuit',(0,0,0),Y_,32,.002);lathe([(0,.4515),(.026,.4525),(.027,.458),(.018,.463),(0,.465)],'core',(0,0,0),Y_,20,0)
for k in range(6):a=rad(60*k);box(P_(a,.0935,.446),(.018,.030,.006),'nuit',d=(cos(a),0,sin(a)),bev=.002)
os_('fut',i)
# --- pinces : trois doigts à deux phalanges, bouts ronds garnis de gomme. Repos : à demi fermées devant le fût
JJ=[('corps',-1,(0,.0,0)),('fut',0,(0,.374,0)),('bobine1',0,(0,.247,0)),('bobine2',0,(0,.284,0)),('bobine3',0,(0,.321,0)),('voletD',0,tuple(V((cos(rad(48)),0,sin(rad(48))))*.150+V((0,.122,0)))),('voletG',0,tuple(V((cos(rad(132)),0,sin(rad(132))))*.150+V((0,.122,0))))]
for k in range(3):
    a=rad(90+120*k);n_=V((cos(a),0,sin(a)));t_=V((-sin(a),0,cos(a)));q=lambda r,y,t=0:tuple(n_*r+V((0,y,0))+t_*t)
    i=len(ROOT)
    for s in(1,-1):box(q(.104,.414,s*.0165),(.008,.040,.034),'nuit',d=tuple(n_),bev=.003)
    os_('fut',i);i=len(ROOT)
    # phalange du fond
    cyl(q(.112,.420,-.0235),q(.112,.420,.0235),.0125,'cuivre',n=18,bev=.001);loft([(q(.110,.414),.0115,.0130),(q(.124,.440),.0125,.0150),(q(.132,.474),.0120,.0145),(q(.130,.502),.0105,.0125)],'doigt','blanc',14,1,3.2);box(q(.1405,.462),(.012,.034,.006),'jaune',d=(n_.x,-.10,n_.z),bev=.002);cyl(q(.118,.446),q(.100,.424),.0045,'fonte',n=10,bev=0)
    os_(f'pinceA{k+1}',i);i=len(ROOT)
    # phalange du bout : recourbée vers l'axe, coussinet à l'intérieur
    cyl(q(.130,.504,-.0205),q(.130,.504,.0205),.0112,'cuivre',n=18,bev=.001);loft([(q(.130,.502),.0105,.0120),(q(.126,.528),.0120,.0125),(q(.112,.552),.0125,.0115),(q(.094,.568),.0120,.0095),(q(.082,.574),.0085,.0065)],'doigt','fonte',14,1,3.)
    loft([(q(.112,.522),.0100,.0050),(q(.104,.543),.0135,.0075),(q(.090,.557),.0140,.0080),(q(.076,.566),.0115,.0070),(q(.070,.569),.0060,.0040)],'coussinet','gomme',14,1,3.);
    for u in range(3):
        c=V(q(.1035,.538)).lerp(V(q(.080,.561)),u/2);cyl(tuple(c-t_*.0125-n_*.005),tuple(c+t_*.0125-n_*.005),.0026,'gomme',n=8,bev=0)
    os_(f'pinceB{k+1}',i);b=len(JJ);JJ+=[(f'pinceA{k+1}',1,q(.112,.420)),(f'pinceB{k+1}',b,q(.130,.504))]

# ======== export jeu : squelette, poids, dépliage, texture, binaire
import numpy as np,json,base64
OUT=sys.argv[2];CFG=json.loads(sys.argv[3])
J=JJ;IDX={j[0]:i for i,j in enumerate(J)}
ends={}
for i,j in enumerate(JJ):
    en=[k for k in JJ if k[1]==i]
    if len(en)==1 or (en and abs(j[2][0])>.01):e=V(en[0][2])
    elif en:e=V(j[2])+(sum((V(k[2]) for k in en),V((0,0,0)))/len(en)-V(j[2]))
    else:pr=V(JJ[j[1]][2]) if j[1]>=0 else V(j[2])-V((0,0,.1));d_=(V(j[2])-pr);e=V(j[2])+(d_.normalized()*max(.06,d_.length*.6) if d_.length>.001 else V((0,0,.1)))
    if (e-V(j[2])).length<.02:e=V(j[2])+V((0,0,.05))
    ends[j[0]]=tuple(e)
A=np.array([j[2] for j in J]);Bn=np.array([ends[j[0]] for j in J])
def segd(p):
    d=Bn-A;t=np.clip(((p[None]-A)*d).sum(1)/((d*d).sum(1)+1e-9),0,1);return np.linalg.norm(A+d*t[:,None]-p[None],axis=1)
MOU=1;SOFT=('jambe','pantalon','bras','combi','manche','manteau','cape','tissu','hose','colroule','cuirasse')
GLOW=('eye','glow','cy','core','holo','holo2','visor','oeilm','ambre')
obs=[o for o in ROOT if CFG.get('only') is None or any(o.get('sec')==q for q in CFG['only'])]
if CFG.get('skip'):obs=[o for o in obs if o.name.split('.')[0] not in CFG['skip'] and not(o.get('sec')=='canon' and CFG.get('noclaw') and o.get('claw'))]
dg=None;keep=[]
for o in obs:
    base=o.name.split('.')[0]
    for m in list(o.modifiers):
        if m.type=='SUBSURF':
            lv=1 if base in CFG.get('sub',('casque','peau','tete','capuche','cape')) else 0
            if lv:m.levels=m.render_levels=1
            else:o.modifiers.remove(m)
        elif m.type=='BEVEL':
            if max(o.dimensions)<.09:o.modifiers.remove(m)
            else:m.segments=1
        elif m.type=='WEIGHTED_NORMAL':o.modifiers.remove(m)
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();new=[]
for o in obs:
    ev=o.evaluated_get(dg);me=bpy.data.meshes.new_from_object(ev,depsgraph=dg);me.transform(o.matrix_world)
    if not len(me.vertices):continue
    P=np.array([v.co for v in me.vertices]);ext=(P.max(0)-P.min(0)).max();glow=o.data.materials[0].name.split('.')[0] in GLOW
    if ext<CFG.get('min',.02) and not glow:continue
    c=P.mean(0);tag=o.get('bone');base=o.name.split('.')[0];me['b']=0
    q=bpy.data.objects.new(base,me);sc.collection.objects.link(q)
    n=len(me.vertices);w=np.zeros((n,len(J)))
    if tag and base not in('hose',):w[:,IDX[tag]]=1
    elif base in SOFT:
        for i,p in enumerate(P):
            d=segd(p);
            if p[0]>.03:d[[IDX[k] for k in IDX if k.endswith('D')]]+=.5
            if p[0]<-.03:d[[IDX[k] for k in IDX if k.endswith('G')]]+=.5
            if base in('manteau','cape','tissu','combi','cuirasse'):
                for k in IDX:
                    if k[:3] in('bra','ava','mai','tib','pie') or(k[:3]=='cui' and base!='manteau'):d[IDX[k]]+=.6
            e=np.exp(-(d-d.min())/CFG.get('fondu',.03));b=np.argsort(-e)[:4];w[i,b]=e[b]/e[b].sum()
    else:
        d=segd(c)
        if c[0]>.05:d[[IDX[k] for k in IDX if k.endswith('D')]]+=.5
        if c[0]<-.05:d[[IDX[k] for k in IDX if k.endswith('G')]]+=.5
        w[:,int(np.argmin(d))]=1
    for i,j in enumerate(J):
        vg_=q.vertex_groups.new(name=j[0])
        for v in np.nonzero(w[:,i]>0.004)[0]:vg_.add([int(v)],float(w[v,i]),'REPLACE')
    new.append(q)
bpy.ops.object.select_all(action='DESELECT')
for q in new:q.select_set(True)
bpy.context.view_layer.objects.active=new[0];bpy.ops.object.join();ob=bpy.context.view_layer.objects.active;me=ob.data
for o in ROOT:o.hide_render=True
nt0=sum(len(p.vertices)-2 for p in me.polygons)
HI=ob.copy();HI.data=ob.data.copy();sc.collection.objects.link(HI);HI.name='haute'
if nt0>CFG['tris']:
    m=ob.modifiers.new('d','DECIMATE');m.ratio=CFG['tris']/nt0;m.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
m=ob.modifiers.new('t','TRIANGULATE');bpy.ops.object.modifier_apply(modifier='t')
me=ob.data;me.shade_smooth();me.set_sharp_from_angle(angle=rad(42))
print('TRIS',nt0,'->',len(me.polygons))

me.uv_layers.new(name='jeu');me.uv_layers.active=me.uv_layers['jeu'];bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=rad(66),island_margin=.0015,area_weight=.3);bpy.ops.object.mode_set(mode='OBJECT')
mats=[s.material for s in HI.material_slots];glowm=[bool(m) and m.name.split('.')[0] in GLOW for m in mats]
# ======== export Godot : squelette, textures PBR, animations, .glb
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.render.bake.margin=8;sc.world=sc.world or bpy.data.worlds.new('w')
CIB=bpy.data.materials.new('cible');CIB.use_nodes=True;TX=CFG['tex'];allm=set(x for x in mats if x)
for m in allm:
    for n in m.node_tree.nodes:
        if n.type=='UVMAP' and 'UVMap' in ob.data.uv_layers:n.uv_map='UVMap'
ob.data.uv_layers.active=ob.data.uv_layers['jeu'];ob.data.uv_layers['jeu'].active_render=True
def passe(sock,nm,sam,cs='Non-Color'):
    img=bpy.data.images.new(nm,TX,TX);img.colorspace_settings.name=cs
    for m in allm:
        nt=m.node_tree;N_=nt.nodes;p=N_['Principled BSDF'];out=[n for n in N_ if n.type=='OUTPUT_MATERIAL'][0];em=N_.new('ShaderNodeEmission')
        if sock:
            s=p.inputs[sock]
            if s.links:nt.links.new(s.links[0].from_socket,em.inputs[0])
            elif sock=='Base Color':em.inputs[0].default_value=s.default_value
            else:v=s.default_value;em.inputs[0].default_value=(v,v,v,1)
            nt.links.new(em.outputs[0],out.inputs[0])
        else:nt.links.new(p.outputs[0],out.inputs[0])
    idg=[p.material_index for p in ob.data.polygons];anc=list(ob.data.materials);ob.data.materials.clear();ob.data.materials.append(CIB)
    t=CIB.node_tree.nodes.new('ShaderNodeTexImage');t.image=img;[setattr(x,'select',False) for x in CIB.node_tree.nodes];t.select=True;CIB.node_tree.nodes.active=t
    sc.cycles.samples=sam;bpy.ops.object.select_all(action='DESELECT');HI.hide_render=False;HI.select_set(True);ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.ops.object.bake(type='EMIT' if sock else 'AO',use_selected_to_active=True,cage_extrusion=CFG.get('cage',.02),max_ray_distance=CFG.get('cage',.02)*2.5)
    ob.data.materials.clear();[ob.data.materials.append(m) for m in anc];ob.data.polygons.foreach_set('material_index',idg);return np.array(img.pixels[:],dtype='f4').reshape(TX,TX,4)[:,:,:3]
col=passe('Base Color','a',10,'sRGB');ro=passe('Roughness','b',4)[:,:,:1];me_=passe('Metallic','c',4)[:,:,:1];ao=passe(None,'d',12)[:,:,:1]
sv=lambda a,f,q:Image.fromarray((np.clip(a,0,1)[::-1]*255).astype('uint8')).save(f,quality=q)
sv(col*(.62+.38*ao),f'{DIR}/glb/{OUT}_c.jpg',90);sv(np.concatenate([ao,np.clip(ro,.18,1),me_*.85],2),f'{DIR}/glb/{OUT}_orm.jpg',88)
for l in [l for l in ob.data.uv_layers if l.name!='jeu']:
    ob.data.uv_layers.remove(ob.data.uv_layers[l.name])
def matg(nm,glow):
    m=bpy.data.materials.new(nm);m.use_nodes=True;nt=m.node_tree;p=nt.nodes['Principled BSDF'];t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f'{DIR}/glb/{OUT}_c.jpg');nt.links.new(t.outputs[0],p.inputs['Base Color'])
    o=nt.nodes.new('ShaderNodeTexImage');o.image=bpy.data.images.load(f'{DIR}/glb/{OUT}_orm.jpg');o.image.colorspace_settings.name='Non-Color';s=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(o.outputs[0],s.inputs[0]);nt.links.new(s.outputs[1],p.inputs['Roughness']);nt.links.new(s.outputs[2],p.inputs['Metallic'])
    if glow:nt.links.new(t.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=CFG.get('glow',2.5)
    return m
MA=[matg(OUT,False),matg(OUT+'_lum',True)];idx_=[1 if glowm[p.material_index] else 0 for p in ob.data.polygons]
ob.data.materials.clear()
for m in MA:ob.data.materials.append(m)
ob.data.polygons.foreach_set('material_index',idx_);ob.name=OUT
if CFG.get('frame'):
    MF=Matrix((tuple(gs),tuple(-gu*0+g),tuple(gu))).to_4x4();ob.data.transform(MF@Matrix.Translation(-G));ob.data.transform(Matrix.Scale(-1,4,(0,1,0)) if 0 else Matrix.Rotation(0,4,'X'))
exp=[ob]
if not CFG.get('static') and not CFG.get('frame'):
    ar=bpy.data.armatures.new('Squelette');AR=bpy.data.objects.new('Squelette',ar);sc.collection.objects.link(AR);bpy.context.view_layer.objects.active=AR;bpy.ops.object.select_all(action='DESELECT');AR.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
    for i,j in enumerate(J):e=ar.edit_bones.new(j[0]);e.head=j[2];e.tail=ends[j[0]]
    for j in J:
        if j[1]>=0:ar.edit_bones[j[0]].parent=ar.edit_bones[J[j[1]][0]]
    bpy.ops.object.mode_set(mode='OBJECT');m=ob.modifiers.new('sq','ARMATURE');m.object=AR;ob.parent=AR;exp.append(AR)
    C3=Matrix(((1,0,0),(0,0,-1),(0,1,0)));RB={b.name:b.matrix_local.to_3x3() for b in ar.bones}
    def pose(d,f,dy=0):
        for b in AR.pose.bones:
            r=d.get(b.name,(0,0,0));q3=Matrix.Rotation(r[0],3,'X')@Matrix.Rotation(r[1],3,'Y')@Matrix.Rotation(r[2],3,'Z');qb=C3@q3@C3.inverted();R=RB[b.name];b.rotation_mode='QUATERNION';b.rotation_quaternion=(R.inverted()@qb@R).to_quaternion();b.keyframe_insert('rotation_quaternion',frame=f)
        if 'bassin' in AR.pose.bones:b=AR.pose.bones['bassin'];b.location=RB['bassin'].inverted()@V((0,0,dy));b.keyframe_insert('location',frame=f)
    def cyc(a,v,t,lean):
        s,c=sin(a),cos(a);k=v*.85;br=sin(t*2*pi)
        return {'cuisseG':(-s*k,0,0),'cuisseD':(s*k,0,0),'tibiaG':(max(0,c)*k*1.5,0,0),'tibiaD':(max(0,-c)*k*1.5,0,0),'piedG':(s*k*.4,0,0),'piedD':(-s*k*.4,0,0),'bassin':(0,s*.12*v,0),'buste':(lean*v+br*.025,-s*.16*v,0),'tete':(-lean*v*.7+br*.015,CFG.get('ty',0),0),'brasG':(s*.55*v,0,0),'brasD':(br*.03,0,0),'avantG':(-.25*v,0,0)},abs(c)*.05*v-.02*v
    AR.animation_data_create()
    def act(nm,n,fn,step=2):
        a=bpy.data.actions.new(nm);AR.animation_data.action=a
        for f in list(range(0,n,step))+[n]:d,dy=fn(f/n);pose(d,f,dy)
        t=AR.animation_data.nla_tracks.new();t.name=nm;s=t.strips.new(nm,0,a);s.name=nm;AR.animation_data.action=None
    ln=CFG.get('lean',.2)
    if 0:
        act('repos',60,lambda t:cyc(0,0,t,0),4);act('course',CFG.get('cyc',20),lambda t:cyc(t*2*pi,1,t*2,ln),1)
        def att(t):
            d,y=cyc(0,.15,0,ln);w=min(1,t/.42) if t<.42 else max(0,1-(t-.42)/.28);d['brasG']=(-2.3*w+.2,0,.3*w);d['avantG']=(-.5*w,0,0);d['buste']=(.35*(1-w)*(t>.42)+.05,.3*w-.35*(1-w)*(t>.42),0);return d,y
        def tir(t):
            d,y=cyc(0,0,0,0);w=max(0,1-t*1.6);d['brasD']=(-.30*w,0,0);d['buste']=(-.10*w,0,0);return d,y
        def mort(t):
            h=min(1,t*1.5)**2;return {'cuisseG':(-1.1*h,0,0),'cuisseD':(-.7*h,0,0),'tibiaG':(1.7*h,0,0),'tibiaD':(1.5*h,0,0),'buste':(.5*h,.2*h,0),'tete':(.4*h,0,0),'brasG':(.6*h,0,0),'brasD':(.5*h,0,0),'bassin':(-1.35*max(0,min(1,(t-.2)/.6))**2,0,0)},-.32*h-.42*max(0,min(1,(t-.2)/.6))**2
        act('lame',24,att,1);act('tir',12,tir,1);act('mort',40,mort,2)
    pose({},0);sc.frame_set(0)
sc.render.fps=30;bpy.ops.object.select_all(action='DESELECT')
for o in exp:o.select_set(True)
bpy.context.view_layer.objects.active=exp[-1]
bpy.ops.export_scene.gltf(filepath=f'{DIR}/glb/{OUT}.glb',export_format='GLB',use_selection=True,export_animations=len(exp)>1,export_animation_mode='NLA_TRACKS' if len(exp)>1 else 'ACTIONS',export_image_format='JPEG',export_yup=True,export_apply=False)
import os;print('GLB',OUT,len(ob.data.polygons),'tris',os.path.getsize(f'{DIR}/glb/{OUT}.glb')//1000,'ko',[a.name for a in bpy.data.actions])
