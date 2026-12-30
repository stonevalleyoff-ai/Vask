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
PAS=.5;LO=np.array([-70.,-52.,-46.]);HI=np.array([70.,58.,46.])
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
    c=pol(a,r_);e=np.hypot(x2-c[0],z2-c[2])/q;p=(2.4 if q>8 else 1.7);sol=np.where(e<1.12,np.minimum(sol,-20.-p*lis(1.08,.55,e)),sol)
sol=np.where(r2<5.9,-20.3,sol)                                          # sous la cascade, une margelle : au milieu, le puits du sanctuaire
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
def trace_(P,pas=1.):
    """une ligne souple qui passe par les points P, un point tous les « pas » mètres"""
    P=np.array(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for i in range(1,len(Q)-2):
        n=max(1,int(np.linalg.norm(Q[i+1]-Q[i])/pas))
        for t in np.arange(n)/n:o.append(.5*(2*Q[i]+(Q[i+1]-Q[i-1])*t+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*t**2+(3*Q[i]-Q[i-1]-3*Q[i+1]+Q[i+2])*t**3))
    return np.array(o+[P[-1]])
def couloir(P,larg,haut,dessous=0.):
    """creuse un passage le long de P (le milieu de son sol). dessous : l'épaisseur de roche remise sous le sol, s'il passe dans le vide"""
    P=trace_(P)
    for bati in((True,False) if dessous else (False,)):
        for a,b in zip(P[:-1],P[1:]):
            c=(a+b)/2;h=np.abs(b-a)/2+larg/2+1.4;sl=coin((c[0],c[1]+(-dessous/2 if bati else haut/2),c[2]),(h[0],abs(b[1]-a[1])/2+(dessous if bati else haut)/2+.6,h[2]),.6);dx,dz=b[0]-a[0],b[2]-a[2]
            t=np.clip(((X[sl]-a[0])*dx+(Z[sl]-a[2])*dz)/(dx*dx+dz*dz+1e-9),0,1);d=np.hypot(X[sl]-a[0]-dx*t,Z[sl]-a[2]-dz*t);yf=a[1]+(b[1]-a[1])*t
            if bati:D[sl]=np.maximum(D[sl],np.minimum(np.minimum(larg/2+.9-d,yf-Y[sl]),Y[sl]-yf+dessous))
            else:D[sl]=np.minimum(D[sl],-np.minimum(np.minimum(larg/2-d,Y[sl]-yf),yf+haut-Y[sl]))
COULEES=[]
def coulee(P,larg,ruptures=()):
    """un torrent figé posé au fond d'un passage : un creux en U, où l'on glisse. ruptures : (de, à) en mètres, là où il manque un morceau"""
    COULEES.append((trace_(P,1.1),larg,ruptures))
def morceaux_(P,ruptures):
    """les bouts d'une coulée, entre ses ruptures : pour chacun, ses points et la hauteur du tremplin"""
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];d=0.;o=[]
    for a,b in list(ruptures)+[(L[-1]+1,0)]:
        i=(L>=d)&(L<=a);q=P[i].copy()
        if b:q[:,1]+=.55*lis(a-3.,a,L[i])
        o.append(q);d=b
    return o
def cuve(x,z,rx,rz,y,prof):
    """un bassin en ovale, dans un sol à la hauteur y"""
    sl=coin((x,y,z),(rx,prof,rz),1.);e=np.hypot((X[sl]-x)/rx,(Z[sl]-z)/rz);D[sl]=np.minimum(D[sl],-np.minimum(np.minimum((1.06-e)*min(rx,rz),Y[sl]-(y-prof*lis(1.05,.62,e))),y+1.-Y[sl]))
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
# ------------------------------------------------------------------ les jardins suspendus : une grande brèche dans la paroi ouest, en gradins, plein soleil
JA0,JA1,JFOND,RJ,HJ=157.,205.,63.,(38.,43.6,49.2,54.8),2.2
def sol_jardin(r_):return 18.5+sum(HJ*lis(q-.35,q+.35,np.asarray(r_,float)) for q in RJ)
def jardins():
    global D
    b=bruit2(x2,z2,9,23)-.5;rj=r2+b*2.2;s=etage_(17.5,58);v=np.minimum(np.minimum(((JA1-JA0)/2-np.abs(ecart((JA0+JA1)/2)))*RAD*r2+b*4,JFOND-rj),r2-RW2+1.5)[:,None,:]
    D[:,s]=smin(D[:,s],-np.minimum(v+.10*(Y[:,s]-20),Y[:,s]-sol_jardin(rj)[:,None,:]),.5)
jardins()
# ------------------------------------------------------------------ les bassins : une grotte en escalier sous le quartier de l'est, ouverte sur les berges
CUVES=[(45.8,4.5,3.,6.5,-17.,1.5),(53.2,-3.5,2.9,6.5,-14.,1.5),(61.2,3.,3.4,8.,-11.,4.6)]
def grotte():
    global D
    b=bruit2(x2,z2,8,25)-.5;rb=r2+b*1.2;s=etage_(-21.5,-2);h=-20+3*lis(41.6,42.5,rb)+3*lis(49.1,50.,rb)+3*lis(56.6,57.5,rb)
    v=np.minimum(np.minimum((28-np.abs(ecart(0.)))*RAD*r2+b*5,65.6-rb),r2-RW2-3.)[:,None,:];c=(-3.6-1.3*((r2-50)/14)**2-b*2.6)[:,None,:]
    D[:,s]=smin(D[:,s],-np.minimum(np.minimum(v,Y[:,s]-h[:,None,:]),c-Y[:,s]),.5)
grotte()
for q in CUVES:cuve(*q)
# ------------------------------------------------------------------ le sanctuaire : sous le bassin, une salle ronde où pend le bout de la grande cascade
YS,YI,YP=-36.,-44.6,-45.5                                                 # l'anneau, l'île du terminal, l'eau
def sanctuaire():
    global D
    s=etage_(-50,-25);v=np.minimum(np.minimum((22.-r2+(bruit2(x2,z2,7,31)-.5)*1.6)[:,None,:],(-26.8-6.*(r2/22.)**2)[:,None,:]-Y[:,s]),Y[:,s]+48.);D[:,s]=smin(D[:,s],-v,.6)
    for a0,a1,y,r0 in((22.,76.,YS,16.5),(320.,351.,YS-.6,16.5),(250.,289.,YS-1.2,16.)):   # ce qui reste de l'anneau : trois morceaux, et deux trous
        b=((a1-a0)/2-np.abs(ecart((a0+a1)/2)))*RAD*r2;D[:,s]=np.maximum(D[:,s],np.minimum(np.minimum(b[:,None,:],y-Y[:,s]),np.minimum((r2-r0)[:,None,:],Y[:,s]-y+1.2+.9*(r2-r0)[:,None,:])))
    for a,q,y,e in((0.,0.,YI,5.6),(0.,0.,YP-.35,12.5),(240.,14.3,YS-2.4,1.5),(221.,12.,YS-3.8,1.4),(199.,10.,YS-5.3,1.4),(170.,8.7,YS-7.,1.3)):
        c=pol(a,q);d=np.hypot(x2-c[0],z2-c[2])[:,None,:];D[:,s]=np.maximum(D[:,s],np.minimum(e+.04*np.maximum(y-Y[:,s],0)-d,y-Y[:,s]))
    s=etage_(-30,-19);D[:,s]=np.minimum(D[:,s],-np.minimum((4.4-r2)[:,None,:],np.minimum(Y[:,s]+29,-18.5-Y[:,s])))        # le puits, au milieu de la cascade
sanctuaire()
# des stalactites, dans la grotte et sous la voûte du sanctuaire ; quelques-unes ont rejoint le sol
_r=np.random.default_rng(17);POINTES=[(q,b*24*(-1)**i,None) for i,(q,b) in enumerate(zip(_r.uniform(42,63.5,34),_r.random(34)))]+[(q,a,1) for q,a in zip(_r.uniform(8,20.5,20),np.arange(20)*18.+5)]
def pointe(q,a,bas_):
    c=pol(a,q);col=D[tuple(int((v-l)/PAS) for v,l in zip((c[0],0,c[2]),LO))[0],:,int((c[2]-LO[2])/PAS)];y=LO[1]+PAS*np.arange(len(col));zone=(y>-44)&(y<-24) if bas_ else (y>-19)&(y<0);k=np.flatnonzero(zone&(col<0))
    if not len(k):return
    ht,fd=y[k[-1]],y[k[0]];L=_r.uniform(1.6,min(7.,max(2.,(ht-fd)*.75)));w=_r.uniform(.5,1.05)
    if not bas_ and _r.random()<.2:L=ht-fd+1.;w*=1.1
    sl=coin((c[0],ht-L/2,c[2]),(w+.4,L/2+1.,w+.4),.5);d=np.hypot(X[sl]-c[0],Z[sl]-c[2]);t=np.clip((ht+.6-Y[sl])/(L+.6),0,1.2);e=w*(1-t)**.8 if L<ht-fd else w*(.55+.9*np.abs(t-.5))
    D[sl]=np.maximum(D[sl],np.where(t<=1,e-d,-3.))
for q in POINTES:pointe(*q)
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
for n,a,pt,d in(('Jard1',168.,'gd',False),('Jard2',181.,'gdo',True),('Jard3',194.,'gd',False)):maison(n,a,60.-RY(a,18.5+4*HJ),18.5+4*HJ,4.8,6.4,3.1,pt,dome=d)
vider_maisons()
# ------------------------------------------------------------------ ce qui passe dans la roche : courts passages, et toujours une ouverture sur le vide
boite(-1,0.,RY(0,YA_)-1.,45.,YA_,YA_+3.4,3.2)                             # l'arrivée
def ronde(a0,a1,y0,y1,m,n=9):return [pol(a,RW(a)+m,y0+(y1-y0)*i/(n-1)) for i,a in enumerate(np.linspace(a0,a1,n))]
TISS=ronde(250.,199.5,YC1,YN+.1,3.9);couloir(TISS,2.9,3.2,2.5);coulee(TISS[:-1]+[TISS[-1]+(0,.05,0)],2.5)      # le toboggan des tisserands : des séchoirs à la rue haute
boite(-1,250.,RY(250.,YC1)-.5,RW(250.)+5.2,YC1,YC1+3.2,2.6);boite(-1,199.5,RW(199.)+1.,RW(199.)+4.6,YN,YN+2.9,2.2)
for a in(236.,224.,212.):y=YC1+(YN-YC1)*(250.-a)/50.5;boite(-1,a,RW(a)-4.,RW(a)+3.4,y+.9,y+2.5,1.7)
rampe(96.,YE,157.,YM,3.,5.6,3.)                                           # la galerie du rideau : elle passe derrière la cascade du nord
boite(-1,97.,RW(97.)+1.,RW(97.)+5.,YE,YE+2.9,2.2);boite(-1,155.5,RW(155.)+1.,RW(155.)+5.,YM,YM+2.9,2.2)
FEN=(108.,116.,124.,132.,141.)
for a in FEN:y=YE+(YM-YE)*(a-96.)/61.;boite(-1,a,RW(a)-4.,RW(a)+3.6,y,y+2.6,2.)
def fosse(y0,y1,a0,a1,m0,m1):
    s=etage_(y0-1,y1+1);b=((a1-a0)/2-np.abs(ecart((a0+a1)/2)))*RAD*r2;D[:,s]=np.minimum(D[:,s],-np.minimum(np.minimum(np.minimum(MN-m0,m1-MN),b[:,None,:]),np.minimum(Y[:,s]-y0,y1-Y[:,s])))
fosse(-2.4,1.6,103.,110.,2.9,5.7);fosse(-3.1,1.4,118.5,132.5,2.9,5.7)          # le sol est tombé, deux fois : on saute, puis on court sur le mur
boite(-1,128.,RW(128.)+5.,RW(128.)+10.5,-3.1,-.2,4.6);RESERVE_T=pol(128.,RW(128.)+8.4,-3.05)     # la réserve des tisserands : au fond du deuxième trou
COUL_=ronde(326.,238.,YM,-19.85,4.9,12);couloir(COUL_,3.,3.3,9.);coulee(COUL_,2.6,((35.,39.5),))      # la grande coulée : de la rue basse aux berges
boite(-1,325.,RW(325.)+1.,RW(325.)+5.8,YM,YM+2.9,2.2)
for a in(316.,305.):y=YM-19.85*(326.-a)/88.;boite(-1,a,RW(a)-4.,RW(a)+4.2,y+.9,y+2.5,1.7)
CHEM=58.;RC_=RW(CHEM)+3.6                                                # la cheminée : du quartier de l'est aux toits, en rebondissant ; à mi-hauteur, la loge
boite(-1,CHEM,RC_-1.3,RC_+1.3,YE,YA_+3.,2.6,k=.2);boite(-1,CHEM,RC_-3.4,RC_,YE,YE+2.3,1.4,k=.2);boite(-1,CHEM,RC_-3.6,RC_,YA_,YA_+2.8,1.8,k=.2)
LOGE=pol(CHEM,RC_-3.4,11.2);boite(-1,CHEM,RC_-5.4,RC_-1.,11.2,13.8,3.);boite(-1,CHEM,RW(CHEM)-4.,RC_-4.,12.1,13.4,1.6)
# la fente : l'arrivée du Défilé, une fissure ouverte sur le ciel
def fente():
    s=etage_(17,58);y=Y[:,s];l=(2.35+(bruit2(x2,z2,6,41)-.5)*.5-np.abs(z2))[:,None,:]-.02*np.maximum(y-24,0);D[:,s]=np.minimum(D[:,s],-np.minimum(np.minimum(l,y-YA_),(np.minimum(x2-RY(0.,YA_)-.5,68.-x2))[:,None,:]))
    sl=coin((47.5,19.5,0.),(6.,3.,2.3),.6);D[sl]=np.minimum(D[sl],-np.minimum(np.minimum(5.2-np.abs(X[sl]-47.5),2.35-np.abs(Z[sl])),np.minimum(Y[sl]-17.6,YA_+1-Y[sl])))
fente()
# le déversoir : du quartier de l'est au haut des bassins
_p=pol(36.,RW(36.)+8.5,YE);couloir([pol(36.,RW(36.)-.8,YE),_p],3.4,3.6);couloir([_p,(37.5,YE,-24.3),(52.,YE,-24.5)],3.6,4.8);couloir([(39.8,-1.7,-24.4),(47.2,-1.7,-24.5)],3.5,3.6)
DEV_=[(51.6,YE,-24.5),(56.,-1.4,-22.6),(60.,-5.8,-18.),(61.,-9.6,-12.6),(59.2,-10.9,-8.6)];couloir(DEV_,3.,3.2,2.5);coulee(DEV_,2.6)
BASS_=[(60.8,-10.95,14.),(55.,-12.5,17.),(48.,-15.2,17.6),(41.,-18.,15.2),(34.5,-19.9,11.)];couloir(BASS_,3.,3.2,3.);coulee(BASS_,2.6)        # le long des bassins, jusqu'aux berges
REMISE=pol(329.,61.5,-10.9);couloir([pol(340.,61.5,-11.),REMISE,pol(326.,60.,-10.9)],2.4,2.4)       # la remise des plongeurs
# la vis : des berges au sanctuaire, en tournant dans la roche. À l'entrée, la porte qui bat
boite(-1,212.,RW(212.)+5.5,RW(212.)+12.,-20.,-16.1,3.8)
VIS=[pol(212.,RW(212.)+10.8,-20.),pol(207.,RW(207.)+11.2,-20.5)]+[pol(a,min(41.5,RW(a)+10.5),-21.-7.2*(200-a)/50.) for a in(200.,188.,175.,162.,150.)]+[pol(a,q,y) for a,q,y in((135.,34.5,-30.3),(119.,30.,-32.3),(103.,26.5,-34.),(87.,22.8,-35.4),(74.,19.6,-35.9))]
couloir(VIS,3.2,3.4,1.5);coulee(VIS[1:],2.8)
boite(-1,268.,RW(268.)*0+20.5,28.5,YS-1.2,YS+1.6,4.4);NICHE=pol(268.,25.8,YS-1.15)      # la niche, derrière l'anneau
# la grande rigole : l'eau des jardins descendait jusqu'aux séchoirs
RIG_=[pol(191.5,46.8,22.95),pol(197.5,45.6,22.5),pol(202.5,40.6,21.5),pol(206.8,35.2,20.4)]+[pol(a,RY(a,YC1+2)-2.1,y) for a,y in((212.,19.4),(219.,18.2),(226.,17.1),(233.5,16.15))]
couloir(RIG_[:4],3.2,3.4,1.5);couloir(RIG_[2:6],3.2,3.4);coulee(RIG_,2.4,((21.5,25.),))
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
for a,m,y,q in((70.,-3.6,20.6,2.5),(88.,-3.6,19.6,2.4),(105.,-3.1,18.6,2.),(291.5,-3.,17.8,1.7),(297.5,-3.4,19.6,1.6),(212.,-7.,11.,2.4),(60.,-10.,9.,2.8),(300.,-12.,-7.,2.6),(150.,-11.,-9.,2.2)):
    c=au_mur(a,m,y-q*.5);SUSPENDUS.append((*c,q));roc(tuple(c),(q*1.15,q,q*1.15),.4,a*RAD,plat=y)
BLOCS=[];PAS_=[]
mur0=np.where(Y<30,-40.,mur0).astype('f4')                              # seul le plateau, tout en haut, peut être enlevé de la peau
# ------------------------------------------------------------------ les lampes : la roche à l'ombre est peinte autour d'elles. x, y, z, force, portée, et 1 s'il y a une vraie lampe
LAMPES=[(*pol(q['a'],q['r'],q['y']+2.1),1.35,4.8,0) for q in MAISONS]
LAMPES+=[(*pol(a,RW(a)+4.2,y),.9,5.,0) for a,y in((230.,16.2),(212.,11.),(200.,6.8),(104.,2.9),(120.,2.7),(137.,2.4),(152.,2.2),(318.,-.6),(304.,-5.),(290.,-9.6),(276.,-14.))]
LAMPES+=[(*pol(128.,RW(128.)+7.6,2.4),1.,5.,1),(*pol(CHEM,RC_,4.),.8,4.5,0),(*pol(CHEM,RC_,12.6),.9,4.5,0),(*pol(CHEM,RC_,20.),.8,4.5,0),(*pol(0.,38.,YA_+2.6),1.,6.,1)]
LAMPES+=[(*pol(a,RW(a)+4.6,-16.8),1.,7.,1 if k%2 else 0) for k,a in enumerate((20.,55.,92.,122.,160.,190.,228.,255.,345.))]+[(*pol(a,RW(a)+10.3,-17.6),.9,5.,0) for a in(76.,96.,120.,140.)]
LAMPES+=[(*pol(a,RY(a,YM)-1.,2.7),.8,5.,0) for a in(166.,188.,210.,236.,283.,312.)]+[(*pol(a,RY(a,YE)+.6,3.8),.8,5.,0) for a in(357.,14.,45.,80.)]
LAMPES+=[(*pol(a,19.6,YS+3.2),1.1,7.,k%2) for k,a in enumerate((60.,34.,336.,304.5,270.,6.5))]+[(*pol(a,q,YI+2.4),1.1,6.,k==0) for k,(a,q) in enumerate(((315.,4.6),(135.,4.6)))]+[(*NICHE+np.array([0,1.9,0]),1.2,5.,1)]
LAMPES+=[(*(VIS[i]+(0,2.3,0)),1.,5.5,0) for i in range(0,len(VIS)-1)]+[(*(np.array(DEV_[i])+(0,2.3,0)),.9,5.,0) for i in(1,2,3)]+[(*(_p+(0,2.7,0)),1.,5.5,0),(44.,YE+3.2,-23.2,1.,6.5,1)]
LAMPES+=[(62.6,-6.,3.,1.6,11.,1),(54.,-8.4,-14.,1.4,9.,0),(47.,-11.,12.,1.4,9.5,0),(44.,-12.,-6.,1.4,9.5,1),(55.,-8.6,9.,1.3,9.,0),(38.,-14.,2.,1.2,9.,0),(*REMISE+np.array([0,1.8,0]),1.1,4.5,1)]+[(x,YA_+3.,1.3,1.3,7.5,x==55.) for x in(63.,55.,47.5,40.)]
LAMPES+=[(*(COUL_[i]+(0,2.4,0)),1.1,5.5,0) for i in range(1,len(COUL_)-1)]+[(*(TISS[i]+(0,2.4,0)),1.1,5.5,0) for i in range(1,len(TISS)-1,2)]
def humide(P):
    """les berges, les abords des cascades, et le bord des rues"""
    x,y,z=P[:,0],P[:,1],P[:,2];a=np.degrees(np.arctan2(-z,x))%360;r_=np.hypot(x,z);d=np.minimum(np.abs(((a-124.+180)%360)-180),np.abs(((a-300.+180)%360)-180))
    grotte_=((x>36)&(y<-3)&(y>-21)).astype(float);fente_=((x>36)&(np.abs(z)<5)&(y>20)).astype(float)
    m=r_-RW(a)-evase(y);bord_=np.exp(-((m+3.6)/1.9)**2)*(y>-8)*(y<24)                                      # le bord des rues, côté vide, est planté
    return np.clip(.34+.60*bord_+.42*grotte_+.45*fente_+.55*np.exp(-np.maximum(y+18,0)/5.)*np.exp(-np.maximum(r_-22,0)/9.)+.5*np.exp(-(d/11.)**2)+.25*lis(28,22,y)*(y>8),0,1)
PLATRE=[(pol(q['a'],q['r'],(q['y']-q['base']+q['haut'])/2),q['a'],np.array([q['p']/2+.25,(q['haut']-q['y']+q['base'])/2+(1.6 if q['dome'] else .25),q['l']/2+.25])) for q in MAISONS]
def frais(P):
    """la terre claire des maisons, lisse et sans strates"""
    f=np.zeros(len(P))
    for c,a,h in PLATRE:
        d=P-c;ca,sa=math.cos(a*RAD),-math.sin(a*RAD);u=np.abs(d[:,0]*ca+d[:,2]*sa);t=np.abs(-d[:,0]*math.sin(a*RAD)-d[:,2]*math.cos(a*RAD));f=np.maximum(f,((u<h[0])&(t<h[2])&(np.abs(d[:,1])<h[1]))*1.)
    return f
CIEL=53.;TRIANGLES=100000;VERT_HAUT=0.
def MORCEAUX(P):
    """la roche en morceaux : le sanctuaire, les jardins, les bassins, et le gouffre en quatre quartiers"""
    a=np.degrees(np.arctan2(-P[:,2],P[:,0]))%360;r_=np.hypot(P[:,0],P[:,2]);q=(a//90).astype(int);return np.where(P[:,1]<-22.6,7,np.where((r_>36.5)&(P[:,1]>14)&(q!=0)&(q!=3),4,np.where((P[:,0]>30)&(np.abs(P[:,2])<30)&(P[:,1]<-3.)&(r_>38),5,np.where((P[:,0]>35)&(np.abs(P[:,2])<6)&(P[:,1]>14),6,q))))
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
    jard=(P[:,0]<0)&(m>5.)&(y>17.5)
    return dans|(jard&(R.random(len(P))<.72))|(y<-21.)|((y>-8)&(y<27)&(m>-2.2)&~jard)|((y<-8)&(m>1.5)&(m<5.5)&(R.random(len(P))<.7))
PAVE=pave_;M_JONC=lambda P:np.hypot(P[:,0],P[:,2])>9;M_ARBRE=lambda P:(P[:,1]>-6)&~((P[:,0]>20)&(np.abs(P[:,2])<5)&(P[:,1]>15))&(P[:,0]<40);M_PEND=lambda P:~((P[:,0]>29)&(np.abs(P[:,2])<4)&(P[:,1]>18))      # rien devant les yeux à l'arrivée
M_SOUCHE=lambda P:P[:,1]<-15;M_NID=lambda P:P[:,1]>24;DENSITE=.70;LIANES=.80;CASE=(23.,21.)
exec(open('outils/canyon_flore.py').read())
PORTEE.update(herbe=26,fleur=26,caillou=30,coussin=34,fougere=34,jonc=34,pendante=40,liane=62,buisson=52,souche=44,nid=30,arbuste=90)      # le gouffre se voit d'un bout à l'autre : les petites plantes s'arrêtent plus tôt
# les cultures des jardins : des rangs en arc, que personne n'entretient plus. Il en manque des bouts entiers
rc=np.random.default_rng(8);RANGS={}
for k,(q0,q1) in enumerate(zip(RJ,RJ[1:]+(57.4,))):
    for d,plante in((1.3,'coussin'),(2.3,'herbe' if k%2 else 'fougere'),(3.3,'coussin'),(4.2,'herbe')):
        a=JA0+3.
        while q0+d<q1-.5 and a<JA1-3:
            L=rc.uniform(5,13)
            if rc.random()<.72:
                for b in np.arange(a,min(a+L,JA1-3),rc.uniform(1.,1.4)*57.3/(q0+d)):
                    if abs(b-181.)<1.7 or (k==1 and b>187) or (k==0 and b>195):continue
                    p=pol(b,q0+d+rc.normal()*.1);h=next((h for h in np.arange(29.5,17.,-.1) if dens(p[None]+(0,h,0))[0]>0),None)
                    if h is not None:RANGS.setdefault((plante,int(b>181)),[]).append((p[0],h,p[2]))
            a+=L+rc.uniform(1,4)
def pose_(plante,a,q,c,y0=30.,y1=17.):
    p=pol(a,q);h=next((h for h in np.arange(y0,y1,-.1) if dens(p[None]+(0,h,0))[0]>0),None)
    if h is not None:RANGS.setdefault((plante,c),[]).append((p[0],h,p[2]))
for a in np.arange(160.,203.,1.15):
    for q in(39.2,44.7,50.4,56.):
        if rc.random()<.62 and abs(a-181)>1.7 and not(q==44.7 and a>187):pose_('fleur',a+rc.normal()*.4,q+rc.normal()*.3,int(a>181))
for a,q in((161.5,41.8),(172.,42.6),(187.5,41.6),(164.5,53.),(198.5,53.2),(175.,47.6),(203.,57.),(161.,58.)):pose_('arbuste',a,q,int(a>181))
for x,z,rx,rz,y,pr in CUVES:                                             # des joncs au bord des bassins
    for t in rc.uniform(0,6.283,34):p=(x+math.cos(t)*rx*1.12,z+math.sin(t)*rz*1.08);pose_('jonc',math.degrees(math.atan2(-p[1],p[0])),math.hypot(*p),9,y+1.2,y-1.)
for (plante,c),L in RANGS.items():
    P_=np.array(L);n_=np.tile([0,1.,0],(len(P_),1));nm=f'rang_{plante}_{c}'
    semis(nm,plante,poses(P_,n_,soleil(P_+np.array([0,.3,0]),n_),ech=dict(coussin=(.5,1.),herbe=(.9,1.6),fougere=(.6,1.1),fleur=(.9,1.5),arbuste=(.75,1.15),jonc=(.8,1.4))[plante],penche=0.,enfonce=.03));SEMES[nm]=(plante,len(P_))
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
# en bas, elle traverse la voûte du sanctuaire et s'arrête au-dessus de l'île
for j in range(12):filet(fc,j*30.+r.uniform(-4,4),4.6,-25.2,r.uniform(-37.4,-32.5),.9,j)
for y in(-33.,-36.,-39.,-42.):perles((0.,y,0.),9,(3.4,1.3,3.4),(.05,.17))
# dans les jardins, la rigole descend de gradin en gradin
for k,q in enumerate(RJ):
    h=18.5+HJ*(k+1)
    for j in(-1,0,1):filet(fc,181.+j*.62,q-.55,h+.1,h-HJ+.05,.34,j+k)
    fc.tube([pol(181.,s_,h+.03) for s_ in np.linspace(q-.4,(RJ+(57.5,))[k+1]-.7,5)],.34,.06,5,0.,.4,(0,1.,0));perles(pol(181.,q-.9,h-HJ+.5),8,(.4,.4,.4))
# dans les bassins, l'eau déborde d'une cuve à l'autre
for (x0,z0,rx,rz,y,pr),bas_,x1 in((CUVES[2],-14.,57.1),(CUVES[1],-17.,49.6),(CUVES[0],-20.,42.1)):
    for j,z in enumerate(np.arange(z0-3.2,z0+3.3,.8)):
        x=math.sqrt(max(0.,x1**2-z*z))-.35;fc.tube(np.array([(x0-rx*.7,y-.3,z),(x+.5,y-.2,z),(x,y-.5,z),(x-.25,(y+bas_)/2,z),(x-.3,bas_+.05,z)]),[.3,.34,.4,.36,.25],[.1,.12,.25,.25,.2],6,j*.37,1.,(0,0,1.))
    perles((x1-.9,bas_+.5,z0),16,(.5,.4,2.4))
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
# les coulées où l'on glisse : un creux en U, plus clair au bord
gv,gn,gu,gf=[],[],[],[]
for P_,larg,rup in COULEES:
    for q in morceaux_(P_,rup):
        t=np.gradient(q,axis=0);t[:,1]=0;t/=np.linalg.norm(t,axis=1,keepdims=True);c_=np.stack([-t[:,2],0*t[:,0],t[:,0]],1);u=np.linspace(-1,1,9);o=len(gv);k_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
        G=q[:,None,:]+c_[:,None,:]*(u*larg/2)[None,:,None]+np.array([0,1.,0])*(.08+(lis(0.,4.,k_)*lis(0.,3.,k_[-1]-k_))[:,None]*(.02+.62*np.abs(u)**2.6)[None,:])[:,:,None];n_=np.cross(np.gradient(G,axis=1),np.gradient(G,axis=0));n_/=np.linalg.norm(n_,axis=2,keepdims=True);n_*=np.sign(n_[...,1:2]+1e-9)
        for i in range(len(q)):
            for j in range(9):gv.append(G[i,j]);gn.append(n_[i,j]);gu.append((j/4.,k_[i]/6.))
        for i in range(len(q)-1):
            for j in range(8):a=o+i*9+j;gf+=[(a,a+9,a+1),(a+1,a+9,a+10)]
GV=np.array(gv);GN=np.array(gn);jf=soleil(GV,np.tile(SOLEIL,(len(GV),1)));range_('glisse',GV,GN,np.stack([jf,jf*0+1,jf*0+1,jf*0+1],1),np.array(gu),sens(GV,GN,gf))
FV=np.array(fc.v);FN=np.array(fc.n);FU=np.array(fc.u);jf=soleil(FV,np.tile(SOLEIL,(len(FV),1)));FF=np.array(sens(FV,FN,fc.f));c_=FV[FF].mean(1);ou_=np.where(np.hypot(c_[:,0],c_[:,2])<8,0,1+MORCEAUX(c_))
for q in np.unique(ou_):f_=FF[ou_==q];u_,inv=np.unique(f_,return_inverse=True);range_('fige_chute'+(f'_{q}' if q else ''),FV[u_],FN[u_],np.stack([jf,jf*0+1,jf*0+1,jf*0+1],1)[u_],FU[u_],inv.reshape(-1,3))
o=np.array([(0,1,0),(1,0,0),(0,0,1),(-1,0,0),(0,0,-1),(0,-1,0)],float);range_('perle',o,o,np.ones((6,4)),np.zeros((6,2)),np.array([(0,1,2),(0,2,3),(0,3,4),(0,4,1),(5,2,1),(5,3,2),(5,4,3),(5,1,4)]))
pp=np.array([p for p,_ in PERLES]);ps=np.array([s for _,s in PERLES]);ok=dens(pp)<-.1;pp=pp[ok];ps=ps[ok];jp=soleil(pp,np.tile(SOLEIL,(len(pp),1)))
semis('perles','perle',np.concatenate([np.tile([1.,0,0],(len(pp),1))*ps[:,None],np.tile([0,1.25,0],(len(pp),1))*ps[:,None],np.tile([0,0,1.],(len(pp),1))*ps[:,None],pp,jp[:,None],jp[:,None]*0+1,jp[:,None]*0,jp[:,None]*0],1))
# ------------------------------------------------------------------ les toiles des Oumé : une couleur par étage. Indigo en haut, prune dans la cité, jade en bas
TEINTE_={'haut':[(.34,.42,.92),(.50,.62,1.),(1.,.97,.88)],'cite':[(.62,.32,.72),(.80,.52,.86),(1.,.95,.86)],'bas':[(.30,.80,.62),(.55,.95,.80),(.9,1.,.95)]}
def etage(y):return 'haut' if y>11 else 'cite' if y>-9 else 'bas'      # les jardins, tout en haut, gardent l'indigo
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
for a,b,y,yb,n_ in((20.,317.,27.5,26.5,14),(345.,300.,27.,24.5,9),(120.,196.,26.,25.,13),(166.,238.,25.5,22.5,12),(240.,283.,22.5,22.5,9),(8.,72.,8.5,9.5,12),(338.,262.,9.5,9.,14),(203.,160.,8.6,8.6,8),(250.,300.,11.5,11.,9),(218.,276.,8.8,12.,10),(20.,92.,-13.,-13.,10),(150.,222.,-13.,-13.,10),(352.,8.,-10.5,-10.5,9)):guirlande(mur_(a,y),mur_(b,yb),r.uniform(1.2,2.4),n_)
for a,y in((317.,25.),(45.,5.),(231.,8.5),(193.,22.5)):guirlande(pol(a,6.2,y+1.2),mur_(a,y+2.4),1.4,9,.7)      # au-dessus de chaque pont, de la cascade à la paroi
for x,y in((51.,26.6),(44.,27.2),(58.,28.)):guirlande((x,y,-2.2),(x-1.6,y+.4,2.2),.7,5,.7,.1)      # dans la fente
for a,b,y in((163.,199.,31.5),(166.,196.,25.)):guirlande(pol(a,59.,y),pol(b,52. if y<30 else 59.,y),1.6,22,.8,.15)      # au-dessus des jardins
for (x0,z0),(x1,z1),y in(((62.,-13.),(50.,15.),-6.4),((52.,-15.),(44.,13.),-8.6)):guirlande((x0,y,z0),(x1,y,z1),1.3,13,.8,.2)      # dans la grotte
for a in(20.,75.,320.,250.,160.):
    for k in range(2):p=pol(a+k*4.5,20.9,YS+6.6-k*.5);drap(p,np.array([-math.sin(a*RAD),0,-math.cos(a*RAD)]),1.4,4.6-k*1.2,TEINTE_['bas'][k],a)      # au mur du sanctuaire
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
