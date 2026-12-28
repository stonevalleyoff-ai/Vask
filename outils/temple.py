"""Fabrique le temple oumé : pierre taillée, lumière calculée d'avance, fresques, salles et objets.
Usage : python3 outils/temple.py   puis   godot -s outils/vers_godot.gd -- /tmp/temple.json /tmp/temple.bin scenes/region/temple/   (avec affichage)
Relancer ce script remplace scenes/region/temple.tscn. La maçonnerie est dans temple_pierre.py, les objets semés dans temple_garnir.py, le jeu dans temple_jeu.py."""
import sys,os,json,math,time,copy,numpy as np;sys.path.insert(0,os.path.dirname(__file__));os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
import fast_simplification as fs,blocs,grottes_flore as FL,grottes_objets as OB,temple_objets as TO,temple_pierre as TP
from scipy.ndimage import distance_transform_edt as edt
from blocs import *
from maconnerie import *
from maconnerie import casse
from temple_pierre import *
C=TP.C;R=np.random.default_rng(9);t0=time.time()
mix=lambda a,b,t:np.asarray(a)*(1-t[:,None])+np.asarray(b)*t[:,None]
def contraste(l):m=(l@np.array([.30,.50,.20]))[:,None];return l*1.32*m/(m+.52)
def code(c):return np.sqrt(np.clip(c,0,4)/4)
def bx(P,e,k=0,o=2):return C.bruit(P[:,0]+k*3.3,P[:,1],P[:,2],e,o)
# ---------------------------------------------------------------- lampes : place, couleur, portée, force, douceur. JO : le jour de la grande porte, qui n'entre que quand elle est ouverte
OR,JO,SO,TQ,BL,RO_=(1.,.70,.32),(1.,.90,.70),(1.,.91,.72),(.30,.92,.86),(.38,.56,1.),(1.,.42,.26)
LAM=[((-120.6,-68.2,-104),OR,13,1.9,.6),((-130.5,-66.4,-104),OR,17,2.6,.6),((-148.5,-66.2,-104),OR,18,2.8,.6),((-157.5,-66.4,-93.6),OR,15,2.6,.6),((-139.5,-66.4,-92.5),OR,14,1.9,.6),((-139.5,-66.6,-115.5),OR,16,2.4,.6),((-157.5,-66.6,-115.5),TQ,14,1.5,.6),((-130.5,-66.6,-115.5),OR,12,1.3,.6),((-172,-70.6,-88.6),OR,11,2.2,.7),((-172.6,-71,-98.4),TQ,9,1.7,.8),
 ((-139.5,-67.4,-127),OR,11,1.8,.6),((X4,-49.5,Z4),SO,34,8.6,.35),((X4,-67.4,Z4),TQ,16,2.3,.7),*[((X4+8.2*np.cos(a),-67.2,Z4+8.2*np.sin(a)),OR,9,1.5,.6) for a in NICHES],((X4,-67.6,-153.4),OR,10,1.7,.6),((-139.6,-67.6,-162.6),OR,7,1.5,.7),((-153.8,-68,Z4),OR,8,1.3,.6),
 *[((XA,y,ZA),c,11,1.9,.6) for y,c in((-66,TQ),(-57,OR),(-47,TQ),(-37,OR),(-27,TQ),(-14,OR))],
 *[((x,-8.0,Z3),OR,15,2.7,.6) for x in(-154.5,-136.7,-117.6)],*[((x,-9.4,Z3),RO_,12,2.1,.6) for x in(-145.4,-128.)],((-145,-24.6,Z3),TQ,15,2.2,.6),((-128,-24.6,Z3),TQ,15,2.2,.6),((-136.7,-18.9,-151.4),OR,7,1.4,.7),
 ((XG,-1.4,ZG_),SO,30,6.8,.4),*[((XG+9.6*np.cos(a),-11,ZG_+9.6*np.sin(a)),c,13,1.9,.6) for a,c in((.79,OR),(2.36,OR),(3.93,OR),(5.5,OR))],((XG,Y3+2,ZG_),TQ,13,1.5,.7),((-110,-13.2,Z3),OR,9,1.3,.6),
 *[((XS+3.4*np.cos(a),y,ZS+3.4*np.sin(a)),c,10,1.9,.6) for a,y,c in((1.57,-12.6,OR),(-.6,-10,TQ),(3.4,-6,OR),(.8,-3,TQ),(-1.6,.6,OR),(3.0,4.2,OR))],((-129.6,3.4,-157.8),OR,10,1.6,.6),
 ((-111.5,7.5,-112),JO,68,13.,.3),((-128,9.5,-112),JO,46,7.,.5),((-140,24,-112),SO,30,2.6,.5),((X1,17.5,-128),SO,34,3.6,.55),((X1,5.6,-126),TQ,17,1.1,.7),*[((x,6.6,z),OR,12,1.7,.6) for x in(-153,-127) for z in(-131.4,-141.4)],((-154,4.6,-112),OR,10,1.5,.6),((X1,13.6,-144.6),OR,14,1.7,.6),((-153.6,13.4,-131),OR,13,1.3,.6),((-126.4,13.4,-131),OR,13,1.3,.6),((-154,10.6,-105.4),OR,12,1.5,.6),((-138,4.2,-105),OR,11,1.2,.6),((-161.6,2.8,-112),OR,8,1.4,.6),
 *[((x,Y6+5.4,Z6),OR,13,2.5,.6) for x in(-151.6,-140,-128.4)],((X1,16,-174),BL,30,3.6,.6),((X1,2,-176),TQ,24,2.4,.6),((X1,Y6+3,-181.6),OR,9,1.8,.6),
 ((-116,14.6,Z7),TQ,15,2.6,.6),((-106,14.6,Z7),BL,15,2.6,.6),((-100.4,12.4,Z7),OR,6,1.6,.7)]
cave=lambda P:np.clip((-58.5-P[:,1])/3,0,1)*np.clip((P[:,2]+130)/4,0,1)
def ambiant(P,N):
    c=np.tile((.27,.28,.33),(len(P),1))*1.05;h=cave(P)[:,None];c=c*(1-h)+np.array([.20,.20,.25])*h;hall=dans_boite(P,(-161,-119),(-1,29),(-149,-101))[:,None];return c+hall*np.array([.06,.06,.05])
def dans_boite(P,x,y,z,b=2.):
    d=np.max(np.stack([np.maximum(a[0]-P[:,i],P[:,i]-a[1]) for i,a in enumerate((x,y,z))],1),1);return np.clip(-d/b+.5,0,1)
# ---------------------------------------------------------------- couleurs
def t_pierre(P,N):
    """pierre pâle du temple : crème doré, mieux tenue que celle de l'aqueduc ; plus brune au cellier, plus rosée au grand hall"""
    n=bx(P,13);m=bx(P,9,3);c=mix((.66,.57,.43),(.60,.52,.42),L(-.12,.12,n));c=mix(c,(.64,.50,.40),L(.16,.30,m));c=mix(c,(.54,.51,.50),L(.24,.36,-m));h=cave(P);c=mix(c,c*np.array([.80,.72,.66]),h);return np.clip(c,0,1)
def t_nuit(P,N):n=bx(P,8,5);return mix((.10,.17,.32),(.13,.23,.38),L(-.1,.1,n))
def t_roche(P,N):n=bx(P,8,7);m=bx(P,6,8);c=mix((.14,.22,.30),(.21,.27,.34),L(-.3,.3,n));return mix(c,(.27,.24,.34),L(.12,.42,m))
# ---------------------------------------------------------------- volumes, puis ombres
air=occuper([AIR],C);C.d=np.clip(edt(~air)-edt(air),-9,6).astype('f4')
# le boyau des pirates, dans la roche : ils ont percé le mur du cellier par derrière
C.boite_vide((-166.2,-158),(-73.,-68.2),(-97.,-88.2),0,.4);C.galerie([(-161.6,-73,-92.6),(-168,-73,-91.4),(-173.6,-72.8,-87.4)],[2.3,2.4,3.1],.5,1.2);C.salle((-174.4,-71.6,-86.4),(5.2,4.0,4.),-73,.6,6.,2.4);C.boite_vide((-173.8,-171.4),(-73,-71.5),(-97,-88.6),.05,.4);C.salle((-172.8,-72.2,-99),(3.6,3.,3.),-73,.4,5.,2.4)
tout=sum(PIERRE.values(),[])+sum(NUIT.values(),[]);o=occuper(tout,C);plein=o|(C.d>0);Cl=copy.copy(C);Cl.d=np.clip(edt(plein)-edt(~plein),-9,6).astype('f4');print('pierre',int(o.sum()),'m3',round(time.time()-t0))
def lumiere(v,N):l=np.maximum(Cl.eclaire(v,N,LAM,ambiant,(JO,)),ambiant(v,N)*(.46+.16*N[:,1:2]));return contraste(l/(1+l*.16))
cles=['t5','t4','t0','t3','t11','t12','t1','t6','t7'];MA_,SE,FACES={},{},[]
def pose_pierre(s,pas):
    P=[(somme(PIERRE[s]),t_pierre,pas,dict(t5=.045,t3=.012).get(s,0.),0.)]
    if s in NUIT:P.append((somme(NUIT[s]),t_nuit,pas,0,0.))
    if s in OR_:P.append((somme(OR_[s]),None,3.,0,1.))
    V_,N__,K,U,F_,W=[],[],[],[],[],[];b=0
    for m,t,p_,use,dor in P:
        V,N_,F=sortir(m,p_,use,C if not dor else None)
        if dor:w=np.tile((.75,.55,.20),(len(V),1));l=np.clip(lumiere(V,N_)*.85,.22,1.45);part=np.tile((.35,0.),(len(V),1));l=l*.62/.75
        else:w=t(V,N_);l=lumiere(V+N_*.55,N_)*1.6;part=Cl.part;FACES.append((V,N_,F,s)) if t is t_pierre else None
        vert=np.clip(-.30+bx(V,5,5)*.9+L(-66,-73,V[:,1])*.30,0,1)*(t is t_pierre)*cave(V) if not dor else np.zeros(len(V))
        V_.append(V);N__.append(N_);K.append(np.c_[code(w*l),np.zeros(len(V))]);U.append(np.c_[np.full(len(V),dor),np.zeros(len(V))]);F_.append(F+b);W.append(np.c_[np.clip(w,0,1),part,vert]);b+=len(V)
    MA_['pierre_'+s]=tuple(np.concatenate(a) for a in(V_,N__,K,U,F_,W));print(s,b,sum(len(f) for f in F_),end=' | ')
for s_,p_ in dict(t5=1.9,t4=1.9,t0=2.2,t3=2.0,t11=2.0,t12=1.8,t1=2.4,t6=2.0,t7=2.0).items():pose_pierre(s_,p_)
print('\nlumière pierre',round(time.time()-t0))
# la roche du boyau
sl=tuple(slice(*(int(q-C.lo[i]) for q in b)) for i,b in enumerate(((-184,-157.4),(-78,-62),(-106,-80))));q=np.minimum(C.d[sl],6).copy();q[0]=q[-1]=3;q[:,0]=q[:,-1]=3;q[:,:,0]=q[:,:,-1]=3
from skimage.measure import marching_cubes
v,f,_,_=marching_cubes(q,0);v=v+np.array([-184,-78,-106.]);v,f=fs.simplify(v.astype('f4'),f.astype('i4'),target_reduction=.62);v=v.astype(float);cen=v[f].mean(1);dd=edt(o);ii=np.clip(np.round(cen-C.lo).astype(int),1,np.array(C.n)-2);f=f[(dd[ii[:,0],ii[:,1],ii[:,2]]<1.2)&(cen[:,0]<-163.2)]
u,inv=np.unique(f,return_inverse=True);v=v[u];f=inv.reshape(-1,3);N=C.pente(v,1.5);k=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);f=f if np.median(np.sum(k*N[f].mean(1),1))<0 else f[:,::-1]
a_=t_roche(v,N);fin=a_*lumiere(v,N)*1.5;MA_['roche_t5']=(v,N,np.c_[code(fin),np.zeros(len(v))],np.c_[np.zeros(len(v)),np.full(len(v),.9)],f,np.c_[a_,Cl.part,np.full(len(v),.7)]);print('roche',len(f))
# ---------------------------------------------------------------- les fresques : une image par panneau, éclairée par point
for i,(x,s) in enumerate(CADRES):
    z=Z6-s*(6.-.02);n=9;g=[(x+u*2.5*s,Y6+3.2+w*1.85) for w in np.linspace(1,-1,n) for u in np.linspace(-1,1,n)]
    V=np.array([(a,b,z) for a,b in g]);N_=np.tile((0,0,float(s)),(len(V),1));l=lumiere(V+N_*.5,N_)*1.6;F=[]
    for a in range(n-1):
        for b in range(n-1):q=a*n+b;F+=[(q,q+1,q+n),(q+1,q+n+1,q+n)]
    MA_[f'fresque_{i+1}']=(V,N_,np.c_[code(l),np.zeros(len(V))],np.array([(u,w) for w in np.linspace(0,1,n) for u in np.linspace(0,1,n)]),np.array(F))
# ---------------------------------------------------------------- pièces mobiles : couleur et modelé seulement
CREME,CREME2,NUIT_C,OR_C=np.array((.62,.54,.41)),np.array((.52,.45,.36)),np.array((.12,.20,.36)),np.array((.80,.56,.20))
def assemblage(nom_,parts,pas=1.4,pli=.7):
    V,N_,K,F=[],[],[],[];o_=0
    for p in parts:
        m,c=p[:2];lu=p[2] if len(p)>2 else 0.;a,b,q=sortir(m,pas,0,pli=pli);t=C.bruit(a[:,0]*4+5,a[:,1]*4,a[:,2]*4,3.,2);V.append(a);N_.append(b);K.append(np.c_[np.clip(np.array(c)*(.93+.15*(t[:,None]>0)),0,1),np.full(len(a),lu)]);F.append(q+o_);o_+=len(a)
    V=np.concatenate(V);MA_[nom_]=(V,np.concatenate(N_),np.concatenate(K),np.c_[np.zeros(len(V)),-np.ones(len(V))],np.concatenate(F))
exec(open('outils/temple_pieces.py').read())
exec(open('outils/temple_garnir.py').read())
FT={**FL.TOUT(),**OB.TOUT(),**TO.TOUT()};[MA_.__setitem__(n,FT[n]) for n in sorted({pl for pl,_ in SE.values()})]
os.makedirs('scenes/region/temple',exist_ok=True)
for a in os.listdir('scenes/region/temple'):os.remove('scenes/region/temple/'+a)
exec(open('outils/percer.py').read().split('if __name__')[0]);percer(MA_,SE,'temple')
J=dict(maillages={},semis={})
with open('/tmp/temple.bin','wb') as h:
    def ec(a,t):o_=h.tell();h.write(np.ascontiguousarray(a,dtype=t).tobytes());return o_
    for n,(a,b,c,u,q,*w) in MA_.items():J['maillages'][n]=dict(n=len(a),nf=len(q),v=ec(a,'f4'),nr=ec(b,'f4'),c=ec(c,'f4'),u=ec(u,'f4'),f=ec(q,'i4'),**({'w':ec(w[0],'f4'),'nw':w[0].shape[1]} if w else {}))
    for n,(pl,T_) in SE.items():J['semis'][n]=dict(plante=pl,n=len(T_),d=ec(T_,'f4'))
json.dump(J,open('/tmp/temple.json','w'));print('écrit',round(time.time()-t0),sum(len(m[4]) for m in MA_.values()),'triangles')
if os.environ.get('SCENE','1')=='1':exec(open('outils/temple_scene.py').read())
