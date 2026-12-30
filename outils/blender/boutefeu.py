"""Le Boutefeu, chef des dynamiteurs. Il part du premier chef (g_chef.py) et n'en garde que la charpente : le visage, les cheveux, le dos,
le col et le bras droit sont à lui. Usage : python3 outils/blender/boutefeu.py <dossier de travail> boutefeu '{"tris":12000,"tex":1024}'
Le dossier contient mh/ (les données de MakeHuman, CC0). Il en sort <dossier>/glb/boutefeu.glb."""
import os,sys
S=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'g_chef.py')).read()
def entre(a,b,neuf,fois=0):
    """remplace le texte qui va de a (compris) à b (non compris)"""
    global S
    i=S.index(a);j=S.index(b,i+1);S=S[:i]+neuf+S[j:]
def apres(a,neuf):
    global S
    i=S.index(a)+len(a);S=S[:i]+neuf+S[i:]
def change(a,b):
    global S
    assert a in S,a;S=S.replace(a,b,1)
# --- matières : la dynamite, et un cuir de tablier plus clair
apres("M['socle']=mat('socle',(.05,.20,.19),rough=.25,coat=.5,dirt=.1)\n","""M['dyn']=mat('dyn',(.66,.15,.05),rough=.8,wear=.4,wcol=(.75,.62,.45),wmetal=0,dirt=.5)
M['tablier']=mat('tablier',(.20,.105,.05),rough=.6,bump=.25,bscale=22,wear=.8,wcol=(.05,.04,.035),wmetal=0,dirt=.9)
M['meche']=mat('meche',(.55,.47,.33),rough=.9,dirt=.4)
def baton(p,d,L=.17,r=.024,mt='dyn'):
    p,d=V(p),V(d).normalized();cyl(p-d*L/2,p+d*L/2,r,mt,n=8);cyl(p+d*L/2,p+d*(L/2+.012),r*.55,'steel',n=6);hose([p+d*(L/2+.01),p+d*(L/2+.05)+V((.015,-.01,0)),p+d*(L/2+.06)+V((.04,-.02,-.02))],.005,'meche',False)
""")
# --- un grand tablier de cuir, brûlé, à la place du pagne orange
change("cloth((0,-.205,1.02),(.25,0,0),(.01,-.03,-.42),12,8,.022,'scarf',1);","cloth((0,-.235,1.06),(.46,0,0),(.0,-.05,-.58),12,8,.018,'tablier',1);cloth((-.16,-.255,1.00),(.13,0,0),(.0,-.04,-.30),6,5,.012,'scarf',3);")
change("shell(-.02,1.47,.50,.25,-.330,'bone',cur=.75,cut=.32,th=.024)","shell(0,1.40,.52,.42,-.336,'tablier',cur=.75,cut=.22,th=.022)\nfor s in(-1,1):box((s*.20,-.27,1.60),(.055,.10,.14),'leather',r=(-30,0,s*8),bev=.01);bolt((s*.19,-.345,1.555),(s*.2,-1,0),.018)")
change("shell(0,1.295,.34,.12,-.287,'plate',cur=.75,cut=.3)","shell(.02,1.50,.26,.15,-.362,'bone',cur=.75,cut=.2,th=.014)")
# --- deux cartouchières de dynamite, croisées
change("for i in(9,14,19):","""sp2=spline([(.30,-.20,1.60),(.18,-.345,1.48),(-.05,-.366,1.34),(-.24,-.26,1.20),(-.29,-.05,1.12)],8);v=[];f=[]
for i,p in enumerate(sp2):
    t=(sp2[min(i+1,len(sp2)-1)]-sp2[max(i-1,0)]).normalized();out=V((p.x*1.3,-.35 if p.y<-.1 else -.1,0)).normalized();w=t.cross(out).normalized()*.032;v+=[p-w+out*.016,p+w+out*.016]
    if i:f.append((2*i-2,2*i-1,2*i+1,2*i))
add(mesh(v,f),'sangle','leather',solid=.012,bev=.003)
for S_ in(sp,sp2):
    for i in range(6,23,3):
        p=S_[i];t=(S_[i+1]-S_[i-1]).normalized();out=V((p.x*1.3,-.35,0)).normalized();baton(p+out*.045,t.cross(out),.15,.022)
for i in():""")
# --- dans le dos : une hotte pleine de bâtons, la bobine de mèche, et la veilleuse qui sert à allumer
entre("box((0,.285,1.44),(.36,.14,.36),'plate',bev=.03);","# ======== écharpe","""T_('buste')
box((0,.27,1.42),(.40,.10,.50),'plate',bev=.03)
hb=[(-.21,.24),(.21,.24),(.25,.50),(-.25,.50)]
for z0,z1,e in((1.18,1.24,1.),(1.38,1.42,1.03),(1.60,1.66,1.07)):
    for (x0,y0),(x1,y1) in zip(hb,hb[1:]+hb[:1]):
        a=V((x0*e,.24+(y0-.24)*e,(z0+z1)/2));b=V((x1*e,.24+(y1-.24)*e,(z0+z1)/2));box((a+b)/2,((b-a).length+.03,.03,z1-z0),'rust' if z0>1.5 else 'steel',r=(0,0,math.degrees(math.atan2((b-a).y,(b-a).x))),bev=.006)
for x,y in hb[2:]+[(0,.50)]:box((x,y,1.42),(.045,.035,.50),'leather',bev=.008)
box((0,.37,1.20),(.42,.24,.03),'leather',bev=.008)
for i in range(4):
    for j in range(3):
        x,y=-.155+i*.105+random.uniform(-.01,.01),.30+j*.075;z=1.60+random.uniform(-.05,.07);baton((x,y,z),(random.uniform(-.12,.12),random.uniform(-.05,.18),1),.36,.040)
lathe([(.0,-.10),(.11,-.10),(.11,-.08),(.055,-.075),(.055,.075),(.11,.08),(.11,.10),(0,.10)],'rust',(-.36,.36,1.34),(1,.25,0),n=22,bev=.004)
lathe([(.088,-.07),(.095,0),(.088,.07)],'meche',(-.36,.36,1.34),(1,.25,0),n=22,bev=.003)
lathe([(.0,0),(.115,.0),(.125,.012),(.125,.045),(.10,.07),(.085,.07),(.08,.055)],'rust',(.0,.505,1.33),(0,1,.02),n=22,bev=.005);lathe([(0,0),(.084,0),(.075,.03),(.03,.045),(0,.048)],'glow',(0,.545,1.33),(0,1,.02),n=20,bev=0)
hose([(-.30,.42,1.30),(-.16,.54,1.24),(.0,.54,1.23)],.013,'meche',False);hose([(.10,.54,1.33),(.32,.40,1.22),(.30,.10,1.12)],.022)
""")
# --- un col pare-souffle, en tôle, à la place de l'écharpe
entre("# ======== écharpe","T_('tete')","""# ======== col pare-souffle
T_('buste')
v=[];f=[];n=26
for i in range(n+1):
    a=-pi*.5+pi*.20+i/n*(2*pi-pi*.40)
    for r,z in((.225,1.60),(.262,1.70),(.300,1.80+.055*(1-abs(i/n*2-1))),(.310,1.81+.055*(1-abs(i/n*2-1)))):v.append((r*cos(a)*1.06,-.045+r*sin(a)*.92,z))
for i in range(n):
    for j in range(3):q=i*4+j;f.append((q,q+4,q+5,q+1))
add(mesh(v,f),'col','plate',solid=.020,bev=.006)
for i in range(1,n,4):
    a=-pi*.5+pi*.20+i/n*(2*pi-pi*.40);bolt((.268*cos(a)*1.06,-.045+.268*sin(a)*.92,1.69),(cos(a),sin(a),.2),.014)
lathe([(.20,0),(.235,.01),(.24,.05),(.21,.06)],'scarf',(0,-.045,1.60),(0,-.05,1),n=30,bev=.01,s=(1.08,.94,1))
""")
# --- la tête : large, le nez cassé, un grand rictus
apres("for s in 'lr':W.update({f'cheek/{s}-cheek-bones-incr':.8,f'cheek/{s}-cheek-volume-decr':.2,f'eyes/{s}-eye-bag-incr':.8,f'eyes/{s}-eye-scale-decr':.25})\n","""for k in list(W):
    if k.startswith(('nose/','mouth/','head/head-square','head/head-fat','expression/')):W.pop(k)
W.update({'macrodetails/caucasian-male-young':.8,'macrodetails/caucasian-male-old':.2,'head/head-round':.7,'head/head-fat-incr':.5,'head/head-scale-horiz-incr':.6,'nose/nose-width2-incr':.9,'nose/nose-hump-decr':.6,'nose/nose-volume-incr':.4,'nose/nose-point-up':.6,'nose/nose-trans-left':.35,
 'mouth/mouth-scale-horiz-incr':.9,'mouth/mouth-angles-up':.9,'expression/units/caucasian/mouth-corner-puller':.9,'expression/units/caucasian/mouth-open':.12,'expression/units/caucasian/eyebrows-left-up':.9,'expression/units/caucasian/eyebrows-right-down':.8,'expression/units/caucasian/eye-left-opened-up':1.,'expression/units/caucasian/eye-right-opened-up':.8})
for s in 'lr':W.update({f'ears/{s}-ear-scale-incr':.8,f'ears/{s}-ear-wing-incr':.8,f'eyes/{s}-eye-scale-incr':.45,f'eyes/{s}-eye-scale-decr':0.})
""")
# --- noir de suie, sauf là où étaient les lunettes
apres("attr(me,'rase',sk)\n","""su=[]
for v in me.vertices:
    p=v.co;q=min(math.hypot(p.x-EC[s][0].x,(p.z-EC[s][0].z)*1.02) for s in 'lr');face=max(0,min(1,(E0.y+.075-p.y)/.06));m_=max(0,min(1,(q-.034)/.006)) if p.y<E0.y+.05 else 1.
    bas=max(0,min(1,(p.z-(E0.z-.235))/.05));su.append(m_*(.55+.45*face)*bas)
attr(me,'suie',su)
""")
change("L.new(c,p.inputs['Base Color']);p.inputs['Subsurface Weight'].default_value=.18","sm=N.new('ShaderNodeMath');sm.operation='MULTIPLY';L.new(at('suie'),sm.inputs[0]);L.new(mr(nz(9,3),.26,.40,.62,1.),sm.inputs[1]);c=mix(sm.outputs[0],c,(.040,.034,.036))\n    L.new(c,p.inputs['Base Color']);p.inputs['Subsurface Weight'].default_value=.10")
# --- les cheveux partis en arrière, quelques pointes encore rouges ; un seul sourcil ; une moustache en balai, roussie
entre("# gros sourcils","# lunettes de soudeur","""for i in range(16):
    t=i/15;x=-(.014+.070*t);z=.036+.016*t-.02*max(0,t-.6);p,n=onface(x,z,.002);lock([p,p+V((-.012,-.014,.006)),p+V((-.028,-.012,-.002))],[.0065,.008,.0015],'chev')
def cr(az,el,off=.004):
    d=V((sin(az)*cos(el),-cos(az)*cos(el),sin(el)));o=E0+V((0,.10,.02));p,n=ray(o,d);return (p+n*off,n) if p else (o+d*.15,d)
for i in range(70):
    az=random.uniform(-pi,pi);e=random.uniform(.30,1.45) if abs(az)>1.25 else random.uniform(.98,1.45);p,n=cr(az,e,-.002)
    if p.z<E0.z-.03:continue
    L_=random.uniform(.07,.15)*(1.25 if abs(az)>2 else 1.);d=(n*.75+V((n.x*.2,.95,.30))).normalized();b=V((random.uniform(-.02,.02),random.uniform(-.01,.02),random.uniform(-.02,.02)));w=random.uniform(.014,.024)
    P_=[p,p+d*L_*.35+b*.4,p+d*L_*.72+b+V((0,.012,.01)),p+d*L_+b*1.6+V((0,.03,.012))];lock(P_,[w,w*1.05,w*.65,.0016],'chev' if i%6 else 'gris')
    if i%9==0:ball(P_[3],.0085,'glow')
for s in(1,-1):
    for i in range(9):
        t=i/8;p,n=onface(s*(.004+.034*t),-.056-.003*t,.004);k=random.uniform(.85,1.15);lock([p,p+V((s*.012,-.016,-.010)),p+V((s*.026,-.018,-.030*k)),p+V((s*(.034+.02*t),-.008,-.052*k))],[.008,.0105,.008,.002],'chev' if i%3 else 'poil')
    for i in range(10):
        p,n=cr(s*(1.10+.05*(i%2)),.05-.09*i,.002);lock([p,p+n*.018+V((0,.002,-.018)),p+n*.022+V((0,.008,-.050))],[.010,.012,.002],'chev')
""")
# --- le bras droit : le Percuteur, un marteau-piston arraché à une foreuse
entre("# flèche de grue : deux longerons, croisillons, vérin","T_('avantG')","""b,c=el[-1],wr[-1];ax=(c-b).normalized();sd=V((1,0,0));sd=(sd-ax*sd.dot(ax)).normalized();nn=ax.cross(sd).normalized();LG=(c-b).length
def obox(p,s,mt,bev,zdir,xdir,taper=1):
    z=zdir.normalized();x=(xdir-z*xdir.dot(z)).normalized();y=z.cross(x);o=box((0,0,0),s,mt,bev=bev,taper=taper);o.matrix_world=Matrix.Translation(p)@Matrix((x,y,z)).transposed().to_4x4();return o
lathe([(0,-.13),(.12,-.13),(.14,-.11),(.14,.11),(.12,.13),(0,.13)],'plate',b,sd,n=20,bev=.008);lathe([(0,.13),(.06,.13),(.06,.16),(0,.165)],'rust',b,sd,n=8,bev=.004);lathe([(0,.13),(.06,.13),(.06,.16),(0,.165)],'rust',b,sd*-1,n=8,bev=.004)
lathe([(.0,-.06),(.13,-.06),(.165,-.02),(.175,.06),(.175,LG*.62),(.155,LG*.68),(.155,LG*.86),(.19,LG*.90),(.19,LG*1.0),(.12,LG*1.02),(0,LG*1.02)],'rust',b,ax,n=24,bev=.010)
for z in(.10,LG*.34,LG*.58):lathe([(.172,0),(.196,.006),(.196,.040),(.172,.046)],'plate',b+ax*z,ax,n=24,bev=.005)
lathe([(.158,LG*.70),(.166,LG*.71),(.166,LG*.84),(.158,LG*.85)],'glow',b,ax,n=24,bev=.002)
for k in range(8):
    a=k*pi/4+.2;d=sd*cos(a)+nn*sin(a);obox(b+ax*LG*.775+d*.170,(.035,.020,LG*.20),'black',.005,ax,sd*-sin(a)+nn*cos(a))
for s_ in(-1,1):cyl(b+nn*.21+sd*s_*.07-ax*.02,b+nn*.21+sd*s_*.07+ax*LG*.80,.030,'steel',n=14);cyl(b+nn*.21+sd*s_*.07+ax*LG*.10,b+nn*.21+sd*s_*.07+ax*LG*.52,.046,'black',n=14)
obox(b+nn*.20+ax*LG*.02,(.22,.06,.07),'plate',.012,ax,sd);obox(b+nn*.20+ax*LG*.82,(.22,.07,.07),'plate',.012,ax,sd)
lathe([(0,0),(.05,0),(.056,.01),(.056,.03),(0,.034)],'bone',b+nn*.235+ax*LG*.30,nn,n=16,bev=.003)
hose([b+nn*.20+sd*.10,b-ax*.14+nn*.16+sd*.14,b-ax*.20-nn*.02+sd*.10,b-ax*.06-nn*.12],.026);hose([b+nn*.14-sd*.14,b+ax*LG*.35+nn*.12-sd*.24,b+ax*LG*.75+nn*.05-sd*.20],.020)
""")
entre("# poulie et grappin à trois griffes","T_()\n# ======== export jeu","""# la tige, et la masse qui frappe
b,c=el[-1],wr[-1];G=c;g=(c-b).normalized();gs=sd;gu=nn
cyl(c-ax*.04,c+ax*.16,.085,'steel',n=20);lathe([(.10,.0),(.118,.008),(.118,.035),(.10,.043)],'black',c+ax*.05,ax,n=18,bev=.004)
lathe([(0,0),(.17,0),(.205,.03),(.215,.10),(.215,.24),(.200,.27),(.235,.29),(.235,.36),(.21,.385),(0,.385)],'plate',c+ax*.13,ax,n=8,bev=.014)
lathe([(.214,.12),(.224,.125),(.224,.205),(.214,.21)],'bone',c+ax*.13,ax,n=8,bev=.004)
for k in range(8):
    a=k*pi/4+pi/8;d=sd*cos(a)+nn*sin(a);obox(c+ax*.535+d*.13,(.07,.07,.07),'steel',.012,ax,sd,.55)
obox(c+ax*.53,(.10,.10,.07),'steel',.012,ax,sd,.55)
for k in range(8):
    a=k*pi/4;d=sd*cos(a)+nn*sin(a);bolt(c+ax*.455+d*.226,d,.017)
""")
change('HP=V((0,-.20,1.985))','HP=V((0,-.205,1.945))')
S=S.replace("save('hand.png')","save(DIR0+'/hand.png')").replace("import bpy,math,sys,random","import bpy,math,sys,random;DIR0=sys.argv[1]",1)
exec(compile(S,'boutefeu','exec'))
