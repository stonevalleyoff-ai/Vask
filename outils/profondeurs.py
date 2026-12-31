"""Fabrique les Profondeurs, sous la cascade de sable des grottes : le puits, la forêt de verre, la gorge où passe le souffle, le four de la bête, son nid.
Usage : python3 outils/profondeurs_pieces.py, puis  godot --headless -s outils/portes_range.gd -- profondeurs_pieces profondeurs_pieces , puis  python3 outils/profondeurs.py , puis
  godot -s outils/vers_godot.gd -- /tmp/profondeurs.json /tmp/profondeurs.bin scenes/region/profondeurs/     (sans --headless)
  godot --headless -s outils/habits.gd -- profondeurs
Mêmes outils que les Chutes (canyon_*.py). Le sol de la forêt est en y = 0, l'entrée au sud (+z), le sceau de verre au nord, le four vingt-six mètres dessous.
Les arbres et leurs branches sont des pièces à part (outils/profondeurs_pieces.py), au même endroit que dans la scène."""
import sys,os,json,math,time,numpy as np
sys.path.insert(0,os.path.dirname(__file__));os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
import fast_simplification as fs
from profondeurs_plan import *
t0=time.time();R=np.random.default_rng(61)
PAS=.5;LO=np.array([-39.,-31.,-36.]);HI=np.array([38.,33.,46.])
EAU=-100.
ZONE='profondeurs'
exec(open('outils/canyon_base.py').read())
MILIEU=lambda x:np.asarray(x,float)*0;RAD=math.pi/180
mur0=np.full_like(X,-10.);MN=-mur0;D=np.full(X.shape,6.,'f4')
sol=np.full_like(x2,-60.);bord=sol;poids=np.ones_like(x2)
_parois=open('outils/canyon_parois.py').read();exec(_parois[_parois.index('def coin('):])
exec(open('outils/canyon_rond.py').read())
def pave_(x0,x1,y0,y1,z0,z1,k=.35,arr=.4,signe=1):
    c=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2);h=((x1-x0)/2,(y1-y0)/2,(z1-z0)/2);sl=coin(c,h,1.5);q=[np.abs(X[sl]-c[0])-(h[0]-arr),np.abs(Y[sl]-c[1])-(h[1]-arr),np.abs(Z[sl]-c[2])-(h[2]-arr)];m=np.maximum(np.maximum(q[0],q[1]),q[2])
    v=arr-(np.sqrt(sum(np.maximum(a,0)**2 for a in q))+np.minimum(m,0));D[sl]=(smax(D[sl],v,k) if signe>0 else smin(D[sl],-v,k))
def pave_salle(c,rx,rz,y0,y1,k=.5):
    sl=coin((c[0],(y0+y1)/2,c[2]),(rx,(y1-y0)/2,rz),1.);e=(1-np.hypot((X[sl]-c[0])/rx,(Z[sl]-c[2])/rz))*min(rx,rz);t=np.clip((Y[sl]-y0)/(y1-y0),0,1);D[sl]=smin(D[sl],-np.minimum(np.minimum(e-.9*np.maximum(t-.55,0)*2.,Y[sl]-y0),y1-Y[sl]),k)
# ------------------------------------------------------------------ la forêt : une seule grande salle, bosselée
def plancher(x,z):
    """le sol de la forêt : des bosses de sable durci, qui montent au pied des arbres"""
    y=(bruit2(x,z,7.,3)-.5)*1.5+(bruit2(x,z,3.,4)-.5)*.35
    for ax,az,r,h in ARBRES:d=np.hypot(x-ax,z-az);y=y+(1.0+.25*r)*np.exp(-(d/(r*1.9+1.))**2)
    for vx,vz in [(v[0],v[2]) for v in EVENTS]:d=np.hypot(x-vx,z-vz);y=y*(1-np.exp(-(d/3.)**2))+(-.25)*np.exp(-(d/2.2)**2)
    k=lis(0.,-9.,z)*lis(6.,2.6,np.abs(x))*lis(-14.,-20.,z);return y*(1-k)+.0*k
y0=plancher(x2,z2);rho=((np.abs(x2)/FX)**2.4+(np.abs(z2)/FZ)**2.4)**(1/2.4)
haut=FH*np.sqrt(np.clip(1-.86*rho**2,0,1))+(bruit2(x2,z2,8.,5)-.5)*4.
v=smin((1-rho[:,None,:])*23.+(bruit3(6.,6)-.5)*3.4,smin(Y-y0[:,None,:],haut[:,None,:]-Y,1.2),1.1);D=np.minimum(D,-v).astype('f4');del v
# des pendants de verre et de roche à la voûte
g_=np.random.default_rng(8)
for k in range(26):
    a=g_.uniform(0,6.28);q=math.sqrt(g_.uniform(.02,.8));x,z=FX*q*math.cos(a),FZ*q*math.sin(a);i,j=int((x-LO[0])/PAS),int((z-LO[2])/PAS);h=haut[i,j];l=g_.uniform(2.,5.5)
    if min(math.hypot(x-p[0],z-p[1]) for p in ARBRES)<4 or z>12 and abs(x)<9:continue
    for t in np.linspace(0,1,6):roc((x,h+1.-t*l,z),((1-t)*1.1+.25,l*.16+.3,(1-t)*1.1+.25),.5,a)
# le balcon, et ce qui le porte
for x,w in((-4.5,3.),(0.,4.6),(4.4,3.)):roc((x,YE-5.4,24.5),(w,5.4,6.4),1.2,0.)
pave_(-7.2,7.2,YE-3.,YE,17.8,30.,.5,.6);pave_(-6.4,6.4,YE,YE+6.,17.,28.,.6,.8,-1)
vide((0.,YE+2.6,13.),(15.,5.4,9.),1.5)                                        # la voûte se relève au-dessus des deux premières branches
# ------------------------------------------------------------------ le puits de sable, d'où l'on tombe
vide((PUI[0],YE+10.6,PUI[2]),(3.9,8.6,3.9),.8);pave_(PUI[0]-3.4,PUI[0]+3.4,YE+2.,YE+14.6,PUI[2]-3.4,PUI[2]+3.4,.8,1.2,-1);pave_(PUI[0]-2.2,PUI[0]+2.2,YE+13.,HI[1]+2,PUI[2]-2.2,PUI[2]+2.2,.4,.8,-1)
couloir([(0,YE+2.,PUI[2]-1.),(0,YE+1.2,34.),(0,YE+.1,29.),(0,YE,26.)],4.4,4.4)
for i,(a,y) in enumerate(MARCHES_PUITS):x,z=PUI[0]+2.9*math.cos(a),PUI[2]+2.9*math.sin(a);pave_(x-1.25,x+1.25,y-1.1,y,z-1.25,z+1.25,.25,.3)
# la rampe : du balcon au sol de la forêt, par la roche
RAMPE=trace_([(1.8,YE,29.4),(6.4,YE-1.2,33.),(13.6,YE-4.4,33.4),(20.4,YE-8.,28.6),(21.6,YE-11.4,21.4),(17.4,YE-14.6,14.6),(15.4,.4,12.6)],1.2);couloir(RAMPE,2.7,3.2,2.)
# ------------------------------------------------------------------ la gorge : une galerie qui descend, avec des creux où se mettre à l'abri
pave_(-3.6,3.6,-.2,6.4,-28.6,-21.,.5,1.6,-1);GORGE=trace_(GORGE_P,1.2);couloir(GORGE,4.8,5.,2.)
ABRIS=[]
for f,s in ABRIS_F:
    i=int(f*(len(GORGE)-1));p=GORGE[i];d=GORGE[i+1]-GORGE[i-1];d[1]=0;d/=np.linalg.norm(d);n=np.array([-d[2],0,d[0]])*s;c=p+n*4.1;c[1]=p[1];couloir([p+n*1.4,c],2.7,2.9);pave_salle(c,2.1,2.1,c[1],c[1]+3.1,.4);ABRIS.append(c)
# ------------------------------------------------------------------ le four, le nid, la cheminée
sl=coin((FOUR[0],FOUR[1]+7,FOUR[2]),(RF,8.,RF),2.);rf=np.hypot(X[sl]-FOUR[0],Z[sl]-FOUR[2]);h=Y[sl]-FOUR[1];w=np.where(h<4.5,RF-rf,(1-np.sqrt((rf/RF)**2+(np.maximum(h-4.5,0)/8.6)**2))*8.6)+(bruit3(4.,9)[sl]-.5)*1.6*lis(.5,2.5,h);D[sl]=smin(D[sl],-np.minimum(w,h),.5)
couloir([(FOUR[0]+RF-2.,FOUR[1],-.4),(NID[0]-3.,NID[1],NID[2])],2.8,3.2);pave_salle(NID,4.7,4.7,NID[1],NID[1]+5.,.6);couloir([tuple(NID),(NID[0]-1.6,NID[1],NID[2]-5.6),(CHE[0]+.6,NID[1],CHE[2]+.4)],2.6,3.2)
s=slice(int((NID[1]-LO[1])/PAS),int((2.6-LO[1])/PAS));rc=np.hypot(x2-CHE[0],z2-CHE[2]);D[:,s]=np.minimum(D[:,s],-np.minimum(2.35-np.broadcast_to(rc[:,None,:],D[:,s].shape),Y[:,s]-NID[1]));vide((CHE[0]-1.2,1.6,CHE[2]),(4.2,3.4,3.8),.6)
pave_(CHE[0]-3.4,CHE[0]+3.2,-2.,0.,CHE[2]-3.2,CHE[2]+3.2,.3,.3);sl=coin((CHE[0],-.8,CHE[2]),(2.4,2.,2.4),.5);D[sl]=np.minimum(D[sl],-(2.35-np.hypot(X[sl]-CHE[0],Z[sl]-CHE[2])))
# ------------------------------------------------------------------ les recoins : sous les racines, et l'atelier des verriers
couloir(RACINES_P,1.9,2.2);pave_salle(ARB,3.5,3.5,ARB[1],ARB[1]+3.8,.5)
pave_salle(ATE,4.2,4.2,ATE[1],ATE[1]+4.4,.4);pave_(-29.4,-21.5,ATE[1]+1.1,ATE[1]+3.5,ATE[2]-1.7,ATE[2]+1.7,.15,.2,-1);pave_(-37.7,-33.,ATE[1],ATE[1]+3.9,ATE[2]-2.3,ATE[2]+2.3,.1,.1,-1)
pave_(-27.6,-21.6,.0,4.6,11.4,17.,.2,.4,-1);pave_(-30.2,-27.4,.0,3.6,11.9,16.5,.1,.1,-1);pave_(-27.6,-21.,-1.5,.0,11.2,17.2,.3,.4)
print('creusé',round(time.time()-t0,1))
NICHES=[];SUSPENDUS=[];BLOCS=[];PAS_=[]
def sol_(x,z,y1=9.):
    """la hauteur du sol sous un point"""
    ys_=np.arange(y1,y1-14.,-.04);d=dens(np.stack([np.full(len(ys_),x),ys_,np.full(len(ys_),z)],1));i=np.argmax(d>0);return float(ys_[i])
LAMPES=[(PUI[0],YE+7.,PUI[2],1.5,9.,1),(0,YE+3.4,31.,1.2,6.,0),(-5.4,YE+2.6,22.,1.3,7.,1),(5.4,YE+2.6,22.,1.3,7.,0)]
LAMPES+=[(v[0],.9,v[2],1.9,8.5,1) for v in EVENTS]                                                                                    # les bouches, d'où monte la chaleur
LAMPES+=[(x+math.cos(k*2.4)*(r+1.6),1.5,z+math.sin(k*2.4)*(r+1.6),1.15,6.5,0) for k,(x,z,r,h) in enumerate(ARBRES)]
LAMPES+=[(-20.,14.,6.,1.5,12.,1),(18.,14.,5.,1.5,12.,1),(0.,18.5,-8.,1.5,13.,1),(0.,17.,10.,1.4,12.,0),(-14.,14.,-13.,.9,10.,0),(14.,13.,-14.,.9,10.,0),(0.,3.,-20.,1.5,8.,1)]
LAMPES+=[(*(RAMPE[i]+(0,2.3,0)),1.1,5.5,0) for i in range(3,len(RAMPE)-2,5)]+[(*(c+(0,1.6,0)),1.5,5.,k%2) for k,c in enumerate(ABRIS)]+[(*(GORGE[i]+(0,3.2,0)),.9,6.,0) for i in range(5,len(GORGE)-3,7)]
LAMPES+=[(FOUR[0]+13.5*math.cos(k*1.2566+.4),FOUR[1]+3.2,FOUR[2]+13.5*math.sin(k*1.2566+.4),1.7,11.,1) for k in range(5)]+[(FOUR[0],FOUR[1]+9.,FOUR[2],1.4,15.,0)]
LAMPES+=[(NID[0],NID[1]+2.6,NID[2],1.6,7.,1),(CHE[0],NID[1]+3.,CHE[2],1.3,6.,0),(CHE[0],-8.,CHE[2],1.2,8.,0),(CHE[0]-1.5,2.4,CHE[2],1.2,5.,0),(ARB[0],ARB[1]+1.8,ARB[2],1.7,6.,1),(ATE[0],ATE[1]+2.8,ATE[2],1.6,6.5,1),(-24.6,3.,14.2,1.3,6.,0)]
LAMPES+=[(*(np.array(p)+(0,1.4,0)),1.,4.,0) for p in RACINES_P[1:-1]]
def humide(P):return np.zeros(len(P))
def frais(P):
    """la pierre taillée : l'atelier des verriers et le mur de pierre claire, dans la forêt"""
    x,y,z=P[:,0],P[:,1],P[:,2];f=(np.hypot(x-ATE[0],z-ATE[2])<5.2)&(y>ATE[1]-.6)&(y<ATE[1]+5.)&(x<-26.4)|(x<-22.6)&(z>10.8)&(z<17.6)&(y>-.6)&(y<5.2);return f.astype(float)
CIEL=70.;TRIANGLES=62000
def MORCEAUX(P):
    """0 le sol de la forêt, 1 et 2 ses parois (ouest, est), 3 la voûte, 4 le puits et le balcon, 5 la gorge, 6 le four, 7 le nid, la cheminée et les recoins"""
    x,y,z=P[:,0],P[:,1],P[:,2];o=np.where(x<0,1,2);o=np.where((y>12.5)&(z<17.),3,o);o=np.where((y<3.)&(y>-4.),0,o);o=np.where((z>17.)&(y>4.),4,o);o=np.where((z>25.)&(y>-6.),4,o)
    dg=cKDTree(GORGE+np.array([0,2.,0])).query(P)[0];o=np.where((dg<6.4)&((z<-24.6)|(y<-3.)),5,o);dg=cKDTree(GORGE[7:]+np.array([0,2.3,0])).query(P)[0];o=np.where(dg<4.7,5,o);da=cKDTree(np.array(ABRIS)+np.array([0,1.5,0])).query(P)[0];o=np.where(da<4.3,5,o);o=np.where((y<-4.)&(np.hypot(x-NID[0],z-NID[2])<9.5)&(x>FOUR[0]+RF-.5),7,o)
    o=np.where((np.hypot(x-CHE[0],z-CHE[2])<3.8)&(y<-13.),7,o);o=np.where((y<-9.)&(np.hypot(x-FOUR[0],z-FOUR[2])<RF+1.5),6,o)
    o=np.where((o==2)&(y<-13.)|(o==1)&(y<-13.),6,o);return o
DEDANS=dict(taille=(3.2,2.2,3.2),creux=.36,bord=.28,triangles=96000,maille=2.0,plafond=26.,piece=26.,libre=lambda P:(frais(P)>.5)|(P[:,1]<2.6)&(P[:,1]>-1.2)&(np.abs(P[:,0])<FX)&(np.abs(P[:,2])<FZ),loin=lambda v:np.zeros(len(v),bool),lampes=[(x,y,z,f*1.25,r*.80) for x,y,z,f,r,v in LAMPES])
LUEUR_MIN=lambda P:np.full(len(P),.24)
_peau=open('outils/canyon_peau.py').read();a_='D[[0,-1]]=3;D[:,0]=3;D[:,:,[0,-1]]=3';assert _peau.count(a_)==1
exec(_peau.replace("(lit(mur0,v)>11)&(v[:,1]>30)","DEDANS['loin'](v)"))
SEMES={};VOLEE=[];MODELES={}
json.dump({'maillages':MA,'semis':SE},open('/tmp/profondeurs.json','w'));open('/tmp/profondeurs.bin','wb').write(BIN)
np.save('/tmp/profondeurs_D.npy',D);print('rangé',len(MA),'maillages',{n:e['nf'] for n,e in MA.items()},round(time.time()-t0,1))
if not os.environ.get('SANS_SCENE'):exec(open('outils/profondeurs_scene.py').read())
