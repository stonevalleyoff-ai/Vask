"""Les Plafonds, sixième zone des Forges du soir : le quartier des forgerons oumés, bâti à l'envers, pour que la braise fasse un ciel. On y prend les Semelles magnétiques.
Usage : python3 outils/plafonds.py  puis  godot --headless -s outils/vers_godot.gd -- /tmp/plafonds.json /tmp/plafonds.bin scenes/region/plafonds/
Repère : u vers l'est, v vers le sud, depuis le milieu de la place (OX, OZ). Tout ce qui pend est dessiné à l'endroit, avec sa hauteur h mesurée depuis le plafond,
puis retourné d'un coup par retourner() : le monde voit y = YM - h. Le reste (l'arrivée, le puits de la sortie) est dessiné normalement, en y."""
import sys,os,math,json,time,re,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
from scipy.ndimage import map_coordinates,gaussian_filter,distance_transform_edt
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
import fast_simplification as fs
import formes as FO
from formes import MAT,PEINT,NU,VITRE,PIERRE,LUEUR
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
t0=time.time();PI=math.pi;V=lambda *a:np.array(a,float);UP,X1,Z1=V(0,1,0),V(1,0,0),V(0,0,1);OR='#d99a3c'
OX,OZ=-186.,-218.;YM=50.;PAS=.8;LO=np.array([OX-46,20.,OZ-46]);HI=np.array([OX+46,70.,OZ+46]);LAVE=24.
exec(open('outils/forges_base.py').read())
W_=lambda u,y,v:V(OX+u,y,OZ+v)                               # un point du monde
E_=lambda u,h,v:V(OX+u,h,OZ+v)                               # un point du quartier, à l'endroit, avant d'être retourné
# ------------------------------------------------------------------ les salles : de grandes cavernes au plafond plat, au-dessus du lac
def caverne(u,v,ru,rv,y0=LAVE-4,y1=YM+.6,p=2.5,br=2.4):
    c=W_(u,0,v);q=((np.abs(X-c[0])/ru)**p+(np.abs(Z-c[2])/rv)**p)**(1/p);q=(q-1)*min(ru,rv)+br*(N2*2.+N1*1.4)*lis(0,1,(Y-LAVE)/4+.4);D[...]=np.minimum(D,np.maximum(np.maximum(q,y0-Y),Y-y1))
def couloir_(P,l,h,arr=.10):
    """un tunnel normal : P suit le sol"""
    for p in trace_(P,1.1):sl=coin(p,(l+.8,h+1.,l+.8));r_=np.hypot(X[sl]-p[0],Z[sl]-p[2]);D[sl]=np.minimum(D[sl],-np.minimum(l-r_,np.minimum(Y[sl]-p[1],h-arr*r_**2-(Y[sl]-p[1]))))
def venelle_(P,l,h,arr=.10):
    """un tunnel du quartier : P suit le plafond, en (u, h, v)"""
    for q in trace_([(OX+u,YM-a,OZ+v) for u,a,v in P],1.1):p=q+V(0,.6,0);sl=coin(p,(l+.8,h+1.4,l+.8));r_=np.hypot(X[sl]-p[0],Z[sl]-p[2]);D[sl]=np.minimum(D[sl],-np.minimum(l-r_,np.minimum(p[1]-Y[sl],h-arr*r_**2-(p[1]-Y[sl]))))
caverne(-30,-11,12,11.5);caverne(4,0,21,19);caverne(30,-29,14.5,12.5);caverne(30,27,14.5,15.);caverne(-27,25,10.5,10.5,y1=64.5,br=1.6)
# ce qui relie : le passage de la ruelle, les deux trouées, la galerie de l'est, le couloir des herses
RUE1=[(-22.5,7.4,-11),(-19.,6.0,-11),(-15.5,3.6,-10.2),(-11.5,1.0,-8.),(-7.,0.,-5.5)]
RUE3=[(10.,0,-7.5),(13.5,0,-12.5),(17.,0,-17.),(19.,0,-19.5)];RUE4=[(10.5,0,7.),(14.,0,11.5),(17.5,0,16.),(20.5,0,18.5)]
GAL=[(37.8,0,-36.),(40.3,.4,-31.),(41.,1.6,-23.),(41.,2.2,-14.),(40.,1.2,-5.),(40.6,.2,4.),(40.4,0,11.),(38.5,0,17.)]
RUE5=[(-3.,0,8.),(-7.5,0,12.5),(-11.5,0,15.5),(-15.5,0,18.),(-19.4,0,20.8),(-21.9,0,22.2)]
venelle_(RUE1,3.2,8.);venelle_(RUE3,3.4,9.);venelle_(RUE4,3.4,9.);venelle_(GAL[1:-1],2.5,4.2);venelle_(RUE5[1:],2.7,4.6)
venelle_([(40,1.2,-5),(36,1.2,-5.5),(33.5,1.2,-6)],2.8,4.4)             # l'atelier du bout de la galerie
# ------------------------------------------------------------------ l'arrivée, sur un vrai sol
E0=W_(-41.,39.2,-11.);ILE=W_(-22.5,38.,-11.);PAS_=[(W_(-33.,38.8,-12.6),1.75),(W_(-28.3,38.3,-9.8),1.7)]
sentier([W_(-46.5,39.2,-11),W_(-42,39.2,-11),W_(-38.2,39.2,-11.2)],2.9,18.,6.);couloir_([W_(-47,39.2,-11),W_(-40,39.2,-11)],2.7,5.)
plateau(ILE,3.7,16.,4.);[plateau(p,r,16.,4.) for p,r in PAS_]
# l'îlot tout en bas de la place, et son piton
BAS=W_(15.5,27.2,-7.);plateau(BAS,3.4,6.,5.)
# ------------------------------------------------------------------ le puits de la sortie : des paliers, et des plaques entre eux
ZC=(-27.,25.);ZR=6.2;th=lambda i:-28.+100.*i;YF=[44.4+2.5*i for i in range(6)]
def zp(a,y,r=ZR):a=math.radians(a);return W_(ZC[0]+r*math.cos(a),y,ZC[1]+r*math.sin(a))
for i,y in enumerate(YF):
    for a in np.arange(th(i)-25,th(i)+26,8.):
        p=zp(a,y,ZR+.3);roc((p[0],y-1.0,p[2]),(2.1,1.1,2.1),.4,a,0,3.6)
    for a in np.arange(th(i)-27,th(i)+28,5.):
        p=zp(a,y);sl=coin(p,(2.3,4,2.3));D[sl]=np.minimum(D[sl],-np.minimum(np.minimum(2.2-np.hypot(X[sl]-p[0],Z[sl]-p[2]),Y[sl]-p[1]),2.1-(Y[sl]-p[1])))
T1=zp(th(1),YF[1]);TROU=W_(-16.5,YF[1],35.5);sentier([zp(th(1)-4,YF[1],7.4),W_(-21.5,YF[1],33.5),W_(-18.6,YF[1],34.8)],1.9,1.7,3.);couloir_([zp(th(1)-4,YF[1],7.),W_(-21.5,YF[1],33.5),TROU],1.9,3.2)
FIN=W_(-29.5,YF[5],38.5);couloir_([zp(th(5),YF[5],7.),W_(-29.4,YF[5],34.5),FIN],2.6,4.6);creuse(W_(-29.5,YF[5]+2.6,39.),(4.8,3.6,4.4),.6,3.4);plateau(FIN,4.4,2.5,5.)
D=gaussian_filter(D,.5);print('volume',round(time.time()-t0,1));vv,ff,nr=rocher(50000)
exec(open('outils/forges_formes.py').read());exec(open('outils/forges_cuire.py').read())
OL,OP,OU,OUS,PI_,PIS,CHN,ME=tas('orgues_loin'),tas('orgues_pres',True),tas('oume'),tas('oume_sol',True),tas('pirate'),tas('pirate_sol',True),tas('chaines'),tas('menu',False,45.)
AIM=tas('aimant',True);eAIM,eOU,eOUS,eME=tas('e_aimant',True),tas('e_oume'),tas('e_oume_sol',True),tas('e_menu',False,45.)
YP=0.;exec(open('outils/repaire_bati.py').read().split("g=np.random.default_rng(193)")[0])
exec(open('outils/plafonds_bati.py').read())
def retourner():
    for m in(eAIM,eOU,eOUS,eME):
        for P,N in zip(m.P,m.N):P[:,1]=YM-P[:,1];N[:,1]*=-1
    for i in range(*LAMPES_E):c,col,r=LAMPES[i];LAMPES[i]=(V(c[0],YM-c[1],c[2]),col,r)
retourner()
# ------------------------------------------------------------------ la roche : prune près du feu, et au plafond une terre plus claire, celle de la rue
PR,tn=couleur_roche(14.,(6,30));pl=np.clip((vv[:,1]-(YM-2.2))/1.6,0,1)[:,None]*(vv[:,1:2]<YM+2);PR=PR*(1-pl)+V(.285,.235,.275)*(1+tn*.6)*pl
L_=nappe(OX-44,OX+44,OZ-44,OZ+44,LAVE,5.);FEU['lac']=L_;dans(L_[0],L_[3],EL)
for n,(P,N,U,F) in FEU.items():
    if n!='lac':dans(P,F,V(3.2,1.1,.24))
def voute_(P,N):return V(.165,.100,.135)*(np.clip(np.abs(N[:,1]),0,1)*.6+.5)[:,None]+V(.02,.03,.06)*np.clip((P[:,1]-50)/10,0,1)[:,None]
cuire(None,2.7,12.,110.,voute_)
for n,t in(('herse',HER),('levier',LEV),('electro',ELE),('electro_lueur',ELL),('chariot',CHA)):libre(n,endroit(t.fini()))
ranger('plafonds',46,.9)
exec(open('outils/plafonds_scene.py').read())
