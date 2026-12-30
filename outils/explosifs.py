"""Fabrique les objets des dynamiteurs : les boucliers, le paquet de dynamite, le détonateur.
Usage : python3 outils/explosifs.py   puis   godot --headless -s outils/portes_range.gd -- explosifs pirates
Écrit /tmp/explosifs.json et .bin, rangés dans scenes/region/pirates/. Matière : Bloc.peint().
Repère d'un bouclier : il regarde +z, y vers le haut ; l'origine est à la poignée."""
import sys,os,json,math,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from formes import M as Tas,dep,pt,plaque,pave,bloc,tour,rivet,disque,anneau,tube,coude,pend,plat,tache,main_noire,ton,PEINT,NU,MAT,LUEUR
CR,ORA,BLEU,CUIR,AC,NOI,DYN,MEC='#d8c49a','#c8703a','#2f3e58','#75502f','#7f8793','#1d1e24','#b8431f','#c9b083'
X,Y,Z=np.eye(3);MA={}
def garder(n,m):
    v,nr,c,u,w,f=m.fini();MA[n]=dict(v=v,n=nr,c=c,u=u,w=w,f=f)
def zebre(m,R,cx,cy,l,h,n,z):
    """une bande de danger : crème, à barres noires penchées"""
    plat(m,R,[(cx-l,cy-h),(cx+l,cy-h),(cx+l,cy+h),(cx-l,cy+h)],CR,PEINT,z)
    p=2*l/n
    for i in range(n):x=cx-l+p*(i+.12);plat(m,R,[(x,cy-h),(x+p*.46,cy-h),(min(x+p*.46+h,cx+l),cy+h),(min(x+h,cx+l),cy+h)],NOI,MAT,z+.004)
def bouclier(l,h,grand):
    """trois tôles rivées, les deux de côté ramenées en arrière ; une fente pour voir ; l'emblème"""
    m=Tas();r=np.random.default_rng(3 if grand else 5);e=.05 if grand else .035;a=.42;cl=l*.36;cc=l*.30
    C=(np.array([0,0,0.]),X,Y,Z)
    def pan(R,w,cols):
        pave(m,R,0,0,w,h,e,cols[0],PEINT,.03,-e)
        plaque(m,(R[0]-R[3]*e,-R[1],R[2],-R[3]),0,0,w,h,'#4a4f5a',PEINT,.0)
        for y in np.linspace(-h+.10,h-.10,5 if grand else 4):
            for s in(-1,1):rivet(m,R,s*(w-.05),y,.026 if grand else .02,AC,NU,.0)
    pan(C,cc+.02,(BLEU,));f=h*.52
    # la fente : un cadre, du verre fumé, une grille
    pave(m,C,0,f,cc*.86,.12 if grand else .085,.05,ORA,PEINT,.015);plat(m,C,[(-cc*.70,f-.055),(cc*.70,f-.055),(cc*.70,f+.055),(-cc*.70,f+.055)],'#10151c',MAT,.056)
    for i in(-1,0,1):pave(m,C,i*cc*.36,f,.012,.06,.02,AC,NU,.005,.05)
    for s in(-1,1):
        n=np.array([s*math.sin(a),0,math.cos(a)]);u=np.array([math.cos(a),0,-s*math.sin(a)]);R=(np.array([s*cc,0,0])+u*s*cl,u,Y,n);pan(R,cl+.03,(ORA if s<0 else BLEU,))
        if grand:pave(m,R,s*.06,-h*.18,cl*.72,h*.34,.03,CR if s>0 else BLEU,PEINT,.03)
        tube(m,[R[0]+u*s*(cl+.02)+Y*(-h+.02),R[0]+u*s*(cl+.02)+Y*(h-.02)],.032 if grand else .024,AC,NU,6)
    zebre(m,C,0,-h*.80,cc*.94,h*.11,4,.012);main_noire(m,C,0,h*.02,cc*.86,'#e6dcc4',.014)
    # une plaque rapportée, de travers, et le bord du haut mâchonné
    R2=dep(C,-cc*.35,-h*.42,.0,.13);pave(m,R2,0,0,cc*.44,h*.12,.03,CR,PEINT,.02);[rivet(m,R2,sx*cc*.36,sy*h*.085,.022,NOI,NU,.03) for sx in(-1,1) for sy in(-1,1)]
    tube(m,[(-cc,h,0),(cc,h,0)],.03,AC,NU,6)
    # derrière : la poignée, une sangle, et pour le grand deux bâtons de réserve
    B=(np.array([0,0,-e]),-X,Y,-Z);tube(m,coude([(-.16,-.02,-e),(-.16,-.02,-.13),(.16,-.02,-.13),(.16,-.02,-e)],.05),.022,NOI,MAT,6);pave(m,B,0,.22,.20,.05,.05,CUIR,MAT,.01)
    for s in(-1,1):pave(m,B,s*cc*.8,0,.04,h*.92,.05,AC,PEINT,.01)
    if grand:
        for i in range(4):x=-.27+i*.18;tube(m,[(x,-.72,-.13),(x,-.40,-.13)],.04,DYN,PEINT,8)
        pave(m,B,0,-.56,.36,.04,.12,CUIR,MAT,.01)
    return m
garder('bouclier',bouclier(.50,.74,False));garder('bouclier_grand',bouclier(.86,1.12,True))
# le paquet : sept bâtons sanglés, une minuterie, des fils. Centré.
m=Tas();r=np.random.default_rng(8)
for i in range(7):
    a=i*math.pi/3;c=np.array([math.cos(a),0,math.sin(a)])*(.098 if i<6 else 0);d=r.uniform(-.02,.02);tour(m,(c+Y*(d-.21),X,-Z,Y),0,0,[(0,0),(.043,0),(.047,.012),(.047,.40),(.043,.42),(0,.42)],DYN if i%3 else '#cf5a2c',PEINT,8)
    tour(m,(c+Y*(d-.05),X,-Z,Y),0,0,[(.0485,0),(.0485,.09)],CR,MAT,8)
for y in(-.13,.12):anneau(m,(Y*y,X,-Z,Y),0,0,.138,.156,.045,NOI,MAT,12)
R=(np.array([0,.0,.145]),X,Y,Z);pave(m,R,0,0,.085,.075,.045,BLEU,PEINT,.012);disque(m,R,0,.012,.05,CR,PEINT,12,.047);plat(m,R,[(-.006,.012),(.006,.012),(.010,.05),(-.004,.05)],NOI,MAT,.050)
for i,(x,k) in enumerate(((-.05,ORA),(.0,CR),(.05,'#2a6f8f'))):tube(m,[(x,-.05,.17),(x*1.6,-.02,.20),(x*1.2,.16,.13),(x*.5,.225,.02)],.009,k,MAT,4)
garder('dynamite',m)
# le détonateur : une caisse, une poignée en T qu'on enfonce (à part, elle bouge), des bobines de fil
m=Tas();r=np.random.default_rng(2);bloc(m,(0,.32,0),(X,Y,Z),(.36,.32,.28),ORA,PEINT,.03);bloc(m,(0,.67,0),(X,Y,Z),(.40,.04,.32),BLEU,PEINT,.015)
for s in(-1,1):R=(np.array([0,.32,s*.28]),X*s,Y,Z*s);zebre(m,R,0,-.18,.33,.08,5,.008);main_noire(m,R,0,.10,.15,'#14141a',.012)
for s in(-1,1):bloc(m,(s*.37,.32,0),(X,Y,Z),(.02,.30,.05),AC,NU,.01)
tour(m,(np.array([0,.71,0]),X,-Z,Y),0,0,[(.09,0),(.09,.06),(.05,.09)],AC,NU,10)
for x,z,k in((.62,.1,ORA),(.60,-.38,BLEU)):
    R=(np.array([x,.0,z]),X,-Z,Y);tour(m,R,0,0,[(0,0),(.19,0),(.19,.03),(.10,.035),(.10,.23),(.19,.235),(.19,.265),(0,.265)],k,PEINT,14);tour(m,R,0,0,[(.155,.04),(.165,.13),(.155,.225)],NOI,MAT,14)
tube(m,pend((.36,.45,.1),(.62,.2,.1),.12,6),.014,NOI,MAT,4);tube(m,pend((.36,.45,-.1),(.60,.2,-.38),.14,6),.014,NOI,MAT,4);garder('detonateur',m)
m=Tas();tube(m,[(0,-.45,0),(0,.42,0)],.028,AC,NU,8);tube(m,[(-.24,.44,0),(.24,.44,0)],.042,NOI,MAT,8);garder('detonateur_poignee',m)
# le blindage : une porte de tôles vissées les unes sur les autres, de 0,5 x 3,1 x 2,8 m, centrée ; Barriere l'étire à sa taille
m=Tas();r=np.random.default_rng(14)
for s in(-1,1):
    R=(np.array([s*.17,0,0]),Z*-s,Y,X*s);pave(m,R,0,0,1.4,1.55,.05,'#3a4252',PEINT,.03)
    for x,y,w,h,t,c in((-.62,.72,.66,.70,.03,BLEU),(.66,.82,.62,.62,-.04,ORA),(-.70,-.72,.58,.72,-.02,'#8c4a34'),(.58,-.60,.72,.78,.03,BLEU),(.0,.10,.62,.44,.05,CR)):
        R2=dep(R,x,y,.05,t);pave(m,R2,0,0,w,h,.05,c,PEINT,.025);[rivet(m,R2,a*(w-.09),b*(h-.09),.04,AC,NU,.05) for a in(-1,1) for b in(-1,1)]
    main_noire(m,dep(R,0,.10,.05,.05),0,0,.34,'#14141a',.056);zebre(m,R,0,-1.36,1.3,.13,9,.115)
    for y in(1.30,-.02,-1.12):pave(m,R,0,y,1.40,.075,.13,AC,PEINT,.02);[rivet(m,R,q,y,.05,'#a8adb5',NU,.13) for q in np.linspace(-1.25,1.25,6)]
for z in(-1.4,1.4):bloc(m,(0,0,z*.97),(X,Y,Z),(.24,1.55,.06),AC,PEINT,.02)
bloc(m,(0,1.50,0),(X,Y,Z),(.24,.06,1.40),AC,PEINT,.02);garder('blindage',m)
if __name__=='__main__':
    J={}
    with open('/tmp/explosifs.bin','wb') as h_:
        def ec(a,t):o=h_.tell();h_.write(np.ascontiguousarray(a,dtype=t).tobytes());return o
        for n,q in MA.items():J[n]=dict(n=len(q['v']),nf=len(q['f']),v=ec(q['v'],'f4'),nr=ec(q['n'],'f4'),c=ec(q['c'],'f4'),u=ec(q['u'],'f4'),w=ec(q['w'],'f4'),f=ec(q['f'],'i4'))
    json.dump(J,open('/tmp/explosifs.json','w'));print({n:len(q['f']) for n,q in MA.items()})
