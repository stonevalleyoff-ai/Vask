"""Le Fleuve de braise, troisième zone des Forges du soir. C'est là que la Couveuse a plongé. Un lac, trois gongs, l'atelier du Blindage, puis un long canyon où l'on court.
Usage : python3 outils/fleuve.py  puis  godot --headless -s outils/vers_godot.gd -- /tmp/fleuve.json /tmp/fleuve.bin scenes/region/fleuve/
Le repère est celui de la Descente et des Halles, et la braise est au même niveau que dans la Descente. Outils communs : forges_base.py, forges_formes.py, forges_cuire.py."""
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
PAS=.8;LO=np.array([-352.,-52.,-100.]);HI=np.array([-170.,14.,90.]);LAVE=-36.
exec(open('outils/forges_base.py').read())
# ------------------------------------------------------------------ les lieux
BAL=V(-197.,-14.,8.4);PL1=V(-214.,-32.6,-37.);I1=V(-272.,-32.8,-37.);I2=V(-265.,-32.8,-5.);I3=V(-236.,-32.8,14.);RS=V(-250.,-32.6,45.);AT=V(-258.,-32.6,68.);IO=V(-298.,-32.,10.)
FIL=[V(-280,LAVE,60),V(-298,LAVE,58),V(-316,LAVE,46),V(-328,LAVE,26),V(-331,LAVE,0),V(-325,LAVE,-26),V(-310,LAVE,-50),V(-288,LAVE,-66),V(-264,LAVE,-74),V(-250,LAVE,-76)]      # le fil du canyon, d'un bout à l'autre
FILT=trace_(FIL,1.4);PE=V(-243.,-34.4,-77.);FI=V(-226.,-34.4,-78.)                     # la porte étroite, et la salle du bout
def couloir_(P,l,h,arr=.16):
    for p in trace_(P,1.1):sl=coin(p,(l+.8,h+1.,l+.8));r_=np.hypot(X[sl]-p[0],Z[sl]-p[2]);D[sl]=np.minimum(D[sl],-np.minimum(l-r_,np.minimum(Y[sl]-p[1],h-arr*r_**2-(Y[sl]-p[1]))))
creuse((-246,-34,4),(47,31,50),3.);creuse((-276,-36,24),(26,20,28),3.)
for i,p in enumerate(FILT[::3]):a=i*.35;creuse(p+V(1.2*math.sin(a),2.+2.*math.sin(a*.7),1.2*math.cos(a*1.3)),(11.5+1.5*math.sin(a*.9),15.+4.*math.sin(a*.5),11.5+1.5*math.cos(a*.8)),2.5,2.2)
creuse(FI+V(0,6,0),(10,10,9),1.5,3.)
creuse((-214,-14.,1.),(20,14.,17),2.5);creuse((-212,-11.5,25),(10.5,9.5,9.),1.5);creuse((-225,-28.5,-38),(17,11,11.5),2.5)      # du balcon et de la rive, on voit tout le lac
D+=(bruit3(9.,1)*9.-4.5+bruit3(4.2,2)*3.-1.5).astype('f4')
# des colonnes, et des pendants
g=np.random.default_rng(91)
COL=[(-222,57,5.2),(-292,-20,6.),(-208,48,6.),(-236,-20,4.2),(-286,34,5.),(-221,37,3.8)]
for x,z,r in COL:
    for y in np.arange(-46,8,3.2):t=(y+46)/54;rr=r*(1.15-.9*t*(1-t)*1.3);roc((x+g.normal()*.5,y+1.6,z+g.normal()*.5),(rr*.95,2.4,rr*.85),.5,g.uniform(0,6),g.normal()*.08,4.)
for k in range(44):
    a=g.uniform(0,2*PI);q=math.sqrt(g.uniform(.03,.85));x,z=-246+44*q*math.cos(a),4+47*q*math.sin(a);h=g.uniform(4,12)*(1.2-.5*q);r=g.uniform(1.2,2.8);y=next((y for y in np.arange(-22.,13.,.5) if champ([(x,y,z)])[0]>.8),None)
    if y is None:continue
    y+=1.
    for t in np.linspace(0,1,6):roc((x+.5*math.sin(k+t*3),y-t*h,z),((1-t)*r+.35,h*.17+.4,(1-t)*r+.35),.5,a+t,0,3.)
# l'arrivée : le couloir des Halles, le balcon, et la descente le long du mur
couloir_([(-170,-13.5,8.4),(-180,-13.6,8.4),(-194,-14,8.4)],2.6,5.2);roc(BAL-V(0,9,0),(7.5,8.,7.),1.5,0,0,3.);plateau(BAL,5.6,10.,9.)
R1=[(-197,-14,4),(-199,-16.,-4),(-202,-20.,-13),(-206,-25.,-21),(-211,-29.6,-28.5),tuple(PL1)];sentier(R1,2.5,8.,6.);plateau(PL1,5.2,8.,9.)
for c,r in((I1,6.2),(I2,5.),(I3,5.6),(IO,4.6)):
    for y in np.arange(-48,c[1]-1,3.):roc((c[0]+g.normal()*.5,y+1.4,c[2]+g.normal()*.5),(r*.95,2.4,r*.9),.5,g.uniform(0,6),0,4.)
    plateau(c,r,4.,12.)
plateau(RS,6.2,8.,10.);couloir_([(-251,-32.6,49),(-253,-32.6,54),(-256,-32.6,62)],2.3,4.8);creuse((AT[0],-28.6,AT[2]),(7.6,4.8,7.6),.7,4.);plateau(AT,6.6,4.,9.)
sentier([(-265.5,-32.7,67.6),(-269,-32.9,66.5),(-273,-33.3,63.8),(-275,-33.4,62.5)],2.3,4.,4.8);couloir_([(-262,-32.6,68),(-268,-32.8,67),(-275,-33.4,63)],2.2,4.6);plateau(V(-275.,-33.4,62.5),3.2,4.,7.)
# le recoin du guetteur, au-dessus du balcon
couloir_([(-193,-14,13),(-192,-13.,18),(-194,-11.6,23),(-199,-10.4,26)],1.8,4.2);creuse((-201.5,-8.,26.5),(4.4,3.2,4.),.6,4.);plateau(V(-201.,-10.4,26.5),3.8,3.,5.8)
# une alcôve dans le canyon, côté extérieur
plateau(V(-341.,-33.4,-6.),3.6,5.,6.);creuse((-342,-30.,-6.),(5.,3.8,4.6),.8,4.)
# la porte étroite : une fente entre deux parois ; et la salle du bout, d'où partent deux chemins
roc((-247.,-28,-66.),(5.,16,8.5),1.,0,0,4.);roc((-247.,-28,-88.5),(5.,16,9.),1.,0,0,4.);bati_((-236,-40.,-78.),(15.,5.6,10.),.5,6.);couloir_([(-254,-34.4,-77),(-246,-34.4,-77),(-238,-34.4,-77.5)],1.35,5.2,.5);plateau(FI,8.4,4.,10.)
sentier([(-223,-34.4,-76),(-219,-34.35,-72.8),(-214,-34.2,-68),(-209,-34.1,-65.6)],2.3,4.,4.8);sentier([(-223,-34.4,-81),(-219.5,-34.4,-86),(-217,-34.4,-90)],2.5,4.,5.);couloir_([(-220,-34.4,-74),(-214,-34.2,-68),(-205,-34.,-64),(-196,-34.,-62)],2.1,4.8);couloir_([(-222,-34.4,-83),(-217,-34.4,-90),(-214,-34.4,-98)],2.4,5.)
D=gaussian_filter(D,.55);print('volume',round(time.time()-t0,1));vv,ff,nr=rocher(112000)
exec(open('outils/forges_formes.py').read());exec(open('outils/forges_cuire.py').read())
OL,OP,OU,OUS,PI_,PIS,CHN,ME=tas('orgues_loin'),tas('orgues_pres',True),tas('oume'),tas('oume_sol',True),tas('pirate'),tas('pirate_sol',True),tas('chaines'),tas('menu',False,44.)
# où elle peut nager : de la braise, et pas de paroi à moins de quatre mètres et demi. Le canyon et le lac se touchent
CEL=3.;nx,nz=int((HI[0]-LO[0])/CEL),int((HI[2]-LO[2])/CEL);fin=np.stack(np.meshgrid(np.arange(LO[0],HI[0],1.),np.arange(LO[2],HI[2],1.),indexing='ij'),-1).reshape(-1,2);occ=np.zeros(len(fin),bool)
for y in(LAVE-2,LAVE+1.2,LAVE+4):occ|=champ(np.c_[fin[:,0],np.full(len(fin),y),fin[:,1]])>0
occ=occ.reshape(int(HI[0]-LO[0]),-1);dist=distance_transform_edt(~occ);NAGE=np.array([[dist[min(occ.shape[0]-1,int((i+.5)*CEL)),min(occ.shape[1]-1,int((j+.5)*CEL))]>4.5 for j in range(nz)] for i in range(nx)]);print('nage',NAGE.sum(),'cases sur',NAGE.size)
# ------------------------------------------------------------------ orgues
g=np.random.default_rng(92);PAD=[PL1,I1,I2,I3,RS,IO,BAL];loin=lambda x,z,d:all(math.hypot(x-c[0],z-c[2])>d+7 for c in PAD)
for k in range(74):
    a=g.uniform(0,2*PI);q=g.uniform(.80,.97);x,z=-246+44*q*math.cos(a),4+47*q*math.sin(a)
    if not loin(x,z,2.) or z>40 and -292<x<-262 or x<-272 and z>6:continue
    hm=g.uniform(4,18);orgue(OL,x,z,int(g.integers(5,12)),g.uniform(2.,4.2),hm*.35,hm)
n_=len(FILT)
for k in range(64):
    i=int(g.integers(6,n_-8));p=FILT[i];t=FO.unit(FILT[i+1]-FILT[i-1]);s=V(-t[2],0,t[0])*(1 if k%2 else -1);o=p+s*g.uniform(9.6,12.5)
    if math.hypot(o[0]+341,o[2]+6)<6 or math.hypot(o[0]+275,o[2]-62)<7 or math.hypot(o[0]+246,o[2]+77)<7:continue
    hm=g.uniform(3.5,15);orgue(OL,o[0],o[2],int(g.integers(4,10)),g.uniform(1.6,3.2),hm*.35,hm)
for k in range(26):
    a=g.uniform(0,2*PI);q=math.sqrt(g.uniform(.05,.7));x,z=-246+44*q*math.cos(a),4+47*q*math.sin(a);y=next((y for y in np.arange(-20.,12.,.5) if champ([(x,y,z)])[0]>.3),0.)+1.5;h=g.uniform(5,14)*(1.2-.6*q);orgue(OL,x,z,int(g.integers(4,9)),g.uniform(1.6,3.4),h*.35,h,y,-1)
for k in range(26):
    i=int(g.integers(4,n_-8));p=FILT[i];y=H_(p[0],p[2],-30.,-31.);h=g.uniform(3,8);o=p+V(g.uniform(-5,5),0,g.uniform(-5,5));ht=next((y for y in np.arange(-30,8,.5) if champ([(o[0],y,o[2])])[0]>0),0.);orgue(OL,o[0],o[2],int(g.integers(3,8)),g.uniform(1.2,2.6),h*.35,h,ht+1.,-1)
for x,z,y,n,R,a,b in((-218.2,-40.6,-33,7,1.4,.8,2.6),(-210.4,-40.2,-33,8,1.7,1.,4.),(-277.,-40.6,-33.2,8,1.6,.8,3.),(-276.6,-33.,-33.2,6,1.2,.5,2.),(-268.9,-7.6,-33.2,7,1.4,.7,2.8),(-231.8,17.2,-33.2,7,1.5,.7,3.),(-255.6,46.6,-33,8,1.7,1.,4.),(-244.6,48.2,-33,8,1.8,1.,4.4),(-301.8,11.6,-32.4,7,1.4,.7,3.),(-202.3,10.,-14.5,7,1.4,.6,2.4),(-233.,-84.2,-34.8,8,1.8,1.,4.),(-231.6,-72.,-34.8,7,1.5,.8,3.)):orgue(OP,x,z,n,R,a,b,y)
# des rochers de la rive jusqu'à sa hanche, de sa hanche à son bras, et un dernier entre sa patte et l'île : on passe sur elle sans le savoir
for x,z,r,h in((-221.3,-32.7,1.8,3.45),(-225.5,-30.2,1.7,3.75),(-236.5,-27.2,1.75,4.3),(-240.9,-26.9,1.7,4.1),(-264.7,-30.9,1.9,2.3)):
    prisme(OP,(x,LAVE-1,z),UP,r,h+1,GRIS,MAT,6,x%1);a=x*3
    for q in range(3):prisme(OP,(x+math.cos(a+q*2.1)*r*1.15,LAVE-1,z+math.sin(a+q*2.1)*r*1.15),UP,r*.55,h+1-.5-.45*q,[NOIR,GRIS,NOIR][q],MAT,6,q*.3)
# ------------------------------------------------------------------ les Oumé venaient s'asseoir ici
def sol_(m,c,r,col,rangs=4,nb=12):
    for i in range(rangs):
        r0,r1=r*i/rangs,r*(i+1)/rangs;k=max(4,int(nb*(i+1)/rangs)*2)
        for j in range(k):a0,a1=(j+.5*(i%2))*2*PI/k,(j+1+.5*(i%2))*2*PI/k;h=.05+.05*g.random();face(m,[c+V(math.cos(a)*q,h,math.sin(a)*q) for q,a in((r0+.05,a0+.05/(r0+1)),(r1-.05,a0+.05/r1),(r1-.05,a1-.05/r1),(r0+.05,a1-.05/(r0+1)))],UP,FO.ton(col,g.uniform(.82,1.12)),PIERRE,(r/rangs/2,r1*PI/k))
sol_(OUS,BAL,5.2,PO);sol_(OUS,I2,4.5,PO2,4,10);sol_(OUS,AT,6.1,PO2,5,14);sol_(OUS,FI,7.6,PO2,5,16)
for k in range(8):
    a=PI*.5+(k-3.5)*.34+PI/2+.1;p=BAL+V(math.cos(a)*5.3,0,math.sin(a)*5.3);prisme(OUS,p-UP*.3,UP,.21,1.05,PO2,PIERRE,8,.39,2.,.05);FO.tour(OU,RY(p+UP*.74),0,0,[(.16,0),(.22,.05),(.22,.12),(.15,.24),(.05,.32),(0,.33)],OR,NU,8)
    if k:chaine_(OU,q_+UP*.62,p+UP*.62,.10,FER,.2)
    q_=p
def banc(c,a,l=1.5):
    c=V(*c);t=V(math.cos(a),0,math.sin(a));s=V(-t[2],0,t[0]);FO.bloc(OUS,c+UP*.46,(t,UP,s),(l,.09,.32),PO,PIERRE,.05)
    for q in(-1,1):FO.bloc(OUS,c+t*q*l*.72+UP*.2,(t,UP,s),(.14,.22,.26),PO2,PIERRE,.04)
    FO.bloc(OU,c+UP*.56+s*.0,(t,UP,s),(l*.82,.015,.16),POC,PIERRE,.0)
# trois gongs, chacun sur son socle, face au lac, avec un banc
GO=[(V(-207.6,-28.2,20.5),V(-1,0,-.15)),(V(-285.,-28.2,-18.5),V(1,0,.25)),(V(-214.4,-28.2,45.5),V(-.75,0,-.66))]
def socle_gong(c,n):
    n=FO.unit(n);s=np.cross(UP,n);b=V(c[0],LAVE-1,c[2]);prisme(OUS,b,UP,2.6,c[1]-LAVE-2.6,PO2,PIERRE,10,.3,3.5,.16);FO.tour(OU,RY(V(c[0],c[1]-4.4,c[2])),0,0,[(2.6,0),(3.,.3),(3.,.7),(2.7,.8)],PO,PIERRE,10)
    for q in(-1,1):
        for k in range(4):FO.bloc(OUS,c+s*q*1.95+UP*(-2.8+k*1.35),(s,UP,n),(.34-.03*(k%2),.66,.40),[PO,PO2][k%2],PIERRE,.07)
    FO.bloc(OU,c+UP*2.6,(s,UP,n),(2.7,.34,.46),PO,PIERRE,.1);FO.bloc(OU,c+UP*3.,(s,UP,n),(1.6,.14,.4),OR,NU,.04)
    for q in(-.7,.7):FO.tube(OU,[c+s*q+UP*2.3,c+s*q*.95+UP*1.2],.04,FER,NU,4)
for c,n in GO:socle_gong(c,n)
banc(I2+V(-1.2,.05,2.4),.3);banc(I3+V(1.6,.0,-2.6),-.5);banc(BAL+V(-2.2,.05,-2.6),1.2);banc(RS+V(2.8,0,-1.6),.2);banc(IO+V(-.5,0,1.8),.1)
# une vieille jetée, cassée : des piles et des morceaux d'arche dans la braise
for x,z,h in((-256,-22,7.),(-250,-14,5.),(-226,2,8.),(-246,26,6.),(-232,34,9.),(-262,18,7.5),(-278,-2,6.5)):
    prisme(OU,(x,LAVE-1,z),V(g.normal()*.06,1,g.normal()*.06),1.25,h+1,PO2,PIERRE,8,g.uniform(0,1),3.5,.16);FO.tour(OU,RY(V(x,LAVE+h-1.4,z)),0,0,[(1.3,0),(1.6,.35),(1.6,.8),(1.2,.9)],PO,PIERRE,8)
    if h>6.8:
        a=g.uniform(0,6);d=V(math.cos(a),0,math.sin(a))
        for j in range(4):t=.25+j*.30;FO.bloc(OU,V(x,LAVE+h,z)+d*3.2*(1-math.cos(t))+UP*2.6*math.sin(t),(FO.unit(d*math.sin(t)+UP*math.cos(t)),FO.unit(d*math.cos(t)-UP*math.sin(t)),np.cross(d,UP)),(.52,.40,.9),[PO,PO2][j%2],PIERRE,.08)
# l'atelier : une forge éteinte, des bottes de pierre et d'or alignées, l'enclume, et la fresque
AE=AT+V(-1.4,0,1.4);prisme(OUS,AE-UP*.1,UP,1.1,.55,PO2,PIERRE,8,.39);bl(OUS,AE+UP*.78,(.95,.34,.55),FER,NU,ch=.1);bl(OU,AE+UP*1.13,(.85,.02,.45),OR,NU,ch=.0)
for k in range(5):
    a=.5+k*.36;d=V(math.cos(a),0,math.sin(a));p=AT+d*5.7;s=np.cross(UP,d);bl(OUS,p+UP*.3,(.5,.3,.34),PO2,PIERRE,(s,UP,d),.06)
    if k==2:continue
    for q in(-.19,.19):FO.bloc(OU,p+s*q+UP*.72-d*.06,(s,UP,d),(.13,.14,.27),PO,PIERRE,.05);FO.tour(OU,RY(p+s*q+UP*.80+d*.08),0,0,[(.13,0),(.15,.25),(.17,.5),(.12,.52)],PO,PIERRE,8);FO.anneau(OU,RY(p+s*q+UP*1.2+d*.08),0,0,.15,.19,.05,OR,NU,10)
FR=AT+V(math.cos(.72)*6.3,3.1,math.sin(.72)*6.3);n=-V(math.cos(.72),0,math.sin(.72));s=np.cross(UP,n);FO.bloc(OUS,FR,(s,UP,n),(2.6,1.7,.22),PO2,PIERRE,.12);FO.bloc(OU,FR+n*.24,(s,UP,n),(2.3,1.42,.02),'#3a3038',PIERRE,.0);R=(FR+n*.27,s,UP,n)
# la fresque : un marteau, une bête roulée, des traits d'or qui vont de l'un à l'autre, et un petit Oumé assis
FO.plat(OU,R,[(-1.9,.2),(-1.2,.2),(-1.2,.75),(-1.9,.75)],POC);FO.plat(OU,R,[(-1.65,.75),(-1.45,.75),(-1.45,1.25),(-1.65,1.25)],POC);FO.plat(OU,R,[(-2.05,-.1),(-1.05,-.1),(-1.05,.02),(-2.05,.02)],POC)
for k in range(5):FO.plat(OU,R,[(-.85+k*.36,.35-.14*abs(k-2)),(-.68+k*.36,.35-.14*abs(k-2)),(-.68+k*.36,.43-.14*abs(k-2)),(-.85+k*.36,.43-.14*abs(k-2))],OR)
FO.plat(OU,R,[(.9+.85*math.cos(t),-.45+.55*math.sin(t)*(1 if math.sin(t)>0 else .35)) for t in np.linspace(0,2*PI,14)[:-1]],'#1d1519',z=.01);[FO.plat(OU,R,[(.45+k*.2,.0+.10*math.sin(k)),(.58+k*.2,.0+.10*math.sin(k)),(.52+k*.2,.34+.10*math.sin(k*1.3)),(.44+k*.2,.32)],'#1d1519',z=.01) for k in range(5)];FO.plat(OU,R,[(.28,-.42),(.46,-.42),(.46,-.37),(.28,-.37)],OR,z=.02)
FO.plat(OU,R,[(-.5,-1.15),(-.22,-1.15),(-.18,-.72),(-.36,-.55),(-.54,-.72)],POC);FO.plat(OU,R,[(-.36+.16*math.cos(t),-.40+.16*math.sin(t)) for t in np.linspace(0,2*PI,10)[:-1]],POC)
for c,w,h,a in((AT+V(-5.9,1.2,-2.4),1.0,1.1,1.0),):
    d=FO.unit(V(1.,0,.4));s=np.cross(UP,d)
    for q in(-1,1):FO.bloc(OU,c+s*q*1.35,(s,UP,d),(.4,1.4,.7),PO,PIERRE,.1)
    FO.bloc(OU,c+UP*1.6,(s,UP,d),(1.9,.4,.8),PO2,PIERRE,.1);FO.bloc(OU,c-UP*.4,(s,UP,d),(1.,.9,.1),ENCRE,MAT,.0)
# ce qui remplit l'atelier : des orgues dans les angles, d'autres au plafond, des chaînes à crochets, des étagères de moules et de jarres, des semelles ratées par terre
g=np.random.default_rng(97)
for a,r,R,h0,h1 in((2.45,6.7,1.5,.7,2.8),(-1.05,6.9,1.3,.5,2.2),(3.75,6.8,1.4,.8,3.2)):p=AT+V(math.cos(a)*r,0,math.sin(a)*r);orgue(OP,p[0],p[2],7,R,h0,h1,AT[1]-.5)
for k in range(5):
    a=k*1.3+.4;r=2.2+1.1*(k%3);p=AT+V(math.cos(a)*r,0,math.sin(a)*r);ht=next((y for y in np.arange(-29.,-20,.25) if champ([(p[0],y,p[2])])[0]>0),-24.)
    if k%2:orgue(OL,p[0],p[2],5,1.2,.5,1.5,ht+.4,-1)
    else:chaine_(CHN,(p[0],ht+.3,p[2]),(p[0],AT[1]+2.5+.3*k,p[2]),.10,FER,0);FO.tube(OU,[V(p[0],AT[1]+2.5+.3*k,p[2])+V(.0,0,0),V(p[0]+.16,AT[1]+2.25+.3*k,p[2]),V(p[0],AT[1]+2.1+.3*k,p[2]),V(p[0]-.18,AT[1]+2.25+.3*k,p[2])],[.05,.06,.05,.02],FER,NU,6)
for a in(-.35,.12):
    d=V(math.cos(a),0,math.sin(a));s_=np.cross(UP,d);c=AT+d*6.3
    for y in(.55,1.45):FO.bloc(OUS,c+UP*y,(s_,UP,d),(1.25,.07,.38),PO2,PIERRE,.03)
    for q in(-1,1):FO.bloc(OUS,c+s_*q*1.15+UP*.95,(s_,UP,d),(.10,.95,.34),PO,PIERRE,.04)
    for y in(.62,1.52):
        for q in range(4):
            p=c+s_*(-.82+q*.54+g.normal()*.03)+UP*y
            if (q+int(y*2))%3==0:FO.bloc(OU,p+UP*.11,(s_,UP,d),(.16,.11,.26),[PO,POC][q%2],PIERRE,.03);FO.bloc(OU,p+UP*.225,(s_,UP,d),(.09,.01,.18),NOIR,MAT,.0)
            else:h=g.uniform(.28,.5);FO.tour(OU,RY(p),0,0,[(.10,0),(.19,h*.35),(.17,h*.7),(.09,h*.88),(.12,h),(0,h)],['#6b4a3a',POC,'#4a5560'][q%3],PIERRE,9)
for k in range(9):a,r=g.uniform(0,6.28),g.uniform(2.6,5.2);p=AT+V(math.cos(a)*r,.04,math.sin(a)*r);bl(OU,p,(.13,.05,.27),[PO,PO2,OR][k%3],PIERRE if k%3<2 else NU,(V(math.cos(a*3),0,math.sin(a*3)),UP,V(-math.sin(a*3),0,math.cos(a*3))),.03)
# la loge du guetteur : une longue-vue, un tabouret, des encoches au mur
GU=V(-201.,-10.4,26.5);prisme(OUS,GU+V(-2.,-.1,-1.6),UP,.16,1.2,PO2,PIERRE,6);d=FO.unit(V(-.7,-.35,-.6));FO.tube(OU,[GU+V(-2.,1.25,-1.6)-d*.6,GU+V(-2.,1.25,-1.6)+d*.9],.13,OR,NU,10);FO.tube(OU,[GU+V(-2.,1.25,-1.6)+d*.9,GU+V(-2.,1.25,-1.6)+d*1.2],.19,FER,NU,10);prisme(OUS,GU+V(-.9,-.1,-.5),UP,.36,.55,PO,PIERRE,8)
for k in range(23):bl(OU,GU+V(-3.5+.0*k,1.+.34*(k//6),-1.2+.16*(k%6)),(.03,.12,.03),POC,PIERRE,ch=.0)
# ce que la Main Noire a laissé : ils sont venus avec un filin et des charges, et ils ne sont pas repartis
for c,d_,a,col in(((-211.,-32.6,-33.4),(.8,.55,.6),.4,BL),((-210.3,-32.6,-35.),(.6,.45,.5),1.2,ORA),((-229.,-34.4,-83.),(.8,.55,.6),.5,BL2),((-200.6,-14,12.),(.6,.45,.5),.3,CR)):caisse(PIS,c,d_,a,col)
for c,col,cu in(((-209.9,-32.6,-37.6),ORA,None),((-229.8,-34.4,-81.4),ROU,1.)):bidon(PIS,c,col,cu)
for c,a,col in(((-216.,-32.5,-39.4),.3,ORA),((-268.6,-32.75,-40.),2.,CR),((-239.,-34.3,-77.8),1.,ORA)):casque(PI_,c,a,col)
etendard((-216.6,-32.6,-33.4),4.,2.6,1.3,2.2);griffure((-243.8,-34.4,-76.9),.05,3.4);griffure((-251.5,-34.4,-76.4),2.9,2.6);poutre(PI_,(-212.,-32.8,-40.8),(-212.3,-29.4,-41.6),.2,BL);FO.tube(PI_,[(-212.3,-29.5,-41.6),(-217,-31.6,-40.5),(-222,-33.8,-39.)],.05,ENCRE,PEINT,4,False)
for c,r in((V(-199.,-12.2,11.3),8.),(V(-210.6,-30.9,-39.9),9.),(V(-195.,-12.3,15.8),7.),(V(-253.8,-30.9,42.2),9.),(V(-254.2,-30.9,72.6),9.),(V(-262.,-30.9,64.8),8.),(V(-230.6,-32.7,-84.4),9.),(V(-221.6,-32.7,-73.4),8.),(V(-276.9,-31.7,64.),8.)):lanterne(c,r)
for c,r,n in((PL1,4.6,26),(I1,5.6,34),(I3,5.,28),(RS,5.4,30),(IO,4.,18),(AT,5.8,20),(FI,7.4,34),(V(-206,-25,-21),1.9,8),(V(-202,-20,-13),1.9,8),(V(-275,-33.4,62.5),2.6,10),(V(-341,-33.4,-6),3.,12),(GU,3.,8)):eclats(c,r,n,.5)
for c,a,l in(((-271.,-32.7,-34.4),.7,.6),((-274.2,-32.7,-38.5),2.,.5),((-242.4,-34.3,-76.2),1.1,.7)):os_(c,a,l)
# la porte ronde de la base, au fond, au nord
PW=V(-214.2,-31.5,-95.5);cadre_rond(PW,Z1);BATTANT=T_();disque_rond(BATTANT,V(0,0,0),X1)
ht=next((y for y in np.arange(-32.,0.,.25) if champ([(-228.4,y,-79.6)])[0]>0),-20.);CLO5=V(-228.4,min(ht-1.2,-25.),-79.6);poutre(CHN,CLO5+UP*.1,V(CLO5[0],ht+.6,CLO5[2]),.12,FER,NU);CLOC=cloche_();FO.tour(OU,RY(CLO5-UP*1.5),0,0,[(1.02,0),(1.06,.12),(.94,.30)],CR,MAT,10)
# ------------------------------------------------------------------ ce qui bouge, à part
DAL=T_();prisme(DAL,(0,-1.5,0),UP,2.45,1.5,PO2,PIERRE,8,.39,2.3,.14,toit=FO.ton(PO,1.05));FO.anneau(DAL,RY(V(0,-.03,0)),0,0,1.65,1.82,.05,OR,NU,20);prisme(DAL,(0,-4.,0),UP,1.1,2.6,PO2,PIERRE,8,.2,3.)
ORG=T_();g=np.random.default_rng(7)
for i,j in((0,0),(1,0),(0,1),(-1,1),(-1,0),(0,-1),(1,-1)):u,v=(i+j*.5)*1.732*.74,j*1.5*.74;prisme(ORG,(u,-4.5,v),UP,.74,4.5-(.0 if i==j==0 else .18*g.random()),FO.ton([NOIR,GRIS,'#403544'][int(g.integers(3))],g.uniform(.95,1.2)),MAT,6,PI/6,4.)
GON=T_();R=FO.rep(V(0,-1.35,0),X1,UP);FO.tour(GON,R,0,0,[(0,-.10),(1.0,-.10),(1.32,-.04),(1.36,.06),(1.18,.10),(.5,.14),(.42,.26),(0,.30)],'#a8743a',NU,22);FO.anneau(GON,R,0,0,.86,.95,.16,OR,NU,22);FO.tour(GON,(R[0],R[1],-R[2],-R[3]),0,0,[(0,.10),(1.0,.10),(1.32,.04)],'#7c5630',NU,22);[FO.tube(GON,[(q,0,0),(q*.9,-.35,0)],.035,FER,NU,4) for q in(-.66,.66)]
HER=T_()
for q in range(5):poutre(HER,(0,0,(q-2)*.75),(0,4.4,(q-2)*.75),.2,FER,NU)
for y in(.9,2.4,3.9):poutre(HER,(.02,y,-1.9),(.02,y,1.9),.22,ROU,PEINT,.3)
# ------------------------------------------------------------------ la lumière
PR,tn=couleur_roche(14.,(-14,20));L_=nappe(-352,-172,-100,88,LAVE,6.);m=NAGE[np.clip(((L_[0][:,0]-LO[0])/CEL).astype(int),0,nx-1),np.clip(((L_[0][:,2]-LO[2])/CEL).astype(int),0,nz-1)]
lib=(champ(L_[0]+UP*.3)<1.);L_=(*L_[:3],L_[3][lib[L_[3]].any(1)]);u_,j_=np.unique(L_[3],return_inverse=True);FEU['lac']=(L_[0][u_],L_[1][u_],L_[2][u_],j_.reshape(-1,3));dans(FEU['lac'][0],FEU['lac'][3],EL)
c0=V(-237.,-9.,49.);co=V(-.2,0,-1.);COTE=co;co=FO.unit(co);Lc=[c0-co*4,c0,c0+co*2.+UP*-.3]+[c0+co*(2.+1.7*math.sqrt(t))-UP*(.3+t*27) for t in np.linspace(.08,1.02,12)];FEU['coulee']=joindre([ruban(Lc,[1.6]*3+[1.3+.9*t for t in np.linspace(0,1,12)],4)]);dans(FEU['coulee'][0],FEU['coulee'][3],V(4.6,1.55,.32))
cuire(None,2.3,8.,52.)
for n,t in(('dalle',DAL),('orgue_bas',ORG),('gong',GON),('battant',BATTANT),('herse',HER),('cloche',CLOC)):libre(n,endroit(t.fini()))
import forges_bete;B_=forges_bete.faire(FO,prisme,MAT);P,N,C,U,W,F=B_;maille('couveuse',P,N,C,U,np.c_[forges_bete.POIDS,W],F)
ranger('fleuve',48)
exec(open('outils/fleuve_scene.py').read())
