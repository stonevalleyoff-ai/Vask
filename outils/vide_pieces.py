"""Fabrique ce qui tombe dans le Grand Vide : la maison entière, et les débris (rochers, poutres, jarres, portes, bancs, bouts de dôme).
Usage : python3 outils/vide_pieces.py   puis   godot --headless -s outils/portes_range.gd -- vide_pieces vide_pieces
Matière : Bloc.peint(). La maison s'ouvre le long de x, ses mesures sont celles de MaisonChute.taille (6,4 x 5 x 5,2)."""
import sys,os,json,math,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from formes import M as Tas,pt,plaque,pave,bloc,tour,disque,anneau,tube,plat,pend,unit,PEINT,NU,MAT,LUEUR,PIERRE
MA={};X,Y,Z=np.eye(3);CL,CL2,CL3,OR,NUI,BOIS,BOIS2,IND,PRU,JAD,CRE='#dccfb4','#c9bb9f','#b7a688','#e0a83c','#3a4a68','#7a5236','#a77f55','#3f4f96','#86395f','#58a082','#e6d6b2'
def garder(n,m):v,nr,c,u,w,f=m.fini();MA[n]=dict(v=v,n=nr,c=c,u=u,w=w,f=f)
from vide_pieces_formes import caillou
def rocher(n,e,c):
    m=Tas()
    for k in range(n):p=r.normal(size=3)*e*.45*(k>0);caillou(m,p,e*(.75 if k==0 else r.uniform(.3,.5)),r,c[k%len(c)])
    return m
def maison(L=6.4,H=5.,P=5.2,e=.32,pl=2.,ph=2.6):
    m=Tas();h=np.array([L,H,P])/2
    bloc(m,(0,-h[1]+e/2,0),(X,Y,Z),(h[0]+.10,e/2,h[2]+.10),CL2,PIERRE,.05);bloc(m,(0,h[1]-e/2,0),(X,Y,Z),(h[0]+.16,e/2,h[2]+.16),CL,PIERRE,.07)
    for s in(-1,1):
        # les deux grands murs, percés d'un œil rond
        z=s*(h[2]-e/2)
        for x0,x1,y0,y1 in((-h[0],-1.,-h[1],h[1]),(1.,h[0],-h[1],h[1]),(-1.,1.,-h[1],-.5),(-1.,1.,1.5,h[1])):bloc(m,((x0+x1)/2,(y0+y1)/2,z),(X,Y,Z),((x1-x0)/2,(y1-y0)/2,e/2),CL,PIERRE,.0)
        for q in(1,-1):
            R0=(np.array([0,.5,s*h[2]+(0 if q>0 else -s*e)]),X*s*q,Y,Z*s*q);anneau(m,R0,0,0,.80,1.26,.10,CL2,PIERRE,20);anneau(m,R0,0,0,.74,.82,.14,OR,LUEUR,20)
        l=(P-pl)/2
        for k in(-1,1):bloc(m,(s*(h[0]-e/2),0,k*(h[2]-l/2)),(X,Y,Z),(e/2,h[1],l/2),CL,PIERRE,.0)
        d=H-e-ph;bloc(m,(s*(h[0]-e/2),h[1]-d/2,0),(X,Y,Z),(e/2,d/2,pl/2),CL,PIERRE,.0)
        # l'encadrement de la porte
        for t in np.linspace(0,math.pi,8):bloc(m,(s*(h[0]+.02),-h[1]+e+1.55+math.sin(t)*1.12,math.cos(t)*1.12),(X,unit(Y*math.sin(t)+Z*math.cos(t)),unit(Y*math.cos(t)-Z*math.sin(t))),(.14,.17,.24),[CL2,CL3][int(t*3)%2],PIERRE,.03)
        for k in(-1,1):bloc(m,(s*(h[0]+.02),-h[1]+e+.72,k*1.12),(X,Y,Z),(.14,.80,.17),CL2,PIERRE,.03)
        bloc(m,(s*(h[0]+.18),h[1]-.95,0),(X,Y,Z),(.05,.10,P/2-.1),OR,LUEUR,.0)
        for k in range(7):bloc(m,(s*(h[0]+.06),h[1]-.58,(k-3)*.72),(X,Y,Z),(.10,.16,.12),NUI,PIERRE,.02)
    # le toit : un dôme bas, et dessous, ce qui reste de la roche où elle tenait
    R1=(np.array([0,h[1],0]),X,-Z,Y);tour(m,R1,0,0,[(2.3,0),(2.3,.22),(2.0,.62),(1.35,1.02),(.5,1.22),(0,1.26)],CL2,PIERRE,22);tour(m,R1,0,0,[(.34,1.2),(.30,1.5),(.12,1.62),(0,1.9)],OR,LUEUR,10)
    r=np.random.default_rng(5)
    for k in range(26):
        x,z=r.uniform(-h[0],h[0]),r.uniform(-h[2],h[2]);g=1-max(abs(x)/h[0],abs(z)/h[2])*.6;s=r.uniform(.5,1.1);caillou(m,(x,-h[1]-.2-.9*g*r.random(),z),s*.75,r,['#b98a66','#a47358','#8d5f50'][k%3],9)
    # dedans : la table est encore mise
    f=-h[1]+e;tour(m,(np.array([0,f,-1.45]),X,-Z,Y),0,0,[(.16,0),(.12,.5),(.62,.56),(.66,.64),(0,.66)],BOIS2,MAT,14)
    for a in range(3):
        t=a*2.1+.4;p=np.array([math.cos(t)*.36,f+.67,-1.45+math.sin(t)*.36]);tour(m,(p,X,-Z,Y),0,0,[(.06,0),(.13,.03),(.15,.08)],[JAD,CRE,IND][a],MAT,9);tour(m,(np.array([math.cos(t)*1.05,f,-1.45+math.sin(t)*.72]),X,-Z,Y),0,0,[(.20,0),(.22,.10),(.22,.36),(.0,.40)],[PRU,IND,JAD][a],MAT,10)
    for k,(x,c) in enumerate(((-2.2,IND),(-1.5,PRU),(1.5,JAD),(2.2,IND))):
        tour(m,(np.array([x,f,1.95]),X,-Z,Y),0,0,[(.16,0),(.26,.18),(.30,.42),(.20,.70),(.13,.78),(.17,.86)],[BOIS2,CL3,'#a4583c','#c78a52'][k],MAT,11)
    for q0,q1,c in((0,.5,PRU),(.5,.7,CRE),(.7,1.2,IND),(1.2,1.35,CRE),(1.35,1.6,JAD)):anneau(m,(np.array([.2,f+.005,.55]),X,-Z,Y),0,0,q0,q1,.025,c,MAT,24)
    for x in(-2.4,2.4):
        P_=[np.array([x+.5*math.sin(t*5),h[1]-e-.05-.0*t,-2.1+t*4.2]) for t in np.linspace(0,1,6)];tube(m,P_,.02,CRE,MAT,3,False)
    tube(m,[(0,h[1]-e,0),(0,h[1]-1.2,0)],.018,'#c9b791',MAT,3,False);tour(m,(np.array([0,h[1]-1.55,0]),X,-Z,Y),0,0,[(.0,-.06),(.16,.0),(.17,.24),(.10,.34)],'#ffcf7a',LUEUR,9)
    return m
garder('maison',maison())
r=np.random.default_rng(9)
garder('rocher_a',rocher(4,1.7,['#c18f6a','#a9765a','#d9b288']));garder('rocher_b',rocher(3,1.,['#8d6358','#a9765a','#77566a']))
m=Tas();tube(m,[(-1.7,0,0),(-.4,.06,.03),(1.6,-.04,0)],[.17,.19,.15],BOIS,MAT,7);tube(m,[(.4,.05,0),(.75,.7,.1)],[.10,.05],BOIS2,MAT,5);anneau(m,(np.array([-1.,.03,0]),Y,Z,X),0,0,.17,.23,.16,CL3,PIERRE,8);garder('poutre',m)
m=Tas();tour(m,(np.array([0,-.5,0]),X,-Z,Y),0,0,[(.0,0),(.18,.0),(.36,.28),(.40,.55),(.24,.86),(.16,.96),(.22,1.06)],'#a4583c',MAT,11);anneau(m,(np.array([0,.02,0]),X,-Z,Y),0,0,.36,.41,.10,CRE,MAT,12);garder('jarre',m)
m=Tas()
for k in range(4):bloc(m,((k-1.5)*.36,0,0),(X,Y,Z),(.17,1.05,.05),[BOIS,BOIS2,'#8a6242',BOIS][k],MAT,.02)
for y in(-.7,.7):bloc(m,(0,y,.07),(X,Y,Z),(.72,.09,.04),CL3,PIERRE,.01)
anneau(m,(np.array([.45,0,.07]),X,Y,Z),0,0,.10,.16,.05,OR,PEINT,10);garder('porte',m)
m=Tas()
for i in range(5):
    a=i*.28-.56
    for j in range(3):b=.35+j*.28;n=np.array([math.sin(a)*math.cos(b),math.sin(b),math.cos(a)*math.cos(b)]);u=unit(np.cross(Y,n));bloc(m,n*2.1-np.array([0,1.5,1.5]),(u,np.cross(n,u),n),(.30*math.cos(b)+.04,.30,.09),[CL,CL2,CL3][(i+j)%3],PIERRE,.03)
garder('dome',m)
m=Tas();bloc(m,(0,.22,0),(X,Y,Z),(.95,.06,.24),BOIS2,MAT,.02)
for s in(-1,1):bloc(m,(s*.7,-.03,0),(X,Y,Z),(.07,.22,.20),BOIS,MAT,.02)
garder('banc',m)
b=bytearray();d={}
for n,m in MA.items():
    e={'n':len(m['v']),'nf':len(m['f'])}
    for q,k,t in(('v','v','f4'),('nr','n','f4'),('c','c','f4'),('u','u','f4'),('w','w','f4'),('f','f','i4')):
        if k in m:e[q]=len(b);b+=np.ascontiguousarray(m[k],t).tobytes()
    d[n]=e
json.dump(d,open('/tmp/vide_pieces.json','w'));open('/tmp/vide_pieces.bin','wb').write(b);print('pièces du Vide :',{n:len(m['f']) for n,m in MA.items()})
