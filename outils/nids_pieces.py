"""Fabrique ce qui bouge dans les Nids : la bête de falaise dans toutes ses poses, son petit, la marche de l'escalier des nuées, le dévidoir du fileur.
Usage : python3 outils/nids_pieces.py   puis   godot --headless -s outils/portes_range.gd -- nids_pieces nids_pieces
Écrit /tmp/nids_pieces.json et .bin, rangés dans scenes/region/nids_pieces/. Les bêtes : shaders/flore.gdshader. La marche et le dévidoir : Bloc.peint().
Repère d'une bête : elle regarde +z, y vers le haut. En vol, l'origine est au milieu du corps ; perchée, elle est sous ses pattes."""
import sys,os,json,math,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import grottes_flore as FL
from formes import M as Tas,pt,plaque,pave,bloc,tour,disque,anneau,tube,plat,PEINT,NU,MAT,LUEUR,PIERRE
MA={};A=np.array
def bete(n,m):v,nr,c,u,f=m.fin();MA[n]=dict(v=v,n=nr,c=c,u=u,f=f)
def garder(n,m):v,nr,c,u,w,f=m.fini();MA[n]=dict(v=v,n=nr,c=c,u=u,w=w,f=f)
# le dos bleu nuit, le ventre crème, la peau des ailes rose brun, un museau et une crête orange : on les reconnaît de loin
DOS,DOS2,VENTRE,PEAU,PEAU2,BORD,OS_,CORNE,BEC,OEIL=(.13,.19,.27),(.20,.29,.38),(.84,.75,.58),(.56,.27,.28),(.70,.39,.34),(.86,.62,.44),(.30,.20,.22),(.80,.72,.56),(.82,.42,.18),(1.,.78,.25)
def rx(a):c,s=math.cos(a),math.sin(a);return A([[1,0,0],[0,c,-s],[0,s,c]])
class Bete:
    def __init__(s,pitch=0.,o=(0,0,0)):s.m=FL.M();s.R=rx(-pitch);s.o=A(o,float)
    def p(s,q):return tuple(s.R@A(q,float)+s.o)
    def tube(s,P,r,n,c,libre=False,bout=True):k=len(P);s.m.tube([tuple(q) if libre else s.p(q) for q in P],r if hasattr(r,'__len__') else [r]*k,n,c if isinstance(c,list) else [c]*k,[0]*k,[0]*k,bout,-1.)
    def tri(s,L,F,c):
        """une peau : des points, des triangles, une couleur par point"""
        i=[s.m.pt(tuple(q),k,0.,0.,-1.) for q,k in zip(L,c)];s.m.f+=[(i[a],i[b],i[d]) for a,b,d in F]
    def dome(s,c,r,h,c0,c1,lib=False):
        o=len(s.m.v);q=len(s.m.f);s.m.tour([(r*.6,-h*.6,c0,0),(r,-h*.1,c0,0),(r*.85,h*.5,c1,0),(r*.4,h*.9,c1,0),(0.,h,c1,0)],7,0.,0.,-1.);s.m.f[q:]=[(a,d,b) for a,b,d in s.m.f[q:]]
        for i in range(o,len(s.m.v)):s.m.v[i]=tuple(A(s.m.v[i])+(A(c) if lib else A(s.p(c))))
def corps(b,tete,regard):
    """le tronc, le cou jusqu'à la tête (dans le repère de la bête, déjà posé), et la tête qui regarde dans une direction"""
    b.tube([(0,.0,-.72),(0,.02,-.45),(0,.05,-.1),(0,.05,.22),(0,.03,.46)],[.05,.15,.23,.22,.13],8,[DOS,DOS,DOS2,DOS,DOS])
    b.tube([(0,-.05,-.60),(0,-.10,-.2),(0,-.11,.2),(0,-.05,.46)],[.03,.17,.18,.10],7,[VENTRE]*4)
    c0=A(b.p((0,.02,.40)));t=A(tete,float);g=A(regard,float);g/=np.linalg.norm(g);mil=(c0+t)/2+A([0,.05,0])+A(b.R@A([0,0,.10]));haut=A([0,1.,0])-g*g[1];haut/=np.linalg.norm(haut);cote=np.cross(haut,g)
    b.tube([c0,mil,t-g*.06],[.14,.10,.09],7,[DOS,DOS2,DOS],True);b.tube([c0-(0,.05,0),mil-A([0,.055,0])-g*-.02,t-haut*.05-g*.02],[.10,.075,.05],6,[VENTRE]*3,True)
    b.tube([t-g*.14,t,t+g*.16,t+g*.30-haut*.02],[.07,.125,.095,.055],7,[DOS,DOS,DOS2,BEC],True)                       # le crâne
    b.tube([t+g*.22+haut*.01,t+g*.42-haut*.03,t+g*.56-haut*.10],[.062,.042,.012],6,[BEC,BEC,(.60,.28,.12)],True);b.tube([t+g*.10-haut*.08,t+g*.28-haut*.10,t+g*.44-haut*.11],[.05,.035,.010],5,[VENTRE,BEC,BEC],True)
    for s in(-1,1):
        b.dome(t+g*.10+cote*s*.095+haut*.045,.035,.04,OEIL,OEIL,True);b.tube([t+cote*s*.06+haut*.08,t+cote*s*.12+haut*.20-g*.16,t+cote*s*.13+haut*.22-g*.36],[.035,.022,.006],5,[CORNE,CORNE,(.95,.90,.76)],True)
    for k in range(4):q=c0*(1-k/3.4)+t*(k/3.4)+A([0,.05,0])*(1-abs(k/1.7-1))+haut*.10-g*.06*(k>2);b.tube([q,q+haut*.12-g*.10],[.03,.004],4,[BEC,PEAU2],True)      # une petite crête, du cou au dos
    return b
def queue(b,P):
    b.tube(P,[.05,.032,.018,.006],5,[DOS,DOS,OS_,OS_]);e=A(P[-1],float);d=e-A(P[-2]);d/=np.linalg.norm(d);u=A([1.,0,0]);q=[b.p(e-d*.10),b.p(e+u*.13+d*.10),b.p(e+d*.34),b.p(e-u*.13+d*.10)];b.tri(q,[(0,1,2),(0,2,3)],[PEAU,BORD,BORD,BORD])
def patte(b,S,G,P,libre=False):
    b.tube([S,G,P],[.05,.032,.026],5,[DOS,OS_,OS_],libre);P=A(P if libre else P,float)
    for d in((.07,-.02,.10),(0,-.02,.13),(-.07,-.02,.10),(0,-.02,-.08)):b.tube([P,P+A(d)],[.02,.005],4,[OS_,CORNE],libre)
def aile(b,s,J,larg=1.):
    """une aile de peau tendue sur trois doigts. J : épaule, coude, poignet, trois bouts de doigts, attache au bas du dos"""
    S,E,W,F1,F2,F3,B=[A(b.p((q[0]*s,q[1],q[2]))) for q in J];n=lambda a,c,k,d:(a+c)/2*(1-k)+d*k
    m1,m2,m3=n(F1,F2,.24,W),n(F2,F3,.24,W),n(F3,B,.20,E)                       # le bord arrière est creusé entre les doigts
    L=[S,E,W,F1,m1,F2,m2,F3,m3,B];C=[PEAU,PEAU,PEAU,BORD,PEAU2,BORD,PEAU2,BORD,PEAU2,PEAU];b.tri(L,[(2,3,4),(2,4,5),(2,5,6),(2,6,7),(1,2,7),(1,7,8),(0,1,8),(0,8,9)],C)
    b.tube([S,E,W],[.062,.045,.034],5,[DOS,DOS2,DOS],True)
    for f,r in((F1,.026),(F2,.022),(F3,.022)):b.tube([W if f is not F3 else (W*.6+E*.4),f],[r,.006],4,[OS_,OS_],True)
    b.tube([W,W+(W-E)*.12+A([0,.10,0])],[.03,.004],4,[CORNE,CORNE],True)
def vol(h,plis=0.):
    """h : la hauteur du battement ; plis : les ailes un peu refermées, quand elle remonte ses ailes"""
    b=Bete();corps(b,(0,.16,.80),(0,-.06,1.));queue(b,[(0,.0,-.66),(0,.03,-1.05),(0,.08,-1.5),(0,.10,-1.9)])
    for s in(-1,1):
        k=1-plis;aile(b,s,[(.13,.10,.28),(.13+.66*k,.12+.44*h,.44),(.13+1.15*k,.12+.80*h,.38),(.13+2.15*k,.10+1.30*h-.10*abs(h),-.12),(.13+1.62*k,.05+.95*h,-.86),(.13+.92*k,.02+.50*h,-1.),(.12,.0,-.52)])
        patte(b,(s*.10,-.10,-.38),(s*.13,-.16,-.60),(s*.12,-.10,-.82))
    return b.m
for n,h,p in(('vol_0',-.62,0.),('vol_1',-.16,0.),('vol_2',.34,.04),('vol_3',.86,.10)):bete(n,vol(h,p))
def perche(cou,regard,ouvre=0.):
    """perchée : le corps dressé, les ailes repliées en manteau. ouvre : les ailes qu'elle écarte pour paraître plus grosse"""
    b=Bete(.95,(0,.78,0));corps(b,cou,regard);queue(b,[(0,.0,-.66),(0,-.10,-.95),(0,-.10,-1.25),(0,.02,-1.55)])
    for s in(-1,1):
        o=ouvre;aile(b,s,[(.15,.08,.30),(.30+.42*o,.26+.12*o,-.02+.2*o),(.27+.95*o,.10+.34*o,.46+.05*o),(.24+1.55*o,.28+.60*o,-.86+.55*o),(.21+1.15*o,.20+.30*o,-.96+.25*o),(.17+.60*o,.10+.10*o,-.90),(.12,.05,-.50)])
    for s in(-1,1):patte(b,A([s*.13,.52,-.08]),A([s*.17,.26,.10]),A([s*.16,.04,.02]),True)
    return b.m
bete('perche_0',perche((0,1.46,.42),(0,-.10,1.)));bete('perche_1',perche((0,1.66,.34),(0,.02,1.)));bete('perche_2',perche((0,1.38,.62),(0,-.16,1.),1.));bete('perche_3',perche((.16,1.30,.36),(.72,-.45,.35)))       # tranquille, inquiète, menaçante, à sa toilette
def petit(bec):
    """le petit : une boule de duvet, un bec trop grand"""
    b=Bete();D0,D1=(.66,.55,.48),(.90,.82,.68);b.dome((0,.20,0),.26,.30,D0,D1);b.dome((0,.50,.06),.17,.19,D0,D1);t=A([0,.54,.18]);g=A([0,.45,1.])/np.linalg.norm([0,.45,1.]);up=A([0,1.,0])-g*g[1]
    b.tube([t+up*.02,t+g*.20+up*(.04+.12*bec)],[.075,.012],6,[BEC,(.95,.62,.28)],True);b.tube([t-up*.04,t+g*.17-up*(.05+.10*bec)],[.065,.012],6,[(.94,.55,.30),BEC],True)
    if bec:b.dome(t+g*.03,.05,.05,(.86,.30,.30),(.86,.30,.30),True)
    for s in(-1,1):b.dome((s*.10,.58,.15),.032,.035,(.10,.08,.10),(.10,.08,.10));b.tube([(s*.20,.26,.02),(s*.36,.20+.10*bec,-.04),(s*.40,.10+.16*bec,-.16)],[.06,.045,.01],5,[D0,PEAU2,PEAU2])
    for k in range(5):a=k*1.3;b.tube([(.05*math.cos(a),.66,.05*math.sin(a)+.02),(.10*math.cos(a),.80,.10*math.sin(a))],[.02,.003],3,[D1,D1])
    return b.m
bete('petit_0',petit(0.));bete('petit_1',petit(1.))
# ------------------------------------------------------------------ la marche de l'escalier des nuées : une dalle de pierre claire, bombée dessous, un filet d'or
X,Y,Z=np.eye(3);CL,CL2,OR,NUI='#dccfb4','#c9bb9f','#e0a83c','#3a4a68'
def marche(l,p,casse=False):
    m=Tas();e=.34;U=(np.array([0,0,0.]),X,-Z,Y);r=np.random.default_rng(4)
    pave(m,U,0,0,l/2,p/2,e,CL,PIERRE,.06,-e);k=5
    # le dessous : des étages de pierre qui se resserrent, comme une coque
    for i,(q,h) in enumerate(((.84,.30),(.60,.30),(.32,.30))):bloc(m,(0,-e-.15-i*.28,0),(X,Y,Z),(l/2*q,.17,p/2*(q+.10)),[CL2,CL,CL2][i],PIERRE,.07)
    disque(m,(np.array([0,-1.22,0]),X,Z,-Y),0,0,.20,OR,LUEUR,10,.0)
    for s in(-1,1):plat(m,U,[(s*(l/2-.34),-p/2+.10),(s*(l/2-.24),-p/2+.10),(s*(l/2-.24),p/2-.10),(s*(l/2-.34),p/2-.10)],OR,LUEUR,.014)
    anneau(m,U,0,0,p*.24,p*.29,.02,OR,LUEUR,18,.0);anneau(m,U,0,0,p*.33,p*.40,.03,CL2,PIERRE,18,.0)
    for s in(-1,1):
        for i in range(k):pave(m,(np.array([s*l/2,-e/2,0]),Z*-s,Y,X*s),(i-(k-1)/2)*p/k,0,p/k*.34,.09,.03,NUI if i%2 else CL2,PIERRE,.01)
    return m
garder('marche',marche(5.,2.1))
def marche_loin(l,p):
    """la même, vue de loin : trois blocs et deux filets d'or"""
    m=Tas();bloc(m,(0,-.17,0),(X,Y,Z),(l/2,.17,p/2),CL,PIERRE,.0);U=(np.array([0,0,0.]),X,-Z,Y)
    for q,y,h in((.72,-.62,.28),(.34,-1.02,.16)):bloc(m,(0,y,0),(X,Y,Z),(l/2*q,h,p/2*(q+.12)),CL2,PIERRE,.0)
    for s in(-1,1):plat(m,U,[(s*(l/2-.40),-p/2),(s*(l/2-.22),-p/2),(s*(l/2-.22),p/2),(s*(l/2-.40),p/2)],OR,LUEUR,.02)
    plat(m,(np.array([0,-1.18,0]),X,Z,-Y),[(-.22,-.22),(.22,-.22),(.22,.22),(-.22,.22)],OR,LUEUR,.01)
    return m
garder('marche_loin',marche_loin(5.,2.1))
def devidoir():
    """le dévidoir : une bobine de fil d'or entre deux joues de pierre claire, une poignée de bois, une aiguille au bout"""
    m=Tas();R0=(np.zeros(3),Y,Z,X)
    for s in(-1,1):tour(m,(np.array([s*.15,0,0]),Y,Z,X*s),0,0,[(.30,0),(.32,.02),(.32,.05),(.25,.08),(.10,.09),(.07,.14),(0,.15)],CL,PIERRE,14);anneau(m,(np.array([s*.23,0,0]),Y,Z,X*s),0,0,.14,.18,.02,OR,LUEUR,14)
    for i in range(7):tour(m,(np.array([-.14+i*.04,0,0]),Y,Z,X),0,0,[(.20,0),(.235,.012),(.235,.028),(.20,.04)],'#ffc552' if i%2 else '#e0a83c',LUEUR if i%3==1 else PEINT,12)
    tube(m,[(0,-.30,-.06),(0,-.48,-.12),(0,-.62,-.10)],[.05,.06,.045],'#7a4e30',MAT,8);tube(m,[(0,.16,.18),(0,.20,.44),(0,.20,.60)],[.045,.035,.03],'#7f8793',NU,7);tube(m,[(0,.20,.58),(0,.20,.86)],[.03,.004],'#ffc552',LUEUR,6);anneau(m,(np.array([0,.20,.56]),X,Y,Z),0,0,.05,.10,.05,OR,PEINT,10)
    return m
garder('devidoir',devidoir())
b=bytearray();d={}
for n,m in MA.items():
    e={'n':len(m['v']),'nf':len(m['f'])}
    for q,k,t in(('v','v','f4'),('nr','n','f4'),('c','c','f4'),('u','u','f4'),('w','w','f4'),('f','f','i4')):
        if k in m:e[q]=len(b);b+=np.ascontiguousarray(m[k],t).tobytes()
    d[n]=e
json.dump(d,open('/tmp/nids_pieces.json','w'));open('/tmp/nids_pieces.bin','wb').write(b);print('pièces des Nids :',{n:len(m['f']) for n,m in MA.items()})
