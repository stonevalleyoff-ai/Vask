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
