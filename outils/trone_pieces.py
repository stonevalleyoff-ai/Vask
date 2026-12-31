"""Fabrique les pièces du Trône : le disque de l'arène et ses bords qui tombent, les piliers, la vaisselle du Géant, et la ville au loin.
Usage : python3 outils/trone_pieces.py   puis   godot --headless -s outils/portes_range.gd -- trone_pieces trone_pieces
Matière : Bloc.peint(). Les rayons de l'arène (9 et 12,5) sont ceux de scripts/geant.gd et scripts/trone.gd."""
import sys,os,json,math,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from formes import M as Tas,pt,plaque,pave,bloc,tour,disque,anneau,tube,plat,pend,unit,PEINT,NU,MAT,LUEUR,PIERRE
from vide_pieces_formes import caillou
MA={};X,Y,Z=np.eye(3);CL,CL2,CL3,OR,NUI,IND,PRU,JAD='#dccfb4','#c9bb9f','#b7a688','#e0a83c','#3a4a68','#3f4f96','#86395f','#58a082'
R0,R1,NS=9.0,12.5,10;H=(np.zeros(3),X,-Z,Y);r=np.random.default_rng(9)
def garder(n,m):v,nr,c,u,w,f=m.fini();MA[n]=dict(v=v,n=nr,c=c,u=u,w=w,f=f)
def part(m,q0,q1,a0,a1,y0,y1,c,k=PIERRE,n=None):
    """une part de couronne, de q0 à q1, de l'angle a0 à a1, entre deux hauteurs"""
    n=n or max(1,int((a1-a0)*q1/1.0));A=np.linspace(a0,a1,n+1);d=np.stack([np.cos(A),np.zeros(n+1),-np.sin(A)],1);u=np.array([0,1.,0])
    def nappe(P,Q,N):
        V=np.concatenate([P,Q]);F=[t for i in range(n) for t in((i,i+1,n+1+i),(i+1,n+2+i,n+1+i))];m.add(V,np.concatenate([N,N]),c,k,F)
    U=np.tile(u,(n+1,1));nappe(d*q0+u*y1,d*q1+u*y1,U);nappe(d*q1+u*y1,d*q1+u*y0,d)
    if q0>.05:nappe(d*q0+u*y1,d*q0+u*y0,-d)
    nappe(d*q0+u*y0,d*q1+u*y0,-U)
    for a in(0,-1):
        t=np.array([d[a][2],0,-d[a][0]])*(1 if a==0 else -1);m.add([d[a]*q0+u*y0,d[a]*q1+u*y0,d[a]*q1+u*y1,d[a]*q0+u*y1],t,c,k,[(0,1,2),(0,2,3)])
T=math.tau
# ------------------------------------------------------------------ le disque : des dalles en couronnes, une spirale d'or, un œil au milieu
m=Tas();part(m,0.,R0,0,T,-1.6,-.06,CL3)
for q0,q1,nb,cs in((.0,1.1,1,[NUI]),(1.7,3.3,10,[CL,CL2]),(3.9,5.7,16,[CL2,CL,CL3,CL]),(6.5,8.3,22,[CL,CL2])):
    for k in range(nb):
        if r.random()<.05 and nb>1:continue
        e=.03/max(q1,1);part(m,q0+.03,q1-.03,k*T/nb+e,(k+1)*T/nb-e,-.3,r.uniform(-.012,.012),cs[k%len(cs)])
for q0,q1 in((1.2,1.32),(3.5,3.62),(5.95,6.05),(6.2,6.26)):anneau(m,H,0,0,q0,q1,.02,OR,LUEUR,60)
for k in range(3):tube(m,[(math.cos(a)*q,.012,-math.sin(a)*q) for a,q in((k*T/3+t*1.9,1.3+t*7.4) for t in np.linspace(0,1,26))],.05,OR,LUEUR,4,False)
for k in range(24):a=(k+.5)*T/24;d=X*math.cos(a)-Z*math.sin(a);bloc(m,d*8.62+Y*.0,(d,Y,np.cross(d,Y)),(.16,.03,.42),NUI,PIERRE,.02)
tour(m,(np.array([0,-1.5,0]),X,Z,-Y),0,0,[(R0,0),(R0-.4,.7),(7.4,1.6),(6.6,1.9),(6.2,3.2),(5.2,4.4),(4.6,5.4)],CL2,PIERRE,36)
for q,y in((8.95,-.9),(7.0,-3.3)):anneau(m,(Y*y,X,-Z,Y),0,0,q-.05,q+.08,.14,OR,LUEUR,48)
garder('disque',m)
# ------------------------------------------------------------------ un bord : un dixième de couronne. Il se détache
m=Tas();a=math.pi/NS;e=.006;part(m,R0+.04,R1,-a+e,a-e,-1.5,-.05,CL3);n=4
for k in range(n):t0=-a+2*a*k/n;part(m,R0+.12,R1-.75,t0+.006,t0+2*a/n-.006,-.3,[.0,-.012,.01,-.004][k],[CL2,CL][k%2])
part(m,R1-.68,R1+.10,-a+e,a-e,-.5,.10,CL2)
for s in(-1,1):d=X*math.cos(s*a*.62)-Z*math.sin(s*a*.62);tour(m,(d*(R1-.30)+Y*.08,X,-Z,Y),0,0,[(.26,0),(.26,.10),(.16,.16),(.12,.34),(0,.40)],NUI,PIERRE,10)
tube(m,[(math.cos(t)*(R0+.0),.012,-math.sin(t)*(R0+.0)) for t in np.linspace(-a*.97,a*.97,9)],.05,OR,LUEUR,4,False);tube(m,[(math.cos(t)*(R1+.12),-.25,-math.sin(t)*(R1+.12)) for t in np.linspace(-a*.95,a*.95,9)],.07,OR,LUEUR,5,False)
for k in range(16):q=r.uniform(R0+.5,R1-.3);t=r.uniform(-a*.8,a*.8);caillou(m,(math.cos(t)*q,-1.5-r.uniform(0,.5),-math.sin(t)*q),r.uniform(.4,.9),r,['#b08a76','#9b7a72','#c9a888'][k%3],9)
garder('bord',m)
# ------------------------------------------------------------------ la vaisselle du Géant : une tasse, une cuillère. Tout est à son échelle
m=Tas();prof=[(2.2,0),(2.5,.12),(2.75,.5),(3.02,1.4),(3.12,2.6),(3.2,3.35),(3.12,3.5),(2.88,3.42),(2.80,2.6),(2.66,1.4),(2.40,.62),(0,.45)]
tour(m,H,0,0,prof,'#cfe0d6',PIERRE,34)
for y,q in((.95,2.92),(2.95,3.17)):anneau(m,(Y*y,X,-Z,Y),0,0,q-.02,q+.05,.10,OR,LUEUR,40)
for k in range(14):
    t=k*T/14;d=X*math.cos(t)-Z*math.sin(t);u=np.cross(Y,d);Rk=(d*3.07+Y*1.95,u,Y,d);anneau(m,Rk,0,0,.34,.46,.07,[IND,JAD][k%2],PIERRE,14);tour(m,Rk,0,0,[(.16,0),(.14,.06),(0,.09)],[IND,JAD][k%2],PIERRE,10)
tube(m,[(3.05+1.15*math.sin(t),1.85+1.05*math.cos(t),0) for t in np.linspace(.12,math.pi-.12,13)],.26,'#cfe0d6',PIERRE,9)
garder('tasse',m)
m=Tas();LC=14.6          # la cuillère : le manche le long de x, le creux au bout, vers -x. On marche dessus
P=[(-1.0,0.),(0.,.05),(2.,.12),(6.,.10),(10.,.05),(13.4,.0)];W=[.62,.70,.80,.92,1.05,1.20]
for i in range(len(P)-1):
    (x0,y0),(x1,y1)=P[i],P[i+1];w0,w1=W[i],W[i+1];u=unit((x1-x0,y1-y0,0));n=np.array([-u[1],u[0],0])
    for k in(-1,1):
        m.add([(x0,y0,0),(x1,y1,0),(x1,y1+.06,k*w1),(x0,y0+.06,k*w0)],n,CL if k>0 else CL2,PIERRE,[(0,1,2),(0,2,3)]);m.add([(x0,y0-.34,0),(x1,y1-.34,0),(x1,y1+.06,k*w1),(x0,y0+.06,k*w0)],-n+Z*k*.5,CL3,PIERRE,[(0,2,1),(0,3,2)])
        tube(m,[(x0,y0+.09,k*w0),(x1,y1+.09,k*w1)],.07,OR,LUEUR,5,False)
for k in range(12):x=.4+k*1.08;bloc(m,(x,np.interp(x,[p[0] for p in P],[p[1] for p in P])+.05,0),(X,Y,Z),(.10,.05,.55),NUI,PIERRE,.02)
tour(m,(np.array([-3.0,-.25,0]),X,-Z,Y),0,0,[(0,-.55),(1.3,-.40),(1.95,-.05),(2.2,.40),(2.10,.48),(1.85,.10),(1.2,-.22),(0,-.34)],CL2,PIERRE,26);tour(m,(np.array([13.6,.02,0]),X,-Z,Y),0,0,[(1.35,-.3),(1.45,0),(1.3,.12),(0,.14)],CL2,PIERRE,20);anneau(m,(np.array([13.6,.15,0]),X,-Z,Y),0,0,.7,.82,.03,OR,LUEUR,20)
garder('cuillere',m)
# ------------------------------------------------------------------ un pilier carré, gravé : on rebondit de l'un à l'autre
m=Tas()
for k in range(6):bloc(m,(0,.62+k*1.24,0),(X,Y,Z),(.55-.02*(k%2),.60,1.6-.03*(k%2)),[CL,CL2,CL3][k%3],PIERRE,.05)
bloc(m,(0,7.62,0),(X,Y,Z),(.72,.20,1.8),CL,PIERRE,.06)
for s in(-1,1):
    for y in(1.24,3.72,6.2):bloc(m,(s*.555,y,0),(X,Y,Z),(.02,.05,1.5),OR,LUEUR,.0)
    for y in(2.5,5.0):anneau(m,(np.array([s*.54,y,0]),Z*-s,Y,X*s),0,0,.50,.66,.05,NUI,PIERRE,20);anneau(m,(np.array([s*.54,y,0]),Z*-s,Y,X*s),0,0,.26,.32,.06,OR,LUEUR,16)
garder('pilier',m)
# ------------------------------------------------------------------ la ville, très loin : des tours rondes, des dômes, des ponts. Personne aux fenêtres
m=Tas();TON=['#a9b7c6','#b6c1cb','#9cabbf','#c3cad0']
for k in range(50):
    t=(r.random()**.8)*(1 if r.random()<.5 else -1);x=t*92.;z=-r.uniform(0,46)*(1-abs(t)*.4);h=(r.uniform(14,34)+46*math.exp(-(x/26)**2)*r.uniform(.5,1.))*(1-.45*abs(t));q=r.uniform(2.2,5.4)*(1-.3*abs(t));c=TON[k%4];Rk=(np.array([x,0,z]),X,-Z,Y)
    tour(m,Rk,0,0,[(q*1.15,0),(q*1.0,h*.35),(q*1.12,h*.37),(q*.92,h*.40),(q*.84,h*.78),(q*1.02,h*.80),(q*.98,h*.84),(q*.70,h*.93),(0,h*1.05)],c,PIERRE,8)
    if k%3==0:tour(m,Rk,0,0,[(q*.10,h*1.04),(q*.16,h*1.09),(0,h*1.20)],OR,LUEUR,6)
    if k%2==0:
        for j in range(3):a=r.uniform(-1.,1.);d=X*math.sin(a)+Z*math.cos(a);bloc(m,Rk[0]+d*q*.95+Y*h*(.45+.12*j),(np.cross(Y,d),Y,d),(.22,.55,.10),'#ffe6a8',LUEUR,.0)
for k in range(9):a=r.uniform(-60,60);b=a+r.uniform(10,20);y=r.uniform(9,24);tube(m,[(a,y,-6),((a+b)/2,y+2.2,-6),(b,y,-6)],.7,TON[1],PIERRE,5,False)
tour(m,(np.array([0,-26.,-20]),X,-Z,Y),0,0,[(30,0),(70,14),(104,24),(106,27),(0,28)],'#93a1b4',PIERRE,30)
garder('ville',m)
b=bytearray();d={}
for n,m in MA.items():
    e={'n':len(m['v']),'nf':len(m['f'])}
    for q,k,t in(('v','v','f4'),('nr','n','f4'),('c','c','f4'),('u','u','f4'),('w','w','f4'),('f','f','i4')):
        if k in m:e[q]=len(b);b+=np.ascontiguousarray(m[k],t).tobytes()
    d[n]=e
json.dump(d,open('/tmp/trone_pieces.json','w'));open('/tmp/trone_pieces.bin','wb').write(b);print('pièces du Trône :',{n:len(m['f']) for n,m in MA.items()})
