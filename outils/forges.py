"""Les Forges du soir, première salle : la Descente. On sort d'un escalier au-dessus d'une fournaise, et on comprend que la Main Noire a creusé trop loin.
Usage : python3 outils/forges.py  puis  godot --headless -s outils/forges_range.gd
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
xs,ys,zs=[np.arange(LO[i],HI[i]+.01,PAS) for i in range(3)];X,Y,Z=[a.astype('f4') for a in np.meshgrid(xs,ys,zs,indexing='ij')]
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k):return -smin(-a,-b,k)
def lis(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def bruit3(e,g):
    a=np.random.default_rng(g).random([int((HI[i]-LO[i])/e)+4 for i in range(3)]).astype('f4');return map_coordinates(a,[(X-LO[0])/e+1,(Y-LO[1])/e+1,(Z-LO[2])/e+1],order=2,mode='nearest')
def coin(c,h,m=2.):return tuple(slice(max(0,int((c[i]-h[i]-m-LO[i])/PAS)),int((c[i]+h[i]+m-LO[i])/PAS)+2) for i in range(3))
# D > 0 : de la roche
D=np.full(X.shape,8.,'f4');g=np.random.default_rng(66)
def creuse(c,r,k=1.5,p=2.4):
    c,r=np.array(c,float),np.array(r,float);sl=coin(c,r,3.);q=((np.abs(X[sl]-c[0])/r[0])**p+(np.abs(Y[sl]-c[1])/r[1])**p+(np.abs(Z[sl]-c[2])/r[2])**p)**(1/p);D[sl]=smin(D[sl],(q-1)*r.min(),k)
def roc(c,r,k=.8,ang=0.,inc=0.,dur=3.2):
    """un rocher à facettes rondes"""
    c,r=np.array(c,float),np.array(r,float);sl=coin(c,(r.max(),)*3,1.5);dx,dy,dz=X[sl]-c[0],Y[sl]-c[1],Z[sl]-c[2];ca,sa=math.cos(ang),math.sin(ang);x,z=dx*ca+dz*sa,-dx*sa+dz*ca;ci,si=math.cos(inc),math.sin(inc);x,y=x*ci+dy*si,-x*si+dy*ci
    q=((np.abs(x)/r[0])**dur+(np.abs(y)/r[1])**dur+(np.abs(z)/r[2])**dur)**(1/dur);D[sl]=smax(D[sl],(1-q)*r.min(),k)
def trace_(P,pas=1.):
    P=np.array(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for i in range(1,len(Q)-2):
        n=max(1,int(np.linalg.norm(Q[i+1]-Q[i])/pas))
        for t in np.arange(n)/n:o.append(.5*(2*Q[i]+(Q[i+1]-Q[i-1])*t+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*t**2+(3*Q[i]-Q[i-1]-3*Q[i+1]+Q[i+2])*t**3))
    return np.array(o+[P[-1]])
def sentier(P,l,ep=5.,h=5.):
    """une corniche : de la roche dessous, du vide dessus, et un sol bien plat"""
    for p in trace_(P,1.1):
        sl=coin(p,(l+2,max(ep,h)+1,l+2));d=np.hypot(X[sl]-p[0],Z[sl]-p[2]);y=Y[sl]-p[1];D[sl]=np.maximum(D[sl],np.minimum(np.minimum(l-d+.35*y*(y<0),-y),y+ep));
    for p in trace_(P,1.1):sl=coin(p,(l+1,h+1,l+1));d=np.hypot(X[sl]-p[0],Z[sl]-p[2]);y=Y[sl]-p[1];D[sl]=np.minimum(D[sl],-np.minimum(np.minimum(l-.35-d,y),h-y))
def plateau(c,r,ep,h=8.,k=.6):
    sl=coin(c,(r+3,max(ep,h)+2,r+3));d=np.hypot(X[sl]-c[0],Z[sl]-c[2]);y=Y[sl]-c[1];b=r+.9*np.sin(np.arctan2(Z[sl]-c[2],X[sl]-c[0])*5+c[0])*(y<-.5);D[sl]=np.maximum(D[sl],np.minimum(np.minimum(b-d+.22*np.minimum(y,0)*-1*0,-y),y+ep));D[sl]=np.minimum(D[sl],-np.minimum(np.minimum(r-.3-d,y),h-y)*1.)
N1=bruit3(9.,1)-.5;N2=bruit3(4.2,2)-.5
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
# le puits du forage : il perce l'île, et il va plus bas que la braise
FOR=V(1.5,-18,-12.5);sl=coin((FOR[0],-38,FOR[2]),(4,21,4));d=np.hypot(X[sl]-FOR[0]-.5*np.sin(Y[sl]*.5),Z[sl]-FOR[2]-.5*np.cos(Y[sl]*.4));D[sl]=np.minimum(D[sl],d-2.7)
# et il monte tout droit, à travers le plafond, jusqu'au camp des Dunes
sl=coin((FOR[0],30,FOR[2]),(6,14,6));d=np.hypot(X[sl]-FOR[0]-.6*np.sin(Y[sl]*.7),Z[sl]-FOR[2]-.6*np.cos(Y[sl]*.6));D[sl]=np.minimum(D[sl],d-4.2)
D=gaussian_filter(D,.55);print('volume',round(time.time()-t0,1))
vv,ff,_,_=marching_cubes(D,0.,spacing=(PAS,)*3);vv=vv+LO;ff=ff[:,::-1];ok=np.ones(len(vv),bool)
vv,ff=fs.simplify(vv.astype('f4'),ff.astype('i4'),target_count=118000);print('roche',len(ff),round(time.time()-t0,1))
def normales(v,f):
    n=np.zeros_like(v);c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for i in range(3):np.add.at(n,f[:,i],c)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
def champ(P,A_=None):A_=D if A_ is None else A_;return map_coordinates(A_,((np.asarray(P,float)-LO)/PAS).T,order=1,mode='nearest')
nr=normales(vv,ff);s_=np.sign((champ(vv-nr*.6)-champ(vv+nr*.6)).mean())
if s_<0:ff=ff[:,::-1];nr=-nr
exec(open('outils/forges_bati.py').read())
exec(open('outils/forges_scene.py').read())
