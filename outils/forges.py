"""Les Forges du soir, première zone : la Descente. On sort d'un escalier au-dessus d'une fournaise, et on comprend que la Main Noire a creusé trop loin.
Usage : python3 outils/forges.py  puis  godot --headless -s outils/vers_godot.gd -- /tmp/forges.json /tmp/forges.bin scenes/region/forges/
La roche est sculptée dans un volume, la lumière de la braise est calculée point par point et rangée dans les maillages (shaders/dessin_sous_sol.gdshaderinc et forge_bati.gdshader)."""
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
PAS=.7;LO=np.array([-64.,-58.,-68.]);HI=np.array([64.,38.,62.]);LAVE=-36.
exec(open('outils/forges_base.py').read())
# ------------------------------------------------------------------ la caverne
creuse((0,-14,-4),(53,38,54),3.);D+=(N1*9.+N2*3.2).astype('f4')
creuse((-40,-30,-34),(20,12,22),3.);creuse((40,-28,30),(18,14,18),3.)
# de grandes colonnes de basalte, et des pendants
COL=[(-34,20,6.,-40,4),(44,-34,7.5,-44,30),(-46,-6,7.,-44,30),(16,-50,8.,-44,30),(-12,-54,6.,-44,24),(28,44,7.,-44,30),(-26,42,8.,-44,30)]
for x,z,r,y0,y1 in COL:
    for y in np.arange(y0,y1,3.2):t=(y-y0)/(y1-y0);rr=r*(1.15-.9*t*(1-t)*1.3);a=g.uniform(0,6);roc((x+g.normal()*.5,y+1.6,z+g.normal()*.5),(rr*.95,2.4,rr*.85),.5,a,g.normal()*.08,4.)
for k in range(46):
    a=g.uniform(0,2*PI);q=math.sqrt(g.uniform(.03,.9));x,z=50*q*math.cos(a),-4+50*q*math.sin(a);l=g.uniform(4,13)*(1.25-q*.5);r=g.uniform(1.2,2.9);y=-14+38*(max(0.,1-q**2.4))**(1/2.4)+1
    if z>18 and abs(x)<14:continue
    for t in np.linspace(0,1,6):roc((x+.5*math.sin(k+t*3),y-t*l,z),((1-t)*r+.35,l*.17+.4,(1-t)*r+.35),.5,a+t,0,3.)
# des blocs tombés, au bord de la braise
for k in range(60):
    a=g.uniform(0,2*PI);q=g.uniform(.78,1.02);x,z=50*q*math.cos(a),-4+50*q*math.sin(a);r=g.uniform(1.6,5.);roc((x,LAVE+g.uniform(-1.5,2.),z),(r,r*g.uniform(.5,.95),r*g.uniform(.7,1.)),.4,a,g.normal()*.3,4.)
# la faille d'où tombe la braise, au nord-ouest ; et les bouches des grands fours
CH=V(-30.,-4.,-44.);creuse(CH+V(-4,0,-6),(6.5,4.,12.),1.5)
FOURS=[(V(20,-19,-52.5),V(-.25,0,1.),7.4),(V(-2,-17,-56.),V(0,0,1.),8.4),(V(50.5,-7,8.),V(-1,0,-.15),6.6),(V(47.,-4,-24.),V(-1,0,.55),6.0)]
for c,n,r in FOURS:n=FO.unit(n);[creuse(c+n*q,(r+k,)*3,1.,2.) for q,k in((3.,3.8),(8.,4.6))]
# ------------------------------------------------------------------ le chemin
# on arrive en haut de quelques marches : dès le premier pas, on voit tout
ENT=V(0,0,32.);HE=3.6;roc((0,2.,47.5),(10.,14.,9.),1.5,0,0,3.);roc((0,-24,44),(11,17,10),2.,0,0,3.);TUN=[(0,HE,60),(0,HE,52),(0,HE,45),(0,HE,39)]
for p in trace_(TUN,1.2):sl=coin(p,(3.5,6,3.5));D[sl]=np.minimum(D[sl],-np.minimum(2.9-np.hypot(X[sl]-p[0],Z[sl]-p[2]),np.minimum(Y[sl]-p[1],5.2-.16*(X[sl]-p[0])**2-(Y[sl]-p[1]))))
plateau(ENT,6.4,13.,11.);roc((0,-13,36),(9,9,8),2.,0,0,3.)
ILE=V(0,-18,-10);ENC=V(34.,-15.,-14.);OUE=V(-33.,-21.,4.);R1=[(4,0,32.5),(8,-.3,33),(14,-1.5,32.5),(24,-4.5,27),(33,-8,18),(38,-11.5,6),(37,-14,-5),tuple(ENC)];sentier(R1,3.,7.,6.5);plateau(ENC,9.,8.,11.)
for y in np.arange(-46,-19,3.1):t=(y+46)/27.;rr=12.5-5.*t*(1-t)*2.2;roc((ILE[0]+g.normal()*.6,y+1.4,ILE[2]+g.normal()*.6),(rr,2.5,rr*.95),.5,g.uniform(0,6),0,4.)
plateau(ILE,12.,5.,16.)
R2=[(-11,-18,-6),(-18,-18.6,-3),(-26,-20,1),tuple(OUE)];plateau(OUE,7.,9.,10.);sentier([(-27,-20.4,2),(-33,-21,4),(-41,-21.4,8)],3.,7.,6.);roc((-51.5,-17,9),(8.5,11,10),1.2,0,0,3.5);creuse((-42.6,-18.2,8.3),(2.6,3.4,3.3),.5,3.)
# derrière la porte ronde : le couloir des Halles
def couloir_(P,l,h,arr=.16):
    for p in trace_(P,1.1):sl=coin(p,(l+.8,h+1.,l+.8));r_=np.hypot(X[sl]-p[0],Z[sl]-p[2]);D[sl]=np.minimum(D[sl],-np.minimum(l-r_,np.minimum(Y[sl]-p[1],h-arr*r_**2-(Y[sl]-p[1]))))
couloir_([(-43,-21.4,8.4),(-50,-21.4,8.4),(-58,-21.4,8.4)],2.5,5.2)
# le retour du Fleuve : un boyau qui sort à côté de la porte ronde
roc((-41.5,-17,21.5),(6.5,9.5,7.5),1.,0,0,3.5);sentier([(-40.8,-21.4,9.),(-40.7,-21.4,12),(-40.6,-21.4,14.5),(-41,-21.4,19)],2.2,5.,5.);couloir_([(-40.4,-21.4,10.),(-40.6,-21.4,14),(-41.,-21.4,20),(-41.,-21.4,27)],1.9,4.8)
# la corniche cachée : à l'ouest, à travers le pilier, jusque derrière la coulée
roc((-46.,-12.6,-21.),(5.,2.4,3.),.6,0,0,3.);sentier([(-36,-21,0),(-42.5,-21,-6),(-46,-20.6,-14),(-46,-20.2,-22),(-43.5,-19.6,-32),(-40.5,-19.1,-40),(-41,-19,-45)],1.9,7.,5.2);creuse((-41.5,-16.,-48),(6.,4.4,5.6),1.);plateau(V(-41.,-19.,-47.5),4.6,4.,6.5)
# la chambre du chauffeur, entre les deux grands fours
sentier([(8.4,-23.8,-42.5),(9.4,-23.8,-47),(9.6,-23.85,-52),(9.6,-23.9,-56)],1.7,5.,4.4);creuse((9.6,-20.8,-59.3),(6.2,3.5,5.4),.7,4.);plateau(V(9.6,-23.9,-59.3),5.,3.,6.4)
# le bivouac, sous le balcon
CAMP=V(-10.5,-8.,26.);roc((-7.5,-18,30),(8,10,7),1.,0,0,3.);plateau(CAMP,4.4,7.,7.5)
# le puits du forage : il perce l'île, et il va plus bas que la braise
FOR=V(1.5,-18,-12.5);sl=coin((FOR[0],-38,FOR[2]),(4,21,4));d=np.hypot(X[sl]-FOR[0]-.5*np.sin(Y[sl]*.5),Z[sl]-FOR[2]-.5*np.cos(Y[sl]*.4));D[sl]=np.minimum(D[sl],d-2.7)
# et il monte tout droit, à travers le plafond, jusqu'au camp des Dunes
sl=coin((FOR[0],30,FOR[2]),(6,14,6));d=np.hypot(X[sl]-FOR[0]-.6*np.sin(Y[sl]*.7),Z[sl]-FOR[2]-.6*np.cos(Y[sl]*.6));D[sl]=np.minimum(D[sl],d-4.2)
D=gaussian_filter(D,.55);print('volume',round(time.time()-t0,1));vv,ff,nr=rocher(118000)
exec(open('outils/forges_formes.py').read());exec(open('outils/forges_cuire.py').read())
exec(open('outils/forges_bati.py').read())
exec(open('outils/forges_scene.py').read())
