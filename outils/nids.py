"""Fabrique les Nids : la grande falaise au-dessus de la cité, ses aiguilles de pierre et sa mer de nuages. C'est là qu'on trouve le Grappin.
Usage : python3 outils/nids_pieces.py et python3 outils/nids.py   (depuis la racine du projet), puis
  godot -s outils/vers_godot.gd -- /tmp/nids.json /tmp/nids.bin scenes/region/nids/     (sans --headless)
  godot --headless -s outils/habits.gd -- nids
Mêmes outils que les autres salles des Chutes (canyon_*.py). La falaise est en fer à cheval autour de (0, 0), ouverte au nord sur le ciel :
on place les choses par leur angle (0 = est, 90 = nord, 180 = ouest, 270 = sud) et leur distance au centre.
  y = 0 : les nuages ; y = 12 : l'arrivée, au sud ; on monte par l'ouest (14,5 ; 21 ; 28) jusqu'à la tour du fileur ; puis, au bout du fil,
  l'aiguille du nord (29,5), le grand nid (34, à l'est) et, au milieu, l'aiguille de l'escalier (39)."""
import sys,os,json,math,time,numpy as np
sys.path.insert(0,os.path.dirname(__file__));os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
from scipy.ndimage import map_coordinates
from skimage.measure import marching_cubes
import fast_simplification as fs
t0=time.time();R=np.random.default_rng(97)
PAS=.5;LO=np.array([-61.,-7.,-52.]);HI=np.array([61.,58.,60.])
EAU=-100.
ZONE='nids'
exec(open('outils/canyon_base.py').read())
SOLEIL=np.array([.80,.86,-.20]);SOLEIL/=np.linalg.norm(SOLEIL)            # le matin : l'étoile est à l'est. Elle éclaire en plein la paroi où l'on grimpe, et rase celle de l'arrivée
# ------------------------------------------------------------------ le plan
RAD=math.pi/180
r2=np.hypot(x2,z2);a2=np.degrees(np.arctan2(-z2,x2))%360
YA,YB_,YC_,YD,YT,YN,YG,YM,YS=12.,14.5,21.,28.,28.5,29.5,34.,39.,15.5      # l'arrivée, puis les corniches de l'ouest, la tour, l'aiguille du nord, le grand nid, l'escalier, son épaule
def RW(a):
    """la falaise, à cet angle : sa distance au centre, au pied"""
    a=np.asarray(a,float)*RAD;return 40.+(bruit2(40*np.cos(a),40*np.sin(a),17,6)-.5)*6
def evase(y):return .07*np.maximum(y-10,0)                               # elle recule un peu en montant
def RY(a,y):return float(RW(a)+evase(np.float64(y)))
def pol(a,r,y=0.):return np.array([r*math.cos(a*RAD),y,-r*math.sin(a*RAD)])
def au_mur(a,m,y):return pol(a,RY(a,y)+m,y)
RW2=RW(a2);MN=(r2-RW2)[:,None,:]
MILIEU=lambda x:0.
sol=np.full_like(x2,-40.);bord=46.5+(bruit2(x2,z2,20,9)-.5)*9;poids=np.ones_like(x2)
OUVERT=np.abs(((a2-90.+180)%360)-180)                                      # l'écart avec le nord : là, il n'y a pas de falaise
mur0=((r2-RW2)-34.*lis(51,40,OUVERT))[:,None,:]-evase(Y);CALME=.5
exec(open('outils/canyon_parois.py').read())
del CALME;D=D.astype('f4')
exec(open('outils/canyon_rond.py').read())
CREUX_=[]
def corniche(yl,a0,a1,avance,dedans,haut):
    """un replat le long de la falaise, qui avance au-dessus du vide et entre un peu dans la roche"""
    global D
    s=etage_(yl-10,yl+1);m=(r2-RW2)[:,None,:]-evase(yl);b=((a1-a0)/2-np.abs(ecart((a0+a1)/2)))*RAD*r2+(bruit2(x2,z2,5,51)-.5)*1.2
    v=np.minimum(np.minimum(m+avance+(bruit2(x2,z2,4.5,52)-.5)[:,None,:]*1.3+(Y[:,s]-yl)*.62,yl-Y[:,s]),b[:,None,:]);D[:,s]=smax(D[:,s],v,.5)
    CREUX_.append((yl,m,b,dedans,haut))
def creuser_corniches():
    global D
    for yl,m,b,dedans,haut in CREUX_:
        s=etage_(yl-1,yl+haut+1);v=np.minimum(np.minimum(np.minimum(dedans-m,Y[:,s]-yl),yl+haut-Y[:,s]),b[:,None,:]+1.2);D[:,s]=smin(D[:,s],-v,.5)
# ------------------------------------------------------------------ les corniches : l'arrivée, puis la montée de l'ouest, et le grand nid à l'est
C1,C2,C3,C4,C5=(248.,297.),(209.,228.),(184.5,203.),(141.,171.),(316.,352.)
corniche(YA,*C1,4.6,2.,5.);corniche(YB_,*C2,4.6,2.,4.6);corniche(YC_,*C3,4.4,1.8,4.6);corniche(YD,*C4,5.,2.2,6.);corniche(YG,*C5,8.,2.4,7.)
creuser_corniches()
# ------------------------------------------------------------------ les aiguilles : des colonnes de pierre plantées dans les nuages, plus larges en haut
GR_=(bruit3(7,31)-.5).astype('f4')
def aiguille(c,y,haut_r,mil,base,g=0.,col=8.):
    """c : son milieu ; y : son sommet, plat ; haut_r, mil, base : ses rayons en haut, à mi-hauteur, dans les nuages"""
    e=max(haut_r,base)+2.5;sl=coin((c[0],(y+LO[1])/2,c[2]),(e,(y-LO[1])/2+1,e),.5);Yq=Y[sl];d=np.hypot(X[sl]-c[0],Z[sl]-c[2])
    q=mil+(haut_r-mil)*lis(y-col,y-1.4,Yq)+(base-mil)*lis(y-13,-7,Yq);u=strate_y(X[sl],Yq,Z[sl])/3.1+g;f=u-np.floor(u);t=np.random.default_rng(int(g*10)+3).random(60)[np.floor(u).astype(int)%60]
    q=q+GR_[sl]*3.*lis(y-.6,y-2.6,Yq)+(t*1.1-.35)*lis(.05,.3,f)*lis(1.,.86,f)*lis(y-1.,y-3.,Yq);D[sl]=np.maximum(D[sl],np.minimum(q-d,y-Yq))
T_C=np.array([-16.,0,-12.]);N_C=np.array([17.5,0,-20.]);M_C=np.array([4.,0,8.]);S_C=np.array([4.,0,19.6]);L_C=np.array([-9.,0,21.]);B_C=T_C+pol(252.,11.2)     # la tour, l'aiguille du nord, celle de l'escalier et son épaule, l'aire oubliée, le balcon
aiguille(T_C,YT,8.4,6.2,9.,.3);aiguille(N_C,YN,5.8,3.8,6.5,1.7);aiguille(M_C,YM,7.8,5.,8.,2.4,9.);aiguille(L_C,13.,3.4,2.4,4.6,3.1,5.)
DN=np.array([N_C[0]-(-8.),0,N_C[2]+12.]);DN/=np.linalg.norm(DN);aiguille(N_C+DN*6.,41.5,2.9,3.1,5.,4.2,5.)       # derrière l'aiguille du nord, une dent plus haute : elle arrête celui qui arrive trop vite
aiguille(S_C,YS,4.4,3.2,5.,5.5,5.);aiguille(B_C,19.5,3.4,2.2,4.,6.6,4.)
GUETS=[(np.array([-17.,0,-39.]),37.,2.8,2.4,5.),(np.array([31.,0,-39.]),24.,2.6,2.2,4.6),(np.array([3.,0,-45.]),17.,3.,2.4,5.),(np.array([-33.,0,-31.]),18.,2.4,2.,4.),(np.array([14.,0,27.]),9.,2.,1.7,3.6)]     # d'autres dents, pour les bêtes
for i,(c,y,a_,b_,e_) in enumerate(GUETS):aiguille(c,y,a_,b_,e_,7.+i*1.3,5.)
# des ponts de pierre naturels : l'un, cassé, mène à la tour ; un autre, très haut, relie la falaise à une dent
P0=pol(153.,RY(153.,YD)-3.6,YD);_d=(P0-T_C)*(1,0,1);_d/=np.linalg.norm(_d);P1=T_C+_d*7.4+(0,YT,0);PONT=[P0,(P0+P1)/2+(0,.35,0),P1]
def pont(P,larg,ep,trou=None):
    """une arche : le dessus suit P, le dessous est creusé en voûte"""
    Q=trace_(P,.7);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];L/=L[-1]
    for p,t in zip(Q,L):
        if trou and trou[0]<t<trou[1]:continue
        e=ep*(1+2.6*abs(2*t-1)**2.2);sl=coin((p[0],p[1]-e/2,p[2]),(larg,e/2+.6,larg),.4);d=np.hypot(X[sl]-p[0],Z[sl]-p[2]);D[sl]=np.maximum(D[sl],np.minimum(np.minimum(larg/2-d+.18*(p[1]-Y[sl])*0,p[1]-Y[sl]),Y[sl]-p[1]+e+GR_[sl]*1.6))
pont(PONT,3.,1.1,(.40,.76))
A0=pol(131.,RY(131.,37.)+.5,36.5);A1=GUETS[0][0]+(0,36.,0);pont([A0,(A0+A1)/2+(0,2.6,0),A1],2.6,1.2)
# ------------------------------------------------------------------ les nids : une galette de terre et de branches. Les branches sont dans nids_scene.py ; ici, ce qui porte
NIDS=[]
def nid(c,r,h=.0,n=90,pend=False,ouvert=None,oeufs=0,petits=0,drapes=3):
    """c : le fond du nid ; r : son rayon ; h : la hauteur du rebord qui arrête (0 : rien qui gêne) ; ouvert : l'angle où l'on entre"""
    c=np.array(c,float);NIDS.append(dict(c=c,r=r,h=h,n=n,ouvert=ouvert,oeufs=oeufs,petits=petits,drapes=drapes,pend=pend))
    if pend:roc(tuple(c-(0,.7,0)),(r,1.5,r),.2,plat=c[1])
    if h:
        sl=coin(c,(r+1,h+1,r+1),.4);dx,dz=X[sl]-c[0],Z[sl]-c[2];d=np.hypot(dx,dz);v=np.minimum(h*(1-((d-r)/.95)**2)-(Y[sl]-c[1]),Y[sl]-c[1]+.8)
        if ouvert is not None:v=np.where(np.abs(((np.degrees(np.arctan2(-dz,dx))-ouvert+180)%360)-180)<1.7/r/RAD,-2.,v)
        D[sl]=np.maximum(D[sl],np.where(np.abs(d-r)<.95,v,-2.))
nid(au_mur(243.4,-2.4,13.2),2.1,pend=True,n=80,drapes=4)                 # le premier, accroché au-dessus du vide : on marche dessus
nid(au_mur(159.5,-1.3,YD),2.9,.7,n=150,ouvert=250.,oeufs=0,drapes=6)       # un grand nid abandonné, à l'ouest
GN=au_mur(334.,-3.4,YG);nid(GN,4.7,.95,n=300,ouvert=155.,oeufs=3,petits=3,drapes=12)      # le grand nid
nid(L_C+(0,13.,0),2.3,.45,n=110,ouvert=160.,drapes=5)                      # l'aire oubliée
for c,y,a_,b_,e_ in GUETS[:4]:nid(c+(0,y,0),a_*.72,n=70,oeufs=2,drapes=2)
nid(N_C+DN*6.+(0,41.5,0),1.9,n=80,oeufs=1,drapes=3)
nid(au_mur(262.,.3,YA),1.3,n=46,oeufs=0,drapes=2);nid(au_mur(199.5,.2,YC_),1.5,n=56,oeufs=2,drapes=2);nid(au_mur(280.5,.3,YA),1.3,n=50,petits=2,drapes=2)
# ------------------------------------------------------------------ des niches partout dans la falaise : de près ou de loin, chacune a son nid
NICHES=[]
def niches():
    r=np.random.default_rng(23);n=0
    while len(NICHES)<54 and n<900:
        n+=1;a=r.uniform(140.,400.)%360;y=r.uniform(6.,43.);q=next((s_ for s_ in np.arange(30.,54.,.25) if lit0(pol(a,s_,y))>0),None)
        if q is None or lit0(pol(a,q+3.4,y))<1. or lit0(pol(a,q-2.6,y))>-1. or any(abs(y-yl-1.5)<3.6 and abs(((a-(b0+b1)/2+180)%360)-180)<(b1-b0)/2+3 for yl,b0,b1 in((YA,*C1),(YB_,*C2),(YC_,*C3),(YD,*C4),(YG,*C5),(16.,229.,242.))):continue
        p=pol(a,q+.5,y);e=r.uniform(.8,1.7)
        if any(np.linalg.norm(p-c)<3.6 for c,_,_ in NICHES):continue
        vide(tuple(p),(1.5*e,1.05*e,1.5*e),.3);NICHES.append((pol(a,q+.45,y-.72*e),e,a))
def lit0(p):return float(map_coordinates(D,((np.asarray(p,float)-LO)/PAS)[:,None],order=1,mode='nearest')[0])
niches()
# ------------------------------------------------------------------ l'arrivée : un couloir dans la roche
ANG_E=272.;ARR=[pol(ANG_E,59.,YA),pol(ANG_E,RY(ANG_E,YA)+1.,YA)];couloir(ARR,3.4,4.)
# ------------------------------------------------------------------ au bout de la corniche de l'arrivée, une galerie qui descend vers le Grand Vide
VID_=289.5;VIDE_=[pol(VID_,RY(VID_,YA)-.6,YA),pol(VID_,RY(VID_,YA)+3.,YA),pol(VID_-1.,RY(VID_,YA)+10.5,YA-.6)];couloir(VIDE_,3.2,3.6)
# ------------------------------------------------------------------ la crèche : une grotte où grandissent les petits. On la traverse pour monter
CR_=pol(214.,RW(214.)+12.5,YB_)
def creche():
    global D
    sl=coin(CR_+(0,3,0),(8.5,5.,8.5),1.);v=np.minimum(np.minimum(7.2+GR_[sl]*4.-np.hypot(X[sl]-CR_[0],Z[sl]-CR_[2]),Y[sl]-YB_),YB_+5.6+GR_[sl]*3.-.10*(np.hypot(X[sl]-CR_[0],Z[sl]-CR_[2]))-Y[sl]);D[sl]=smin(D[sl],-v,.5)
couloir([pol(219.,RY(219.,YB_)-1.,YB_),pol(218.,RW(218.)+7.,YB_)],3.2,3.3);creche()
MONT=[pol(208.5,RW(208.)+12.5,YB_),pol(203.,RW(203.)+11.,16.2),pol(197.5,RW(197.)+8.,18.8),pol(194.,RW(194.)+4.6,20.7),pol(193.,RY(193.,YC_)-.6,YC_)];couloir(MONT,3.,3.3)
for a,y in((214.5,17.6),(209.6,17.9),(224.,17.2)):boite(-1,a,RW(a)-3.,RW(a)+7.6,y,y+1.9,1.7,k=.4)     # des lucarnes sur le vide
TER=pol(228.6,RW(228.)+14.6,YB_);couloir([pol(221.5,RW(221.)+13.4,YB_),TER],1.7,1.12);couloir([TER,TER+pol(228.6,1.8)],4.4,2.4)      # le terrier : il faut se baisser
nid(CR_+pol(60.,3.4),1.7,.5,n=80,petits=3,drapes=4);nid(CR_+pol(300.,4.3),1.35,.4,n=60,oeufs=3,drapes=3);nid(CR_+pol(200.,4.2),1.5,.45,n=70,petits=2,drapes=4);nid(CR_+pol(130.,4.7),1.1,n=46,oeufs=2,drapes=2)
_r=np.random.default_rng(31)
for k in range(22):
    # des stalactites : la grotte est vieille, l'eau y a coulé
    a,q=_r.uniform(0,360),_r.uniform(1.6,6.6);p=CR_+pol(a,q);h=next((h_ for h_ in np.arange(2.,7.5,.1) if lit0(p+(0,h_,0))>0),None)
    if h is None:continue
    L=_r.uniform(.7,2.1);w=_r.uniform(.28,.55);sl=coin(p+(0,h-L/2,0),(w+.3,L/2+.8,w+.3),.4);t=np.clip((p[1]+h+.5-Y[sl])/(L+.5),0,1.2);D[sl]=np.maximum(D[sl],np.where(t<=1,w*(1-t)**.8-np.hypot(X[sl]-p[0],Z[sl]-p[2]),-3.))
# ------------------------------------------------------------------ la tour du fileur : ronde, en terre claire, avec un dôme. Deux portes
TC=T_C+(-1.6,0,0);RT,HT=4.8,6.6
def tour_fileur():
    global D
    sl=coin((TC[0],YT+5.,TC[2]),(RT+1.6,8.5,RT+1.6),.5);dx,dz=X[sl]-TC[0],Z[sl]-TC[2];d=np.hypot(dx,dz);yy=Y[sl]-YT
    q=RT+.55*lis(1.6,0,yy)-.35*lis(1.5,5.5,yy);v=np.minimum(q-d,HT-yy);v=np.maximum(v,(1-np.sqrt((d/(RT-.5))**2+(np.maximum(yy-HT+.6,0)/3.1)**2))*3.1);D[sl]=np.maximum(D[sl],np.where(yy>-1,v,-9))
    i=np.minimum(np.minimum(RT-1.05-d,yy),HT-1.1-yy);i=np.maximum(i,np.minimum((1-np.sqrt((d/(RT-1.4))**2+(np.maximum(yy-HT+1.1,0)/2.2)**2))*2.2,yy-3));D[sl]=np.minimum(D[sl],-i)
    for a,l,y0,h in((AO,2.,0.,2.8),(AE,2.2,0.,2.9),(AO+92.,1.3,2.2,1.5),(AO-86.,1.3,2.2,1.5)):
        t=np.abs(((np.degrees(np.arctan2(-dz,dx))-a+180)%360)-180)*RAD*d;D[sl]=np.where(d>1.5,np.minimum(D[sl],-np.minimum(np.minimum(l/2-t,yy-y0),y0+h-yy-.35*(t/(l/2))**2)),D[sl])
AO=math.degrees(math.atan2(-(P1[2]-TC[2]),P1[0]-TC[0]))%360;AE=math.degrees(math.atan2(-DN[2],DN[0]))%360
tour_fileur()
# ------------------------------------------------------------------ sous la tour, un atelier creusé dans l'aiguille : on y descend par le balcon
AT_=252.;ATE=T_C+(0,19.5,0)
sl=coin(ATE+(0,1.5,0),(4.4,3.,4.4),.5);D[sl]=np.minimum(D[sl],-np.minimum(np.minimum(3.7+GR_[sl]*1.6-np.hypot(X[sl]-ATE[0],Z[sl]-ATE[2]),Y[sl]-19.5),22.9-Y[sl]))
couloir([ATE+pol(AT_,1.),ATE+pol(AT_,9.6)],2.,2.7)
# ------------------------------------------------------------------ le vieux torrent : du grand nid au départ, une glissade dans la roche
TOR=[pol(350.,RY(350.,YG)-1.4,YG),pol(348.,RY(348.,YG)+1.6,YG-.1),pol(343.,RW(343.)+5.6,31.9),pol(334.,RW(334.)+7.4,27.8),pol(325.,RW(325.)+7.4,23.8),pol(316.,RW(316.)+7.,20.),pol(307.,RW(307.)+6.,16.2),pol(300.,RW(300.)+4.,13.2),pol(295.,RY(295.,YA)-.2,YA+.05)]
couloir(TOR[:3],4.6,3.8,1.5);couloir(TOR,3.2,3.4,1.5);coulee(TOR[1:],2.6)
for a,y in((328.,26.2),(312.,19.4)):boite(-1,a,RW(a)-3.,RW(a)+5.,y,y+1.7,2.,k=.3)
# ------------------------------------------------------------------ la grande arche de l'escalier, au sommet de l'aiguille du milieu : voir nids_scene.py
SUSPENDUS=[];BLOCS=[];PAS_=[]
# ------------------------------------------------------------------ les lampes : la roche à l'ombre est peinte autour d'elles. x, y, z, force, portée, et 1 s'il y a une vraie lampe
LAMPES=[(*(CR_+(0,2.6,0)),1.45,9.,1),(*(MONT[1]+(0,2.3,0)),1.,5.5,0),(*(MONT[2]+(0,2.3,0)),1.,5.5,1),(*(TER+pol(228.6,1.2)+(0,1.5,0)),1.1,4.5,1),(*(ATE+(0,2.2,0)),1.3,5.5,1),(*(TC+(0,YT+3.6,0)),1.5,6.5,1),(*pol(ANG_E,52.,YA+2.8),1.,6.5,1),(*(VIDE_[1]+(0,2.6,0)),1.,6.,1)]
LAMPES+=[(*(TOR[i]+(0,2.4,0)),1.1,6.,0) for i in range(1,8)]
def humide(P):
    """le bord des corniches et le dessus des aiguilles sont verts : c'est là que les nuages se posent"""
    x,y,z=P[:,0],P[:,1],P[:,2];r_=np.hypot(x,z);a=np.degrees(np.arctan2(-z,x))%360;m=r_-RW(a)-evase(y)
    v=.36+.55*np.exp(-((m+3.8)/1.7)**2)+.35*(r_<33)+.25*lis(30,44,y)+.3*lis(9,2,y)
    for q in NIDS:v=v-1.2*np.exp(-(np.linalg.norm(P-q['c'],axis=1)/(q['r']+.8))**4)
    return np.clip(v,0,1)
def frais(P):
    """la terre claire de la tour, lisse et sans strates"""
    d=np.hypot(P[:,0]-TC[0],P[:,2]-TC[2]);return ((d<RT+.75)&(P[:,1]>YT+.12)&(P[:,1]<YT+HT+4.)).astype(float)
CIEL=54.;TRIANGLES=84000;VERT_HAUT=.22;VERT_OMBRE=.45
def MORCEAUX(P):
    """la roche en morceaux : quatre quartiers de falaise, et les aiguilles une par une"""
    r_=np.hypot(P[:,0],P[:,2]);a=np.degrees(np.arctan2(-P[:,2],P[:,0]))%360;k=np.where(a<100,0,np.where(a<195,1,np.where(a<250,2,np.where(a<300,3,4))))
    C=np.array([T_C,N_C,M_C,L_C]);n=5+np.argmin(np.hypot(P[:,None,0]-C[None,:,0],P[:,None,2]-C[None,:,2]),1);return np.where(r_<np.where(a<165,30.,33.),n,k)
def VERT_MAX(P):
    """rien ne verdit dans la tour, l'atelier, la crèche, ni au fond des nids"""
    v=np.ones(len(P));y=P[:,1];v[(np.hypot(P[:,0]-TC[0],P[:,2]-TC[2])<RT+.3)&(y>YT-.6)]=0;v[np.linalg.norm(P-ATE-(0,1.5,0),axis=1)<5.2]=0;v[np.linalg.norm((P-CR_-(0,2.,0))*(1,1.2,1),axis=1)<9.6]=0;v[np.linalg.norm(P-TER,axis=1)<4.4]=0
    for q in NIDS:v[np.linalg.norm(P-q['c'],axis=1)<q['r']+.35]=0
    return v
DEDANS=dict(taille=(2.05, 1.05, 2.05),creux=.34,bord=.30,triangles=90000,loin=lambda v:(lit(mur0,v)>14)&(v[:,1]>30),lampes=[(x,y,z,f*1.5,r*.68) for x,y,z,f,r,v in LAMPES])          # les murs des pièces : outils/canyon_dedans.py
LUEUR_MIN=lambda P:.15+sum(f*np.exp(-(np.linalg.norm(P-np.array([x,y,z]),axis=1)/r)**2) for x,y,z,f,r,v in LAMPES)
_peau=open('outils/canyon_peau.py').read()
for a_,b_ in(('D[[0,-1]]=3;D[:,0]=3;D[:,:,[0,-1]]=3',''),("(lit(mur0,v)>11)&(v[:,1]>30)","(lit(mur0,v)>14)&(v[:,1]>30)")):assert _peau.count(a_)==1;_peau=_peau.replace(a_,b_)    # le nord est ouvert, et le bas se perd dans les nuages : on ne ferme pas le volume
exec(_peau)
# ------------------------------------------------------------------ ce qui pousse
def pave_(P):
    y=P[:,1];dedans=(np.linalg.norm((P-CR_)*(1,0,1),axis=1)<9)&(np.abs(y-YB_-2)<4);tr_=(np.hypot(P[:,0]-TC[0],P[:,2]-TC[2])<RT+.2)&(y>YT-.5)&(y<YT+5);at=(np.linalg.norm(P-ATE,axis=1)<5)
    n=np.zeros(len(P),bool)
    for q in NIDS:n|=np.linalg.norm(P-q['c'],axis=1)<q['r']+.5
    return dedans|tr_|at|n|(y<1.)|((np.hypot(P[:,0]-M_C[0],P[:,2]-M_C[2])<5.4)&(y>YM-1))
PAVE=pave_;M_JONC=lambda P:P[:,1]>99;M_ARBRE=lambda P:(P[:,1]>30)|(np.hypot(P[:,0],P[:,2])>RW(np.degrees(np.arctan2(-P[:,2],P[:,0]))%360)-1.5);M_SOUCHE=lambda P:P[:,1]>99;M_PEND=lambda P:(P[:,1]>5)&(np.linalg.norm((P-CR_)*(1,.6,1),axis=1)>9.5);M_NID=lambda P:P[:,1]>99;DENSITE=.72;LIANES=.9;CASE=(26.,26.)
import grottes_flore as _FL
if not hasattr(_FL.M,'_tour'):
    # les pièces tournées (buissons, coussins, cailloux) sortaient à l'envers : le dessus dans l'ombre. Ici on les remet à l'endroit
    _FL.M._tour=_FL.M.tour
    def _tour(s,*a,**k):q=len(s.f);_FL.M._tour(s,*a,**k);s.f[q:]=[(x,z,y) for x,y,z in s.f[q:]]
    _FL.M.tour=_tour
exec(open('outils/canyon_flore.py').read())
PORTEE.update(herbe=30,fleur=28,caillou=28,coussin=44,fougere=36,pendante=48,liane=80,buisson=62,arbuste=150)
VOLEE=[]
ranger_coulees()
print('semis',{n:sum(c for p,c in SEMES.values() if p==n) for n in PORTEE},'triangles de plantes',sum(TRI[p]*c for p,c in SEMES.values()))
# ------------------------------------------------------------------ les draps volés aux séchoirs de la cité : accrochés partout, ils bougent au vent
DRAPS=[(.24,.30,.56),(.50,.22,.38),(.34,.62,.50),(.90,.84,.70),(.24,.30,.56),(.34,.62,.50)]
def drap(m,p,u,larg,haut,c,ph):
    """un drap pendu par le haut : p = le milieu de son bord, u = sa direction"""
    p=np.array(p,float);u=np.array(u,float)*(1,0,1);u/=np.linalg.norm(u);n=np.array([-u[2],0,u[0]]);o=len(m.v);nx,ny_=4,7
    for j in range(ny_+1):
        t=j/ny_
        for i in range(nx+1):
            s=i/nx-.5;bas=haut*t*(1+.10*math.sin(s*9+ph)+(.16*math.sin(s*23+ph*2) if j==ny_ else 0));l=larg*(1-.12*math.sin(math.pi*t));q=p+u*s*l-np.array([0,bas+.10*larg*(1-4*s*s)*(1-t),0])+n*.14*math.sin(s*6+ph+t*3)*(.3+t);m.pt(tuple(q),np.array(c)*(1.10 if (i+int(ph*3))%2 else .92)*(1-.16*t),0.,.95*t**1.3)
    for j in range(ny_):
        for i in range(nx):q=o+j*(nx+1)+i;m.f+=[(q,q+nx+1,q+1),(q+1,q+nx+1,q+nx+2)]
_m=FL.M();_r=np.random.default_rng(8)
for k,(a,m_,y,l,h) in enumerate(((256.,-4.4,YA-.1,1.6,3.4),(281.,-4.5,YA-.1,2.,4.6),(214.,-4.4,YB_-.1,1.8,4.2),(224.,-4.5,YB_-.1,1.4,2.8),(190.,-4.2,YC_-.1,1.9,4.8),(200.5,-4.1,YC_-.1,1.3,3.),(148.,-4.8,YD-.1,2.,5.),(165.5,-4.8,YD-.1,1.7,3.8),(321.5,-7.8,YG-.1,1.8,4.),(329.,-7.9,YG-.1,2.4,6.4),(338.,-7.9,YG-.1,2.,5.2),(345.,-7.6,YG-.1,1.5,3.4))):
    drap(_m,au_mur(a,m_,y),(-math.sin(a*RAD),0,-math.cos(a*RAD)),l,h,DRAPS[k%6],k*1.7)
for k,(c,r_,y) in enumerate(((T_C,8.3,YT),(T_C,8.3,YT),(N_C,5.7,YN),(N_C,5.7,YN),(M_C,7.7,YM),(L_C,3.3,13.),(N_C+DN*6.,2.8,41.5),(GUETS[0][0],2.7,37.),(GUETS[2][0],2.9,17.))):
    a=(205.,335.,250.,20.,200.,200.,240.,300.,270.)[k];drap(_m,c+pol(a,r_,y-.1),(-math.sin(a*RAD),0,-math.cos(a*RAD)),_r.uniform(1.3,2.1),_r.uniform(2.6,5.2),DRAPS[(k+2)%6],k*2.3)
# les fils d'or du fileur : du toit de la tour à travers tout le vide, avec des lés de tissu
SOM=TC+(0,YT+HT+4.1,0);_h=lambda a,y:au_mur(a,-.3,y)
FILS=[N_C+DN*6.+(0,42.3,0),GUETS[0][0]+(0,37.8,0),_h(170.,42.),_h(207.,40.),_h(148.,40.),M_C+(-3.9,YM+7.9,-6.4),_h(236.,38.),_h(262.,40.)]
def fil_(k,n=9):q=FILS[k];d=np.linalg.norm(q-SOM);t=np.linspace(0,1,n+1)[:,None];return SOM*(1-t)+q*t-np.array([0,1,0])*d*.055*4*t*(1-t)
for k in range(len(FILS)):
    P=fil_(k,40);d=P[-1]-P[0]
    for i in range(5,38,3):
        if _r.random()<.62:drap(_m,P[i]-(0,.02,0),d,_r.uniform(.6,1.),_r.uniform(.8,1.9),DRAPS[int(_r.integers(6))],k+i*1.3)
# des cordes à linge oubliées, d'une paroi à l'autre et d'une aiguille à la suivante
def corde_(a,b,fl,n):
    a=np.array(a,float);b=np.array(b,float);CORDES.append((a,b,fl))
    for i in range(n):
        t=(i+.7)/(n+.4)
        if _r.random()<.75:drap(_m,a*(1-t)+b*t-np.array([0,fl*4*t*(1-t),0]),b-a,_r.uniform(.8,1.3),_r.uniform(1.2,2.4),DRAPS[int(_r.integers(6))],i*1.9)
CORDES=[]
corde_(_h(300.,22.),_h(322.,27.),1.4,9);corde_(_h(340.,24.),_h(8.,30.),2.,12);corde_(_h(12.,20.),_h(34.,25.),1.8,9);corde_(_h(256.,24.),_h(286.,26.),1.8,11);corde_(_h(204.,30.),_h(182.,33.),1.4,9);corde_(L_C+pol(200.,3.)+(0,14.6,0),_h(238.,24.),1.2,8);corde_(GUETS[1][0]+(0,24.5,0),_h(44.,30.),1.4,7)
range_('sechoirs',*_m.fin())
# les pays d'à côté : d'autres dents de pierre, loin dans la mer de nuages
lointain([(-64.,-104.,11.,46.,1),(-22.,-150.,15.,64.,2),(46.,-120.,9.,38.,3),(96.,-92.,14.,58.,4),(16.,-210.,22.,84.,5),(-122.,-60.,16.,52.,6),(-104.,-170.,24.,96.,7),(118.,-190.,26.,78.,8),(150.,-60.,15.,44.,9),(70.,-250.,30.,110.,10),(-40.,-86.,5.,24.,11)])
json.dump({'maillages':MA,'semis':SE},open('/tmp/nids.json','w'));open('/tmp/nids.bin','wb').write(BIN)
print('rangé',len(MA),'maillages',len(SE),'semis',round(time.time()-t0,1))
if not os.environ.get('SANS_SCENE'):exec(open('outils/nids_scene.py').read())
