"""Fabrique le Grand Vide : une longue faille sans fond, au cœur du canyon. Partout ailleurs, les chutes sont figées ; ici, tout tombe encore.
Usage : python3 outils/vide_pieces.py, godot --headless -s outils/portes_range.gd -- vide_pieces vide_pieces, puis python3 outils/vide.py, puis
  godot -s outils/vers_godot.gd -- /tmp/vide.json /tmp/vide.bin scenes/region/vide/     (sans --headless)
  godot --headless -s outils/habits.gd -- vide
Mêmes outils que les autres salles des Chutes (canyon_*.py). La faille court le long de x : on entre à l'est (x = 50, y = 0), on file vers l'ouest,
le cirque de la grande chute est au bout (x = -46), et l'on revient par le haut. s = +1 : la paroi sud ; s = -1 : la paroi nord. m : mètres dans la roche (négatif : au-dessus du vide)."""
import sys,os,json,math,time,numpy as np
sys.path.insert(0,os.path.dirname(__file__));os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
from scipy.ndimage import map_coordinates
from skimage.measure import marching_cubes
import fast_simplification as fs
t0=time.time();R=np.random.default_rng(61)
PAS=.5;LO=np.array([-74.,-24.,-38.]);HI=np.array([64.,60.,42.])
EAU=-100.
ZONE='vide'
exec(open('outils/canyon_base.py').read())
SOLEIL=np.array([.34,.86,.46]);SOLEIL/=np.linalg.norm(SOLEIL)              # il entre de biais par la fente du ciel : le haut de la paroi nord est en plein jour, le bas ne l'a jamais vu
RAD=math.pi/180
ZC=lambda x:5.*np.sin(np.asarray(x,float)/19.+.5)                          # la faille serpente
XA=-46.;ZA=float(ZC(XA));RA=17.                                            # le cirque de la grande chute
def plan_(x,z):
    x=np.asarray(x,float);z=np.asarray(z,float)
    f=np.maximum(np.abs(z-ZC(x))-10.5-(bruit2(x,z*0,16,5)-.5)*3.,np.maximum(x-50.,-46.-x));return smin(f,np.hypot(x-XA,z-ZA)-RA-(bruit2(x,z,14,6)-.5)*2.,4)
def evase(y):return .05*np.maximum(y-6,0)
P2=plan_(x2,z2);r2=np.hypot(x2,z2);a2=np.degrees(np.arctan2(-z2,x2))%360;MN=P2[:,None,:];MILIEU=ZC
def bz(s,x,y,m=0.):
    """le z de la paroi, du côté s, à cette hauteur, décalé de m dans la roche"""
    z=float(ZC(x))+s*np.arange(4.,34.,.05);v=plan_(np.full_like(z,x),z)-evase(y)-m;i=np.argmax(v>0);return float(z[i])
def B_(s,x,y,m=0.):return np.array([x,y,bz(s,x,y,m)])
def cir(a,r,y):return np.array([XA+r*math.cos(a*RAD),y,ZA-r*math.sin(a*RAD)])
def cb(a,y,m=0.):
    """un point de la paroi du cirque, à l'angle a (180 : l'ouest, au fond ; 90 : le nord)"""
    r=np.arange(6.,44.,.05);v=plan_(XA+r*math.cos(a*RAD),ZA-r*math.sin(a*RAD))-evase(y)-m;return cir(a,float(r[np.argmax(v>0)]),y)
sol=np.full_like(x2,-60.);bord=47.+(bruit2(x2,z2,18,9)-.5)*9;poids=np.ones_like(x2)*.75
mur0=P2[:,None,:]-evase(Y);CALME=.45
exec(open('outils/canyon_parois.py').read())
del CALME;D=D.astype('f4')
exec(open('outils/canyon_rond.py').read())
CREUX_=[];AN=np.degrees(np.arctan2(-(z2-ZA),x2-XA))%360;RAA=np.hypot(x2-XA,z2-ZA)
def corniche(yl,masque,avance,dedans,haut):
    global D
    s=etage_(yl-10,yl+1);m=P2[:,None,:]-evase(yl);b=masque+(bruit2(x2,z2,5,51)-.5)*1.2
    v=np.minimum(np.minimum(m+avance+(bruit2(x2,z2,4.5,52)-.5)[:,None,:]*1.3+(Y[:,s]-yl)*.62,yl-Y[:,s]),b[:,None,:]);D[:,s]=smax(D[:,s],v,.5);CREUX_.append((yl,m,b,dedans,haut))
def cote(s,x0,x1):return np.minimum((x1-x0)/2-np.abs(x2-(x0+x1)/2),(z2-ZC(x2))*s+1.)            # un morceau de paroi, au nord ou au sud
def arc(a0,a1):return ((a1-a0)/2-np.abs(((AN-(a0+a1)/2+180)%360)-180))*RAD*RAA                # un morceau du cirque
def creuser_corniches():
    global D
    for yl,m,b,dedans,haut in CREUX_:
        s=etage_(yl-1,yl+haut+1);v=np.minimum(np.minimum(np.minimum(dedans-m,Y[:,s]-yl),yl+haut-Y[:,s]),b[:,None,:]+1.2);D[:,s]=smin(D[:,s],-v,.5)
def lit0(p):return float(map_coordinates(D,((np.asarray(p,float)-LO)/PAS)[:,None],order=1,mode='nearest')[0])
# ------------------------------------------------------------------ les replats. En bas, vers l'ouest ; en haut, le retour vers l'est ; dans le cirque, la montée vers le Trône
Y0_,YL2,YL3,YL4,YL5,YL6,YL8,YL9,YL10,YT1,YT2,YT3,YSE=0.,1.5,3.,3.,10.,8.8,17.,19.,23.5,15.8,22.3,28.8,27.
s_=etage_(-14,1);D[:,s_]=smax(D[:,s_],np.minimum(-Y[:,s_],(x2-38.5+(bruit2(x2,z2,5,3)-.5)*1.6)[:,None,:]+Y[:,s_]*.62),.5)          # le bord du vide : la terrasse de l'arrivée, d'une paroi à l'autre
corniche(YL2,cote(-1,15.,27.),4.4,1.8,4.6);corniche(YL3,cote(-1,-8.,6.),4.6,2.,5.);corniche(YL4,cote(1,-28.,0.),5.,4.6,5.6)
corniche(YL5,arc(200.,287.),4.6,1.6,4.);corniche(YL6,arc(74.,160.),4.6,1.8,5.);corniche(YL8,cote(-1,-35.,-22.5),4.4,1.8,4.6);corniche(YL9,cote(-1,-9.5,5.),4.4,1.8,4.6);corniche(YL10,cote(-1,24.,41.),4.4,2.,5.)
corniche(YT1,arc(214.,300.),4.6,1.8,4.2);corniche(YT2,arc(62.,150.),4.6,1.8,4.6);corniche(YT3,arc(212.,300.),5.,2.6,6.);corniche(YSE,cote(1,9.,20.),3.6,2.6,4.2)
creuser_corniches()
# un rocher énorme, coincé en travers de la faille : on passe dessus par le haut
zr=bz(-1,14.5,21.,0.);roc((14.5,20.2,zr+1.6),(3.4,2.9,5.4),.8,.2,plat=21.2)
for c,r,t in(((-21.,33.,ZC(-21)),(4.,3.4,13.),.35),((31.,38.,ZC(31)),(3.6,3.,13.),-.3),((-3.,-12.,ZC(-3)),(4.4,3.6,14.),.2),((24.,-14.,ZC(24)),(3.4,3.,14.),-.35),((-30.,42.,ZC(-30)),(5.,3.6,14.),-.2)):roc(c,r,1.6,t)          # d'autres, plus haut et plus bas
roc((-63.4,45.,ZA),(5.4,3.4,7.2),1.4)                                       # la lèvre d'où tombe la grande chute
# ------------------------------------------------------------------ les galeries
ARR=[(59.,0.,14.),(57.,0.,8.5),(53.5,0.,5.2),(48.6,0.,float(ZC(48))+.4)];ARR=[np.array(p) for p in ARR];couloir(ARR,3.4,4.)                                    # l'arrivée depuis la cité
MONT1=[B_(1,-26.5,YL4,1.),B_(1,-30.,4.4,5.),B_(1,-34.5,7.2,5.6),cb(300.,9.5,4.),cb(290.,YL5,.6),cb(284.,YL5,-1.2)];couloir(MONT1,3.,3.4)                       # du camp au cirque
MONT2=[cb(80.,YL6,-1.),cb(75.,YL6+.2,3.),B_(-1,-40.5,10.6,7.),B_(-1,-36.,13.2,9.6),B_(-1,-31.,15.6,8.),B_(-1,-29.,YL8,3.2),B_(-1,-29.5,YL8,-1.2)];couloir(MONT2,3.,3.3)              # du cirque au chemin du haut
XN=33.;NID2=[B_(-1,XN,YL10,1.),B_(-1,XN,YL10,10.5)];couloir(NID2,3.4,3.9)                                                                               # vers les Nids
AT3=256.;TRO=[cb(AT3,YT3,1.),cb(AT3,YT3,12.)];couloir(TRO,4.2,5.)                                                                                          # vers le Trône
# derrière la grande chute, une grotte : il suffit d'aller voir
GC=cb(181.,YL5,5.9);s_=etage_(YL5-6,YL5+1);v=np.minimum(np.minimum((P2-evase(YL5))[:,None,:]+1.7+(Y[:,s_]-YL5)*.5,YL5-Y[:,s_]),arc(181.,204.)[:,None,:]);D[:,s_]=np.maximum(D[:,s_],v)
couloir([cb(188.,YL5,-.6),cb(184.,YL5,2.5),GC],2.5,3.);sl=coin(GC+(0,1.6,0),(4.6,3.2,4.6),.6);D[sl]=smin(D[sl],-np.minimum(np.minimum(4.-np.hypot(X[sl]-GC[0],Z[sl]-GC[2]),Y[sl]-YL5),YL5+4.-Y[sl]),.4)
# le fond du cirque reste lisse derrière l'eau
sl=coin(cir(180.,RA-1.,24.),(3.,24.,6.2),.5);D[sl]=np.minimum(D[sl],np.where((Y[sl]>YL5+3.2)|(Y[sl]<YL5-4.),np.hypot(X[sl]-XA,Z[sl]-ZA)-RA+.6,9.))
# ------------------------------------------------------------------ des niches et des restes de maisons dans les parois
NICHES=[]
r_=np.random.default_rng(3)
for k in range(700):
    if len(NICHES)>=30:break
    s=1 if r_.random()<.5 else -1;x=r_.uniform(-30.,46.);y=r_.uniform(-14.,41.);p=B_(s,x,y,0.)
    if any(abs(y-yl-1.6)<4. and sd==s and a_-3<x<b_+3 for yl,sd,a_,b_ in((YL2,-1,15,27),(YL3,-1,-8,6),(YL4,1,-34,0),(YL8,-1,-38,-22),(YL9,-1,-9.5,5),(YL10,-1,24,41),(YSE,1,9,20),(21.,-1,9,20),(5.,-1,4,17),(0.,1,38,50),(0.,-1,38,50))):continue
    if any(np.linalg.norm(p-c)<5. for c,_,_ in NICHES) or lit0(B_(s,x,y,3.6))<1. or lit0(B_(s,x,y,-2.6))>-1.:continue
    e=r_.uniform(.9,1.6);sl=coin(p+(0,.4*e,s*.6),(1.1*e,1.35*e,2.2*e),.4);D[sl]=smin(D[sl],-np.minimum(np.minimum(np.minimum(1.0*e-np.abs(X[sl]-p[0]),1.3*e-np.hypot(X[sl]-p[0],np.maximum(Y[sl]-p[1]-.4*e,0)*1.1)),Y[sl]-p[1]+.8*e),2.*e-np.abs(Z[sl]-p[2]-s*.4)),.2);NICHES.append((p-(0,.8*e,0),e,s))
SUSPENDUS=[];BLOCS=[];PAS_=[]
LAMPES=[(56.,2.8,7.6,1.,6.5,1),(41.2,1.7,float(ZC(41.2))+7.2,1.1,6.5,1),(48.,1.7,float(ZC(48.))-7.4,1.1,6.5,0),(*(B_(1,-12.,YL4+3.,1.2)),1.3,8.5,1),(*(B_(1,-24.,YL4+2.8,1.6)),1.1,7.,1),(*(MONT1[2]+(0,2.4,0)),1.,6.,1),(*(MONT2[2]+(0,2.4,0)),1.,6.,1),(*(GC+(0,2.5,0)),1.3,6.,1),(*(B_(1,13.2,YSE,1.4)+(0,2.5,0)),1.5,7.5,1),(*(TRO[1]+(0,3.2,0)),1.2,8.,1),
 (*(B_(-1,20.,YL2+2.6,.6)),.8,6.,0),(*(B_(-1,-2.,YL3+2.8,.8)),.9,6.5,0),(*(cb(120.,YL6+2.8,.6)),.9,7.,0),(*(cb(240.,YL5+2.8,.4)),.9,7.,0),(*(B_(-1,XN,YL10+2.6,6.)),1.,6.5,0)]
LAMPES+=[(*(p+np.array([0,1.1*e,-s*.5])),.62,4.6,0) for i,(p,e,s) in enumerate(NICHES) if i%4==2]      # une lampe brûle encore dans une niche sur quatre
def humide(P):
    """l'eau de la grande chute verdit tout le cirque ; ailleurs, seulement le bord des replats"""
    x,y,z=P[:,0],P[:,1],P[:,2];m=plan_(x,z)-evase(y);d=np.hypot(x-XA,z-ZA)
    return np.clip(.26+.5*np.exp(-((m+3.8)/1.6)**2)+.45*lis(24,12,d)*lis(40,10,y)+.25*lis(30,44,y),0,1)
def frais(P):return np.zeros(len(P))
CIEL=55.;TRIANGLES=78000;VERT_HAUT=.24;VERT_OMBRE=.55
def MORCEAUX(P):return np.where(P[:,0]<-33.,0,np.where(P[:,0]<2.,np.where(P[:,2]>ZC(P[:,0]),1,2),np.where(P[:,2]>ZC(P[:,0]),3,4)))
DEDANS=dict(taille=(2.1, 1.2, 2.1),creux=.34,bord=.30,triangles=88000,loin=lambda v:(lit(mur0,v)>12)&(v[:,1]>33),lampes=[(x,y,z,f*1.5,r*.68) for x,y,z,f,r,v in LAMPES])          # les murs des pièces : outils/canyon_dedans.py
LUEUR_MIN=lambda P:.17+.10*lis(-4,20,P[:,1])+sum(f*np.exp(-(np.linalg.norm(P-np.array([x,y,z]),axis=1)/r)**2) for x,y,z,f,r,v in LAMPES)
_peau=open('outils/canyon_peau.py').read();a_='D[[0,-1]]=3;D[:,0]=3;D[:,:,[0,-1]]=3';assert _peau.count(a_)==1
exec(_peau.replace(a_,'D[[0,-1]]=np.where(D[[0,-1]]>0,3,D[[0,-1]])').replace("(lit(mur0,v)>11)&(v[:,1]>30)","(lit(mur0,v)>12)&(v[:,1]>33)"))                      # le bas se perd dans le noir : on ne ferme pas
import grottes_flore as _FL
if not hasattr(_FL.M,'_tour'):
    _FL.M._tour=_FL.M.tour
    def _tour(s,*a,**k):q=len(s.f);_FL.M._tour(s,*a,**k);s.f[q:]=[(x,z,y) for x,y,z in s.f[q:]]
    _FL.M.tour=_tour
def PAVE(P):
    y=P[:,1];return (np.linalg.norm(P-GC,axis=1)<4.4)|(y<-9.)|((np.abs(y-YL4)<.6)&(P[:,0]>-27)&(P[:,0]<-3)&(P[:,2]>0)&(np.random.default_rng(1).random(len(P))<.8))
M_JONC=lambda P:P[:,1]>99;M_ARBRE=lambda P:(P[:,1]>24);M_SOUCHE=lambda P:P[:,1]>99;M_PEND=lambda P:P[:,1]>-8;M_NID=lambda P:P[:,1]>99;DENSITE=.8;LIANES=1.5;CASE=(28.,24.)
exec(open('outils/canyon_flore.py').read())
PORTEE.update(herbe=30,fleur=28,caillou=28,coussin=42,fougere=38,pendante=52,liane=85,buisson=60,arbuste=130)
VOLEE=[]
print('semis',{n:sum(c for p,c in SEMES.values() if p==n) for n in PORTEE},'triangles de plantes',sum(TRI[p]*c for p,c in SEMES.values()))
# ------------------------------------------------------------------ des cordes à linge arrachées, et de longs draps qui pendent dans le vide
DRAPS=[(.24,.30,.56),(.50,.22,.38),(.34,.62,.50),(.90,.84,.70)]
def drap(m,p,u,larg,haut,c,ph):
    p=np.array(p,float);u=np.array(u,float)*(1,0,1);u/=np.linalg.norm(u);n=np.array([-u[2],0,u[0]]);o=len(m.v);nx,ny_=4,7
    for j in range(ny_+1):
        t=j/ny_
        for i in range(nx+1):
            s=i/nx-.5;bas=haut*t*(1+.10*math.sin(s*9+ph)+(.16*math.sin(s*23+ph*2) if j==ny_ else 0));l=larg*(1-.12*math.sin(math.pi*t));q=p+u*s*l-np.array([0,bas+.10*larg*(1-4*s*s)*(1-t),0])+n*.14*math.sin(s*6+ph+t*3)*(.3+t);m.pt(tuple(q),np.array(c)*(1.10 if (i+int(ph*3))%2 else .92)*(1-.16*t),0.,.95*t**1.3)
    for j in range(ny_):
        for i in range(nx):q=o+j*(nx+1)+i;m.f+=[(q,q+nx+1,q+1),(q+1,q+nx+1,q+nx+2)]
_m=FL.M();_r=np.random.default_rng(8);CORDES=[]
def corde_(a,b,fl,n):
    a=np.array(a,float);b=np.array(b,float);CORDES.append((a,b,fl))
    for i in range(n):
        t=(i+.7)/(n+.4)
        if _r.random()<.6:drap(_m,a*(1-t)+b*t-np.array([0,fl*4*t*(1-t),0]),b-a,_r.uniform(.8,1.4),_r.uniform(1.4,3.4),DRAPS[int(_r.integers(4))],i*1.9)
corde_(B_(-1,8.,31.),B_(1,14.,34.),2.4,12);corde_(B_(1,-12.,24.),B_(-1,-18.,27.),2.2,11);corde_(B_(1,30.,14.),B_(-1,36.,17.),1.8,10);corde_(cb(300.,38.),cb(60.,36.),3.,18);corde_(B_(1,-26.,16.),B_(1,-8.,18.),1.2,9)
for k,(s,x,y,m_) in enumerate(((-1,18.,YL2,-4.3),(-1,24.,YL2,-4.3),(-1,0.,YL3,-4.5),(1,-20.,YL4,-4.9),(1,-8.,YL4,-4.9),(-1,-29.,YL8,-4.3),(-1,1.,YL9,-4.3),(-1,30.,YL10,-4.3),(-1,37.,YL10,-4.3),(1,14.,YSE,-3.5))):drap(_m,B_(s,x,y-.1,m_),(1,0,0),_r.uniform(1.4,2.4),_r.uniform(3.,6.5),DRAPS[k%4],k*1.7)
range_('sechoirs',*_m.fin())
json.dump({'maillages':MA,'semis':SE},open('/tmp/vide.json','w'));open('/tmp/vide.bin','wb').write(BIN)
print('rangé',len(MA),'maillages',len(SE),'semis',round(time.time()-t0,1))
if not os.environ.get('SANS_SCENE'):exec(open('outils/vide_scene.py').read())
