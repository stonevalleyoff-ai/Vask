"""Fabrique le Trône du Géant, au sommet du canyon : un escalier à sa taille, puis une arène au-dessus des nuages, devant son siège.
Usage : python3 outils/geant_pieces.py et python3 outils/trone_pieces.py, chacun suivi de portes_range.gd (voir ces fichiers), puis python3 outils/trone.py, puis
  godot -s outils/vers_godot.gd -- /tmp/trone.json /tmp/trone.bin scenes/region/trone/     (sans --headless)
  godot --headless -s outils/habits.gd -- trone
Mêmes outils que les autres salles des Chutes (canyon_*.py). Le milieu de l'arène est en (0, 0, 0) ; le Géant est assis vers -z ; on arrive par +z, et par en bas (y = -26)."""
import sys,os,json,math,time,numpy as np
sys.path.insert(0,os.path.dirname(__file__));os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
from scipy.ndimage import map_coordinates
from skimage.measure import marching_cubes
import fast_simplification as fs
t0=time.time();R=np.random.default_rng(81)
PAS=.5;LO=np.array([-42.,-42.,-50.]);HI=np.array([42.,46.,80.])
EAU=-100.
ZONE='trone'
exec(open('outils/canyon_base.py').read())
SOLEIL=np.array([-.62,.60,.46]);SOLEIL/=np.linalg.norm(SOLEIL)              # le soir : il éclaire le Géant de côté
RAD=math.pi/180
MILIEU=lambda x:np.asarray(x,float)*0
# ------------------------------------------------------------------ le vide : une cuvette ronde ouverte sur le ciel, et la gorge de l'escalier
def plan_(x,z):
    x=np.asarray(x,float);z=np.asarray(z,float);r=np.hypot(x,(z+4.)*.94)-31.-(bruit2(x,z,15,6)-.5)*7.
    g=np.maximum(np.abs(x-.0)-12.-(bruit2(x*0,z,13,5)-.5)*2.4,np.maximum(12.-z,z-61.));return smin(r,g,3.)
def evase(y):return .16*np.maximum(y+8,0)
P2=plan_(x2,z2);r2=np.hypot(x2,z2);a2=np.degrees(np.arctan2(-z2,x2))%360;MN=P2[:,None,:]
sol=np.full_like(x2,-60.)
bord=-3.+(bruit2(x2,z2,17,9)-.5)*26.+26.*lis(-20,-44,z2)*lis(34,10,np.abs(x2))*0+8.*lis(20.,40.,z2)-9.*lis(18.,40.,np.abs(x2))*lis(14,-10,z2)-34.*lis(33.,41.,np.abs(x2)+(bruit2(x2,z2,9,12)-.5)*9.)-34.*lis(-44.,-50.,z2)-7.*lis(66.,80.,z2)+(11.-6.*lis(48.,70.,z2))*lis(12.,15.,np.abs(x2))*lis(27.,20.,np.abs(x2))*lis(11.,17.,z2);poids=np.ones_like(x2)*.8
mur0=P2[:,None,:]-evase(Y);CALME=.4
exec(open('outils/canyon_parois.py').read())
del CALME;D=D.astype('f4')
exec(open('outils/canyon_rond.py').read())
def lit0(p):return float(map_coordinates(D,((np.asarray(p,float)-LO)/PAS)[:,None],order=1,mode='nearest')[0])
def pave_(x0,x1,y0,y1,z0,z1,k=.35,arr=.5,signe=1):
    """une masse de pierre taillée (ou un vide, signe -1), coins ronds"""
    c=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2);h=((x1-x0)/2,(y1-y0)/2,(z1-z0)/2);sl=coin(c,h,1.5);q=[np.abs(X[sl]-c[0])-(h[0]-arr),np.abs(Y[sl]-c[1])-(h[1]-arr),np.abs(Z[sl]-c[2])-(h[2]-arr)];m=np.maximum(np.maximum(q[0],q[1]),q[2])
    v=arr-(np.sqrt(sum(np.maximum(a,0)**2 for a in q))+np.minimum(m,0));D[sl]=(smax(D[sl],v,k) if signe>0 else smin(D[sl],-v,k))
# ------------------------------------------------------------------ l'escalier : cinq marches de 5,20 m. À gauche, une faille sans fond court tout du long
H_M=5.2;YS_=[-26.+H_M*i for i in range(6)];ZS_=[62.,50.,43.,36.,29.,22.];ZF=14.4;XG,XD=-7.2,16.
for i in range(6):
    z1=ZS_[i]+(8. if i==0 else 1.5);z0=ZF;pave_(XG if i else -14.,XD,-60.,YS_[i],z0,min(z1,ZS_[i]+.0 if i else 70.),.25,.35)
# la faille reste ouverte ; la gorge au-dessus des marches aussi
sl=coin((-10.6,-20.,33.),(3.4,40.,18.4),.5);D[sl]=np.minimum(D[sl],-np.minimum(np.minimum(3.2-np.abs(X[sl]+10.5),18.4-np.abs(Z[sl]-32.6)),42.))
for i in range(6):
    z1=ZS_[i];z0=ZS_[i+1] if i<5 else ZF-1.;sl=coin((2.4,YS_[i]+6.,(z0+z1)/2),(9.6,6.,(z1-z0)/2),.5);D[sl]=np.minimum(D[sl],-np.minimum(np.minimum(9.3-np.abs(X[sl]-2.4)-(bruit2(X[sl],Z[sl],4.,40)-.5)*1.2,Y[sl]-YS_[i]),np.minimum(12.-(Y[sl]-YS_[i]),(z1-z0)/2+.6-np.abs(Z[sl]-(z0+z1)/2))))
# la marche du bas est fendue : on monte par ses éboulis
sl=coin((8.6,-23.4,50.6),(2.2,3.4,3.2),.5)
for j,(z,y) in enumerate(((52.6,-24.3),(50.9,-22.6))):pave_(6.6,10.8,-30.,y,z-1.1,z+1.1,.2,.4)
ARR=[np.array(p) for p in((3.4,-26.,76.),(2.6,-26.,70.),(.6,-26.,64.),(0.,-26.,59.))];couloir(ARR,4.2,5.)
# ------------------------------------------------------------------ le Trône : le siège, les accoudoirs, le dossier percé d'un grand rond
pave_(-15.,15.,-60.,-11.4,-44.,-17.5,.8,1.2)
for s in(-1,1):pave_(min(s*10.6,s*17.),max(s*10.6,s*17.),-60.,-1.6,-42.,-13.6,.5,1.2)
YH,RH=15.4,6.4
sl=coin((0,2.,-38.5),(14.,40.,5.),1.5);b=np.minimum(np.minimum(13.-np.abs(X[sl]),3.9-np.abs(Z[sl]+38.6)),np.where(Y[sl]>YH,13.2-np.hypot(X[sl],Y[sl]-YH),99.));D[sl]=smax(D[sl],b+(bruit2(X[sl],Y[sl],5.,33)-.5)*.7,.6)
sl=coin((0,YH,-38.6),(RH,RH,6.),1.5);D[sl]=np.minimum(D[sl],np.hypot(X[sl],Y[sl]-YH)-RH)
YN=12.6;NI=np.array([9.3,YN,-36.6]);sl=coin(NI+(0,1.6,0),(3.2,3.2,3.4),.6);D[sl]=smin(D[sl],-np.minimum(np.minimum(2.5-np.abs(X[sl]-NI[0]),2.6-np.abs(Z[sl]-NI[2]+.2)),np.minimum(Y[sl]-YN,YN+3.-Y[sl])),.3)       # derrière sa tête, une niche : on y arrive par sa main
sl=coin((9.3,YN+1.6,-33.6),(1.6,2.2,2.6),.5);D[sl]=np.minimum(D[sl],-np.minimum(np.minimum(1.5-np.abs(X[sl]-9.3),2.4-np.abs(Z[sl]+33.6)),np.minimum(Y[sl]-YN,YN+2.7-Y[sl])))
sl=coin((5.4,YN+1.7,-37.),(3.,1.8,1.3),.5);D[sl]=np.minimum(D[sl],-np.minimum(np.minimum(3.-np.abs(X[sl]-5.4),1.1-np.abs(Z[sl]+37.)),np.minimum(Y[sl]-YN,YN+2.5-Y[sl])))                                                # et de la niche, on passe dans le grand rond
for s in(-1,1):          # deux grandes cornes de pierre, de part et d'autre
    for k in range(9):t=k/8;roc((s*(15.4+5.*math.sin(t*2.2)),2.+t*30.,-37.5-3.*t),(3.2*(1-.72*t),3.6,2.8*(1-.65*t)),1.)
# le pilier qui porte l'arène
sl=coin((0,-32.,0),(7.,28.,7.),2.);D[sl]=smax(D[sl],np.minimum(4.4+1.2*np.cos(Y[sl]*.25)+(bruit2(np.arctan2(X[sl],Z[sl])*5.,Y[sl],3.5,34)-.5)*1.6-np.hypot(X[sl],Z[sl]),-4.4-Y[sl]),.6)
# des aiguilles, autour de la cuvette
for x,z,r_,h in((-27.,6.,3.6,8.),(28.,2.,4.,3.),(-26.,-22.,3.4,17.),(29.,-20.,3.6,20.),(22.,16.,3.,-3.),(-20.,17.,3.,2.)):          # des crocs de roche : larges au pied, pointus, penchés vers le dehors
    lx_,lz_=x/math.hypot(x,z),z/math.hypot(x,z)
    for k in range(14):t=k/13;w=(1.-t)**.8;roc((x+lx_*5.*t*t+math.sin(t*7+x)*.5,-42.+t*(h+42.),z+lz_*5.*t*t),(r_*1.5*w+.22,3.4,r_*(1.0+.5*math.sin(x))*w+.22),.7,t*.7+x)
NICHES=[];SUSPENDUS=[];BLOCS=[];PAS_=[]
def au_sol(p,h=2.6):return (*(np.array(p,float)+(0,h,0)),)
LAMPES=[(*au_sol(ARR[1],3.6),1.3,8.,1),(8.8,-17.6,46.,.9,7.,1),(9.4,-12.2,39.,.9,7.,0),(9.6,-7.,32.,.9,7.,1),(9.6,-1.8,25.,.9,7.,0),(9.2,3.6,17.,.9,7.,1),(*au_sol(NI,2.4),1.1,6.,1)]
def humide(P):
    x,y,z=P[:,0],P[:,1],P[:,2];r=np.hypot(x,z);return np.clip(.34+.30*lis(20.,30.,r)*lis(-20.,0.,y)+.22*(np.abs(x+7.2)<1.6)+.25*(z>14)*(np.abs(x-9.)<3.),0,1)
def frais(P):return np.zeros(len(P))
CIEL=44.;TRIANGLES=64000;VERT_HAUT=.34;VERT_OMBRE=.45
def MORCEAUX(P):return np.where(P[:,2]>14.,np.where(P[:,2]>36.,0,1),np.where(P[:,2]<-16.,np.where(P[:,1]>-6.,2,3),np.where(P[:,0]<0,4,5)))
DEDANS=dict(taille=(2.4, 1.5, 2.4),creux=.36,bord=.30,triangles=70000,loin=lambda v:(v[:,1]<-30.)|((v[:,0]<LO[0]+1.2)|(v[:,0]>HI[0]-1.2)|(v[:,2]<LO[2]+1.2)|(v[:,2]>HI[2]-1.2)),lampes=[(x,y,z,f*1.5,r*.68) for x,y,z,f,r,v in LAMPES])          # les murs des pièces : outils/canyon_dedans.py
LUEUR_MIN=lambda P:.16+sum(f*np.exp(-(np.linalg.norm(P-np.array([x,y,z]),axis=1)/r)**2) for x,y,z,f,r,v in LAMPES)
_peau=open('outils/canyon_peau.py').read();a_='D[[0,-1]]=3;D[:,0]=3;D[:,:,[0,-1]]=3';assert _peau.count(a_)==1
exec(_peau.replace(a_,'D[:,:,[0,-1]]=np.where(D[:,:,[0,-1]]>0,3,D[:,:,[0,-1]]);D[[0,-1]]=np.where(D[[0,-1]]>0,3,D[[0,-1]])').replace("(lit(mur0,v)>11)&(v[:,1]>30)","(v[:,1]<-30.)|((v[:,0]<LO[0]+1.2)|(v[:,0]>HI[0]-1.2)|(v[:,2]<LO[2]+1.2)|(v[:,2]>HI[2]-1.2))"))
import grottes_flore as _FL
if not hasattr(_FL.M,'_tour'):
    _FL.M._tour=_FL.M.tour
    def _tour(s,*a,**k):q=len(s.f);_FL.M._tour(s,*a,**k);s.f[q:]=[(x,z,y) for x,y,z in s.f[q:]]
    _FL.M.tour=_tour
def PAVE(P):
    x,y,z=P[:,0],P[:,1],P[:,2];g=np.random.default_rng(1).random(len(P));return (np.hypot(x,z)<8.)|(y<-24.)&(z>60.)|(np.linalg.norm(P-NI,axis=1)<3.6)|((z>14)&(z<62)&(x>-6.4)&(x<8.4)&(g<.72))
M_JONC=lambda P:P[:,1]>99;M_ARBRE=lambda P:P[:,2]<60.;M_SOUCHE=lambda P:P[:,1]>99;M_PEND=lambda P:(P[:,1]>-24)&(np.linalg.norm(P-NI,axis=1)>5.);M_NID=lambda P:P[:,1]>99;DENSITE=.72;LIANES=1.;CASE=(28.,24.)
exec(open('outils/canyon_flore.py').read())
PORTEE.update(herbe=28,fleur=26,caillou=26,coussin=40,fougere=36,pendante=46,liane=80,buisson=60,arbuste=130)
VOLEE=[]
print('semis',{n:sum(c for p,c in SEMES.values() if p==n) for n in PORTEE},'triangles de plantes',sum(TRI[p]*c for p,c in SEMES.values()))
json.dump({'maillages':MA,'semis':SE},open('/tmp/trone.json','w'));open('/tmp/trone.bin','wb').write(BIN)
print('rangé',len(MA),'maillages',len(SE),'semis',round(time.time()-t0,1))
if not os.environ.get('SANS_SCENE'):exec(open('outils/trone_scene.py').read())
