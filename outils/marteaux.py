"""Les Halles des marteaux, deuxième zone des Forges du soir. Une nef où cinq marteaux oumés battent seuls depuis mille ans, un laminoir au-dessus de la braise, et le bassin de trempe.
Usage : python3 outils/marteaux.py  puis  godot --headless -s outils/vers_godot.gd -- /tmp/marteaux.json /tmp/marteaux.bin scenes/region/marteaux/
Le repère est celui de la Descente : on entre par l'est, derrière la porte ronde. Outils communs : forges_base.py, forges_formes.py, forges_cuire.py."""
import sys,os,math,json,time,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
from scipy.ndimage import map_coordinates,gaussian_filter
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
import fast_simplification as fs
import formes as FO
from formes import MAT,PEINT,NU,VITRE,PIERRE,LUEUR
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
t0=time.time();PI=math.pi;V=lambda *a:np.array(a,float);UP,X1,Z1=V(0,1,0),V(1,0,0),V(0,0,1);OR='#d99a3c'
PAS=.7;LO=np.array([-178.,-42.,-56.]);HI=np.array([-42.,16.,44.]);LAVE=-28.
exec(open('outils/forges_base.py').read())
ZC=8.4;SOL=-21.4;GAL=-9.;LAM=-13.;CT=V(-149.,0.,ZC)
# ------------------------------------------------------------------ la roche
def couloir_(P,l,h,arr=.16):
    """un passage voûté ; le sol reste plat en travers"""
    for p in trace_(P,1.1):sl=coin(p,(l+.8,h+1.,l+.8));r_=np.hypot(X[sl]-p[0],Z[sl]-p[2]);D[sl]=np.minimum(D[sl],-np.minimum(l-r_,np.minimum(Y[sl]-p[1],h-arr*r_**2-(Y[sl]-p[1]))))
boite((-90,-9.6,ZC),(34.,13.6,14.5),1.5,8.)
for s in(-1,1):boite((-90,-25.5,ZC+s*9.3),(33.5,6.,3.6),.8,8.)                     # les deux rigoles de braise
bati_((-90,-27.4,ZC),(35.5,6.,5.75),.25,12.)
boite((-90,-9.6,-34),(30.,11.,13.),1.5,7.)                                            # le laminoir
r_=np.hypot(X-CT[0],Z-CT[2]);h_=5.+4.*np.sqrt(np.clip(1-(r_/18.5)**2,0,1));D=smin(D,-np.minimum(18.-r_,np.minimum(Y+30.,h_-Y)),1.2).astype('f4')       # la trempe, ronde
D+=(N1*1.6+N2*1.3).astype('f4')*np.clip(1.2-np.abs(D)/6.,0,1)*np.where((np.abs(Z-ZC)<6.6)&(Y<-17)&(X>-136),0.,1.)        # la chaussée, elle, reste plate
bati_((-90,-27.4,ZC),(35.5,6.,5.75),.2,14.)
# la margelle de la trempe, d'est en sud-ouest
a_=np.degrees(np.arctan2(Z-CT[2],X-CT[0]));mar=np.minimum(np.minimum(r_-13.2,20.-r_),np.minimum(SOL-Y,Y-SOL+9.));D=np.maximum(D,np.where((a_>-62)&(a_<138),mar,-9.)).astype('f4')
mar=np.minimum(np.minimum(r_-13.4,20.-r_),np.minimum(-13.5-Y,Y+17.5));D=np.maximum(D,np.where(np.abs(a_)>157,mar,-9.)).astype('f4')             # le balcon de l'ouest
couloir_([(-44,SOL,ZC),(-52,SOL,ZC),(-60,SOL,ZC)],2.5,5.2);couloir_([(-121,SOL,ZC),(-127,SOL,ZC),(-134,SOL,ZC)],2.6,5.4)
couloir_([(-66,GAL,-3.5),(-66,GAL,-8),(-66,-10.6,-14),(-66,LAM,-20),(-66,LAM,-24)],2.1,4.6);couloir_([(-110,GAL,-3.5),(-110,GAL,-8),(-110.5,-10.6,-14),(-113,LAM,-20),(-115,LAM,-25)],2.1,4.6)
plateau(V(-65.5,LAM,-24.5),4.4,4.,6.5);plateau(V(-116.,LAM,-34.),5.6,4.,7.5);plateau(V(-115.,LAM,-27.),3.6,4.,6.);REFU=[V(-107.4,LAM,-29.0),V(-74.4,LAM,-36.8)]
for r0 in REFU:roc((r0[0],-18.,r0[2]),(2.6,5.,2.6),.4,0,0,5.);plateau(r0,2.7,2.,7.)
couloir_([(-99,GAL,20),(-99,GAL,25),(-99,GAL,29)],1.8,4.);creuse((-99,-6.,31.5),(5.6,3.6,4.6),.6,5.);plateau(V(-99,GAL,31.3),4.5,3.,6.2)                                            # chez le contremaître
creuse((-53.5,-.6,ZC),(4.6,2.7,3.8),.5,5.);plateau(V(-53.8,-3.,ZC),3.5,2.5,4.6);couloir_([(-165,-13.5,ZC),(-171,-13.5,ZC),(-177,-13.5,ZC)],2.6,5.2)
D=gaussian_filter(D,.5);print('volume',round(time.time()-t0,1));vv,ff,nr=rocher(70000)
exec(open('outils/forges_formes.py').read());exec(open('outils/forges_cuire.py').read())
OL,OP,OU,OUS,PI_,PIS,CHN,ME=tas('orgues_loin'),tas('orgues_pres',True),tas('oume'),tas('oume_sol',True),tas('pirate'),tas('pirate_sol',True),tas('chaines'),tas('menu',False,40.);g=np.random.default_rng(41)
# ------------------------------------------------------------------ la nef
MX=[-66.,-77.,-88.,-99.,-110.]
# la chaussée : de grandes dalles, et une enclume sous chaque marteau
for i in range(24):
    x=-57.4-i*2.8
    for j in range(4):
        z=ZC-4.2+j*2.8
        if any(abs(x-m)<3.6 and abs(z-ZC)<3.4 for m in MX):continue
        bl(OUS,(x+.3*(j%2),SOL-.1+g.uniform(-.03,.04),z),(1.37,.16,1.37),FO.ton([PO2,PO][int(g.integers(2))],g.uniform(.82,1.1)),PIERRE,ch=.05)
for m in MX:
    bl(OUS,(m,SOL-.12,ZC),(3.5,.2,3.5),FER,NU,ch=.08);bl(OU,(m,SOL+.085,ZC),(3.,.02,3.),'#4b4a50',NU,ch=.01);FO.anneau(OU,RY(V(m,SOL+.10,ZC)),0,0,2.2,2.45,.03,OR,NU,24)
    # deux montants de pierre tiennent le marteau, jusqu'à la voûte
    for s in(-1,1):
        z=ZC+s*4.9
        for k in range(7):bl(OUS,(m,SOL+1.4+k*3.3,z),(2.1-.12*(k%2),1.62,.92),[PO2,PO][k%2],PIERRE,ch=.14);bl(OU,(m,SOL+2.9+k*3.3,z-s*.95),(1.5,.10,.05),OR,NU,ch=.02)
        for q in(-1,1):bl(OU,(m+q*1.5,-9.,z-s*.98),(.14,12.,.10),FER,NU,ch=.03)
    bl(OU,(m,2.0,ZC),(2.3,1.,5.9),PO2,PIERRE,ch=.2);FO.disque(OU,FO.rep(V(m+2.32,2.,ZC),Z1,UP),0,0,.7,OR,NU,14)
# des nervures le long des murs, et des arcs sous la voûte
for x in(-60.4,-71.5,-82.5,-93.5,-104.5,-115.5,-121.5):
    for s in(-1,1):
        z=ZC+s*14.3
        for k in range(8):bl(OU,(x,-27.+k*3.5,z),(1.05-.1*(k%2),1.7,.9),[PO,PO2][k%2],PIERRE,ch=.14)
        bl(OU,(x,-11.6,z-s*1.),(.5,.14,.14),OR,NU,ch=.03)
    for j in range(13):
        a=PI*(j+.5)/13;d=V(0,math.sin(a),math.cos(a));t=V(0,math.cos(a),-math.sin(a));c=V(x,-.4,ZC)+V(0,math.sin(a)*4.6,math.cos(a)*14.4);n=FO.unit(V(0,math.sin(a)*14.4,math.cos(a)*4.6));FO.bloc(OU,c,(n,np.cross(X1,n),X1),(.75,1.75-.55*math.sin(a),.9),[PO2,PO][j%2],PIERRE,.12)
# entre les nervures : des niches de feu, des étagères de moules, des tuyaux
for i,x in enumerate((-66,-77,-88,-99,-110)):
    for s in(-1,1):
        z=ZC+s*14.6;n=V(0,0,-s);sx=np.cross(UP,n)
        for y,w,h in((-16.5,1.3,1.5),(-3.,.95,1.2)):
            if y>-10 and ((i+s)%2==0 or i==4):continue
            for q in(-1,1):FO.bloc(OU,V(x,y,z)+sx*q*(w+.4)+n*.3,(sx,UP,n),(.4,h+.3,.9),PO,PIERRE,.1)
            for j in range(5):t=PI*(j+.5)/5;e=sx*math.cos(t)+UP*math.sin(t);FO.bloc(OU,V(x,y+h,z)+e*(w+.4)+n*.35,(e,-sx*math.sin(t)+UP*math.cos(t),n),(.4,(w+.4)*.33,1.),[PO2,PO][j%2],PIERRE,.1)
            FO.bloc(OU,V(x,y-h-.5,z)+n*.5,(sx,UP,n),(w+1.,.3,1.3),PO2,PIERRE,.1);P=[V(x,y,z)+n*.1]+[V(x,y+h,z)+n*.1+sx*math.cos(t)*w+UP*math.sin(t)*w for t in np.linspace(0,PI,8)]+[V(x,y-h,z)+n*.1-sx*w,V(x,y-h,z)+n*.1+sx*w];OU.add(P,n,BR,LUEUR,[(0,k+1,k+2) for k in range(9)]+[(0,10,1)])
            for q in(-.4,.0,.4):FO.bloc(OU,V(x,y+.2,z)+sx*q*w*1.3+n*.3,(sx,UP,n),(.09,h+w*.7,.09),FER,NU,.02)
    FO.tube(OU,[(x-5.4,-13.1,ZC-13.3),(x-.2,-13.1,ZC-13.3),(x+.1,-12.7,ZC-13.3),(x+5.4,-12.7,ZC-13.3)],.24,FER,NU,7);FO.tube(OU,[(x-5.4,1.6,ZC+12.9),(x+5.4,1.6,ZC+12.9)],.34,ROU,PEINT,7)
# les galeries : au nord, cassée au milieu ; au sud, entière mais loin
def galerie(x0,x1,z,s):
    """s : +1 si le vide est vers +z"""
    n=max(1,round(abs(x1-x0)/2.9));e=(x1-x0)/n
    for i in range(n):
        x=x0+e*(i+.5)
        for q in(-.72,.72):bl(OUS,(x,GAL-.28,z+q),(abs(e)/2-.03,.28,.71),FO.ton([PO,PO2][(i+(q>0))%2],g.uniform(.85,1.1)),PIERRE,ch=.05)
        bl(OU,(x,GAL-.5,z+s*1.48),(abs(e)/2-.1,.07,.04),OR,NU,ch=.01)
        if i%2==0:FO.bloc(OU,V(x,GAL-1.3,z-s*.5),(FO.unit(V(0,1,s*.9)),X1,FO.unit(V(0,-.9*s,1.))),(1.2,.3,.34),PO2,PIERRE,.08)
def rambarde(x0,x1,z,trous=()):
    n=max(1,round(abs(x1-x0)/2.6));P=[V(x0+(x1-x0)*i/n,GAL,z) for i in range(n+1)]
    for p in P:prisme(OUS,p-UP*.1,UP,.19,.95,PO2,PIERRE,8,.39,2.,.05);FO.tour(OU,RY(p+UP*.84),0,0,[(.15,0),(.21,.05),(.21,.12),(.05,.28),(0,.29)],OR,NU,8)
    for a,b in zip(P[:-1],P[1:]):
        if not any(min(a[0],b[0])-.2<t<max(a[0],b[0])+.2 for t in trous):chaine_(OU,a+UP*.62,b+UP*.62,.09,FER,.18)
zn,zs=ZC-12.6,ZC+12.6
galerie(-57.,-84.2,zn,1);galerie(-95.6,-122.,zn,1);galerie(-92.,-122.,zs,-1);rambarde(-58.,-69.,zn+1.3);rambarde(-77.,-83.6,zn+1.3);rambarde(-100.,-121.,zn+1.3);rambarde(-100.,-121.,zs-1.3)
for x in(-85.3,-94.6):[FO.bloc(OU,V(x+g.normal()*.3,GAL-.4-.25*k,zn-1.+k*.6),(FO.unit(V(1,g.normal()*.3,g.normal()*.3)),UP,Z1),(.5,.2,.3),PO2,PIERRE,.06) for k in range(4)]
# les ponts de service : on passe de la tête d'un marteau à la galerie
def pont(x,z0,z1):
    n=max(1,round((z1-z0)/1.5))
    for i in range(n):z=z0+(z1-z0)*(i+.5)/n;bl(OUS,(x,GAL-1.07,z),(.78,.12,(z1-z0)/n/2-.04),[FER,'#55525a'][i%2],NU,ch=.03)
    for q in(-1,1):bl(OU,(x+q*.72,GAL-1.35,(z0+z1)/2),(.08,.2,(z1-z0)/2),ROU,PEINT,ch=.02)
pont(-72.9,zn+1.4,ZC+5.);pont(-94.9,zn+1.4,zs-1.4)
for x,z in((-72.9,zn+1.75),(-94.9,zn+1.75),(-94.9,zs-1.75)):bl(OUS,(x,GAL-.72,z),(.78,.24,.36),PO2,PIERRE,ch=.05)
for x in(-72.9,-94.9):
    for z in(ZC-3.,ZC+3.):FO.tube(CHN,[(x,GAL-1.,z),(x,1.,z)],.07,FER,NU,5,False)
# une marche près du deuxième marteau : de là on attrape sa tête
bl(OUS,(-72.6,SOL+1.3,ZC+1.4),(.9,1.3,1.2),PO,PIERRE,ch=.12);bl(OU,(-72.6,SOL+2.62,ZC+1.4),(.7,.03,1.),OR,NU,ch=.01);bl(OUS,(-70.9,SOL+.6,ZC+1.4),(.7,.6,1.),PO2,PIERRE,ch=.1)
# les consoles du mur de l'est : elles montent au nid de l'allumeur
for y,z in((-7.,ZC-10.2),(-5.,ZC-7.2)):bl(OUS,(-57.4,y-.3,z),(1.15,.3,1.),PO,PIERRE,ch=.08);FO.bloc(OU,V(-56.9,y-1.,z),(FO.unit(V(-1,1,0)),Z1,FO.unit(V(1,1,0))),(.9,.3,.25),PO2,PIERRE,.06);bl(OU,(-58.5,y-.3,z),(.04,.1,.8),OR,NU,ch=.01)
# l'arbre à cames, tout en haut : il tourne encore, et soulève les marteaux un par un
ARB=T_();R=FO.rep(V(33.,0,0),Z1,UP);FO.tube(ARB,[(33.,0,0),(-33.,0,0)],.75,FER,NU,12)
for m in MX:
    o=V(m+90.,0,0);Q=FO.rep(o-X1*.6,Z1,UP);FO.tour(ARB,Q,0,0,[(1.5,0),(1.6,.1),(1.6,1.1),(1.5,1.2)],PO2,PIERRE,16,net=True);a=(m*.7)%6.28;d=V(0,math.cos(a),math.sin(a));FO.bloc(ARB,o+d*1.6,(d,np.cross(X1,d),X1),(.9,.8,.5),OR,NU,.12)
for x in(-27.5,-16.5,-5.5,5.5,16.5,27.5):o=V(x-.4,0,0);FO.tour(ARB,FO.rep(o,Z1,UP),0,0,[(1.05,0),(1.05,.8)],OR,NU,14,net=True)
# des moules et des lingots au bord de la chaussée, des chaînes, des outils
for i in range(22):
    x=-59.-i*2.9;s=1 if i%2 else -1
    if any(abs(x-m)<2.6 for m in MX):continue
    k=g.integers(3)
    if k==0:[bl(OUS,(x+q*.5,SOL+.28+.34*(j//2),ZC+s*5.1),(.22,.15,.42),[ORA,'#8a4a34',FER][int(g.integers(3))] if g.random()<.5 else FER,NU,ch=.05) for j,q in enumerate((-.6,.6,0))]
    elif k==1:FO.tour(OUS,RY(V(x,SOL+.05,ZC+s*5.05)),0,0,[(0,0),(.42,.05),(.55,.5),(.6,.95),(.5,.95),(.42,.6)],FER,NU,10);FO.disque(OU,RY(V(x,SOL+.72,ZC+s*5.05)),0,0,.45,BR if g.random()<.6 else ENCRE,LUEUR if g.random()<.6 else MAT,10)
    else:[poutre(OU,(x+q*.2,SOL+.05,ZC+s*5.0),(x+q*.34,SOL+1.9,ZC+s*5.45),.06,'#6b4636',MAT) for q in(-1,0,1)]
for a,b,r,fl in(((-71.5,1.,ZC-9),(-82.5,1.,ZC-8),.24,4.),((-82.5,1.5,ZC+9),(-104.5,1.,ZC+9.5),.26,6.),((-60.4,1.,ZC+10),(-71.5,1.5,ZC+9),.24,3.5),((-104.5,2.,ZC-9),(-104.5,-7.,ZC-9),.24,0),((-88,2.,ZC+10.5),(-88,-12.,ZC+10.5),.28,0)):chaine_(CHN,a,b,r,FER,fl)
creuset((-88,-17.2,ZC+10.5));creuset((-104.5,-12.3,ZC-9))
# ------------------------------------------------------------------ le laminoir : trois tapis au-dessus de la braise
TAP=[(-70.,-104.,-25.5,3.4,1.6),(-78.,-106.5,-33.,-3.2,1.6),(-77.,-111.,-40.6,2.8,1.6)]        # de x0 à x1, z, allure (vers -x si positive), demi-largeur
for x0,x1,z,v,w in TAP:
    for q in(-1,1):bl(OUS,((x0+x1)/2,LAM-.25,z+q*(w+.22)),(abs(x1-x0)/2,.34,.2),FER,NU,ch=.05);bl(OU,((x0+x1)/2,LAM-.2,z+q*(w+.44)),(abs(x1-x0)/2-.3,.07,.04),OR,NU,ch=.01)
    bl(OUS,((x0+x1)/2,LAM-.85,z),(abs(x1-x0)/2-.4,.32,w),PO2,PIERRE,ch=.05)
    for x in(x0,x1):FO.tour(OU,FO.rep(V(x,LAM-.48,z-w),X1,-UP),0,0,[(.46,0),(.46,2*w)],FER,NU,12,net=True)
    for x in np.arange(max(x0,x1)-4,min(x0,x1)+2,-7.5):
        prisme(OU,(x,-21.5,z),UP,.8,LAM-1.1+21.5,PO2,PIERRE,8,.39,4.,.1);FO.tour(OU,RY(V(x,LAM-2.3,z)),0,0,[(.85,0),(1.2,.5),(1.5,1.1)],PO,PIERRE,8)
PRE=[(-80.5,0,2.3),(-92.,0,1.),(-93.,1,2.5),(-88.5,2,1.),(-100.,2,2.2)]                   # les petits marteaux : x, tapis, période
for x,i,_ in PRE:
    z=TAP[i][2]
    for s in(-1,1):
        for k in range(4):bl(OUS,(x,LAM-.6+1.5+k*3.,z+s*2.75),(1.25-.08*(k%2),1.48,.62),[PO2,PO][k%2],PIERRE,ch=.1)
        bl(OU,(x+1.27,LAM+4.,z+s*2.75),(.04,3.6,.16),OR,NU,ch=.01);prisme(OU,(x,-21.5,z+s*2.75),UP,.75,7.9,PO2,PIERRE,8,.39,4.,.1)
    bl(OU,(x,LAM+12.,z),(1.5,.8,3.6),PO2,PIERRE,ch=.14)
# de gros rouleaux, des niches au mur du fond, une bouche de four au bout de chaque tapis
for x0,x1,z,v,w in TAP:
    xe=x0 if v>0 else x1;s=1 if v>0 else -1
for k in range(6):
    x=-68.-k*9.2;z=-47.2;n=Z1;sx=X1
    for q in(-1,1):FO.bloc(OU,V(x+q*1.8,-9.5,z),(X1,UP,Z1),(.45,2.4,1.),PO,PIERRE,.12)
    for j in range(5):t=PI*(j+.5)/5;e=X1*math.cos(t)+UP*math.sin(t);FO.bloc(OU,V(x,-7.4,z)+e*1.8,(e,-X1*math.sin(t)+UP*math.cos(t),Z1),(.45,.62,1.1),[PO2,PO][j%2],PIERRE,.1)
    P=[V(x,-9.,z-.3)]+[V(x+math.cos(t)*1.45,-7.4+math.sin(t)*1.45,z-.3) for t in np.linspace(0,PI,8)]+[V(x-1.45,-11.8,z-.3),V(x+1.45,-11.8,z-.3)];OU.add(P,Z1,BR,LUEUR,[(0,i+1,i+2) for i in range(9)]+[(0,10,1)]);[bl(OU,(x+q,-9.2,z+.1),(.12,2.6,.12),FER,NU,ch=.02) for q in(-.7,0,.7)]
for x in(-72.,-84.,-96.,-108.):
    for s,z in((-1,-46.6),(1,-21.4)):
        if z>-30 and (x<-106):continue
        for k in range(7):bl(OU,(x,-20.+k*3.3,z),(.95-.1*(k%2),1.6,.9),[PO,PO2][k%2],PIERRE,ch=.14)
    for j in range(9):a=PI*(j+.5)/9;c=V(x,-2.2+math.sin(a)*4.,-34+math.cos(a)*12.6);n=FO.unit(V(0,math.sin(a)*12.6,math.cos(a)*4.));FO.bloc(OU,c,(n,np.cross(X1,n),X1),(.7,2.2-.6*math.sin(a),.8),[PO2,PO][j%2],PIERRE,.12)
for a,b,r,fl in(((-72,1.,-29),(-84,1.,-38),.24,4.),((-96,1,-30),(-96,-8,-30),.24,0),((-108,1,-37),(-90,1,-43),.24,5.)):chaine_(CHN,a,b,r,FER,fl)
for x,z in((-62.9,-26.6),(-119.2,-37.5),(-118.8,-31.)):orgue(OP,x,z,7,1.5,.8,3.2,LAM-.5)
# ------------------------------------------------------------------ la trempe : un bassin d'eau, et un manège de plaques
PIL=T_()
for k in range(9):prisme(OU if k else OUS,(CT[0],-31.+k*3.6,CT[2]),UP,2.3-.06*(k%2),3.5,[PO2,PO][k%2],PIERRE,10,.3,3.6,.14);FO.anneau(OU,RY(V(CT[0],-27.6+k*3.6,CT[2])),0,0,2.2,2.5,.2,OR if k%2 else FER,NU,20)
def rond(r,y,a0,a1,n,h,ep,col1,col2,m,inc=.0):
    for i in range(n):a=math.radians(a0+(a1-a0)*(i+.5)/n);d=V(math.cos(a),0,math.sin(a));FO.bloc(m,CT*V(1,0,1)+d*r+UP*y,(d,UP,np.cross(d,UP)),(ep,h,r*math.radians(abs(a1-a0))/n/2-.03),[col1,col2][i%2],PIERRE,.07)
rond(13.7,SOL-.15,-61,137,34,.28,.62,PO,PO2,OUS);rond(15.,SOL-.12,-60,136,30,.16,.66,PO2,PO,OUS);rond(13.8,-13.65,158,202,9,.28,.62,PO,PO2,OUS);rond(17.6,-11.,-66,246,23,1.7,.7,PO2,PO,OU);rond(17.4,-26.,-180,180,26,2.4,.7,PO2,PO,OU);rond(17.9,0.,-180,180,26,1.5,.7,PO2,PO,OU)
for i in range(13):
    a=math.radians(i*360/13+9);d=V(math.cos(a),0,math.sin(a))
    for k in range(7 if abs(i*360/13+9-270)>18 else 0):FO.bloc(OU,CT+d*17.3+UP*(-27.+k*3.6)-CT*V(0,1,0),(d,UP,np.cross(d,UP)),(.8,1.75,.9-.08*(k%2)),[PO,PO2][k%2],PIERRE,.14)
    Q=[CT*V(1,0,1)+d*(17.-14.6*(t**1.35))+UP*(-2.+8.3*math.sin(t*PI/2)) for t in np.linspace(0,1,7)]
    for p,q in zip(Q[:-1],Q[1:]):poutre(OU,p,q,1.,PO2,PIERRE,.8,9.)
# la bouche du four, au nord : les plaques y rougissent
FN=V(CT[0],-12.5,CT[2]-17.6);four(FN,Z1,4.6,1,())
for y,a in((-18.5,20),(-18.5,62),(-18.5,100),(-4.5,40),(-4.5,80),(-4.5,140),(-4.5,-40),(-7.5,-140),(-19.5,-110)):
    a=math.radians(a);d=V(math.cos(a),0,math.sin(a));o=CT*V(1,0,1)+d*16.9+UP*y;FO.bloc(OU,o,(np.cross(UP,d),UP,d),(.8,1.2,.3),PO2,PIERRE,.1);FO.bloc(OU,o-d*.25,(np.cross(UP,d),UP,d),(.5,.85,.12),BR,LUEUR,.05)
for q in range(4):a=math.radians(28+q*27);orgue(OP,CT[0]+math.cos(a)*16.6,CT[2]+math.sin(a)*16.6,5,1.1,.6,2.2,SOL-.4)
# des marches noyées pour ressortir de l'eau, côté sud et côté est
for a0 in(8.,112.):
    for k in range(4):a=math.radians(a0+k*6.5);d=V(math.cos(a),0,math.sin(a));bl(OUS,CT*V(1,0,1)+d*12.3+UP*(-26.3+k*1.15),(1.,1.,1.),[PO,PO2][k%2],PIERRE,(d,UP,np.cross(d,UP)),.08)
# la porte ronde de l'ouest, et la cloche qui l'ouvre, au-dessus du vide
CLO4=V(CT[0]-9.5,-5.2,ZC+9.2);poutre(CHN,CLO4+UP*.1,CLO4+UP*6.,.12,FER,NU);CLOC=cloche_()
PW=V(-170.,-10.6,ZC);cadre_rond(PW,X1);BATTANT=T_();disque_rond(BATTANT,V(0,0,0),X1)
# ------------------------------------------------------------------ les petits lieux, et ce que les pirates ont laissé
CO=V(-99.,GAL,31.3);bl(OUS,CO+V(2.6,.42,1.2),(.8,.08,1.2),PO,PIERRE,ch=.04);prisme(OUS,CO+V(2.6,-.1,1.2),UP,.3,.5,PO2,PIERRE,6);bl(OUS,CO+V(1.1,.24,1.2),(.35,.24,.35),PO2,PIERRE,ch=.05)
for q in range(5):bl(OU,CO+V(-3.6,1.2+.5*(q//3),-1.4+q%3*.9),(.12,.2,.34),[CR,ORA,'#7a4a44'][q%3],MAT,ch=.02)
for y in(.95,1.45):bl(OU,CO+V(-3.6,y,-.5),(.3,.04,1.7),PO2,PIERRE,ch=.02)
AL=V(-53.8,-3.,ZC);bl(OUS,AL+V(-.2,.3,2.2),(1.2,.3,.6),PO2,PIERRE,ch=.08);bl(OU,AL+V(-.2,.66,2.2),(1.1,.08,.5),'#7a4a44',MAT,ch=.04)
for c,d,a,col in(((-118.,SOL,ZC+3.4),(.8,.55,.6),.4,BL),((-119.2,SOL,ZC+3.9),(.6,.45,.5),1.2,CR),((-64.,LAM,-27.3),(.7,.5,.55),.8,ORA),((-131.8,SOL+.05,ZC+4.6),(.8,.55,.6),.3,BL2)):caisse(PIS,c,d,a,col)
for c,col,cu in(((-117.,SOL,ZC-3.9),ORA,None),((-62.6,LAM,-22.6),ROU,1.),((-132.6,SOL+.05,ZC-4.6),CR,None)):bidon(PIS,c,col,cu)
for c,a,col in(((-61.,SOL+.1,ZC+2.),.3,ORA),((-117.5,LAM+.05,-30.4),2.,CR)):casque(PI_,c,a,col)
etendard((-120.2,SOL,ZC-3.2),4.,.6,1.3,2.2);griffure((-119.,SOL+.0,ZC-1.5),.3,3.2);griffure((-113.5,GAL,-5.4),2.,2.4) if False else None
for c,r in((V(-61.4,SOL+1.7,ZC-4.6),9.),(V(-120.4,SOL+1.7,ZC+2.6),9.),(V(-63.6,LAM+1.6,-22.2),8.),(V(-118.6,LAM+1.7,-33.4),9.),(V(-96.3,GAL+1.6,32.4),8.),(V(-51.6,-1.3,ZC-1.9),7.),(V(-133.5,SOL+1.8,ZC+6.),9.),(V(-113.3,GAL+1.6,-4.9),8.),(V(-106.,LAM+1.7,-27.6),7.),(V(-73.,LAM+1.7,-38.2),7.)):lanterne(c,r)
for c,r,n in(((-59,SOL,ZC),4.5,22),((-119,SOL,ZC),4.5,30),((-65.5,LAM,-24.5),4.,26),((-116,LAM,-33),5.5,50),((-99,GAL,31),4.,14),((-107.4,LAM,-29.),2.3,10),((-74.4,LAM,-36.8),2.3,10),((-53.8,-3,ZC),3.,10),((-66,-10.6,-14),1.8,10),((-110.5,-10.6,-14),1.8,10),((-167,-13.5,ZC),2.5,12),((-127,SOL,ZC),2.4,14)):eclats(c,r,n,.5)
for c,a,l in(((-60.3,SOL+.12,ZC+1.2),.7,.6),((-115.2,LAM+.1,-31.),2.,.5),((-119.5,SOL+.1,ZC+.4),1.1,.7)):os_(c,a,l)
# ------------------------------------------------------------------ ce qui bouge, à part
def tete_marteau(l,h,tige,or_=True):
    """la tête d'un marteau : un bloc de pierre cerclé de fer, la face encore rouge, et sa tige. L'origine est sous la face"""
    M=T_();bl(M,(0,.22,0),(l,.22,l),'#87402a',NU,ch=.06);bl(M,(0,h*.5,0),(l*.97,h*.5-.42,l*.97),PO2,PIERRE,ch=.22);bl(M,(0,h-.2,0),(l,.22,l),FER,NU,ch=.07)
    for y in(.30,.68):bl(M,(0,h*y,0),(l*1.01,.13,l*1.01),FER,NU,ch=.03)
    for s in(-1,1):
        for ax,az in((X1,Z1),(Z1,X1)):FO.anneau(M,FO.rep(ax*s*l*.975+UP*h*.49,np.cross(UP,ax*s),UP),0,0,l*.28,l*.36,.07,OR,NU,20);FO.disque(M,FO.rep(ax*s*l*.985+UP*h*.49,np.cross(UP,ax*s),UP),0,0,l*.12,OR,NU,10)
    bl(M,(0,h+tige*.5,0),(l*.34,tige*.5,l*.34),FER,NU,ch=.1)
    for k in range(int(tige/1.6)):bl(M,(0,h+.9+k*1.6,0),(l*.37,.12,l*.37),OR if k%2 else ROU,NU if k%2 else PEINT,ch=.02)
    return endroit(M.fini())
MA=tete_marteau(3.1,4.6,10.5);MP=tete_marteau(1.75,2.4,7.5)
PLQ=T_();prisme(PLQ,(0,-.42,0),UP,2.05,.42,FER,NU,6,0,9.,.09);FO.anneau(PLQ,RY(V(0,-.02,0)),0,0,1.3,1.5,.04,OR,NU,18)
for q in range(3):a=q*2*PI/3;d=V(math.cos(a),0,math.sin(a));FO.tube(PLQ,[d*1.55,d*.2+UP*3.2],.06,FER,NU,5);FO.tour(PLQ,RY(d*1.55),0,0,[(.16,0),(.16,.12),(0,.14)],FER,NU,8)
FO.tour(PLQ,RY(V(0,3.1,0)),0,0,[(.1,0),(.28,.1),(.28,.3),(0,.4)],OR,NU,10)
MOY=T_();FO.tour(MOY,RY(V(0,-.9,0)),0,0,[(2.5,0),(2.9,.3),(2.9,1.3),(2.3,1.7),(1.2,1.9),(0,1.9)],PO2,PIERRE,18);FO.anneau(MOY,RY(V(0,-.3,0)),0,0,2.85,3.1,.35,OR,NU,20)
for q in range(6):a=q*PI/3;d=V(math.cos(a),0,math.sin(a));poutre(MOY,d*2.4,d*11.2,.55,FER,NU,.75,4.);poutre(MOY,d*2.2+UP*1.3,d*8.5+UP*.3,.2,ROU);FO.tour(MOY,FO.rep(d*10.5-np.cross(UP,d)*.4-UP*.1,d,UP),0,0,[(.62,0),(.62,.15),(.45,.3),(.45,.5),(.62,.65),(.62,.8)],OR,NU,12)
HER=T_()
for q in range(7):poutre(HER,(0,0,(q-3)*.8),(0,5.2,(q-3)*.8),.2,FER,NU);prisme(HER,(0,.05,(q-3)*.8),-UP,.16,.35,FER,NU,4,0,9.,.05,bas=1.)
for y in(.9,2.4,3.9,5.1):poutre(HER,(.02,y,-2.7),(.02,y,2.7),.22,ROU,PEINT,.3)
bl(HER,(.16,3.15,0),(.1,.7,.7),OR,NU,ch=.05)
LEV=T_();FO.tube(LEV,[(0,0,0),(0,1.5,0)],.08,FER,NU,7);FO.tour(LEV,RY(V(0,1.4,0)),0,0,[(0,0),(.17,.1),(.2,.25),(.12,.42),(0,.46)],ORA,PEINT,10)
LV=V(-117.6,LAM,-37.4);bl(OUS,LV+V(0,.4,0),(.55,.4,.45),PO,PIERRE,ch=.08);FO.disque(OU,FO.rep(LV+V(0,.45,.46),X1,UP),0,0,.26,OR,NU,12);FO.tube(OU,[LV+V(0,.3,-.4),LV+V(0,.3,-2.),LV+V(0,6.,-3.),LV+V(0,9.,-3.)],.12,ROU,PEINT,6)
# ------------------------------------------------------------------ la lumière
PR,tn=couleur_roche(12.,(-6,16))
FEU['lac']=joindre([nappe(-124.5,-55.5,ZC-13.4,ZC-5.3,LAVE),nappe(-124.5,-55.5,ZC+5.3,ZC+13.4,LAVE),nappe(-121,-59,-48,-20,-19.3)]);FEU['four']=joindre([disque_(FN-Z1*.35,Z1,5.1)])
for k,e in(('lac',EL*1.15),('four',V(5.2,2.1,.50))):dans(FEU[k][0],FEU[k][3],e)
a=np.arange(33)*2*PI/32;EAU_=(np.vstack([CT*V(1,0,1)+UP*-25.2,[CT*V(1,0,1)+V(math.cos(t)*18,-25.2,math.sin(t)*18) for t in a]]),np.array([(0,i+2,i+1) for i in range(32)]));dans(EAU_[0],EAU_[1],V(.30,.95,1.25)*1.15)
cuire(None,2.5,9.,60.);libre('marteau',MA);libre('petit_marteau',MP)
for n,t in(('plaque',PLQ),('moyeu',MOY),('herse',HER),('levier',LEV),('arbre',ARB),('battant',BATTANT),('cloche',CLOC)):libre(n,endroit(t.fini()))
maille('eau',EAU_[0],np.repeat(UP[None],len(EAU_[0]),0),np.ones((len(EAU_[0]),4)),EAU_[0][:,[0,2]],np.ones((len(EAU_[0]),6)),EAU_[1]);ranger('marteaux')
# ------------------------------------------------------------------ la scène
import blocs as BL                                          # BL n'est plus la couleur, à partir d'ici
def dessin(par,mesh,nom='Dessin',mat='mmobile'):O.append(f'[node name="{nom}" type="MeshInstance3D" parent="{par}"]\ncast_shadow = 0\nmesh = ExtResource("x_{mesh}")\nmaterial_override = SubResource("{mat}")\n')
mi('eau','meau');SC_.append(f'[node name="Flammeches" type="MultiMeshInstance3D" parent="Decor"]\ntransform = {tr(-90,LAVE,-10)}\nscript = ExtResource("flammeches")\nnombre = 420\nmaterial_override = SubResource("mflam")\n')
BL.groupe('Marteaux')
for i,m in enumerate(MX):
    per,dec,cle=((3.4,0.,''),(3.4,.45,''),(.95,.2,''),(.95,.6,'fm_levier'),(3.,.1,'fm_levier'))[i];noeud('Marteaux',f'M{i+1}',(m,SOL+.12,ZC),'marteau_oume',f'periode = {per}\ndecalage = {dec}\narret = "{cle}"','AnimatableBody3D');dessin(f'Marteaux/M{i+1}','marteau')
for i,(x,k,per) in enumerate(PRE):noeud('Marteaux',f'P{i+1}',(x,LAM+.06,TAP[k][2]),'marteau_oume',f'periode = {per}\ndecalage = {i*.27%1:.2f}\ncote = 3.5\nhauteur = 2.4\ntige = 7.5\ncourse = 4.2\ndegats = 14.0','AnimatableBody3D');dessin(f'Marteaux/P{i+1}','petit_marteau')
BL.groupe('Machines');noeud('Machines','ArbreACames',(-90,.2,ZC),'tourne','axe = Vector3(1, 0, 0)\nvitesse = 0.9');dessin('Machines/ArbreACames','arbre')
for i,(x0,x1,z,v,w) in enumerate(TAP):noeud('Machines',f'Tapis{i+1}',((x0+x1)/2,LAM,z),'tapis_forge',f'long = {abs(x1-x0):.2f}\nlarge = {2*w:.2f}\nallure = {-v}\nlingots = {(3,0,2)[i]}','AnimatableBody3D')
noeud('Machines','Carrousel',(CT[0],0,CT[2]),'carrousel_trempe','');dessin('Machines/Carrousel','moyeu','Moyeu');O.append('[node name="Modele" type="MeshInstance3D" parent="Machines/Carrousel"]\nvisible = false\nmesh = ExtResource("x_plaque")\nmaterial_override = SubResource("mmobile")\n')
noeud('Machines','Herse',(-122.6,SOL,ZC),'herse_forge','cle = "fm_levier"\nrefus = "Une herse. Sa chaîne part dans le mur, vers le nord."');dessin('Machines/Herse','herse')
noeud('Machines','Levier',tuple(LV+UP*.7),'levier_forge','cle = "fm_levier"\ntexte = "Un verrou a lâché, loin au sud. Et deux marteaux se sont tus."');dessin('Machines/Levier','levier')
BL.groupe('Portes');noeud('Portes','VersLaDescente',(-46.6,SOL+2.2,ZC),'passage','taille = Vector3(1.6, 5, 5)\nvers = "forges"\ncode = "fd1"\nentree = "marteaux"');repere('Arrivee_forges',(-50.6,SOL+.1,ZC),PI/2)
noeud('Portes','PorteOuest',PW,'porte_forge','cles = PackedStringArray("cloche_4")\nfait = "fm_porte"\nrefus = "Une seule lampe, éteinte. Et une cloche, quelque part au-dessus de l\'eau."',lacet=PI/2);dessin('Portes/PorteOuest','battant');noeud('Portes','VersLeFleuve',(-175.4,-11.4,ZC),'passage','taille = Vector3(1.6, 5, 5)\nvers = "fleuve"\ncode = "fl1"\nentree = "marteaux"');repere('Arrivee_fleuve',(-172.4,-13.4,ZC),-PI/2)
BL.groupe('Cloches');noeud('Cloches','Cloche4',CLO4,'cloche_forge','cle = "cloche_4"\nnote = 0.92','StaticBody3D',lacet=.6);dessin('Cloches/Cloche4','cloche')
BL.groupe('Braisins')
for i,(p,l) in enumerate((((-118.5,SOL,ZC+.6),1.5),((-113.5,SOL,ZC-2.8),1.5),((-117.,LAM,-32.),0.),((-109.,GAL,zs+.2),1.),((-137.5,SOL,ZC+11.5),-2.),((-134.2,SOL,ZC+4.),-2.))):noeud('Braisins',f'B{i+1}',p,'braisin','','CharacterBody3D',lacet=l)
BL.groupe('Indices');BL.panneau('Indices',-60.2,SOL+.1,ZC,'Cinq marteaux. Les deux premiers prennent leur temps : on peut passer dessous. Le troisième, non.',4.)
BL.panneau('Indices',-71.,SOL+.1,ZC+1.,'Une marche, à hauteur de la tête du marteau. Quelqu\'un montait là-dessus tous les jours. Il fallait que ça aille moins vite.',2.4)
BL.panneau('Indices',-65.6,LAM+.1,-23.6,'Le laminoir. Les tapis tournent, les lingots passent, et personne n\'est là pour les prendre à l\'autre bout.',3.)
BL.panneau('Indices',-132.,SOL+.1,ZC,'Le bassin de trempe. Une plaque qui sort du four est orange, et elle brûle. Une plaque qui sort de l\'eau est noire.',4.)
O.append('[node name="Salles" type="Node3D" parent="."]\n')
BL.salle('fms1','Chez le contremaître',(-105.,-93.),(-10.,-2.),(24.5,37.),(-99,GAL+.1,29.),0.,-20.,secret=True);BL.salle('fms2','Le nid de l\'allumeur',(-57.6,-49.),(-4.,3.),(ZC-4.5,ZC+4.5),(-54.,-2.9,ZC),PI/2,-20.,secret=True)
BL.salle('fm1','La nef des marteaux',(-124.4,-44.),(-36.,8.),(-7.,24.5),(-51.,SOL+.1,ZC),PI/2,LAVE+.9,'Les marteaux battent. Le Frein les ralentit');BL.salle('fm2','Le laminoir',(-123.,-56.),(-24.,4.),(-50.,-7.),(-66.,GAL+.1,-8.),0.,-18.8,'Passer d\'un tapis à l\'autre');BL.salle('fm3','Le bassin de trempe',(-178.,-124.4),(-36.,10.),(-14.,30.),(-130.,SOL+.1,ZC),PI/2,-34.,'Les plaques noires portent. Les orange brûlent')
O.append('[node name="Reprises" type="Node3D" parent="."]\n')
for n,p,l,r in(('Entree',(-51.,SOL+.1,ZC),PI/2,4.),('Chaussee',(-60.5,SOL+.1,ZC),PI/2,3.),('Milieu',(-71.4,SOL+.1,ZC-2.),PI/2,2.4),('Milieu2',(-82.5,SOL+.1,ZC),PI/2,2.6),('Milieu3',(-93.5,SOL+.1,ZC),PI/2,2.6),('Bout',(-118.5,SOL+.1,ZC),PI/2,4.),('GalerieEst',(-62.,GAL+.1,zn),PI/2,4.),('GalerieOuest',(-113.,GAL+.1,zn),PI/2,4.),('Refuge1',tuple(REFU[0]+UP*.1),-PI/2,2.4),('Refuge2',tuple(REFU[1]+UP*.1),PI/2,2.4),('GalerieSud',(-104.,GAL+.1,zs),PI/2,4.),('Laminoir',(-65.5,LAM+.1,-24.5),PI/2,4.),('Levier',(-115.5,LAM+.1,-33.),PI,5.),('Contremaitre',(-99.,GAL+.1,29.),PI,3.),('Allumeur',(-54.,-2.9,ZC),PI/2,3.),('Trempe',(-133.5,SOL+.1,ZC),PI/2,4.),('Margelle',(CT[0]+15*math.cos(1.75),SOL+.1,CT[2]+15*math.sin(1.75)),PI/2,4.),('Balcon',(-166.,-13.3,ZC),PI/2,4.)):repere(n,p,l,'Reprises',r)
O.append('[node name="Pirates" type="Node3D" parent="."]\n');O.append('[node name="Objets" type="Node3D" parent="."]\n')
BL.objet('ReserveContremaitre',-100.6,GAL+.05,33.4,0,'Réserve d\'énergie : 20 points de plus, pour toujours. Le contremaître gardait ça pour les jours de grand feu.')
BL.objet('CarnetContremaitre',*(CO+V(1.4,.1,2.6)),7,'Le registre du contremaître : « Dernier soir. Tout le monde est remonté, sauf les marteaux. J\'ai demandé si on les arrêtait. On m\'a dit : pour quoi faire, on revient demain. »')
BL.objet('EclatAllumeur',*(AL+V(1.2,.1,-1.4)),6,'Éclat de mémoire oumé : une berceuse, notée sur le rythme des marteaux.')
BL.objet('CarnetPirate',-118.6,SOL+.1,ZC+1.6,7,'Un carnet de la Main Noire : « On a perdu Brasq au deuxième marteau. Il voulait le chronométrer. Le reste du groupe passe par les galeries, maintenant. »')
BL.objet('MotTrempe',CT[0]+6.,-28.9,CT[2]+5.,4,'Un mot oumé, gravé au fond du bassin : « respire ».')
mats='[ext_resource type="Shader" path="res://shaders/eau_trempe.gdshader" id="seau"]\n@@[sub_resource type="ShaderMaterial" id="meau"]\nshader = ExtResource("seau")\nshader_parameter/centre = Vector3(%s, %s, 18.0)\n'%(CT[0],CT[2])
ecrire_scene('marteaux','Marteaux','forges',(-51.,SOL+.1,ZC),PI/2,dict(marteau_oume='marteau_oume',tourne='tourne',tapis_forge='tapis_forge',carrousel_trempe='carrousel_trempe',herse_forge='herse_forge',levier_forge='levier_forge',porte_forge='porte_forge',braisin='braisin',cloche_forge='cloche_forge'),dict(lac='mlac',four='mfour'),(0,0,.01),mats,dens=.0042)
s=open('scenes/region/marteaux.tscn').read().replace('mines_attente = 9999.0',f'mines_attente = 9999.0\nmarteau = 0.0\ncroutes = PackedFloat32Array(-124.5, -55.5, -6, 23, {LAVE}, -121, -59, -48, -20, -19.3)\nbassins = PackedFloat32Array(%s, %s, 17.5, 17.5, -25.2)'%(CT[0],CT[2]),1);open('scenes/region/marteaux.tscn','w').write(s)
