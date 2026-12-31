"""Fabrique le chantier du Boutefeu : une carrière à ciel ouvert, au sud de la cité, que la Main Noire creuse à la dynamite.
Usage : python3 outils/chantier.py   (depuis la racine du projet), puis
  godot -s outils/vers_godot.gd -- /tmp/chantier.json /tmp/chantier.bin scenes/region/chantier/     (sans --headless)
  godot --headless -s outils/habits.gd -- chantier
Mêmes outils que les autres salles des Chutes (canyon_*.py). Tout tourne autour du centre de la carrière, en (0, 0) :
on place les choses par leur angle (0 = est, 90 = nord, 180 = ouest, 270 = sud) et leur distance au centre.
  y = 7 : la banquette du nord, où l'on arrive ; y = 0 : le camp (ouest) et la mise à feu (est) ; y = -7 : les banquettes basses ; y = -14 : le fond.
Au sud, derrière un bouchon de roche, le cratère où le Boutefeu attend, centré en (0, 56)."""
import sys,os,json,math,time,numpy as np
sys.path.insert(0,os.path.dirname(__file__));os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
from scipy.ndimage import map_coordinates
from skimage.measure import marching_cubes
import fast_simplification as fs
t0=time.time();R=np.random.default_rng(83)
PAS=.5;LO=np.array([-58.,-22.,-52.]);HI=np.array([58.,40.,78.])
EAU=-100.
ZONE='chantier'
exec(open('outils/canyon_base.py').read())
SOLEIL=np.array([.62,1.22,-.58]);SOLEIL/=np.linalg.norm(SOLEIL)            # la même étoile que dans la cité, un peu plus haute : il est midi, le fond a sa part de soleil
# ------------------------------------------------------------------ le plan
RAD=math.pi/180
r2=np.hypot(x2,z2);a2=np.degrees(np.arctan2(-z2,x2))%360
YH,YC_,YB,YF=7.,0.,-7.,-14.                                              # la banquette du haut, le camp, les banquettes basses, le fond
R3,R2_,R1,R0=38.5,31.,24.5,17.5
def arc_(a,a0,a1,q=2.5):m=(a0+a1)/2;return lis((a1-a0)/2+q,(a1-a0)/2-q,np.abs(((np.asarray(a,float)-m+180)%360)-180))
HAUT_,MIL_,BAS__=[(48.,152.)],[(176.,252.),(298.5,372.)],[(196.,244.),(286.,342.)]
def dans_(a,L):o=0.;[o:=np.maximum(o,arc_(a,*q)) for q in L];return o
def RW(a):
    """la paroi du haut : elle se resserre au sud, devant le cratère"""
    a=np.asarray(a,float)%360;return R3-8.5*arc_(a,253.,301.,3.)+(bruit2(34*np.cos(a*RAD),34*np.sin(a*RAD),11,5)-.5)*3.2
def pol(a,r,y=0.):return np.array([r*math.cos(a*RAD),y,-r*math.sin(a*RAD)])
RW2=RW(a2);MN=(r2-RW2)[:,None,:]
def profil(y):
    """le bord de la roche à cette hauteur, pour chaque colonne : c'est lui qui fait les gradins"""
    h=RW2;m=h*(1-dans_(a2,HAUT_))+np.minimum(h,R2_)*dans_(a2,HAUT_);b=m*(1-dans_(a2,MIL_))+np.minimum(m,R1)*dans_(a2,MIL_);f=b*(1-dans_(a2,BAS__))+np.minimum(b,R0)*dans_(a2,BAS__)
    return h if y>=YH else m if y>=YC_ else b if y>=YB else f
MILIEU=lambda x:0.
sol=YF+(bruit2(x2,z2,8,11)-.5)*.35
bord=21.+(bruit2(x2,z2,18,9)-.5)*7;poids=np.ones_like(x2)
mur0=np.stack([r2-profil(y+.01)-.16*max(0.,y-9) for y in ys],1);CALME=.86
def tailles():
    """la roche est débitée : par endroits, des blocs carrés manquent dans les parois, de tailles inégales"""
    lig=np.floor((ys-YF)/2.35+.18).astype(int);h=np.random.default_rng(5).random((60,400));o=np.zeros_like(mur0,dtype='f4');gros=bruit2(a2*.55,r2*0,11,14)
    for k,y in enumerate(ys):
        l=lig[k]+8;u=a2*RAD*33/(2.9+1.6*h[l,399])+h[l,398]*7;c=np.floor(u).astype(int)%390;f=u-np.floor(u);v=h[l,c]
        ici=lis(.46,.56,bruit2(a2*.55+l*3.1,r2*0+y*.5,8,15));bordure=lis(0,.10,f)*lis(1.,.90,f)
        o[:,k]=np.where(v>.42,(.35+1.15*(v-.42)/.58)*bordure,0)*ici*lis(19,13,y)
    return o
mur0=(mur0-tailles()).astype('f4');exec(open('outils/canyon_parois.py').read());del CALME
D=D.astype('f4');exec(open('outils/canyon_rond.py').read())
# les gradins sont nets : le bruit de la paroi ne doit ni les bosseler, ni les ronger
for y,L,r0,r1 in((YH,HAUT_,R2_,None),(YC_,MIL_,R1,None),(YB,BAS__,R0,R1)):
    s=etage_(y,y+4.);w=dans_(a2,L);D[:,s]=np.where((w>.5)[:,None,:]&(r2>r0-.5)[:,None,:]&((r2<(RW2 if r1 is None else r1)-1.4))[:,None,:],np.minimum(D[:,s],-(Y[:,s]-y)),D[:,s])
def aplanir():
    """le sol des gradins, exactement à sa hauteur : tout ce qu'on y pose doit toucher terre"""
    for y,L,r0 in((YH,HAUT_,R2_),(YC_,MIL_,R1),(YB,BAS__,R0)):
        k=int(round((y-LO[1])/PAS));ok=(dans_(a2,L)>.5)&(r2>r0-.5)&(D[:,k-2]>.3)&(D[:,k+3]<-.3)
        for i in(-1,0,1):D[:,k+i]=np.where(ok,-i*PAS,D[:,k+i])
aplanir()
# ------------------------------------------------------------------ la rampe des wagonnets : du haut au camp, contre la paroi ouest
def rampe_wagons():
    global D
    b=(16.-np.abs(ecart(164.)))*RAD*r2;h=YH*np.clip((178.-a2)/28.,0,1);h=np.where(a2<150,YH,h);v=np.minimum(np.minimum(b,r2-30.6),45.-r2)[:,None,:];D=np.maximum(D,np.minimum(v,h[:,None,:]-Y))
    c=np.minimum(np.minimum(b+1.,r2-30.),RW2-.6-r2)[:,None,:];s=etage_(-1,14);D[:,s]=np.minimum(D[:,s],-np.minimum(c,Y[:,s]-h[:,None,:]))
rampe_wagons()
# ------------------------------------------------------------------ l'arrivée : une brèche dans la roche, étayée
BRECHE=[(0.,YH,-51.),(0.,YH,-36.)];couloir(BRECHE,4.2,4.4)
# ------------------------------------------------------------------ les galeries de mine, dans la roche de l'ouest
POUD=pol(174.,47.,3.2)                                                    # la poudrière
G1=[pol(128.,36.5,YH),pol(129.,45.,YH),pol(141.,47.,6.),pol(156.,47.,4.4),pol(168.,47.,3.2)];couloir(G1,3.2,3.3)
sl=coin(POUD+(0,1.8,0),(5.6,3.4,5.6),1.);D[sl]=smin(D[sl],-np.minimum(np.minimum(5.3+(bruit2(X[sl][:,0,:],Z[sl][:,0,:],3,4)-.5)[:,None,:]-np.hypot(X[sl]-POUD[0],Z[sl]-POUD[2]),Y[sl]-3.2),7.3-Y[sl]),.4)
G2=[pol(180.,47.,3.2),pol(189.,46.,1.6),pol(197.,44.,.1),pol(200.,36.5,YC_)];couloir(G2,3.2,3.3)
VEINE=pol(143.,54.5,6.);couloir([pol(143.,46.5,6.),pol(143.,50.5,6.)],2.4,2.2);couloir([pol(143.,50.,6.),VEINE],4.4,3.)      # la veine : une poche de cristal derrière un éboulis
BLIND=pol(118.,41.,YF);couloir([pol(118.,29.5,YF),pol(118.,37.,YF)],3.,3.1);couloir([pol(118.,38.5,YF),pol(118.,41.,YF)],6.,3.6)   # la réserve blindée, sous la banquette
# ------------------------------------------------------------------ la goulotte : du camp de l'est au fond, sur un filon de glace
GOUL=[pol(4.,36.5,YC_),pol(4.,42.5,-.2),pol(12.,45.,-2.4),pol(22.,45.5,-6.),pol(32.,45.,-10.),pol(40.,42.,-13.),pol(44.,37.,YF+.1)];couloir(GOUL,3.1,3.3,1.5);coulee(GOUL[1:],2.6)
# ------------------------------------------------------------------ le cratère du Boutefeu, et le passage qui y mène
CZ,RC=56.,15.
def cratere():
    global D
    d=np.hypot(x2,z2-CZ);v=(RC+(bruit2(x2,z2,6,33)-.5)*1.6-d)[:,None,:]+.14*np.maximum(Y+6,0)-(1.1*lis(.55,.95,(Y-YF)/8.%1.)*(Y>YF+3));D=smin(D,-np.minimum(v,Y-YF),.6).astype('f4')
cratere()
PASSE=[(0.,YF,26.),(0.,YF,44.)];couloir(PASSE,5.4,5.8)
# ------------------------------------------------------------------ des blocs tombés
_r=np.random.default_rng(21)
for a,q,t in((104.,24.,1.7),(66.,27.,1.3),(30.,30.,2.),(20.,24.,1.2),(138.,25.,1.5),(262.,24.5,1.6),(283.,25.5,1.3),(80.,17.,1.),(150.,20.,1.2),(350.,14.5,1.1),(205.,15.,1.2),(36.,35.,1.4)):
    c=pol(a,q,YF+t*.35);roc(tuple(c),(t*_r.uniform(.9,1.3),t*.95,t*_r.uniform(.9,1.3)),.25,_r.uniform(0,3))
for a,q in((20.,13.2),(75.,13.8),(130.,13.4),(205.,13.8),(338.,13.6)):t=_r.uniform(1.,1.7);roc((q*math.cos(a*RAD),YF+t*.3,CZ-q*math.sin(a*RAD)),(t*1.2,t,t),.3,_r.uniform(0,3))
SUSPENDUS=[];BLOCS=[];PAS_=[]
# ------------------------------------------------------------------ le bouchon : l'éboulis qui ferme le passage. Un maillage à part, qui saute
BOUCHON=np.array([0.,YF+2.6,33.5])
def bouchon():
    sl=coin(BOUCHON,(5.,5.,4.),1.);r=np.random.default_rng(6);v=np.full(X[sl].shape,-9.)
    for i in range(26):
        t=r.uniform(.9,1.75);c=BOUCHON+np.array([r.uniform(-2.5,2.5),r.uniform(-2.4,2.9),r.uniform(-1.6,1.6)]);w=r.uniform(.8,1.2,3)*t;e=(1-np.sqrt(((X[sl]-c[0])/w[0])**2+((Y[sl]-c[1])/w[1])**2+((Z[sl]-c[2])/w[2])**2))*min(w);v=smax(v,e,.12)
    v[[0,-1]]=-1;v[:,[0,-1]]=-1;v[:,:,[0,-1]]=-1;p,f,_,_=marching_cubes(v,0,spacing=(PAS,)*3);p=p+np.array([X[sl][0,0,0],Y[sl][0,0,0],Z[sl][0,0,0]]);p,f=fs.simplify(p.astype('f4'),f.astype('i4'),target_reduction=max(0.,1-2600/len(f)))
    g=np.gradient(v,PAS);q=((p-[X[sl][0,0,0],Y[sl][0,0,0],Z[sl][0,0,0]])/PAS).T;n=-np.stack([map_coordinates(a,q,order=1) for a in g],1);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;return p.astype(float),n,f
# ------------------------------------------------------------------ les lampes : la roche à l'ombre est peinte autour d'elles. x, y, z, force, portée, et 1 s'il y a une vraie lampe
LAMPES=[(*pol(a,q,y),f,p,v) for a,q,y,f,p,v in((90.,42.,YH+3.2,1.1,7.,1),(128.5,43.,YH+2.8,1.,6.,1),(141.,47.,8.6,1.,6.,0),(156.,47.,7.,1.,6.,1),(174.,47.,6.4,1.5,8.5,1),(190.,46.,4.2,1.,6.,0),(198.,42.,2.8,1.,6.,1),
    (143.,51.5,7.6,.9,5.,0),(118.,40.,YF+2.8,1.2,7.,1),(8.,44.,1.2,1.,6.,0),(20.,45.5,-2.8,1.,6.,1),(33.,45.,-7.4,1.,6.,0),(42.,40.,-10.6,1.,6.,0))]
LAMPES+=[(0.,YF+4.8,28.,1.1,7.,1),(0.,YF+4.8,41.,1.1,7.,1)]
LAMPES+=[(*pol(a,q,y),.7,6.,0) for a,q,y in((214.,33.,3.4),(238.,34.,3.2),(334.,33.,3.2),(356.,33.,3.2),(210.,22.,-4.4),(314.,22.,-4.4))]
PROJ=[(*(np.array([0,0,CZ])+pol(a,12.4,YF+4.6)),1.5,11.,1) for a in(62.,118.,232.,308.)]        # des projecteurs sur pied, tout autour du cratère
LAMPES+=PROJ
def humide(P):return np.zeros(len(P))
def frais(P):
    """la roche que la dynamite vient d'ouvrir : pâle, sans patine. Seul le haut des parois est ancien"""
    y=P[:,1];a=np.degrees(np.arctan2(-P[:,2],P[:,0]))%360;q=bruit2(a*.5,y,8,19)*.7+bruit2(a*.5,y,3.4,20)*.3;return lis(.50,.58,q)*lis(17.5,13.,y)*(1-lis(.45,.62,normale(P)[:,1]))
CIEL=26.;TRIANGLES=78000;VERT_HAUT=.10;VERT_OMBRE=.1
def MORCEAUX(P):
    """la roche en morceaux : quatre quartiers, et le cratère"""
    a=np.degrees(np.arctan2(-P[:,2],P[:,0]))%360;return np.where((P[:,2]>39.)&(np.abs(P[:,0])<24),4,(a//90).astype(int))
DEDANS=dict(taille=(1.7, 1.2, 1.7),creux=.34,bord=.30,triangles=88000,lampes=[(x,y,z,f*(.62 if (x,y,z,f,r,v) in PROJ else .95),r*.70) for x,y,z,f,r,v in LAMPES])          # les murs des pièces : outils/canyon_dedans.py
LUEUR_MIN=lambda P:.13+sum(f*np.exp(-(np.linalg.norm(P-np.array([x,y,z]),axis=1)/r)**2) for x,y,z,f,r,v in LAMPES)
exec(open('outils/canyon_peau.py').read())
_p,_n,_f=bouchon();_j=soleil(_p,_n);range_('roche_chantier_bouchon',_p,_n,np.stack([_j,_p[:,0]*0,_p[:,0]*0+.6,_p[:,0]*0+1.],1),np.stack([_p[:,0]*0+.25,_p[:,0]*0],1),sens(_p,_n,_f),pierre_de(_p,_n))
# ------------------------------------------------------------------ ce qui pousse encore : presque rien, et seulement en haut
def pave_(P):return (P[:,1]<16.)&(R.random(len(P))<.93)
PAVE=pave_;M_JONC=lambda P:P[:,1]>99;M_ARBRE=lambda P:P[:,1]>18;M_PEND=lambda P:P[:,1]>12;M_SOUCHE=lambda P:P[:,1]>18;M_NID=lambda P:P[:,1]>17;DENSITE=.40;LIANES=.30;CASE=(26.,26.)
exec(open('outils/canyon_flore.py').read())
PORTEE.update(herbe=28,fleur=26,caillou=34,coussin=36,fougere=34,jonc=34,pendante=44,liane=62,buisson=56,souche=44,nid=30,arbuste=90)
VOLEE=[]
ranger_coulees()
print('semis',{n:sum(c for p,c in SEMES.values() if p==n) for n in PORTEE},'triangles de plantes',sum(TRI[p]*c for p,c in SEMES.values()))
json.dump({'maillages':MA,'semis':SE},open('/tmp/chantier.json','w'));open('/tmp/chantier.bin','wb').write(BIN)
print('rangé',len(MA),'maillages',len(SE),'semis',round(time.time()-t0,1))
if not os.environ.get('SANS_SCENE'):exec(open('outils/chantier_scene.py').read())
