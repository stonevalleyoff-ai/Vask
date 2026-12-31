"""Le Marché couvert : trois nefs de verre, des étals restés garnis, les pirates qui pillent, les caves dessous, et la salle du jeu de ricochet.
Mêmes coordonnées que la ville : le sol de la halle est à 9 m, au ras du pont. Usage : G=<godot> bash outils/ville.sh marche  (après faubourgs)"""
import sys,time,math,json,re,numpy as np;t0=time.time();sys.path.insert(0,'outils')
import formes as FO,ville_plan as VP,ville_bati as VB,ville_zone as VZ,ville_scene as VS,ville_meubles as VM,ville_monuments as VO,ville_dedans as VD,blocs as BL,habillage as ha,recoins as RC,details as DE
from shapely.geometry import Polygon,Point,box,LineString
from shapely.ops import unary_union
V=VB.V;UP=VB.UP;MAT,FAC,NU,FEN,PIERRE,LUEUR=range(6);PI=math.pi;ZONE='marche';X1,Z1=V(1,0,0),V(0,0,1);OR='#c89a48';FEU='#ff9c44'
XM,ZM,_=VP.MONUMENTS['marche'];Y0=9.05;T=VZ.Tas();co=[];cc=[];g=np.random.default_rng(31);L=lambda u,y,v:V(XM+u,Y0+y,ZM+v);H=lambda p:(np.array(p,float),X1,-Z1,UP)
C1,C2,C3,C4='#5f6a8c','#a3a2b4','#475272','#363f5e';LAMPES=[];LUM=[]
NEFS=[(0.,12.5,34.,8.6),(-20.,9.5,26.,6.4),(20.,9.5,26.,6.4)]                                       # milieu, demi-largeur, demi-longueur, naissance de la voûte
AR=11.0;PASV=6.5;COLS=[-22.75+6.5*k for k in range(8)]                                              # les arcades entre les nefs, et leurs colonnes
halle=unary_union([box(-12.5,-34,12.5,34),box(-29.5,-26,29.5,26)]);YG=5.0
E1=(-22.9,-20.1,2.,12.4);E2=(20.1,22.9,-13.,-2.6)                                                   # les trappes des caves : u0,u1,v0,v1
def mur(m,u0,v0,u1,v1,y0,y1,col,n,k=PIERRE,co_=None,trous=()):
    """un mur droit entre deux points, percé : trous = [(s0,s1,h0,h1)] le long du mur"""
    a,b=np.array([u0,v0],float),np.array([u1,v1],float);l=np.hypot(*(b-a));d=(b-a)/l;S=sorted({0.,l,*[t[0] for t in trous],*[t[1] for t in trous]})
    for s0,s1 in zip(S[:-1],S[1:]):
        t=[q for q in trous if q[0]<=s0+1e-6 and q[1]>=s1-1e-6];hs=[(y0,y1)]
        for q in t:hs=[w for h0,h1 in hs for w in((h0,min(h1,q[2])),(max(h0,q[3]),h1)) if w[1]-w[0]>.02]
        for h0,h1 in hs:p,r=a+d*s0,a+d*s1;Q=[L(p[0],h0,p[1]),L(r[0],h0,r[1]),L(r[0],h1,r[1]),L(p[0],h1,p[1])];VB.quad(m,*Q,V(n[0],0,n[1]),col,k);co_ is not None and co_.append(Q)
def dalle(m,poly,y,col,k,haut,co_=None):
    for p in getattr(poly,'geoms',[poly]):
        import shapely
        for t in shapely.constrained_delaunay_triangles(p).geoms:
            q=np.array(t.exterior.coords)[:3];P=np.array([L(a,y,b) for a,b in q]);m.add(P,UP if haut else -UP,col,k,[(0,1,2)],None,None,False);co_ is not None and co_.append(np.concatenate([P,P[:1]]))
trappe=unary_union([box(E[0],E[2],E[1],E[3]) for E in(E1,E2)])
# ------------------------------------------------------------------ le sol de la halle, et ses allées
m=T('sol_marche');dalle(m,halle.difference(trappe),0.,'#434c6a',PIERRE,True,co)
def allee(u0,v0,u1,v1,w,c='#2f5a72'):
    a,b=V(u0,0,v0),V(u1,0,v1);l=np.linalg.norm(b-a);d=(b-a)/l;R=(L((u0+u1)/2,.012,(v0+v1)/2),d,np.cross(UP,d)*-1,UP);FO.plaque(m,R,0,0,l/2,w,c,MAT,.0);[FO.plaque(m,R,0,s*(w+.09),l/2,.05,OR,NU,.0,.002) for s in(-1,1)]
    for k in range(int(l/2.2)):q=FO.dep(R,-l/2+1.1+k*2.2,0,.004,PI/4);FO.plaque(m,q,0,0,.24,.24,['#a3a2b4','#6a4f7c'][k%2],MAT,.0)
allee(0,33,0,-33,.8);allee(-28,0,28,0,.6,'#4a4a72');allee(-18.9,25,-18.9,-25,.42,'#4a4a72');allee(18.9,25,18.9,-25,.42,'#4a4a72')
# ------------------------------------------------------------------ les murs du tour, leurs fenêtres rondes, l'entrée du pont et la porte du nord
m=T('murs_marche');PORTE_S=(12.5+24-2.6,12.5+24+2.6)                                                  # le pont arrive au bout du bras sud, à l'est
ES=24.;halle2=box(ES-3.,25.9,ES+3.,30.)                                                               # le vestibule du pont : x = -104
def fenetre_ronde(m,u,v,y,n,r=1.7,al=True):
    d=V(n[0],0,n[1]);x=np.cross(UP,d);R=(L(u,y,v)+d*.04,x,UP,d);FO.disque(m,R,0,0,r,'#1d2a52',MAT,22,.01);FO.anneau(m,R,0,0,r-.05,r+.30,.22,C2,PIERRE,24);FO.anneau(m,R,0,0,r*.45,r*.52,.06,OR,NU,18,.02);[FO.bloc(m,FO.pt(R,math.cos(a)*r*.5,math.sin(a)*r*.5,.05),(x*math.cos(a)+UP*math.sin(a),UP*math.cos(a)-x*math.sin(a),d),(r*.5,.045,.04),'#4c5678',NU,.0) for a in np.arange(8)*PI/4]
    for k in range(8):a=k*PI/4+PI/8;FO.disque(m,R,math.cos(a)*r*.74,math.sin(a)*r*.74,r*.17,['#2f7a72','#6a4f9c','#a8743c'][k%3],MAT,8,.03)
hc=8.6;hs=6.4
for s in(-1,1):
    mur(m,s*29.5,-26,s*29.5,26,0,hs,C1,(-s,0),PIERRE,co)
    for v in(-19.5,-6.5,6.5,19.5):fenetre_ronde(m,s*29.45,v,3.4+0*YG,(-s,0),1.25)
for s in(-1,1):                                                                                       # les bouts des nefs latérales
    for z,n in((26,-1),(-26,1)):
        u0,u1=(s*12.5,s*29.5) if s>0 else (-29.5,-12.5);tr_=[]
        if s>0 and z>0:tr_=[(ES-2.3-u0,ES+2.3-u0,0,4.7)]
        if s<0 and z<0:tr_=[(9.5-1.6-.0,9.5+1.6-.0,0,4.2)]                                                # vers la salle de jeu (u = -20)
        mur(m,u0,z,u1,z,0,hs,C1,(0,n),PIERRE,co,tr_);a=np.linspace(0,PI,17);c=(s*20.);P=[L(c+math.cos(t)*9.5,hs+math.sin(t)*9.5,z) for t in a];m.add([L(c,hs,z)]+P,V(0,0,n),C3,PIERRE,[(0,i,i+1) for i in range(1,17)],None,None,False);fenetre_ronde(m,c,z+n*.02,hs+3.6,(0,n),3.2)
    mur(m,s*12.5,26,s*12.5,34,0,hc,C1,(-s,0),PIERRE,co);mur(m,s*12.5,-34,s*12.5,-26,0,hc,C1,(-s,0),PIERRE,co)
    mur(m,s*12.5,-26,s*12.5,26,hs+1.2,hc,C3,(-s,0),PIERRE)
for z,n in((34,-1),(-34,1)):mur(m,-12.5,z,12.5,z,0,hc,C1,(0,n),PIERRE,co,[(12.5-2.,12.5+2.,0,4.6)] if z<0 else []);a=np.linspace(0,PI,21);m.add([L(0,hc,z)]+[L(math.cos(t)*12.5,hc+math.sin(t)*12.5,z) for t in a],V(0,0,n),C3,PIERRE,[(0,i,i+1) for i in range(1,21)],None,None,False);fenetre_ronde(m,0,z+n*.02,hc+4.6,(0,n),4.6);[fenetre_ronde(m,s*7.6,z+n*.02,5.9,(0,n),1.5) for s in(-1,1)]
for u0,v0,u1,v1,n in((ES-2.3,26,ES-2.3,31,(1,0)),(ES+2.3,26,ES+2.3,31,(-1,0))):mur(m,u0,v0,u1,v1,0,4.7,C3,n,PIERRE,co)
dalle(m,box(ES-2.3,26,ES+2.3,31),0,'#434c6a',PIERRE,True,co);dalle(m,box(ES-2.3,26,ES+2.3,31),4.7,C4,PIERRE,False);VO.anneau(m,L(ES,2.3,25.9),2.35,.26,C2,PIERRE,24,V(0,0,-1));mur(m,ES-2.3,31,ES+2.3,31,0,4.7,'#141c36',(0,-1),MAT)
# ------------------------------------------------------------------ les colonnes et les arcs
m=T('arcades')
for s in(-1,1):
    for v in COLS+[-26.,26.]:
        c=L(s*AR,0,v);FO.tour(m,H(c),0,0,[(.95,0),(.95,.35),(.72,.5),(.62,.8),(.52,4.2),(.72,4.6),(.95,5.),(.95,5.3)],'#6b7596',PIERRE,12);FO.tour(m,H(c),0,0,[(.60,1.5),(.62,1.62)],OR,NU,12);VM.cube(co,c+UP*2.6,X1,Z1,(.58,2.6,.58))
    for v0,v1 in zip([-26.]+COLS,COLS+[26.]):
        w=(v1-v0)/2;vm=(v0+v1)/2;a=np.linspace(0,PI,9);r=max(.4,w-.7)
        for i in range(8):
            f=lambda t:(vm+math.cos(t)*r,5.3+math.sin(t)*min(r,1.9));p,q=f(a[i]),f(a[i+1])
            for e in(-1,1):VB.quad(m,L(s*AR+e*.55,p[1],p[0]),L(s*AR+e*.55,q[1],q[0]),L(s*AR+e*.55,hs+1.3,q[0]),L(s*AR+e*.55,hs+1.3,p[0]),V(e,0,0),C1,PIERRE)
            VB.quad(m,L(s*AR-.55,p[1],p[0]),L(s*AR-.55,q[1],q[0]),L(s*AR+.55,q[1],q[0]),L(s*AR+.55,p[1],p[0]),V(0,vm-(p[0]+q[0])/2,0)*0-UP,C3,PIERRE)
        for e in(-1,1):
            for z in(v0,v1):zz=z+(.7 if z==v0 else -.7);VB.quad(m,L(s*AR+e*.55,5.3,z),L(s*AR+e*.55,5.3,zz),L(s*AR+e*.55,hs+1.3,zz),L(s*AR+e*.55,hs+1.3,z),V(e,0,0),C1,PIERRE)
    for e in(-1,1):VB.quad(m,L(s*AR+e*.62,hs+1.0,-26),L(s*AR+e*.62,hs+1.0,26),L(s*AR+e*.62,hs+1.3,26),L(s*AR+e*.62,hs+1.3,-26),V(e,0,0),C2,PIERRE)
    VB.quad(m,L(s*AR-.6,hs+1.3,-26),L(s*AR+1.6*s if s>0 else -AR-1.6,hs+1.3,-26),L(s*AR+1.6*s if s>0 else -AR-1.6,hs+1.3,26),L(s*AR-.6,hs+1.3,26),UP,C2,PIERRE)
for s in(-1,1):
    for i,v in enumerate(COLS):
        n=(1. if s<0 else -1.) if i%2 else (-1. if s<0 else 1.);q=L(s*AR+n*1.15,3.3,v);VZ.lanterne(m,None,q,(n,0),.95);LUM.append((q+X1*n*.4,.62,8.5))
VZ.lanterne(m,None,L(ES,3.7,27.6),None,1.1);LUM.append((L(ES,3.6,27.6),.8,8.))
for s in(-1,1):
    for v in(-13.,0.,13.):q=L(s*28.7,YG+2.7,v);VZ.lanterne(m,None,q,(-s,0),.9);LUM.append((q-X1*s*.5,.5,7.5))
# ------------------------------------------------------------------ les voûtes : fermes de métal, cerces, et des vitres de couleur par endroits
m=T('voutes')
for c,r,l,h in NEFS:
    n=11 if c==0 else 9;Zs=np.linspace(-l,l,n);a=np.linspace(0,PI,19)
    for i,z in enumerate(Zs):FO.tube(m,[L(c+math.cos(t)*(r-.15),h+math.sin(t)*(r-.15),z) for t in a],.24 if i%2==0 else .13,'#4c5678',NU,5,False);i%2==0 and FO.tube(m,[L(c+math.cos(t)*(r-.8),h+math.sin(t)*(r-.8),z) for t in a[1:-1]],.07,OR,NU,4,False)
    for t in np.linspace(0,PI,11):FO.tube(m,[L(c+math.cos(t)*(r-.05),h+math.sin(t)*(r-.05),z) for z in(-l,l)],.09,'#5a6586',NU,4,False)
    for i in range(n-1):
        for j in range(10):
            if j in(0,9) or g.random()<.16:t0_,t1_=j*PI/10,(j+1)*PI/10;f=lambda t,z:L(c+math.cos(t)*r,h+math.sin(t)*r,z);w=(t0_+t1_)/2;VB.quad(m,f(t0_,Zs[i]),f(t1_,Zs[i]),f(t1_,Zs[i+1]),f(t0_,Zs[i+1]),-V(math.cos(w),math.sin(w),0),'#3a4466' if j in(0,9) else ['#2f5a72','#6a4f7c','#3a6a5e','#7a5a3a'][int(g.integers(4))],MAT)
# ------------------------------------------------------------------ les galeries, deux passerelles, deux escaliers
m=T('galeries');GAL=[box(-29.5,-26,-26.6,26),box(26.6,-26,29.5,26),box(-26.7,-26,-12.4,-23.3),box(12.4,-26,26.7,-23.3),box(-26.7,23.3,-14.,26),box(-13.9,-8.4,-26.6,-5.6) if False else box(-26.7,-1.3,-9.8,1.3),box(9.8,-1.3,26.7,1.3),box(-9.9,-1.3,9.9,1.3)]
ESC=[(-25.2,17.4,7.6,-1),(25.2,-17.2,-7.4,1)]                                                        # u, v en haut, v en bas, et son côté
gal=unary_union(GAL);dalle(m,gal,YG,'#59648a',PIERRE,True,co);dalle(m,gal,YG-.4,C4,PIERRE,False,co)
b=gal.boundary;b=getattr(b,'geoms',[b])
def garde(p,q,h=.95):
    M=(np.array(p)+q)/2
    if abs(M[0])>29.3 or abs(M[1])>25.8:return
    for e in ESC:                                                                                     # l'arrivée des escaliers reste ouverte
        if abs(abs(M[0])-26.65)<.2 and np.sign(M[0])==np.sign(e[0]) and abs(M[1]-(e[1]+(.9 if e[1]>e[2] else -.9)))<1.0:return
    P,Q=L(p[0],YG,p[1]),L(q[0],YG,q[1]);FO.tube(m,[P+UP*h,Q+UP*h],.06,OR,NU,5,False);FO.tour(m,H(P),0,0,[(.08,0),(.11,.3),(.05,.65),(.09,.92)],C2,PIERRE,6);co.append([P,Q,Q+UP*h,P+UP*h])
for l in b:
    q=np.array(l.coords)
    for p0,p1 in zip(q[:-1],q[1:]):
        n=max(1,int(np.hypot(*(p1-p0))/1.3));[garde(p0+(p1-p0)*k/n,p0+(p1-p0)*(k+1)/n) for k in range(n)];d=(p1-p0)/np.hypot(*(p1-p0));nn=V(d[1],0,-d[0]);VB.quad(m,L(p0[0],YG-.4,p0[1]),L(p1[0],YG-.4,p1[1]),L(p1[0],YG,p1[1]),L(p0[0],YG,p0[1]),nn if not gal.contains(Point(*((p0+p1)/2+d[::-1]*(1,-1)*.1))) else -nn,C2,PIERRE)
for u,v0,v1,s in ESC:
    n=16;d=(v1-v0)/n;w=1.35
    for k in range(n):
        y=YG*(1-(k+1)/n);z=v0+d*(k+.5);FO.bloc(m,L(u,y+.0-.16+YG/n,z),(X1,UP,Z1),(w,.16,abs(d)/2+.03),['#7d86a4','#717a98'][k%2],PIERRE,.02);[FO.bloc(m,L(u+e*w,y+YG/n-.35,z),(X1,UP,Z1),(.10,.42,abs(d)/2+.02),C1,PIERRE,.0) for e in(-1,1)]
    A,B=L(u,YG,v0),L(u,0,v1);co+=[[A-X1*w,A+X1*w,B+X1*w,B-X1*w]]+[[A+X1*e*w-UP*.6,B+X1*e*w-UP*.6,B+X1*e*w+UP*.95,A+X1*e*w+UP*.95] for e in(-1,1)]+[[A-X1*w-UP*.5,A+X1*w-UP*.5,B+X1*w-UP*.5,B-X1*w-UP*.5]];[FO.tube(m,[A+X1*e*w+UP*.95,B+X1*e*w+UP*.95],.06,OR,NU,5) for e in(-1,1)]
    sg=np.sign(v0-v1);q=[(u-w,v0),(u+w,v0),(u+w,v0+sg*2.7),(u-w,v0+sg*2.7)];P=[L(a,YG,b_) for a,b_ in q];VB.quad(m,*P,UP,'#59648a',PIERRE);VB.quad(m,*[p-UP*.4 for p in P],-UP,C4,PIERRE);co+=[P,[p-UP*.4 for p in P]];e=-np.sign(u);co.append([L(u+e*w,YG,v0),L(u+e*w,YG,v0+sg*2.7),L(u+e*w,YG+.95,v0+sg*2.7),L(u+e*w,YG+.95,v0)]);co.append([P[2],P[3],P[3]+UP*.95,P[2]+UP*.95]);FO.tube(m,[L(u+e*w,YG+.95,v0),L(u+e*w,YG+.95,v0+sg*2.7),L(u-e*w,YG+.95,v0+sg*2.7)],.06,OR,NU,5)
# ------------------------------------------------------------------ les étals : neuf métiers, tout est resté dessus
def comptoir(m,p,l,larg,c1,c2,bois='#6e4d3c',h=.92,toit=True,rose=False):
    x,z=VM.axes(l);FO.bloc(m,p+UP*h/2,(x,UP,z),(larg,h/2,.46),bois,MAT,.02);FO.bloc(m,p+UP*(h+.04)+z*.05,(x,UP,z),(larg+.1,.05,.58),'#8a6448',MAT,.01);VM.cube(co,p+UP*.5,x,z,(larg,.5,.5))
    for k in range(int(larg*2/.5)):FO.plaque(m,(p+UP*h/2+z*.462,x,UP,z),-larg+.25+k*.5,0,.20,h*.38,FO.ton(bois,1.18 if k%2 else .85),MAT,.0)
    if not toit:return x,z,h+.09
    for s in(-1,1):FO.tube(m,[p+x*s*larg-z*.42,p+x*s*larg-z*.42+UP*2.7],.04,'#4d372f',MAT,5);FO.tube(m,[p+x*s*larg+z*.95,p+x*s*larg+z*.95+UP*2.25],.035,'#4d372f',MAT,5)
    n=8
    for k in range(n):
        a=-larg-.12+k*(2*larg+.24)/n;b=a+(2*larg+.24)/n;P=[p+x*a-z*.55+UP*2.74,p+x*b-z*.55+UP*2.74,p+x*b+z*1.12+UP*2.24,p+x*a+z*1.12+UP*2.24];nn=UP+z*.3;c=[c1,c2][k%2];m.add(P,nn,c,MAT,[(0,1,2),(0,2,3)],None,None,False);m.add(P,-nn,FO.ton(c,.62),MAT,[(0,1,2),(0,2,3)],None,None,False);m.add([P[3],P[2],P[2]-UP*.24,(P[3]+P[2])/2-UP*.33,P[3]-UP*.24],z,c,MAT,[(0,1,2),(0,2,3),(0,3,4)],None,None,False)
    co.append([p-x*larg-z*.55+UP*2.74,p+x*larg-z*.55+UP*2.74,p+x*larg+z*1.12+UP*2.24,p-x*larg+z*1.12+UP*2.24]);return x,z,h+.09
R_=lambda m,q,r,c,h=None,n=7:FO.tour(m,H(q),0,0,[(0,0),(r*.8,.0),(r,r*.5),(r*.7,r*1.1),(0,r*1.25)],c,MAT,n)
def fruits(m,p,x,z,h,la):
    for k in range(5):
        q=p+x*(-la+.35+k*(2*la-.7)/4)+UP*h+z*.05;FO.bloc(m,q+UP*.07,(x,UP,z),(.26,.07,.36),'#8f7048',MAT,.0);c=['#a8503c','#c08a3a','#7a8f4a','#8a4a78','#c9a05a'][k]
        for i in range(9):R_(m,q+x*(-.15+.15*(i%3))+z*(-.2+.2*(i//3))+UP*(.12+.06*(i==4)),.085,c)
def poissons(m,p,x,z,h,la):
    FO.bloc(m,p+UP*(h+.05)+z*.05,(x,UP,z),(la-.1,.06,.44),'#c6d4e2',MAT,.02)
    for k in range(9):q=p+x*(-la+.3+k*(2*la-.6)/8)+UP*(h+.15)+z*(.08*(-1)**k);w=z*.9+x*.25;c=['#7a93b8','#b86a5a','#8aa0a8'][k%3];FO.tour(m,(q-w*.26,FO.unit(np.cross(w,UP)),UP,FO.unit(w)),0,0,[(0,0),(.05,.08),(.075,.22),(.05,.42),(.015,.52)],c,MAT,6);FO.plat(m,(q+w*.24,FO.unit(w),x,UP),[(0,0),(.13,.09),(.09,0),(.13,-.09)],c,MAT,.02)
def tissus(m,p,x,z,h,la):
    for k in range(7):q=p+x*(-la+.3+k*(2*la-.6)/6)+UP*(h+.11);FO.tour(m,(q-z*.36,x,UP,z),0,0,[(.0,0),(.11,0),(.12,.03),(.12,.80),(.0,.83)],VM.ETO[k%6],MAT,8)
    for k in range(5):q=p+x*(-la+.35+k*(2*la-.7)/4)-z*.40+UP*2.5;P=[q-x*.20,q+x*.20,q+x*.22-UP*(1.0+.2*(k%2)),q-x*.18-UP*(1.05+.2*(k%2))];m.add(P,z,VM.ETO[(k+2)%6],MAT,[(0,1,2),(0,2,3)],None,None,False);m.add(P,-z,VM.ETO[(k+2)%6],MAT,[(0,1,2),(0,2,3)],None,None,False)
def poteries(m,p,x,z,h,la):
    for k in range(9):VM.jarre(m,p+x*(-la+.25+k*(2*la-.5)/8)+UP*h+z*(.12*(-1)**k),.42+.12*math.sin(k*2.),['#8a5a48','#4a6c84','#a08a74','#3f7d74'][k%4],k%3==0)
def lampes(m,p,x,z,h,la):
    for k in range(6):q=p+x*(-la+.35+k*(2*la-.7)/5);VZ.lanterne(m,None,q+UP*(2.05-.12*(k%2))+z*.55,None,.62,None,[ '#ff9c44','#ffb45c','#58c8b0'][k%3]) if k%2==0 else FO.tour(m,H(q+UP*h),0,0,[(.10,0),(.14,.1),(.05,.2),(.11,.32),(.02,.42)],OR,NU,8)
def epices(m,p,x,z,h,la):
    for k in range(7):q=p+x*(-la+.3+k*(2*la-.6)/6)+UP*h+z*(.14 if k%2 else -.1);FO.tour(m,H(q),0,0,[(.17,0),(.20,.09),(.18,.09),(.10,.20),(0,.31)],['#c0702a','#a83c34','#c9a040','#6a7a3a','#7a4a78','#d8c49a','#8a5030'][k],MAT,9)
def livres(m,p,x,z,h,la):
    for k in range(18):q=p+x*(-la+.2+k*(2*la-.4)/17)+UP*(h+.17)-z*.1;FO.bloc(m,q,(x,UP,z),(.045,.15+.03*(k%3),.12),[VD.BL_,VD.RG,VD.VE,VD.OC,VD.VI][k*3%5],MAT,.0)
    for k in range(4):FO.bloc(m,p+x*(-.7+.45*k)+UP*(h+.03)+z*.3,(FO.unit(x+z*.3*(-1)**k),UP,FO.unit(z-x*.3*(-1)**k)),(.13,.03,.09),[VD.OC,VD.BL_][k%2],MAT,.0)
def cages(m,p,x,z,h,la):
    """des cages à oiseaux, vides : on a ouvert toutes les portes avant de partir"""
    for k in range(5):
        q=p+x*(-la+.35+k*(2*la-.7)/4)+UP*h;FO.tour(m,H(q),0,0,[(.20,0),(.20,.04),(0,.05)],'#8a7348',NU,9)
        for j in range(8):a=j*PI/4;(j!=2) and FO.tube(m,[q+VO.dir_(a)*.19 if False else q+V(math.cos(a),0,math.sin(a))*.19,q+V(math.cos(a),0,math.sin(a))*.19+UP*.32,q+UP*.50],.009,'#c89a48',NU,3,False)
        FO.anneau(m,H(q+UP*.5),0,0,.03,.05,.02,OR,NU,8)
def pendules(m,p,x,z,h,la):
    for k in range(6):q=p+x*(-la+.3+k*(2*la-.6)/5)+UP*h;FO.bloc(m,q+UP*.20,(x,UP,z),(.13,.20,.09),['#6e4d3c','#4a5478'][k%2],MAT,.04);FO.disque(m,(q+UP*.25+z*.09,x,UP,z),0,0,.10,'#d9cfba',MAT,12,.01);[FO.plaque(m,FO.dep((q+UP*.25+z*.105,x,UP,z),0,0,0,a),l/2,0,l/2,.008,'#2a2838',MAT,.0) for a,l in((1.99,.05),(1.02,.08))]
METIERS=[fruits,poissons,tissus,poteries,lampes,epices,livres,cages,pendules]
ETALS=[];place=[]
def poser_etal(u,v,l,k,la=1.55,toit=True):
    p=L(u,0,v);m=T(f'etals_{int((u+30)//15)}_{int((v+34)//17)}');c1=VM.ETO[k*2%5];x,z,h=comptoir(m,p,l,la,c1,VM.ETO[5],['#6e4d3c','#5a4a5a','#7a5a42'][k%3],.92,toit);METIERS[k%9](m,p,x,z,h,la);ETALS.append((u,v));LUM.append((p+z*.8+UP*2.1,.50,6.))
    FO.tour(m,H(p+z*.95+UP*2.0),0,0,[(0,-.14),(.09,-.06),(.10,.05),(0,.16)],FEU,LUEUR,6)
    for s in(-1,1):
        q=p+x*s*(la+.55)-z*.1;r=g.random()
        if r<.3:VM.caisses(m,co,q+x*s*.25,l+.3,g)
        elif r<.55:VM.tour(m,q,[(.26,0),(.34,.3),(.32,.75),(.24,.85),(.2,.8),(0,.8)],'#6e4d3c',MAT,10);VM.cube(co,q+UP*.42,X1,Z1,(.28,.42,.28))
        elif r<.75:VM.paniers(m,co,q,l,g)
k=0
for u in(-4.6,4.6):                                                                                     # la grande allée : dos à dos, en quinconce
    for v in(-27.5,-21.5,-15.5,-9.5,6.5,12.5,18.5,24.5):
        if (u<0 and v in(18.5,)) or (u>0 and v in(-15.5,)):continue                                            # places des pilleurs
        poser_etal(u,v+(.8 if u>0 else 0),PI/2 if u<0 else -PI/2,k);k+=1
        if (k%3) :poser_etal(u+(-1.25 if u<0 else 1.25),v+(.8 if u>0 else 0),-PI/2 if u<0 else PI/2,k+4);k+=1
for s in(-1,1):
    for v in(-19.,-12.5,-6.2,7.,13.5,20.):
        for uu,l in((16.4,PI/2),(23.4 if not(s<0 and 1<v<14 or s>0 and -14<v<-1) else None,-PI/2)):
            if uu is None or (s>0 and v==20. and uu>20) or (s<0 and v==-19.) or g.random()<.13:continue
            poser_etal(s*uu,v+.5*math.sin(uu),l if s>0 else -l,k,1.45);k+=1
# ------------------------------------------------------------------ ce que les pirates ont apporté : des caisses, une bâche, la main noire
def butin(m,u,v,l,ban=True):
    p=L(u,0,v);x,z=VM.axes(l)
    for i,(a,b,h,e) in enumerate(((-.9,0,0,.55),(.35,.1,0,.60),(1.5,-.1,0,.48),(-.3,0,1.05,.5),(.9,.05,1.1,.42))):
        c=p+x*a+z*b+UP*(h+e*.8);FO.bloc(m,c,(FO.unit(x+z*.12*(i-2)),UP,FO.unit(z-x*.12*(i-2))),(e,e*.8,e*.85),['#2c3550','#c9bda0','#b8622c','#2c3550','#7a3a2a'][i],MAT,.04);FO.bloc(m,c,(FO.unit(x+z*.12*(i-2)),UP,FO.unit(z-x*.12*(i-2))),(e*1.02,e*.14,e*.87),'#8a5a3a',NU,.0);VM.cube(co,c,x,z,(e,e*.8,e*.85));i in(1,3) and FO.main_noire(m,(c+z*e*.86,x,UP,z),0,0,e*.8,'#14141c')
    for i in range(5):q=p+x*g.uniform(-2.6,2.8)+z*g.uniform(.8,1.9);[VM.jarre,R_][i%2](m,q,.5 if i%2==0 else .16,'#8a5a48') if i%2==0 else FO.tour(m,H(q),0,0,[(0,0),(.17,.02),(.2,.12),(.1,.22),(0,.25)],VM.ETO[i],MAT,8)
    if ban:
        for s in(-1,1):FO.tube(m,[p+x*s*1.5-z*1.1,p+x*s*1.5-z*1.1+UP*3.3],.05,'#5b6470',NU,6)
        q=p-z*1.1+UP*2.35;P=[q-x*1.45+UP*.85,q+x*1.45+UP*.85,q+x*1.38-UP*.75,q+x*.5-UP*.95,q-x*.4-UP*.7,q-x*1.4-UP*.9];F=[(0,1,2),(0,2,3),(0,3,4),(0,4,5)]
        for e in(-1,1):m.add([a_+z*e*.012 for a_ in P],z*e,'#a8522c',MAT,F,None,None,False);FO.main_noire(m,(q+z*e*.02,x*e,UP,z*e),0,0,.95,'#14141c')
    f=p+x*2.9+z*.6;[FO.tube(m,[f+VM.axes(a)[0]*.45,f+UP*1.9],.03,'#5b6470',NU,5) for a in(0,2.1,4.2)];FO.bloc(m,f+UP*2.0,(x,UP,z),(.26,.18,.14),'#2c3550',MAT,.02);FO.disque(m,(f+UP*2.0+z*.14,x,UP,z),0,0,.13,'#fff0c8',LUEUR,12,.02);LAMPES.append((f+UP*2.0+z*.9,1.6,11.,(1.,.86,.62)));LUM.append((f+UP*2.1+z*1.4,.95,9.))
m=T('butins');BUTINS=[(-4.8,18.5,PI/2),(5.4,-14.6,-PI/2),(-20.,-17.5,.4),(21.5,19.5,PI+.3)];[butin(m,*b_) for b_ in BUTINS]
m=T('objets_marche')
for u,v,f in((0,-15.2,VM.puits),(0,15.,VM.statue)):f(m,co,L(u,0,v),PI if v>0 else 0,g)
for k in range(10):VM.arbre(m,co,L(*[(-12.4,-29.),(12.0,-29.5),(-12.,29.5),(12.,30.),(-28.,-24.5),(28.,24.),(-28.2,24.),(28.2,-24.),(-9.,0+3.2),(9.,-3.2)][k][:1],0,[(-12.4,-29.),(12.0,-29.5),(-12.,29.5),(12.,30.),(-28.,-24.5),(28.,24.),(-28.2,24.),(28.2,-24.),(-9.,3.2),(9.,-3.2)][k][1]),0,g)
for u,v,l in((-7.4,30.5,PI),(7.4,30.5,PI),(-7.4,-31.,0),(7.4,-31.,0)):VM.banc(m,co,L(u,0,v),l,g)
VM.charrette(m,co,L(14.6,0,3.4),.5,g);VM.charrette(m,co,L(-15.,0,-4.),2.6,g);VM.charrette(m,co,L(1.8,0,-3.6),.2,g)
for u,v in((-28.,-16.),(-28.,4.),(-28.,17.),(28.,-19.),(28.,6.),(28.,15.),(-20.,-24.6),(20.,-24.6)):[VM.jarres,VM.caisses,VM.banc][int(abs(u+v))%3](m,co,L(u,YG,v),PI/2 if abs(u)>25 else 0,g)
for i,(u0,v0,u1,v1,y) in enumerate(((-10.4,-26,10.4,-22.7,7.4),(-10.4,-16.2,10.4,-16.2,7.6),(-10.4,-9.7,10.4,-13,7.4),(-10.4,3.3,10.4,9.8,7.5),(-10.4,16.3,10.4,16.3,7.6),(-10.4,26,10.4,22.8,7.3),(-29.2,-13,-11.6,-9.7,6.),(-29.2,9.8,-11.6,9.8,6.1),(29.2,-9.7,11.6,-9.7,6.1),(29.2,9.8,11.6,12.,6.),(-29.2,19.5,-11.6,16.3,6.),(29.2,-19.5,11.6,-16.3,6.))):
    a,b_=L(u0,y,v0),L(u1,y,v1);P=FO.pend(a,b_,1.3,12);FO.tube(m,P,.014,'#5a4a3a',MAT,3,False)
    for j,p in enumerate(P[1:-1]):VZ.lanterne(m,None,p-UP*.35,None,.55,None,['#ff9c44','#ffb45c'][j%2]) if j%2 else FO.feuille(m,(p-UP*.02,FO.unit(b_-a),UP,FO.unit(np.cross(b_-a,UP))),[(-.16,0),(.16,0),(0,-.34)],VM.ETO[j%6],MAT,.01);j%4==1 and LUM.append((p-UP*.35,.42,10.))
# ------------------------------------------------------------------ la salle du jeu de ricochet : des murs de bronze, et trois timbres qu'on ne voit pas en face
m=T('jeu');JU=(-28.5,-11.5);JV=(-46.,-30.);JH=9.;BRZ='#a8843f';TIMBRES=[]
mur(m,-21.6,-30,-21.6,-26,0,4.2,C3,(1,0),PIERRE,co);mur(m,-18.4,-30,-18.4,-26,0,4.2,C3,(-1,0),PIERRE,co);dalle(m,box(-21.6,-30.02,-18.4,-26),0,'#434c6a',PIERRE,True,co);dalle(m,box(-21.6,-30,-18.4,-26),4.2,C4,PIERRE,False,co)
dalle(m,box(JU[0],JV[0],JU[1],JV[1]),0,'#3b4564',PIERRE,True,co);dalle(m,box(JU[0],JV[0],JU[1],JV[1]),JH,'#39426a',MAT,False,co)
mur(m,JU[0],JV[1],JU[1],JV[1],0,JH,C1,(0,-1),PIERRE,co,[(JU[0]*-1-21.6,JU[0]*-1-18.4,0,4.2)]);mur(m,JU[0],JV[0],JU[1],JV[0],0,JH,C1,(0,1),PIERRE,co,[(6.9,10.1,0,4.2)]);mur(m,JU[0],JV[0],JU[0],JV[1],0,JH,C1,(1,0),PIERRE,co);mur(m,JU[1],JV[0],JU[1],JV[1],0,JH,C1,(-1,0),PIERRE,co)
for r0,r1,c,k in((3.2,3.35,OR,NU),(2.2,2.3,OR,NU)):FO.tour(m,H(L(-20,.012,-36.)),0,0,[(r1,0),(r0,.004)],c,k,36)
allee(-20,-31,-20,-39.5,.5,'#4a4a72')
def bronze(m,c,n,l,h,ep=.12):
    """un miroir de bronze : on tire dessus"""
    n=FO.unit(n);x=FO.unit(np.cross(UP,n));v=np.cross(n,x);R=(np.array(c,float),x,v,n);FO.pave(m,R,0,0,l,h,ep,BRZ,NU,.05);[FO.anneau(m,R,0,0,q*min(l,h),q*min(l,h)+.07,.03,'#d9b468',NU,24,ep) for q in(.35,.62,.86)];FO.disque(m,R,0,0,.12,'#d9b468',NU,10,ep+.02);P=[FO.pt(R,a*l,b_*h,ep) for a,b_ in((-1,-1),(1,-1),(1,1),(-1,1))];co.append(P);[co.append([P[i],P[(i+1)%4],P[(i+1)%4]-n*.6,P[i]-n*.6]) for i in range(4)];FO.pave(m,R,0,0,l+.10,h+.10,.05,C3,PIERRE,.03,-.02)
def cachette(m,t,vers_,prof=1.5,d=.95):
    """une boîte de pierre ouverte d'un seul côté, le timbre au fond"""
    n=FO.unit(vers_);x=FO.unit(np.cross(UP,n));v=np.cross(n,x);t=np.array(t,float);F=t+n*prof;B=t-n*.25
    for a,b_,s in((x,v,1),(x,v,-1),(v,x,1),(v,x,-1)):q=[B+a*s*d-b_*d,F+a*s*d-b_*d,F+a*s*d+b_*d,B+a*s*d+b_*d];VB.quad(m,*q,-a*s,'#56618a',PIERRE);co.append(q);o=[p+a*s*.22 for p in q];VB.quad(m,*o,a*s,C1,PIERRE);VB.quad(m,q[1],q[2],o[2],o[1],n,C2,PIERRE)
    q=[B-x*d-v*d,B+x*d-v*d,B+x*d+v*d,B-x*d+v*d];VB.quad(m,*q,n,'#2a3252',PIERRE);co.append(q);TIMBRES.append((t,n))
# 1 : un rebond. La cachette est contre le mur de l'ouest, tournée vers le miroir du nord
cachette(m,L(-27.5,2.1,-37.4),V(.32,0,-1.));bronze(m,L(-25.2,2.1,-45.7),V(-.02,0,1.),1.7,1.25)
# 2 : un rebond en hauteur, sur un miroir penché au plafond de l'est
cachette(m,L(-12.6,2.5,-34.4),V(-.75,1.,-.0),1.3);bronze(m,L(-16.2,7.6,-34.4),V(.16,-1.,-.02),1.7,1.7)
# 3 : deux rebonds, d'un miroir à l'autre
cachette(m,L(-12.7,2.2,-44.9),V(-.10,0,1.),1.3);bronze(m,L(-14.0,2.3,-38.4),V(-.02,0,-1.),1.5,1.25);bronze(m,L(-16.1,2.3,-45.7),V(.10,0,1.),1.25,1.25)
for s,u in((1,-11.7),(-1,-28.3)):                                                                    # une frise : des joueurs oumés, leurs balles vertes
    n=V(-s,0,0);x=np.cross(UP,n);R=(L(u,0,-38.),x,UP,n)
    for k in range(7):c=(-6.2+k*2.05,6.3);FO.tube(m,[FO.pt(R,c[0],c[1]-.8,.05),FO.pt(R,c[0]+.05,c[1],.05),FO.pt(R,c[0],c[1]+.45,.05)],[.16,.13,.07],'#c9bda8',MAT,5);FO.disque(m,R,c[0],c[1]+.68,.16,'#c9bda8',MAT,10,.05);w=.5*(-1)**k;FO.tube(m,[FO.pt(R,c[0],c[1]+.3,.05),FO.pt(R,c[0]+w,c[1]+.75,.05)],.05,'#c9bda8',MAT,4);FO.disque(m,R,c[0]+w*1.9,c[1]+1.1+.3*math.sin(k*2),.11,'#58c88a',LUEUR,9,.05);[FO.tube(m,[FO.pt(R,c[0],c[1]-.75,.05),FO.pt(R,c[0]+q*.28,c[1]-1.35,.05)],.06,'#c9bda8',MAT,4) for q in(-1,1)]
    FO.pave(m,R,0,4.75,7.9,.08,.06,OR,NU,.01);FO.pave(m,R,0,7.95,7.9,.08,.06,OR,NU,.01)
FO.tour(m,H(L(-20,0,-36.)),0,0,[(.75,0),(.75,.15),(.5,.25),(.35,.7),(.5,.95),(.62,1.0),(0,1.02)],'#8b8ea2',PIERRE,14);VM.cube(co,L(-20,.5,-36.),X1,Z1,(.45,.5,.45))
for u,v in((-27.3,-31.4),(-12.7,-31.4)):VM.banc(m,co,L(u,0,v),PI,g)
for u in(-24.5,-15.5):VZ.lanterne(m,None,L(u,6.4,-32.),None,1.2);FO.tube(m,[L(u,6.9,-32.),L(u,9.,-32.)],.02,'#46507a',NU,3,False);LUM.append((L(u,6.4,-32.),.75,11.))
VZ.lanterne(m,None,L(-20,6.8,-41.),None,1.2);FO.tube(m,[L(-20,7.3,-41.),L(-20,9.,-41.)],.02,'#46507a',NU,3,False);LUM.append((L(-20,6.8,-41.),.8,11.))
# ------------------------------------------------------------------ la sortie : deux volées sous les maisons, et la terrasse au-dessus de la ville
m=T('montee');su=-20.;S0,S1=-46.,-60.;YL=9.6;WS=1.7;TU=(su+WS+15.4,su+WS+35.);TV=(-73.,-57.5);YT=float(VP.hauteur(XM+(TU[0]+TU[1])/2,ZM+(TV[0]+TV[1])/2))+.35-Y0;print('terrasse à',round(YT,1))
def volee(m,p,d,l,y0,y1,n):
    """des marches, de p le long de d (en plan), et la rampe solide"""
    x=np.array([-d[1],d[0]]);D=V(d[0],0,d[1]);X=V(x[0],0,x[1])
    for k in range(n):q=np.array(p)+np.array(d)*l*(k+.5)/n;y=y0+(y1-y0)*(k+1)/n;FO.bloc(m,L(q[0],y-.18,q[1]),(X,UP,D),(WS,.18,l/n/2+.02),['#7d86a4','#717a98'][k%2],PIERRE,.02);FO.plaque(m,(L(q[0],y+.004,q[1])-D*(l/n/2-.05),X,D,UP),0,0,WS*.96,.03,OR,NU,.0)
    A,B=np.array(p),np.array(p)+np.array(d)*l;co.append([L(*(A-x*WS)[:1],y0,(A-x*WS)[1]),L((A+x*WS)[0],y0,(A+x*WS)[1]),L((B+x*WS)[0],y1,(B+x*WS)[1]),L((B-x*WS)[0],y1,(B-x*WS)[1])])
dalle(m,box(su-WS,-46.6,su+WS,-46),0,'#434c6a',PIERRE,True,co);volee(m,(su,-46.6),(0,-1.),13.4,0,YL,27);dalle(m,box(su-WS,S1-2*WS,su+WS,S1),YL,'#434c6a',PIERRE,True,co);volee(m,(su+WS,S1-WS),(1.,0),15.4,YL,YT,27)
for s_ in(-1,1):
    mur(m,su+s_*WS,S0,su+s_*WS,S1,0,YL+4.4,C1,(-s_,0),PIERRE,co)
mur(m,su-WS,S1,su-WS,S1-2*WS,YL,YL+4.4,C1,(1,0),PIERRE,co);mur(m,su-WS,S1-2*WS,su+WS,S1-2*WS,YL,YL+4.4,C1,(0,1),PIERRE,co)
q=[L(su-WS,4.2,S0),L(su+WS,4.2,S0),L(su+WS,YL+4.4,S1+1.),L(su-WS,YL+4.4,S1+1.)];VB.quad(m,*q,-UP+Z1*.6,C4,PIERRE);dalle(m,box(su-WS,S1-2*WS,su+WS+3.,S1+1.),YL+4.4,C4,PIERRE,False)
for z,n_ in((S1,-1),(S1-2*WS,1)):
    A,B=su+WS,TU[0];pr=[(A,YL),(B,YT),(B,YT+1.),(A+3.,YT+1. if YL+4.4>YT+1. else YL+4.4),(A,YL+4.4)];pr=[(A,YL-.2),(B,YT-.2),(B,YT+1.1),(A+3.,max(YL+4.4,YT-4.)),(A,YL+4.4)];P=[L(u,y,z) for u,y in pr];m.add(P,V(0,0,n_),C1,PIERRE,FO._oreilles(pr),None,None,False);m.add(P,V(0,0,-n_),C3,PIERRE,FO._oreilles(pr),None,None,False);co.append([P[0],P[1],P[1]+UP*5,P[0]+UP*5]);FO.tube(m,[P[2],P[3]],.12,C2,PIERRE,6)
for k in range(4):q=L(su+WS*.97,2.6+k*2.45,-48.2-k*3.4);VZ.lanterne(m,None,q-X1*.42,(-1,0),.8);LUM.append((q-X1*.6,.55,6.5))
for k in range(4):q=L(su+WS+1.5+k*3.8,YL+2.7+k*2.2,S1-2*WS*.97);VZ.lanterne(m,None,q+Z1*.42,(0,1),.8);LUM.append((q+Z1*.6,.55,6.5))
for k in range(9):q=L(su-WS+.03,1.7+k*1.05,-47.6-k*1.45);FO.anneau(m,(q,-Z1,UP,X1),0,0,.20,.27,.03,'#6fc0c4',MAT,14)
m=T('terrasse');dalle(m,box(TU[0],TV[0],TU[1],TV[1]),YT,'#4a5372',PIERRE,True,co)
for r0,r1,c_,k in((4.4,4.7,OR,NU),(3.,3.15,'#8f93ac',PIERRE)):FO.tour(m,H(L((TU[0]+TU[1])/2,YT+.012,(TV[0]+TV[1])/2)),0,0,[(r1,0),(r0,.004)],c_,k,36)
def balustre(u0,v0,u1,v1):
    a,b_=L(u0,YT,v0),L(u1,YT,v1);l=np.linalg.norm(b_-a);n=max(1,int(l/1.3));FO.tube(m,[a+UP*1.0,b_+UP*1.0],.11,C2,PIERRE,6);[FO.tour(m,H(a+(b_-a)*k/n),0,0,[(.13,0),(.17,.35),(.08,.7),(.13,.98)],C2,PIERRE,7) for k in range(n+1)];co.append([a,b_,b_+UP*1.1,a+UP*1.1]);d=(b_-a)/l;nn=np.cross(d,UP);[VB.quad(m,a-UP*6.,b_-UP*6.,b_,a,nn*e,C1,PIERRE) for e in(-1,1)]
gp=TU[0]+5.;balustre(TU[0],TV[1],TU[1],TV[1]);balustre(TU[1],TV[1],TU[1],TV[0]);balustre(TU[1],TV[0],gp+3.1,TV[0]);balustre(gp-3.1,TV[0],TU[0],TV[0]);balustre(TU[0],TV[0],TU[0],S1-2*WS);balustre(TU[0],S1,TU[0],TV[1])
PF=L(gp,YT,TV[0]);[FO.bloc(m,PF+X1*s_*2.75+UP*2.6,(X1,UP,Z1),(.55,2.7,.7),'#5b6888',PIERRE,.08) or VM.cube(co,PF+X1*s_*2.75+UP*2.6,X1,Z1,(.55,2.7,.7)) for s_ in(-1,1)];VO.anneau(m,PF+UP*2.2+Z1*.3,2.35,.24,C2,PIERRE,24,Z1);FO.bloc(m,PF+UP*5.0,(X1,UP,Z1),(3.2,.5,.8),'#6c7490',PIERRE,.08);VB.quad(m,PF-X1*2.6-Z1*.45,PF+X1*2.6-Z1*.45,PF+X1*2.6-Z1*.45+UP*5,PF-X1*2.6-Z1*.45+UP*5,Z1,'#2a3252',MAT)
for u,v,f,l_ in((TU[1]-1.4,-61.,VM.banc,-PI/2),(TU[1]-1.6,-68.,VM.lunette,PI/2),(TU[1]-1.5,-58.8,VM.arbre,0),(TU[0]+1.6,-71.4,VM.arbre,0),(TU[0]+11.,-58.6,VM.jarres,PI),(TU[1]-1.4,-71.2,VM.table,0)):f(m,co,L(u,YT,v),l_,g)
for u,v in((TU[1]-.9,-64.8),(TU[1]-9.,TV[1]-.9),(gp-3.6,TV[0]+1.),(gp+3.6,TV[0]+1.)):VZ.lanterne(m,None,L(u,YT+3.2,v),None,1.1,Y0+YT);LUM.append((L(u,YT+3.2,v),.95,11.))
exec(open('outils/marche_jeu.py').read())
