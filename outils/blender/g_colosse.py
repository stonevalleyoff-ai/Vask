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
# ======== le colosse de verre, version bête : épaules énormes, gueule ouverte, croûte de verre brisé. Avant = -Y. x>0 = sa gauche
c_=Champ((0,-1.55,-.02),(1.50,1.25,2.80),.0165)
# tronc : bosse haute, taille creuse
c_.ell((0,.54,1.06),(.32,.32,.31),.1);c_.ell((0,.24,1.18),(.35,.42,.33),.14);c_.ell((0,-.14,1.52),(.60,.48,.50),.15);c_.ell((0,.06,1.96),(.58,.45,.34),.14)
c_.cap((0,-.18,1.90),(0,-.74,1.74),.34,.21,.10);c_.cap((.16,-.10,2.10),(.62,-.16,1.92),.21,.21,.12)
c_.ell((.25,-.54,1.44),(.27,.15,.21),.04);c_.cap((.54,0,1.66),(.28,.42,1.18),.25,.16,.09);c_.ell((.20,.74,1.00),(.19,.19,.24),.07)
for i in range(4):c_.cap((.40-.03*i,-.30+.03*i,1.24-.075*i),(.16,-.36+.05*i,1.18-.075*i),.035,.030,.035)     # côtes
# bras géants
c_.ell((.76,-.22,1.74),(.36,.38,.39),.10);c_.cap((.84,-.24,1.62),(.97,-.24,1.02),.23,.165,.06);c_.ell((.88,-.42,1.36),(.15,.14,.25),.045);c_.ell((.95,-.05,1.32),(.16,.16,.29),.045)
c_.cap((.97,-.26,1.0),(.89,-.64,.38),.20,.165,.07);c_.ell((1.03,-.36,.80),(.23,.23,.31),.07);c_.ell((.88,-.48,.72),(.15,.16,.25),.05);c_.cap((1.10,-.30,.98),(.98,-.60,.46),.06,.045,.04)
# mains : appui sur les phalanges, pouce vers l'intérieur
c_.cap((.89,-.64,.38),(.875,-.76,.21),.165,.165,.05,((0,1,.6),.86))
for i in range(4):
    x=.745+.092*i;y=-.85-.025*(1.5-abs(i-1.5));c_.cap((x,y+.09,.24),(x,y-.06,.13),.070,.068,.022);c_.cap((x,y-.06,.115),(x,y+.045,.056),.064,.052,.018)
c_.cap((.75,-.69,.26),(.645,-.80,.13),.068,.055,.03);c_.cap((.645,-.80,.13),(.64,-.89,.07),.052,.042,.02)
# jambes ramassées
c_.cap((.29,.54,1.00),(.52,.22,.62),.27,.185,.10);c_.cap((.52,.24,.60),(.50,.60,.20),.17,.105,.06);c_.ell((.52,.45,.44),(.13,.15,.2),.05)
c_.cap((.50,.62,.12),(.52,.24,.085),.115,.105,.05,((0,0,1),.8))
for i in range(4):x=.465+.066*i;c_.cap((x,.20,.078),(x+.014*(i-1),.06+.02*i,.048),.047,.037,.015)
c_.cap((.41,.44,.08),(.29,.23,.055),.062,.047,.03)
# tête : basse, projetée en avant, gueule ouverte
c_.ell((0,-.86,1.79),(.20,.25,.185),.09);c_.cap((0,-.60,2.00),(0,-1.00,1.95),.075,.050,.07);c_.ell((.165,-.80,1.83),(.09,.15,.13),.06)
c_.cap((.022,-1.128,1.862),(.150,-1.075,1.905),.052,.056,.020);c_.cap((.150,-1.075,1.905),(.235,-.96,1.955),.056,.040,.025);c_.ell((.185,-.98,1.745),(.080,.125,.085),.045)
MU=lambda y:-1.03+(y+1.03)*.56 if y<-1.03 else y                 # museau raccourci
c_.cap((0,-.98,1.735),(0,-1.150,1.700),.158,.140,.05,((0,0,1),.80));c_.ell((0,-1.262,1.752),(.092,.045,.050),.03)
for i in range(3):c_.cap((.045+.012*i,-1.12-.030*i,1.838-.028*i),(.142-.004*i,-1.12-.030*i,1.750-.018*i),.022,.018,.016)                  # babines retroussées
c_.cap((.165,-.86,1.60),(.100,-1.115,1.440),.074,.058,.04);c_.cap((0,-1.150,1.432),(.100,-1.115,1.440),.060,.058,.03);c_.ell((0,-.96,1.475),(.14,.18,.050),.05);c_.cap((.185,-.84,1.70),(.165,-.88,1.58),.080,.074,.04)
c_.ell((0,-1.10,1.562),(.114,.180,.064),.018,op='-');c_.ell((.100,-1.112,1.838),(.050,.052,.026),.014,op='-');c_.ell((.043,-1.302,1.752),(.023,.024,.018),.010,op='-')
c_.cap((0,-.90,1.500),(0,-1.09,1.494),.066,.050,.015,((0,0,1),.45))                    # langue
c_.cap((.215,-.76,1.90),(.285,-.70,1.96),.050,.022,.03,((0,1,0),.5))                    # oreilles
c_.bruit(.0095,.085,1);c_.bruit(.0040,.035,2)
def peau_c(P,N):
    x=np.abs(P[:,0]);y,z=P[:,1],P[:,2];b=bru(P,.16)*.6+bru(P,.05)*.4;base=mel(np.tile((.095,.066,.058),(len(P),1)),(.050,.040,.044),pas_(.35,.7,b))
    face=pas_(-.92,-1.04,y)*pas_(1.36,1.42,z);base=mel(base,(.055,.044,.052),face*.9);base=mel(base,(.135,.100,.105),face*pas_(.48,.75,b)*.7)
    gueule=pas_(.122,.100,x)*pas_(-.90,-.97,y)*pas_(1.462,1.485,z)*pas_(1.635,1.615,z);base=mel(base,(.20,.020,.022),gueule);base=mel(base,(.42,.10,.10),gueule*pas_(1.525,1.505,z)*pas_(.06,.045,x))
    pau=pas_(.30,.05,z);base=mel(base,(.085,.070,.066),pau*.8);return mel(base,(.40,.24,.115),pas_(.45,.9,N[:,2])*pas_(.45,.7,b)*pas_(.9,.2,z)*.5)
T_=lambda t=None:None
corps=c_.maille('bras','peau',peau_c,2,tordu=.055)
# yeux enfoncés, crocs, défenses : la droite est cassée
for s in(1,-1):ball((s*.096,-1.090,1.830),.029,'noir');ball((s*.099,-1.102,1.829),.0205,'ambre');ball((s*.100,-1.1205,1.828),.0070,'noir',(.42,1,1.5))
for s in(1,-1):
    eclat((s*.088,-1.190,1.640),(s*.12,-.18,-1),.160,.027,'corne',5,'croc',.25);eclat((s*.108,-1.130,1.470),(s*.45,-.35,1),.235 if s>0 else .095,.034 if s>0 else .036,'corne',6,'croc',.2)
    for i in range(3):
        eclat((s*(.112+.007*i),-1.120+.070*i,1.632-.002*i),(s*.10,0,-1),(.060,.070,.048)[i],.016,'corne',4,'dent',.3);eclat((s*(.118+.012*i),-1.060+.066*i,1.490+.010*i),(s*.10,-.05,1),(.062,.048,.058)[i],.016,'corne',4,'dent',.3)
    for x in(.020,.056):eclat((s*x,-1.232,1.640),(0,-.1,-1),.046,.0135,'corne',4,'dent',.3);eclat((s*x,-1.180,1.478),(0,-.15,1),.042,.0135,'corne',4,'dent',.3)
def griffes():
    for i in range(4):x=.465+.066*i+.014*(i-1);eclat((x,.04+.02*i,.050),(0,-1,-.30),.115,.024,'corne',5,'ongle',.25)
    for i in range(4):x=.745+.092*i;eclat((x,-.90,.115),(.05*(i-1.5),-1,-.42),.165,.030,'verreclair',5,'ongle',.22)
    eclat((.64,-.92,.068),(-.2,-1,-.25),.10,.024,'verreclair',5,'ongle',.25)
sym(griffes)
# croûte de verre : énorme sur le bras droit et la bosse, en lambeaux ailleurs. Rien n'est symétrique
def dens(P,N):
    x,y,z=P.T;b=bru(P+11,.26);d=.0*x
    d=np.maximum(d,pas_(1.62,1.90,z)*pas_(-.62,-.38,y)*1.1)                                     # bosse
    d=np.maximum(d,pas_(-.52,-.70,x)*pas_(.42,.58,z)*1.15)                                       # bras droit entier
    d=np.maximum(d,pas_(.60,.76,x)*pas_(1.28,1.46,z)*1.0);d=np.maximum(d,pas_(.80,.92,x)*pas_(1.02,.90,z)*pas_(.44,.54,z)*.92)   # épaule et avant-bras gauches
    d=np.maximum(d,pas_(-.25,-.42,y)*pas_(1.02,1.16,z)*pas_(1.86,1.70,z)*pas_(-1.0,-.92,y)*pas_(.75,.62,np.abs(x))*.90)            # poitrail
    d=np.maximum(d,pas_(.30,.44,np.abs(x))*pas_(.50,.62,z)*pas_(1.05,.95,z)*pas_(.05,.15,y)*.80);d=np.maximum(d,pas_(.25,.45,y)*pas_(1.2,1.4,z)*.95)
    return d*pas_(-1.0,-.90,y)*pas_(.22,.52,b+.16)
def tail(P):
    x,y,z=P.T;return .070+.115*pas_(.35,.75,bru(P+5,.34))+.085*pas_(1.7,1.95,z)*pas_(-.55,-.2,y)+.050*pas_(-.6,-.85,x)
CS,CR,OUV,CNO=croute(c_,corps,dens,tail,graine=4,jeu=.036,plaies=.085)
def lueur(P,N):
    """chair à vif : fentes entre les dalles, et cases sans verre"""
    a=np.stack([np.linalg.norm(P-c,axis=1)/r for c,r in zip(CS,CR)],1);o=np.argsort(a,1)[:,:2];d1=np.take_along_axis(a,o[:,:1],1)[:,0];d2=np.take_along_axis(a,o[:,1:],1)[:,0];r1=CR[o[:,0]]
    ec=(d2-d1)*r1;fente=pas_(.062,.032,ec)*pas_(1.22,.98,d1)*pas_(-1.02,-.94,P[:,1]);plaie=OUV[o[:,0]]*pas_(1.0,.62,d1);return np.maximum(fente*pas_(.050,.008,ec),plaie*(.35+.65*pas_(.35,.65,bru(P,.05)))),np.maximum(fente,plaie),pas_(1.9,1.2,d1)
def peau_f(P,N):
    v,z_,pr=lueur(P,N);c=peau_c(P,N);c=mel(c,(.050,.115,.110),pr*pas_(.4,.7,bru(P,.06))*.6);c=mel(c,(.115,.012,.014),z_);v=v*(.30+.70*pas_(.35,.68,bru(P,.035)));c=mel(c,(.90,.10,.018),v);return np.concatenate([c,(v*.5)[:,None]],1)
corps.data.color_attributes.remove(corps.data.color_attributes['teinte']);peindre(corps,peau_f)
# éclats qui percent la croûte : gerbes désordonnées, penchées vers l'arrière
q_=random.Random(12)
for c,n,b in CROUTE:
    if q_.random()<(.62 if c.z>1.75 else .34):
        g=sum((p-c).length for p in b)/len(b)
        for _ in range(q_.randint(1,4)):
            haut=max(0,min(1,(c.z-1.35)/.6));l=q_.uniform(.10,.26)+haut*q_.choice((.0,.10,.22,.46));d=n*q_.uniform(.7,1.2)+V((q_.uniform(-.55,.55),.35+q_.uniform(-.25,.55),q_.uniform(-.1,.7)));o=c+V((q_.uniform(-g,g)*.6,q_.uniform(-g,g)*.6,0));p,nn=touche(c_,o+n*.35,-n)
            if p is not None:eclat(p,d,l,.028+l*.13*q_.uniform(.7,1.3),'verre' if q_.random()<.66 else 'verreclair',q_.choice((4,5,6)),plat=q_.uniform(.45,.9))
# masque de verre brisé sur l'œil droit, éclats de front
for o,l,w,d in(((-.17,-1.03,1.955),.15,.045,(-.6,-.1,1)),((-.10,-1.07,1.945),.20,.040,(-.1,.05,1)),((-.21,-.94,1.86),.12,.050,(-1,.2,.35)),((-.05,-1.0,1.99),.13,.035,(.1,.3,1)),((-.17,-1.05,1.77),.09,.040,(-1,-.5,-.1)),((.06,-.86,2.03),.16,.036,(.2,.6,1)),((.17,-.99,1.965),.07,.026,(.5,.1,1))):eclat(o,d,l,w,'verre',5)
# fourrure : crinière, avant-bras, flancs, cuisses ; longue, épaisse, en désordre
FO,BR,GR=(.040,.030,.032),(.125,.078,.055),(.30,.255,.225)
CC=np.array([c for c,_,_ in CROUTE])
def poils():
    q=random.Random(21)
    def pose_(o,d,sens,l0,l1,w0,w1,le,cl,marge=.075):
        p,n=touche(c_,o,d)
        if p is None or (p.y<-.98 and p.z>1.40):return
        if np.linalg.norm(CC-np.array(p),axis=1).min()<marge:return
        s_=V(sens)+V((q.uniform(-.28,.28),q.uniform(-.28,.28),q.uniform(-.2,.2)));touffe(p,n,s_,q.uniform(l0,l1),q.uniform(w0,w1)*1.25,mel(np.array([FO]),cl,np.array([q.random()**1.4]))[0],leve=q.uniform(*le),racine=peau_c)
    for s in(1,-1):
        for _ in range(85):pose_((s*q.uniform(.02,.42),q.uniform(-.98,-.42),2.6),(0,0,-1),(s*.35,.75,-.35),.26,.44,.042,.066,(.12,.34),GR if q.random()<.35 else BR)      # crinière
        for _ in range(70):pose_((s*1.7,q.uniform(-1.0,-.40),q.uniform(1.42,2.02)),(-s,0,0),(0,.45,-1),.24,.40,.040,.062,(.08,.26),BR)                                   # cou
        for _ in range(42):pose_((s*q.uniform(.0,.24),-1.6,q.uniform(1.16,1.50)),(0,1,0),(s*.1,0,-1),.20,.34,.036,.054,(.06,.18),BR,.10)                                    # barbe et poitrail
        for _ in range(100):pose_((s*1.7,q.uniform(-.75,.10),q.uniform(.44,1.32)),(-s,0,0),(0,.55,-.85),.20,.38,.034,.056,(.06,.24),BR)                                     # bras
        for _ in range(34):pose_((s*q.uniform(.72,1.1),.9,q.uniform(.5,1.3)),(0,-1,0),(0,.5,-1),.24,.42,.038,.058,(.12,.32),BR)
        for _ in range(80):pose_((s*1.4,q.uniform(-.1,.95),q.uniform(.45,1.55)),(-s,0,0),(0,.35,-1),.18,.32,.034,.052,(.05,.18),BR)                                          # flancs, cuisses
        for _ in range(42):pose_((s*q.uniform(.03,.42),1.6,q.uniform(.80,1.75)),(0,-1,0),(0,.15,-1),.20,.34,.038,.056,(.06,.2),GR if q.random()<.4 else BR)
        for _ in range(26):pose_((s*q.uniform(.05,.45),q.uniform(.1,.7),2.6),(0,0,-1),(s*.2,1,-.2),.22,.36,.040,.060,(.10,.26),GR)
poils()
# points sensibles : la chair visible, échantillonnée
def points_faibles():
    me=corps.data;n=len(me.vertices);P=np.zeros(n*3);me.vertices.foreach_get('co',P);P=P.reshape(-1,3);N=np.zeros(n*3);me.vertices.foreach_get('normal',N);N=N.reshape(-1,3);v,z_,_=lueur(P,N);i=np.nonzero(z_>.6)[0];np.random.default_rng(0).shuffle(i);S=[];M_=[]
    for k in i:
        if not S or np.linalg.norm(np.array(S)-P[k],axis=1).min()>.13:S.append(P[k]);M_.append(N[k])
    return S,M_
JJ=[('bassin',-1,(0,.52,1.06)),('ventre',0,(0,.22,1.2)),('buste',1,(0,-.1,1.52)),('cou',2,(0,-.42,1.86)),('tete',3,(0,-.76,1.78)),('machoire',4,(0,-.86,1.62))]
for s,q in(('G',1),('D',-1)):
    b=len(JJ);JJ+=[('epaule'+s,2,(q*.62,-.2,1.78)),('bras'+s,b,(q*.82,-.24,1.64)),('avant'+s,b+1,(q*.97,-.25,1.02)),('main'+s,b+2,(q*.89,-.64,.36)),('cuisse'+s,0,(q*.29,.54,1.0)),('tibia'+s,b+4,(q*.52,.23,.61)),('pied'+s,b+5,(q*.50,.62,.16))]
FIN={'tete':(0,-1.18,1.76),'machoire':(0,-1.15,1.44)}
# ======== export jeu : squelette, poids, dépliage, texture, binaire
import numpy as np,json,base64,bmesh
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
ends.update(globals().get('FIN',{}))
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
            aisselle=max(0,min(1,(.70-abs(p[0]))/.10))*(1 if p[2]<1.66 else 0)
            for k in IDX:
                if k[:4] in('bras','avan','main'):d[IDX[k]]+=.6*aisselle
                if k[:6]=='epaule':d[IDX[k]]+=.12*aisselle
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
# chaque matière a son budget : la peau s'allège beaucoup, le verre et le poil presque pas
bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.quads_convert_to_tris();bpy.ops.object.mode_set(mode='OBJECT');me=ob.data
for nm,but in CFG['budget'].items():
    im=[k for k,sl in enumerate(ob.material_slots) if sl.material and sl.material.name.split('.')[0]==nm]
    n=sum(len(p.vertices)-2 for p in me.polygons if p.material_index in im)
    if n<=but:print(nm,n);continue
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_mode(type='FACE');bpy.ops.mesh.select_all(action='DESELECT');bpy.ops.object.mode_set(mode='OBJECT')
    me=ob.data;me.polygons.foreach_set('select',[p.material_index in im for p in me.polygons]);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.decimate(ratio=but/n);bpy.ops.object.mode_set(mode='OBJECT');me=ob.data;print(nm,n,'->',sum(len(p.vertices)-2 for p in me.polygons if p.material_index in im))
m=ob.modifiers.new('t','TRIANGULATE');bpy.ops.object.modifier_apply(modifier='t')
me=ob.data;me.shade_smooth();me.set_sharp_from_angle(angle=rad(42))
pe=[k for k,sl in enumerate(ob.material_slots) if sl.material and sl.material.name.split('.')[0]=='peau'];ek=np.array(me.edge_keys);cle={tuple(e):i for i,e in enumerate(me.edge_keys)}
for p in me.polygons:
    if p.material_index in pe:
        for e in p.edge_keys:me.edges[cle[e]].use_edge_sharp=False                 # la peau reste lisse, seul le verre a des arêtes
print('TRIS',nt0,'->',len(me.polygons))

me.uv_layers.new(name='jeu');me.uv_layers.active=me.uv_layers['jeu']
# trois familles : la peau (cuite depuis la sculpture), le verre (cuit sur lui-même, net), le poil et la corne (couleur par sommet)
NM=[sl.material.name.split('.')[0] if sl.material else '' for sl in ob.material_slots];FAM=lambda k:0 if NM[k]=='peau' else 1 if NM[k]=='cristal' else 2
COUPE=.36                                                                 # part de la planche laissée à la peau
for fam,(y0,y1) in((0,(0,COUPE-.004)),(1,(COUPE+.004,1))):
    me=ob.data;me.polygons.foreach_set('select',[FAM(p.material_index)==fam for p in me.polygons])
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_mode(type='FACE');bpy.ops.object.mode_set(mode='OBJECT');me=ob.data;me.polygons.foreach_set('select',[FAM(p.material_index)==fam for p in me.polygons])
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.uv.smart_project(angle_limit=rad(66 if fam==0 else 50),island_margin=.0012,area_weight=.3);bpy.ops.object.mode_set(mode='OBJECT');me=ob.data
    U=me.uv_layers['jeu'].data
    for p in me.polygons:
        if FAM(p.material_index)==fam:
            for l in p.loop_indices:U[l].uv[1]=y0+U[l].uv[1]*(y1-y0)
for p in me.polygons:
    if FAM(p.material_index)==2:
        for l in p.loop_indices:me.uv_layers['jeu'].data[l].uv=(0,0)
def part(src,fam,nom):
    o=src.copy();o.data=src.data.copy();sc.collection.objects.link(o);o.name=nom;b=bmesh.new();b.from_mesh(o.data);bmesh.ops.delete(b,geom=[f for f in b.faces if FAM(f.material_index)!=fam],context='FACES');b.to_mesh(o.data);b.free();return o
HV=part(ob,1,'verre_net');HR=part(HI,2,'reste');HP=part(HI,0,'peau_haute')
mats=[s.material for s in HI.material_slots];glowm=[bool(m) and m.name.split('.')[0] in GLOW for m in mats]
# ======== export Godot : squelette, textures PBR, animations, .glb
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.render.bake.margin=4;sc.world=sc.world or bpy.data.worlds.new('w')
CIB=bpy.data.materials.new('cible');CIB.use_nodes=True;TX=CFG['tex'];allm=set(x for x in mats if x)
for m in allm:
    for n in m.node_tree.nodes:
        if n.type=='UVMAP' and 'UVMap' in ob.data.uv_layers:n.uv_map='UVMap'
for o in(ob,HV):o.data.uv_layers.active=o.data.uv_layers['jeu'];o.data.uv_layers['jeu'].active_render=True
HI.hide_render=True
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
    sc.cycles.samples=sam;bpy.ops.object.select_all(action='DESELECT');HP.select_set(True);ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.ops.object.bake(type='EMIT' if sock else 'AO',use_selected_to_active=True,cage_extrusion=CFG.get('cage',.02),max_ray_distance=CFG.get('cage',.02)*2.5)
    ob.data.materials.clear();[ob.data.materials.append(m) for m in anc];ob.data.polygons.foreach_set('material_index',idg);A1=np.array(img.pixels[:],dtype='f4').reshape(TX,TX,4)[:,:,:3]
    # le verre se cuit sur lui-même : arêtes franches, aucune couleur volée au voisin
    im2=bpy.data.images.new(nm+'v',TX,TX);im2.colorspace_settings.name=cs
    for m in allm:
        t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=im2;[setattr(x,'select',False) for x in m.node_tree.nodes];t.select=True;m.node_tree.nodes.active=t
    ob.hide_render=True;bpy.ops.object.select_all(action='DESELECT');HV.select_set(True);bpy.context.view_layer.objects.active=HV
    bpy.ops.object.bake(type='EMIT' if sock else 'AO',use_selected_to_active=False);ob.hide_render=False
    A2=np.array(im2.pixels[:],dtype='f4').reshape(TX,TX,4)[:,:,:3];k=int(COUPE*TX);A1[k:]=A2[k:];return A1
col=passe('Base Color','a',10,'sRGB');ro=passe('Roughness','b',4)[:,:,:1];me_=passe('Metallic','c',4)[:,:,:1];ao=passe(None,'d',12)[:,:,:1]
sv=lambda a,f,q:Image.fromarray((np.clip(a,0,1)[::-1]*255).astype('uint8')).save(f,quality=q)
sv(col*(.62+.38*ao),f'{DIR}/glb/{OUT}_c.jpg',90);sv(np.concatenate([ao,np.clip(ro,.18,1),me_*.85],2),f'{DIR}/glb/{OUT}_orm.jpg',88)
me=ob.data;CS_={'corne':(.52,.43,.29,1),'noir':(.012,.011,.013,1),'ambre':(1,.52,.06,1)};nc=np.zeros(len(me.vertices)*4,'f4');me.color_attributes['teinte'].data.foreach_get('color',nc);nc=nc.reshape(-1,4)
ca=me.color_attributes.new('jeu_c','BYTE_COLOR','CORNER');cz=np.ones((len(me.loops),4),'f4');lv=np.zeros(len(me.loops),'i4');me.loops.foreach_get('vertex_index',lv)
PZ=np.zeros(len(me.vertices)*3);me.vertices.foreach_get('co',PZ);bz=.86+.28*bru(PZ.reshape(-1,3),.05)
for p in me.polygons:
    if FAM(p.material_index)==2:
        n_=NM[p.material_index];li=list(p.loop_indices);cz[li,:3]=(nc[lv[li],:3]*bz[lv[li],None] if n_=='poil' else np.array(CS_.get(n_,(.3,.25,.2,1)))[:3]*bz[lv[li],None])
ca.data.foreach_set('color',np.clip(cz,0,1).ravel())
for a_ in [a.name for a in me.color_attributes if a.name!='jeu_c']:me.color_attributes.remove(me.color_attributes[a_])
me.color_attributes.active_color=me.color_attributes['jeu_c'];me.color_attributes.render_color_index=0
for l in [l for l in ob.data.uv_layers if l.name!='jeu']:
    ob.data.uv_layers.remove(ob.data.uv_layers[l.name])
def matg(nm,glow):
    m=bpy.data.materials.new(nm);m.use_nodes=True;nt=m.node_tree;p=nt.nodes['Principled BSDF'];t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f'{DIR}/glb/{OUT}_c.jpg');nt.links.new(t.outputs[0],p.inputs['Base Color'])
    o=nt.nodes.new('ShaderNodeTexImage');o.image=bpy.data.images.load(f'{DIR}/glb/{OUT}_orm.jpg');o.image.colorspace_settings.name='Non-Color';s=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(o.outputs[0],s.inputs[0]);nt.links.new(s.outputs[1],p.inputs['Roughness']);nt.links.new(s.outputs[2],p.inputs['Metallic'])
    if glow:nt.links.new(t.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=CFG.get('glow',2.5)
    return m
MS=bpy.data.materials.new(OUT+'_poil');MS.use_nodes=True;p_=MS.node_tree.nodes['Principled BSDF'];p_.inputs['Roughness'].default_value=.78;vc=MS.node_tree.nodes.new('ShaderNodeVertexColor');vc.layer_name='jeu_c';MS.node_tree.links.new(vc.outputs[0],p_.inputs['Base Color'])
MA=[matg(OUT,False),MS];idx_=[1 if FAM(p.material_index)==2 else 0 for p in ob.data.polygons]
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
bpy.ops.export_scene.gltf(filepath=f'{DIR}/glb/{OUT}.glb',export_format='GLB',use_selection=True,export_animations=len(exp)>1,export_animation_mode='NLA_TRACKS' if len(exp)>1 else 'ACTIONS',export_image_format='JPEG',export_yup=True,export_apply=False,export_vertex_color='ACTIVE',export_all_vertex_colors=False)
gd_=lambda p:[round(p[0],3),round(p[2],3),round(-p[1],3)]
pf,pn=points_faibles()
json.dump(dict(plaques=[dict(c=gd_(c),n=gd_(n),p=[gd_(q) for q in b]) for c,n,b in CROUTE],fentes=[dict(c=gd_(a),n=gd_(b)) for a,b in zip(pf,pn)]),open(f'{DIR}/glb/{OUT}_plaques.json','w'))
print('fentes',len(pf))
import os;print('GLB',OUT,len(ob.data.polygons),'tris',os.path.getsize(f'{DIR}/glb/{OUT}.glb')//1000,'ko',[a.name for a in bpy.data.actions])
