"""Le Grand forage, cinquième zone des Forges du soir : le puits que la Main Noire a creusé depuis le camp des Dunes. Il traverse toutes les couches de la planète :
la fournaise, la pierre dure, une maison oumée coupée en deux, la nappe d'eau, le verre noir. On le remonte.
Usage : python3 outils/forage.py  puis  godot --headless -s outils/vers_godot.gd -- /tmp/forage.json /tmp/forage.bin scenes/region/forage/
Même repère et même niveau de braise que la base. L'axe du puits est en AX, AZ ; les angles sont en degrés, 90 vers le sud (+z), du côté de la base."""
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
PAS=.8;LO=np.array([-276.,-46.,-253.]);HI=np.array([-228.,94.,-205.]);LAVE=-36.
exec(open('outils/forges_base.py').read())
AX,AZ=-252.,-229.;COUCHES=[-11.5,17.6,38.,61.5]                          # les limites entre les cinq couches
RY_=[-46,-34,-12,0,16,40,50,62,74,84,94];RR_=[14.6,14.4,13.2,12.2,13.4,13.6,15.,14.2,12.4,10.8,10.]
def R(y):return float(np.interp(y,RY_,RR_))
def pt(a,y,r=None):a=math.radians(a);r=R(y)-2.3 if r is None else r;return V(AX+r*math.cos(a),y,AZ+r*math.sin(a))
def dir_(a):a=math.radians(a);return V(math.cos(a),0,math.sin(a))
def couloir_(P,l,h,arr=.16):
    for p in trace_(P,1.1):sl=coin(p,(l+.8,h+1.,l+.8));r_=np.hypot(X[sl]-p[0],Z[sl]-p[2]);D[sl]=np.minimum(D[sl],-np.minimum(l-r_,np.minimum(Y[sl]-p[1],h-arr*r_**2-(Y[sl]-p[1]))))
# ------------------------------------------------------------------ le puits : un trou de foreuse, presque rond, avec les stries du trépan
RA=np.interp(Y,RY_,RR_);d_=np.hypot(X-AX,Z-AZ);D=(d_-RA+.28*np.sin(Y*2.1)+(bruit3(6.,1)*3.4-1.7)*(.55+.45*(Y>38))).astype('f4')
E0=V(-251.,-32.3,-214.5);S1=pt(48,-10.6,10.4);S2=pt(300,16.4,10.4);S3=pt(0,39.2,12.);S4=pt(66,39.5,12.2);S5=pt(98,59.6,15.2);S6=pt(195,65.4,11.4);S7=pt(336,74.2,9.8);S8=pt(130,83.,8.9)
# ------------------------------------------------------------------ les marches : (angle, hauteur, sorte)
M1=[(66-23*i,-31.+1.3*i,'rpprprpprprppprp'[i]) for i in range(16)]
M3=[(327,18.1,'p')]+[(a,y,'o') for a,y in((211,28.4),(242,32.1),(30,20.8),(42,21.7),(54,22.6),(78,23.5),(90,24.4),(114,25.3),(126,25.9),(139,26.4),(152,26.7))]+[(300,34.9,'o'),(318,36.3,'r'),(337,37.7,'r')]
M5=[(124,61.,'r'),(146,62.5,'v'),(168,64.,'v')]+[(a,y,'c') for a,y in((222,66.9),(244,68.4),(266,69.9),(288,71.4),(311,72.9))]+[(a,y,'p') for a,y in((0,75.7),(24,77.2),(48,78.7),(72,80.2),(98,81.7))]
for a,y,s in M1+M3+M5:
    if s in'rv':p=pt(a,y,R(y)-1.6);roc((p[0],p[1]-1.15,p[2]),(1.95,1.3,1.95),.5,math.radians(a),0,3.6);sl=coin(p,(2.6,4,2.6));D[sl]=np.minimum(D[sl],-np.minimum(np.minimum(2.1-np.hypot(X[sl]-p[0],Z[sl]-p[2]),Y[sl]-p[1]),3.6-(Y[sl]-p[1])))
# de la place au-dessus de chaque marche
for a,y,s in M1+M3+M5:
    if s in'poc':p=pt(a,y);sl=coin(p,(2.2,4,2.2));D[sl]=np.minimum(D[sl],-np.minimum(np.minimum(2.1-np.hypot(X[sl]-p[0],Z[sl]-p[2]),Y[sl]-p[1]+.5),3.8-(Y[sl]-p[1])))
creuse((AX-9.3,4.2,AZ),(3.2,2.6,3.1),.4,6.)
# les replats
for c,r,ep,h in((E0,4.8,5.,6.),(S1,4.3,2.6,6.),(S2,4.3,2.8,6.),(S3,3.7,2.6,6.),(S4,3.4,2.4,6.),(S5,3.3,3.,5.5),(S6,3.5,2.6,6.),(S7,2.9,2.4,5.),(S8,3.6,2.6,5.2)):
    roc((c[0],c[1]-ep*.55,c[2]),(r*1.05,ep*.62,r*1.05),.6,0,0,3.);plateau(c,r,ep*.5,h)
couloir_([(-251.,-32.3,-204),(-251,-32.3,-210),tuple(E0)],2.4,4.8)
# la maison : trois pièces, à trois hauteurs, ouvertes sur le vide là où la foreuse est passée
PIE=dict(table=(0,19.8,4.4),lits=(180,26.8,4.6),atelier=(270,33.6,4.4))
for a,y,w in PIE.values():
    d=dir_(a);s=V(-d[2],0,d[0]);c=V(AX,y+1.98,AZ)+d*15.4;h=np.abs(d)*3.7+np.abs(s)*w;boite((c[0],c[1],c[2]),(h[0],2.4,h[2]),.25,9.)
    sl=coin((c[0],y-1.2,c[2]),(6,3,6));X_=(X[sl]-AX)*d[0]+(Z[sl]-AZ)*d[2];T_s=(X[sl]-AX)*s[0]+(Z[sl]-AZ)*s[2];D[sl]=np.maximum(D[sl],np.minimum(np.minimum(X_-12.5,20-X_),np.minimum(w+1.-np.abs(T_s),np.minimum(y-.28-Y[sl],Y[sl]-y+2.4))))
CA=V(AX,19.8,AZ)+dir_(0)*18.6+V(0,0,3.2);couloir_([tuple(CA),tuple(CA+V(1.4,0,2.2)),tuple(CA+V(.6,.4,5.4))],1.25,2.3)          # derrière l'âtre : la réserve de la famille
# la bouche du torrent, et la grotte derrière ; le sas du haut
TO=34.;couloir_([tuple(pt(TO,39.,11.5)),tuple(pt(TO,39.,16.)),tuple(pt(TO-14,39.3,19.))],2.1,3.6)
couloir_([tuple(pt(195,65.4,11.)),tuple(pt(195,65.4,14.2)),tuple(pt(195,65.5,17.))],1.75,2.9)                # derrière le crâne
couloir_([tuple(S3),tuple(S3+V(5.,0,0)),(-227.,39.2,-229.)],2.2,4.3,.06)                              # à l'est de la nappe : la porte posée à l'envers, vers les Plafonds
couloir_([tuple(S8),tuple(pt(130,83.,12.5)),tuple(pt(130,83.,17.5))],2.3,4.4)
# ------------------------------------------------------------------ trois passages dans l'épaisseur de la roche, qui tournent autour du puits
def tour_(a0,a1,y0,y1,r,n=None):n=n or max(3,int(abs(a1-a0)/5));return [pt(a0+(a1-a0)*t,y0+(y1-y0)*t,r) for t in np.linspace(0,1,n)]
GAL=[pt(242,-20.6,12.3),pt(243,-20.6,15.4)]+tour_(250,533,-20.2,2.9,18.6)+[pt(178,3.,15.4),pt(180,3.,12.4)]                 # la galerie des mineurs : du carreau à la cabine du foreur
ESC=[CA+V(1.4,0,2.2),CA+V(1.,.1,4.)]+tour_(26,160,20.3,26.8,20.4)+[pt(166.5,26.8,18.2),pt(169,26.8,16.4)]                    # l'escalier de la maison
ESC2=[pt(191,26.8,16.4),pt(193.5,26.8,18.2)]+tour_(200,250,27.,33.4,20.4)+[pt(256.5,33.6,18.2),pt(259,33.6,16.4)]
COU=[pt(195,65.4,15.),pt(197,65.5,17.4)]+tour_(203,326,65.7,74.,18.6)+[pt(332,74.2,15.6),pt(335,74.2,12.)]                 # le cou du géant : on entre par la gueule, on ressort entre les côtes
for P_,l_,h_ in((GAL,1.75,3.1),(ESC,1.45,2.9),(ESC2,1.45,2.9),(COU,1.6,3.1)):couloir_([tuple(p) for p in P_],l_,h_,.13)
JOUR_=[(62,22.05),(104,24.1),(138,25.7),(226,30.3)]                     # des fenêtres de l'escalier sur le vide
for a_,y_ in JOUR_:
    for u_ in np.arange(12.5,20.2,.7):creuse(pt(a_,y_+1.55,u_),(.95,.75,.95),.25,3.)
D=gaussian_filter(D,.5);print('volume',round(time.time()-t0,1));vv,ff,nr=rocher(56000)
exec(open('outils/forges_formes.py').read());exec(open('outils/forges_cuire.py').read())
OL,OP,OU,OUS,PI_,PIS,CHN,ME=tas('orgues_loin'),tas('orgues_pres',True),tas('oume'),tas('oume_sol',True),tas('pirate'),tas('pirate_sol',True),tas('chaines'),tas('menu',False,40.)
YP=-32.5;exec(open('outils/repaire_bati.py').read().split("g=np.random.default_rng(193)")[0])
exec(open('outils/forage_bati.py').read())
# ------------------------------------------------------------------ la couleur de chaque couche
tn=map_coordinates(N1,((vv-LO)/PAS).T,order=1,mode='nearest')[:,None];yv=vv[:,1]+2.2*tn[:,0]+.9*np.sin(vv[:,0]*.33+vv[:,2]*.27);COUL=np.array([(.235,.140,.135),(.270,.235,.315),(.345,.262,.185),(.130,.215,.290),(.135,.165,.235)]);k=np.searchsorted(COUCHES,yv);PR=COUL[k]
# des lits plus clairs et plus sombres, par paliers : on lit le temps dans la paroi
lit=np.sin(yv*1.35)+.6*np.sin(yv*.53+2.);PR=PR*np.where(lit>.75,1.28,np.where(lit<-.85,.74,1.))[:,None]*(1+tn*.5);PR=np.clip(PR,.03,1);tn=np.where(vv[:,1:2]<-12,tn,-.5)
L_=nappe(-274,-230,-251,-207,LAVE,5.);FEU['lac']=L_;dans(L_[0],L_[3],EL)
# l'ambiance propre à chaque hauteur, du rouge au bleu nuit
def voute_(P,N):
    Y_=[-36,-12,2,24,48,66,88];C_=np.array([(.105,.052,.068),(.230,.130,.165),(.230,.180,.280),(.240,.185,.140),(.085,.150,.215),(.240,.290,.400),(.470,.450,.460)]);return np.stack([np.interp(P[:,1],Y_,C_[:,i]) for i in range(3)],1)*(np.clip(N[:,1],0,1)*.55+.33+.12*np.abs(N[:,0]))[:,None]
SOL_=FO.unit(V(.16,1.,.10))
def jour_(P,N):
    """le jour tombe du hangar, entre les planches"""
    o=np.zeros((len(P),3),'f4');k=np.nonzero((N@SOL_>.02)&(P[:,1]<YT))[0]
    for i in range(0,len(k),60000):
        q=k[i:i+60000];t=sc.run((P[q]+N[q]*.06).astype('f4'),np.repeat(SOL_[None],len(q),0).astype('f4'),query='INTERSECT',output=1);l=(t['primID']<0)|(P[q,1]+t['tfar']*SOL_[1]>YT+1.);o[q]=(JOUR*5.*(l*np.clip(N[q]@SOL_,0,1)*np.clip((P[q,1]-30)/40,0,1))[:,None])
    return o
cuire(jour_,2.1,8.,1e9,voute_)
for n,t in(('vis',VIS),('herse',HER),('levier',LEV),('trappe',TR0),('trappe_fermee',TR1),('trappe_ouverte',TR2)):libre(n,endroit(t.fini()))
ranger('forage',60,1.1,COUCHES)
exec(open('outils/forage_scene.py').read())
