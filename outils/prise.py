"""Fabrique la prise d'eau : l'endroit où l'aqueduc des Dunes puise dans les Chutes. L'eau y court encore, parce que l'aqueduc l'appelle.
Usage : python3 outils/prise_pieces.py, godot --headless -s outils/portes_range.gd -- prise_pieces prise_pieces, puis python3 outils/prise.py, puis
  godot -s outils/vers_godot.gd -- /tmp/prise.json /tmp/prise.bin scenes/region/prise/     (sans --headless)
  godot --headless -s outils/habits.gd -- prise
Mêmes outils que les autres salles des Chutes (canyon_*.py). Au centre (0, 0), un puits ouvert sur le ciel, où tournent les roues. Tout se dit en angle, distance et hauteur.
On entre par l'ouest, à contre-courant dans le collecteur (y = 0) ; on monte par les roues jusqu'à y = 20 ; un long toboggan fait le tour du puits et descend à l'aqueduc (y = -24)."""
import sys,os,json,math,time,numpy as np
sys.path.insert(0,os.path.dirname(__file__));os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
from scipy.ndimage import map_coordinates
from skimage.measure import marching_cubes
import fast_simplification as fs
t0=time.time();R=np.random.default_rng(71)
PAS=.5;LO=np.array([-66.,-36.,-33.]);HI=np.array([36.,52.,33.])
EAU=-100.
ZONE='prise'
exec(open('outils/canyon_base.py').read())
RAD=math.pi/180;RP=13.
SOLEIL=np.array([math.cos(105*RAD)*.42,.91,-math.sin(105*RAD)*.42]);SOLEIL/=np.linalg.norm(SOLEIL)      # il tombe droit dans le puits, et touche la grande roue
MILIEU=lambda x:np.asarray(x,float)*0
def pol(a,r,y):return np.array([r*math.cos(a*RAD),y,-r*math.sin(a*RAD)])
def plan_(x,z):return np.hypot(x,z)-RP-(bruit2(x,z,13,6)-.5)*1.8
def evase(y):return .16*np.maximum(y-24,0)
P2=plan_(x2,z2);r2=np.hypot(x2,z2);a2=np.degrees(np.arctan2(-z2,x2))%360;MN=P2[:,None,:]
def cb(a,y,m=0.):
    r=np.arange(6.,32.,.05);v=plan_(r*math.cos(a*RAD),-r*math.sin(a*RAD))-evase(y)-m;return pol(a,float(r[np.argmax(v>0)]),y)
sol=np.full_like(x2,-60.);bord=44.+(bruit2(x2,z2,18,9)-.5)*7;poids=np.ones_like(x2)*.8
mur0=P2[:,None,:]-evase(Y);CALME=.62
exec(open('outils/canyon_parois.py').read())
del CALME;D=D.astype('f4')
exec(open('outils/canyon_rond.py').read())
CREUX_=[];AN=a2;RAA=r2
def arc(a0,a1):return ((a1-a0)/2-np.abs(((AN-(a0+a1)/2+180)%360)-180))*RAD*RAA
def corniche(yl,masque,avance,dedans,haut):
    global D
    s=etage_(yl-9,yl+1);m=P2[:,None,:]-evase(yl);b=masque+(bruit2(x2,z2,5,51)-.5)*.9
    v=np.minimum(np.minimum(m+avance+(bruit2(x2,z2,4.5,52)-.5)[:,None,:]*1.0+(Y[:,s]-yl)*.8,yl-Y[:,s]),b[:,None,:]);D[:,s]=smax(D[:,s],v,.4);CREUX_.append((yl,m,b,dedans,haut))
def creuser_corniches():
    global D
    for yl,m,b,dedans,haut in CREUX_:
        s=etage_(yl-1,yl+haut+1);v=np.minimum(np.minimum(np.minimum(dedans-m,Y[:,s]-yl),yl+haut-Y[:,s]),b[:,None,:]+1.2);D[:,s]=smin(D[:,s],-v,.4)
def lit0(p):return float(map_coordinates(D,((np.asarray(p,float)-LO)/PAS)[:,None],order=1,mode='nearest')[0])
YB,YC,YD,YS,YE,YN=3.,14.4,20.,25.6,-24.,12.
corniche(YB,arc(150.,211.),4.4,2.2,5.);corniche(YC,arc(281.,338.),4.4,3.4,4.6);corniche(YD,arc(22.,60.),4.4,1.8,4.6);corniche(YD,arc(126.,164.),4.4,1.8,4.6);corniche(YS,arc(312.,348.),3.4,2.8,4.)
creuser_corniches()
# ------------------------------------------------------------------ le collecteur : une grosse conduite ronde, à contre-courant
RC=4.7;XF=-46.6;XP=-43.2;XI=(-28.4,-24.2);XT=-14.
def haut_eau(x):return np.interp(x,[-99.,XI[1],XT,0.],[0.,0.,YB,YB])                                  # la surface de l'eau, le long de la conduite
def creuse(sl,v,k=.3):D[sl]=smin(D[sl],-v,k)
sl=coin((-32.,-2.,0.),(21.,13.,6.),1.);x_=X[sl];h_=haut_eau(x_);fd=np.where(x_<XF,.1,np.where(x_<XP,-15.,np.where((x_>XI[0])&(x_<XI[1]),.25,h_-1.)))
creuse(sl,np.minimum(np.minimum(np.minimum(RC-np.hypot(Z[sl],Y[sl]-h_-2.5),Y[sl]-fd),x_+53.2),-11.4-x_))
sl=coin(((XF+XP)/2,-7.,0.),((XP-XF)/2,9.,3.6),.5);creuse(sl,np.minimum(np.minimum((XP-XF)/2-np.abs(X[sl]-(XF+XP)/2),3.6-np.abs(Z[sl])),Y[sl]+15.))
ARR=[np.array(p) for p in((-61.,.1,-14.),(-60.,.1,-8.),(-57.,.1,-3.4),(-52.6,.1,-.6),(-49.,.1,0.))];couloir(ARR,3.4,3.9)
# la loge du vannier, sous l'entrée : on la voit en tombant dans le puisard
YV=-6.2;SV=np.array([-53.6,YV,1.6]);couloir([(XF+1.2,YV,.4),(-49.6,YV,.8),SV],2.4,2.8);sl=coin(SV+(0,1.6,0),(4.2,3.,4.2),.6);creuse(sl,np.minimum(np.minimum(3.5-np.hypot(X[sl]-SV[0],Z[sl]-SV[2]),Y[sl]-YV),YV+3.4-Y[sl]),.4)
sl=coin((XF+.4,YV-1.3,.4),(1.1,1.3,2.1),.5);D[sl]=np.maximum(D[sl],np.minimum(np.minimum(1.1-np.abs(X[sl]-XF-.4),2.1-np.abs(Z[sl]-.4)),np.minimum(YV-Y[sl],Y[sl]-YV+2.6)))          # le rebord où l'on se reçoit
MV=[SV+(-1.5,0,2.),np.array([-59.4,-4.6,4.2]),np.array([-62.2,-2.6,.6]),np.array([-62.2,-.9,-3.6]),np.array([-60.2,.1,-7.4])];couloir(MV,2.4,2.7)
# ------------------------------------------------------------------ les galeries hautes
GH=[cb(332.,YC,.4),cb(338.,YC,3.),cb(349.,YC+1.7,5.2),cb(1.,YC+3.6,5.6),cb(13.,YC+5.2,4.4),cb(23.,YD,1.8),cb(29.,YD,-1.2)];couloir(GH,3.,3.4)                      # du camp au manège
# ------------------------------------------------------------------ le toboggan : il fait le tour du puits
A0,A1=140.,-112.;NS=60
def rs(a):return 21.4+1.4*math.sin(math.radians(3.1*a))+3.2*float(lis(-84.,-112.,a))
SLI=[cb(148.,YD,-1.),cb(147.,YD,2.4),pol(144.,18.6,YD-.1)]+[pol(a,rs(a),19.2+(a-A0)/(A0-A1)*(19.2+23.0)) for a in np.linspace(A0,A1,NS)]+[pol(-125.,24.8,YE+.1),pol(-140.,24.4,YE)]
TB=[np.array(p) for p in SLI[2:]];couloir(SLI,5.2,5.4)
TBT=trace_(TB,1.1);LG=np.r_[0,np.cumsum(np.linalg.norm(np.diff(TBT,axis=0),axis=1))];LT=float(LG[-1])
def sur(d):
    """sur le toboggan, à d mètres du départ : le point, la direction, et le côté du dehors"""
    p=np.array([np.interp(d,LG,TBT[:,i]) for i in range(3)]);q=np.array([np.interp(d+.6,LG,TBT[:,i]) for i in range(3)])-np.array([np.interp(d-.6,LG,TBT[:,i]) for i in range(3)]);t=q/np.linalg.norm(q);h=np.array([t[0],0,t[2]]);h/=np.linalg.norm(h);n=np.cross(h,[0,1.,0]);n=n if n@np.array([p[0],0,p[2]])>0 else -n;return p,t,h,n
RUP=[(20.,29.5),(45.,54.5),(71.5,81.)];coulee(TB[:-1]+[TB[-1]],5.,RUP)
TORR=[]
for i,(a,b) in enumerate(RUP):
    p,t,h,n=sur((a+b)/2);s=[1,-1,1][i];lg=(b-a)/2*math.hypot(t[0],t[2])+.2;pe=t[1]/math.hypot(t[0],t[2]);TORR.append((p,t,h,n*s,b-a))
    sl=coin(p+n*s*3.4+np.array([0,-2.,0]),(12.5,8.5,12.5),.5);dx,dz=X[sl]-p[0],Z[sl]-p[2];l_=dx*h[0]+dz*h[2];o_=(dx*n[0]+dz*n[2])*s;ys=p[1]+pe*l_                                   # l_ : le long du toboggan ; o_ : dans le sens du courant
    creuse(sl,np.minimum(np.minimum(np.minimum(lg-np.abs(l_),Y[sl]-ys+.9*lis(lg+.1,lg-2.2,l_)-.06),ys+3.4-Y[sl]),np.minimum(o_+4.6,(3.4 if i!=1 else 12.)-o_)),.15)
    if i==0:creuse(sl,np.minimum(np.minimum(lg+.15-np.abs(l_),2.4-np.abs(o_-5.4)),np.minimum(Y[sl]-p[1]+9.,p[1]+3.2-Y[sl])),.2);PUISARD=p+n*5.4
    if i==2:                                                                 # la poche du courant : il suffit de se laisser emporter
        POC=p+n*6.3-np.array([0,2.6,0]);sl=coin(POC+(0,2.,0),(5.,3.6,5.),.5);creuse(sl,np.minimum(np.minimum(4.4-np.hypot(X[sl]-POC[0],Z[sl]-POC[2]),Y[sl]-POC[1]),POC[1]+5.-Y[sl]),.4)
p,t,h,n=sur(90.);SORT=[POC-np.array([0,.1,0]),POC*.45+p*.55+n*2.6+np.array([0,.4,0]),p+n*1.8+np.array([0,.95,0])];couloir(SORT,2.6,2.9)
# ------------------------------------------------------------------ en bas : la bouche de l'aqueduc, et la noria qui remonte
HE=pol(207.,25.,YE);sl=coin(HE+(0,4.,0),(8.4,6.,8.4),1.);creuse(sl,np.minimum(np.minimum(7.4-np.hypot(X[sl]-HE[0],Z[sl]-HE[2]),Y[sl]-YE),YE+8.2-Y[sl]-.045*((X[sl]-HE[0])**2+(Z[sl]-HE[2])**2)),.5)
couloir([pol(-140.,24.4,YE),pol(215.,23.5,YE),HE],4.6,5.)
AN_=222.;CN=pol(AN_,18.5,YE+1.8);TN=np.array([math.sin(AN_*RAD),0,math.cos(AN_*RAD)]);RN=np.array([math.cos(AN_*RAD),0,-math.sin(AN_*RAD)]);HN=35.4               # la noria : au milieu de sa base ; elle monte du côté TN (vers la conduite)
sl=coin(CN+(0,HN/2,0),(5.4,HN/2+6.,5.4),.5);dx,dz=X[sl]-CN[0],Z[sl]-CN[2];creuse(sl,np.minimum(np.minimum(np.minimum(5.-np.abs(dx*TN[0]+dz*TN[2]),1.75-np.abs(dx*RN[0]+dz*RN[2])),Y[sl]-(YE-1.7)),CN[1]+HN+5.-Y[sl]),.25)
MONTE=CN+TN*3.3;couloir([MONTE*(1,0,1)+(0,YE,0)-RN*0+pol(207.,2.6,0),MONTE*(1,0,1)+(0,YE,0)],3.,4.)
GN=[MONTE*(1,0,1)+(0,YN,0),np.array([-19.6,YN,4.6]),np.array([-19.4,YN,-1.6]),cb(164.,YN,2.6),cb(163.,YN,-1.6)];couloir(GN,2.8,3.2)                                                          # en haut de la noria : on ressort au-dessus de la corniche de l'ouest
BOU=[HE,pol(207.,31.5,YE),pol(208.,37.,YE),pol(209.,43.,YE)];couloir(BOU,4.6,4.8)
# le belvédère : au bout du fil. Et la gorge d'où l'eau tombe devant le collecteur
YG=17.;couloir([cb(182.,YG-1.,-1.),cb(182.,YG-1.,4.)],2.4,2.6)
NICHES=[];SUSPENDUS=[];BLOCS=[];PAS_=[]
def au_sol(p,h=2.6):return (*(np.array(p,float)+(0,h,0)),)
LAMPES=[(*au_sol(ARR[2],2.7),1.1,7.,1,0),(*au_sol((-50.6,.1,-2.6),2.4),.9,6.5,0,0),(-26.3,5.4,0.,1.2,9.,1,1),(-37.,5.6,0.,.7,7.,0,1),(*au_sol(SV,2.4),1.2,6.,1,0),(*au_sol(MV[2],2.),.7,5.,0,0),
 (*cb(300.,YC+3.4,1.6),1.1,8.,1,0),(*cb(325.,YC+3.2,1.4),.9,7.,0,0),(*au_sol(GH[2]),1.,6.5,1,0),(*au_sol(GH[4]),.9,6.,0,0),(*cb(42.,YD+3.,.6),.9,7.,0,0),(*cb(140.,YD+3.,.8),.9,7.,0,0),(*cb(330.,YS+2.8,1.6),1.,6.,1,0),(*au_sol(GN[2],2.4),.9,6.,0,0),(*au_sol(GN[0],2.4),.8,6.,0,1),
 (*(POC+(0,3.6,0)),1.3,7.,1,1),(*(HE+(0,5.6,0)),1.5,11.,1,1),(*au_sol(BOU[2],3.8),1.3,8.,1,1),(*au_sol(pol(-128.,24.4,YE),3.8),1.,7.,0,1)]
for i,d in enumerate((6.,17.,33.,42.,59.,68.,86.,95.)):p,t,h,n=sur(d);LAMPES.append((*(p+(0,4.3,0)),1.1,8.5,int(i%2==0),int(i>2)))
def humide(P):
    """le puits est trempé : tout y pousse. Dans les galeries, seulement le bord de l'eau"""
    x,y,z=P[:,0],P[:,1],P[:,2];r=np.hypot(x,z);return np.clip(.22+.55*lis(17.,13.,r)*lis(-22,-6,y)+.35*np.exp(-((r-8.8)/1.6)**2),0,1)
def frais(P):return np.zeros(len(P))
CIEL=50.;TRIANGLES=60000;VERT_HAUT=.22;VERT_OMBRE=.5
VERT_MAX=lambda P:np.where(np.hypot(P[:,0],P[:,2])<17.2,1.,.30)
def MORCEAUX(P):
    r=np.hypot(P[:,0],P[:,2]);return np.where(P[:,0]<-17.5,np.where(P[:,1]>-8.,0,1),np.where(r<16.6,np.where(P[:,1]>11.,2,3),np.where(P[:,2]<0,4,5)))
LUEUR_MIN=lambda P:.17+sum(f*np.exp(-(np.linalg.norm(P-np.array([x,y,z]),axis=1)/r)**2) for x,y,z,f,r,v,k in LAMPES)
DEDANS=dict(taille=(1.95,1.15,1.95),creux=.36,bord=.30,triangles=76000,finesse=1,loin=lambda v:(lit(mur0,v)>10)&(v[:,1]>38),lampes=[(x,y,z,f*1.5,r*.68) for x,y,z,f,r,v,k in LAMPES])
_peau=open('outils/canyon_peau.py').read();exec(_peau.replace("(lit(mur0,v)>11)&(v[:,1]>30)","(lit(mur0,v)>10)&(v[:,1]>38)"))
import grottes_flore as _FL
if not hasattr(_FL.M,'_tour'):
    _FL.M._tour=_FL.M.tour
    def _tour(s,*a,**k):q=len(s.f);_FL.M._tour(s,*a,**k);s.f[q:]=[(x,z,y) for x,y,z in s.f[q:]]
    _FL.M.tour=_tour

def PAVE(P):
    """là où rien ne pousse : la conduite, le toboggan, les galeries, la salle du bas"""
    r=np.hypot(P[:,0],P[:,2]);return (r>17.4)|(P[:,1]<-12.)|((P[:,0]<-12.6)&(np.abs(P[:,2])<5.))|(np.linalg.norm(P-cb(330.,YS,-.2),axis=1)<2.6)
M_JONC=lambda P:P[:,1]>99;M_ARBRE=lambda P:(P[:,1]>24)&(np.linalg.norm(P-cb(330.,YS,.2),axis=1)>5.4);M_SOUCHE=lambda P:P[:,1]>99;M_PEND=lambda P:P[:,1]>-10;M_NID=lambda P:P[:,1]>99;DENSITE=.72;LIANES=1.15;CASE=(24.,24.)
exec(open('outils/canyon_flore.py').read())
PORTEE.update(herbe=20,fleur=20,caillou=22,coussin=26,fougere=26,pendante=34,liane=46,buisson=40,arbuste=80)
VOLEE=[]
print('semis',{n:sum(c for p,c in SEMES.values() if p==n) for n in PORTEE},'triangles de plantes',sum(TRI[p]*c for p,c in SEMES.values()))
ranger_coulees()
json.dump({'maillages':MA,'semis':SE},open('/tmp/prise.json','w'));open('/tmp/prise.bin','wb').write(BIN)
print('rangé',len(MA),'maillages',len(SE),'semis',round(time.time()-t0,1))
if not os.environ.get('SANS_SCENE'):exec(open('outils/prise_scene.py').read())
