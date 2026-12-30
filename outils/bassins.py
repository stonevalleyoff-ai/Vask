"""Fabrique les Bassins du bas, troisième salle des Chutes suspendues : le fond du gouffre, sous les Terrasses.
Usage : python3 outils/bassins.py   (depuis la racine du projet), puis
  godot -s outils/vers_godot.gd -- /tmp/bassins.json /tmp/bassins.bin scenes/region/bassins/     (sans --headless)
  godot --headless -s outils/habits.gd -- bassins
Même méthode que le Défilé et les Terrasses : un volume qu'on creuse et qu'on remplit, puis les outils communs canyon_*.py.
Repère : on arrive par l'est, en haut d'un escalier taillé dans la paroi sud, à côté de la grande chute arrêtée. La chute tombe dans le
premier bassin ; cinq autres descendent en étages vers l'ouest, jusqu'au grand bassin. Entre deux bassins, le trop-plein s'est figé en rideau."""
import sys,os,json,math,time,numpy as np
sys.path.insert(0,os.path.dirname(__file__));os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
from scipy.ndimage import map_coordinates
from skimage.measure import marching_cubes
import fast_simplification as fs
t0=time.time();R=np.random.default_rng(47)
PAS=1.;LO=np.array([-162.,-12.,-62.]);HI=np.array([42.,86.,62.])
EAU=0.                                                                  # le niveau du grand bassin, le plus bas
ZONE='bassins'
exec(open('outils/canyon_base.py').read())
# ------------------------------------------------------------------ le plan
# les bassins, du plus haut au plus bas : x, z du centre, rayons en x et en z, niveau de l'eau, profondeur
BASSINS=[(1.5,0.,13.,12.,15.,5.),(-24.,3.,10.,10.,12.,2.2),(-45.,-3.,10.,11.,9.,2.4),(-65.5,3.,9.5,9.5,6.,2.2),(-85.,-2.,9.,10.,3.,2.4),(-118.,0.,23.,27.,0.,7.5)]
RX=[-12.75,-34.5,-55.5,-75.5,-94.5]                                     # là où le fond du gouffre descend d'un étage (3 m)
B1_=lambda x,e,g:bruit2(x,np.zeros_like(np.asarray(x,float)),e,g)
def niv(x):return 15.-3.*sum(lis(a+3.5,a-3.5,x) for a in RX)            # le niveau des berges
def rampe(x):return 15.-3.*sum(np.clip((a+3.-x)/6.,0,1) for a in RX)    # celui de l'allée : des rampes droites, pour y poser des marches
def demi_l(x):return 20.+4.*lis(-8,-20,x)+14.*lis(-70,-112,x)             # demi-largeur du gouffre : étroit sous la chute, large au grand bassin
def ZN(x):return -demi_l(x)-(B1_(x,28,5)-.5)*6*lis(-6,-22,x)              # le pied de la paroi nord
def ZS(x):return demi_l(x)+(B1_(x,24,9)-.5)*6*lis(-14,-30,x)              # celui de la paroi sud ; droite là où descend l'escalier
def ZP(x):return ZN(x)+4.5                                              # l'allée des Oumé, sur la berge nord
def fruit(x):return lis(-12,-24,x)                                      # la paroi sud penche en arrière, sauf le long de l'escalier
MILIEU=lambda x:0.
def bord_(x,z):return 72+(bruit2(x,z,30,9)-.5)*8-22*lis(9,14,x)*lis(9.5,6.,np.abs(z))     # à l'est, l'entaille par où la rivière arrive
def sol_(x,z):
    x=np.asarray(x,float);z=np.asarray(z,float)
    s=niv(x)+.6+(bruit2(x,z,9,11)-.5)*.9+(bruit2(x,z,26,12)-.5)*1.1
    a=lis(3.6,2.2,np.abs(z-ZP(x)));s=s*(1-a)+(rampe(x)+.6)*a            # l'allée : plane
    s=s+2.2*lis(-6,0,ZN(x)-z)*(1-a)+2.2*lis(-6,0,z-ZS(x))               # des éboulis au pied des parois
    for cx,cz,rx,rz,L,d in BASSINS[::-1]:                               # du plus bas au plus haut : la margelle d'en haut reste entière
        e=np.hypot((x-cx)/rx,(z-cz)/rz)
        p=np.where(e<.9,L-.3-(d-.3)*lis(.9,.45,e),np.where(e<.985,L-.3+.65*(e-.9)/.085,L+.35))
        s=np.where(e<1.07,p,s)
    return s
bord=bord_(x2,z2);sol=sol_(x2,z2);poids=lis(-4,8,x2)*np.ones_like(z2)
mur0=np.maximum(np.maximum((ZN(x2)[:,None,:]-.08*np.maximum(Y,0))-Z,Z-(ZS(x2)[:,None,:]+.08*np.maximum(Y,0)*fruit(x2)[:,None,:])),
                np.maximum(X-(16.+.08*np.maximum(Y,0)),(-152.-.10*np.maximum(Y,0))-X))
CALME=.5*poids[:,None,:]
exec(open('outils/canyon_parois.py').read())
del CALME
# ------------------------------------------------------------------ ce qu'on ajoute et ce qu'on creuse
# l'escalier des Bassins : un tunnel dans la paroi de l'est, un palier, puis une seule volée le long de la paroi sud
YA,XH,NM,ZB,LB=26.5,13.,22,16.6,3.2
xb=XH-NM;yr=YA-np.clip(XH-X,0,NM)*.5
b=np.minimum(np.minimum(X-xb,XH+7.-X),np.minimum(Z-ZB,ZB+LB+.4-Z));D=np.maximum(D,np.minimum(b+.5,yr-.35-Y))
bc=np.minimum(np.minimum(X-(xb-3.),36.-X),np.minimum(Z-(ZB-1.5),ZB+LB-Z));yc=np.maximum(yr,15.6);D=np.minimum(D,-np.minimum(np.minimum(bc,Y-yc-.1),yc+3.6-Y))
ESCALIER=[(XH-i,XH-i-1,YA-.5*i) for i in range(NM)];del b,bc,yr,yc
# la chute : un puits d'air devant la paroi, le lit de la rivière en haut, et derrière elle, au niveau du bassin, l'alcôve du sanctuaire
for y in np.arange(19.,52.,4.):vide((15.2+.08*y,y,0.),(3.,3.6,7.),1.)
vide((27.,52.2,0.),(13.,2.4,6.2),1.)
vide((22.,19.4,0.),(9.,4.2,9.),1.2);sl=coin((22.,16.,0.),(10,2,10));D[sl]=np.where(X[sl]>13.2,np.maximum(D[sl],15.6-Y[sl]),D[sl])
# derrière la porte du sanctuaire, un couloir droit s'enfonce dans la montagne
D=np.minimum(D,-np.minimum(np.minimum(X-27.,37.-X),np.minimum(np.minimum(Y-15.6,20.6-Y),2.5-np.abs(Z))))
# la remise des teinturiers : une pièce dans la paroi sud, à hauteur du quatrième bassin, derrière un bloc
XR=-66.;ZR=float(ZS(XR))+.08*7.*float(fruit(XR));YR=6.6
vide((XR,YR+1.9,ZR+3.),(3.2,2.3,4.2),1.);sl=coin((XR,YR,ZR+3.),(4,3,5));D[sl]=np.where(Z[sl]>ZR-.6,np.maximum(D[sl],YR-Y[sl]),D[sl])
sl=coin((XR,YR+1.3,ZR),(2.5,2.5,3.5));D[sl]=np.where((np.abs(X[sl]-XR)<1.3)&(Y[sl]>YR)&(Y[sl]<YR+2.6)&(np.abs(Z[sl]-ZR)<3.2),np.minimum(D[sl],-.7),D[sl])
roc((XR+3.4,YR+1.,ZR-4.6),(1.9,1.7,1.7),.9,.4)
# la prise d'eau : un renfoncement dans la paroi sud, au bord du grand bassin, pour que sa vanne se voie de loin
XE=-118.;vide((XE,4.4,float(ZS(XE))+1.2),(5.4,5.,3.6),1.)
# de gros blocs sur la berge sud
BLOCS=[]
while len(BLOCS)<11:
    x=R.uniform(-140,-16);z=R.uniform(float(ZS(x))-9,float(ZS(x))-2.5)
    if abs(x-XR)<7 or any(math.hypot(x-a,z-b_)<7 for a,b_,_ in BLOCS) or any(math.hypot((x-cx)/rx,(z-cz)/rz)<1.25 for cx,cz,rx,rz,L,d in BASSINS):continue
    r_=R.uniform(1.4,2.8);BLOCS.append((x,z,r_));roc((x,float(sol_(x,z))+r_*.2,z),(r_,r_*.72,r_*R.uniform(.9,1.3)),.9,R.random()*3)
# tombés avec la rivière, des rochers sont restés en l'air au-dessus du premier bassin
SUSPENDUS=[(8.,34.,-9.,2.4),(4.,27.,8.5,2.),(-6.,40.,-3.,2.8),(10.5,23.,-12.,1.6),(-2.,31.,11.,1.8),(-9.,24.,-7.,1.5)]
for x,y,z,r_ in SUSPENDUS:roc((x,y,z),(r_,r_*.8,r_*1.15),.8,R.random()*3)
PAS_=[]
def humide(P):
    """tout le fond est humide, surtout autour des bassins ; un peu moins contre les parois et en hauteur"""
    x,y,z=P[:,0],P[:,1],P[:,2];d=np.min([(np.hypot((x-cx)/rx,(z-cz)/rz)-1)*min(rx,rz) for cx,cz,rx,rz,L,d_ in BASSINS],0)     # à combien de mètres du bassin le plus proche
    return np.clip((.28+.72*np.exp(-np.maximum(d,0)/10.))*np.exp(-np.maximum(y-niv(x)-5,0)/26.),0,1)
def frais(P):
    """les margelles et le mur d'où pend le rideau : une pierre pâle, déposée par l'eau"""
    x,y,z=P[:,0],P[:,1],P[:,2];f=np.zeros(len(P))
    for cx,cz,rx,rz,L,d in BASSINS:e=np.hypot((x-cx)/rx,(z-cz)/rz);f=np.maximum(f,lis(.9,.96,e)*lis(1.17,1.09,e)*(y<L+1.)*(y>L-3.6))
    return f
TRIANGLES=56000;VERT_HAUT=0.;VERT_OMBRE=.75                              # ici le fond est presque partout à l'ombre : la mousse et les fougères y poussent quand même
LUEUR_MIN=lambda P:.8*frais(P)                                          # et les margelles pâles se détachent
VERT_MAX=lambda P:np.where(JOUR>.5,.46,1.)                              # en plein soleil, pas de pelouse : la mousse reste par plaques sombres
exec(open('outils/canyon_peau.py').read())
# ------------------------------------------------------------------ ce qui pousse, puis ce qui est propre aux Bassins
PAVE=lambda P:((np.abs(P[:,2]-ZP(P[:,0]))<2.)&(np.abs(P[:,1]-rampe(P[:,0])-.6)<1.2))|((P[:,0]>xb-3)&(P[:,2]>12.4)&(P[:,1]>15.))|((P[:,0]>13.)&(np.abs(P[:,2])<10.))|((np.abs(P[:,0]-XR)<3.6)&(P[:,2]>ZR-.6))     # l'allée, l'escalier, le chemin du sanctuaire, la remise
M_NID=lambda P:P[:,1]>niv(P[:,0])+9.
M_JONC=lambda P:np.ones(len(P),bool);M_ARBRE=lambda P:(P[:,2]>6)&(P[:,0]<-15)&~((np.abs(P[:,0]-XE)<8)&(P[:,2]>27));M_SOUCHE=lambda P:np.ones(len(P),bool);DENSITE=.9;LIANES=.6
exec(open('outils/canyon_flore.py').read())
VOLEE=[]
fg=Fige();PERLES=[];r=np.random.default_rng(5)
def perles(p,nb,etale,taille=(.05,.14)):
    for _ in range(nb):PERLES.append((np.array(p,float)+r.normal(size=3)*etale,r.uniform(*taille)))
# la grande chute : dix filets, de l'entaille jusqu'au premier bassin. Trois se sont arrêtés en route
for j in range(10):
    zj=(j-4.5)*1.15+r.uniform(-.25,.25);bas=1. if j not in(2,6,8) else r.uniform(.4,.75);tt=np.linspace(0,1,24)*bas
    P=np.stack([20.6-6.3*(1-np.exp(-tt*3.2))-.8*tt,50.25-35.1*tt**1.55,zj+.35*np.sin(tt*8+j)],1);ra=r.uniform(.55,.95)*(1+.3*np.sin(tt*14+j))*np.clip((bas-tt)/.15+.06,.06,1)
    fg.tube(P,ra,ra*.45,7,j*.41,1.,(1.,0,0))
    if bas<1:
        for k in range(26):PERLES.append((P[-1]+(r.normal()*.25,-k*.55*(1+k*.05),r.normal()*.25),r.uniform(.08,.24)))
fg.tube([(38.,50.12,0.),(29.,50.12,0.),(21.2,50.2,0.)],5.4,.1,8,0.,1.,(0,1.,0))     # la rivière, là-haut, arrêtée au bord
perles((14.6,24.,0.),70,(1.6,5.5,4.6),(.05,.18));perles((12.6,16.3,0.),50,(1.6,.8,4.),(.05,.14))
# les rideaux : le trop-plein de chaque bassin, figé en tombant dans le suivant
for i,(cx,cz,rx,rz,L,d) in enumerate(BASSINS[:5]):
    n=int(1.92*(rx+rz)/2/.72)
    for q in range(n):
        if r.random()<.1:continue
        a=math.pi+(q/(n-1)-.5)*1.92+r.uniform(-.02,.02);co,si=math.cos(a),math.sin(a);o=np.array([cx+1.02*rx*co,L+.36,cz+1.02*rz*si]);u=np.array([co,0,si])
        h=3.25 if r.random()>.18 else r.uniform(1.2,2.4);yy=np.linspace(0,1,7)
        P=o[None]+u[None]*(.25+.55*np.sin(yy*3.1)**.8*(.6+.4*r.random()))[:,None]-np.array([0,1.,0])[None]*(h*yy)[:,None]
        ra=r.uniform(.36,.62)*(1+.25*np.sin(yy*9+q));fg.tube(P,ra,ra*.4,6,q*.37,1.,u)
        if h<3:perles(o+u*.5-np.array([0,h+.5,0]),5,(.2,.4,.2))
    perles((cx-1.05*rx,L-2.6,cz),18,(.8,.5,rz*.6))
FV=np.array(fg.v);FN=np.array(fg.n);jf=soleil(FV,np.tile(SOLEIL,(len(FV),1)))
range_('fige_embruns',FV,FN,np.stack([jf,jf*0+1,jf*0+1,jf*0+1],1),np.array(fg.u),sens(FV,FN,fg.f))
o=np.array([(0,1,0),(1,0,0),(0,0,1),(-1,0,0),(0,0,-1),(0,-1,0)],float);range_('perle',o,o,np.ones((6,4)),np.zeros((6,2)),np.array([(0,1,2),(0,2,3),(0,3,4),(0,4,1),(5,2,1),(5,3,2),(5,4,3),(5,1,4)]))
pp=np.array([p for p,_ in PERLES]);ps=np.array([s for _,s in PERLES]);ok=dens(pp)<-.1;pp=pp[ok];ps=ps[ok];jp=soleil(pp,np.tile(SOLEIL,(len(pp),1)))
semis('perles','perle',np.concatenate([np.tile([1.,0,0],(len(pp),1))*ps[:,None],np.tile([0,1.25,0],(len(pp),1))*ps[:,None],np.tile([0,0,1.],(len(pp),1))*ps[:,None],pp,jp[:,None],jp[:,None]*0+1,jp[:,None]*0,jp[:,None]*0],1))
print('semis',{n:sum(c for p,c in SEMES.values() if p==n) for n in PORTEE},'triangles de plantes',sum(TRI[p]*c for p,c in SEMES.values()),'perles',len(pp),'eau figée',len(fg.f))
json.dump({'maillages':MA,'semis':SE},open('/tmp/bassins.json','w'));open('/tmp/bassins.bin','wb').write(BIN)
print('rangé',len(MA),'maillages',len(SE),'semis',round(time.time()-t0,1))
exec(open('outils/bassins_scene.py').read())
