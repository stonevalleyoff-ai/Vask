"""Fabrique le sanctuaire de l'Ancre, quatrième salle des Chutes suspendues : taillé dans la roche, derrière la grande chute des Bassins.
Usage : python3 outils/sanctuaire.py   (depuis la racine du projet), puis
  godot -s outils/vers_godot.gd -- /tmp/sanctuaire.json /tmp/sanctuaire.bin scenes/region/sanctuaire/     (sans --headless)
  godot --headless -s outils/habits.gd -- sanctuaire
Mêmes outils que les autres salles des Chutes (canyon_*.py), mais à l'envers : ici tout est roche, et on creuse dedans.
C'est un labyrinthe sur trois étages, fait pour courir, sauter et grimper :
  en bas (y = -5), les conduits de l'eau, la citerne et la crypte ;
  au milieu (y = 0), la nef, la rotonde et son terminal, le déambulatoire qui en fait le tour, la chapelle, le cellier ;
  en haut (y = 5,5), les deux tribunes, leurs galeries autour de la rotonde, le pont cassé, le nid du veilleur ; et le balcon du Seuil (y = 8).
Repère : on entre par l'est (x = 18) et on avance vers l'ouest. Le nord est du côté des z négatifs."""
import sys,os,json,math,time,numpy as np
sys.path.insert(0,os.path.dirname(__file__));os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
from scipy.ndimage import map_coordinates
from skimage.measure import marching_cubes
import fast_simplification as fs
t0=time.time();R=np.random.default_rng(61)
PAS=.5;LO=np.array([-80.,-14.,-40.]);HI=np.array([28.,44.,36.])            # une grille deux fois plus fine qu'ailleurs : les couloirs sont étroits
EAU=-.3                                                                 # l'eau de la douve, autour du terminal
ZONE='sanctuaire'
exec(open('outils/canyon_base.py').read())
# ------------------------------------------------------------------ un bloc de roche plein
MILIEU=lambda x:0.
bord=np.full_like(x2,70.);sol=np.full_like(x2,70.);poids=np.ones_like(x2);mur0=np.full(X.shape,-40.,'f4')
exec(open('outils/canyon_parois.py').read())
D=D.astype('f4')
# ------------------------------------------------------------------ les outils pour creuser
XC,RC=-44.,16.                                                          # la rotonde : son centre et son rayon
rr_=np.hypot(X-XC,Z);aa_=np.degrees(np.arctan2(-Z,X-XC))%360            # autour d'elle : la distance et l'angle (0 = est, 90 = nord)
def creuse(v,k=.5):
    global D
    D=smin(D,-v,k) if k else np.minimum(D,-v)
def boite(x0,x1,y0,y1,z0,z1,k=.5):creuse(np.minimum(np.minimum(np.minimum(X-x0,x1-X),np.minimum(Y-y0,y1-Y)),np.minimum(Z-z0,z1-Z)),k)
def secteur(r0,r1,y0,y1,a0,a1,k=.5):
    """un morceau de galerie en anneau autour de la rotonde, de l'angle a0 à l'angle a1"""
    creuse(np.minimum(np.minimum(np.minimum(rr_-r0,r1-rr_),np.minimum(Y-y0,y1-Y)),np.minimum(aa_-a0,a1-aa_)*math.pi/180*rr_),k)
def rayon(a,r0,r1,y0,y1,larg,k=.5):
    """un passage droit qui part du centre de la rotonde dans la direction a"""
    c,s=math.cos(math.radians(a)),-math.sin(math.radians(a));u=(X-XC)*c+Z*s;t=-(X-XC)*s+Z*c
    creuse(np.minimum(np.minimum(np.minimum(u-r0,r1-u),larg/2-np.abs(t)),np.minimum(Y-y0,y1-Y)),k)
def tunnel(p0,p1,larg,haut,k=.5):
    """un couloir droit de p0 à p1 (leurs sols) : il peut monter"""
    p0,p1=np.array(p0,float),np.array(p1,float);d=p1-p0;L=math.hypot(d[0],d[2]);hx,hz=d[0]/L,d[2]/L
    a=(X-p0[0])*hx+(Z-p0[2])*hz;s=-(X-p0[0])*hz+(Z-p0[2])*hx;sy=p0[1]+np.clip(a/L,0,1)*d[1]
    creuse(np.minimum(np.minimum(np.minimum(a,L-a),larg/2-np.abs(s)),np.minimum(Y-sy,sy+haut-Y)),k)
def plancher(x0,x1,z0,z1,y):
    """un sol bien plat, à la hauteur y, dans ce rectangle"""
    sl=coin(((x0+x1)/2,y,(z0+z1)/2),((x1-x0)/2,2.,(z1-z0)/2),0.);D[sl]=np.maximum(D[sl],y-Y[sl])
def puits_de_jour(P,r,t0_):
    """un trou dans la montagne, dans l'axe de l'étoile : le soleil tombe en P"""
    for t in np.arange(t0_,70.,1.4):
        c=np.array(P,float)+SOLEIL*t
        if c[1]>HI[1]+3:break
        vide(tuple(c),(r,r,r),.6)
# ------------------------------------------------------------------ l'étage du milieu (y = 0)
boite(8.,24.,0.,5.,-2.6,2.6)                                             # le seuil : le couloir qui vient des Bassins
creuse(np.minimum(np.minimum(X+31.,9.-X),np.minimum(np.minimum(Y,11.5-5.*(Z/7.)**2-Y),7.-np.abs(Z))),.8)      # la nef, voûtée
creuse(np.minimum(np.minimum(RC-rr_,Y),9.+13.*np.sqrt(np.clip(1-(rr_/16.6)**2,0,1))-Y),.8)                    # la rotonde, sous sa coupole
creuse(np.minimum(np.minimum(rr_-4.9,7.3-rr_),np.minimum(Y+.8,.25-Y)),0)                                      # la douve, en anneau
RD0,RD1=19.,22.2                                                         # le déambulatoire : un couloir qui fait le tour de la rotonde, de la nef à la nef
secteur(RD0,RD1,0.,3.4,16.,344.)
ARCHES=(60.,120.,180.,240.,300.)                                         # par où l'on passe de la rotonde au déambulatoire
for a in ARCHES:rayon(a,15.,RD0+1.,0.,3.,2.8)
LOGES=(150.,210.)                                                        # deux loges en hauteur, dans le mur du déambulatoire : il faut grimper
for a in LOGES:secteur(RD0,RD1,0.,5.6,a-7.,a+7.);rayon(a,RD1-.5,RD1+4.4,2.8,5.4,4.6)
CHAP=(-11.5,0.,-17.8)                                                    # la chapelle du passeur, derrière le mur nord de la nef
boite(-12.8,-10.2,0.,3.2,-13.5,-6.2,.4);vide((CHAP[0],2.4,CHAP[2]),(4.6,3.4,4.6),.8)
CEL=(-6.5,0.,14.)                                                        # le cellier, derrière le mur sud
boite(-7.8,-5.2,0.,3.2,6.2,10.5,.4);boite(-12.,-1.,0.,3.8,10.,18.)
# ------------------------------------------------------------------ l'étage du bas (y = -5) : les conduits
YC_,HC=-5.,2.4;ZCO=4.1                                                   # leur sol, leur hauteur, et à quel z ils courent sous les rigoles de la nef
tunnel((8.,YC_,-ZCO),(-29.,YC_,-ZCO),2.2,HC);tunnel((12.5,YC_,ZCO),(-29.,YC_,ZCO),2.2,HC)
for x in(-10.5,-27.6):tunnel((x,YC_,-ZCO-1.),(x,YC_,ZCO+1.),2.2,HC)       # deux traverses
tunnel((-10.5,YC_,ZCO),(-10.5,YC_,17.6),2.2,HC);boite(-11.6,-9.4,YC_,.6,15.4,17.6,.3)      # vers le puits du cellier
RAMPES=[((-29.,YC_,s*3.3),(-37.9,-.8,s*3.3)) for s in(-1,1)]             # deux rampes remontent des conduits jusqu'au bord de la douve
for p0,p1 in RAMPES:tunnel(p0,p1,2.2,HC)
for s in(-1,1):boite(-28.7,-25.7,YC_+1.,.5,s*ZCO-1.,s*ZCO+1.,.3)          # au bout de chaque rigole, l'avaloir : on peut s'y laisser tomber
CIT=(16.5,-6.5,5.4)                                                      # la citerne, sous le seuil
boite(12.,21.,CIT[1],-2.3,1.5,9.2);tunnel((12.5,YC_,ZCO),(12.,CIT[1],ZCO),2.2,HC+1.5)
CHEM=(19.3,11.)                                                          # la cheminée : de la citerne à la tribune du sud, en rebondissant d'un mur à l'autre
boite(CHEM[0]-1.3,CHEM[0]+1.3,CIT[1],6.,CHEM[1]-1.3,CHEM[1]+1.3,.25);boite(CHEM[0]-.65,CHEM[0]+.65,CIT[1],CIT[1]+2.2,8.8,10.,.25)     # un puits à part, avec sa porte basse : deux murs face à face du sol jusqu'en haut
CRY=(XC,-5.6,0.)                                                         # la crypte, sous l'estrade du terminal
creuse(np.minimum(4.4-rr_,np.minimum(Y-CRY[1],-2.4-Y)),.5);tunnel((-27.6,YC_,0.),(XC+4.,CRY[1],0.),1.7,2.)
# ------------------------------------------------------------------ l'étage du haut (y = 5,5) : les tribunes et leurs galeries
YT,ZT0,ZT1=5.5,9.4,12.6                                                  # leur sol, et entre quels z elles courent
COLONNES=[-19.,-14.,-9.,-4.,1.,6.]                                       # les colonnes de la nef : une fenêtre de tribune au-dessus de chacune (et une de plus, à l'ouest)
for s in(-1,1):
    boite(-27.5,7.5,YT,8.9,min(s*ZT0,s*ZT1),max(s*ZT0,s*ZT1))
    for x in COLONNES+[-24.]:boite(x-1.25,x+1.25,YT,8.2,min(s*4.6,s*(ZT0+.4)),max(s*4.6,s*(ZT0+.4)),.3)
secteur(RD0,RD1,YT,8.7,29.,100.);secteur(RD0,RD1,YT,8.7,260.,331.)         # elles continuent autour de la rotonde, chacune de son côté
FENETRES=(50.,75.,98.,262.,285.,310.)                                    # des fenêtres donnent sur la rotonde
for a in FENETRES:rayon(a,15.,RD0+1.,YT,8.2,2.4,.3)
tunnel((CHAP[0]+3.6,0.,CHAP[2]),(3.5,YT,CHAP[2]),2.4,3.);boite(2.2,4.8,YT,8.5,CHAP[2]-1.2,-ZT1+.4)      # de la chapelle, un escalier monte à la tribune du nord
boite(7.,13.,YT,8.4,-12.4,-9.6);NID=(11.7,7.6,0.)                        # le nid du veilleur : une marche haute de deux mètres, puis une fenêtre au-dessus de la porte
boite(10.4,13.,YT,8.4,-9.8,-6.);boite(10.,13.4,NID[1],10.2,-6.4,3.);boite(8.4,10.4,NID[1],9.6,-1.6,1.6,.3)
boite(7.,CHEM[0]+1.3,YT,8.4,ZT0+.2,ZT1-.2)                                # au bout de la tribune du sud, le haut de la cheminée
FOSSE=(0.,5.6)                                                           # dans la tribune du sud, le sol est tombé sur cinq mètres : on saute, on court sur le mur, ou on descend et on remonte
boite(FOSSE[0],FOSSE[1],3.3,YT+.3,ZT0+.1,ZT1-.1,.3)
# ------------------------------------------------------------------ le balcon du Seuil (y = 8), la cheminée des pierres, les puits de jour
YB=8.
boite(-69.,-54.,YB,14.5,-12.,12.,.6);boite(-65.,-60.5,YB,12.6,-18.5,-11.,.5);boite(-73.,-68.5,YB,14.8,-3.8,3.8,.5);boite(-65.,-60.5,YB,11.6,11.,16.5,.5)
vide((-56.,20.5,0.),(2.3,4.8,5.2),.8)
puits_de_jour((XC,0.,0.),3.4,20.);puits_de_jour((-9.,0.,1.),2.4,9.)
# ------------------------------------------------------------------ des sols bien plats
for a in((8.,24.,-2.6,2.6,0.),(-31.,9.,-7.,7.,0.),(-69.,-54.,-12.,12.,YB),(-65.,-60.5,-18.5,-11.,YB),(-73.,-68.5,-3.8,3.8,YB),(-65.,-60.5,11.,16.5,YB),
          (CHAP[0]-5.,CHAP[0]+5.,CHAP[2]-5.,-6.5,0.),(-12.,-1.,6.5,18.,0.),(12.,21.,1.5,12.4,CIT[1]),(10.,13.4,-6.,3.,NID[1])):plancher(*a)
D=np.where(((rr_<4.9)|((rr_>7.3)&(rr_<RC)))&(Y>-1.6),np.maximum(D,-Y),D)          # le sol de la rotonde, plat de part et d'autre de la douve
for p0,p1 in RAMPES:tunnel(p0,p1,2.2,HC,.3)                               # ... et les rampes le retraversent
for s in(-1,1):boite(-28.7,-25.7,YC_+1.,.5,s*ZCO-1.,s*ZCO+1.,.3)
boite(-11.6,-9.4,YC_,.6,15.4,17.6,.3)
mur0=D.copy()                                                           # ici, la distance à la paroi, c'est le volume lui-même
ROCS.append((np.array([-24.,10.,-5.]),np.array([90.,70.,70.])))          # partout de la roche nue : pas de terre sur les sols
BLOCS=[];SUSPENDUS=[];PAS_=[]
# ------------------------------------------------------------------ les lampes oumées
# Elles n'éclairent pas pour de vrai la roche (sa lumière est calculée d'avance) : on la peint ici. x, y, z, force, portée, et 1 s'il y a aussi une vraie lampe
def autour(a,r,y):return (XC+r*math.cos(math.radians(a)),y,-r*math.sin(math.radians(a)))
LAMPES=[(16.,3.2,0.,.8,5.,1)]+[(x,4.,s*6.4,1.,6.5,1) for x in(-21.5,-11.5,-1.5) for s in(-1,1)]+[(*autour(a,13.6,5.),1.,8.,1) for a in np.arange(22.5,360,45.)]
LAMPES+=[(XC,3.,0.,1.3,9.,1),(-64.,11.,-7.,1.,7.,1),(-64.,11.,7.,1.,7.,1),(-70.,11.4,0.,1.1,6.,0),(CHAP[0],3.05,CHAP[2]-3.5,1.1,6.,1)]
LAMPES+=[(*autour(a,RD1-.5,2.6),.9,6.,0) for a in np.arange(30.,331.,30.)]+[(*autour(a,RD1+3.,4.6),.9,4.5,0) for a in LOGES]                 # le déambulatoire et ses loges
LAMPES+=[(x,7.7,s*(ZT1-.3),.9,6.,0) for x in(-23.,-11.5,0.) for s in(-1,1)]+[(*autour(a,RD1-.5,7.7),.9,6.,0) for a in(48.,72.,96.,264.,288.,312.)]     # les tribunes et leurs galeries
LAMPES+=[(x,-3.2,s*(ZCO+.8),.85,5.5,0) for x in(3.,-6.,-16.,-24.) for s in(-1,1)]+[(-10.5,-3.2,10.5,.85,5.5,0),(-10.5,-1.,16.5,.8,4.5,0),(-33.,-1.4,-4.6,.8,5.,0),(-33.,-1.4,4.6,.8,5.,0)]     # les conduits
LAMPES+=[(CIT[0],-3.2,5.,1.,6.5,0),(CHEM[0],1.,CHEM[1],.8,5.,0),(CHEM[0],7.6,CHEM[1],.9,5.,0),(CRY[0],-3.,0.,1.2,6.,0),(-34.,-3.6,0.,.7,4.,0),(CEL[0],3.,CEL[2],1.,6.5,0),(-1.,3.6,CHAP[2],.9,5.5,0),(NID[0],9.4,NID[2]-1.,1.,5.,0),(10.,7.6,-11.,.8,4.5,0)]
def humide(P):
    """l'eau de la douve, les conduits, et les deux taches de soleil : là seulement, ça pousse"""
    x,y,z=P[:,0],P[:,1],P[:,2];return np.clip(.12+.6*np.exp(-(np.abs(np.hypot(x-XC,z)-6.1)/2.6)**2)*(y<3)*(y>-2)+.9*np.exp(-(np.hypot(x+9,z-1)/4.5)**2)*(y<3)*(y>-1)+.35*(y<-2.5),0,1)
def frais(P):return np.zeros(len(P))
TRIANGLES=74000;VERT_HAUT=0.
VERT_OMBRE=lambda P:np.clip(LUEUR_MIN(P)*1.3-.3,0,1)                     # la mousse ne tient que près des lampes
LUEUR_MIN=lambda P:.13+sum(f*np.exp(-(np.linalg.norm(P-np.array([x,y,z]),axis=1)/r)**2) for x,y,z,f,r,v in LAMPES)
exec(open('outils/canyon_peau.py').read())
# ------------------------------------------------------------------ ce qui pousse, puis l'eau arrêtée
PAVE=lambda P:((np.abs(P[:,2])<2.8)&(P[:,0]>-31)&(np.abs(P[:,1])<1))|((np.hypot(P[:,0]-XC,P[:,2])<4.9)&(P[:,1]>-1))|((P[:,0]<-53)&(P[:,1]>7))|(P[:,1]>5.)|((np.abs(P[:,1]-YC_)<1.)&(np.hypot(P[:,0]-XC,P[:,2])>5))
M_JONC=lambda P:P[:,1]>-2;M_ARBRE=lambda P:np.zeros(len(P),bool);M_SOUCHE=lambda P:np.zeros(len(P),bool);M_NID=lambda P:np.zeros(len(P),bool);DENSITE=.5;LIANES=.5
exec(open('outils/canyon_flore.py').read())
VOLEE=[]
fg=Fige();PERLES=[];r=np.random.default_rng(5)
def perles(p,nb,etale,taille=(.05,.14)):
    for _ in range(nb):PERLES.append((np.array(p,float)+r.normal(size=3)*etale,r.uniform(*taille)))
# deux rigoles longent la nef : l'eau sortait du mur, à l'entrée, courait jusqu'à l'avaloir et tombait dans les conduits. Elle s'est arrêtée partout
for s in(-1,1):
    for j in range(3):
        yy=np.linspace(4.2,.1,8);ra=r.uniform(.14,.22)*(1+.3*np.sin(yy*3+j));fg.tube(np.stack([8.6-.5*(1-np.exp(-(4.2-yy)/1.2)),yy,s*ZCO+(j-1)*.24+0*yy],1),ra,ra*.5,6,j*.37,1.,(1.,0,0))
        yy=np.linspace(.1,YC_+.1,9);ra=r.uniform(.13,.2)*(1+.3*np.sin(yy*2.6+j));fg.tube(np.stack([-25.9-.35*(1-np.exp(yy/1.5))+0*yy,yy,s*ZCO+(j-1)*.3+.1*np.sin(yy*2+j)],1),ra,ra*.5,6,j*.37,1.,(1.,0,0))
    fg.tube([(x,.06,s*ZCO) for x in np.linspace(8.4,-25.4,9)],.22,.05,5,0.,.4,(0,1.,0));perles((8.2,1.,s*ZCO),10,(.3,.5,.3));perles((-26.8,-3.,s*ZCO),14,(.4,1.2,.4))
    fg.tube([(x,YC_+.05,s*ZCO) for x in np.linspace(-27.2,-29.5,3)]+[(-33.,-3.07,s*3.3),(-37.4,-.95,s*3.3)],.3,.05,5,0.,.4,(0,1.,0))      # et ce qui remontait vers la douve
    fg.tube([(x,YC_+.05,s*ZCO) for x in np.linspace(-25.6,7.,7)],.28,.05,5,0.,.4,(0,1.,0))
# dans les conduits et la citerne, des filets pendent du plafond : l'eau suintait de partout
for x,z,y0 in [(r.uniform(-26,6),s*ZCO+r.uniform(-.7,.7),YC_+HC) for s in(-1,1) for _ in range(7)]+[(-10.5+r.uniform(-.6,.6),r.uniform(6.,15.),YC_+HC) for _ in range(4)]+[(r.uniform(12.8,20.2),r.uniform(2.2,9.),-2.3) for _ in range(9)]:
    h=r.uniform(.5,1.7);yy=np.linspace(0,1,6);ra=r.uniform(.07,.13)*(1-.75*yy);fg.tube(np.stack([x+0*yy,y0+.1-h*yy,z+0*yy],1),ra,ra,5,0.,1.,(1.,0,0))
    if r.random()<.6:perles((x,y0-h-.5,z),3,(.08,.3,.08),(.04,.09))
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
