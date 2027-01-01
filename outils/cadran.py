"""La place du Cadran et la ville haute de l'ouest : la grande avenue depuis le pont rejoué, la barricade, la place et son cadran de pierre, la rue des Archives, la terrasse du marché.
Usage : G=<godot> bash outils/ville.sh cadran  (après faubourgs)"""
import sys,time,math,json,numpy as np;t0=time.time();sys.path.insert(0,'outils')
from ville_rue import *
import ville_rue as VR,ville_scene as VS,blocs as BL,habillage as ha,recoins as RC
ZONE='cadran';P_=lambda p:tuple(round(float(v),3) for v in p);vers=lambda p,q:math.atan2(-(q[0]-p[0]),-(q[2]-p[2]))
ZN=float(VP.ravin(0.))-VP.RL;ANNEAU=[(-26,168),(-15,129),(-30,110),(-13,81),(-30,49),(-26,25),(-46,17),(-61,43),(-98,40),(-122,37),(-156,47),(-169,20),(-187,-9),(-199,-42),(-168,-72),(-143,-59),(-114,-53),(-83,-42),(-45,-50),(-17,-51),(15,-48),(40,-45),(54,-32),(60,-12),(43,16),(35,43),(16,76),(28,103),(19,131),(30,168)]
S=Quartier(ZONE,ANNEAU,lambda b:False,(-216,-84,84,176),14.,26.,lambda b:b['ilot']==381 and b['c'][1]<44 and not b['fb']);T,A,C,co=S.T,S.A,S.C,S.co
C.ech=(0.,64.,-4.,84.);CAD=(0.,-34.);DI=(0.,9.);RD=23.;yD=sol1(*DI);ARC=(-168.,-40.);yA=sol1(*ARC);print('sols',yD,yA,sol1(0,60),sol1(0,120))
OUVERTES=[('horloger',-38,20,2,0),('ecole',12,70,1,0),('bureau',-120,-28,2,0),('musicien',-60,-28,2,0)];DED={}
for genre,x,z,et,es in OUVERTES:
    L=sorted([b for b in S.maisons if 'ouverte' not in b and VD.ouvrable(b,bool(es)) and A.porte_de(b)>=0 and b['p'].area<230 and abs(sol1(*((b['P'][A.porte_de(b)]+b['ar'][0][A.porte_de(b)])/2+b['ar'][3][A.porte_de(b)]*.9))-b['sol'])<.32 and S.aire.contains(Point(*((b['P'][A.porte_de(b)]+b['ar'][0][A.porte_de(b)])/2+b['ar'][3][A.porte_de(b)]*1.5)))],key=lambda b:d2(b['c'],(x,z)))
    for b in L[:10]:
        b['iporte']=A.porte_de(b)
        try:VD.preparer(b,et,bool(es));DED[genre]=b;break
        except Exception:b.pop('ouverte',None)
print({k:P_(b['c']) for k,b in DED.items()})
S.batir();TER=(-130.9,-111.3,5.,20.5);interdit=lambda p:d2(p,(0,-4))<42 or d2(p,ARC)<28 or abs(p[0])<9 and p[1]>46 or TER[0]-4<p[0]<TER[1]+4 and TER[2]-6<p[1]<TER[3]+4
S.passages(13,7,70,interdit=interdit)
def rond_solide(c,r,y,h,n=40):co.extend([[V(c[0]+r*math.cos(a),y-1,c[1]+r*math.sin(a)),V(c[0]+r*math.cos(e),y-1,c[1]+r*math.sin(e)),V(c[0]+r*math.cos(e),y+h,c[1]+r*math.sin(e)),V(c[0]+r*math.cos(a),y+h,c[1]+r*math.sin(a))] for a,e in((k*2*PI/n,(k+1)*2*PI/n) for k in range(n))]);C.bati(VO.rond(r,24,c),y+h)
# ------------------------------------------------------------------ la tour du Cadran, et son pied
yT=sol1(0,-8);VO.cadran(T('monument_cadran'),0.,-8.,yT);rond_solide(CAD,12.6,yT,40.);[rond_solide((CAD[0]+s*15.5,CAD[1]+1),4.3,yT,30.,16) for s in(-1,1)]
m=T('pied_tour')
for k in range(18):                                                                                    # le pied de la tour : des arcs, des cadrans morts, et des bancs
    a=(k+.5)*PI/9;d=V(math.cos(a),0,math.sin(a))
    if d[2]<-.2:continue
    R=(V(CAD[0],yT,CAD[1])+d*12.45,np.cross(UP,d),UP,d);FO.pave(m,R,0,0.9,2.1,.9,.35,'#4c5878',PIERRE,.06);FO.anneau(m,R,0,4.2,1.05,1.3,.28,'#9a9cb0',PIERRE,22);FO.disque(m,R,0,4.2,1.05,'#22305a',MAT,22,.10);[FO.plaque(m,FO.dep(R,math.cos(t)*.82,4.2+math.sin(t)*.82,.12,t),0,0,.10,.03,OR,NU,.0) for t in np.arange(12)*PI/6];[FO.plaque(m,FO.dep(R,0,4.2,.14,t),l/2,0,l/2,.03,'#c9d2e0',MAT,.0) for t,l in((2.05,.45),(1.02,.72))]
R=(V(0,yT,CAD[1]+12.35),X1,UP,Z1);FO.pave(m,R,0,2.6,2.6,2.8,.7,'#5b6888',PIERRE,.08);VO.anneau(m,V(0,yT+2.3,CAD[1]+13.1),2.2,.26,'#9a9cb0',PIERRE,24,Z1);FO.disque(m,(V(0,yT+2.3,CAD[1]+13.06),X1,UP,Z1),0,0,2.1,'#2e3a5c',MAT,24,.02);VM.cube(co,V(0,yT+2.6,CAD[1]+12.6),X1,Z1,(2.6,2.8,.5))
C.lampe(0,yT+4.,-16.,1.2,16.,True)
# ------------------------------------------------------------------ la place : un cadran de pierre, couché, grand comme un jardin
m=T('grand_cadran');cD=V(DI[0],yD,DI[1]);pD=lambda r,a,y=0.:cD+V(r*math.cos(a),y,r*math.sin(a))
for r0,r1,c,k,y in((RD-.1,RD+.5,'#9a9cb0',PIERRE,.05),(RD-1.5,RD-1.3,OR,NU,.02),(15.6,15.8,OR,NU,.02),(8.2,8.35,OR,NU,.02),(2.2,2.9,'#9a9cb0',PIERRE,.05)):FO.tour(m,H(cD+UP*y),0,0,[(r1,0),(r0,.008)],c,k,72)
for k in range(60):a=k*PI/30;FO.plaque(m,(pD(RD-.75,a,.03),V(math.cos(a),0,math.sin(a)),V(-math.sin(a),0,math.cos(a)),UP),0,0,.42 if k%5 else .6,.05 if k%5 else .14,OR if k%5==0 else '#8f93ac',NU if k%5==0 else PIERRE,.0)
for k in range(24):                                                                                    # un soleil à vingt-quatre pointes, en pierre claire et en pierre bleue, sous les aiguilles
    a=k*PI/12;L_=14.9 if k%2==0 else 12.4;e=PI/24;VB.quad(m,pD(8.6,a-e*.92,.022),pD(8.6,a,.022),pD(L_,a,.022),pD(8.6,a-e*.92,.022),UP,'#b9b4c4',PIERRE);VB.quad(m,pD(8.6,a,.022),pD(8.6,a+e*.92,.022),pD(8.6,a+e*.92,.022),pD(L_,a,.022),UP,'#56688f',PIERRE)
for k in range(12):                                                                                    # entre les heures, les lunes
    a=-PI/2+(k+.5)*PI/6;c=pD(17.6,a,.02);FO.disque(m,(c,X1,-Z1,UP),0,0,.85,'#2b3a66',MAT,20,.0);ph=(k-5.5)/5.5;th=np.linspace(-PI/2,PI/2,9);sgn=1 if ph<0 else -1;ou=[c+V(sgn*math.cos(t)*.72,.006,math.sin(t)*.72) for t in th];io=[c+V(sgn*math.cos(t)*.72*(1-2*(1-abs(ph))),.006,math.sin(t)*.72) for t in th];[VB.quad(m,ou[i],ou[i+1],io[i+1],io[i],UP,OR,NU) for i in range(8)]
gm=np.random.default_rng(12)
for k,(kind,a) in enumerate([(f,a_) for a_,f in((20,'banc'),(33,'arbre'),(47,'banc'),(61,'statue'),(119,'statue'),(133,'banc'),(147,'arbre'),(160,'banc'),(206,'arbre'),(-26,'arbre'),(196,'banc'),(-14,'banc'))]):    # autour : des bancs, des arbres en pot, deux horlogers de pierre
    a=a*PI/180;p=pD(27.2 if kind=='banc' else 27.8,a);p[1]=sol1(p[0],p[2]);getattr(VM,kind)(S.de_pres(p,70) if kind!='statue' else m,co,p,math.atan2(-math.cos(a),-math.sin(a)),gm)
BORNES=[]                                                                                              # les douze heures : des bornes où monter. Trop hautes pour un seul saut, sauf trois
HB=[4.6,3.4,5.0,4.6,5.2,4.6,3.4,4.6,5.2,4.6,3.4,5.0]
for k in range(12):
    a=-PI/2+k*PI/6;h=HB[k];p=pD(19.,a);d=V(math.cos(a),0,math.sin(a));t=V(-d[2],0,d[0]);FO.bloc(m,p+UP*.25,(t,UP,d),(1.55,.28,1.35),'#4c5878',PIERRE,.06);FO.bloc(m,p+UP*h/2,(t,UP,d),(1.2,h/2,1.0),'#6b7596',PIERRE,.10);FO.bloc(m,p+UP*(h-.14),(t,UP,d),(1.42,.16,1.22),'#9a9cb0',PIERRE,.05);VM.cube(co,p+UP*h/2,t,d,(1.35,h/2,1.15));C.bati([(p+t*x*1.3+d*y*1.1)[[0,2]] for x,y in((-1,-1),(1,-1),(1,1),(-1,1))],yD+h,False);BORNES.append(P_(p+UP*h))
    for s in(-1,1):                                                                                    # l'heure, en traits d'or, sur les deux faces
        R=(p+d*s*1.0+UP*(h*.55),t*s,UP,d*s);n=(k or 12);n1=n if n<=6 else n-6;[FO.pave(m,R,(j-(n1-1)/2)*.26,-.2,.07,.55,.04,OR,NU,.01) for j in range(n1)];n>6 and FO.pave(m,R,0,.62,.62,.07,.04,OR,NU,.01)
    for r_ in(.9,):FO.tour(m,H(p+UP*(h+.02)),0,0,[(.8,0),(.66,.02)],OR,NU,20)
FO.tour(m,H(cD),0,0,[(1.9,0),(1.9,.22),(1.4,.34),(1.15,.8),(1.3,.95),(.9,1.1),(0,1.15)],'#9a9cb0',PIERRE,24);VM.cube(co,cD+UP*.5,X1,Z1,(1.0,.55,1.0));FO.tour(m,H(cD+UP*1.1),0,0,[(.5,0),(.55,.15),(.2,.3),(0,.32)],OR,NU,16);C.lampe(DI[0],yD+2.4,DI[1],1.1,15.,True)
for n,l,w in(('grande',20.6,.62),('petite',13.6,.85)):                                                   # les deux aiguilles, couchées sur la place
    m=T('piece_aig_'+n);p0=V(0,0,0);pts=[(-2.6,-w*.5),(-2.9,0),(-2.6,w*.5),(1.2,w*.7),(l*.72,w*1.15),(l*.80,w*1.5),(l,0),(l*.80,-w*1.5),(l*.72,-w*1.15),(1.2,-w*.7)]
    FO.plat(m,(p0+UP*.95,X1,-Z1,UP),pts,'#a8843f',NU,.0);FO.plat(m,(p0+UP*.45,X1,Z1,-UP),[(x,-y) for x,y in pts],'#6a5530',NU,.0)
    for i in range(len(pts)):a,b=pts[i],pts[(i+1)%len(pts)];q=[V(a[0],.45,-a[1]),V(b[0],.45,-b[1]),V(b[0],.95,-b[1]),V(a[0],.95,-a[1])];nn=np.cross(q[1]-q[0],UP);nn=nn if np.dot(nn,(q[0]+q[1])/2-V(l*.4,.7,0))>0 else -nn;VB.quad(m,*q,nn,'#8a6c34',NU)
    FO.tube(m,[p0+V(1.5,1.0,0),p0+V(l*.74,1.0,0)],.09,'#e0b868',NU,5);FO.tour(m,H(p0+UP*.95),0,0,[(1.1,0),(1.0,.14),(.5,.2),(0,.22)],'#e0b868',NU,16)
# ------------------------------------------------------------------ la terrasse du marché, vue d'ici : sa porte donne sur la rue des Archives
m=T('terrasse_marche');YT=float(VP.hauteur(-121.,13.))+.35;u0,u1,v0,v1=TER;YT=sol1(-125.9,v0-1.6);PF=V(-125.9,YT,v0);print('terrasse',YT,sol1(-125.9,v0-2))
for a,b in(((u0,v0),(PF[0]-2.2,v0)),((PF[0]+2.2,v0),(u1,v0)),((u1,v0),(u1,v1)),((u1,v1),(u0,v1)),((u0,v1),(u0,v0))):
    p,q=V(a[0],YT-3.,a[1]),V(b[0],YT-3.,b[1]);l=np.linalg.norm(q-p);d=(q-p)/l;n=np.cross(d,UP)*(-1 if True else 1);FO.bloc(m,(p+q)/2+UP*2.6,(d,UP,n),(l/2,2.6,.35),'#5b6888',PIERRE,.04);FO.bloc(m,(p+q)/2+UP*5.3,(d,UP,n),(l/2+.1,.14,.5),'#9a9cb0',PIERRE,.04);VM.cube(co,(p+q)/2+UP*3.4,d,n,(l/2,3.4,.35))
for s in(-1,1):FO.bloc(m,PF+X1*s*2.9+UP*2.4,(X1,UP,Z1),(.7,2.9,.8),'#6c7490',PIERRE,.08);VM.cube(co,PF+X1*s*2.9+UP*2.4,X1,Z1,(.7,3.2,.8))
FO.bloc(m,PF+UP*5.2,(X1,UP,Z1),(3.4,.5,.8),'#6c7490',PIERRE,.08);VM.cube(co,PF+UP*5.2,X1,Z1,(3.4,.5,.8));VO.anneau(m,PF+UP*2.2-Z1*.75,2.36,.22,'#9a9cb0',PIERRE,24,-Z1);VM.cube(co,PF+UP*2.5+Z1*1.9,X1,Z1,(2.6,2.6,.2));C.bati([(u0,v0),(u1,v0),(u1,v1),(u0,v1)],YT+2.4)
# ------------------------------------------------------------------ les Archives, dehors
VO.archives(T('monument_archives'),ARC[0],ARC[1],yA);import shapely
Pa=VB.ferme(shapely.box(ARC[0]-22,ARC[1]-15.4,ARC[0]+22,ARC[1]+15.4).buffer(1.6,quad_segs=2));[co.append([V(a[0],yA-2,a[1]),V(b[0],yA-2,b[1]),V(b[0],yA+14,b[1]),V(a[0],yA+14,a[1])]) for a,b in zip(Pa,np.roll(Pa,-1,0))];C.bati(Pa,yA+12)
fA=(ARC[0],ARC[1]+16.9);VO.porche(T('monument_archives'),fA[0],fA[1],yA,2.9,2.1,3.4,(0,1),False);VO.porche_solide(co,fA[0],fA[1],yA,2.9,2.1,3.4,(0,1));C.lampe(fA[0],yA+3,fA[1]+5,1.2,12.,True)
# ------------------------------------------------------------------ le bout du pont, le quai
m=T('quai');r=[(x,float(VP.ravin(x))-VP.RL+.35) for x in np.linspace(-34,40,24)]
for a,b in zip(r[:-1],r[1:]):
    if min(abs(a[0]),abs(b[0]))<5.6 or a[0]*b[0]<0:continue
    S.garde(m,V(a[0],sol1(a[0],a[1]-1.),a[1]),V(b[0],sol1(b[0],b[1]-1.),b[1]))
for s in(-1,1):FO.bloc(m,V(s*5.4,9+2.2,ZN-1.),(X1,UP,Z1),(.9,2.4,.9),'#5b6888',PIERRE,.08);VM.cube(co,V(s*5.4,11.2,ZN-1.),X1,Z1,(.9,2.4,.9));VZ.lanterne(m,None,V(s*5.4,14.4,ZN-1.),None,1.3);C.lampe(s*5.4,14.4,ZN-1.,1.2,13.,True);S.garde(m,V(s*4.4,9.,ZN+.6),V(s*4.4,9.,ZN-1.))
mq=T('present_quai');cq=[];VM.cube(cq,V(0,11.5,ZN+.9),X1,Z1,(4.6,3.,.2));Q=VB.triangles(cq);T('present_quai_solide').add(Q,UP,'#ffffff',0,np.arange(len(Q)).reshape(-1,3),None,None,False)       # aujourd'hui : une corde, et le vide
for x in(-4.,-1.4,1.3,4.):FO.tour(mq,H(V(x,8.9,ZN+.5)),0,0,[(.16,0),(.16,.1),(.06,.16),(.05,1.05),(.09,1.1),(0,1.16)],'#5b6470',NU,8)
for a,b in((-4.,-1.4),(-1.4,1.3),(1.3,4.)):FO.tube(mq,[V(a+(b-a)*t,9.9-.34*math.sin(PI*t),ZN+.5) for t in np.linspace(0,1,8)],.045,'#a8322e',MAT,5)
# ------------------------------------------------------------------ la barricade de la Main Noire, en travers de l'avenue
ZB=52.;m=T('barricade');lb=LineString([(-22,ZB),(22,ZB)]).difference(S.bloc);seg=min(getattr(lb,'geoms',[lb]),key=lambda g:g.distance(Point(0,ZB)));xa,xb=seg.coords[0][0]-.4,seg.coords[-1][0]+.4;yb=sol1(0,ZB);HBA=5.0;print('barricade :',round(xa,1),round(xb,1),'sol',round(yb,1));g=np.random.default_rng(77);BUT=['#2c3550','#c9bda0','#a8522c','#3a4560','#7a5a42']
VM.cube(co,V((xa+xb)/2,yb+HBA/2-.5,ZB),X1,Z1,((xb-xa)/2,HBA/2+.5,.9))
for k in range(150):
    x=g.uniform(xa+.3,xb-.3);y=g.uniform(.2,HBA-.3);s=g.choice([-1,1]);e=g.uniform(.35,1.0);c=V(x,yb+y,ZB+s*g.uniform(.5,1.15));t=g.random()
    if t<.42:FO.bloc(m,c,(FO.unit(X1+UP*g.normal()*.25),FO.unit(UP+X1*g.normal()*.2),Z1),(e*1.2,e*.45,.07),BUT[k%5],MAT,.02)
    elif t<.70:FO.bloc(m,c,(FO.unit(X1+Z1*g.normal()*.4),UP,FO.unit(Z1-X1*g.normal()*.4)),(e*.6,e*.5,e*.5),BUT[(k*3)%5],MAT,.04)
    elif t<.88:FO.tube(m,[c-X1*e*1.4+UP*g.normal()*.6,c+X1*e*1.4+UP*g.normal()*.6],.06,'#5b6470',NU,6)
    else:FO.tour(m,(c,X1,UP,Z1*s),0,0,[(.5*e,-.1),(.55*e,.0),(.5*e,.1),(.2*e,.05),(0,.08)],'#2c3038',MAT,14)
for k in range(9):x=xa+.8+k*(xb-xa-1.6)/8;FO.tube(m,[V(x,yb+HBA-.6,ZB+.2),V(x+g.normal()*.3,yb+HBA+.75,ZB+1.1)],[.08,.02],'#5b6470',NU,5)
for s in(-1,1):FO.main_noire(m,(V(0,yb+2.9,ZB+s*1.32),X1*s,UP,Z1*s),0,0,1.25,'#14141c')
m2=T('barricade');P=[V(-1.7,yb+4.3,ZB+1.28),V(1.7,yb+4.3,ZB+1.28),V(1.6,yb+1.6,ZB+1.28),V(.4,yb+1.4,ZB+1.28),V(-1.5,yb+1.7,ZB+1.28)];m2.add(P,Z1,'#a8522c',MAT,[(0,1,2),(0,2,3),(0,3,4)],None,None,False);S.C.bati([(xa,ZB-.9),(xb,ZB-.9),(xb,ZB+.9),(xa,ZB+.9)],yb+HBA,True)
for x,z,l in((xa+1.5,ZB+9,.3),(xb-1.6,ZB+14,2.6),(xa+1.4,ZB-10,.2)):                                       # leurs feux, leurs caisses
    y=sol1(x,z);VM.caisses(m,co,V(x,y,z),l,g);q=V(x+(1.9 if x<0 else -1.9),sol1(x,z),z+1.);[FO.tube(m,[q+VM.axes(a)[0]*.45,q+UP*1.9],.03,'#5b6470',NU,5) for a in(0,2.1,4.2)];FO.bloc(m,q+UP*2.0,(X1,UP,Z1),(.26,.18,.14),'#2c3550',MAT,.02);FO.disque(m,(q+UP*2.0+Z1*.14,X1,UP,Z1),0,0,.13,'#fff0c8',LUEUR,12,.02);C.lampe(q[0],q[1]+2.1,q[2]+1.,1.0,10.,True)
# ------------------------------------------------------------------ les murs, les portes, le sol
PJ=(53.5,.5);PG=(46.,-39.);BAR=S.fermer(5.4,[(PJ[0],PJ[1],13.),(PG[0],PG[1],13.)]);oJ=[b for b in BAR if d2(b[0],PJ)<13];oG=[b for b in BAR if d2(b[0],PG)<13];print('portes :',[(P_(b[0]),round(b[3],1)) for b in oJ],[(P_(b[0]),round(b[3],1)) for b in oG])
ruelles=S.aire.buffer(12.,join_style=2);qn=Polygon([(x,float(VP.ravin(x))-VP.RL) for x in np.linspace(-240,140,90)]+[(140,-120),(-240,-120)]);region=ruelles.intersection(qn).difference(shapely.box(u0,v0,u1,v1));S.paver(region,percees=unary_union([Polygon(b['I']) for b in DED.values()]) if DED else None)
OB=[(DI[0],DI[1],21.5),(0,-34,15.),(-15.5,-33,6.),(15.5,-33,6.),((u0+u1)/2,(v0+v1)/2,11.),(ARC[0]-5.5,fA[1]+1,4.2),(ARC[0]+5.5,fA[1]+1,4.2)];R1=S.route([(0,ZN-5),(0,40)],obst=OB);R2=S.route([(-22,-8),(ARC[0],ARC[1]+24.)],obst=OB);S.libre=[((0,z),8.) for z in(28,36,44)]+[(tuple(p),2.6) for r_ in(R1,R2) for p in r_[::2]]+[((0,z),6.) for z in range(40,66,4)];[S.ligne(r_) for r_ in(R1,R2)];print('routes',[round(LineString(r_).length) for r_ in(R1,R2)]);S.rosace(-70.,20.,12.)
# ------------------------------------------------------------------ l'esplanade des lecteurs : on sortait des Archives avec son livre, et on ne rentrait plus
KI=(-87.,9.);yK=sol1(*KI);m=T('kiosque');gk=np.random.default_rng(23);ch=LineString(R2);ok=lambda x,z,e=1.6:S.bloc.distance(Point(x,z))>e+1. and ch.distance(Point(x,z))>e+1.3 and not(TER[0]-e-1<x<TER[1]+e+1 and TER[2]-e-4<z<TER[3]+e+1)
pK=lambda r,a,y=0.:V(KI[0]+r*math.cos(a),yK+y,KI[1]+r*math.sin(a))
FO.tour(m,H(V(KI[0],yK,KI[1])),0,0,[(5.6,0),(5.6,.18),(5.1,.2),(5.1,.38),(4.7,.4),(0,.41)],'#8b8ea2',PIERRE,32);co.append(('m',VO.rond(5.0,20,KI),yK,.40,((1,0),(1,.99),(0,1))));FO.tour(m,H(V(KI[0],yK+.42,KI[1])),0,0,[(3.6,0),(3.45,.006)],OR,NU,32)
for k in range(8):
    a=k*PI/4+PI/8;p=pK(4.5,a,.4);FO.tour(m,H(p),0,0,[(.26,0),(.26,.14),(.15,.3),(.12,2.9),(.24,3.2),(.26,3.4)],'#9a9cb0',PIERRE,10);VM.cube(co,p+UP*1.7,X1,Z1,(.15,1.7,.15))
    if k not in(1,5):a2=a+PI/4;q=pK(4.5,a2,.4);FO.tube(m,[p+UP*.95,q+UP*.95],.05,OR,NU,5,False);[FO.tube(m,[p+(q-p)*t,p+(q-p)*t+UP*.93],.03,'#9a9cb0',PIERRE,4) for t in(.25,.5,.75)];co.append([p,q,q+UP*1.,p+UP*1.])
    VZ.lanterne(m,None,pK(4.5,a+PI/8,3.3),None,.8)
VO.coupole(m,KI,yK+3.8,5.1,2.6,'#2c5f6a',24,8);FO.tour(m,H(V(KI[0],yK+3.7,KI[1])),0,0,[(0,0),(5.0,.0),(5.3,.05),(5.3,.25),(5.0,.3)],'#9a9cb0',PIERRE,24);C.lampe(KI[0],yK+3.3,KI[1],1.5,14.,True)
pL=V(KI[0],yK+.4,KI[1]);FO.tour(m,H(pL),0,0,[(.5,0),(.5,.12),(.2,.25),(.16,.8),(.34,1.)],'#7c4c34',MAT,12);VM.cube(co,pL+UP*.5,X1,Z1,(.35,.5,.35))                                # un pupitre, et un livre grand ouvert
for s_ in(-1,1):q=pL+UP*1.06;VB.quad(m,q-Z1*.62,q+Z1*.62,q+X1*s_*.8+Z1*.62+UP*.22,q+X1*s_*.8-Z1*.62+UP*.22,UP,'#efe6d2',MAT);[VB.quad(m,q+X1*s_*(.14+0)+Z1*(-.46+.15*j)+UP*.055,q+X1*s_*.14+Z1*(-.42+.15*j)+UP*.055,q+X1*s_*(.66-.1*(j%3))+Z1*(-.42+.15*j)+UP*(.20-.03*(j%3)),q+X1*s_*(.66-.1*(j%3))+Z1*(-.46+.15*j)+UP*(.20-.03*(j%3)),UP,'#8a6a5a',MAT) for j in range(6)]
MATS=[]
for k in range(12):                                                                                    # des mâts et des guirlandes, du kiosque jusqu'aux bords de l'esplanade
    a=k*PI/6+.2;r=15.5 if k%2 else 11.;x,z=KI[0]+r*math.cos(a),KI[1]+r*math.sin(a)*.85
    if not ok(x,z,.4):MATS.append(None);continue
    p=V(x,sol1(x,z),z);FO.tour(m,H(p),0,0,[(.22,0),(.22,.2),(.07,.4),(.05,4.4),(.12,4.5),(0,4.7)],'#4c5878',PIERRE,8);VM.cube(co,p+UP*2.2,X1,Z1,(.09,2.2,.09));MATS.append(p+UP*4.4)
for k,p in enumerate(MATS):
    if p is None:continue
    VM.guirlande(m,pK(4.9,math.atan2(p[2]-KI[1],p[0]-KI[0]),3.9),p,gk);q=MATS[(k+1)%12];q is not None and VM.guirlande(m,p,q,gk);C.lampe(p[0],p[1]-.8,p[2],.55,9.,True)
POSES=[(KI[0],KI[1],6.6)]+[(p[0],p[2],.6) for p in MATS if p is not None];nE=0
for essai in range(900):
    x,z=gk.uniform(-142,-50),gk.uniform(-26,40)
    if not ok(x,z,1.) or d2((x,z),DI)<34 or any(math.hypot(x-a,z-b)<c+1.9 for a,b,c in POSES):continue
    p=V(x,sol1(x,z),z);f=[VM.arbre,VM.potager,VM.banc,VM.arbre,VM.table,VM.potager,VM.etal,VM.charrette,VM.arbre,VM.banc][nE%10];l=math.atan2(KI[0]-x,KI[1]-z)+(0 if f in(VM.banc,VM.table,VM.etal) else gk.uniform(0,3));f(S.de_pres(p,72),co,p,l,gk);POSES.append((x,z,1.1));nE+=1
    if nE%5==0:S.lanternes.append((V(x+1.7,sol1(x+1.7,z)+3.5,z),None,sol1(x+1.7,z),None))
    if nE>=64:break
print('esplanade :',nE,'meubles,',sum(p is not None for p in MATS),'mâts')
for sx,sz in((-108.,-2.),(-64.,-1.)):ok(sx,sz,1.2) and VM.statue(m,co,V(sx,sol1(sx,sz),sz),math.atan2(KI[0]-sx,KI[1]-sz),gk)
exec(open('outils/cadran_jeu.py').read())
