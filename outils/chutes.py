"""Fabrique le Défilé de l'ouest, première salle des Chutes suspendues : un canyon sculpté d'un seul bloc.
Usage : python3 outils/chutes.py   (depuis la racine du projet), puis
  godot --headless -s outils/vers_godot.gd -- /tmp/chutes.json /tmp/chutes.bin scenes/region/chutes/
  godot --headless -s outils/habits.gd -- chutes
Le canyon est un volume (positif : la roche, négatif : l'air), comme les grottes : on y creuse, on y ajoute, puis on en tire la peau.
Repère : on arrive par l'est (x = 12) et l'on marche vers l'ouest. Le soleil vient du nord, haut : la paroi sud est au soleil."""
import sys,os,json,math,time,numpy as np
sys.path.insert(0,os.path.dirname(__file__));os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
from scipy.ndimage import map_coordinates
from skimage.measure import marching_cubes
import fast_simplification as fs
t0=time.time();R=np.random.default_rng(21)
PAS=1.;LO=np.array([-162.,-9.,-66.]);HI=np.array([32.,72.,64.])
SOLEIL=np.array([.22,1.48,-1.]);SOLEIL/=np.linalg.norm(SOLEIL)        # vers l'étoile
EAU=-2.25                                                              # niveau du bassin et de la rivière
xs,ys,zs=[np.arange(LO[i],HI[i]+.01,PAS) for i in range(3)]
X,Y,Z=np.meshgrid(xs,ys,zs,indexing='ij');x2=X[:,0,:];z2=Z[:,0,:]
def lis(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k):return -smin(-a,-b,k)
def bruit2(x,z,e,g):
    a=np.random.default_rng(g).random((48,48));x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float));s=x.shape
    return map_coordinates(a,[(x.ravel()+400)/e%44+2,(z.ravel()+400)/e%44+2],order=3,mode='wrap').reshape(s)
def bruit3(e,g):
    a=np.random.default_rng(g).random([int((HI[i]-LO[i])/e)+4 for i in range(3)]);return map_coordinates(a,[(X-LO[0])/e+1,(Y-LO[1])/e+1,(Z-LO[2])/e+1],order=3,mode='nearest')
def capsule2(x,z,pts):
    d=np.full(np.shape(x),1e9)
    for (ax,az),(bx,bz) in zip(pts,pts[1:]):
        ux,uz=bx-ax,bz-az;t=np.clip(((x-ax)*ux+(z-az)*uz)/(ux*ux+uz*uz),0,1);d=np.minimum(d,np.hypot(x-ax-t*ux,z-az-t*uz))
    return d
# ------------------------------------------------------------------ le plan : où l'air passe (négatif)
ZC=lambda x:5.5*np.sin(x/11.)                                           # le défilé serpente
ZG=lambda x:5+6*np.sin((x+134)/9.)                                      # la gorge de l'ouest aussi
RIVIERE=[(-92,-24),(-100,-7),(-110,8),(-123,10.5),(-134,7.5),(-146,ZG(-146)),(-163,ZG(-163))]
BASSIN=(-92.,-24.)
CHANTIER=(-123.,-95.,13.,29.5,-.5)                                       # le terre-plein des pirates : x, z, et sa hauteur
def plan_(x,z):
    fente=np.maximum(np.abs(z-ZC(np.maximum(x,-47.)))-3.4,np.maximum(x-23.,-60.-x))
    p=2.6;rho=(np.abs((x+92)/46.)**p+np.abs((z+2)/37.)**p)**(1/p);cirque=(rho-1)*38+(bruit2(x,z,22,5)-.5)*9
    gorge=np.maximum(np.abs(z-ZG(x))-3.8,x+124.)
    return smin(smin(fente,cirque,5),gorge,4),lis(-2,6,cirque-fente)
def bord_(x,z):return 60+(bruit2(x,z,30,9)-.5)*10-30*lis(-116,-140,x)   # hauteur du plateau : plus bas à l'ouest, pour voir loin
def sol_(x,z):
    pl,poids=plan_(x,z)
    s=-.2-1.0*lis(20,-46,x)+((bruit2(x,z,9,11)-.5)*1.2+(bruit2(x,z,26,12)-.5)*2.4)*lis(-44,-60,x)
    s=s+3.2*lis(-9,0,pl)*(1-poids)                                       # le pied des parois remonte en éboulis
    c=lis(0,3,np.minimum(np.minimum(x-CHANTIER[0],CHANTIER[1]-x),np.minimum(z-CHANTIER[2],CHANTIER[3]-z)));s=s*(1-c)+CHANTIER[4]*c     # les pirates ont nivelé leur chantier
    d_=np.hypot(x-BASSIN[0],z-BASSIN[1]);b=lis(16.5,9.5,d_);s=s*(1-b)-3.35*b-1.35*lis(8.,3.5,d_)     # au milieu, on perd pied
    r=lis(5.2,2.4,capsule2(x,z,RIVIERE));return np.minimum(s,s*(1-r)-3.05*r)       # la rivière creuse, sans reboucher le bassin
plan,poids=plan_(x2,z2);bord=bord_(x2,z2);sol=sol_(x2,z2)
# ------------------------------------------------------------------ les parois : évasées, en strates qui débordent
evase=.14*(1-poids)+.035*poids
droit=np.exp(-((x2+92)/11.)**2)*(z2<0)                                   # derrière la grande chute, la paroi reste droite
mur0=plan[:,None,:]-(evase*(1-droit))[:,None,:]*np.maximum(Y,0)
# des strates inégales : épaisses ou minces, certaines débordent en vraie corniche, d'autres à peine
_r=np.random.default_rng(7);EP=_r.uniform(4.5,10.5,40);BORDS=np.r_[-40,-40+np.cumsum(EP)];SAIL=_r.choice([.4,.9,1.5,2.5,3.4],40,p=[.25,.25,.2,.2,.1])
def strate_y(x,y,z):return y+(bruit2(x,z,60,7)-.5)*8+x*.03
k=np.clip(np.searchsorted(BORDS,strate_y(X,Y,Z))-1,0,39);f=(strate_y(X,Y,Z)-BORDS[k])/EP[k]
saillie=SAIL[k]*(1-.65*poids)[:,None,:]*lis(.50,.64,f)*(1-lis(.90,1.,f))
mur=mur0+saillie+(bruit3(14,1)-.5)*5+(bruit3(5,2)-.5)*1.4+((bruit2(x2,z2,9,21)-.5)*3.6*(1-.6*poids))[:,None,:]     # et des contreforts
del k
D=smax(sol[:,None,:]-Y,np.minimum(mur,bord[:,None,:]-Y),2.2)
del f,saillie
# ------------------------------------------------------------------ ce qu'on ajoute et ce qu'on creuse
def coin(c,r,m=3.):
    lo=np.maximum(((np.array(c)-np.array(r)-m-LO)/PAS).astype(int),0);hi=np.minimum(((np.array(c)+np.array(r)+m-LO)/PAS).astype(int)+2,D.shape)
    return tuple(slice(a,b) for a,b in zip(lo,hi))
def ell(sl,c,r,tourne=0.):
    dx,dy,dz=X[sl]-c[0],Y[sl]-c[1],Z[sl]-c[2];co,si=math.cos(tourne),math.sin(tourne);dx,dz=dx*co+dz*si,dz*co-dx*si
    return (1-np.sqrt((dx/r[0])**2+(dy/r[1])**2+(dz/r[2])**2))*min(r)
ROCS=[]
def roc(c,r,k=1.,tourne=0.,plat=None):
    ROCS.append((np.array(c,float),np.array(r,float)));sl=coin(c,r);e=ell(sl,c,r,tourne)
    if plat is not None:e=np.minimum(e,plat-Y[sl])
    D[sl]=smax(D[sl],e,k)
def vide(c,r,k=1.5,tourne=0.):
    sl=coin(c,r);D[sl]=smin(D[sl],-ell(sl,c,r,tourne),k)
def paroi(x,y,cote=1):
    """z de la paroi (sud : cote = 1, nord : -1), en partant du milieu du canyon"""
    for z in np.arange(0,62,.25)*cote+(-2 if x<-47 else ZC(x)):
        if map_coordinates(D,[[(x-LO[0])/PAS],[(y-LO[1])/PAS],[(z-LO[2])/PAS]],order=1)[0]>0:return float(z)
    return 62.*cote
# deux blocs coincés dans le défilé, et une arche à sa sortie
roc((-20,22,ZC(-20)),(4.6,3.6,6.8),1.2,.3);roc((-31,31,ZC(-31)),(3.2,2.6,6.),1.,-.2);roc((-44,29,ZC(-44)),(6.5,6.,11.),2.)
# derrière la porte de l'est, l'escalier oumé qui remonte vers l'arène
for t in np.linspace(0,1,7):vide((21.+9.5*t,1.8+4.4*t,ZC(20.5)),(2.7,3.,2.5),1.)
# la grande chute : une entaille au bord du plateau, un surplomb, une alcôve derrière, et une cache au fond
CHZ=paroi(-92,30,-1);CH=(-92.,CHZ+.8)                                    # la paroi nord, et là où l'eau tombe
for z in np.arange(-66,CHZ+2,2.):vide((CH[0],59.2-.10*(z+66),z),(4.8,3.2,3.),1.)
LEVRE=59.2-.10*(CHZ+66)-3.1                                              # d'où l'eau part
for y in np.arange(1,LEVRE-3,3.):vide((CH[0],y,CHZ+2.6),(6.4,3.5,3.2),1.2)       # rien ne dépasse devant la chute
for y in np.arange(0,44,3.):vide((CH[0],y,CHZ-4.4),(10.5 if y<9 else 8.,3.5,6.2),1.5)
for a,b in(((-84.3,CHZ+6.),(-87.2,CHZ-4.4)),((-99.7,CHZ+6.),(-96.8,CHZ-4.4))):           # de chaque côté de la chute, un passage vers l'alcôve
    for t in np.linspace(0,1,5):vide((a[0]+(b[0]-a[0])*t,-.6,a[1]+(b[1]-a[1])*t),(2.1,2.4,2.1),1.)
vide((-101.5,-.4,CHZ-8.5),(6.5,2.8,4.2),1.2,.5);CACHE=(-103.,-1.9,CHZ-8.5)
sl=coin((-96,-3,CHZ-7),(14,4,10));D[sl]=np.maximum(D[sl],-2.75-Y[sl])   # le sol de l'alcôve : un fond d'eau
sl=coin(CACHE,(6,3,5));D[sl]=np.where(X[sl]<-97.5,np.maximum(D[sl],-1.95-Y[sl]),D[sl])   # la cache, elle, est au sec
roc((-154,10,ZG(-154)),(4.5,10,5.5),1.5);roc((-158,24,ZG(-158)),(5,9,6),1.5)          # la gorge se referme derrière la porte de l'ouest
# la corniche des séchoirs, sur la paroi sud
bx=12-np.abs(X+84);sud=Z>0
D=np.where(sud,smax(D,np.minimum(np.minimum(mur+2.6+(Y-14)*.55,14-Y),bx),.8),D)
D=np.where(sud,smin(D,-np.minimum(np.minimum(np.minimum(4.6-mur,Y-14),20.6-Y),bx-1),.8),D)
# le coup de mine des pirates : une plaie fraîche dans la paroi sud, et ce qu'elle a lâché reste en l'air
MINE=np.array([-58.,29.,paroi(-58,29)+1.5])
vide(MINE,(7.5,6.,5.),2.,.2);vide(MINE+(3,-5,-.5),(4.,4.,3.6),1.5)
# les rochers suspendus : un escalier vers la corniche (dessus plat), puis de plus gros, plus haut
zf=paroi(-76,12.3);h0=float(sol_(np.array(-55.),np.array(10.4)))+1.;nb=int(math.ceil((12.8-h0)/1.25))+1;PAS_=[]
for i in range(nb):
    t=i/(nb-1.);h=h0+(12.8-h0)*t;c=(-55-19.5*t+2.2*math.sin(t*5),h-.5,9+(zf-2.6-9)*t**.85+1.4*math.cos(t*7)*(1-t));r=(1.9+.5*R.random(),1.45,1.8+.5*R.random());PAS_.append((c[0],h,c[2]))
    roc(c,r,.5,R.random()*3,plat=h)
SUSPENDUS=[(-63,19,22,3.4),(-55,24,17,2.6),(-67,30,25,4.2),(-52,33,24,2.2),(-60,40,20,3.),(-71,23,17,2.),(-48,16,19,2.4),(-64,13,30,2.2),(-57,47,26,2.6)]
for x,y,z,r in SUSPENDUS:roc((x,y,z),(r,r*.8,r*1.15),.8,R.random()*3)
# de gros blocs au sol
BLOCS=[]
while len(BLOCS)<17:
    x,z=R.uniform(-134,-50),R.uniform(-34,32);pl=float(plan_(np.array(x),np.array(z))[0])
    if pl>-5 or (CHANTIER[0]-3<x<CHANTIER[1]+3 and z>CHANTIER[2]-3) or math.hypot(x-BASSIN[0],z-BASSIN[1])<19 or capsule2(np.array(x),np.array(z),RIVIERE)<8 or abs(z-ZC(-47))<5 and x>-62 or any(math.hypot(x-a,z-b)<4 for a,_,b in PAS_):continue
    r=R.uniform(1.5,3.3)*(1.25 if pl>-12 else 1.);BLOCS.append((x,z,r));roc((x,float(sol_(np.array(x),np.array(z)))+r*.2,z),(r,r*.72,r*R.uniform(.9,1.3)),.9,R.random()*3)
D[[0,-1]]=3;D[:,0]=3;D[:,:,[0,-1]]=3
print('volume',D.shape,round(time.time()-t0,1))
# ------------------------------------------------------------------ la peau
GR=np.gradient(D,PAS)
def lit(a,P,o=1):return map_coordinates(a,((P-LO)/PAS).T,order=o,mode='nearest')
def dens(P):return lit(D,P)
def normale(P):
    n=-np.stack([lit(g,P) for g in GR],1);return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9)
def soleil(P,N,loin=110.):
    """part de soleil reçue : 1 en plein jour, 0 dans l'ombre des parois ; le bord de l'ombre est doux"""
    o=P+N*.9;v=np.ones(len(P))
    for t in np.arange(1.5,loin,1.25):v=np.minimum(v,np.clip(-dens(o+SOLEIL*t)/(.07*t)+.5,0,1))
    return v*(N@SOLEIL>-.05)
def sens(v,n,f):
    """Godot veut ses faces dans le sens des aiguilles d'une montre, vues de dehors"""
    f=np.array(f);a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]];k=np.einsum('ij,ij->i',np.cross(b-a,c-a),n[f].sum(1))>0;f[k]=f[k][:,[0,2,1]];return f
def peau():
    v,f,_,_=marching_cubes(D,0,spacing=(PAS,)*3);v=v+LO
    # du plateau, on ne garde que le bord : le reste ne se voit jamais d'en bas
    loin=(lit(mur0,v)>11)&(v[:,1]>30);f=f[~loin[f].all(1)]
    u,inv=np.unique(f,return_inverse=True);v=v[u];f=inv.reshape(-1,3)
    v,f=fs.simplify(v.astype('f4'),f.astype('i4'),target_reduction=max(0.,1-float(os.environ.get('TRI',46000))/len(f)));v=v.astype(float)
    n=normale(v);return v,n,sens(v,n,f)
V,N,F=peau();print('peau',len(V),'points',len(F),'triangles',round(time.time()-t0,1))
JOUR=soleil(V,N)
def lueur(P,Nn):
    """ce que la roche au soleil renvoie vers l'ombre : on regarde si l'air, au-dessus, est éclairé"""
    o=P+Nn*1.5;s=0.
    for h,w in((5,.3),(11,.3),(19,.25),(30,.15)):q=o+np.array([0,h,0.]);s=s+w*soleil(q,np.tile(SOLEIL,(len(q),1)),70.)*(dens(q)<0)
    return s
def en_bloc(P):
    """sur un rocher posé, coincé ou suspendu : là, pas de terre"""
    m=np.zeros(len(P),bool)
    for c,r_ in ROCS:m|=(((P-c)/(r_+1.2))**2).sum(1)<1
    return m
CREUX=np.clip(-dens(V+N*2.5)/2.5,0,1)*np.clip(-dens(V+N*6.)/6.,0,1)**.5
def humide(P):
    """près de l'eau et de la chute, tout verdit"""
    return np.clip(np.maximum(np.exp(-np.hypot(P[:,0]-BASSIN[0],P[:,2]-BASSIN[1])/26.),np.exp(-capsule2(P[:,0],P[:,2],RIVIERE)/12.))*np.exp(-np.maximum(P[:,1]-4,0)/30.)+.25*np.exp(-np.hypot(P[:,0]-CH[0],P[:,2]-CH[1])/16.),0,1)
def frais(P):return np.clip(1.25-np.linalg.norm((P-MINE)/np.array([9.5,8.,7.]),axis=1),0,1)
LUEUR=lueur(V,N)
VERT=np.clip(lis(.30,.75,N[:,1])*(.14+.56*humide(V)+.30*lis(6,16,V[:,1]))+(bruit2(V[:,0],V[:,2],13,31)-.5)*.5,0,1)*(1-frais(V))*np.clip(JOUR+LUEUR*1.6+.12,0,1)   # pas de mousse dans le noir
COUL=np.stack([JOUR,VERT,CREUX,frais(V)],1)
# ------------------------------------------------------------------ rangement : même format que les grottes (outils/vers_godot.gd)
BIN=bytearray();MA={};SE={}
def range_(n,v,nr,c,u,f):
    e={'n':len(v),'nf':len(f)}
    for q,a,t in(('v',v,'f4'),('nr',nr,'f4'),('c',c,'f4'),('u',u,'f4'),('f',f,'i4')):e[q]=len(BIN);BIN.extend(np.ascontiguousarray(a,t).tobytes())
    MA[n]=e
def semis(n,plante,T):
    SE[n]={'plante':plante,'n':len(T),'d':len(BIN)};BIN.extend(np.ascontiguousarray(T,'f4').tobytes())
range_('roche_chutes',V,N,COUL,np.stack([LUEUR,1.-en_bloc(V)],1),F)
exec(open('outils/chutes_decor.py').read())
json.dump({'maillages':MA,'semis':SE},open('/tmp/chutes.json','w'));open('/tmp/chutes.bin','wb').write(BIN)
print('rangé',len(MA),'maillages',len(SE),'semis',round(time.time()-t0,1))
exec(open('outils/chutes_scene.py').read())
