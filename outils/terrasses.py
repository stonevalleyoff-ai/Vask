"""Fabrique les Terrasses, deuxième salle des Chutes suspendues : les cultures et les séchoirs des Oumé, en gradins au soleil.
Usage : python3 outils/terrasses.py   (depuis la racine du projet), puis
  godot -s outils/vers_godot.gd -- /tmp/terrasses.json /tmp/terrasses.bin scenes/region/terrasses/     (sans --headless)
  godot --headless -s outils/habits.gd -- terrasses
Même méthode que le Défilé (outils/chutes.py) : un volume qu'on creuse et qu'on remplit, puis les outils communs canyon_*.py.
Repère : on arrive par l'est (x = 16), la rivière coule vers l'ouest et tombe dans le gouffre (x < -142). Au sud, cinq terrasses
droites montent vers le plateau ; au nord, à l'ombre, les maisons creusées dans la paroi."""
import sys,os,json,math,time,numpy as np
sys.path.insert(0,os.path.dirname(__file__));os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
from scipy.ndimage import map_coordinates
from skimage.measure import marching_cubes
import fast_simplification as fs
t0=time.time();R=np.random.default_rng(33)
PAS=1.;LO=np.array([-176.,-40.,-64.]);HI=np.array([34.,72.,84.])
EAU=-2.25                                                              # niveau de la rivière
ZONE='terrasses'
exec(open('outils/canyon_base.py').read())
# ------------------------------------------------------------------ le plan
H_T,L_T,Z_T,N_T=4.5,9.,12.,5                                            # hauteur et profondeur d'une terrasse, z de la première, leur nombre
ZC=lambda x:-8.+4.*np.sin(x/38.)                                        # la rivière
MILIEU=ZC
ZN=lambda x:ZC(x)-20.-(bruit2(x,np.zeros_like(np.asarray(x,float)),25,5)-.5)*8    # le pied de la paroi nord
BASSIN=(-70.,float(ZC(-70.)))                                           # un trou d'eau, au milieu : on y perd pied
GOUFFRE=-142.                                                           # là, le sol s'arrête et la rivière tombe
def poids_t(x):return lis(-4,-16,x)*lis(-136,-124,x)                    # 1 là où il y a des terrasses
def zsud(x,y):
    """z de la paroi sud à la hauteur y : des gradins au milieu, une falaise aux deux bouts"""
    k=np.clip(np.floor(y/H_T),0,N_T);fr=np.clip(y/H_T-k,0,1);terr=Z_T+L_T*k+.6*fr*(k<N_T)+.12*np.maximum(y-H_T*N_T,0)
    w=poids_t(x);return (ZC(x)+20.+.12*np.maximum(y,0))*(1-w)+terr*w
def etage(x,z):
    """sur quelle terrasse on est : 0 en bas, 5 tout en haut"""
    return int(np.clip(math.floor((z-Z_T)/L_T)+1,0,N_T)) if poids_t(x)>.5 and z>=Z_T else 0
def bord_(x,z):return 60+(bruit2(x,z,30,9)-.5)*10-28*lis(-150,-172,x)
def sol_(x,z):
    zc=ZC(x);s=np.where(z>zc,0.,-.4)+((bruit2(x,z,9,11)-.5)*.9+(bruit2(x,z,26,12)-.5)*1.2)*lis(3,9,zc-z)      # la berge nord est bosselée, la promenade du sud est plane
    s=s+2.6*lis(-7,0,ZN(x)-z)                                           # le pied de la paroi nord remonte en éboulis
    r=lis(5.,2.6,np.abs(z-zc));s=np.minimum(s,s*(1-r)-3.05*r)
    b=lis(11.,6.,np.hypot(x-BASSIN[0],z-BASSIN[1]));s=np.minimum(s,s*(1-b)-4.5*b)
    g=lis(GOUFFRE+2,GOUFFRE-4,x);return s*(1-g)-38.*g
bord=bord_(x2,z2);sol=sol_(x2,z2);poids=poids_t(x2)*(z2>6.)
mur0=np.maximum(np.maximum((ZN(x2)[:,None,:]-.10*np.maximum(Y,0))-Z,Z-zsud(X,Y)),np.maximum(X-26.,(-167.-.10*np.maximum(Y,0))-X))
CALME=.85*poids[:,None,:]                                               # les gradins sont taillés : la roche y est presque droite
exec(open('outils/canyon_parois.py').read())
del CALME
# ------------------------------------------------------------------ ce qu'on ajoute et ce qu'on creuse
ZE=float(ZC(22.))
for t in np.linspace(0,1,6):vide((21.+11.*t,.3,ZE),(2.9,3.3,3.),1.)        # derrière la porte de l'est, la rivière arrive du Défilé
# au nord, deux corniches le long de la paroi : celle du bas court tout du long, celle du haut est cassée en un endroit
nord=Z<ZC(X);DEDANS,AVANCE=1.6,3.0                                      # la corniche entre de 1,6 m dans la paroi et en sort de 3 m
MN=(ZN(x2)[:,None,:]-.10*np.maximum(Y,0))-Z                             # distance au plan de la paroi nord, sans ses strates : les corniches sont taillées droit
def fond(x,yl):return float((ZN(np.array([float(x)]))-.10*yl-DEDANS)[0])    # z du mur du fond d'une corniche
def corniche(yl,bx,haut):
    global D
    D=np.where(nord,smax(D,np.minimum(np.minimum(MN+AVANCE+(Y-yl)*.55,yl-Y),bx),.8),D)
    D=np.where(nord,smin(D,-np.minimum(np.minimum(np.minimum(DEDANS-MN,Y-yl),yl+haut-Y),bx-1),.8),D)
YB,YH=5.,12.
corniche(YB,43.-np.abs(X+69.),3.4);corniche(YH,np.minimum(25.-np.abs(X+73.),np.maximum(X+79.4,-83.2-X)),3.2)
def volee(xh,yh,s,larg,ybas=None,nmax=16):
    """un escalier taillé le long du mur du fond : il part d'en haut (xh, yh) et descend dans le sens s, jusqu'à ybas ou jusqu'au sol.
    La roche est remplie dessous et dégagée dessus. Rend ses marches : (x0, x1, y du dessus, z0, z1), de haut en bas"""
    global D
    zs=lambda x:fond(x,yh)-.3
    n=nmax if ybas is None else int(round((yh-ybas)/.5))
    if ybas is None:
        for n in range(1,nmax+1):
            if yh-n*.5<=float(sol_(np.array(xh+s*(n+.5)),np.array(zs(xh+s*(n+.5))+larg/2)))+.25:break
    xb=xh+s*n;zg=(ZN(x2)[:,None,:]-.10*yh-DEDANS-.3);b=np.minimum(np.minimum(X-min(xh,xb),max(xh,xb)-X),np.minimum(Z-zg,zg+larg-Z));yr=yh-np.abs(X-xh)*.5
    xp=xb+s*2.5;bc=np.minimum(np.minimum(X-min(xh,xp),max(xh,xp)-X),np.minimum(Z-zg,zg+larg+3.-Z));yc=np.maximum(yr,yh-n*.5)     # on dégage aussi devant l'escalier, et un palier à son pied
    D=np.maximum(D,np.minimum(b+.5,yr-.35-Y));D=np.minimum(D,-np.minimum(np.minimum(bc,Y-yc-.1),yc+3.4-Y))
    return [(xh+s*i,xh+s*(i+1),yh-.5*i,zs(xh+s*(i+.5)),zs(xh+s*(i+.5))+larg) for i in range(n)]
VOLEE_BAS=volee(-27.,YB,1,2.6)                                          # de la berge à la corniche du bas
VOLEE_HAUT=volee(-50.,YH,1,1.9,YB)                                      # de la corniche du bas à celle du haut
# les maisons : des pièces creusées dans la paroi, qui donnent sur les corniches
MAISONS=[]
for x,yl in((-30.5,YB),(-55.,YB),(-67.,YB),(-84.,YB),(-100.,YB),(-56.,YH),(-70.,YH),(-90.,YH)):
    zf=fond(x,yl);c=(x,yl+1.7,zf-3.1);r_=(2.9,2.3,4.);vide(c,r_,1.);sl=coin(c,r_);D[sl]=np.where(Z[sl]<zf+.4,np.maximum(D[sl],yl-Y[sl]),D[sl])
    sl=coin((x,yl+1.3,zf),(2.5,2.5,3.));D[sl]=np.where((np.abs(X[sl]-x)<1.3)&(Y[sl]>yl)&(Y[sl]<yl+2.6)&(np.abs(Z[sl]-zf)<2.1),np.minimum(D[sl],-.7),D[sl]);MAISONS.append((x,yl,zf))     # la porte, taillée franc
# une cache derrière la petite cascade de la deuxième terrasse
CACHE=(-70.,2*H_T,Z_T+2*L_T+2.9);vide((CACHE[0],CACHE[1]+1.6,CACHE[2]),(2.4,1.9,2.9),1.);sl=coin(CACHE,(3,3,4));D[sl]=np.where(Z[sl]>Z_T+2*L_T+.5,np.maximum(D[sl],CACHE[1]-Y[sl]),D[sl])
# de gros blocs sur la berge nord
BLOCS=[]
while len(BLOCS)<9:
    x=R.uniform(-134,14);z=R.uniform(float(ZN(x))+5,float(ZC(x))-7)
    if abs(x+50)<5 or abs(x+28)<5 or any(math.hypot(x-a,z-b)<7 for a,b,_ in BLOCS):continue
    r_=R.uniform(1.5,3.);BLOCS.append((x,z,r_));roc((x,float(sol_(np.array(x),np.array(z)))+r_*.2,z),(r_,r_*.72,r_*R.uniform(.9,1.3)),.9,R.random()*3)
# au bord du gouffre, des rochers arrêtés dans leur chute
SUSPENDUS=[(-150.,6.,float(ZC(-150.))+3,3.2),(-156.,-5.,float(ZC(-156.))-7,2.6),(-147.,-13.,float(ZC(-147.))+8,2.2),(-159.,14.,float(ZC(-159.))+10,2.),(-152.,-22.,float(ZC(-152.))-2,3.)]
for x,y,z,r_ in SUSPENDUS:roc((x,y,z),(r_,r_*.8,r_*1.15),.8,R.random()*3)
PAS_=[]
ESCALIERS=[(0,-24.,-1),(1,-112.,1),(2,-30.,-1),(3,-106.,1),(4,-42.,-1)]     # du gradin k au suivant : où il part, et dans quel sens il monte (le long de x)
RIGOLES=[-70.,-108.,-34.]                                               # là où l'eau descendait d'un gradin à l'autre
def humide(P):
    """près de la rivière, tout verdit ; sur les gradins, seulement le long des rigoles et par plaques : le reste est retourné à la terre"""
    x,y,z=P[:,0],P[:,1],P[:,2];g=(poids_t(x)>.5)&(z>Z_T)&(y<H_T*N_T+1);rig=np.min([np.abs(x-a) for a in RIGOLES],0)
    return np.clip(np.exp(-np.abs(z-ZC(x))/11.)*np.exp(-np.maximum(y-4,0)/30.)+g*(.5*np.exp(-rig/3.5)+.5*lis(.56,.72,bruit2(x,z,9,3))-.1),0,1)
def frais(P):return np.zeros(len(P))
TRIANGLES=50000;VERT_HAUT=0.
VERT_MAX=lambda P:np.where((poids_t(P[:,0])>.5)&(P[:,2]>Z_T),.5,1.)       # en plein soleil, un gradin tout vert ferait une pelouse : la mousse y reste par plaques sombres
exec(open('outils/canyon_peau.py').read())
# ------------------------------------------------------------------ ce qui pousse, puis ce qui est propre aux Terrasses
PAVE=lambda P:np.zeros(len(P),bool);M_JONC=lambda P:P[:,0]>GOUFFRE+3;M_ARBRE=lambda P:(P[:,0]<10)&(P[:,2]>ZC(P[:,0])-14);M_SOUCHE=lambda P:P[:,0]<10;DENSITE=.85;LIANES=.45
exec(open('outils/canyon_flore.py').read())
# les cultures : sur chaque gradin, des rangs que personne n'entretient plus. Il en manque des bouts entiers
rc=np.random.default_rng(8);RANGS={}
for k in range(1,N_T+1):
    z0=Z_T+L_T*(k-1);xe,s_=next(((a,b) for kk,a,b in ESCALIERS if kk==k),(None,0))
    for dz,plante in((4.2,'coussin'),(5.,'herbe' if k%2 else 'coussin'),(7.6,'fougere' if k%2 else 'herbe'),(8.3,'coussin')):
        x=-121.
        while x<-17.:
            L=rc.uniform(4,14)
            if rc.random()<.55:
                for xx in np.arange(x,min(x+L,-17.),rc.uniform(.9,1.3)):
                    if any(abs(xx-a)<1.6 for a in RIGOLES) or (dz>6.4 and xe is not None and min(xe,xe+9*s_)-1.2<xx<max(xe,xe+9*s_)+1.2):continue
                    RANGS.setdefault((plante,int((xx+124)//36)),[]).append((xx+rc.normal()*.12,H_T*k,z0+dz+rc.normal()*.15))
            x+=L+rc.uniform(1,5)
for (plante,c),L in RANGS.items():
    P_=np.array(L);n_=np.tile([0,1.,0],(len(P_),1));nm=f'rang_{plante}_{c}'
    semis(nm,plante,poses(P_,n_,soleil(P_+np.array([0,.3,0]),n_),ech=dict(coussin=(.5,1.),herbe=(.9,1.6),fougere=(.6,1.1))[plante],penche=0.,enfonce=.03));SEMES[nm]=(plante,len(P_))
VOLEE=[]
fg=Fige();PERLES=[];r=np.random.default_rng(5)
def perles(p,nb,etale,taille=(.05,.14)):
    for _ in range(nb):PERLES.append((np.array(p,float)+r.normal(size=3)*etale,r.uniform(*taille)))
def cascade(x,z0,y0,y1,larg):
    """un filet d'eau arrêté, du bord d'un gradin jusqu'à celui d'en dessous"""
    for j in range(max(2,int(larg/.55))):
        xo=x+(j-(max(2,int(larg/.55))-1)/2)*.55+r.uniform(-.1,.1);yy=np.linspace(y0+.12,y1-.1,9);ra=r.uniform(.16,.3)*(1+.3*np.sin(yy*2.+r.uniform(0,6)))
        fg.tube(np.stack([xo+.05*np.sin(yy*1.3+j),yy,z0-.75*(1-np.exp(-(y0-yy)/1.3))],1),ra,ra*.5,6,j*.37,1.)
    perles((x,y1+.5,z0-.9),14,(larg*.5,.5,.5));perles((x,(y0+y1)/2,z0-.7),8,(larg*.5,1.2,.25))
for x in RIGOLES:
    for k in range(1,N_T+1):
        zb=Z_T+L_T*(k-1)+.55;cascade(x,zb,H_T*k,H_T*(k-1),1.3 if x==RIGOLES[0] else .8)
        fg.tube([(x,H_T*k+.05,zb+q) for q in np.linspace(-.1,L_T-.7,6)],.27 if x==RIGOLES[0] else .2,.05,5,0.,.4,(0,1.,0))        # la rigole, sur le gradin
# la rivière tombe dans le gouffre : elle s'est arrêtée en route
for j in range(7):
    zj=float(ZC(GOUFFRE))+(j-3)*1.05+r.uniform(-.2,.2);tt=np.linspace(0,1,20);bas=1. if j not in(2,5) else r.uniform(.35,.7);tt=tt*bas
    P=np.stack([GOUFFRE+3.5-8.*(1-np.exp(-tt*4.5))-tt*1.5,EAU-.1-.25*tt-35.*tt**1.7,zj+.3*np.sin(tt*9+j)],1);ra=r.uniform(.5,.85)*(1+.3*np.sin(tt*15+j))*np.clip((bas-tt)/.2+.05,.05,1)
    fg.tube(P,ra,ra*.4,7,j*.41,1.,(1.,0,0))
    if bas<1:
        for k in range(22):PERLES.append((P[-1]+(r.normal()*.2,-k*.5*(1+k*.06),r.normal()*.2),r.uniform(.08,.22)))
perles((GOUFFRE-3,EAU-1.,float(ZC(GOUFFRE))),60,(2.,2.5,3.),(.05,.16))
FV=np.array(fg.v);FN=np.array(fg.n);jf=soleil(FV,np.tile(SOLEIL,(len(FV),1)))
range_('fige_embruns',FV,FN,np.stack([jf,jf*0+1,jf*0+1,jf*0+1],1),np.array(fg.u),sens(FV,FN,fg.f))
o=np.array([(0,1,0),(1,0,0),(0,0,1),(-1,0,0),(0,0,-1),(0,-1,0)],float);range_('perle',o,o,np.ones((6,4)),np.zeros((6,2)),np.array([(0,1,2),(0,2,3),(0,3,4),(0,4,1),(5,2,1),(5,3,2),(5,4,3),(5,1,4)]))
pp=np.array([p for p,_ in PERLES]);ps=np.array([s for _,s in PERLES]);ok=dens(pp)<-.1;pp=pp[ok];ps=ps[ok];jp=soleil(pp,np.tile(SOLEIL,(len(pp),1)))
semis('perles','perle',np.concatenate([np.tile([1.,0,0],(len(pp),1))*ps[:,None],np.tile([0,1.25,0],(len(pp),1))*ps[:,None],np.tile([0,0,1.],(len(pp),1))*ps[:,None],pp,jp[:,None],jp[:,None]*0+1,jp[:,None]*0,jp[:,None]*0],1))
# les séchoirs : des rangées de cadres sur chaque gradin et sur la promenade ; la plupart sont vides
m=FL.M();SECHOIRS=[]
def cadre(x,y,z,k):
    H=3.2
    for s in(-1.7,1.7):
        m.tube([(x+s,y,z),(x+s,y+H,z)],[.11,.085],6,[PIERRE_]*2,[0]*2,[0]*2,True,-1.);m.tube([(x+s,y+H-.5,z),(x+s,y+H-.38,z)],[.105,.105],6,[OR]*2,[0]*2,[0]*2,False,-1.)
    for h in(H-.12,H-1.2):m.tube([(x-1.95,y+h,z),(x+1.95,y+h,z)],[.04,.04],4,[PIERRE_]*2,[0]*2,[0]*2,True,-1.)
    q=r.random()
    if q<.42:toile(m,(x+1.55,y+H-.14,z),1.35,2.2+.4*r.random(),TOILES[k%4],k*1.3)
    if q<.24:toile(m,(x-.1,y+H-.14,z),1.4,1.4+.5*r.random(),TOILES[(k+2)%4],k*2.1+1)
    if .30<q<.5:toile(m,(x+.9,y+H-1.22,z+.02),1.1,1.,TOILES[(k+1)%4],k*.7+2)
    SECHOIRS.append((x,y,z))
n_=0
for k in range(0,N_T+1):
    zr=Z_T+L_T*(k-1)+(2.6 if k else -5.);rangs=(zr,zr+3.6) if k else (4.,8.)
    for z in rangs:
        for x in np.arange(-120.,-14.,7.4):
            x=x+r.uniform(-.8,.8)
            if any(abs(x-a)<3.2 for a in RIGOLES) or any(abs(x-(xe+s*4.5))<7. for kk,xe,s in ESCALIERS if kk in(k,k-1)) or r.random()<.22:continue
            cadre(x,H_T*k,z,n_);n_+=1
range_('sechoirs',*m.fin())
lointain(((-262,-30,34,74,1),(-310,70,45,92,2),(-245,105,26,58,3),(-340,-100,60,116,4),(-400,20,70,100,5),(-232,-105,22,50,6),(-295,160,40,80,7)))
print('semis',{n:sum(c for p,c in SEMES.values() if p==n) for n in PORTEE},'triangles de plantes',sum(TRI[p]*c for p,c in SEMES.values()),'perles',len(pp),'eau figée',len(fg.f),'cadres',len(SECHOIRS))
json.dump({'maillages':MA,'semis':SE},open('/tmp/terrasses.json','w'));open('/tmp/terrasses.bin','wb').write(BIN)
print('rangé',len(MA),'maillages',len(SE),'semis',round(time.time()-t0,1))
exec(open('outils/terrasses_scene.py').read())
