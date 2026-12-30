"""Fabrique l'essai de la cité suspendue : un morceau du grand gouffre des Chutes, avec ses trois étages accrochés aux parois.
Usage : python3 outils/cite.py   (depuis la racine du projet), puis
  godot -s outils/vers_godot.gd -- /tmp/cite.json /tmp/cite.bin scenes/region/cite/     (sans --headless)
  godot --headless -s outils/habits.gd -- cite
Mêmes outils que les autres salles des Chutes (canyon_*.py), mais tout tourne autour d'un centre : la grande cascade figée, creuse, en (0, 0).
On place les choses par leur angle (0 = est, 90 = nord, 180 = ouest, 270 = sud) et leur distance à la paroi (négative : au-dessus du vide).
  en haut (y = 16 à 21), les toits ; au milieu (y = 0 à 5), la cité ; en bas (y = -20), les berges, sous le surplomb."""
import sys,os,json,math,time,numpy as np
sys.path.insert(0,os.path.dirname(__file__));os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
from scipy.ndimage import map_coordinates
from skimage.measure import marching_cubes
import fast_simplification as fs
t0=time.time();R=np.random.default_rng(71)
PAS=.5;LO=np.array([-46.,-30.,-46.]);HI=np.array([46.,58.,46.])
EAU=-20.6
ZONE='cite'
exec(open('outils/canyon_base.py').read())
SOLEIL=np.array([.82,.92,-.68]);SOLEIL/=np.linalg.norm(SOLEIL)            # une étoile plus basse qu'ailleurs, au nord-est : de l'arrivée on voit les parois éclairées, et le fond reste à l'ombre
# ------------------------------------------------------------------ le plan
RAD=math.pi/180
r2=np.hypot(x2,z2);a2=np.degrees(np.arctan2(-z2,x2))%360
def RW(a):
    """la paroi, à cet angle : sa distance au centre, à hauteur de la cité"""
    a=np.asarray(a,float)*RAD;return 30.+(bruit2(30*np.cos(a),30*np.sin(a),17,5)-.5)*7
def evase(y):return .10*np.maximum(y-10,0)+7.*lis(-9,-15,y)              # le gouffre s'ouvre vers le haut ; en bas, il se creuse sous un surplomb
def RY(a,y):return float(RW(a)+evase(np.float64(y)))
def pol(a,r,y=0.):return np.array([r*math.cos(a*RAD),y,-r*math.sin(a*RAD)])
def au_mur(a,m,y):return pol(a,RY(a,y)+m,y)                              # m mètres dans la paroi (négatif : devant)
RW2=RW(a2);MN=(r2-RW2)[:,None,:]                                         # distance à la paroi, sans relief ni évasement
MILIEU=lambda x:0.
MARES=[(62.,31.,5.),(105.,24.,3.6),(196.,30.,5.5),(243.,33.,4.),(352.,27.,4.4)]     # des bassins plus petits, sur les berges : angle, distance, rayon
sol=-20.+(bruit2(x2,z2,9,11)-.5)*.5
for a,r_,q in [(0.,0.,11.)]+MARES:
    c=pol(a,r_);e=np.hypot(x2-c[0],z2-c[2])/q;p=(4.8 if q>8 else 1.7);sol=np.where(e<1.12,np.minimum(sol,-20.-p*lis(1.08,.55,e)),sol)
bord=46.+(bruit2(x2,z2,22,9)-.5)*9;poids=np.ones_like(x2)
mur0=(r2-RW2)[:,None,:]-evase(Y);CALME=.55
exec(open('outils/canyon_parois.py').read())
del CALME;D=D.astype('f4')
# ------------------------------------------------------------------ les outils : tout se dit en angle, distance et hauteur
def ecart(a):return ((a2-a+180)%360)-180
def etage_(y0,y1):return slice(max(0,int((y0-LO[1])/PAS)),int((y1-LO[1])/PAS)+2)
CREUX_=[]
def corniche(yl,a0,a1,avance,dedans,haut):
    """une rue : un replat le long de la paroi, qui avance au-dessus du vide et entre un peu dans la roche"""
    global D
    s=etage_(yl-9,yl+1);m=(r2-RW2)[:,None,:]-evase(yl);b=((a1-a0)/2-np.abs(ecart((a0+a1)/2)))*RAD*r2
    v=np.minimum(np.minimum(m+avance+(Y[:,s]-yl)*.62,yl-Y[:,s]),b[:,None,:]);D[:,s]=smax(D[:,s],v,.6)
    CREUX_.append((yl,m,b,dedans,haut))
def creuser_corniches():
    global D
    for yl,m,b,dedans,haut in CREUX_:
        s=etage_(yl-1,yl+haut+1);v=np.minimum(np.minimum(np.minimum(dedans-m,Y[:,s]-yl),yl+haut-Y[:,s]),b[:,None,:]-.6);D[:,s]=smin(D[:,s],-v,.5)
def boite(signe,a,r0,r1,y0,y1,l,t=0.,arr=0.,k=.3):
    """une boîte tournée vers le centre : de r0 à r1, de y0 à y1, large de l, décalée de t le long de la paroi. signe : +1 on bâtit, -1 on creuse"""
    rm=(r0+r1)/2;h=np.array([(r1-r0)/2,(y1-y0)/2,l/2]);c,s=math.cos(a*RAD),-math.sin(a*RAD);T=(-math.sin(a*RAD),-math.cos(a*RAD));o=np.array([rm*c+t*T[0],(y0+y1)/2,rm*s+t*T[1]])
    e=math.hypot(h[0],h[2]);sl=coin(o,(e,h[1],e),1.5);dx,dz=X[sl]-o[0],Z[sl]-o[2]
    q=[np.abs(dx*c+dz*s)-(h[0]-arr),np.abs(Y[sl]-o[1])-(h[1]-arr),np.abs(dx*T[0]+dz*T[1])-(h[2]-arr)];m=np.maximum(np.maximum(q[0],q[1]),q[2])
    v=-m if not arr else arr-(np.sqrt(sum(np.maximum(x,0)**2 for x in q))+np.minimum(m,0))
    D[sl]=(smax(D[sl],v,k) if k else np.maximum(D[sl],v)) if signe>0 else (smin(D[sl],-v,k) if k else np.minimum(D[sl],-v))
def rampe(a0,y0,a1,y1,m0,m1,haut):
    """une montée qui tourne avec la paroi, de l'angle a0 à l'angle a1, entre m0 et m1 mètres de profondeur. La roche est remplie dessous"""
    global D
    n=abs(a1-a0);t=np.clip((ecart((a0+a1)/2)*(1 if a1>a0 else -1)+n/2)/n,0,1);b=(n/2-np.abs(ecart((a0+a1)/2)))*RAD*r2;sy=(y0+(y1-y0)*t)[:,None,:];s=etage_(min(y0,y1)-5,max(y0,y1)+haut+1)
    c=np.minimum(MN-m0,m1-MN);D[:,s]=np.maximum(D[:,s],np.minimum(np.minimum(np.minimum(c+.7,b[:,None,:]+.5),sy-Y[:,s]),Y[:,s]-sy+4.))
    v=np.minimum(np.minimum(c,b[:,None,:]),np.minimum(Y[:,s]-sy,sy+haut-Y[:,s]));D[:,s]=smin(D[:,s],-v,.3)
MAISONS=[]
def maison(nom,a,m,y,p,l,h,portes,haut=None,dome=False,trou=False,oeil=True,base=2.2):
    """une maison de terre claire : a = son angle, m = où est son milieu par rapport à la paroi, p et l = profondeur et largeur, h = hauteur sous plafond.
    portes : g et d (vers les côtés), i (vers la paroi), o (vers le vide). haut : la hauteur du toit"""
    r_=RY(a,y)+m;haut=y+h+1. if haut is None else haut;MAISONS.append(dict(nom=nom,a=a,r=r_,y=y,p=p,l=l,h=h,portes=portes,haut=haut,dome=dome,trou=trou,oeil=oeil,base=base))
    boite(1,a,r_-p/2,r_+p/2,y-base,haut,l,arr=1.05,k=.5)
    if dome:
        c=pol(a,r_,haut-.3);sl=coin(c,(p*.3,1.6,p*.3));D[sl]=smax(D[sl],ell(sl,c,(p*.30,1.6,p*.30)),.4)
def vider_maisons():
    for q in MAISONS:
        a,r_,y,p,l,h=(q[k] for k in('a','r','y','p','l','h'));boite(-1,a,r_-p/2+.85,r_+p/2-.85,y,y+h,l-1.7,arr=.0,k=.35)
        for c in q['portes']:
            if c in 'gd':boite(-1,a,r_-.8,r_+.8,y,y+2.45,2.4,t=(l/2-.4)*(1 if c=='g' else -1),k=0)
            else:s=1 if c=='i' else -1;boite(-1,a,min(r_+s*(p/2-1.4),r_+s*(p/2+.8)),max(r_+s*(p/2-1.4),r_+s*(p/2+.8)),y,y+2.45,1.7,k=0)
        if q['oeil'] and 'o' not in q['portes']:
            c=pol(a,r_-p/2+.3,y+1.75);vide(tuple(c),(.95,.86,.95),.1)
        if q['trou']:boite(-1,a,r_-.95,r_+.95,y+h-.5,q['haut']+2.,1.9,k=0)
# ------------------------------------------------------------------ l'arche du ciel, d'où tombe la cascade
ARC=70.
c_,s_=math.cos(ARC*RAD),-math.sin(ARC*RAD);u=x2*c_+z2*s_;t=-x2*s_+z2*c_;haut_=etage_(33,50);Ya=Y[:,haut_];nb_=(bruit3(9,31)[:,haut_]-.5)*2.4
v=np.minimum(np.minimum((np.maximum(4.2+.0035*u**2-np.abs(t),9.6-r2))[:,None,:],Ya-(36.6+.0045*(32**2-u**2)*.35-1.6)[:,None,:]),43.6-Ya)+nb_
D[:,haut_]=smax(D[:,haut_],v,1.);D[:,haut_]=smin(D[:,haut_],-np.minimum(np.minimum((6.3-r2)[:,None,:],Ya-32),50-Ya),.8);del v,nb_,Ya
# ------------------------------------------------------------------ la spirale de la cascade : une dalle en l'air tous les 62 degrés. Elle fixe la hauteur des rues
K_A,K_Y=lambda k:(133.+62.*k)%360,lambda k:-19.+1.25*k                     # la dalle k : son angle, sa hauteur. 33 dalles, du bassin aux toits
OUV=[(K_A(16),K_Y(16)),(K_A(19),K_Y(19)),(K_A(30),K_Y(30)),(K_A(32),K_Y(32)),(133.,-20.6),(313.,-20.6)]     # par où l'on entre dans la cascade
YA_,YB_,YC1=K_Y(32),K_Y(30),16.                                           # les toits : 21 à l'est, 18,5 à l'ouest, 16 au sud
YM,YN,YE=0.,K_Y(19),K_Y(16)                                              # la cité : la rue basse, la rue haute (4,75), le quartier de l'est (1)
# ------------------------------------------------------------------ les rues
corniche(YA_,302.,422.,4.,1.6,5.);corniche(YB_,108.,206.,3.5,1.6,5.);corniche(YC1,232.,286.,3.5,2.,6.)
corniche(YN,120.,250.,2.,1.6,4.2);corniche(YM,150.,250.,5.,2.,3.5);corniche(YM,247.,330.,5.,2.,6.5);corniche(YE,338.,460.,4.6,2.,5.)
corniche(30.,75.,96.,3.,2.6,4.5)                                          # la terrasse du ciel : rien n'y monte, sauf l'Ancre
creuser_corniches()
# ------------------------------------------------------------------ les maisons
for n,a in(('Toit1',326.),('Toit2',346.),('Toit3',16.),('Toit4',34.)):maison(n,a,-1.1,YA_,5.6,6.2,2.9,'gd',dome=n=='Toit3')
for n,a in(('Atelier1',122.),('Atelier2',167.)):maison(n,a,-1.,YB_,5.4,6.4,2.9,'gd')
maison('Atelier3',180.,-1.6,YB_,4.6,5.,2.9,'gi',dome=True);maison('Sechoir',274.,-.8,YC1,5.2,6.,2.9,'gd')
for n,a,l,pt in(('Bas1',159.,5.4,'gi'),('Bas2',174.,5.8,'gd'),('Bas3',203.,6.,'gd'),('Bas4',218.,5.4,'di')):maison(n,a,-3.4,YM,4.6,l,3.1,pt,haut=YN-.25)
for n,a,l,pt,d in(('Sud1',260.,5.6,'gd',False),('Tour1',275.,8.,'gdi',False),('Sud2',291.,6.,'gi',False),('Sud3',305.,5.4,'gd',True),('Sud4',319.,5.4,'gi',False)):maison(n,a,-3.4,YM,4.6,l,3.1,pt,haut=4.4,dome=d)
maison('Tour2',275.,-3.4,4.75,4.6,5.4,3.1,'gd',haut=9.15,base=.6);maison('Tour3',275.,-3.6,9.5,4.4,5.,3.1,'d',haut=13.9,base=.6);maison('Sud2h',291.,-3.4,4.75,4.6,4.4,3.1,'gd',haut=9.1,base=.6)
for n,a,l,pt,d in(('Est1',349.,5.8,'gd',False),('Est2',6.,5.6,'gi',True),('Est3',23.,6.,'gd',False),('Est4',72.,5.8,'gd',False),('Est5',87.,5.4,'di',False)):maison(n,a,-3.1,YE,4.4,l,3.1,pt,dome=d)
maison('Est4h',72.,-3.1,YE+4.45,4.4,4.4,3.,'gd',base=.6)
NOYEE=(101.,17.5-RY(101.,-20.));maison('Noyee',NOYEE[0],NOYEE[1],-20.,5.2,5.6,2.9,'',trou=True,oeil=True)
vider_maisons()
# ------------------------------------------------------------------ ce qui passe dans la roche : courts passages, et toujours une ouverture sur le vide
boite(-1,0.,RY(0,YA_)-1.,45.,YA_,YA_+3.4,3.2)                             # l'arrivée
rampe(234.,YC1,198.,YN,2.6,5.2,2.9)                                       # l'escalier des tisserands : des toits du sud à la rue haute
boite(-1,235.5,RY(235.,YC1)+1.,RW(235.)+5.,YC1,YC1+3.,2.2);boite(-1,199.5,RW(199.)+1.,RW(199.)+4.6,YN,YN+2.9,2.2)
for a in(226.,216.,207.):y=YC1+(YN-YC1)*(234.-a)/36.;boite(-1,a,RW(a)-4.,RW(a)+3.4,y+.9,y+2.5,1.7)
rampe(96.,YE,157.,YM,3.,5.6,3.)                                           # la galerie du rideau : elle passe derrière la cascade du nord
boite(-1,97.,RW(97.)+1.,RW(97.)+5.,YE,YE+2.9,2.2);boite(-1,155.5,RW(155.)+1.,RW(155.)+5.,YM,YM+2.9,2.2)
FEN=(108.,116.,124.,132.,141.)
for a in FEN:y=YE+(YM-YE)*(a-96.)/61.;boite(-1,a,RW(a)-4.,RW(a)+3.6,y,y+2.6,2.)
boite(-1,128.,RW(128.)+5.,RW(128.)+10.5,.3,3.4,4.6);RESERVE_T=pol(128.,RW(128.)+8.4,.35)     # la réserve des tisserands
rampe(326.,YM,264.,-20.,3.6,6.2,3.)                                       # l'escalier de l'eau : de la rue basse aux berges
boite(-1,325.,RW(325.)+1.,RW(325.)+5.8,YM,YM+2.9,2.2)
for a in(317.,308.):y=YM-20.*(326.-a)/62.;boite(-1,a,RW(a)-4.,RW(a)+4.2,y+.9,y+2.5,1.7)
CHEM=58.;RC_=RW(CHEM)+3.6                                                # la cheminée : du quartier de l'est aux toits, en rebondissant ; à mi-hauteur, la loge
boite(-1,CHEM,RC_-1.3,RC_+1.3,YE,YA_+3.,2.6,k=.2);boite(-1,CHEM,RC_-3.4,RC_,YE,YE+2.3,1.4,k=.2);boite(-1,CHEM,RC_-3.6,RC_,YA_,YA_+2.8,1.8,k=.2)
LOGE=pol(CHEM,RC_-3.4,11.2);boite(-1,CHEM,RC_-5.4,RC_-1.,11.2,13.8,3.);boite(-1,CHEM,RW(CHEM)-4.,RC_-4.,12.1,13.4,1.6)
# les galeries des berges, derrière le grand rideau d'eau
def secteur(y0,y1,a0,a1,m0,m1):
    s=etage_(y0-1,y1+1);b=((a1-a0)/2-np.abs(ecart((a0+a1)/2)))*RAD*r2;D[:,s]=smin(D[:,s],-np.minimum(np.minimum(np.minimum(MN-m0,m1-MN),b[:,None,:]),np.minimum(Y[:,s]-y0,y1-Y[:,s])),.3)
secteur(-20.,-16.8,68.,148.,9.,11.6)
for a in(70.,108.,146.):boite(-1,a,RW(a)+5.,RW(a)+11.,-20.,-17.2,2.4)
# des piliers portent le surplomb ; de l'autre côté, des rochers sont restés en l'air
PILIERS=[(28.,1.8),(84.,2.3),(133.,1.9),(171.,2.4),(222.,2.),(293.,2.2),(336.,1.8)]
for a,q in PILIERS:
    c=au_mur(a,.6-7.,-20.);c=pol(a,RW(a)+.8);sl=(slice(None),etage_(-23,-8),slice(None));d=np.hypot(x2-c[0],z2-c[2])[:,None,:];D[sl]=smax(D[sl],np.minimum(q+.05*np.abs(Y[sl]+15)**1.4-d,-7.-Y[sl]),1.2)
SUSPENDUS=[]
for a,m,y,q in((70.,-3.6,20.6,2.1),(79.,-4.6,20.1,1.8),(88.,-4.2,19.6,2.),(97.,-3.8,19.,1.8),(104.,-3.2,18.6,1.5),(291.5,-3.,17.8,1.7),(297.5,-3.4,19.6,1.6),(212.,-7.,11.,2.4),(60.,-10.,9.,2.8),(300.,-12.,-7.,2.6),(150.,-11.,-9.,2.2)):
    c=au_mur(a,m,y-q*.5);SUSPENDUS.append((*c,q));roc(tuple(c),(q*1.15,q,q*1.15),.4,a*RAD,plat=y)
BLOCS=[];PAS_=[]
mur0=np.where(Y<30,-40.,mur0).astype('f4')                              # seul le plateau, tout en haut, peut être enlevé de la peau
# ------------------------------------------------------------------ les lampes : la roche à l'ombre est peinte autour d'elles. x, y, z, force, portée, et 1 s'il y a une vraie lampe
LAMPES=[(*pol(q['a'],q['r'],q['y']+2.1),1.35,4.8,0) for q in MAISONS]
LAMPES+=[(*pol(a,RW(a)+4.2,y),.9,5.,0) for a,y in((230.,16.2),(212.,11.),(200.,6.8),(104.,2.9),(120.,2.7),(137.,2.4),(152.,2.2),(318.,-.6),(304.,-5.),(290.,-9.6),(276.,-14.))]
LAMPES+=[(*pol(128.,RW(128.)+7.6,2.4),1.,5.,1),(*pol(CHEM,RC_,4.),.8,4.5,0),(*pol(CHEM,RC_,12.6),.9,4.5,0),(*pol(CHEM,RC_,20.),.8,4.5,0),(*pol(0.,38.,YA_+2.6),1.,6.,1)]
LAMPES+=[(*pol(a,RW(a)+4.6,-16.8),1.,7.,1 if k%2 else 0) for k,a in enumerate((20.,55.,92.,122.,160.,190.,228.,255.,345.))]+[(*pol(a,RW(a)+10.3,-17.6),.9,5.,0) for a in(76.,96.,120.,140.)]
LAMPES+=[(*pol(a,RY(a,YM)-1.,2.7),.8,5.,0) for a in(166.,188.,210.,236.,283.,312.)]+[(*pol(a,RY(a,YE)+.6,3.8),.8,5.,0) for a in(357.,14.,45.,80.)]
def humide(P):
    """les berges, les abords des cascades, et le bord des rues"""
    x,y,z=P[:,0],P[:,1],P[:,2];a=np.degrees(np.arctan2(-z,x))%360;r_=np.hypot(x,z);d=np.minimum(np.abs(((a-124.+180)%360)-180),np.abs(((a-300.+180)%360)-180))
    m=r_-RW(a)-evase(y);bord_=np.exp(-((m+3.6)/1.9)**2)*(y>-8)*(y<24)                                      # le bord des rues, côté vide, est planté
    return np.clip(.34+.60*bord_+.55*np.exp(-np.maximum(y+18,0)/5.)*np.exp(-np.maximum(r_-22,0)/9.)+.5*np.exp(-(d/11.)**2)+.25*lis(28,22,y)*(y>8),0,1)
PLATRE=[(pol(q['a'],q['r'],(q['y']-q['base']+q['haut'])/2),q['a'],np.array([q['p']/2+.25,(q['haut']-q['y']+q['base'])/2+(1.6 if q['dome'] else .25),q['l']/2+.25])) for q in MAISONS]
def frais(P):
    """la terre claire des maisons, lisse et sans strates"""
    f=np.zeros(len(P))
    for c,a,h in PLATRE:
        d=P-c;ca,sa=math.cos(a*RAD),-math.sin(a*RAD);u=np.abs(d[:,0]*ca+d[:,2]*sa);t=np.abs(-d[:,0]*math.sin(a*RAD)-d[:,2]*math.cos(a*RAD));f=np.maximum(f,((u<h[0])&(t<h[2])&(np.abs(d[:,1])<h[1]))*1.)
    return f
CIEL=53.;TRIANGLES=78000;VERT_HAUT=0.
VERT_OMBRE=.62
VERT_MAX=lambda P:np.where((JOUR>.5)&(N[:,1]>.6),.60,1.)
LUEUR_MIN=lambda P:.12+sum(f*np.exp(-(np.linalg.norm(P-np.array([x,y,z]),axis=1)/r)**2) for x,y,z,f,r,v in LAMPES)
exec(open('outils/canyon_peau.py').read())
# ------------------------------------------------------------------ ce qui pousse
def pave_(P):
    """les rues, l'intérieur des maisons et les passages : rien n'y pousse"""
    a=np.degrees(np.arctan2(-P[:,2],P[:,0]))%360;m=np.hypot(P[:,0],P[:,2])-RW(a)-evase(P[:,1]);y=P[:,1];dans=np.zeros(len(P),bool)
    for c,b,h in PLATRE:
        d=P-c;ca,sa=math.cos(b*RAD),-math.sin(b*RAD);dans|=(np.abs(d[:,0]*ca+d[:,2]*sa)<h[0]-.5)&(np.abs(-d[:,0]*math.sin(b*RAD)-d[:,2]*math.cos(b*RAD))<h[2]-.5)&(d[:,1]<h[1]-.8)
    return dans|((y>-8)&(y<27)&(m>-2.2))|((y<-8)&(m>1.5)&(m<5.5)&(R.random(len(P))<.7))
PAVE=pave_;M_JONC=lambda P:np.hypot(P[:,0],P[:,2])>9;M_ARBRE=lambda P:(P[:,1]>-6)&~((P[:,0]>20)&(np.abs(P[:,2])<5)&(P[:,1]>15));M_PEND=lambda P:~((P[:,0]>29)&(np.abs(P[:,2])<4)&(P[:,1]>18))      # rien devant les yeux à l'arrivée
M_SOUCHE=lambda P:P[:,1]<-15;M_NID=lambda P:P[:,1]>24;DENSITE=.62;LIANES=.62;CASE=(23.,21.)
exec(open('outils/canyon_flore.py').read())
PORTEE.update(herbe=26,fleur=26,caillou=30,coussin=34,fougere=34,jonc=34,pendante=40,liane=62,buisson=52,souche=44,nid=30,arbuste=90)      # le gouffre se voit d'un bout à l'autre : les petites plantes s'arrêtent plus tôt
VOLEE=[]
fc=Fige();fg=Fige();PERLES=[];r=np.random.default_rng(5)
def perles(p,nb,etale,taille=(.05,.14)):
    for _ in range(nb):PERLES.append((np.array(p,float)+r.normal(size=3)*etale,r.uniform(*taille)))
def filet(ou,a,r_,y0,y1,e,k,ref=None):
    """un filet d'eau figée qui tombe droit, à l'angle a et à la distance r_, de y0 à y1"""
    n=max(4,int((y0-y1)/1.9));yy=np.linspace(y0,y1,n);rq=r_+.16*np.sin(yy*.45+k)+(1.5*lis(-15.,-20.6,yy) if r_<8 else 0)
    P=np.stack([rq*math.cos(a*RAD),yy,-rq*math.sin(a*RAD)],1);bout=np.clip((yy-y1)/1.2+.25,.25,1)*np.clip((y0-yy)/1.2+.3,.3,1);ra=e*(1+.22*np.sin(yy*.8+k*2))*bout;ou.tube(P,ra,ra*.55,7,k*.37,1.,(math.cos(a*RAD),0,-math.sin(a*RAD)))
# la grande cascade : un cylindre de filets, creux. Devant chaque ouverture, l'eau s'est arrêtée plus haut et reprend plus bas
NF_=15
for j in range(NF_):
    a=j*360./NF_+r.uniform(-3,3);coup=[(y-.5,y+4.) for b,y in OUV if abs(((a-b+180)%360)-180)<19]
    morceaux=[(38.6,-20.8)]
    for y0,y1 in sorted(coup):morceaux=[m for hb in morceaux for m in((hb[0],min(hb[0],max(y1,hb[1]))),(max(hb[1],min(y0,hb[0])),hb[1])) if m[0]-m[1]>.8]
    for y0,y1 in morceaux:filet(fc,a,5.35,y0,y1,.98,j);perles(pol(a,5.6,y1+.2),4,(.4,.6,.4)) if y1>-20 else None
for y in range(-18,36,5):perles((0.,y,0.),7,(4.6,1.6,4.6),(.05,.16))
# deux cascades contre la paroi : celle du nord cache la galerie, celle du sud descend jusqu'aux berges
for a0,a1,y0,y1 in((109.,140.,15.8,-10.),(296.,303.5,15.5,-20.2)):
    for j,a in enumerate(np.arange(a0,a1,2.05)):
        if r.random()<.12:continue
        filet(fc,a,RW(a)-(3.4 if a<200 else 6.4)+r.uniform(-.2,.2),y0+r.uniform(-1,1),y1+r.uniform(0,3. if a<200 else .1),.62,j)
# le grand rideau : l'eau perle au bord du surplomb et pend jusqu'aux berges, avec des passages
PASSAGES=(0.,48.,105.,150.,195.,240.,264.,318.)
for j,a in enumerate(np.arange(0.,360.,2.15)):
    if min(abs(((a-b+180)%360)-180) for b in PASSAGES)<5. or r.random()<.16 or any(abs(((a-b+180)%360)-180)<5 for b,_ in PILIERS):continue
    filet(fc,a,RW(a)+1.1+r.uniform(-.5,.5),-9.6,-20.1 if r.random()<.72 else r.uniform(-17,-12.5),r.uniform(.3,.55),j)
for ou,n_ in((fc,'fige_chute'),):
    FV=np.array(ou.v);FN=np.array(ou.n);jf=soleil(FV,np.tile(SOLEIL,(len(FV),1)));range_(n_,FV,FN,np.stack([jf,jf*0+1,jf*0+1,jf*0+1],1),np.array(ou.u),sens(FV,FN,ou.f))
o=np.array([(0,1,0),(1,0,0),(0,0,1),(-1,0,0),(0,0,-1),(0,-1,0)],float);range_('perle',o,o,np.ones((6,4)),np.zeros((6,2)),np.array([(0,1,2),(0,2,3),(0,3,4),(0,4,1),(5,2,1),(5,3,2),(5,4,3),(5,1,4)]))
pp=np.array([p for p,_ in PERLES]);ps=np.array([s for _,s in PERLES]);ok=dens(pp)<-.1;pp=pp[ok];ps=ps[ok];jp=soleil(pp,np.tile(SOLEIL,(len(pp),1)))
semis('perles','perle',np.concatenate([np.tile([1.,0,0],(len(pp),1))*ps[:,None],np.tile([0,1.25,0],(len(pp),1))*ps[:,None],np.tile([0,0,1.],(len(pp),1))*ps[:,None],pp,jp[:,None],jp[:,None]*0+1,jp[:,None]*0,jp[:,None]*0],1))
# ------------------------------------------------------------------ les toiles des Oumé : une couleur par étage. Indigo en haut, prune dans la cité, jade en bas
TEINTE_={'haut':[(.34,.42,.92),(.50,.62,1.),(1.,.97,.88)],'cite':[(.62,.32,.72),(.80,.52,.86),(1.,.95,.86)],'bas':[(.30,.80,.62),(.55,.95,.80),(.9,1.,.95)]}
def etage(y):return 'haut' if y>11 else 'cite' if y>-9 else 'bas'
m=FL.M()
def drap(p,d,larg,haut,c,ph):
    """un drap pendu par le haut, dans la direction d"""
    o=len(m.v);d=np.array(d,float);n_=np.array([-d[2],0,d[0]]);nx,ny_=3,4
    for j in range(ny_+1):
        for i in range(nx+1):
            t=j/ny_;u=i/nx-.5;q=np.array(p,float)+d*larg*u+n_*(.12*math.sin(u*5+ph+t*3)*t);q[1]-=haut*t*(1+.05*math.sin(u*7+ph));m.pt(q,np.array(c)*(1.05 if (i+int(ph*3))%2 else .92)*(1-.14*t),0.,.8*t**1.4)
    for j in range(ny_):
        for i in range(nx):q=o+j*(nx+1)+i;m.f+=[(q,q+nx+1,q+1),(q+1,q+nx+1,q+nx+2)]
CORDES=[]
def guirlande(p0,p1,fl,nb,taille=.8,vide_=.25):
    """une corde tendue au-dessus du vide, avec ses fanions"""
    p0,p1=np.array(p0,float),np.array(p1,float);CORDES.append((p0,p1,fl));d=(p1-p0)*(1,0,1);d/=np.linalg.norm(d)
    for i in range(nb):
        t=(i+.7)/(nb+.4);q=p0*(1-t)+p1*t;q[1]-=fl*4*t*(1-t)+.03
        if r.random()>vide_:drap(q,d,taille*r.uniform(.8,1.1),taille*r.uniform(1.1,1.7),TEINTE_[etage(q[1])][int(r.integers(3))],i*1.3)
def mur_(a,y,m_=-.2):return au_mur(a,m_,y)
for a,b,y,yb,n_ in((20.,317.,27.5,26.5,14),(345.,300.,27.,24.5,9),(120.,196.,26.,25.,13),(166.,238.,25.5,22.5,12),(240.,283.,22.5,22.5,9),(8.,72.,8.5,9.5,12),(338.,262.,9.5,9.,14),(203.,160.,8.6,8.6,8),(250.,300.,11.5,11.,9),(218.,276.,8.8,12.,10),(20.,92.,-13.,-13.,10),(150.,222.,-13.,-13.,10)):guirlande(mur_(a,y),mur_(b,yb),r.uniform(1.2,2.4),n_)
for a,y in((317.,25.),(45.,5.),(231.,8.5),(193.,22.5)):guirlande(pol(a,6.2,y+1.2),mur_(a,y+2.4),1.4,9,.7)      # au-dessus de chaque pont, de la cascade à la paroi
# les grands draps devant les maisons, et les séchoirs du sud
for q in MAISONS:
    if q['nom']=='Noyee':continue
    for s in(-1,1):
        if r.random()<.62:
            c=pol(q['a'],q['r']-q['p']/2-.10,q['haut']-.55);T=np.array([-math.sin(q['a']*RAD),0,-math.cos(q['a']*RAD)]);drap(c+T*s*(q['l']/2-1.15),T,1.15,r.uniform(1.8,3.),TEINTE_[etage(q['y'])][int(r.integers(2))],r.uniform(0,6))
SECHOIRS=[(a,m_) for a in np.arange(243.,265.,4.4) for m_ in(-2.3,.2)]
for k,(a,m_) in enumerate(SECHOIRS):
    c=au_mur(a,m_,YC1+3.05);T=np.array([-math.sin(a*RAD),0,-math.cos(a*RAD)])
    for t_ in(-.75,.75):
        if r.random()<.62:drap(c+T*t_,T,1.2,r.uniform(1.6,2.5),TEINTE_['haut'][int(r.integers(3))],k*1.7+t_)
range_('sechoirs',*m.fin())
print('semis',{n:sum(c for p,c in SEMES.values() if p==n) for n in PORTEE},'triangles de plantes',sum(TRI[p]*c for p,c in SEMES.values()),'perles',len(pp),'eau figée',len(fc.f),'maisons',len(MAISONS),'cordes',len(CORDES))
json.dump({'maillages':MA,'semis':SE},open('/tmp/cite.json','w'));open('/tmp/cite.bin','wb').write(BIN)
print('rangé',len(MA),'maillages',len(SE),'semis',round(time.time()-t0,1))
if not os.environ.get('SANS_SCENE'):exec(open('outils/cite_scene.py').read())
