"""Fabrique ce qui tourne dans la prise d'eau : la grande roue et ses augets, le manège, les seaux de la noria.
Usage : python3 outils/prise_pieces.py   puis   godot --headless -s outils/portes_range.gd -- prise_pieces prise_pieces
Matière : Bloc.peint(). La roue tourne autour de z, le manège autour de y. Les mesures sont celles de scripts/roue_vive.gd et scripts/noria.gd."""
import sys,os,json,math,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from formes import M as Tas,pt,plaque,pave,bloc,tour,disque,anneau,tube,plat,pend,unit,PEINT,NU,MAT,LUEUR,PIERRE
MA={};X,Y,Z=np.eye(3);CL,CL2,CL3,OR,NUI,JAD='#dccfb4','#c9bb9f','#b7a688','#e0a83c','#3a4a68','#4f9a86'
def garder(n,m):v,nr,c,u,w,f=m.fini();MA[n]=dict(v=v,n=nr,c=c,u=u,w=w,f=f)
def roue(r=7.0,nb=8):
    m=Tas()
    for s in(-1,1):
        R=(np.array([0,0,s*1.42]),X*s,Y,Z*s)
        # la jante : des claveaux de deux tons, un filet d'or, des dents qui prennent l'eau
        for k in range(32):
            a=(k+.5)*math.tau/32;d=X*math.cos(a)+Y*math.sin(a);t=Y*math.cos(a)-X*math.sin(a);bloc(m,d*(r-.42)+Z*s*1.42,(d,t,Z),(.44,(r-.42)*math.pi/32-.03,.17),[CL,CL2,CL,CL3][k%4],PIERRE,.05)
        anneau(m,R,0,0,r-1.16,r-1.04,.24,OR,LUEUR,40);anneau(m,R,0,0,2.1,2.7,.30,CL2,PIERRE,24);anneau(m,R,0,0,1.55,1.72,.34,OR,LUEUR,20)
        for k in range(nb):
            a=(k+.5)*math.tau/nb;d=X*math.cos(a)+Y*math.sin(a);t=Y*math.cos(a)-X*math.sin(a)
            bloc(m,d*(r*.5+.55)+Z*s*1.42,(d,t,Z),(r*.5-1.6,.20,.12),CL2,PIERRE,.05);bloc(m,d*(r*.5+.55)+Z*s*1.50,(d,t,Z),(r*.5-2.1,.05,.08),OR,LUEUR,.0)
            tour(m,(d*(r-1.7)+Z*s*1.52,X*s,Y,Z*s),0,0,[(.42,0),(.42,.10),(.28,.20),(0,.24)],NUI,PIERRE,10)
    tour(m,(np.array([0,0,-2.1]),X,Y,Z),0,0,[(0,0),(.62,0),(.86,.16),(.86,.5),(1.25,.62),(1.25,3.58),(.86,3.7),(.86,4.04),(.62,4.2),(0,4.2)],CL,PIERRE,20)
    for k in range(nb):          # des croisillons entre les deux flancs
        a=(k+.5)*math.tau/nb;p=(X*math.cos(a)+Y*math.sin(a))*(r-.5);tube(m,[p-Z*1.4,p+Z*1.4],.11,CL3,PIERRE,6)
    return m
def auget(l=3.0,p=2.3):
    m=Tas();bloc(m,(0,-.14,0),(X,Y,Z),(l/2,.14,p/2),CL,PIERRE,.05)
    for s in(-1,1):bloc(m,(0,.02,s*(p/2-.10)),(X,Y,Z),(l/2-.12,.02,.045),OR,LUEUR,.0);bloc(m,(s*(l/2-.22),-.44,0),(X,Y,Z),(.10,.22,p/2-.12),CL3,PIERRE,.04)
    for k in range(4):bloc(m,((k-1.5)*.62,.012,0),(X,Y,Z),(.27,.012,p/2-.34),[CL2,CL3][k%2],PIERRE,.01)
    tour(m,(np.array([0,-.28,0]),X,Z,-Y),0,0,[(1.0,0),(.92,.26),(.6,.5),(0,.58)],CL2,PIERRE,14);anneau(m,(np.array([0,-.40,0]),X,Z,-Y),0,0,.93,1.03,.07,OR,LUEUR,16)
    return m
def manege(r=6.2,nb=6):
    m=Tas();R=(np.zeros(3),X,-Z,Y)
    tour(m,(np.array([0,-2.6,0]),X,-Z,Y),0,0,[(0,0),(.5,.1),(1.3,.9),(1.7,1.7),(1.7,2.5),(2.0,2.6),(2.0,2.95),(1.6,3.05),(1.6,3.3),(1.2,3.5),(0,3.55)],CL,PIERRE,22)
    for y,q in((.12,2.06),(.60,1.66),(-1.0,1.76)):anneau(m,(np.array([0,y,0]),X,-Z,Y),0,0,q-.1,q+.05,.10,OR,LUEUR,24)
    for k in range(8):a=k*math.tau/8;d=X*math.cos(a)+Z*math.sin(a);bloc(m,d*.82+Y*.95,(d,Y,np.cross(Y,d)),(.30,.03,.12),NUI,PIERRE,.02)
    for k in range(nb):
        a=k*math.tau/nb;d=X*math.cos(a)+Z*math.sin(a);t=np.cross(Y,d);bloc(m,d*(r*.5+.4)-Y*.42,(d,Y,t),(r*.5-1.0,.22,.30),CL2,PIERRE,.06);bloc(m,d*(r*.5+.4)-Y*.19,(d,Y,t),(r*.5-1.3,.02,.06),OR,LUEUR,.0)
        tube(m,[d*1.7-Y*1.6,d*3.2-Y*1.2,d*(r-1.2)-Y*.62],[.20,.16,.12],CL3,PIERRE,7)
    for k in range(36):a=(k+.5)*math.tau/36;d=X*math.cos(a)+Z*math.sin(a);bloc(m,d*(r-1.75)-Y*.40,(d,Y,np.cross(Y,d)),(.20,.16,(r-1.75)*math.pi/36-.02),[CL,CL2][k%2],PIERRE,.04)
    return m
def plateau(l=3.0,p=2.8):
    m=Tas();bloc(m,(0,-.175,0),(X,Y,Z),(l/2,.175,p/2),CL,PIERRE,.06);R=(np.array([0,.0,0]),X,-Z,Y)
    anneau(m,R,0,0,.92,1.02,.02,OR,LUEUR,24);anneau(m,R,0,0,.45,.70,.015,CL3,PIERRE,20);anneau(m,R,0,0,1.12,1.28,.015,CL2,PIERRE,24)
    for a in(-1,1):
        for b in(-1,1):tour(m,(np.array([a*(l/2-.2),0,b*(p/2-.2)]),X,-Z,Y),0,0,[(.13,0),(.13,.05),(0,.09)],NUI,PIERRE,8)
    for s in(-1,1):bloc(m,(s*(l/2+.02),-.17,0),(X,Y,Z),(.02,.05,p/2-.2),OR,LUEUR,.0)
    tour(m,(np.array([0,-.35,0]),X,Z,-Y),0,0,[(1.15,0),(1.0,.20),(.55,.42),(0,.48)],CL2,PIERRE,14)
    return m
def seau(q=2.5):
    m=Tas();h=q/2;bloc(m,(0,-.12,0),(X,Y,Z),(h,.12,h),CL,PIERRE,.05);R=(np.zeros(3),X,-Z,Y);anneau(m,R,0,0,.62,.72,.015,OR,LUEUR,20);anneau(m,R,0,0,.86,1.05,.012,CL3,PIERRE,22)
    tour(m,(np.array([0,-.24,0]),X,Z,-Y),0,0,[(1.12,0),(1.05,.45),(.70,.85),(0,.95)],JAD,MAT,14);anneau(m,(np.array([0,-.36,0]),X,Z,-Y),0,0,1.06,1.16,.07,OR,LUEUR,18)
    # l'attache, du côté de la chaîne (vers -x)
    bloc(m,(-h-.10,.55,0),(X,Y,Z),(.10,.78,.50),CL2,PIERRE,.05);anneau(m,(np.array([-h-.02,.80,0]),Z,Y,X),0,0,.16,.30,.05,OR,LUEUR,14)
    for s in(-1,1):tube(m,[(-h,1.2,s*.42),(-h*.4,.62,s*(h-.12)),(h*.3,.36,s*(h-.10))],.05,CL3,PIERRE,6)
    return m
def maillon():
    m=Tas()
    for s in(-1,1):bloc(m,(0,0,s*.30),(X,Y,Z),(.07,.46,.07),CL3,PIERRE,.03)
    for y in(-.42,.42):tube(m,[(0,y,-.36),(0,y,.36)],.09,NUI,PIERRE,5,False)
    return m
def bouche(r=2.05,l=2.3):
    """la prise d'eau, côté aqueduc : un gros tuyau de pierre qui sort de la roche, et son fond noir. Il regarde vers +z, son bord est en z = 0"""
    m=Tas();R=(np.zeros(3),X,Y,Z)
    for k in range(20):
        a=(k+.5)*math.tau/20;d=X*math.cos(a)+Y*math.sin(a);t=Y*math.cos(a)-X*math.sin(a);bloc(m,d*(r+.34)-Z*.35,(d,t,Z),(.34+.08*(k%2),(r+.34)*math.pi/20-.02,.42),[CL,CL2][k%2],PIERRE,.06)
        bloc(m,d*(r+.22)-Z*(l/2+.4),(d,t,Z),(.24,(r+.22)*math.pi/20-.01,l/2-.3),[CL2,CL3][k%2],PIERRE,.04)
    anneau(m,R,0,0,r-.02,r+.07,.06,OR,LUEUR,40)
    tour(m,(np.array([0,0,-l+.1]),X,Y,Z),0,0,[(r+.1,0),(0,0)],'#0b1620',MAT,28)
    for q0,q1,z in((1.30,1.38,.04),(.62,.68,.04)):anneau(m,(np.array([0,0,-l+.1]),X,Y,Z),0,0,q0,q1,z,OR,LUEUR,30)
    for s in(-1,1):bloc(m,(s*(r+.55),-r*.62,-.2),(X,Y,Z),(.55,r*.40,.6),CL2,PIERRE,.06)
    bloc(m,(0,-r+.02,-.2),(X,Y,Z),(1.5,.10,.75),CL,PIERRE,.04)
    return m
def vanne(r=2.02):
    m=Tas();R=(np.array([0,0,-.22]),X,Y,Z);tour(m,R,0,0,[(0,0),(r-.10,0),(r,.08),(r,.36),(r-.10,.44),(0,.44)],CL2,PIERRE,36)
    for q0,q1,c,k in((r-.36,r-.12,CL,PIERRE),(r-.52,r-.44,'#c8452f',LUEUR),(1.0,1.30,NUI,PIERRE),(.42,.50,'#c8452f',LUEUR),(0.,.24,CL,PIERRE)):anneau(m,(np.array([0,0,.22]),X,Y,Z),0,0,q0,q1,.07,c,k,34)
    for k in range(8):a=k*math.tau/8;d=X*math.cos(a)+Y*math.sin(a);bloc(m,d*1.15+Z*.27,(d,np.cross(Z,d),Z),(.10,.05,.05),CL,PIERRE,.02);bloc(m,d*1.72+Z*.24,(d,np.cross(Z,d),Z),(.07,.07,.05),NUI,PIERRE,.02)
    return m
for n,f in(('bouche',bouche),('vanne',vanne),('roue',roue),('auget',auget),('manege',manege),('plateau',plateau),('seau',seau),('maillon',maillon)):garder(n,f())
b=bytearray();d={}
for n,m in MA.items():
    e={'n':len(m['v']),'nf':len(m['f'])}
    for q,k,t in(('v','v','f4'),('nr','n','f4'),('c','c','f4'),('u','u','f4'),('w','w','f4'),('f','f','i4')):
        if k in m:e[q]=len(b);b+=np.ascontiguousarray(m[k],t).tobytes()
    d[n]=e
json.dump(d,open('/tmp/prise_pieces.json','w'));open('/tmp/prise_pieces.bin','wb').write(b);print('pièces de la prise :',{n:len(m['f']) for n,m in MA.items()})
