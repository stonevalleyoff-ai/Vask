"""Fabrique l'Observatoire brisé, en haut de la falaise du camp : la paroi minée qu'on escalade pendant qu'elle saute, le parvis, la salle des lentilles
sous sa coupole crevée, le planétarium dessous, et le Seuil.
Usage : python3 outils/observatoire_pieces.py, puis  godot --headless -s outils/portes_range.gd -- observatoire_pieces observatoire_pieces , puis  python3 outils/observatoire.py , puis
  godot -s outils/vers_godot.gd -- /tmp/observatoire.json /tmp/observatoire.bin scenes/region/observatoire/     (sans --headless)
  godot --headless -s outils/habits.gd -- observatoire
Mêmes outils que les Chutes (canyon_*.py), avec une autre matière : shaders/verre_noir.gdshader. Le pied de la grimpée est en y = 0, douze mètres au-dessus du camp ;
la falaise regarde vers +z ; le parvis est en y = 44 ; l'axe de la grande salle passe en (0, ., -30)."""
import sys,os,json,math,time,numpy as np
sys.path.insert(0,os.path.dirname(__file__));os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
import fast_simplification as fs
t0=time.time();R=np.random.default_rng(57)
PAS=.5;LO=np.array([-31.,-15.,-53.]);HI=np.array([43.,72.,27.])
EAU=-100.
ZONE='observatoire'
exec(open('outils/canyon_base.py').read())
SOLEIL=np.array([-.4156,.7071,.5721]);SOLEIL/=np.linalg.norm(SOLEIL)          # la même lumière que dans les Dunes
RAD=math.pi/180;YP,YL,YB=44.,46.,28.                                           # le parvis, la grande salle, le planétarium
MILIEU=lambda x:np.asarray(x,float)*0+20.
AX=np.array([0.,0.,-30.])
def pol(a,r,y=0.):return np.array([AX[0]+r*math.cos(a*RAD),y,AX[2]-r*math.sin(a*RAD)])
# ------------------------------------------------------------------ la falaise : une grande encoche ouverte vers le camp, deux flancs qui avancent
r2=np.hypot(x2-AX[0],z2-AX[2]);a2=np.degrees(np.arctan2(-(z2-AX[2]),x2-AX[0]))%360
zf=15.*lis(17.5,21.5,np.abs(x2))+(bruit2(x2,z2*0,9.,3)-.5)*3.*lis(17.,22.,np.abs(x2))
mur0=zf[:,None,:]-Z+7.*lis(-3.,-14.,Y)-np.maximum(Y-30.,0)*.10*lis(17.,22.,np.abs(X))
MN=-mur0
# des éclats : chaque cassure est un plan penché, tiré au sort
g_=np.random.default_rng(12);nb=520;S_=g_.uniform(LO,HI,(nb,3))*np.array([1.,1.,1.]);dirs=g_.normal(size=(nb,3))*np.array([1.,.7,.25]);dirs/=np.linalg.norm(dirs,axis=1,keepdims=True);h_=g_.uniform(-.9,1.3,nb)
P_=np.stack([X.ravel(),Y.ravel(),Z.ravel()*.35],1).astype('f4');_,i_=cKDTree(S_*np.array([1,1,.35])).query(P_,workers=2);q_=np.stack([X.ravel(),Y.ravel(),Z.ravel()],1)-S_[i_]
ecl=((q_*dirs[i_]).sum(1)*.30+h_[i_]).reshape(X.shape).astype('f4');del P_,q_,i_
haut_=YP+(bruit2(x2,z2,11,5)-.5)*2.4*lis(21.,25.,np.abs(x2))+(2.2*lis(-14.,-24.,z2)+(bruit2(x2,z2,7,8)-.5)*5.)*lis(17.5,22.,r2)*lis(-13.,-19.,z2)
D=np.minimum(mur0+np.clip(ecl,-2.2,np.where(np.abs(X)<17.3,.35,2.4)),haut_[:,None,:]-Y).astype('f4')          # dans l'encoche, les éclats rentrent : rien ne dépasse sur le chemin
sol=np.full_like(x2,-60.);bord=haut_;poids=np.ones_like(x2)
_parois=open('outils/canyon_parois.py').read();exec(_parois[_parois.index('def coin('):])
exec(open('outils/canyon_rond.py').read())
def pave_(x0,x1,y0,y1,z0,z1,k=.35,arr=.4,signe=1):
    c=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2);h=((x1-x0)/2,(y1-y0)/2,(z1-z0)/2);sl=coin(c,h,1.5);q=[np.abs(X[sl]-c[0])-(h[0]-arr),np.abs(Y[sl]-c[1])-(h[1]-arr),np.abs(Z[sl]-c[2])-(h[2]-arr)];m=np.maximum(np.maximum(q[0],q[1]),q[2])
    v=arr-(np.sqrt(sum(np.maximum(a,0)**2 for a in q))+np.minimum(m,0));D[sl]=(smax(D[sl],v,k) if signe>0 else smin(D[sl],-v,k))
def degage(x0,x1,y0,y1,z0,z1):
    """on ouvre l'air au-dessus d'une corniche, jusqu'au vide"""
    sl=coin(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),((x1-x0)/2,(y1-y0)/2,(z1-z0)/2),.5);q=np.minimum(np.minimum(X[sl]-x0,x1-X[sl]),np.minimum(np.minimum(Y[sl]-y0,y1-Y[sl]),np.minimum(Z[sl]-z0,z1-Z[sl])));D[sl]=smin(D[sl],-q,.3)
# --- les corniches qui restent dans la roche. Celles qui tombent sont des pièces à part (outils/observatoire_scene.py)
# nom : x0, x1, y, z1 (le bord côté vide), haut d'air dégagé
FIXES=dict(P1c=(13.2,17.8,4.6,6.,5.),P2=(-6.6,6.,10.4,5.6,5.6),P3=(-17.8,-6.4,17.6,5.6,4.6),P4b=(12.6,17.8,25.6,6.,5.),P4c=(-4.6,1.4,33.4,5.4,5.),P5=(-1.,7.5,41.6,4.2,3.2))
for n_,(x0,x1,y,z1,h) in FIXES.items():
    pave_(x0,x1,y-(2.2 if n_!='P5' else 1.6),y,-3.,z1,.3,.3);degage(x0,x1,y,y+h,.4,z1+3.)
pave_(-6.6,-6.0,10.4,17.6,-1.,4.6,.25,.2)                                      # la face de la corniche du haut ferme la cheminée
degage(-7.5,2.,0.,7.,.5,8.)                                                    # la longue paroi : le mur doré est posé devant (z = 0,5)
degage(-17.5,-7.,0.,6.,.4,9.);pave_(-18.6,-15.4,-4.,0.,-3.,5.6,.3,.3);couloir([(-16.4,0.,2.6),(-22.4,0.,2.6)],4.4,4.8)          # la cage de l'ascenseur
pave_(-3.,7.,YP-1.2,YP-.0,-3.,.6,.3,.3)
# l'abri du guetteur : une poche dans le flanc gauche, au bout de la corniche
BIV=np.array([-22.6,17.6,2.6]);
def pave_salle(c,rx,rz,y0,y1,k=.5):
    sl=coin((c[0],(y0+y1)/2,c[2]),(rx,(y1-y0)/2,rz),1.);e=(1-np.hypot((X[sl]-c[0])/rx,(Z[sl]-c[2])/rz))*min(rx,rz);t=np.clip((Y[sl]-y0)/(y1-y0),0,1);D[sl]=smin(D[sl],-np.minimum(np.minimum(e-.9*np.maximum(t-.55,0)*2.,Y[sl]-y0),y1-Y[sl]),k)
couloir([(-16.2,17.6,2.4),(-19.4,17.6,2.4),(-21.6,17.6,2.6)],2.2,2.5);pave_salle(BIV,3.5,3.3,17.6,20.9)
# ------------------------------------------------------------------ le parvis, et le bâtiment des Oumé
pave_(-20.,20.,YP-3.,YP,-14.4,-.3,.4,.4);degage(-20.5,20.5,YP,YP+20.,-15.,1.)
RI,RE_,YD=13.,15.4,52.                                                         # le rayon dedans, dehors, et la hauteur où la coupole commence
s=etage_(YP-4,72.);q=np.stack([np.broadcast_to(r2[:,None,:],D[:,s].shape),Y[:,s]]);rs=np.sqrt(q[0]**2+(q[1]-YD)**2)
tour_=np.minimum(RE_-q[0],YD+.2-q[1]);dome_=np.where(q[1]>YD-.2,RE_-.5-rs,-9.)
# la coupole est crevée : une grande morsure, du côté de l'étoile
m_=np.stack([X[:,s]-AX[0],Y[:,s]-YD,Z[:,s]-AX[2]]);bite=10.8-np.sqrt(((m_-(SOLEIL*15.2)[:,None,None,None])**2).sum(0))+(bruit3(3.4,61)[:,s]-.5)*3.6+(bruit3(1.6,62)[:,s]-.5)*1.2
bite=np.maximum(bite,np.minimum((31.-np.abs(ecart(233.)))[:,None,:]*RAD*13.+(bruit3(2.4,63)[:,s]-.5)*2.6*lis(53.,56.,Y[:,s]),np.minimum(Y[:,s]-YD-.0,64.-Y[:,s])))          # au pied de la brèche, le haut du mur : on y marche
bati=np.maximum(tour_,np.minimum(dome_,-bite));D[:,s]=np.maximum(D[:,s],np.where(q[1]>YP-3.5,bati,-9.))
vide_=np.where(q[1]<YD,RI-q[0],RI-rs);vide_=np.minimum(vide_,q[1]-YL);D[:,s]=np.minimum(D[:,s],-vide_)
# on dégage tout autour du bâtiment, côté est et ouest
del q,rs,tour_,dome_,m_,vide_
# les nervures de la coupole, par dedans, et une corniche au pied
def arc_(a,r0,r1,y0,y1,l,signe=1,k=.15,arr=.1):boite(signe,a,r0,r1,y0,y1,l,0.,arr,k)
RAD_=RAD
_b=boite
def boite_ax(signe,a,r0,r1,y0,y1,l,t=0.,arr=0.,k=.3):
    """comme boite, mais autour de l'axe de la grande salle"""
    rm=(r0+r1)/2;h=np.array([(r1-r0)/2,(y1-y0)/2,l/2]);c,s_=math.cos(a*RAD),-math.sin(a*RAD);T=(-math.sin(a*RAD),-math.cos(a*RAD));o=np.array([AX[0]+rm*c+t*T[0],(y0+y1)/2,AX[2]+rm*s_+t*T[1]])
    e=math.hypot(h[0],h[2]);sl=coin(o,(e,h[1],e),1.5);dx,dz=X[sl]-o[0],Z[sl]-o[2]
    q=[np.abs(dx*c+dz*s_)-(h[0]-arr),np.abs(Y[sl]-o[1])-(h[1]-arr),np.abs(dx*T[0]+dz*T[1])-(h[2]-arr)];m=np.maximum(np.maximum(q[0],q[1]),q[2])
    v=-m if not arr else arr-(np.sqrt(sum(np.maximum(x,0)**2 for x in q))+np.minimum(m,0))
    D[sl]=(smax(D[sl],v,k) if k else np.maximum(D[sl],v)) if signe>0 else (smin(D[sl],-v,k) if k else np.minimum(D[sl],-v))
def balcon(a0,a1,y,r0=10.5,ep=.55):
    s=etage_(y-1.6,y+.6);am=(a0+a1)/2;d=(a1-a0)/2-np.abs(ecart(am));b=np.minimum(np.minimum(r2-r0,RI+.6-r2),d*RAD*r2)[:,None,:];v=np.minimum(np.minimum(b,y-Y[:,s]),Y[:,s]-(y-ep-np.clip(.9*(np.broadcast_to(r2[:,None,:],D[:,s].shape)-r0)/2.5,0,.9)));D[:,s]=np.maximum(D[:,s],v)
B1=(28.,64.,48.4);B0=(88.,122.,54.2);B2=(164.,208.,55.);B3=(300.,342.,51.);BALCONS=(B1,B0,B2,B3)
for b_ in BALCONS:balcon(*b_,r0=9.8 if b_ is B2 else 10.5)
# la porte, son perron
boite_ax(-1,270.,11.,18.5,YL,YL+4.4,4.2,0.,.2,.2)
sl=coin((0.,YL+4.4,-15.),(2.2,2.2,3.6),.6);D[sl]=np.minimum(D[sl],-np.minimum(2.1-np.hypot(X[sl],Y[sl]-YL-4.2),3.8-np.abs(Z[sl]+15.)))
pave_(-4.4,4.4,YP-1.,YL-.0,-17.,-12.9,.2,.2)
for k in range(3):pave_(-4.4-.0*k,4.4,YP-1.,YL-.62*(k+1)+.0,-13.4,-12.4+.62*k,.12,.12)
# la tourelle de l'astronome, collée à l'ouest : on y entre par le balcon du haut
TOU=pol(174.,18.6);TOU[1]=55.
sl=coin((TOU[0],52.,TOU[2]),(4.6,10.,4.6),1.5);rt=np.hypot(X[sl]-TOU[0],Z[sl]-TOU[2]);D[sl]=np.maximum(D[sl],np.where(Y[sl]<59.2,4.3-rt,4.3-np.sqrt(rt**2+(Y[sl]-59.2)**2)));D[sl]=np.minimum(D[sl],-np.minimum(np.where(Y[sl]<58.6,3.3-rt,3.3-np.sqrt(rt**2+(Y[sl]-58.6)**2)),Y[sl]-55.))
boite_ax(-1,174.,12.,17.,55.,57.6,1.5,0.,.15,.15)
for a in(174.,117.,237.):                                                      # ses trois fenêtres rondes
    c_=TOU+np.array([math.cos(a*RAD)*3.8,2.2,-math.sin(a*RAD)*3.8]);sl=coin(c_,(1.4,1.,1.4),.6);w=np.array([math.cos(a*RAD),0,-math.sin(a*RAD)]);u=(X[sl]-c_[0])*w[0]+(Z[sl]-c_[2])*w[2];t=np.sqrt(np.maximum((X[sl]-c_[0])**2+(Y[sl]-c_[1])**2+(Z[sl]-c_[2])**2-u**2,0));D[sl]=np.minimum(D[sl],-np.minimum(.62-t,1.1-np.abs(u)))
pave_(TOU[0]-1.3,TOU[0]+1.3,62.4,63.6,TOU[2]-1.3,TOU[2]+1.3,.3,.2)                # le toit de la tourelle est plat : on s'y tient
# ------------------------------------------------------------------ dessous : le puits de lumière, le planétarium, le contrepoids, la réserve
RB=10.5
s=etage_(YB-1,41.);rb=np.broadcast_to(r2[:,None,:],D[:,s].shape);v=np.minimum(np.where(Y[:,s]<YB+5.,RB-rb,(1-np.sqrt((rb/RB)**2+((Y[:,s]-YB-5.)/6.6)**2))*6.6),Y[:,s]-YB);D[:,s]=np.minimum(D[:,s],-v)
s=etage_(37.,YL+1.);D[:,s]=np.minimum(D[:,s],-np.minimum(2.1-np.broadcast_to(r2[:,None,:],D[:,s].shape),YL+1.-Y[:,s]))
CTP=pol(128.,7.4,20.4)                                                         # le contrepoids : une fosse sous le planétarium, où l'on descend par un trou au pied du mur
pave_salle(CTP,4.2,4.2,20.4,25.4,.4);TR_=pol(128.,9.1);sl=coin((TR_[0],26.4,TR_[2]),(1.,3.,1.),.5);D[sl]=np.minimum(D[sl],-np.minimum(np.maximum(np.abs(X[sl]-TR_[0]),np.abs(Z[sl]-TR_[2]))*-1+.95,2.6-np.abs(Y[sl]-26.4)))
RES=np.array([0.,YB,-46.]);pave_(-4.4,4.4,YB,YB+3.8,-49.+.4,-43.4,.3,.4,-1);pave_(-1.7,1.7,YB+1.1,YB+2.9,-44.,-40.,.15,.15,-1)       # la réserve aux lentilles : on la voit par une fenêtre, on n'y entre pas à pied
# la crevasse et le Seuil : deux corniches, seize mètres de vide, et l'autre bord plus haut
XN,XF=16.6,33.2;YF_=33.6
couloir([pol(0.,9.8,YB),(13.4,YB,-30.),(15.4,YB,-30.)],3.2,3.6)
sl=coin((27.4,32.,-30.),(12.6,13.,8.4),1.);ex=1-np.sqrt(((X[sl]-27.4)/13.2)**4+((Z[sl]+30.)/8.2)**4);D[sl]=smin(D[sl],-np.minimum(np.minimum(ex*8.2+(bruit3(4.,71)[sl]-.5)*2.2,Y[sl]-8.),40.6-Y[sl]+(bruit3(4.,72)[sl]-.5)*1.6),.5)
pave_(14.2,18.,YB-.2,YB+6.4,-37.8,-22.2,.2,.5,-1);pave_(XF,39.,YF_-.2,YF_+6.6,-38.7,-21.5,.2,.5,-1);pave_(12.6,XN+.4,YB-3.,YB,-37.8,-22.2,.25,.3);pave_(XF,42.,YB-6.,YF_,-38.6,-21.6,.3,.4)
pave_(12.9,14.2,YB-1.,YB+6.,-37.8,-32.4,.2,.2);pave_(39.0,43.,YF_-1.,YF_+6.6,-38.8,-21.2,.25,.2)               # les murs droits qui portent la pierre claire
# derrière chaque pierre claire, un creux : un corps qui traverse un passage y entre un peu avant de ressortir ailleurs
for x0,x1,y,z0,z1 in((13.1,14.6,YB,-37.4,-32.8),(38.7,40.2,YF_,-29.1,-23.7),(-2.3,2.3,YB,-49.7,-48.2)):pave_(x0,x1,y-.0,y+3.5,z0,z1,.1,.1,-1)
# ------------------------------------------------------------------ l'escalier des veilleurs : du planétarium au parvis
ESC=trace_([pol(214.,9.6,YB),pol(214.,12.4,YB),pol(222.,14.6,YB+1.6),pol(236.,16.,YB+5.),pol(247.,17.6,YB+8.4),pol(243.,21.,YB+11.4),pol(233.,22.,YB+13.8),(-14.6,YP-.0,-10.4),(-13.6,YP,-8.6)],1.2)
couloir(ESC,2.3,3.,3.)
# ------------------------------------------------------------------ la descente : une vis de verre dans le flanc est, du parvis au pied de la falaise
def ronde_(cx,cz,r,a0,a1,y0,y1,n):return [(cx+r*math.cos(a*RAD),y,cz-r*math.sin(a*RAD)) for a,y in zip(np.linspace(a0,a1,n),np.linspace(y0,y1,n))]
VIS_=[(20.4,YP,-5.4),(24.4,YP-.8,-5.2)]+ronde_(30.4,4.,8.4,118.,-690.,YP-3.4,-7.2,28)+[(33.,-9.4,15.6),(31.,-10.2,19.)]
VIS_=trace_(VIS_,1.)
for a,b in zip(VIS_[8:-9],VIS_[9:-8]):                                         # la falaise se renfle autour de la vis : deux mètres de roche au moins entre la glissade et le vide
    c=(a+b)/2;sl=coin((c[0],c[1]+1.6,c[2]),(3.6,3.6,3.6),.8);d=np.hypot(X[sl]-c[0],Z[sl]-c[2]);u=np.abs(Y[sl]-c[1]-1.6)
    D[sl]=np.maximum(D[sl],np.minimum(np.minimum(3.75-d,(4.3-u)*.8),YP-1.6-Y[sl])+(bruit3(3.,73)[sl]-.5)*1.1)
couloir(VIS_,3.6,3.7,2.);coulee(VIS_,3.2)
pave_(14.,20.8,YP-2.,YP,-8.,-2.6,.2,.3)
for a,y in((20.,31.),(300.,21.),(330.,8.)):                                    # des trous dans la paroi : on voit passer les Dunes
    c_=np.array([30.4+11.4*math.cos(a*RAD),y,4.-11.4*math.sin(a*RAD)]);vide(c_,(2.4,1.8,2.4),.5)
print('creusé',round(time.time()-t0,1))
# ------------------------------------------------------------------ des aiguilles de verre sur le plateau, et des éclats au pied
for x,z,r_,h in((-25.,-20.,2.6,17.),(-27.,-34.,3.,11.),(22.,-19.,2.2,13.),(26.,-30.,2.8,19.),(20.,-43.,2.6,12.),(-19.,-46.,3.,15.),(-24.,-8.,2.,8.),(37.,-10.,2.6,14.),(31.,-13.,1.8,7.)):
    for k in range(12):t=k/11;w=(1.-t)**.85;roc((x+math.sin(x)*3.*t*t,YP-2.+t*(h+2.),z+math.cos(x*1.7)*3.*t*t),(r_*w+.2,2.,r_*.75*w+.2),.4,x+t)
NICHES=[];SUSPENDUS=[];BLOCS=[];PAS_=[]
def au_sol(p,h=2.4):return (*(np.array(p,float)+(0,h,0)),)
LAMPES=[(-15.6,2.8,1.8,1.6,8.,1),(-3.,4.6,2.4,1.3,8.,0),(16.6,7.4,2.,1.5,7.,1),(3.,13.4,1.6,1.4,7.,1),(-4.,15.6,2.6,1.,5.,0),(-13.,20.4,1.8,1.4,7.,1),(16.4,28.2,2.,1.4,7.,1),(-2.,36.2,1.8,1.4,7.,1),(3.,43.2,1.4,1.2,6.,0)]
LAMPES+=[(*au_sol(BIV,1.9),1.4,5.,1)]
LAMPES+=[(*pol(a,11.9,YL+2.5),1.25,5.6,k%2) for k,a in enumerate((20.,64.,104.,140.,178.,216.,300.,340.))]+[(*pol((b[0]+b[1])/2+o,12.1,b[2]+2.7),1.2,5.,0) for b,o in((B1,-9.),(B0,0.),(B2,8.),(B3,9.))]+[(*(TOU+(0,2.3,0)),1.4,5.,1)]
LAMPES+=[(*pol(a,9.4,YB+2.6),1.2,5.2,k%2) for k,a in enumerate((32.,72.,108.,160.,196.,250.,290.,325.))]+[(*(CTP+(0,2.4,0)),1.3,5.5,1),(RES[0],YB+2.7,RES[2],1.3,5.,1)]
LAMPES+=[(14.6,YB+3.,-26.6,1.4,6.,1),(14.8,YB+3.4,-34.,1.3,6.,0),(37.6,YF_+3.4,-24.6,1.5,7.,1),(37.4,YF_+3.4,-35.6,1.5,7.,0),(25.,24.,-36.4,1.7,9.,0),(26.,30.,-23.6,1.7,9.,0),(20.6,34.,-36.2,1.5,8.,0),(30.6,37.,-24.,1.6,8.,0),(24.,13.,-30.,1.8,11.,0)]
LAMPES+=[(*(ESC[i]+(0,2.3,0)),1.1,5.,0) for i in range(3,len(ESC)-3,5)]+[(*(VIS_[i]+(0,2.7,0)),1.0,6.5,0) for i in range(8,len(VIS_)-4,9)]
def humide(P):return np.zeros(len(P))
def frais(P):
    """la pierre taillée des Oumé : le bâtiment, le planétarium, les murs clairs du Seuil"""
    x,y,z=P[:,0],P[:,1],P[:,2];r=np.hypot(x-AX[0],z-AX[2]);a=np.degrees(np.arctan2(-(z-AX[2]),x))%360
    f=(r<16.6)&(y>YP+.15)|(np.abs(x)<5.)&(y>YP+.12)&(z<-11.)&(z>-19.)|(r<RB+.9)&(y>YB-.6)&(y<41.)|(r<2.9)&(y>37)&(y<YL+.5)|(np.hypot(x-TOU[0],z-TOU[2])<4.9)&(y>YP+.15)
    f|=(np.abs(x)<5.2)&(z<-41.)&(y>YB-.6)&(y<33.)|(x<14.8)&(x>8.)&(np.abs(z+30.)<2.6)&(y>YB-.6)&(y<33.)|(x>12.)&(x<14.7)&(z<-32.)&(z>-38.4)&(y>YB-.4)&(y<YB+6.6)|(x>38.4)&(y>YF_-.4)&(y<YF_+7.2)&(z<-20.)
    f|=(np.abs(x)<20.6)&(y>YP-.5)&(y<YP+.6)&(z>-15.)&(z<.6)|(x>XF+.6)&(np.abs(y-YF_)<.5)&(z<-20.)&(z>-39.)|(x>12.)&(x<XN-.3)&(np.abs(y-YB)<.4)&(z<-22.)&(z>-38.)
    return f.astype(float)
CIEL=70.;TRIANGLES=62000
def MORCEAUX(P):
    """la roche en morceaux : 0 et 1 la falaise, 2 le dessus et le bâtiment, 3 la grande salle, 4 le planétarium, 5 la crevasse, 6 la vis, 7 l'escalier"""
    x,y,z=P[:,0],P[:,1],P[:,2];r=np.hypot(x-AX[0],z-AX[2]);rs=np.where(y>YD,np.sqrt(r**2+(y-YD)**2),r)
    o=np.where(y<18.,0,1);o=np.where((y>YP-1.)&((z<.8)|(np.abs(x)>19.)),2,o);o=np.where((y>YL-.3)&(rs<RI+.9)&(r<14.),3,o)
    dsc=np.min(np.stack([np.hypot(x-p[0],z-p[2])+4.*np.maximum(np.abs(y-p[1]-1.8)-2.4,0) for p in ESC[2:-3:3]]),0)<2.3
    dv=np.min(np.stack([np.hypot(x-p[0],z-p[2])+4.*np.maximum(np.abs(y-p[1]-1.8)-2.6,0) for p in VIS_[4:-3:3]]),0)<3.1
    o=np.where((x>19.)&dv,6,o);o=np.where((y<YL-.2)&(y>18.)&(z<-17.)&(x<12.8),4,o);o=np.where((x>12.8)&(y<42.)&(z<-19.),5,o);o=np.where((z<-6.)&(x<-3.)&(y<YP-.5)&dsc,7,o);return o
def dehors_(P,Nn):
    """la falaise à l'air libre : elle garde ses grands éclats, même sous un surplomb"""
    x,y,z=P[:,0],P[:,1],P[:,2];vis=(cKDTree(VIS_+np.array([0,1.7,0])).query(P)[0]<2.95)&(x>21.);biv=(x<-17.3)&(y>17.2)&(y<21.4);cage=(x<-17.6)&(y<5.2)&(y>-.6);return (((z>-2.)|(y>YP+.4)&(np.hypot(x,z+30.)>14.6))&~vis&~biv&~cage).astype(float)
DEDANS=dict(lisse=dehors_,taille=(2.6,1.7,2.6),creux=.34,bord=.26,triangles=88000,maille=2.0,plafond=26.,piece=16.,libre=lambda P:frais(P)>.5,loin=lambda v:(v[:,1]<LO[1]+1.2)|(v[:,0]<LO[0]+1.2)|(v[:,0]>HI[0]-1.2)|(v[:,2]<LO[2]+1.2)|(v[:,2]>HI[2]-1.2),lampes=[(x,y,z,f*1.25,r*.80) for x,y,z,f,r,v in LAMPES])          # les murs des pièces : outils/canyon_dedans.py
LUEUR_MIN=lambda P:np.full(len(P),.12)
_peau=open('outils/canyon_peau.py').read();a_='D[[0,-1]]=3;D[:,0]=3;D[:,:,[0,-1]]=3';assert _peau.count(a_)==1
exec(_peau.replace(a_,'pass').replace("(lit(mur0,v)>11)&(v[:,1]>30)","DEDANS['loin'](v)"))
ranger_coulees()
SEMES={};VOLEE=[];MODELES={}
json.dump({'maillages':MA,'semis':SE},open('/tmp/observatoire.json','w'));open('/tmp/observatoire.bin','wb').write(BIN)
np.save('/tmp/observatoire_D.npy',D);print('rangé',len(MA),'maillages',{n:e['nf'] for n,e in MA.items()},round(time.time()-t0,1))
if not os.environ.get('SANS_SCENE'):exec(open('outils/observatoire_scene.py').read())
