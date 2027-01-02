"""La base de la Main Noire, quatrième zone des Forges du soir, derrière la porte étroite du Fleuve. Une darse de braise, des pontons, une arme sans cœur,
et des pirates qui marchent sur la pointe des pieds : la Couveuse nage dessous, et elle entend tout.
Usage : python3 outils/repaire.py  puis  godot --headless -s outils/vers_godot.gd -- /tmp/repaire.json /tmp/repaire.bin scenes/region/repaire/
Même repère et même niveau de braise que le Fleuve. Outils communs : forges_base.py, forges_formes.py, forges_cuire.py."""
import sys,os,math,json,time,numpy as np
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
PAS=.8;LO=np.array([-288.,-52.,-240.]);HI=np.array([-156.,16.,-96.]);LAVE=-36.;YP=-32.5
exec(open('outils/forges_base.py').read())
# ------------------------------------------------------------------ les lieux
QU=V(-214.,-32.4,-117.);FON=V(-267.,-32.4,-173.);CE=V(-222.,-32.2,-166.);NO=V(-214.,-32.2,-200.);XO=V(-251.,-32.3,-202.)
RE=V(-214.,-11.,-217.)                                                # le Relais, tout en haut, derrière la paroi du nord
# les pontons : milieu x, z, demi-longueurs
PT=dict(garde=(-214,-134.5,5.5,4.5),ouest1=(-236,-137,4.5,4.5),ouest2=(-254,-151,4.5,6.),est1=(-193,-138,4.5,4.5),baraques=(-179.5,-161,8.5,12.5))
def couloir_(P,l,h,arr=.16):
    for p in trace_(P,1.1):sl=coin(p,(l+.8,h+1.,l+.8));r_=np.hypot(X[sl]-p[0],Z[sl]-p[2]);D[sl]=np.minimum(D[sl],-np.minimum(l-r_,np.minimum(Y[sl]-p[1],h-arr*r_**2-(Y[sl]-p[1]))))
creuse((-222,-33,-164),(52,31,50),3.);creuse((-178,-27,-161),(15,15,20),3.);creuse((-269,-26,-175),(13.,13,14),2.5);creuse((-277.5,-27.6,-176.),(3.6,3.6,3.6),.6);creuse((-214,-26,-118),(12,10,9),2.)
D+=(bruit3(9.,1)*9.-4.5+bruit3(4.2,2)*3.-1.5).astype('f4')
g=np.random.default_rng(191)
for x,z,r in((-238,-178,4.4),(-199,-184,4.),(-252,-128,5.),(-172,-136,4.6),(-234,-212,5.)):
    for y in np.arange(-46,6,3.2):t=(y+46)/52;rr=r*(1.15-.9*t*(1-t)*1.3);roc((x+g.normal()*.5,y+1.6,z+g.normal()*.5),(rr*.95,2.4,rr*.85),.5,g.uniform(0,6),g.normal()*.08,4.)
for k in range(40):
    a=g.uniform(0,2*PI);q=math.sqrt(g.uniform(.03,.85));x,z=-222+49*q*math.cos(a),-164+47*q*math.sin(a);h=g.uniform(4,11)*(1.2-.5*q);r=g.uniform(1.2,2.6);y=next((y for y in np.arange(-22.,13.,.5) if champ([(x,y,z)])[0]>.8),None)
    if y is None or math.hypot(x+222,z+166)<9:continue
    for t in np.linspace(0,1,6):roc((x+.5*math.sin(k+t*3),y+1-t*h,z),((1-t)*r+.35,h*.17+.4,(1-t)*r+.35),.5,a+t,0,3.)
# l'entrée : le couloir derrière la porte ronde, un coude, et le quai
roc((-214,-33,-104),(11,11,9),1.5,0,0,3.);couloir_([(-214.,-34.4,-94),(-214,-34.4,-101),(-211.6,-34.1,-106),(-212.6,-33.2,-111),(-214,-32.5,-115)],2.5,5.);plateau(QU,7.4,8.,9.)
for c,r in((CE,10.5),):
    for y in np.arange(-48,c[1]-1,3.):roc((c[0]+g.normal()*.5,y+1.4,c[2]+g.normal()*.5),(r*.95,2.4,r*.9),.5,g.uniform(0,6),0,4.)
    plateau(c,r,4.,13.)
plateau(FON,10.,8.,10.);plateau(NO,8.4,8.,10.);plateau(XO,6.6,8.,9.)
# le puits du Relais : une cheminée oumée, et une corniche qui monte en tournant ; au bout, la salle, et sa fenêtre sur la darse
PU=V(-214.,-32.2,-219.);roc((-214,-22,-219),(13,22,12),1.5,0,0,3.4);couloir_([(-214,-32.2,-207),(-214,-32.2,-213)],2.3,4.8)
sl=coin((PU[0],-18,PU[2]),(8,17,8));d=np.hypot(X[sl]-PU[0],Z[sl]-PU[2]);D[sl]=np.minimum(D[sl],np.maximum(d-6.4,np.abs(Y[sl]+17.)-15.2))
SPI=[(PU[0]+4.9*math.sin(a),-32.+(a-.9)/10.45*20.9,PU[2]+4.9*math.cos(a)) for a in np.linspace(.9,11.35,31)];TROUS=[(8,10),(16,18),(24,25)]
for i,p in enumerate(SPI):
    if any(a<=i<=b for a,b in TROUS):continue
    roc((p[0],p[1]-1.1,p[2]),(1.9,1.25,1.9),.3,0,0,4.);sl=coin(p,(2.6,5,2.6));D[sl]=np.minimum(D[sl],-np.minimum(np.minimum(2.-np.hypot(X[sl]-p[0],Z[sl]-p[2]),Y[sl]-p[1]),4.-(Y[sl]-p[1])))
RS_=V(-214.,-10.6,-209.2);creuse((-214,-8.,-208.6),(8.6,3.6,4.2),.5,5.);plateau(V(-214.,-10.6,-208.6),0.1,2.,.2);sl=coin((-214,-11.6,-208.6),(10,3,5.5));D[sl]=np.maximum(D[sl],np.minimum(np.minimum(9.-np.abs(X[sl]+214),-(Y[sl]+10.6)),np.minimum(5.4-np.abs(Z[sl]+208.6),Y[sl]+13.5)))
e_=SPI[-1];sentier([tuple(e_),(-219.6,-10.9,-214.2),(-220.,-10.6,-211.)],1.7,1.6,4.2);couloir_([tuple(e_),(-219.6,-10.9,-214.2),(-220.,-10.6,-210.)],1.7,4.2);creuse((-214,-8.1,-203.6),(6.,2.5,3.6),.3,6.)
CHE=V(-209.6,-10.6,-207.6);creuse((CHE[0],-1.6,CHE[2]),(1.75,4.2,1.75),.2,6.)                 # la cheminée des Semelles : du plafond du Relais jusqu'à la trappe des Plafonds
D=gaussian_filter(D,.5);print('volume',round(time.time()-t0,1));vv,ff,nr=rocher(104000)
exec(open('outils/forges_formes.py').read());exec(open('outils/forges_cuire.py').read())
OL,OP,OU,OUS,PI_,PIS,CHN,ME=tas('orgues_loin'),tas('orgues_pres',True),tas('oume'),tas('oume_sol',True),tas('pirate'),tas('pirate_sol',True),tas('chaines'),tas('menu',False,44.)
CEL=3.;nx,nz=int((HI[0]-LO[0])/CEL),int((HI[2]-LO[2])/CEL);fin=np.stack(np.meshgrid(np.arange(LO[0],HI[0],1.),np.arange(LO[2],HI[2],1.),indexing='ij'),-1).reshape(-1,2);occ=np.zeros(len(fin),bool)
for y in(LAVE-2,LAVE+1.2,LAVE+4):occ|=champ(np.c_[fin[:,0],np.full(len(fin),y),fin[:,1]])>0
for x,z,hx,hz in PT.values():occ|=(np.abs(fin[:,0]-x)<hx)&(np.abs(fin[:,1]-z)<hz)
occ=occ.reshape(int(HI[0]-LO[0]),-1);dist=distance_transform_edt(~occ);NAGE=np.array([[dist[min(occ.shape[0]-1,int((i+.5)*CEL)),min(occ.shape[1]-1,int((j+.5)*CEL))]>3.6 for j in range(nz)] for i in range(nx)]);print('nage',NAGE.sum(),'cases sur',NAGE.size)
if '-v' in sys.argv:[print(''.join('.' if NAGE[i,j] else '#' for i in range(nx))) for j in range(nz)]
# ------------------------------------------------------------------ orgues : au mur, au plafond, sur les rives
g=np.random.default_rng(192);PAD=[(QU,8),(FON,11),(CE,11),(NO,9),(XO,8)]+[(V(x,0,z),max(a,b)+2) for x,z,a,b in PT.values()];loin=lambda x,z,d:all(math.hypot(x-c[0],z-c[2])>r+d for c,r in PAD)
for k in range(90):
    a=g.uniform(0,2*PI);q=g.uniform(.82,.98);x,z=-222+49*q*math.cos(a),-164+47*q*math.sin(a)
    if not loin(x,z,2.5):continue
    hm=g.uniform(4,17);orgue(OL,x,z,int(g.integers(5,11)),g.uniform(1.8,3.8),hm*.35,hm)
for k in range(34):
    a=g.uniform(0,2*PI);q=math.sqrt(g.uniform(.05,.75));x,z=-222+49*q*math.cos(a),-164+47*q*math.sin(a);y=next((y for y in np.arange(-20.,12.,.5) if champ([(x,y,z)])[0]>.3),0.)+1.5;h=g.uniform(4,12)*(1.2-.6*q);orgue(OL,x,z,int(g.integers(4,9)),g.uniform(1.5,3.2),h*.35,h,y,-1)
for x,z,y,n,R,a,b in((-220.,-113.6,-33,7,1.4,.8,3.),(-207.6,-115.,-33,7,1.5,.8,2.6),(-275.4,-168.,-33,8,1.7,1.,4.),(-262.,-181.6,-33,7,1.4,.8,2.6),(-213.6,-171.6,-32.8,7,1.3,.5,1.9),(-230.4,-171.6,-32.8,7,1.4,.6,2.2),(-207.2,-204.6,-32.8,7,1.5,.8,3.4),(-221.,-205.,-32.8,8,1.6,1.,3.8),(-256.4,-205.,-33,7,1.5,.8,3.2)):orgue(OP,x,z,n,R,a,b,y)
# ------------------------------------------------------------------ ce qui reste des Oumé : une cheminée, un seuil, un sol sous l'arme
sol_rond(OUS,CE+V(0,.03,0),7.6,PO2,16,4);PW=V(-214.,-29.2,-206.6);cadre_rond(PW,Z1);BATTANT=T_();disque_rond(BATTANT,V(0,0,0),X1)
for k in range(9):
    a=k*2*PI/9+.2
    for y in(-27.,-20.,-13.):d=V(math.cos(a),0,math.sin(a));FO.bloc(OU,PU+d*6.3+UP*(y+32.2),(np.cross(UP,d),UP,d),(1.2,.5,.3),[PO,PO2][k%2],PIERRE,.08);FO.bloc(OU,PU+d*6.0+UP*(y+32.2),(np.cross(UP,d),UP,d),(.8,.08,.04),OR,NU,.01)
four(V(-279.2,-27.6,-176.),V(1.,0,.12),2.6,0)
exec(open('outils/repaire_bati.py').read())
# ------------------------------------------------------------------ la lumière
PR,tn=couleur_roche(12.,(-14,20));L_=nappe(-286,-158,-238,-98,LAVE,6.);lib=(champ(L_[0]+UP*.3)<1.);L_=(*L_[:3],L_[3][lib[L_[3]].any(1)]);u_,j_=np.unique(L_[3],return_inverse=True);FEU['lac']=(L_[0][u_],L_[1][u_],L_[2][u_],j_.reshape(-1,3));dans(FEU['lac'][0],FEU['lac'][3],EL)
c0=V(-262.,-7.,-139.);co=FO.unit(V(.9,0,-.5));COTE=co;Lc=[c0-co*4,c0,c0+co*2.-UP*.3]+[c0+co*(2.+1.7*math.sqrt(t))-UP*(.3+t*29) for t in np.linspace(.08,1.02,12)];FEU['coulee']=joindre([ruban(Lc,[1.4]*3+[1.2+.8*t for t in np.linspace(0,1,12)],4)]);dans(FEU['coulee'][0],FEU['coulee'][3],V(4.6,1.55,.32))
FEU['four']=joindre([disque_(V(-279.9,-27.6,-176.1),FO.unit(V(1.,0,.12)),3.1)]);dans(FEU['four'][0],FEU['four'][3],V(5.2,2.1,.50))
cuire(None,2.1,8.,52.)
for n,t in(('porte_forage',PFO),('planche',PLA),('corne',COR),('battant',BATTANT),('levier',LEV),('cloche',CLOC)):libre(n,endroit(t.fini()))
import forges_bete;B_=forges_bete.faire(FO,prisme,MAT);P,N,C,U,W,F=B_;maille('couveuse',P,N,C,U,np.c_[forges_bete.POIDS,W],F)
ranger('repaire',48)
exec(open('outils/repaire_scene.py').read()) if os.path.exists('outils/repaire_scene.py') else None
