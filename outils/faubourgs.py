"""Les Faubourgs bas de la Cité muette : tout un quartier entre la gare, le canal et le ravin. Rues, toits, canal, maisons où l'on entre, trois horloges à réveiller, et le pont du marché.
Usage : G=<godot> bash outils/ville.sh faubourgs"""
import sys,time,math,json,numpy as np;t0=time.time();sys.path.insert(0,'outils')
import formes as FO,ville_plan as VP,ville_bati as VB,ville_zone as VZ,ville_scene as VS,ville_meubles as VM,ville_monuments as VO,ville_dedans as VD,blocs as BL,habillage as ha,recoins as RC,mises_en_scene as mi
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
from shapely import STRtree
V=VB.V;UP=VB.UP;MAT,FAC,NU,FEN,PIERRE,LUEUR=range(6);PI=math.pi;ZONE='faubourgs';sol=VP.hauteur;sol1=lambda x,z:float(sol(x,z));X1,Z1=V(1,0,0),V(0,0,1);OR='#c89a48'
T=VZ.Tas();plan=VZ.plan();A=VB.Ville(plan);FB=VP.FAUBOURGS;CAN=LineString(VP.CANAL);coll=[];LAMPES=[];portee={}
H=lambda p:(np.array(p,float),X1,-Z1,UP);d2=lambda a,b:math.hypot(a[0]-b[0],a[1]-b[1])
maisons=[b for b in A.B if b['fb']];voisines=[b for b in A.B if not b['fb'] and b['p'].distance(CAN)<VP.CANAL_L+26 and b['c'][1]>VP.ravin(b['c'][0])];ids={id(b) for b in maisons+voisines}
C=VZ.Cartes(-168,96,168,486,sol);pas_=lambda *q:tuple(round(float(v),3) for v in q)
# ------------------------------------------------------------------ les maisons où l'on entre : (qui y vivait, près d'où, étages, escalier jusqu'au toit)
OUVERTES=[('tablee',17,338,2,1),('horloger',21,245,2,1),('boulanger',-8,225,1,0),('enfants',-46,314,2,0),('ecole',56,298,1,0),('tisserande',91,221,2,1),('lavandiere',-82,261,1,1),('musicien',-60,196,2,1),('veilleur',10,186,1,0),('herboriste',58,222,2,1),('passeur',-94,153,2,1),('bureau',-20,361,1,0)]
DED={}
for genre,x,z,et,es in OUVERTES:
    L=sorted([b for b in maisons if VD.ouvrable(b) and 'ouverte' not in b and A.porte_de(b)>=0 and b['p'].area<130],key=lambda b:d2(b['c'],(x,z)))
    for b in L[:8]:
        b['iporte']=A.porte_de(b)
        try:VD.preparer(b,et,bool(es));DED[genre]=b;break
        except AssertionError:b.pop('ouverte',None)
    assert genre in DED,genre
print({k:pas_(*b['c']) for k,b in DED.items()})
# ------------------------------------------------------------------ les maisons, par îlot
lamp=[];kios=[];ilots={}
for b in maisons+voisines:ilots.setdefault((b['fb'],b['ilot']),[]).append(b)
for (fb,i),L in ilots.items():
    n=('' if fb else 'v')+str(i);c=[]
    for b in L:
        ba=min(sol1(*p) for p in b['P']);A.maison(T('pres_'+n),b,0,c if fb else None,lamp,ba);A.maison(T('mi_'+n),b,1,None,None,ba);C.bati(b['P'],b['sol']+b['H']+.4)
        if b.get('esc'):VD.kiosque(b,T('pres_'+n),T('mi_'+n),kios,c)
    if fb:coll.append(VB.triangles(c))
    P=np.concatenate([b['P'] for b in L]);r=np.hypot(*(P-(P.max(0)+P.min(0))/2).T).max();f=(33 if fb else 26)+r;portee['pres_'+n]=(0,f);portee['men_'+n]=(0,27+r);portee['mi_'+n]=(f,0)
bat=STRtree([b['p'] for b in maisons+voisines]);BA=maisons+voisines
def coin(p):return f'{int(p[0]+168)//42}_{int(p[2]-96)//42}'
def de_pres(p):n='rue_'+coin(p);portee[n]=(0,58);return T(n)
# ------------------------------------------------------------------ les trois horloges
TOURS=dict(A=(4.,236.),B=(-96.,262.),C=(92.,238.));HT=18.;RT=3.4;octo=lambda r,c,ph=PI/8:VO.rond(r,8,c,ph);YB={}
def disque_coll(co,c,y,r0,r1,a0=0.,a1=2*PI,n=16):
    for k in range(n):a,e=a0+(a1-a0)*k/n,a0+(a1-a0)*(k+1)/n;p=lambda r,t:V(c[0]+r*math.cos(t),y,c[1]+r*math.sin(t));co.append([p(r0,a),p(r1,a),p(r1,e),p(r0,e)])
def secteur(m,c,y,ep,r0,r1,a0,a1,n,col,coll_=None):
    p=lambda r,t,h:V(c[0]+r*math.cos(t),h,c[1]+r*math.sin(t))
    for k in range(n):
        a,e=a0+(a1-a0)*k/n,a0+(a1-a0)*(k+1)/n;w=(a+e)/2;VB.quad(m,p(r0,a,y),p(r1,a,y),p(r1,e,y),p(r0,e,y),UP,FO.ton(col,1.12),PIERRE);VB.quad(m,p(r0,a,y-ep),p(r1,a,y-ep*.6),p(r1,e,y-ep*.6),p(r0,e,y-ep),-UP,FO.ton(col,.7),PIERRE);VB.quad(m,p(r1,a,y-ep*.6),p(r1,e,y-ep*.6),p(r1,e,y),p(r1,a,y),V(math.cos(w),0,math.sin(w)),col,PIERRE)
        if coll_ is not None:coll_+=[[p(r0,a,y),p(r1,a,y),p(r1,e,y),p(r0,e,y)],[p(r0,a,y-ep),p(r1,a,y-ep*.6),p(r1,e,y-ep*.6),p(r0,e,y-ep)],[p(r1,a,y-ep*.6),p(r1,e,y-ep*.6),p(r1,e,y),p(r1,a,y)]]
    if a1-a0<2*PI-.01:
        for t,s in((a0,-1),(a1,1)):q=[p(r0,t,y-ep),p(r1,t,y-ep*.6),p(r1,t,y),p(r0,t,y)];VB.quad(m,*q,V(-math.sin(t)*s,0,math.cos(t)*s),col,PIERRE);coll_ is not None and coll_.append(q)
def horloge(k,c,trou=None,creuse=False):
    """trou : l'angle où le balcon s'interrompt, pour qui monte par l'extérieur"""
    m=T('tour_'+k);co=[];y0=sol1(*c);yb=y0+HT;YB[k]=yb;c1,c2='#5b6888','#9a9cb0';VO.fut(m,c,y0-1.,HT+1.,RT,RT,8,c1,False)
    P=octo(RT,c);[co.append([V(*(P[i][0],y0-1.5,P[i][1])),V(P[(i+1)%8][0],y0-1.5,P[(i+1)%8][1]),V(P[(i+1)%8][0],yb,P[(i+1)%8][1]),V(P[i][0],yb,P[i][1])]) for i in range(8)]
    VB.bandeau(m,P,y0-1.,y0+.7,.35,.22,'#465270',PIERRE)
    for y in(y0+6.,y0+12.):VB.bandeau(m,P,y-.2,y+.2,.02,.10,c2,PIERRE,True,True)
    for i in range(8):                                                             # des chaînes de pierre aux angles
        for j in range(12):a=PI/8+i*PI/4;q=V(c[0]+math.cos(a)*(RT-.05),y0+1.+j*1.45,c[1]+math.sin(a)*(RT-.05));FO.bloc(m,q+UP*.35,(V(math.cos(a),0,math.sin(a)),UP,V(-math.sin(a),0,math.cos(a))),(.10,.32,.30 if j%2 else .20),FO.ton(c2,.86),PIERRE,.02) if (i*3+j)%4 else None
    s0,s1=(0,2*PI) if trou is None else (trou+.62,trou-.62+2*PI);secteur(m,c,yb,.55,RT-.02,4.9,s0,s1,20,c2,co)
    if creuse:                                                                    # le puits carré débouche au milieu
        for a,b in(((-RT,-1.3),(-RT,RT)),((1.3,RT),(-RT,RT)),((-1.3,1.3),(-RT,-1.3)),((-1.3,1.3),(1.3,RT))):q=box(c[0]+a[0],c[1]+b[0],c[0]+a[1],c[1]+b[1]).intersection(Polygon(P));q=VB.ferme(q);VB.dalle(m,q,yb,'#6c7490',PIERRE);co.append(np.c_[q[:,0],np.full(len(q),yb),q[:,1]])
    else:VB.dalle(m,P,yb,'#6c7490',PIERRE);co.append(np.c_[P[:,0],np.full(8,yb),P[:,1]])
    n=22
    for i in range(n):                                                             # la balustrade
        a,e=s0+(s1-s0)*i/n,s0+(s1-s0)*(i+1)/n;p,q=[V(c[0]+4.78*math.cos(t),yb,c[1]+4.78*math.sin(t)) for t in(a,e)];FO.tube(m,[p+UP*.50,q+UP*.50],.055,OR,NU,5,False);FO.tour(m,H(p),0,0,[(.07,0),(.10,.2),(.05,.45)],c2,PIERRE,5);co.append([p,q,q+UP*.5,p+UP*.5])
    for i in range(8):a=i*PI/4+PI/8;q=V(c[0]+2.95*math.cos(a),yb,c[1]+2.95*math.sin(a));FO.tour(m,H(q),0,0,[(.34,0),(.34,.25),(.21,.35),(.19,3.0),(.34,3.25),(.34,3.5)],c2,PIERRE,8);VM.cube(co,q+UP*1.7,X1,Z1,(.2,1.7,.2))
    PR=octo(3.7,c);VB.bandeau(m,PR,yb+3.4,yb+3.95,.0,.25,c2,PIERRE,True,False);m.add([V(p[0],yb+3.42,p[1]) for p in PR],-UP,'#4a4468',MAT,FO._oreilles([tuple(p) for p in PR]),None,None,False);VO.coupole(m,c,yb+3.9,3.75,4.2,'#2c5f6a',16,8);co.append(('m',PR,yb+3.6,4.4,((1,0),(.84,.52),(.3,.96),(0,1))));co.append(np.array([V(p[0],yb+3.42,p[1]) for p in PR]))
    for i in range(4):                                                             # quatre cadrans, éteints
        a=i*PI/2;d=V(math.cos(a),0,math.sin(a));R=(V(c[0],yb-3.3,c[1])+d*(RT*math.cos(PI/8)),FO.unit(np.cross(UP,d)),UP,d);FO.tour(m,R,0,0,[(1.50,0),(1.50,.22),(1.32,.26),(1.28,.14),(0,.14)],c2,PIERRE,24);FO.disque(m,R,0,0,1.27,'#39456a',MAT,24,.15);[FO.plaque(m,FO.dep(R,math.cos(q*PI/6)*1.08,math.sin(q*PI/6)*1.08,.17,q*PI/6),0,0,.10,.035,'#8b93b0',MAT,.0) for q in range(12)]
    C.bati(octo(4.4,c),yb+.3);C.bati(octo(3.,c),yb+6.);return m,co
# la tour du pain : des marches en saillie, tout autour
m,co=horloge('A',TOURS['A'],trou=9*.873+.3);c=TOURS['A'];MARCHES=[]
for k in range(10):
    a=.3+k*.873;y=sol1(*c)+1.6+1.65*k;d=V(math.cos(a),0,math.sin(a));t=V(-math.sin(a),0,math.cos(a));p=V(c[0],y,c[1])+d*(RT+1.12);w=.95 if k%3 else 1.25;FO.bloc(m,p-UP*.18,(t,UP,d),(w,.18,.95),'#9a9cb0',PIERRE,.05);FO.bloc(m,p-UP*.55-d*.45,(t,UP,d),(w*.55,.22,.75),'#5b6888',PIERRE,.04);FO.plaque(m,(p,t,d,UP),0,.82,w*.86,.05,OR,NU,.0,.012);VM.cube(co,p-UP*.18,t,d,(w,.18,.95));VM.cube(co,p-UP*.55-d*.45,t,d,(w*.55,.2,.75));MARCHES.append(pas_(*p))
coll.append(VB.triangles(co))
# la tour des lavoirs : creuse, et sa porte est murée. On y entre par-dessous, depuis le canal
m,co=horloge('B',TOURS['B'],creuse=True);c=TOURS['B'];FY=VP.CANAL_F;yb=YB['B'];mb=ha.MAILLES.setdefault('maison_tour_b',FO.M());PC,PS,PO='#8f93a8','#5f6884','#4a5270'
d=V(1,0,0);R=(V(c[0]+RT*math.cos(PI/8),sol1(*c),c[1]),V(0,0,-1),UP,d);A.entour(m,R,.9,2.5,'#9a9cb0')
for j in range(5):
    for i in range(3):x=-.6+.6*i+(.15 if j%2 else -.1);abs(x)<.8 and FO.pave(m,R,x,.25+.5*j,.28,.23,.10,FO.ton('#6c7490',.85+.1*((i+j)%3)),PIERRE,.03)
mur=lambda q,n,col=PC,k=FO.PIERRE:(VB.quad(mb,*q,n,col,k),co.append(q))
a16=np.linspace(0,2*PI,17)+PI/16;RC_=6.2;yc=FY+3.3
for i in range(16):
    p,q=[V(c[0]+RC_*math.cos(t),0,c[1]+RC_*math.sin(t)) for t in(a16[i],a16[i+1])];w=(a16[i]+a16[i+1])/2;nn=V(-math.cos(w),0,-math.sin(w))
    if math.cos(w)<-.97:
        mur([p+UP*(FY+2.8),q+UP*(FY+2.8),q+UP*yc,p+UP*yc],nn);continue
    mur([p+UP*FY,q+UP*FY,q+UP*yc,p+UP*yc],nn)
    if i%2==0:FO.tour(mb,H(p+nn*.25+UP*FY),0,0,[(.42,0),(.42,.3),(.26,.45),(.24,2.4),(.42,2.8),(.5,3.3)],PS,FO.PIERRE,9)
VB.dalle(mb,VO.rond(RC_+.1,16,c,PI/16),FY,'#3c4560',FO.PIERRE);co.append(np.array([V(p[0],FY,p[1]) for p in VO.rond(RC_+.3,16,c,PI/16)]))
for a,b in(((-7,-1.3),(-7,7)),((1.3,7),(-7,7)),((-1.3,1.3),(-7,-1.3)),((-1.3,1.3),(1.3,7))):q=VB.ferme(box(c[0]+a[0],c[1]+b[0],c[0]+a[1],c[1]+b[1]).intersection(Polygon(VO.rond(RC_+.1,16,c,PI/16))));VB.dalle(mb,q,yc,PO,FO.PIERRE,False);co.append(np.c_[q[:,0],np.full(len(q),yc),q[:,1]])
for s,ax in((1,0),(-1,0),(1,1),(-1,1)):                                             # le puits carré : on y monte d'un mur à l'autre
    e=V(1,0,0) if ax==0 else V(0,0,1);t=V(0,0,1) if ax==0 else V(1,0,0);o=V(c[0],0,c[1])+e*s*1.3;ys=np.linspace(yc,yb,7);mur([o-t*1.3+UP*yc,o+t*1.3+UP*yc,o+t*1.3+UP*yb,o-t*1.3+UP*yb],-e*s,PC)
    for y in ys[1:-1]:FO.bloc(mb,o+UP*y-e*s*.02,(t,UP,e),(1.3,.06,.05),OR,FO.NU,.01)
REPOS=[]
for k,(s,ax,y) in enumerate(((1,1,yc+6.2),(-1,1,yc+12.6))):e=V(0,0,1);p=V(c[0],y,c[1])+e*s*1.02;FO.bloc(mb,p-UP*.12,(X1,UP,Z1),(1.28,.12,.28),'#a9a4b4',FO.PIERRE,.03);VM.cube(co,p-UP*.12,X1,Z1,(1.29,.12,.28));REPOS.append(pas_(*p))
FO.tour(mb,H((c[0],FY,c[1])),0,0,[(1.0,0),(1.0,.9),(.85,1.0),(0,1.0)],'#a9a4b4',FO.PIERRE,14);co.append(('m',VO.rond(1.0,12,c),FY,1.0,((1,0),(1,.98),(0,1))))
xq=-VP.CANAL_X+VP.CANAL_L;x1=c[0]-RC_*math.cos(PI/16);z0,z1=c[1]-1.21,c[1]+1.21                       # le tunnel
mur([V(xq-.1,FY,z0),V(x1,FY,z0),V(x1,FY+2.8,z0),V(xq-.1,FY+2.8,z0)],Z1);mur([V(xq-.1,FY,z1),V(x1,FY,z1),V(x1,FY+2.8,z1),V(xq-.1,FY+2.8,z1)],-Z1);mur([V(xq-.1,FY,z0),V(x1,FY,z0),V(x1,FY,z1),V(xq-.1,FY,z1)],UP,'#3c4560');mur([V(xq-.1,FY+2.8,z0),V(x1,FY+2.8,z0),V(x1,FY+2.8,z1),V(xq-.1,FY+2.8,z1)],-UP,PO)
for k in range(7):x=xq+1.+k*3.3;[FO.bloc(mb,V(x,FY+1.4,z),(X1,UP,Z1),(.22,1.4,.12),PS,FO.PIERRE,.04) for z in(z0,z1)];FO.bloc(mb,V(x,FY+2.72,c[1]),(X1,UP,Z1),(.22,.12,1.2),PS,FO.PIERRE,.04)
LAMPES+=[(xq+6.,FY+2.1,c[1],2.0,7.5),(xq+16.,FY+2.1,c[1],2.0,7.5),(c[0]-3.,FY+2.4,c[1]+2.6,2.2,9.),(c[0]+3.,FY+2.4,c[1]-2.6,1.9,8.),(c[0]+.9,yc+4.,c[1]+.9,1.9,8.),(c[0]-.9,yc+12.5,c[1]-.9,1.9,8.5)]
coll.append(VB.triangles(co))
# la tour des tisserands : trois toiles roses, tendues dehors
m,co=horloge('C',TOURS['C']);c=TOURS['C'];TOILES=[]
for k,(a,y) in enumerate(((PI+.2,.95),(PI+1.12,7.3),(PI+2.04,13.6))):
    d=V(math.cos(a),0,math.sin(a));t=V(-math.sin(a),0,math.cos(a));p=V(c[0],sol1(*c)+y,c[1])+d*6.75;TOILES.append(pas_(*p))
    for s in(-1,1):
        for r in(4.9,8.6):q=p+d*(r-6.75)+t*s*1.75;FO.tube(m,[q-UP*.15,V(q[0],sol1(*c)-.3,q[2])],.10,'#6e4d3c',MAT,6,False);FO.tour(m,H(q-UP*.1),0,0,[(.14,0),(.17,.12),(0,.3)],OR,NU,7);k and VM.cube(co,V(q[0],sol1(*c)+y/2,q[2]),X1,Z1,(.1,y/2,.1))
        FO.tube(m,[p+d*(4.6-6.75)+t*s*1.75-UP*.05,p+d*1.9+t*s*1.75-UP*.05],.07,'#8a6448',MAT,5)
    for r in(4.9,8.6):q=p+d*(r-6.75);FO.tube(m,[q-t*1.75-UP*.05,q+t*1.75-UP*.05],.07,'#8a6448',MAT,5)
coll.append(VB.triangles(co))
# ------------------------------------------------------------------ le canal : ses quais, ses escaliers, son eau
m=T('quais');canal=CAN.buffer(VP.CANAL_L,cap_style=2);q0=CAN.offset_curve(VP.CANAL_L);q1=CAN.offset_curve(-VP.CANAL_L);ca=[];FY=VP.CANAL_F
ESC=[];marches=[]
for t in(.10,.36,.60,.86):                                                          # quatre escaliers, du quai au fond
    s=t*q1.length;p,q=[np.array(q1.interpolate(s+k).coords[0]) for k in(0,.5)];u=(q-p)/np.hypot(*(q-p));n=np.array(q1.interpolate(s).coords[0])-np.array(CAN.interpolate(CAN.project(Point(*p))).coords[0]);n=-n/np.hypot(*n);ESC.append((p,u,n))
pres_esc=lambda x,z:any(-3.6<np.dot(np.array([x,z])-p,u)<1.4 and abs(np.dot(np.array([x,z])-p,n))<1.5 for p,u,n in ESC)
haut=lambda x,z:sol1(x,z)+(.0 if pres_esc(x,z) else .55);sN=.735*q1.length;pN,qN=[np.array(q1.interpolate(sN+k).coords[0]) for k in(0,.5)];uN=(qN-pN)/np.hypot(*(qN-pN));nN=pN-np.array(CAN.interpolate(CAN.project(Point(*pN))).coords[0]);nN=nN/np.hypot(*nN)
trou=unary_union([Point(xq,TOURS['B'][1]).buffer(1.21),Point(*pN).buffer(1.1)])
VZ.muraille(m,q0.coords,lambda x,z:sol1(x,z)+.55,FY-.5,'#566080',PIERRE,1,3.5,ca,'#8f90a4');VZ.muraille(m,q0.coords,lambda x,z:sol1(x,z)+.55,lambda x,z:sol1(x,z)-.2,'#6a7392',PIERRE,-1,3.5,ca)
for g_ in q1.difference(trou).geoms:VZ.muraille(m,g_.coords,haut,FY-.5,'#566080',PIERRE,-1,1.3,ca,'#8f90a4');VZ.muraille(m,g_.coords,haut,lambda x,z:sol1(x,z)-.2,'#6a7392',PIERRE,1,2.6,ca)
for g_ in q1.intersection(trou).geoms:VZ.muraille(m,g_.coords,lambda x,z:sol1(x,z)+.55,FY+2.8,'#566080',PIERRE,-1,2.,ca,'#8f90a4');VZ.muraille(m,g_.coords,lambda x,z:sol1(x,z)+.55,lambda x,z:sol1(x,z)-.2,'#6a7392',PIERRE,1,2.,ca)
R=(V(xq-.02,FY,TOURS['B'][1]),V(0,0,1),UP,V(-1,0,0));[FO.pave(m,R,x,1.4,.22,1.4,.22,'#9a9cb0',PIERRE,.04) for x in(-1.4,1.4)];FO.pave(m,R,0,2.98,1.75,.24,.30,'#9a9cb0',PIERRE,.04);FO.anneau(m,R,0,2.98,.16,.30,.10,OR,NU,16,.30)
p=VB.ferme(canal);VB.dalle(m,p,FY,'#2b3350',PIERRE);ca.append(np.c_[p[:,0],np.full(len(p),FY),p[:,1]][np.array(FO._oreilles([tuple(a) for a in p]))].reshape(-1,3));VB.dalle(T('eau_canal'),p,FY+.62,'#0a1020',PIERRE);p=VO.rond(6.2,16,TOURS['B'],PI/16);VB.dalle(T('eau_canal'),p,FY+.62,'#0a1020',PIERRE)
co=[]
for p,u,n in ESC:
    y=sol1(*p);W=V(u[0],0,u[1]);N=V(n[0],0,n[1]);o=V(p[0],y,p[1])+N*.88;nb=int((y-FY)/.30);L=nb*.46;FO.bloc(m,o-W*1.3-UP*(y-FY)/2,(W,UP,N),(1.3,(y-FY)/2,.86),'#7a819c',PIERRE,.03);VM.cube(co,o-W*1.3-UP*(y-FY)/2,W,N,(1.3,(y-FY)/2,.86))
    for k in range(nb):h=(y-FY)*(1-(k+1)/(nb+1))/2;FO.bloc(m,o+W*(k+.5)*.46+UP*(FY-y+h),(W,UP,N),(.23,h,.86),['#7a819c','#6d7492'][k%2],PIERRE,.02)
    a,b=o,o+W*L-UP*(y-FY);co+=[[a-N*.86,b-N*.86,b+N*.86,a+N*.86],[a+N*.86,b+N*.86,V(a[0],FY,a[2])+N*.86,V(a[0],FY,a[2])+N*.86+W*.01]];FO.tube(m,[a+N*.80+UP*.9-W*2.4,a+N*.80+UP*.9,b+N*.80+UP*.9],.035,OR,NU,5);[FO.tube(m,[a+(b-a)*t+N*.8,a+(b-a)*t+N*.8+UP*.9],.02,'#46507a',NU,4,False) for t in np.linspace(0,1,6)]
coll+=ca;coll.append(VB.triangles(co));C.H[C.masque(canal.exterior.coords)]=FY
# ------------------------------------------------------------------ le ravin et ses ponts
XM_=-104.;m=T('ravin');r=[(x,float(VP.ravin(x))) for x in np.linspace(-420,450,150)];RL=VP.RL
for s in(-1,1):
    for k in range(3):VZ.muraille(m,[(x,z+s*(RL-k*1.6)) for x,z in r],(lambda x,z:sol1(x,z)+.5) if k==0 else (lambda x,z,k=k:sol1(x,z)-15.*k),lambda x,z,k=k:sol1(x,z)-15.*(k+1),['#5a6484','#434c70','#2c3558'][k],PIERRE,1 if s>0 else -1,6.,None,'#8a90a8' if k==0 else None)
    g=np.random.default_rng(40+s)                                                   # la ville descend aussi dans le ravin : des maisons accrochées à la falaise
    for x in np.arange(-330,340,9.5):
        if min(abs(x-q) for q in(XM_,0.,7.,100.))<8.5 or g.random()<.22:continue
        w=g.uniform(3.,4.6);z=float(VP.ravin(x))+s*RL;y1=sol1(x,z+s*1.5)-g.uniform(1.5,7.);h=3.05*int(g.integers(2,9));d=g.uniform(1.4,2.6);P=VB.ferme(box(x-w,min(z,z-s*d),x+w,max(z,z-s*d)).buffer(-.5).buffer(.5,quad_segs=2));Q,_,l,nn=VB.aretes(P);c_=VB.MURS[int(g.integers(7))]
        for i in range(len(P)):
            if nn[i][1]*s>.5:continue
            nt=max(1,round(l[i]/2.7));VB.quad(m,V(P[i][0],y1-h,P[i][1]),V(Q[i][0],y1-h,Q[i][1]),V(Q[i][0],y1,Q[i][1]),V(P[i][0],y1,P[i][1]),V(nn[i][0],0,nn[i][1]),c_,FAC if l[i]>1.2 else MAT,[(0,0),(nt,0),(nt,h),(0,h)],(l[i]/nt,g.random()))
        VB.dalle(m,P,y1,VB.TOITS[int(g.integers(5))],PIERRE);VB.bandeau(m,P,y1-.2,y1+.15,.05,.25,VB.BORDS[int(g.integers(3))],MAT,True)
VB.dalle(m,np.array([(x,z-RL-2) for x,z in r]+[(x,z+RL+2) for x,z in r[::-1]]),-44.,'#1a2140',MAT)
co=[]
VZ.muraille(FO.M(),[(x,z+RL) for x,z in r if abs(x)<150],lambda x,z:sol1(x,z)+.5,lambda x,z:sol1(x,z)-16.,'#000000',PIERRE,1,6.,coll)
def garde(p,q,m,h=.95,pas=1.6):
    """un garde-corps de pierre entre deux points"""
    L=np.linalg.norm(q-p);n=max(1,int(L/pas));u=(q-p)/L;FO.tube(m,[p+UP*h,q+UP*h],.10,'#9a9cb0',PIERRE,6);[FO.tour(m,H(p+(q-p)*k/n),0,0,[(.12,0),(.15,h*.35),(.07,h*.7),(.12,h)],'#8b90a8',PIERRE,6) for k in range(n+1)];co.append([p-UP*.2,q-UP*.2,q+UP*(h+.1),p+UP*(h+.1)])
def pont(x,w,z0,z1,y0,y1,nom,fin=None):
    """un pont en dos d'âne, de z0 (sud) à z1 (nord) ; fin : la part qui en reste, depuis le sud"""
    m=T(nom);n=14;f=lambda t:(z0+(z1-z0)*t,y0+(y1-y0)*t+1.3*math.sin(PI*t));k1=n if fin is None else int(n*fin)
    for k in range(k1):
        (za,ya),(zb,yb_)=f(k/n),f((k+1)/n);nn=V(0,abs(zb-za),(yb_-ya)*(1 if zb<za else -1));q=[V(x-w,ya,za),V(x+w,ya,za),V(x+w,yb_,zb),V(x-w,yb_,zb)];VB.quad(m,*q,nn,'#6c7490',PIERRE);co.append(q);e=lambda t:.7+5.5*abs(2*t-1)**2.2
        ea,eb=e(k/n),e((k+1)/n)
        for s in(-1,1):VB.quad(m,V(x+s*w,ya-ea,za),V(x+s*w,yb_-eb,zb),V(x+s*w,yb_,zb),V(x+s*w,ya,za),V(s,0,0),'#56618a',PIERRE);co.append([V(x+s*w,ya-ea,za),V(x+s*w,yb_-eb,zb),V(x+s*w,yb_,zb),V(x+s*w,ya,za)]);garde(V(x+s*(w-.12),ya,za),V(x+s*(w-.12),yb_,zb),m)
        VB.quad(m,V(x-w,ya-ea,za),V(x+w,ya-ea,za),V(x+w,yb_-eb,zb),V(x-w,yb_-eb,zb),-UP,'#39425f',PIERRE)
    return f
XM=-104.;zs=float(VP.ravin(XM))+RL;f_=pont(XM,3.0,zs+1.,zs-2*RL-1.,sol1(XM,zs+3),9.,'pont_marche');PM=(XM,zs)
f0=pont(0.,4.2,float(VP.ravin(0))+RL+1.,float(VP.ravin(0))-RL-1.,sol1(0,float(VP.ravin(0))+RL+3),9.,'pont_casse',.30);zc=float(VP.ravin(0))
mp=T('passe_pont');cpp=[];n_=22;t0_=3.6/14                                          # le même, entier : il n'existe que dans la Mémoire
for k in range(n_):
    a_,b_=t0_+(1-t0_)*k/n_,t0_+(1-t0_)*(k+1)/n_;(za,ya),(zb,yb_)=f0(a_),f0(b_);q=[V(-4.1,ya+.03,za),V(4.1,ya+.03,za),V(4.1,yb_+.03,zb),V(-4.1,yb_+.03,zb)];VB.quad(mp,*q,UP,'#ffffff',MAT);cpp.append(q);e=lambda t:.7+5.5*abs(2*t-1)**2.2
    for s in(-1,1):w=[V(s*4.1,ya-e(a_),za),V(s*4.1,yb_-e(b_),zb),V(s*4.1,yb_,zb),V(s*4.1,ya,za)];VB.quad(mp,*w,X1*s,'#ffffff',MAT);FO.tube(mp,[V(s*3.95,ya+.95,za),V(s*3.95,yb_+.95,zb)],.09,'#ffffff',MAT,5,False);FO.tour(mp,H(V(s*3.95,ya,za)),0,0,[(.12,0),(.15,.35),(.07,.7),(.12,.95)],'#ffffff',MAT,6);cpp.append([V(s*4.,ya,za),V(s*4.,yb_,zb),V(s*4.,yb_+1.,zb),V(s*4.,ya+1.,za)])
Qp=VB.triangles(cpp);T('passe_pont_solide').add(Qp,UP,'#ffffff',0,np.arange(len(Qp)).reshape(-1,3),None,None,False)
g=np.random.default_rng(8);m=T('pont_casse');z_,y_=f0(4/14)
for k in range(9):FO.bloc(m,V(g.uniform(-4,4),y_-.5-.3*g.random(),z_-.1-.5*g.random()),(FO.unit(V(1,g.normal()*.3,g.normal()*.3)),UP,Z1),(g.uniform(.4,.9),g.uniform(.3,.6),g.uniform(.3,.7)),['#6c7490','#56618a'][k%2],PIERRE,.06)
for k in range(26):t=g.uniform(.34,.92);z,y=f0(t);p=V(g.uniform(-4.,4.),y-.4+g.normal()*.5+2.5*max(0,g.normal())*.4,z);FO.bloc(m,p,(FO.unit(g.normal(size=3)*.35+X1),FO.unit(UP+g.normal(size=3)*.3),Z1),(g.uniform(.3,1.1),g.uniform(.25,.5),g.uniform(.3,.9)),['#6c7490','#56618a','#7a819c'][k%3],PIERRE,.06)     # ce qui en restait, arrêté en l'air
xe=100.;f1=pont(xe,3.0,float(VP.ravin(xe))+RL+1.,float(VP.ravin(xe))-RL-1.,sol1(xe,float(VP.ravin(xe))+RL+3),9.,'pont_est');PE=(xe,float(VP.ravin(xe))+RL)
def chatelet(m,x,z,y,w=3.0,nom=''):
    """la tour-porte d'un pont : on passe dessous, à travers une porte ronde"""
    for s in(-1,1):FO.bloc(m,V(x+s*(w+.35),y+3.1,z),(X1,UP,Z1),(1.35,3.3,1.5),'#5b6888',PIERRE,.10);VM.cube(co,V(x+s*(w+.35),y+3.1,z),X1,Z1,(1.35,3.3,1.5));VO.coupole(m,(x+s*(w+.35),z),y+6.4,1.45,1.9,'#46436c',10,6);co.append(('m',VO.rond(1.45,8,(x+s*(w+.35),z)),y+6.4,1.9,((1,0),(.6,.8),(0,1))))
    FO.bloc(m,V(x,y+5.5,z),(X1,UP,Z1),(w-.9,.95,1.2),'#6c7490',PIERRE,.06);VM.cube(co,V(x,y+5.5,z),X1,Z1,(w-.9,.95,1.2))
    for s in(-1,1):VO.anneau(m,V(x,y+2.2,z+s*1.3),2.38,.24,'#9a9cb0',PIERRE,22,V(0,0,s))
    P=[];a=np.linspace(0,PI,12)
    for i in range(11):p,q=[V(x+math.cos(t)*2.3,y+2.2+math.sin(t)*2.3,z) for t in(a[i],a[i+1])];c0=V(x,y+2.2,z);VB.quad(m,p-Z1*1.2,q-Z1*1.2,q+Z1*1.2,p+Z1*1.2,c0-(p+q)/2,'#56618a',PIERRE);o=V(x+(3. if p[0]>x else -3.),y+4.75,z)
    for s in(-1,1):
        for i in range(11):p,q=[V(x+math.cos(t)*2.3,y+2.2+math.sin(t)*2.3,z+s*1.21) for t in(a[i],a[i+1])];e=lambda v:V(np.clip(x+(v[0]-x)*1.6,x-2.2,x+2.2),y+4.7,z+s*1.21);VB.quad(m,p,q,e(q),e(p),V(0,0,s),'#6c7490',PIERRE)
yM=sol1(XM,PM[1]+3);chatelet(T('pont_marche'),XM,PM[1]+3.2,yM);yE=sol1(xe,PE[1]+3);chatelet(T('pont_est'),xe,PE[1]+3.2,yE);chatelet(T('pont_marche'),XM,PM[1]-2*RL-2.4,9.);chatelet(T('pont_est'),xe,PE[1]-2*RL-2.4,9.)
coll.append(VB.triangles(co));co=[]
# ------------------------------------------------------------------ le sol des rues et des cours
tous=STRtree([b['p'].buffer(-.4) for b in maisons+voisines]);CS=['#454e6c','#4c5574','#414966']
teinte=lambda p:CS[int(abs(math.sin(math.floor(p[0]/9)*12.9+math.floor(p[1]/9)*78.2)*43758.5)%3)]
percees=unary_union([Polygon(octo(RT-.2,TOURS['B']))]+[Polygon(DED[k]['I']) for k in DED])
quartier=Polygon([(-170,VP.ravin(-170)+RL)]+[(x,float(VP.ravin(x))+RL) for x in np.linspace(-170,170,60)]+[(170,500),(-170,500)]).difference(canal).difference(percees)
cs=[]
for x0 in range(-168,168,56):
    for z0 in range(96,488,56):VZ.surface(T(f'sol_{(x0+168)//56}_{(z0-96)//56}'),quartier.intersection(box(x0,z0,x0+56,z0+56)),sol,3.5,None,PIERRE,tous,cs,teinte)
coll+=cs;m=T('rosaces')
for x,z,q in VP.PLACES:                                                             # au milieu des places, un cadran d'or et de pierre claire
    if FB.contains(Point(x,z)):
        y=sol1(x,z)+.012;n=0
        for r0,r1,c_,k in((q*.70,q*.74,'#8f93ac',PIERRE),(q*.42,q*.45,OR,NU),(q*.20,q*.32,'#6c7490',PIERRE)):FO.tour(m,H((x,y,z)),0,0,[(r1,0),(r0,.006)],c_,k,40)
        for k in range(12):a=k*PI/6;FO.plaque(m,(V(x,y+.01,z),V(math.cos(a),0,math.sin(a)),V(-math.sin(a),0,math.cos(a)),UP),q*.57,0,q*.10,.09,'#8f93ac' if k%3 else OR,PIERRE if k%3 else NU,.0)
# ------------------------------------------------------------------ d'un mur à l'autre : passages couverts, cordes à linge, guirlandes
def en_face(b,i,D):
    a=(b['P'][i]+b['ar'][0][i])/2;n=b['ar'][3][i];l=LineString([a+n*.3,a+n*D]);h=[(BA[k]['p'].intersection(l).distance(Point(*a)),k) for k in bat.query(l) if BA[k] is not b and BA[k]['p'].intersects(l)]
    return (a,n,*min(h)) if h else None
rg=np.random.default_rng(17);cotes=[(b,i) for b in maisons for i in range(len(b['P'])) if A.murs(b)[1][i] and b['ar'][2][i]>2.6 and A.murs(b)[0][i]<b['sol']];rg.shuffle(cotes);arcs=[];fils=0;gu=0
def porte_ici(b,i,a):return b.get('porte') and np.hypot(b['porte'][0][0][0]-a[0],b['porte'][0][0][2]-a[1])<1.2
for b,i in cotes:
    e=en_face(b,i,10.5)
    if e is None:continue
    a,n,D,k=e;o=BA[k];q=a+n*D;gy=max(sol1(*a),sol1(*q))
    if not o['fb']:continue
    t1,t2=b['sol']+b['H'],o['sol']+o['H'];yt=min(t1,t2);mil=(a+q)/2;espace=(24. if D<5.5 else 34.)
    if (2.2<D<5.2 or 6.8<D<10.3) and yt-gy>5.6 and all(d2(mil,x)>espace for x in arcs) and len(arcs)<24 and b['toit'] not in('dome','voute') and o['toit'] not in('dome','voute') and all(d2(mil,t)>9 for t in TOURS.values()):
        arcs.append(mil);u=V(n[0],0,n[1]);w=V(-n[1],0,n[0]);M=T('pres_'+str(b['ilot']));lo=T('mi_'+str(b['ilot']));h=2.5;W=1.25;c0=V(mil[0],yt-h/2,mil[1]);L=D/2+.35;mu,bo=VB.MURS[b['teinte']],VB.BORDS[b['teinte']%3]
        for mm in(M,lo):
            for s in(-1,1):f=lambda x,y:c0+u*x+w*s*W+UP*y;VB.quad(mm,f(-L,-h/2),f(L,-h/2),f(L,h/2),f(-L,h/2),w*s,mu,MAT);nf=2 if D<5.5 else 4;[VB.quad(mm,*[f(x0+x,-1.0+y)+w*s*.05 for x,y in((-.6,-.1),(.6,-.1),(.6,1.75),(-.6,1.75))],w*s,bo,FEN,[(-.6,-.1),(.6,-.1),(.6,1.75),(-.6,1.75)],(.9 if (j+len(arcs))%2 else 0.,.3*j+.1)) for j,x0 in enumerate(np.linspace(-L+1.2,L-1.2,nf))]
            VB.quad(mm,c0-u*L-w*W-UP*h/2,c0+u*L-w*W-UP*h/2,c0+u*L+w*W-UP*h/2,c0-u*L+w*W-UP*h/2,-UP,'#4a4468',MAT);VB.quad(mm,c0-u*L-w*W+UP*(h/2+.03),c0+u*L-w*W+UP*(h/2+.03),c0+u*L+w*W+UP*(h/2+.03),c0-u*L+w*W+UP*(h/2+.03),UP,VB.TOITS[b['g']%5],PIERRE)
        for s in(-1,1):p,q_=c0-u*L+w*s*W+UP*h/2,c0+u*L+w*s*W+UP*h/2;FO.bloc(M,(p+q_)/2+UP*.2,(u,UP,w),(L,.24,.10),bo,PIERRE,.03);FO.bloc(M,(p+q_)/2-UP*(h+.02),(u,UP,w),(L,.12,.14),bo,PIERRE,.03);VM.cube(co,(p+q_)/2+UP*.2,u,w,(L,.24,.1));[FO.tube(M,[c0+u*sg*(D/2)-UP*(h/2+1.1)+w*s*(W-.2),c0+u*sg*(D/2-.7)-UP*(h/2+.1)+w*s*(W-.2)],.11,'#6e4d3c',MAT,5) for sg in(-1,1)]
        VM.cube(co,c0+UP*.03,u,w,(L,h/2,W));C.bati([(c0+u*x*L+w*y*W)[[0,2]] for x,y in((-1,-1),(1,-1),(1,1),(-1,1))],yt,False)
    elif 2.4<D<7.5 and fils+gu<130 and yt-gy>3.4 and not porte_ici(b,i,a):
        y=min(gy+rg.uniform(3.6,5.6),yt-.3);p,q_=V(a[0],y,a[1]),V(q[0],y+rg.normal()*.3,q[1]);M=T('men_'+str(b['ilot']))
        if (fils*7+gu)%3:VM.linge(M,p,q_,rg);fils+=1
        else:z=VM.guirlande(M,p,q_,rg);gu+=1;C.lampe(*z,.45,8.)
print(len(arcs),'passages couverts,',fils,'cordes,',gu,'guirlandes')
# ------------------------------------------------------------------ le mobilier des rues et des toits
rg=np.random.default_rng(23);nr=0;libres=[TOURS[k] for k in TOURS]
for b in maisons:
    M=T('men_'+str(b['ilot']));ca_,ru=A.murs(b);Q,d,l,nn=b['ar']
    for i in range(len(l)):
        if not ru[i] or l[i]<2.2 or ca_[i]>b['sol'] or rg.random()<.30:continue
        for s in([.5] if l[i]<4 else [.25,.75]):
            q=b['P'][i]+d[i]*l[i]*s+nn[i]*.62;y=sol1(*q)
            if b.get('porte') and np.hypot(b['porte'][0][0][0]-q[0],b['porte'][0][0][2]-q[1])<1.75 or rg.random()<.25:continue
            large=not any(BA[k]['p'].intersects(Point(*(q+nn[i]*1.9)).buffer(.6)) for k in bat.query(Point(*(q+nn[i]*1.9)).buffer(.6)));f=VM.RUE[int(rg.integers(9))] if large else [VM.jarres,VM.caisses,VM.banc,VM.paniers][int(rg.integers(4))]
            if f in(VM.table,VM.charrette,VM.etal,VM.arbre):q=q+nn[i]*.35
            f(M,co,V(q[0],y,q[1]),math.atan2(nn[i][0],nn[i][1]),rg);nr+=1
    if b.get('dessus') is not None and not b['tour']:
        I=Polygon(b['dessus']).buffer(-.95);I=I if b.get('etage') is None else Polygon(b['etage'][0]).buffer(-.7);yt=b['sol']+b['H'] if b.get('etage') is None else b['etage'][1];e=b.get('esc');mis=[]
        if I.is_empty or b['toit'] in('dome','voute'):continue
        x0,z0,x1,z1=I.bounds
        for _ in range(12):
            p=(rg.uniform(x0,x1),rg.uniform(z0,z1))
            if len(mis)>=(1 if I.area<14 else 2 if I.area<34 else 3) or not I.contains(Point(*p)) or any(d2(p,o)<2.6 for o in mis) or e and d2(p,e[0])<3.4:continue
            mis.append(p);VM.TOIT[int(rg.integers(6))](M,co,V(p[0],yt,p[1]),rg.uniform(0,6.28),rg);nr+=1
for x,z,f in((-46.,300.,VM.puits),(52.,286.,VM.puits),(-60.,206.,VM.statue),(0.,352.,VM.statue)):f(de_pres((x,0,z)),co,V(x,sol1(x,z),z),PI,rg)
print(nr,'meubles');coll.append(VB.triangles(co))
exec(open('outils/faubourgs_jeu.py').read())
