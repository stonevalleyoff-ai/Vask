"""Sculpte le Géant de pierre, le gardien du Trône : des blocs qui flottent les uns près des autres, tenus par des fils d'or.
Usage : python3 outils/geant_pieces.py   puis   godot --headless -s outils/portes_range.gd -- geant_pieces geant_pieces
Matière : Bloc.peint(). Chaque pièce est centrée sur son articulation ; les bras et les avant-bras pendent vers -y, la main s'ouvre vers -y, paume vers +z.
Les mesures sont celles de scripts/geant.gd."""
import sys,os,json,math,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from scipy.ndimage import map_coordinates
from skimage.measure import marching_cubes
import fast_simplification as fs
from formes import M as Tas,hexa,pt,plaque,pave,bloc,tour,disque,anneau,tube,plat,pend,unit,PEINT,NU,MAT,LUEUR,PIERRE
from vide_pieces_formes import caillou
MA={};X,Y,Z=np.eye(3);CL,CL2,CL3,OR,NUI='#dccfb4','#c9bb9f','#b7a688','#e0a83c','#3a4a68'
STR=[hexa(c) for c in('#c9a888','#b08a76','#d8c3a0','#9b7a72','#c2a184','#cfb592')];VERT=[hexa(c) for c in('#4f7d4a','#7a9a50')];CREUX=hexa('#5b5570')
def garder(n,m):v,nr,c,u,w,f=m.fini();MA[n]=dict(v=v,n=nr,c=c,u=u,w=w,f=f)
_B=np.random.default_rng(12).random((24,24,24))
def bruit(p,e):return map_coordinates(_B,((p/e+7.3)%22+.5).reshape(3,-1),order=3,mode='wrap').reshape(p.shape[1:])
def lis(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def boite(p,c,d,r):q=np.abs(p-np.array(c)[:,None,None,None])-(np.array(d)[:,None,None,None]-r);return np.sqrt((np.maximum(q,0)**2).sum(0))+np.minimum(q.max(0),0)-r
def boule(p,c,r):return np.sqrt(((p-np.array(c)[:,None,None,None])**2).sum(0))-r
def fond(p,c,axe,r,l):
    """un trou rond : l'axe, le rayon, la demi-profondeur"""
    d=p-np.array(c)[:,None,None,None];a=np.array(axe,float);h=(d*a[:,None,None,None]).sum(0);return np.maximum(np.sqrt(np.maximum((d**2).sum(0)-h*h,0))-r,np.abs(h)-l)
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def sculpter(m,f,demi,pas,tri,mousse=.55,strate=1.15,ph=0.,rug=.16,sillons=()):
    """un bloc de pierre : f donne la distance (négatif dedans). Les strates changent de ton, la mousse pousse sur le dessus, les sillons sont des bandes gravées (hauteur, demi-largeur)"""
    demi=np.array(demi,float)+.6;ax=[np.arange(-d,d+pas,pas) for d in demi];p=np.array(np.meshgrid(*ax,indexing='ij'));d=f(p)+(bruit(p,2.6)-.5)*rug*2.4+(bruit(p,.9)-.5)*rug*.5
    for y,l in sillons:d=np.maximum(d,-np.maximum(np.maximum(np.abs(p[1]-y)-l,d-0.),-(d+.16))) if False else d+.17*lis(l+.05,l-.03,np.abs(p[1]-y))
    v,t,_,_=marching_cubes(d,0,spacing=(pas,)*3);v=v-demi;G=np.gradient(d,pas);v,t=fs.simplify(v.astype('f4'),t.astype('i4'),target_reduction=max(0.,1-tri/len(t)));v=v.astype(float)
    n=np.stack([map_coordinates(g,((v+demi)/pas).T,order=1,mode='nearest') for g in G],1);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    # la couleur se pose par face : les bords des strates restent nets
    P=v[t].reshape(-1,3);N=n[t].reshape(-1,3);c=v[t].mean(1);nf=n[t].mean(1);k=np.floor((c[:,1]+ph+.35*np.sin(c[:,0]*.7+c[:,2]*.5))/strate).astype(int);C=np.array([STR[(i*7+3)%len(STR)] for i in k])
    b=map_coordinates(_B,((c.T/2.1+3.1)%22+.5),order=1);vert=nf[:,1]*1.1+(b-.5)*1.3;C[vert>1.-mousse*.5]=VERT[0];C[vert>1.22-mousse*.5]=VERT[1]
    for y,l in sillons:C[np.abs(c[:,1]-y)<l]=CREUX
    m.add(P,N,np.repeat(C,3,0),PIERRE,np.arange(len(P)).reshape(-1,3))
def touffe(m,c,r_,e=1.):
    """une touffe d'herbe ou un petit buisson accroché à la pierre"""
    for k in range(9):a=r_.uniform(0,6.28);d=np.array([math.cos(a),r_.uniform(.8,1.8),math.sin(a)]);d/=np.linalg.norm(d);u=unit(np.cross(d,Y)+1e-3);L=r_.uniform(.5,1.1)*e;q=np.array(c,float)+d*.05;m.add([q-u*.10*e,q+u*.10*e,q+d*L],unit(np.cross(u,d)),VERT[k%2],MAT,[(0,1,2),(0,2,1)])
def cercles(m,R,L):
    for q0,q1,c,k in L:anneau(m,R,0,0,q0,q1,.10 if k!=LUEUR else .12,c,k,34)
r=np.random.default_rng(4)
# ------------------------------------------------------------------ la tête : un bloc doux, deux yeux ronds, un front gravé, une couronne de pierres cassées
m=Tas()
def f(p):
    x,y,z=p;d=boite(p,(0,.35,0),(2.35,2.5,2.05),.95);d=smin(d,boite(p,(0,-2.1,.35),(1.55,.95,1.55),.6),.6);d=smin(d,boite(p,(0,1.35,1.75),(2.2,.42,.75),.35),.35);d=smin(d,boite(p,(0,.0,2.0),(.42,1.5,.55),.3),.4)
    for s in(-1,1):d=np.maximum(d,-boule(p,(s*1.05,.38,2.35),.78));d=smin(d,fond(p,(s*2.45,.3,-.1),(1,0,0),1.15,.45)-.1,.25)
    return np.maximum(d,-boite(p,(0,-1.62,2.2),(.95,.09,.6),.05))
sculpter(m,f,(3.1,3.3,3.),.17,2600,mousse=.75,ph=.4,sillons=((-.95,.07),))
for s in(-1,1):cercles(m,(np.array([s*2.98,.3,-.1]),Z*-s,Y,X*s),((.80,.98,CL,PIERRE),(.60,.68,OR,LUEUR),(.0,.30,NUI,PIERRE)))
Rf=(np.array([0,2.15,2.08]),X,unit(Y-Z*.16),unit(Z+Y*.16));cercles(m,Rf,((.46,.60,CL,PIERRE),(.32,.38,OR,LUEUR),(.0,.16,OR,LUEUR)))
for k in range(9):
    a=(k-4)*.36;q=np.array([math.sin(a)*2.1,2.55+.25*math.cos(a*1.6),math.cos(a)*1.55-.5]);h=[1.5,.7,1.9,1.1,2.6,.9,1.7,.5,1.3][k];d=unit(np.array([math.sin(a)*.35,1.,math.cos(a)*.12-.1]));u=unit(np.cross(d,Z));bloc(m,q+d*h*.42,(u,d,np.cross(u,d)),(.34,h*.5,.30),[CL,CL2,CL3][k%3],PIERRE,.08)
    if k%2==0:bloc(m,q+d*h*.55,(u,d,np.cross(u,d)),(.36,.06,.32),OR,LUEUR,.0)
for k in range(9):a=r.uniform(-1.2,1.2);touffe(m,(math.sin(a)*1.7,2.7,math.cos(a)*1.1-.7),r,1.1)
for k in range(14):          # la barbe : de la mousse qui pend
    x=(k-6.5)*.22;L=r.uniform(.7,1.7)*(1-.35*abs(x));tube(m,[(x,-2.9,1.7-abs(x)*.25),(x+r.normal()*.08,-2.9-L*.55,1.85-abs(x)*.2),(x+r.normal()*.14,-2.9-L,1.7-abs(x)*.2)],[.13,.10,.02],VERT[k%2],MAT,5,False)
garder('tete',m)
m=Tas();tour(m,(np.zeros(3),X,Y,Z),0,0,[(.60,-.05),(.60,.06),(.44,.16),(0,.22)],OR,LUEUR,22);tour(m,(np.array([0,0,.10]),X,Y,Z),0,0,[(.22,.08),(.18,.16),(0,.20)],'#fff4cf',LUEUR,16);garder('oeil',m)
# ------------------------------------------------------------------ le torse : une niche ronde au milieu, pour le cœur
m=Tas()
def f(p):
    d=boite(p,(0,.4,0),(5.1,3.1,2.7),1.3);d=smin(d,boite(p,(0,3.0,-.5),(2.6,1.0,1.9),.7),.9);d=smin(d,boite(p,(0,-2.6,.1),(3.3,1.0,2.2),.7),.8)
    d=smin(d,fond(p,(0,.2,2.5),(0,0,1),2.75,.40)-.12,.25);return np.maximum(d,-boule(p,(0,.2,3.0),2.05))
sculpter(m,f,(5.7,4.6,3.6),.26,4200,mousse=.6,sillons=((-1.75,.10),(2.35,.10)))
R0=(np.array([0,.2,2.95]),X,Y,Z);cercles(m,R0,((2.32,2.66,CL,PIERRE),(2.12,2.22,OR,LUEUR)))
for k in range(12):a=k*math.tau/12;d=X*math.cos(a)+Y*math.sin(a);bloc(m,R0[0]+d*2.50+Z*.10,(d,np.cross(Z,d),Z),(.10,.16,.05),NUI,PIERRE,.02)
for s in(-1,1):
    cercles(m,(np.array([s*3.95,.9,2.72]),X,Y,Z),((.62,.82,CL2,PIERRE),(.42,.50,OR,LUEUR),(.0,.20,NUI,PIERRE)))
    for j in range(4):bloc(m,(s*(3.1+j*.42),-1.0-.12*j,2.74-.05*j),(X,Y,Z),(.13,.34-.05*j,.08),NUI,PIERRE,.02)
for k in range(16):touffe(m,(r.uniform(-4.2,4.2),3.35 if abs(r.normal())>.3 else 3.3,r.uniform(-1.6,1.2)),r,1.2)
for k in range(9):x=r.uniform(-4.6,4.6);L=r.uniform(1.2,3.);tube(m,[(x,2.2,2.75),(x+.1,2.2-L*.5,2.95),(x+r.normal()*.2,2.2-L,2.85)],[.07,.06,.02],VERT[k%2],MAT,4,False) if abs(x)>2.6 else None
garder('torse',m)
m=Tas();sculpter(m,lambda p:boite(p,(0,0,0),(2.7,1.15,2.0),.8),(3.,1.5,2.4),.24,900,mousse=.25,ph=2.);anneau(m,(np.zeros(3),X,-Z,Y),0,0,2.1,2.16,1.0,OR,LUEUR,24) if False else None
for a in range(10):t=a*math.tau/10;d=X*math.cos(t)*2.62+Z*math.sin(t)*1.95;bloc(m,d,(unit(np.cross(Y,d)),Y,unit(d)),(.28,.20,.08),NUI,PIERRE,.03)
garder('ventre',m)
m=Tas();sculpter(m,lambda p:smin(boite(p,(0,0,0),(4.6,1.9,2.9),1.1),boite(p,(0,.9,.6),(3.2,1.4,2.8),.8),.8),(5.,2.6,3.8),.28,1500,mousse=.4,ph=1.,sillons=((-.5,.10),));cercles(m,(np.array([0,.35,3.42]),X,Y,Z),((.75,1.0,CL,PIERRE),(.52,.60,OR,LUEUR)));garder('bassin',m)
m=Tas();sculpter(m,lambda p:boite(p,(0,0,0),(1.9,1.7,4.6),1.0),(2.4,2.2,5.),.27,1200,mousse=.55,ph=.6);garder('cuisse',m)
m=Tas();sculpter(m,lambda p:smin(boite(p,(0,-4.4,0),(1.7,4.4,1.8),.9),boule(p,(0,.2,.2),2.05),.8),(2.4,9.,2.5),.3,1300,mousse=.35,ph=.2,sillons=((-6.,.12),));garder('jambe',m)
# ------------------------------------------------------------------ les bras
m=Tas();sculpter(m,lambda p:smin(boule(p,(0,0,0),2.35),boite(p,(0,.55,0),(2.3,1.2,2.1),.8),.6),(2.9,2.6,2.8),.21,1700,mousse=.85,ph=.8)
for s in(-1,1):cercles(m,(np.array([s*2.42,.05,0]),-Z*s,Y,X*s),((.95,1.25,CL,PIERRE),(.70,.80,OR,LUEUR),(.30,.48,NUI,PIERRE)))
for k in range(18):a=r.uniform(0,6.28);q=r.uniform(0,1.5);touffe(m,(math.cos(a)*q,1.85,math.sin(a)*q),r,1.5)
for k in range(3):a=k*2.2+.4;b=np.array([math.cos(a)*.7,1.8,math.sin(a)*.6]);tube(m,[b,b+(.1,1.0,.1),b+(.35*math.cos(a),1.9,.3*math.sin(a))],[.12,.09,.05],'#7a5638',MAT,5,False);[caillou(m,b+np.array([.35*math.cos(a)+r.normal()*.35,2.0+r.normal()*.2,.3*math.sin(a)+r.normal()*.35]),r.uniform(.40,.62),r,['#4f7d4a','#6b9150'][j%2],8) for j in range(4)]
garder('epaule',m)
m=Tas();sculpter(m,lambda p:boite(p,(0,-4.6,0),(1.45,2.75,1.45),.75),(1.9,7.7,1.9),.23,1100,mousse=.3,ph=.3,sillons=((-3.0,.10),(-6.2,.10)));garder('bras',m)
m=Tas()
def f(p):
    k=1.+.055*(-p[1]-4.6);q=np.array([p[0]/k,p[1],p[2]/k]);return smin(boite(q,(0,-4.5,0),(1.45,3.0,1.45),.8),boite(q,(0,-1.9,-.2),(1.2,.8,1.2),.6),.6)
sculpter(m,f,(2.2,8.,2.2),.23,1500,mousse=.35,ph=1.4,sillons=((-2.7,.09),(-5.3,.12)))
for s in(-1,1):cercles(m,(np.array([0,-4.0,s*1.52]),X*s,Y,Z*s),((.55,.75,CL2,PIERRE),(.36,.44,OR,LUEUR)))
garder('avant',m)
# le sceau du poignet : un bracelet d'or, un disque gravé sur le dessus
m=Tas();R1=(np.zeros(3),X,-Z,Y)
for k in range(16):a=(k+.5)*math.tau/16;d=X*math.cos(a)+Z*math.sin(a);bloc(m,d*1.92,(d,Y,np.cross(d,Y)),(.20,.42,1.92*math.pi/16-.03),[CL,CL2][k%2],PIERRE,.06)
for y in(-.30,.30):anneau(m,(Y*y,X,-Z,Y),0,0,2.06,2.18,.12,OR,LUEUR,32)
for s in(-1,1):
    Rs=(Z*s*2.05,X*s,Y,Z*s);tour(m,Rs,0,0,[(1.05,0),(1.05,.22),(.95,.32),(0,.32)],NUI,PIERRE,26);cercles(m,(Z*s*2.36,X*s,Y,Z*s),((.74,.88,OR,LUEUR),(.0,.34,OR,LUEUR)))
    for k in range(6):a=k*math.tau/6;d=X*s*math.cos(a)+Y*math.sin(a);bloc(m,Z*s*2.42+d*.56,(d,np.cross(Z*s,d),Z*s),(.11,.05,.05),OR,LUEUR,.0)
garder('sceau',m)
m=Tas()          # le même, éteint et fendu
for k in range(16):
    if k in(2,3,9):continue
    a=(k+.5)*math.tau/16;d=X*math.cos(a)+Z*math.sin(a);bloc(m,d*(1.92+.10*(k%3))+Y*.05*((k*7)%5-2),(d,Y,np.cross(d,Y)),(.20,.40,1.92*math.pi/16-.06),[CL2,CL3][k%2],PIERRE,.07)
garder('sceau_mort',m)
# ------------------------------------------------------------------ la main : une paume (les doigts vers -y), des doigts en deux morceaux
m=Tas();sculpter(m,lambda p:smin(boite(p,(0,-1.9,0),(1.95,1.75,.82),.55),boite(p,(0,-.35,0),(1.35,.6,.95),.45),.4),(2.3,3.9,1.3),.17,1500,mousse=.45,ph=.5)
cercles(m,(np.array([0,-1.9,.86]),X,Y,Z),((.95,1.15,CL,PIERRE),(.70,.80,OR,LUEUR),(.0,.30,OR,LUEUR)));cercles(m,(np.array([0,-1.9,-.86]),-X,Y,-Z),((.75,1.0,CL2,PIERRE),(.50,.58,OR,LUEUR)))
garder('paume',m)
m=Tas();sculpter(m,lambda p:boite(p,(0,-.95,0),(.46,.92,.50),.28),(.7,2.1,.75),.12,420,mousse=.3);garder('doigt1',m)
m=Tas();sculpter(m,lambda p:boite(p,(0,-.85,0),(.41,.85,.44),.30),(.65,1.9,.7),.12,380,mousse=.2,ph=.6);garder('doigt2',m)
# ------------------------------------------------------------------ les battants de la poitrine, le cœur
for s,n in((-1,'porte_g'),(1,'porte_d')):          # la charnière est au bord ; le battant s'étend vers le milieu
    m=Tas();q=[];N_=14
    for a in np.linspace(-math.pi/2,math.pi/2,N_):q.append((s*2.06*math.cos(a),2.06*math.sin(a)))
    c=np.array([-s*2.06,0,0]);P=np.array([(x,y) for x,y in q]);o=np.array([x for x,_ in q])
    for i in range(N_-1):
        (x0,y0),(x1,y1)=q[i],q[i+1];A_=np.array([[0+.03*s,y0,.22],[x0,y0,.22],[x1,y1,.22],[0+.03*s,y1,.22]]);A_=A_+np.array([-s*2.06,0,0]);m.add(A_,Z,[CL2,CL3][i%2],PIERRE,[(0,1,2),(0,2,3)]);B_=A_-(0,0,.44);m.add(B_,-Z,CL3,PIERRE,[(0,2,1),(0,3,2)])
        e=unit(np.array([(x0+x1)/2,(y0+y1)/2,0.]));m.add([A_[1],A_[2],B_[2],B_[1]],e,CL,PIERRE,[(0,1,2),(0,2,3)])
    m.add([(.03*s-s*2.06,-2.06,.22),(.03*s-s*2.06,2.06,.22),(.03*s-s*2.06,2.06,-.22),(.03*s-s*2.06,-2.06,-.22)],-X*s,NUI,PIERRE,[(0,1,2),(0,2,3)])
    for rr,c_,kk in((1.62,OR,LUEUR),(1.05,NUI,PIERRE),(.52,OR,LUEUR)):tube(m,[(s*rr*math.cos(a)*.985+.05*s-s*2.06,rr*math.sin(a),.26) for a in np.linspace(-1.5,1.5,14)],.06 if kk==LUEUR else .10,c_,kk,5,False)
    for a in(-.8,0.,.8):bloc(m,(s*1.34*math.cos(a)-s*2.06,1.34*math.sin(a),.25),(X*math.cos(a)*s+Y*math.sin(a),Y*math.cos(a)-X*math.sin(a)*s,Z),(.20,.06,.05),CL,PIERRE,.02)
    garder(n,m)
m=Tas();tour(m,(np.zeros(3),X,-Z,Y),0,0,[(0,-1.25)]+[(1.25*math.cos(a),1.25*math.sin(a)) for a in np.linspace(-1.3,1.3,9)]+[(0,1.25)],'#8ff3e4',LUEUR,18);garder('coeur',m)
m=Tas()
for k in range(3):
    t=k*math.pi/3;u=X*math.cos(t)+Y*math.sin(t);v=Z
    tube(m,[(u*math.cos(a)+v*math.sin(a))*1.62 for a in np.linspace(0,math.tau,25)],.09,[OR,CL,OR][k],[LUEUR,PIERRE,LUEUR][k],5,False)
garder('cage',m)
m=Tas()
for k in range(5):caillou(m,r.normal(size=3)*.55*(k>0),1.35 if k==0 else r.uniform(.6,.9),r,['#b08a76','#9b7a72','#c9a888'][k%3],14)
bloc(m,(.3,.9,.7),(unit((1,.3,0)),unit((-.3,1,0)),Z),(.7,.35,.5),CL2,PIERRE,.08);tube(m,[(math.cos(a)*1.42,math.sin(a)*.5+.1,math.sin(a)*1.36) for a in np.linspace(.3,3.4,12)],.05,OR,LUEUR,5,False);garder('roc',m)
b=bytearray();d={}
for n,m in MA.items():
    e={'n':len(m['v']),'nf':len(m['f'])}
    for q,k,t in(('v','v','f4'),('nr','n','f4'),('c','c','f4'),('u','u','f4'),('w','w','f4'),('f','f','i4')):
        if k in m:e[q]=len(b);b+=np.ascontiguousarray(m[k],t).tobytes()
    d[n]=e
json.dump(d,open('/tmp/geant_pieces.json','w'));open('/tmp/geant_pieces.bin','wb').write(b);print('pièces du Géant :',{n:len(m['f']) for n,m in MA.items()},sum(len(m['f']) for m in MA.values()))
