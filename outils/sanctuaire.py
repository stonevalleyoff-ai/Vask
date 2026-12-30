"""Fabrique le sanctuaire de l'Ancre, quatrième salle des Chutes suspendues : taillé dans la roche, derrière la grande chute des Bassins.
Usage : python3 outils/sanctuaire.py   (depuis la racine du projet), puis
  godot -s outils/vers_godot.gd -- /tmp/sanctuaire.json /tmp/sanctuaire.bin scenes/region/sanctuaire/     (sans --headless)
  godot --headless -s outils/habits.gd -- sanctuaire
Mêmes outils que les autres salles des Chutes (canyon_*.py), mais à l'envers : ici tout est roche, et on creuse les salles dedans.
Repère : on entre par l'est (x = 18) et on avance vers l'ouest. La nef, puis la rotonde et son terminal ; au fond, en hauteur, le balcon du Seuil."""
import sys,os,json,math,time,numpy as np
sys.path.insert(0,os.path.dirname(__file__));os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
from scipy.ndimage import map_coordinates
from skimage.measure import marching_cubes
import fast_simplification as fs
t0=time.time();R=np.random.default_rng(61)
PAS=1.;LO=np.array([-76.,-8.,-38.]);HI=np.array([28.,44.,28.])
EAU=-.3                                                                 # l'eau de la douve, autour du terminal
ZONE='sanctuaire'
exec(open('outils/canyon_base.py').read())
# ------------------------------------------------------------------ un bloc de roche plein
MILIEU=lambda x:0.
bord=np.full_like(x2,70.);sol=np.full_like(x2,70.);poids=np.ones_like(x2);mur0=np.full(X.shape,-40.)
exec(open('outils/canyon_parois.py').read())
# ------------------------------------------------------------------ ce qu'on creuse
def boite(x0,x1,y0,y1,z0,z1,k=.8):
    global D
    D=smin(D,-np.minimum(np.minimum(np.minimum(X-x0,x1-X),np.minimum(Y-y0,y1-Y)),np.minimum(Z-z0,z1-Z)),k)
def plancher(x0,x1,z0,z1,y):
    """un sol bien plat, à la hauteur y, dans ce rectangle"""
    sl=coin(((x0+x1)/2,y,(z0+z1)/2),((x1-x0)/2,2.,(z1-z0)/2),0.);D[sl]=np.maximum(D[sl],y-Y[sl])
def puits_de_jour(P,r,t0_):
    """un trou dans la montagne, dans l'axe de l'étoile : le soleil tombe en P"""
    for t in np.arange(t0_,70.,1.4):
        c=np.array(P,float)+SOLEIL*t
        if c[1]>HI[1]+3:break
        vide(tuple(c),(r,r,r),.6)
XC,RC=-44.,16.                                                          # la rotonde : son centre et son rayon
rr_=np.hypot(X-XC,Z)
boite(8.,24.,0.,5.,-2.6,2.6)                                             # le seuil : le couloir qui vient des Bassins
D=smin(D,-np.minimum(np.minimum(X+31.,9.-X),np.minimum(np.minimum(Y,11.5-5.*(Z/7.)**2-Y),7.-np.abs(Z))),.8)     # la nef, voûtée
D=smin(D,-np.minimum(np.minimum(RC-rr_,Y),9.+13.*np.sqrt(np.clip(1-(rr_/16.6)**2,0,1))-Y),.8)                    # la rotonde, sous sa coupole
D=np.minimum(D,-np.minimum(np.minimum(rr_-4.9,7.3-rr_),np.minimum(Y+.8,.25-Y)))                                  # la douve, en anneau
YB=8.                                                                   # le balcon du Seuil, au fond de la rotonde
boite(-69.,-54.,YB,14.5,-12.,12.,.6);boite(-65.,-60.5,YB,12.6,-18.5,-11.,.5);boite(-73.,-68.5,YB,14.8,-3.8,3.8,.5);boite(-65.,-60.5,YB,11.6,11.,16.5,.5)
vide((-56.,20.5,0.),(2.3,4.8,5.2),.8)                                    # la cheminée d'où tombent les pierres
boite(-14.3,-11.7,0.,3.2,-12.5,-6.2,.4);CHAP=(-13.,0.,-17.2);vide((CHAP[0],2.4,CHAP[2]),(4.6,3.4,4.6),.8)        # la chapelle du passeur, derrière la nef
puits_de_jour((XC,0.,0.),3.4,20.);puits_de_jour((-9.,0.,1.),2.4,9.)
for a in((8.,24.,-2.6,2.6,0.),(-27.,9.,-7.,7.,0.),(-69.,-54.,-12.,12.,YB),(-65.,-60.5,-18.5,-11.,YB),(-73.,-68.5,-3.8,3.8,YB),(-65.,-60.5,11.,16.5,YB),(-18.,-8.,-22.,-6.5,0.)):plancher(*a)
D=np.where((rr_<4.9)|((rr_>7.3)&(rr_<RC)),np.maximum(D,-Y),D)                              # le sol de la rotonde, plat de part et d'autre de la douve
mur0=D.copy()                                                           # ici, la distance à la paroi, c'est le volume lui-même
ROCS.append((np.array([-24.,10.,-5.]),np.array([70.,50.,50.])))          # partout de la roche nue : pas de terre sur les sols
BLOCS=[];SUSPENDUS=[];PAS_=[]
# les lampes oumées : elles n'éclairent pas pour de vrai la roche (sa lumière est calculée d'avance), on la peint ici
LAMPES=[(16.,3.2,0.,.8,5.)]+[(x,4.6,s*5.2,1.,6.5) for x in(-22.,-10.,2.) for s in(-1,1)]+[(XC+13.6*math.cos(a),5.,13.6*math.sin(a),1.,8.) for a in np.arange(.393,6.2,.785)]
LAMPES+=[(XC,3.,0.,1.3,9.),(-64.,11.,-7.,1.,7.),(-64.,11.,7.,1.,7.),(-70.,11.4,0.,1.1,6.),(CHAP[0],3.05,CHAP[2]-3.5,1.1,6.)]
def humide(P):
    """l'eau de la douve, et les deux taches de soleil : là seulement, ça pousse"""
    x,y,z=P[:,0],P[:,1],P[:,2];return np.clip(.12+.6*np.exp(-(np.abs(np.hypot(x-XC,z)-6.1)/2.6)**2)*(y<3)+.9*np.exp(-(np.hypot(x+9,z-1)/4.5)**2)*(y<3),0,1)
def frais(P):return np.zeros(len(P))
TRIANGLES=30000;VERT_HAUT=0.
VERT_OMBRE=lambda P:np.clip(LUEUR_MIN(P)*1.3-.25,0,1)                    # la mousse ne tient que près des lampes
LUEUR_MIN=lambda P:.10+sum(f*np.exp(-(np.linalg.norm(P-np.array([x,y,z]),axis=1)/r)**2) for x,y,z,f,r in LAMPES)
exec(open('outils/canyon_peau.py').read())
# ------------------------------------------------------------------ ce qui pousse, puis l'eau arrêtée
PAVE=lambda P:((np.abs(P[:,2])<2.8)&(P[:,0]>-28)&(P[:,1]<1))|(np.hypot(P[:,0]-XC,P[:,2])<4.9)|((P[:,0]<-53)&(P[:,1]>7))
M_JONC=lambda P:np.ones(len(P),bool);M_ARBRE=lambda P:np.zeros(len(P),bool);M_SOUCHE=lambda P:np.zeros(len(P),bool);M_NID=lambda P:np.zeros(len(P),bool);DENSITE=.45;LIANES=.4
exec(open('outils/canyon_flore.py').read())
VOLEE=[]
fg=Fige();PERLES=[];r=np.random.default_rng(5)
def perles(p,nb,etale,taille=(.05,.14)):
    for _ in range(nb):PERLES.append((np.array(p,float)+r.normal(size=3)*etale,r.uniform(*taille)))
# deux rigoles longent la nef : l'eau sortait du mur, à l'entrée, et courait jusqu'à la douve. Elle s'est arrêtée
ZRIG=4.1
for s in(-1,1):
    for j in range(3):
        yy=np.linspace(4.2,.1,8);ra=r.uniform(.14,.22)*(1+.3*np.sin(yy*3+j));fg.tube(np.stack([8.6-.5*(1-np.exp(-(4.2-yy)/1.2)),yy,s*ZRIG+(j-1)*.24+0*yy],1),ra,ra*.5,6,j*.37,1.,(1.,0,0))
    fg.tube([(x,.06,s*ZRIG) for x in np.linspace(8.4,-27.4,9)],.22,.05,5,0.,.4,(0,1.,0));perles((8.2,1.,s*ZRIG),10,(.3,.5,.3))
# dans les deux puits de jour, des gouttes sont restées en l'air
for P_,n_,e_ in(((XC,0.,0.),46,(1.6,5.,1.6)),((-9.,0.,1.),22,(1.1,3.,1.1))):
    for h in(5.,10.,15.):perles(np.array(P_)+SOLEIL*h/SOLEIL[1],n_//3,e_,(.04,.11))
FV=np.array(fg.v);FN=np.array(fg.n);jf=soleil(FV,np.tile(SOLEIL,(len(FV),1)))
range_('fige_embruns',FV,FN,np.stack([jf,jf*0+1,jf*0+1,jf*0+1],1),np.array(fg.u),sens(FV,FN,fg.f))
o=np.array([(0,1,0),(1,0,0),(0,0,1),(-1,0,0),(0,0,-1),(0,-1,0)],float);range_('perle',o,o,np.ones((6,4)),np.zeros((6,2)),np.array([(0,1,2),(0,2,3),(0,3,4),(0,4,1),(5,2,1),(5,3,2),(5,4,3),(5,1,4)]))
pp=np.array([p for p,_ in PERLES]);ps=np.array([s for _,s in PERLES]);ok=dens(pp)<-.1;pp=pp[ok];ps=ps[ok];jp=soleil(pp,np.tile(SOLEIL,(len(pp),1)))
semis('perles','perle',np.concatenate([np.tile([1.,0,0],(len(pp),1))*ps[:,None],np.tile([0,1.25,0],(len(pp),1))*ps[:,None],np.tile([0,0,1.],(len(pp),1))*ps[:,None],pp,jp[:,None],jp[:,None]*0+1,jp[:,None]*0,jp[:,None]*0],1))
print('semis',{n:sum(c for p,c in SEMES.values() if p==n) for n in PORTEE},'triangles de plantes',sum(TRI[p]*c for p,c in SEMES.values()),'perles',len(pp),'eau figée',len(fg.f))
json.dump({'maillages':MA,'semis':SE},open('/tmp/sanctuaire.json','w'));open('/tmp/sanctuaire.bin','wb').write(BIN)
print('rangé',len(MA),'maillages',len(SE),'semis',round(time.time()-t0,1))
exec(open('outils/sanctuaire_scene.py').read())
