"""Fabrique l'aqueduc oumé : roche creusée, pierre taillée, lumière calculée d'avance, eau, salles et objets.
Usage : python3 outils/aqueduc.py   puis   godot -s outils/vers_godot.gd -- /tmp/aqueduc.json /tmp/aqueduc.bin scenes/region/aqueduc/   (avec affichage)
Relancer ce script remplace scenes/region/aqueduc.tscn. La roche est dans aqueduc_relief.py, la maçonnerie dans aqueduc_pierre.py, le jeu dans aqueduc_jeu.py."""
import sys,os,json,math,time,copy,numpy as np;sys.path.insert(0,os.path.dirname(__file__));os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
import fast_simplification as fs,blocs,grottes_flore as FL,grottes_objets as OB,aqueduc_pierre as AP
from scipy.ndimage import distance_transform_edt as edt
from blocs import *
from maconnerie import somme,sortir,occuper
from aqueduc_relief import *
from aqueduc_relief import pierres
from aqueduc_pierre import PIERRE,OR_,LIT,LON,au_canal
C=AP.C;R=np.random.default_rng(5);t0=time.time();LAM=LAMPES
mix=lambda a,b,t:np.asarray(a)*(1-t[:,None])+np.asarray(b)*t[:,None]
def contraste(l):
    """les coins sombres deviennent vraiment sombres, le cœur des lumières ne bouge pas"""
    m=(l@np.array([.30,.50,.20]))[:,None];return l*1.32*m/(m+.52)
def bx(P,e,k=0,o=2):return C.bruit(P[:,0]+k*3.3,P[:,1],P[:,2],e,o)
def dans(P,cx,cz,rx,rz):return np.clip(1.6-((np.abs(P[:,0]-cx)/rx)**3+(np.abs(P[:,2]-cz)/rz)**3)*1.2,0,1)
citerne=lambda P:dans(P,-78,-101,26,26)
def ambiant(P,N):
    """fond de lumière : bleu-vert dans le creux, plus doux sous les puits de jour"""
    h=np.clip((P[:,1]+86)/45,0,1)[:,None];return (np.array([.17,.25,.28])*(1-h)+np.array([.29,.31,.30])*h)*1.30+citerne(P)[:,None]*np.array([.07,.20,.185])
# ---------------------------------------------------------------- couleurs
def t_roche(P,N):
    """bleu canard et bleu gris, une pointe de violet ; plus vert dans la citerne. Le sol est peint par la matière"""
    b,r=pierres(P);n=bx(P,17,7);m=bx(P,12,8);c=mix((.12,.22,.29),(.19,.27,.34),L(-.3,.3,n));c=mix(c,(.25,.24,.36),L(.12,.42,m));c=mix(c,mix((.10,.25,.27),(.16,.31,.31),L(-.3,.3,n)),citerne(P)*.8);return np.clip(c*(.80+.42*r)[:,None],0,1)
def vert_roche(P):return np.clip(.55+bx(P,9,4)*.5+L(-58,-70,P[:,1])*.4,0,1)
def t_pierre(P,N,lisse=False):
    """pierre pâle des Oumé : crème, avec de grandes zones plus rosées ou plus grises ; noircie par l'eau en bas de la citerne"""
    x,y,z=P.T;n=bx(P,11);m=bx(P,8,3);c=mix((.62,.54,.41),(.55,.49,.42),L(-.12,.12,n));c=mix(c,(.60,.47,.38),L(.18,.30,m));c=mix(c,(.49,.47,.47),L(.22,.34,-m));cit=citerne(P)
    c=mix(c,(.30,.38,.36),L(-73.3,-74.2,y)*cit*.75);c=mix(c,(.74,.70,.58),np.exp(-((y+73.35)/.35)**2)*cit*.7);return np.clip(c*(.88 if lisse else 1.),0,1)
def vert_pierre(P,N):
    """la mousse : par plaques, surtout en bas et près de l'eau"""
    y=P[:,1];return np.clip(-.12+bx(P,6,5)*.95+L(-54,-74,y)*.12,0,1)
def code(c):return np.sqrt(np.clip(c,0,4)/4)
# ---------------------------------------------------------------- volumes, puis ombres avec la maçonnerie dedans
tout=sum(PIERRE.values(),[])+[AP.lit_];o=occuper(tout,C);plein=o|(C.d>0);sd=np.clip(edt(plein)-edt(~plein),-9,6)-.0;pres=edt(~o)<4;Cl=copy.copy(C);Cl.d=np.where(pres,sd,C.d).astype('f4');print('pierre',int(o.sum()),'m3',round(time.time()-t0))
def lumiere(v,N):l=np.maximum(Cl.eclaire(v,N,LAM,ambiant,(JO,)),ambiant(v,N)*(.44+.14*N[:,1:2]));return contraste(l/(1+l*.16))
v,f=C.maille();v,f=fs.simplify(v.astype('f4'),f.astype('i4'),target_reduction=1-float(os.environ.get('TRI',84000))/len(f));v=v.astype(float);N=C.pente(v,1.7)+C.pente(v)*.4;N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
k=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);s=np.sum(k*N[f].mean(1),1);f=f if np.median(s)<0 else f[:,::-1]
# la roche cachée au cœur de la maçonnerie ne sert à rien
ii=np.clip(np.round((v[f].mean(1)-C.lo)).astype(int),1,np.array(C.n)-2);dd=edt(o);garde=dd[ii[:,0],ii[:,1],ii[:,2]]<1.6;print('roche',len(f),'jetés',int((~garde).sum()));f=f[garde]
SALLES3D=dict(q1=((-14,-62,8),(13.5,6,14)),q2=((-58,-56,8),(35,30,27)),q3=((-112,-46,8),(20.5,17,23)),q4=((-98,-58,-36),(24,13,26)),q5=((-79,-74,-102),(26,15,25)),q6=((-60,-66,-63),(12.5,11,12.5)),q7=((-35,-61,-86),(16.5,16,14.5)),q8=((-16,-53,-38),(9.5,10,50)),q9=((-37,-38,-55),(8.5,38,6.5)),q10=((-111,-70,-104),(9.5,6,7)))
cles=list(SALLES3D);cen=v[f].mean(1);qui=np.stack([np.max(np.abs(cen-np.array(c))/np.array(r),1) for c,r in SALLES3D.values()],1).argmin(1)
alb=t_roche(v,N);fin=alb*lumiere(v,N)*1.5;part=Cl.part;print('lumière roche',round(time.time()-t0),np.percentile(fin,[5,50,95,99.5]).round(3));MA_,SE={},{}
for i,n in enumerate(cles):
    ff=f[qui==i];u,inv=np.unique(ff,return_inverse=True);cr=np.maximum(np.clip(pierres(v[u])[0]/3,0,1),L(.45,.70,N[u,1]));MA_['roche_'+n]=(v[u],N[u],np.c_[code(fin[u]),np.zeros(len(u))],np.c_[np.zeros(len(u)),cr],inv.reshape(-1,3),np.c_[alb[u],part[u],vert_roche(v[u])])
FACES=[]
def pose_pierre(nom_,m,pas=1.6,use=.05,lisse=False,dorure=None):
    V,N_,F=sortir(m,pas,use,C);w=t_pierre(V,N_,lisse);c=w*lumiere(V+N_*.55,N_)*1.6;w=np.c_[np.clip(w,0,1),Cl.part,vert_pierre(V,N_)*(.0 if lisse else 1.)];u=np.zeros((len(V),2));FACES.append((V,N_,F,nom_.split("_")[-1]))
    if dorure:
        W,Q,G=sortir(somme(dorure),3.,0,C);cc=np.tile((.62,.44,.15),(len(W),1))*np.clip(lumiere(W,Q),.25,3)*1.2;F=np.r_[F,G+len(V)];V=np.r_[V,W];N_=np.r_[N_,Q];c=np.r_[c,cc];w=np.r_[w,np.c_[np.tile((.75,.55,.20,.35,0,0),(len(W),1))]];u=np.r_[u,np.c_[np.ones(len(W)),np.zeros(len(W))]]
    MA_[nom_]=(V,N_,np.c_[code(c),np.zeros(len(V))],u,F,w);print(nom_,len(F),end=' ')
for s_ in PIERRE:pose_pierre('pierre_'+s_,somme(PIERRE[s_]),dict(q2=2.3,q5=2.5,q3=2.2,q4=2.).get(s_,1.7),dorure=OR_.get(s_))
pose_pierre('lit_q4',AP.lit_,1.45,.02,True);print('\nlumière pierre',round(time.time()-t0))
# pièces mobiles : couleur et modelé seulement, la lumière vient de la matière
def piece_mobile(nom_,m,pas=1.2,teint=(1,1,1)):
    V,N_,F=sortir(m,pas,0);b=C.bruit(V[:,0]*3+5,V[:,1]*3,V[:,2]*3,3.,2);c=mix((.52,.45,.35),(.38,.34,.30),L(-.05,.05,b))*np.array(teint);MA_[nom_]=(V,N_,np.c_[c,np.zeros(len(V))],np.c_[np.zeros(len(V)),-np.ones(len(V))],F)
piece_mobile('roue',AP.roue(),2.2,(.72,.60,.50));piece_mobile('auget',AP.auget(),1.6,(.95,.80,.62));piece_mobile('rigole',AP.rigole_t());piece_mobile('radeau',AP.radeau(),1.4,(.86,.98,.92));piece_mobile('flotteur',AP.flotteur(),1.4)
def assemblage(nom_,parts,pas=1.4):
    V,N_,K,F=[],[],[],[];o_=0
    for m,c in parts:
        a,b,q=sortir(m,pas,0,pli=.7);t=C.bruit(a[:,0]*4+5,a[:,1]*4,a[:,2]*4,3.,2);V.append(a);N_.append(b);K.append(np.array(c)*(.90+.22*(t[:,None]>0)));F.append(q+o_);o_+=len(a)
    V=np.concatenate(V);MA_[nom_]=(V,np.concatenate(N_),np.c_[np.clip(np.concatenate(K),0,1),np.zeros(len(V))],np.c_[np.zeros(len(V)),-np.ones(len(V))],np.concatenate(F))
assemblage('pompe',AP.pompe())
# ---------------------------------------------------------------- l'eau qui court : des rubans. uv.x : le long, uv.y : en travers
def ruban(nom_,pts,larg,h=.0,lum=None):
    p=np.array(pts,float);t=np.gradient(p,axis=0);q=t.copy();q[:,1]=0
    for i in range(len(q)):
        if np.linalg.norm(q[i])<1e-3*np.linalg.norm(t[i])+1e-6:q[i]=q[i-1] if i else q[np.flatnonzero(np.linalg.norm(q,axis=1)>1e-3)[0]]
    q/=np.linalg.norm(q,axis=1)[:,None];c=np.stack([-q[:,2],0*q[:,0],q[:,0]],1);l=larg if hasattr(larg,'__len__') else [larg]*len(p);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];V,U,F=[],[],[];n=5
    for i in range(len(p)):
        for j in range(n):a=j/(n-1)*2-1;V.append(p[i]+c[i]*a*l[i]+np.array([0,h-.06*abs(a),0]));U.append((s[i],a*.5+.5))
    for i in range(len(p)-1):
        for j in range(n-1):a=i*n+j;F+=[(a,a+1,a+n+1),(a,a+n+1,a+n)]
    V=np.array(V);l_=lumiere(V+np.array([0,.4,0]),np.tile((0,1.,0),(len(V),1))) if lum is None else np.tile(np.array(lum,float),(len(V),1));MA_[nom_]=(V,np.tile((0,1.,0),(len(V),1)),np.c_[np.clip(l_/3,0,1),np.repeat(np.clip(np.abs(t[:,1])/(np.linalg.norm(t,axis=1)+1e-9)*1.3-.25,0,1),n)],np.array(U),np.array(F))
def parabole(a,d,v0,bas,n=9):
    """une chute : part de a dans la direction d, tombe jusqu'à bas"""
    a=np.array(a,float);T=np.sqrt(2*(a[1]-bas)/9.8);return [a+np.array([d[0]*v0*t,-4.9*t*t,d[1]*v0*t]) for t in np.linspace(0,T,n)]
E_=.34
ruban('flot_station',[(-117,-43.6,7),(-115.4,-43.9,7),(-113.6,-46,7),(-112.8,-49.6,7),(-110,-49.86,7),(-106,-49.9,5),(-105,-49.92,-2),(-105,-49.95,-9),(-105,-49.9,-13)],[1.6,1.7,1.9,2.1,2.4,2.6,1.6,1.55,1.7])
ruban('flot_canal',[au_canal(s) for s in np.arange(0,LON[-1],1.5)],2.0,E_)
ruban('flot_pont',parabole((-66.8,-49.6,8),(1,0),2.4,-82,10),1.5);ruban('flot_haut',[(-93,-49.5,8),(-80,-49.55,8),(-66.8,-49.6,8)],1.6)
ruban('flot_partiteur',[(-71.6,-69.24,-61),(-66,-69.3,-61.5),(-63.2,-69.32,-61.75),(-62.2,-69.05,-61.85),(-61.2,-69.02,-61.92),(-60.2,-69.3,-62)],[1.8,1.42,1.3,.8,.6,.5])
ruban('filet',[(-.8,.02,0),(2,.0,0),(5.1,-.02,0),(5.5,-.14,0),(5.8,-.45,0),(6.05,-1.25,0)],[.62,.62,.62,.6,.55,.6],lum=(.95,.9,.8))
ruban('jet',[(0,0,-9*t) for t in np.linspace(0,1,10)],[.45+.35*t for t in np.linspace(0,1,10)],lum=(1.,1.,.95));_j=MA_['jet'];_a=np.array([[0,-1,0],[1,0,0],[0,0,1.]]);MA_['jet']=(np.r_[_j[0],_j[0]@_a.T],np.r_[_j[1],_j[1]],np.r_[_j[2],_j[2]]*np.array([1,1,1,1.])+np.array([0,0,0,.8]),np.r_[_j[3],_j[3]],np.r_[_j[4],_j[4]+len(_j[0])])
def sortie(n_,l=1.15,plus=()):
    x,z=AP.OUV[n_];a=np.array([AP.X6,AP.Z6]);d=np.array([x,z])-a;d/=np.linalg.norm(d);return [(*(a+d*r)[:1],-70.12,(a+d*r)[1]) for r in(4.6,8.,11.6)]+list(plus)
ruban('flot_citerne',sortie('citerne',plus=[(-60,-71.2,-75),(-60,-73.3,-82)]+parabole((-60,-73.7,-84),(0,-1),2.6,-84.2,8)),1.2)
ruban('flot_roue',sortie('roue',plus=[(-49.,-70.9,-71),(-45.4,-71.9,-74.4),(-43,-73.6,-79),(-44,-73.98,-83),(-42.6,-74.4,-85.6),(-38,-74.42,-86),(-30,-74.42,-86),(-21,-74.45,-86)]),[1.15]*3+[1.3]*5+[1.65]*3)
ruban('flot_puits',sortie('puits',plus=[(-45,-69.95,-58),(-40.4,-69.98,-55.4),(-38.4,-70.0,-55)]),1.1)
# ---------------------------------------------------------------- semis
nf=N[f].mean(1);nf/=np.linalg.norm(nf,axis=1,keepdims=True);kk=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);A=np.linalg.norm(kk,axis=1)/2;P_=cen;zone_=lambda cx,cz,rx,rz:((np.abs(P_[:,0]-cx)<rx)&(np.abs(P_[:,2]-cz)<rz));plat=np.clip((nf[:,1]-.72)/.2,0,1);NO=np.clip(1-C.bruit(P_[:,0],P_[:,1]*0,P_[:,2],7.,2)*.8,0,2)
libre_=~o[np.clip(np.round(P_[:,0]-C.lo[0]).astype(int),0,C.n[0]-1),np.clip(np.round(P_[:,1]+.8-C.lo[1]).astype(int),0,C.n[1]-1),np.clip(np.round(P_[:,2]-C.lo[2]).astype(int),0,C.n[2]-1)]
def semer(nom_,plante,masque,nombre,ech,incline=0.,ecart=0.,pend=False,cellule=30.):
    w=A*masque*libre_
    if w.sum()<1:print('vide',nom_);return
    i=R.choice(len(f),nombre,p=w/w.sum());a,b=np.sqrt(R.random(nombre)),R.random(nombre);p=v[f[i,0]]*(1-a)[:,None]+v[f[i,1]]*(a*(1-b))[:,None]+v[f[i,2]]*(a*b)[:,None];n=nf[i]
    if ecart:
        g=[]
        for j in range(nombre):
            if all((p[j]-p[q])@(p[j]-p[q])>ecart*ecart for q in g[-400:]):g.append(j)
        p,n=p[g],n[g]
    ax=n*incline+np.array([0,1,0.])*(1-incline);ax/=np.linalg.norm(ax,axis=1,keepdims=True);q=R.random(len(p))*6.283;t=np.stack([np.cos(q),0*q,np.sin(q)],1);t-=ax*np.sum(t*ax,1)[:,None];t/=np.linalg.norm(t,axis=1)[:,None];b_=np.cross(ax,t);e=R.uniform(*ech,len(p))[:,None]
    l=Cl.eclaire(p+n*.3,np.tile((0,1.,0),(len(p),1))*.6+n*.4,LAM,ambiant);l=contraste(l/(1+l*.12));T_=np.c_[t*e,ax*e,b_*e,p-ax*.03*e,np.clip(l/3,0,1),R.random(len(p))]
    for cl in np.unique(np.floor(p[:,[0,2]]/cellule),axis=0):j=np.all(np.floor(p[:,[0,2]]/cellule)==cl,1);SE['%s_%d_%d'%(nom_,*[int(a)+20 for a in cl])]=(plante,T_[j])
    print(nom_,len(p),end=' ')
semer('mousseC','mousse',plat*zone_(-78,-101,25,24)*NO,240,(.9,1.8),.6);semer('roseauC','roseau',plat*zone_(-78,-101,24,23)*np.clip(NO-.7,0,1),90,(1.1,2.1),.1,.7);semer('lanterneC','lanterne',zone_(-78,-101,24,23)*(nf[:,1]<-.7)*(P_[:,1]>-68),26,(1.2,2.6),0,3.,True)
semer('fougereG','fougere',plat*zone_(-15.5,-46,9,16)*(P_[:,1]<-58),90,(.8,1.5),.25,.7);semer('mousseG','mousse',plat*zone_(-15.5,-46,9,16)*(P_[:,1]<-58),120,(.8,1.5),.6);semer('champiG','champi',(nf[:,1]>.3)*(zone_(-17,-46,8,48)*(P_[:,1]>-60)+zone_(-34,-86,13,13)*NO)*np.clip(NO-.6,0,1),110,(.8,1.7),.5,.8)
semer('champiH','champi',(nf[:,1]>.2)*zone_(-58,8,34,26)*np.clip(NO-.8,0,1),120,(1.,2.4),.6,1.);semer('lanterneH','lanterne',zone_(-58,8,32,24)*(nf[:,1]<-.7),30,(1.4,3.),0,3.5,True);semer('mousseS','mousse',plat*zone_(-120,8,12,20),60,(.8,1.6),.6);semer('champiD','champi',(nf[:,1]>.1)*zone_(-98,-36,20,22)*np.clip(NO-.6,0,1),60,(.8,1.6),.6,.8);print()
exec(open('outils/aqueduc_garnir.py').read())
FT={**FL.TOUT(),**OB.TOUT()};[MA_.__setitem__(n,FT[n]) for n in sorted({pl for pl,_ in SE.values()})]
os.makedirs('scenes/region/aqueduc',exist_ok=True)
for a in os.listdir('scenes/region/aqueduc'):os.remove('scenes/region/aqueduc/'+a)
exec(open('outils/percer.py').read().split('if __name__')[0]);percer(MA_,SE,'aqueduc')
J=dict(maillages={},semis={})
with open('/tmp/aqueduc.bin','wb') as h:
    def ec(a,t):o_=h.tell();h.write(np.ascontiguousarray(a,dtype=t).tobytes());return o_
    for n,(a,b,c,u,q,*w) in MA_.items():J['maillages'][n]=dict(n=len(a),nf=len(q),v=ec(a,'f4'),nr=ec(b,'f4'),c=ec(c,'f4'),u=ec(u,'f4'),f=ec(q,'i4'),**({'w':ec(w[0],'f4'),'nw':w[0].shape[1]} if w else {}))
    for n,(pl,T_) in SE.items():J['semis'][n]=dict(plante=pl,n=len(T_),d=ec(T_,'f4'))
json.dump(J,open('/tmp/aqueduc.json','w'));print('écrit',round(time.time()-t0),sum(len(m[4]) for m in MA_.values()),'triangles')
if os.environ.get('SCENE','1')=='1':exec(open('outils/aqueduc_scene.py').read())
