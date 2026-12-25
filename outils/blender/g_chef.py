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
ROOT=[];TAG=[None,None]
def T_(b=None,s=None):TAG[0]=b;TAG[1]=s
def add(me,name,mt,sub=0,bev=0,solid=0,smooth=True):
    o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);me.materials.append(M[mt])
    if smooth:me.shade_smooth()
    if solid:s=o.modifiers.new('s','SOLIDIFY');s.thickness=solid;s.offset=1
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=3;b.limit_method='ANGLE';b.angle_limit=rad(32);o.modifiers.new('w','WEIGHTED_NORMAL')
    if sub:s=o.modifiers.new('u','SUBSURF');s.levels=s.render_levels=sub
    ROOT.append(o)
    if TAG[0]:o['bone']=TAG[0]
    if TAG[1]:o['sec']=TAG[1]
    return o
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
# ======== jambes
hip={1:V((.17,.02,.98)),-1:V((-.17,.03,.98))};knee={1:V((.27,-.10,.56)),-1:V((-.27,-.10,.56))};ank={1:V((.30,-.04,.17)),-1:V((-.30,-.04,.17))};toe={1:V((.12,-1,0)),-1:V((-.12,-1,0))}
for s in(1,-1):
    h,k,a=hip[s],knee[s],ank[s];t=toe[s].normalized()
    loft([(h+V((0,0,.08)),.17,.19),(h,.18,.19),(h.lerp(k,.35),.165,.175),(h.lerp(k,.6),.15,.165),(h.lerp(k,.72),.158,.17),(k+V((0,0,.05)),.125,.135),(k,.13,.14),(k.lerp(a,.25),.135,.15),(k.lerp(a,.42),.145,.155),(k.lerp(a,.55),.11,.12)],'pantalon','cloth')
    loft([(k.lerp(a,.42),.118,.128),(k.lerp(a,.48),.135,.145),(k.lerp(a,.6),.118,.13),(a+V((0,0,.02)),.112,.125),(a-V((0,0,.06)),.115,.13)],'tige','leather',sub=1)
    # chaussure cartoon, gros bout
    i_=len(ROOT);b=V((a.x,a.y,0));R=frame((0,0,1));sd=V((-t.y,t.x,0))
    pts=[(b-t*.16+V((0,0,.085)),.07,.055),(b-t*.13+V((0,0,.10)),.105,.085),(b+V((0,0,.115)),.112,.10),(b+t*.12+V((0,0,.10)),.115,.085),(b+t*.22+V((0,0,.088)),.128,.075),(b+t*.29+V((0,0,.08)),.115,.066),(b+t*.325+V((0,0,.075)),.07,.045)]
    loft(pts,'botte','leather',pw=2.4)
    v=[];oc=[(-.19,.07),(-.175,.10),(0,.112),(.14,.128),(.25,.135),(.32,.10),(.35,.045)];ol=[b+t*x+sd*w for x,w in oc]+[b+t*x-sd*w for x,w in oc[::-1]];n=len(ol)
    add(mesh([p+V((0,0,0)) for p in ol]+[p+V((0,0,.055)) for p in ol],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]),'semelle','rubber',bev=.012)
    # coque acier
    loft([(b+t*.20+V((0,0,.09)),.137,.082),(b+t*.29+V((0,0,.083)),.126,.075),(b+t*.345+V((0,0,.076)),.078,.052)],'coque','steel',pw=2.4)
    skew(i_,b,t,s,.030)
    for z in(.40,.27):lathe([(.128,0),(.138,.004),(.138,.034),(.128,.038)],'rubber',a.lerp(k,(z-.17)/.39),k-a,bev=.004)
    # genouillère + tibia
    f=(t+V((0,0,.15))).normalized()
    lathe([(.02,.075),(.08,.062),(.115,.03),(.125,-.02),(.112,-.025)],'plate',k+t*.10+V((0,0,.0)),f,n=6 if s<0 else 8,bev=.01)
    bolt(k+t*.10+f*.072,f,.022)
    ang=math.degrees(math.atan2(t.y,t.x))
    lathe([(.150,-.02),(.158,.10),(.165,.235)],'bone' if s<0 else 'plate',a+V((0,0,.05)),k-a,arc=None,n=20,bev=.006) if 0 else None
    ax=(k-a);L=ax.length;m=frame(ax,V((0,0,1)));v=[];fa=[]
    prof=[(-.06,.10,.4),(.0,.142,.9),(.12,.150,1.05),(.23,.158,1.0),(.27,.150,.65)]
    for (z,r,w) in prof:
        for j in range(9):
            an=(j/8-.5)*2*w;dv=t*cos(an)+sd*sin(an);v.append(a+V((0,0,.05))+ax.normalized()*z+dv*r)
    for i in range(4):
        for j in range(8):q=i*9+j;fa.append((q,q+1,q+10,q+9))
    add(mesh(v,fa),'tibia','rust' if s>0 else 'plate',solid=.016,bev=.006)
# ======== bassin / torse
loft([((0,.03,.88),.17,.13),((0,.02,.95),.25,.19),((0,.01,1.04),.27,.20),((0,0,1.12),.235,.185),((0,-.01,1.2),.24,.185),((0,-.02,1.32),.31,.22),((0,-.03,1.5),.35,.235),((0,-.03,1.62),.30,.20),((0,-.05,1.72),.13,.125),((0,-.10,1.80),.10,.105)],'combi','suit',n=20)
lathe([(.262,0),(.275,.006),(.275,.072),(.262,.078)],'leather',(0,.01,1.01),n=40,s=(1.03,.79,1))
box((0,-.215,1.05),(.13,.035,.10),'steel',r=(4,0,0),bev=.014);box((0,-.236,1.05),(.07,.02,.05),'rust',r=(4,0,0),bev=.008)
for x,y,w,rz in((.19,-.15,.11,38),(-.17,-.165,.10,-34),(-.265,-.03,.11,-85),(.275,.02,.12,90)):
    box((x,y,1.0),(w,.07,.13),'leather',r=(0,0,rz),bev=.018);dx,dy=sin(rad(rz)),-cos(rad(rz));box((x+dx*.012,y+dy*.012,1.05),(w+.008,.066,.05),'leather',r=(0,0,rz),bev=.012);bolt((x+dx*.047,y+dy*.047,1.04),(dx,dy,0),.011)
# pagne de tissu
def cloth(o,wv,hv,nx,nz,fold,mt,seed=0,name='tissu'):
    v=[];f=[]
    for i in range(nz+1):
        for j in range(nx+1):
            u=j/nx-.5;w=i/nz;q=sin(u*17+seed)*fold*w+sin(u*9+w*3+seed*2)*fold*.7*w;e=(random.random()-.5)*.05*(i==nz)
            v.append(V(o)+V(wv)*u*(1+.12*w)+V(hv)*(w+e)+V((0,-1,0))*q)
    for i in range(nz):
        for j in range(nx):a=i*(nx+1)+j;f.append((a,a+1,a+nx+2,a+nx+1))
    return add(mesh(v,f),name,mt,sub=2,solid=.008)
cloth((0,-.205,1.02),(.25,0,0),(.01,-.03,-.42),12,8,.022,'scarf',1);cloth((.02,.225,1.02),(.36,0,0),(0,.05,-.5),14,8,.03,'cloth',4)
# cuirasse
loft([((0,-.015,1.20),.262,.205),((0,-.02,1.23),.285,.225),((0,-.03,1.34),.345,.262),((0,-.035,1.48),.385,.28),((0,-.03,1.58),.36,.26),((0,-.03,1.635),.29,.22),((0,-.035,1.65),.24,.19)],'cuirasse','plate',n=24,pw=2.7,sub=2)
for i in range(3):lathe([(.0,0),(.262-i*.004,0),(.27-i*.004,.008),(.27-i*.004,.036),(.0,.04)],'rubber',(0,-.01,1.115+i*.038),n=40,s=(.97,.76,1),bev=.008)
# plastron avant bombé
def shell(cx,cz,w,h,y,mt,cur=.55,rx=0,sk=0,th=.02,nx=8,nz=6,nm='plaque',cut=.25):
    v=[];f=[]
    for i in range(nz+1):
        for j in range(nx+1):
            u=j/nx*2-1;t=i/nz*2-1;ww=w*(1-cut*max(0,-t)**1.5-cut*.5*max(0,t)**2);x=cx+u*ww/2+sk*t;z=cz+t*h/2;v.append((x,y+cur*(x*x)+.10*(t*t)*h+rx*t,z))
    for i in range(nz):
        for j in range(nx):a=i*(nx+1)+j;f.append((a,a+1,a+nx+2,a+nx+1))
    o=add(mesh(v,f),nm,mt,solid=th,bev=.007);o.modifiers['s'].offset=-1 if 0 else 1;return o
shell(-.02,1.47,.50,.25,-.330,'bone',cur=.75,cut=.32,th=.024)
shell(0,1.295,.34,.12,-.287,'plate',cur=.75,cut=.3)
for x,z in((-.20,1.55),(.16,1.55),(-.17,1.40),(.13,1.40)):bolt((x,-.352+.75*x*x+.004,z),(x*1.2,-1,0),.013)
_z=V((.42,-1,.22)).normalized();_x=V((0,0,1)).cross(_z).normalized();_y=_z.cross(_x);_m=Matrix((_x,_y,_z)).transposed();dec.matrix_world=Matrix.Translation(V((.47,-.06,1.565))-_m@V((.155,.155,0)))@_m.to_4x4()@Matrix.Diagonal((.31,.31,.31,1))
# réacteur poitrine latéral
lathe([(0,0),(.055,0),(.055,.03),(.04,.036),(.04,.022),(0,.022)],'steel',(.235,-.275,1.325),(.5,-1,-.1),bev=.004);lathe([(0,.0),(.036,0),(.03,.012),(0,.014)],'glow',V((.235,-.275,1.325))+V((.5,-1,-.1)).normalized()*.024,(.5,-1,-.1),bev=.002)
# sangle
sp=spline([(-.30,-.20,1.60),(-.18,-.335,1.50),(.05,-.352,1.36),(.24,-.25,1.20),(.29,-.05,1.12)],8);v=[];f=[]
for i,p in enumerate(sp):
    t=(sp[min(i+1,len(sp)-1)]-sp[max(i-1,0)]).normalized();out=V((p.x*1.3,-.35 if p.y<-.1 else -.1,0)).normalized();w=t.cross(out).normalized()*.03;v+=[p-w+out*.012,p+w+out*.012]
    if i:f.append((2*i-2,2*i-1,2*i+1,2*i))
add(mesh(v,f),'sangle','leather',solid=.012,bev=.003)
for i in(9,14,19):
    p=sp[i];out=V((p.x*1.3,-.35,0)).normalized();cyl(p+out*.045+V((.012,0,-.05)),p+out*.045+V((-.012,0,.05)),.021,'rust',n=16);cyl(p+out*.045+V((-.012,0,.05)),p+out*.045+V((-.016,0,.068)),.015,'steel',n=12)
# dos : réservoir
box((0,.285,1.44),(.36,.14,.36),'plate',bev=.03);
T_('buste')
box((0,.33,1.40),(.46,.20,.46),'plate',bev=.035)
lathe([(.125,0),(.175,.0),(.19,.012),(.19,.05),(.165,.075),(.13,.075),(.125,.06)],'rust',(0,.43,1.40),(0,1,.05),n=28,bev=.006);lathe([(0,0),(.128,0),(.115,.03),(.05,.055),(0,.058)],'glow',(0,.435,1.40),(0,1,.05),n=24,bev=0)
for i in range(4):a_=i*pi/2+pi/4;p=V((cos(a_)*.155,.455,1.40+sin(a_)*.155));box(p,(.035,.09,.10),'black',r=(0,-math.degrees(a_)+90,0),bev=.006)
for x in(-.20,.20):cyl((x,.34,1.55),(x*1.25,.42,1.98),.040,'steel');cyl((x*1.25,.42,1.98),(x*1.28,.43,2.06),.055,'black',r2=.048);hose([(x,.40,1.25),(x*1.5,.30,1.12),(x*1.3,.10,1.10)],.024)
# ======== écharpe
lo=[]
for k,(r1,z,tk,ph) in enumerate(((.20,1.665,.062,0),(.175,1.725,.055,1.4))):
    v=[];f=[];n,m=40,12
    for i in range(n):
        a=2*pi*i/n
        for j in range(m):
            b=2*pi*j/m;t=tk*(1+.16*sin(3*a+ph)+.13*sin(5*b+4*a));r=r1+t*cos(b);v.append((r*cos(a)*1.12,-.07+r*sin(a)*.92,z+t*.95*sin(b)+.028*sin(a+ph)))
    for i in range(n):
        for j in range(m):f.append((i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+(j+1)%m,i*m+(j+1)%m))
    add(mesh(v,f),'echarpe','scarf',sub=2)
o=cloth((.17,.17,1.70),(.13,.05,0),(.22,.26,-.52),8,10,.02,'scarf',2)
T_('tete')
# ======== tête nue : les chefs ne portent pas de casque
H=V((0,-.155,1.90))
# ======== visage (base MakeHuman CC0, morphée)
from mathutils.bvhtree import BVHTree
MH=DIR+'/mh/makehuman/data/'
import numpy as np
bv=[];grp={};cur=None
for l in open(MH+'3dobjs/base.obj'):
    if l.startswith('v '):bv.append([float(x) for x in l.split()[1:4]])
    elif l.startswith('g '):cur=l[2:].strip()
    elif l.startswith('f '):grp.setdefault(cur,[]).append(tuple(int(t.split('/')[0])-1 for t in l.split()[1:]))
bv=np.array(bv)
def tgt(n):
    d=np.zeros_like(bv)
    for l in open(MH+'targets/'+n+'.target'):
        if l[0]=='#' or not l.strip():continue
        a=l.split();d[int(a[0])]=[float(x) for x in a[1:4]]
    return d
W={'macrodetails/caucasian-male-young':.45,'macrodetails/caucasian-male-old':.55,'macrodetails/universal-male-young-maxmuscle-maxweight':.45,'macrodetails/universal-male-old-maxmuscle-maxweight':.45,
 'head/head-square':.75,'head/head-fat-incr':.25,'head/head-scale-horiz-incr':.45,'head/head-age-incr':.7,
 'chin/chin-bones-incr':.9,'chin/chin-width-incr':.9,'chin/chin-prominent-incr':.6,'chin/chin-height-incr':.35,'chin/chin-prognathism-incr':.35,
 'nose/nose-hump-incr':.9,'nose/nose-volume-incr':.8,'nose/nose-width2-incr':.6,'nose/nose-width3-incr':.4,
 'mouth/mouth-angles-down':.6,'mouth/mouth-scale-horiz-incr':.35,'eyebrows/eyebrows-trans-down':.6,'eyebrows/eyebrows-trans-forward':.7,'eyebrows/eyebrows-angle-down':.4,
 'neck/neck-scale-horiz-incr':.9,'neck/neck-scale-depth-incr':.7,
 'expression/units/caucasian/eyebrows-left-down':1.,'expression/units/caucasian/eyebrows-right-down':1.,'expression/units/caucasian/nose-left-elevation':.5,'expression/units/caucasian/eye-left-slit':.35,'expression/units/caucasian/eye-right-slit':.2}
for s in 'lr':W.update({f'cheek/{s}-cheek-bones-incr':.8,f'cheek/{s}-cheek-volume-decr':.2,f'eyes/{s}-eye-bag-incr':.8,f'eyes/{s}-eye-scale-decr':.25})
import os
W={k:v for k,v in W.items() if os.path.exists(MH+'targets/'+k+'.target') or print('sans',k)}
co_=bv.copy()
for k,w in W.items():co_+=tgt(k)*w
P3=np.stack([co_[:,0],-co_[:,2],co_[:,1]],1)*.1
def mask(ns,p=1.):
    m=sum(np.linalg.norm(tgt(n),axis=1) for n in ns);return np.clip(m/np.percentile(m[m>0],80),0,1)**p
lips=mask(['mouth/mouth-upperlip-volume-incr','mouth/mouth-lowerlip-volume-incr'],2.2)
nosem=mask(['nose/nose-volume-incr'],1);lid=mask(['eyes/l-eye-eyefold-down','eyes/r-eye-eyefold-down'],1.3)
eyec={}
for s in 'lr':
    ids=sorted({i for f in grp[f'helper-{s}-eye'] for i in f});q=P3[ids];eyec[s]=((q.max(0)+q.min(0))/2,(q[:,0].max()-q[:,0].min())/2)
zE=eyec['l'][0][2];body_=[f for f in grp['body'] if min(P3[list(f),2])>zE-.185 and max(abs(P3[list(f),0]))<.125]
SC=1.42;src=V((0,float(eyec['l'][0][1])+.09,zE));HP=V((0,-.20,1.985));TURN=Matrix.Rotation(rad(6),3,'X')@Matrix.Rotation(rad(0),3,'Z')
def hT(p):return HP+TURN@((V(p)-src)*SC)
def sub_mesh(faces,name):
    ids=sorted({i for f in faces for i in f});r={a:i for i,a in enumerate(ids)};return mesh([hT(P3[i]) for i in ids],[tuple(r[i] for i in f) for f in faces]),ids
me,ids=sub_mesh(body_,'tete')
zs=np.array([v.co.z for v in me.vertices]);
def attr(me,n,vals):
    a=me.attributes.new(n,'FLOAT','POINT')
    for i,v in enumerate(vals):a.data[i].value=float(v)
attr(me,'lips',lips[ids]);attr(me,'nez',nosem[ids]);attr(me,'pau',lid[ids])
EC={s:(hT(eyec[s][0]),eyec[s][1]*SC) for s in 'lr'}
E0=(EC['l'][0]+EC['r'][0])/2
# cuir chevelu
sk=[]
for v in me.vertices:
    p=v.co-E0;hl=.088-.02*abs(p.x)/.08   # ligne frontale
    d=max((p.z-hl)/.010,min((p.y-.060)/.010,(p.z-.012)/.012),min((p.y-.128)/.012,(p.z+.085)/.02))
    sk.append(max(0,min(1,d)))
attr(me,'rase',sk)
def skin():
    m=bpy.data.materials.new('peau');m.use_nodes=True;nt=m.node_tree;N=nt.nodes;L=nt.links;p=N['Principled BSDF']
    tc=N.new('ShaderNodeTexCoord')
    def at(n):a=N.new('ShaderNodeAttribute');a.attribute_name=n;return a.outputs['Fac']
    def nz(s,d=4):n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=d;L.new(tc.outputs['Object'],n.inputs['Vector']);return n.outputs[0]
    def mr(v,a,b,c=0,e=1):
        n=N.new('ShaderNodeMapRange');L.new(v,n.inputs[0]);[setattr(n.inputs[i+1],'default_value',x) for i,x in enumerate((a,b,c,e))];return n.outputs[0]
    def mix(f,a,b):
        n=N.new('ShaderNodeMix');n.data_type='RGBA';L.new(f,n.inputs[0])
        for i,v in((6,a),(7,b)):
            if isinstance(v,tuple):n.inputs[i].default_value=(*v,1)
            else:L.new(v,n.inputs[i])
        return n.outputs[2]
    c=mix(mr(nz(16),.3,.7),(.47,.205,.135),(.56,.27,.185));c=mix(mr(nz(150,2),.62,.75,0,.35),c,(.30,.12,.07))
    c=mix(mr(at('nez'),0,1,0,.35),c,(.50,.17,.11));c=mix(mr(at('pau'),0,1,0,.45),c,(.17,.065,.05));c=mix(mr(at('lips'),.12,.6,0,.9),c,(.36,.10,.08));c=mix(mr(at('rase'),0,1,0,.30),c,(.045,.032,.03))
    L.new(c,p.inputs['Base Color']);p.inputs['Subsurface Weight'].default_value=.18;p.inputs['Subsurface Radius'].default_value=(1,.35,.2);p.inputs['Subsurface Scale'].default_value=.012;p.inputs['Coat Weight'].default_value=.06
    L.new(mr(nz(60),.3,.7,.42,.56),p.inputs['Roughness']);b=N.new('ShaderNodeBump');b.inputs['Strength'].default_value=.12;b.inputs['Distance'].default_value=.002;L.new(nz(420,2),b.inputs['Height']);L.new(b.outputs[0],p.inputs['Normal']);return m
M['peau']=skin();M['scar']=mat('scar',(.62,.30,.24),rough=.35,dirt=0);M['cil']=mat('cil',(.012,.009,.008),rough=.6,dirt=0)
def hairm(n,a,b):
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;N=nt.nodes;L=nt.links;p=N['Principled BSDF'];u=N.new('ShaderNodeUVMap');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(26,1.3,1);L.new(u.outputs[0],mp.inputs[0]);t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=2.2;t.inputs['Detail'].default_value=5;L.new(mp.outputs[0],t.inputs['Vector'])
    r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.33;r.color_ramp.elements[1].position=.68;r.color_ramp.elements[0].color=(*a,1);r.color_ramp.elements[1].color=(*b,1);L.new(t.outputs[0],r.inputs[0]);L.new(r.outputs[0],p.inputs['Base Color']);bn=N.new('ShaderNodeBump');bn.inputs['Strength'].default_value=.7;bn.inputs['Distance'].default_value=.004;L.new(t.outputs[0],bn.inputs['Height']);L.new(bn.outputs[0],p.inputs['Normal']);p.inputs['Roughness'].default_value=.42;return m
M['chev']=hairm('chev',(.012,.009,.010),(.075,.052,.045));M['gris']=hairm('gris',(.20,.19,.18),(.62,.59,.55))
head=add(me,'tete','peau',sub=2)
bm=BVHTree.FromPolygons([v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons])
def ray(o,d):
    h=bm.ray_cast(V(o),V(d).normalized());return (h[0],h[1]) if h[0] else (None,None)
def eyemat(n,iris,rim,glow=0,scl=(.72,.68,.63)):
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;N=nt.nodes;L=nt.links;p=N['Principled BSDF'];tc=N.new('ShaderNodeTexCoord');vm=N.new('ShaderNodeVectorMath');vm.operation='NORMALIZE';L.new(tc.outputs['Object'],vm.inputs[0]);s=N.new('ShaderNodeSeparateXYZ');L.new(vm.outputs[0],s.inputs[0]);r=N.new('ShaderNodeValToRGB');L.new(s.outputs[2],r.inputs[0]);e=r.color_ramp;e.elements[0].position=0;e.elements[0].color=(*scl,1);e.elements[1].position=1;e.elements[1].color=(.002,.002,.002,1)
    for q,c in((.80,scl),(.828,rim),(.86,iris),(.935,tuple(x*.6 for x in iris)),(.95,(.002,.002,.002))):x=e.elements.new(q);x.color=(*c,1)
    L.new(r.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.12;p.inputs['Coat Weight'].default_value=1;p.inputs['Coat Roughness'].default_value=.02
    if glow:
        L.new(r.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=glow
    return m
M['oeil']=eyemat('oeil',(.30,.36,.30),(.03,.04,.04));M['oeilm']=eyemat('oeilm',(1,.02,.004),(.02,.004,.002),1.6,(.02,.02,.022))

look=V((.02,-1,-.05)).normalized()
for s in 'lr':ball(EC[s][0],EC[s][1]*.985,'oeil',d=look)
_c=mh_=None
def onface(x,z,off=0.):
    p,n=ray((E0.x+x,E0.y-.35,E0.z+z),(0,1,0))
    if p is None:return V((E0.x+x,E0.y+.03,E0.z+z)),V((0,-1,0))
    return p+n*off,n
def ribbon(pts,ws,mt,off,th=.35,n=8):
    o=[]
    for (x,z),w in zip(pts,ws):p,_=onface(x,z,off);o.append((p,w,w*th))
    loft(o,'ruban',mt,n=n,sub=1)
ribbon([(-.050,.115),(-.044,.085),(-.052,.055),(-.046,.030)],[.002,.005,.006,.002],'scar',-.0004)
ribbon([(.060,-.02),(.078,-.045),(.072,-.075)],[.002,.005,.002],'scar',-.0004)
M['poil']=hairm('poil',(.10,.025,.010),(.42,.13,.045))
C=E0+V((0,.10,-.02))
def lock(pts,ws,mt,fl=.45,cen=None):
    n=8;v=[];P=[V(p) for p in pts];Np=len(P);cen=cen or C
    for i,p in enumerate(P):
        t=(P[min(i+1,Np-1)]-P[max(i-1,0)]).normalized();up=(p-cen).normalized();x=up.cross(t).normalized();y=t.cross(x)
        for j in range(n):a=2*pi*j/n;v.append(p+x*cos(a)*ws[i]+y*sin(a)*ws[i]*fl)
    f=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(Np-1) for j in range(n)];me=mesh(v,f);uv=me.uv_layers.new(name='UVMap')
    for q,pl in enumerate(me.polygons):
        i,j=q//n,q%n
        for k,li in enumerate(pl.loop_indices):uv.data[li].uv=((j+(k in(1,2)))/n,(i+(k>1))/Np)
    return add(me,'meche',mt)
# gros sourcils
for s in(1,-1):
    for i in range(16):
        t=i/15;x=s*(.016+.066*t);z=.030+.012*t-.02*max(0,t-.6);p,n=onface(x,z,.002);lock([p,p+V((s*.012,-.012,.004)),p+V((s*.026,-.010,-.004))],[.0055,.0065,.0015],'poil')
# barbe : du bord des joues au menton, en mèches lourdes tressées de deux anneaux
for lay in range(3):
    for i in range(26):
        u=i/25*2-1;az=u*1.55;zz=-.080-.026*lay-.040*(1-abs(u))**.7+.045*abs(u)**2
        o=V((E0.x,E0.y+.105,E0.z+zz));d=V((sin(az),-cos(az),-.10)).normalized();p,n=ray(o+d*.4,-d)
        if p is None:continue
        if abs(u)<.20 and lay==0:continue
        L_=(.085+.15*(1-abs(u))**1.2)*(1+.12*random.uniform(-1,1))*(1.1-.15*lay);pts=[];w=[]
        for k in range(8):
            t=k/7;pts.append(p+n*(.004+.020*sin(min(1,t*1.6)*pi/2))+V((-u*.05*t*t+random.uniform(-.003,.003),-.030*t*(1-t)*2,-L_*t)));w.append(.0145*(.75+.5*sin(min(1,t*1.4)*pi))*(1-.82*t**2.5))
        lock(pts,w,'poil' if (i*7+lay)%5 else 'gris')
for s in(1,-1):
    for i in range(6):
        t=i/5;p,n=onface(s*(.006+.030*t),-.058-.004*t,.004);lock([p,p+V((s*.018,-.010,-.012)),p+V((s*.040,-.004,-.036)),p+V((s*.050,.002,-.072))],[.007,.009,.007,.0015],'poil')
for s in(1,-1):
    q=V((E0.x+s*.035,E0.y-.020,E0.z-.30));lathe([(.020,0),(.026,.003),(.026,.018),(.020,.021)],'steel',q,(0,0,1),n=16,bev=.002)
# plaque de crâne rivetée
def cr(az,el,off=.004):
    d=V((sin(az)*cos(el),-cos(az)*cos(el),sin(el)));o=E0+V((0,.10,.02));p,n=ray(o,d);return (p+n*off,n) if p else (o+d*.15,d)
v=[];f=[];na,ne=9,7
for i in range(na):
    for j in range(ne):
        a=-1.35+i/(na-1)*1.25;e=.62+j/(ne-1)*.72;v.append(cr(a,e)[0])
f=[(i*ne+j,(i+1)*ne+j,(i+1)*ne+j+1,i*ne+j+1) for i in range(na-1) for j in range(ne-1)];add(mesh(v,f),'plaque','plate',solid=.007,bev=.003)
for i in range(0,na,2):
    for j in(0,ne-1):
        p,n=cr(-1.35+i/(na-1)*1.25,.62+j/(ne-1)*.72,.010);bolt(p,n,.009)
# lunettes de soudeur remontées sur le front
for s in(1,-1):
    p,n=onface(s*.050,.088,.014);dr=(n+V((0,-.5,.25))).normalized();lathe([(.034,-.02),(.047,-.018),(.050,.014),(.043,.026),(.035,.026)],'rust' if s>0 else 'steel',p,dr,n=22,bev=.003);lathe([(0,.0),(.035,0),(.026,.007),(0,.010)],'glow',p+dr*.012,dr,n=18,bev=0)
st=[]
for i in range(25):
    az=-pi+i/24*2*pi;p,n=cr(az,.50 if abs(az)<1 else .50-.30*(abs(az)-1)/2.14,.006);st.append(p)
v=[];f=[]
for i,p in enumerate(st):v+=[p+V((0,0,.013)),p-V((0,0,.013))]
for i in range(len(st)-1):f.append((2*i,2*i+2,2*i+3,2*i+1))
add(mesh(v,f),'courroie','leather',solid=.006)
# mâchoire : crochet d'acier sur la joue droite, tuyau de cigare
p,n=onface(-.030,-.082,.002);cyl(p+V((.008,.012,0)),p+V((-.035,-.095,-.012)),.0105,'leather',r2=.012,n=12);q=p+V((-.035,-.095,-.012));cyl(q,q+(q-p).normalized()*.012,.0115,'glow',n=12,bev=0)
_S=Matrix.Translation((0,.0,0))
T_()
# sangles de cuisse, étui, pièces
for s in(1,-1):
    h,k=hip[s],knee[s]
    for t in((.42,.60) if s<0 else (.5,)):
        p=h.lerp(k,t);lathe([(.168,0),(.178,.005),(.178,.034),(.168,.039)],'leather',p,k-h,bev=.004,s=(1,1.06,1));box(p+V((s*.02,-.185,-.02)),(.05,.018,.05),'steel',bev=.006)
p=hip[-1].lerp(knee[-1],.5);box(p+V((-.185,-.01,0)),(.06,.12,.23),'leather',r=(4,-8,0),bev=.016);cyl(p+V((-.20,-.01,.10)),p+V((-.185,-.02,.21)),.022,'black')
box(hip[1].lerp(knee[1],.55)+V((.03,-.172,.10)),(.11,.02,.10),'scarf',r=(-8,0,8),bev=.006)
# ======== bras
sh={1:V((.40,-.02,1.565)),-1:V((-.40,-.01,1.565))};el={1:V((.60,.04,1.26)),-1:V((-.68,.06,1.24))};wr={1:V((.63,-.17,1.00)),-1:V((-.80,-.34,.78))}
for s in(1,-1):
    a,b,c=sh[s],el[s],wr[s]
    loft([(a+V((-s*.10,0,.02)),.10,.12),(a,.125,.13),(a.lerp(b,.4),.118,.118),(a.lerp(b,.75),.10,.10),(b,.095,.098),(b.lerp(c,.3),.10,.10),(b.lerp(c,.7),.082,.082),(c,.066,.066)],'bras','suit')
    dv=(b-a).normalized();lathe([(.107,0),(.118,.005),(.118,.03),(.107,.035)],'leather',a.lerp(b,.62),dv,bev=.004)
T_('buste')
# épaulière gauche (peinte), droite en lames
d1=V((.72,-.10,.70)).normalized();pr=[(.02,.200),(.085,.186),(.145,.148),(.188,.085),(.205,.01),(.212,-.05),(.226,-.056),(.226,-.074)]
lathe(pr,'bone',sh[1]+V((.055,-.01,-.03)),d1,n=36,bev=.004,solid=.016)
lathe([(.222,-.078),(.238,-.080),(.238,-.052),(.222,-.050)],'rust',sh[1]+V((.055,-.01,-.03)),d1,n=36,bev=.004)
fr=frame(d1)
for i in range(8):an=i*pi/4+.2;bolt(sh[1]+V((.055,-.01,-.03))+fr@V((.222*cos(an),.222*sin(an),-.012)),fr@V((cos(an),sin(an),.1)),.012)
for i,(tl,rr) in enumerate(((.80,.165),(.45,.175),(.08,.172))):
    dd=V((-.75,-.05,tl)).normalized();lathe([(.01,rr),(rr*.55,rr*.86),(rr*.84,rr*.55),(rr*1.0,rr*.18)],'plate' if i!=1 else 'rust',sh[-1]+V((-.02-.02*i,0,.01-.045*i)),dd,n=28,bev=.005,solid=.014)
T_('avantD')
# flèche de grue : deux longerons, croisillons, vérin
b,c=el[-1],wr[-1];ax=(c-b).normalized();sd=V((1,0,0));sd=(sd-ax*sd.dot(ax)).normalized();nn=ax.cross(sd).normalized();LG=(c-b).length
def obox(p,s,mt,bev,zdir,xdir,taper=1):
    z=zdir.normalized();x=(xdir-z*xdir.dot(z)).normalized();y=z.cross(x);o=box((0,0,0),s,mt,bev=bev,taper=taper);o.matrix_world=Matrix.Translation(p)@Matrix((x,y,z)).transposed().to_4x4();return o
lathe([(0,-.12),(.13,-.12),(.145,-.10),(.145,.10),(.13,.12),(0,.12)],'plate',b,sd,n=20,bev=.008);lathe([(0,.12),(.06,.12),(.06,.15),(0,.155)],'rust',b,sd,n=8,bev=.004);lathe([(0,.12),(.06,.12),(.06,.15),(0,.155)],'rust',b,sd*-1,n=8,bev=.004)
for k in(-1,1):
    for q in(-1,1):obox(b+ax*(LG*.5+.02)+sd*k*.085+nn*q*.075,(.036,.036,LG+.10),'rust',.006,ax,sd)
    for i in range(4):
        p=b+ax*(.06+i*LG/4)+sd*k*.085;cyl(p-nn*.075,p+ax*LG/4+nn*.075,.013,'steel',n=8);cyl(p+nn*.075,p+ax*LG/4-nn*.075,.013,'steel',n=8)
for i in range(4):obox(b+ax*(.12+i*LG/3.6)+nn*.08,(.19,.018,.05),'plate',.004,ax,sd)
cyl(b+nn*.20-ax*.04,b+ax*LG*.45+nn*.13,.040,'black',n=16);cyl(b+ax*LG*.45+nn*.13,b+ax*LG*.86+nn*.10,.022,'steel',n=14)
hose([b+nn*.16+sd*.06,b+ax*.18+nn*.22+sd*.10,b+ax*LG*.6+nn*.15+sd*.11,c+nn*.06+sd*.08],.018)
T_('avantG')
# ---- grande main noire gauche
b,c=el[1],wr[1];ax=(c-b).normalized()
lathe([(.10,-.05),(.135,-.045),(.15,.0),(.158,.10),(.142,.20),(.115,.235),(.10,.235)],'black',b.lerp(c,.22),ax,n=10,bev=.012)
for z in(.02,.12):lathe([(.155,0),(.168,.005),(.166,.026),(.15,.03)],'steel',b.lerp(c,.22)+ax*z,ax,n=10,bev=.004)
for s_ in(-1,1):cyl(b+V((s_*.06,.10,-.02)),b.lerp(c,.6)+V((s_*.05,.10,.0)),.018,'steel');cyl(b+V((s_*.06,.10,-.02)),b.lerp(c,.3)+V((s_*.055,.10,-.01)),.026,'rust')
T_('mainG');pc=c+ax*.09;m=Matrix((V((0,-1,0)).cross(ax).normalized(),V((0,0,0)),ax));side=V((0,-1,-.45)).normalized();side=(side-ax*side.dot(ax)).normalized();nrm=ax.cross(side).normalized()
if nrm.x<0:nrm=-nrm
def rel(p,s,n,a):return p+side*s+nrm*n+ax*a
def obox(p,s,mt,bev,zdir,xdir,taper=1):
    z=zdir.normalized();x=(xdir-z*xdir.dot(z)).normalized();y=z.cross(x);o=box((0,0,0),s,mt,bev=bev,taper=taper);o.matrix_world=Matrix.Translation(p)@Matrix((x,y,z)).transposed().to_4x4();return o
obox(rel(pc,0,0,0),(.205,.115,.17),'black',.03,ax,side,1.06);obox(rel(pc,0,.055,.0),(.15,.03,.12),'plate',.012,ax,side)
for i in range(4):
    off=(i-1.5)*.056;p=rel(pc,off,.012,.09);curl=.28+.10*i;ln=(.082,.066,.056);ln=[q*(.9 if i in(0,3) else 1.05) for q in ln];a=0;ball(p,.032,'steel')
    for j in range(3):
        a+=curl+.16*j;dv=(ax*cos(a)-nrm*sin(a)).normalized();q=p+dv*ln[j];w=.050-.005*j
        obox((p+q)/2,(w,w*1.05,ln[j]*.94),'black',.012,dv,side,.88);ball(q,.022-.002*j,'steel');p=q
    obox(p+dv*.022,(.032,.03,.055),'steel',.006,dv,side,.25)
p=rel(pc,.105,-.02,-.03);dv=(side*.75-nrm*.35+ax*.6).normalized();ball(p,.036,'steel')
for j in range(2):
    q=p+dv*.08;obox((p+q)/2,(.056,.052,.075),'black',.013,dv,nrm,.88);ball(q,.024,'steel');p=q;dv=(dv*.75+ax*.5-nrm*.45).normalized()
obox(p+dv*.022,(.034,.03,.055),'steel',.006,dv,nrm,.25)
T_('mainD')
# poulie et grappin à trois griffes
b,c=el[-1],wr[-1];G=c;g=(c-b).normalized();gs=sd;gu=nn
for k in(-1,1):lathe([(0,0),(.105,0),(.115,.008),(.115,.022),(.105,.030),(0,.030)],'steel',c+sd*(k*.055-.015),sd,n=24,bev=.004)
lathe([(0,-.045),(.085,-.045),(.075,0),(.085,.045),(0,.045)],'rubber',c,sd,n=24,bev=.003);lathe([(0,.07),(.035,.07),(.035,.10),(0,.105)],'rust',c,sd,n=6,bev=.003)
obox(c+ax*.13,(.15,.15,.16),'plate',.02,ax,sd,.85);lathe([(0,0),(.115,.0),(.125,.012),(.125,.05),(.10,.07),(0,.07)],'black',c+ax*.19,ax,n=20,bev=.005);lathe([(0,0),(.06,0),(.05,.012),(0,.016)],'glow',c+ax*.262,ax,n=18,bev=.002)
fr_=frame(ax)
for i in range(3):
    an=i*2*pi/3+.5;dr=(fr_@V((cos(an),sin(an),0))).normalized();p=c+ax*.22+dr*.10;ball(p,.036,'steel');a_=0
    for k,(ln,tu) in enumerate(((.14,.95),(.15,-.10),(.13,-.75))):
        dv=(ax*cos(tu)+dr*sin(tu)).normalized();q=p+dv*ln;obox((p+q)/2,(.055-.008*k,.070-.012*k,ln*1.06),'rust' if k<2 else 'black',.010,dv,ax.cross(dr),.8 if k<2 else .25);ball(q,.028-.006*k,'steel') if k<2 else None;p=q
T_()
# ======== export jeu : squelette, poids, dépliage, texture, binaire
import numpy as np,json,base64
OUT=sys.argv[2];CFG=json.loads(sys.argv[3])
H_=V((0,-.17,2.0))
J=[('bassin',-1,(0,.03,.98)),('buste',0,(0,.02,1.12)),('tete',1,(0,H_[1]*.5,H_[2]-.17))]
def nm(s):return 'G' if s>0 else 'D'
for s in(1,-1):
    k=len(J);J+=[('bras'+nm(s),1,tuple(sh[s])),('avant'+nm(s),k,tuple(el[s])),('main'+nm(s),k+1,tuple(wr[s]))]
for s in(1,-1):
    k=len(J);J+=[('cuisse'+nm(s),0,tuple(hip[s])),('tibia'+nm(s),k,tuple(knee[s])),('pied'+nm(s),k+1,tuple(ank[s]))]
IDX={j[0]:i for i,j in enumerate(J)}
ends={'bassin':(0,.02,1.08),'buste':(0,-.03,1.42),'tete':(H_[0],H_[1],H_[2]+.1)}
for s in(1,-1):
    n=nm(s);ends.update({'bras'+n:tuple(el[s]),'avant'+n:tuple(wr[s]),'main'+n:tuple(wr[s]+(wr[s]-el[s]).normalized()*.12),'cuisse'+n:tuple(knee[s]),'tibia'+n:tuple(ank[s]),'pied'+n:tuple(ank[s]+toe[s].normalized()*.15-V((0,0,.08)))})
A=np.array([j[2] for j in J]);Bn=np.array([ends[j[0]] for j in J])
def segd(p):
    d=Bn-A;t=np.clip(((p[None]-A)*d).sum(1)/((d*d).sum(1)+1e-9),0,1);return np.linalg.norm(A+d*t[:,None]-p[None],axis=1)
SOFT=('jambe','pantalon','bras','combi','manche','manteau','cape','tissu','hose','colroule','cuirasse')
GLOW=('eye','glow')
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
            e=np.exp(-(d-d.min())/.022);b=np.argsort(-e)[:2];w[i,b]=e[b]/e[b].sum()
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
if nt0>CFG['tris']:
    m=ob.modifiers.new('d','DECIMATE');m.ratio=CFG['tris']/nt0;m.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
m=ob.modifiers.new('t','TRIANGULATE');bpy.ops.object.modifier_apply(modifier='t')
me=ob.data;me.shade_smooth();me.set_sharp_from_angle(angle=rad(42))
print('TRIS',nt0,'->',len(me.polygons))

me.uv_layers.new(name='jeu');me.uv_layers.active=me.uv_layers['jeu'];bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=rad(66),island_margin=.0015,area_weight=.3);bpy.ops.object.mode_set(mode='OBJECT')
mats=[s.material for s in ob.material_slots];glowm=[bool(m) and m.name.split('.')[0] in GLOW for m in mats]
# ======== export Godot : squelette, textures PBR, animations, .glb
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.render.bake.margin=8;sc.world=sc.world or bpy.data.worlds.new('w')
TX=CFG['tex'];allm=set(x for x in mats if x)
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
        t=N_.new('ShaderNodeTexImage');t.image=img
        for x in N_:x.select=False
        t.select=True;N_.active=t
    sc.cycles.samples=sam;bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.ops.object.bake(type='EMIT' if sock else 'AO');return np.array(img.pixels[:],dtype='f4').reshape(TX,TX,4)[:,:,:3]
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
    if 'bassin' in IDX:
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
