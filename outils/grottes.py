"""Fabrique les grottes sous le verre : relief sculpté, lumière calculée d'avance, plantes, salles et objets.
Usage : python3 outils/grottes.py   puis   godot --headless -s outils/vers_godot.gd -- /tmp/grottes.json /tmp/grottes.bin scenes/region/grottes/
Attention : relancer ce script remplace scenes/region/grottes.tscn. La forme est dans grottes_relief.py, les plantes dans grottes_flore.py."""
import sys,os,json,math,time,numpy as np;sys.path.insert(0,os.path.dirname(__file__));os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
import fast_simplification as fs,blocs,grottes_relief as GR,grottes_flore as FL
from blocs import *
C=GR.C;R=np.random.default_rng(21);t0=time.time();L=GR.L
GR.creuser();GR.remplir();GR.os();GR.styliser()
import grottes_objets as OB
# ---------------------------------------------------------------- parasols : x, z, hauteur du chapeau, rayon, teinte, rebond (mètres gagnés, 0 = on s'y pose)
CY,TU,MA='cy','tu','ma';TEINTE=dict(cy=GR.CY,tu=GR.TU,ma=GR.MA)
PARA=[(253,-91,-64.4,3.0,TU,0),(262,-101,-66.6,2.1,MA,9.2),(256,-108,-59.6,4.4,CY,0),(248,-115,-58.,2.7,MA,9.),(239,-109,-51.6,4.2,TU,0),(230.5,-115.5,-50.,3.6,CY,0),(235.5,-125,-47.4,2.5,MA,12.8),(272,-91,-65.2,2.4,MA,8.4),(279,-97.2,-59.4,2.3,MA,8.6),
 (222,-103,-58.,4.6,TU,0),(231,-86,-61.,3.8,CY,0),(244,-78,-56.,5.2,TU,0),(216,-88,-55.,3.2,CY,0),(270,-108,-57.5,3.4,TU,0),(212,-116,-54.,3.6,TU,0),(262,-132,-60.5,3.2,CY,0),(240,-95,-65.8,1.5,CY,0),
 (192,-100,-60.6,2.7,MA,6.4),(184,-104.6,-59.1,2.6,MA,6.6),(175.5,-97,-57.1,2.6,MA,8.8),(167.5,-101.5,-54.8,2.6,MA,7.2),(206,-62.8,-78.6,1.6,MA,18.6),(181,-100.5,-51.2,1.9,MA,13.4),(80,-24.5,-62.6,1.6,TU,0),(300,-70,-62.2,1.8,TU,0)]
LAM=list(GR.LAMPES);DU_JOUR=(GR.JOUR,(.75,.88,1.),(.60,.78,1.))
for x,z,y,r,c,b in PARA:LAM.append(((x,y-.75-r*.12,z),TEINTE[c],7+r*4.2,1.1+r*.42,.7))
# grands cristaux du jardin (x, z, taille, couleur, penchant) : chacun colore la roche autour de lui
GEANTS=[(259.5,-137.,7.4,'rose',(.25,.35)),(211.5,-133.,6.2,'mauve',(.35,.10)),(249.5,-68.5,6.8,'mauve',(.0,-.30)),(210.5,-81.5,5.8,'rose',(.35,-.15)),(286.5,-125.,6.0,'bleu',(-.30,.25)),(284.5,-83.,5.4,'rose',(-.3,-.2))]
GEANTS+=[(189.5,-93.,8.5,'bleu',(.05,-.25)),(180.5,-110.,7.5,'mauve',(.0,.30)),(171.5,-108.5,9.,'bleu',(.15,.20)),(196.5,-108.,6.5,'bleu',(-.25,.15)),(178,-91.,7.,'bleu',(-.1,-.3)),(163.5,-97,6.,'mauve',(.3,.0))]
GEANTS=[(x,C.sol(x,z,-50 if x>204 else -70),z,e,c,p) for x,z,e,c,p in GEANTS]
for x,y,z,e,c,p in GEANTS:LAM.append(((x-p[0]*4,y+e*.75,z-p[1]*4),dict(rose=(1.,.30,.70),mauve=(.62,.36,1.),bleu=(.25,.62,1.))[c],11+e*1.6,3.0,.7))
AMB=dict()
def ambiant(P,N):
    """fond de lumière : bleu nuit, plus chaud vers les ouvertures du jardin et de la grande caverne"""
    h=np.clip((P[:,1]+66)/40,0,1)[:,None];base=np.array([.17,.22,.30])*(1-h)+np.array([.17,.25,.27])*h
    j=np.exp(-(((P[:,0]-246)/52)**2+((P[:,2]+104)/44)**2)**2)[:,None];c=np.exp(-(((P[:,0]-100)/60)**2+((P[:,2]+86)/44)**2)**2)[:,None];return base*.80+j*np.array([.02,.07,.055])+c*np.array([.08,.11,.105])
def contraste(l):
    """les coins sombres deviennent vraiment sombres, le cœur des lumières ne bouge pas"""
    m=(l@np.array([.30,.50,.20]))[:,None];return l*1.32*m/(m+.52)
def bx(P,e,k=0,o=2):return C.bruit(P[:,0]+k*3.3,P[:,1],P[:,2],e,o)
mix=lambda a,b,t:np.asarray(a)*(1-t[:,None])+np.asarray(b)*t[:,None]
def dans(P,cx,cz,rx,rz):return np.clip(1.6-((np.abs(P[:,0]-cx)/rx)**3+(np.abs(P[:,2]-cz)/rz)**3)*1.2,0,1)
# la pierre de chaque salle : ton sombre, ton clair, ton d'accent. Le sol, lui, est peint par la matière (MATIERES, dans grottes_scene.py)
SALLES3D=dict(g1=((322,-52,-158),(30,30,27)),g2=((246,-52,-104),(48,30,40)),g3=((311,-60,-84),(22,12,26)),g4=((181,-60,-100),(29,28,14)),g5=((196,-66,-60),(16,18,18)),g6=((100,-48,-86),(56,34,40)),g7=((112,-52,-150),(26,16,18)),g8=((78,-60,-34),(22,9,13)),g9=((18,-54,-90),(27,18,24)),g10=((16,-46,-10),(14,36,40)),g11=((23,-54,-142),(30,20,40)))
cles=list(SALLES3D)
TONS=dict(g1=((.16,.24,.34),(.25,.30,.39),(.31,.27,.33)),g3=((.21,.20,.26),(.29,.26,.29),(.34,.25,.21)),g5=((.21,.22,.32),(.29,.27,.35),(.38,.28,.24)),g6=((.12,.22,.33),(.19,.27,.37),(.12,.31,.34)),g7=((.16,.19,.36),(.23,.24,.41),(.19,.29,.42)),
 g8=((.26,.22,.27),(.33,.27,.29),(.42,.28,.20)),g9=((.18,.17,.38),(.26,.22,.45),(.13,.24,.45)),g10=((.18,.25,.34),(.26,.29,.38),(.30,.27,.32)),g11=((.11,.21,.37),(.17,.27,.43),(.22,.21,.42)))
def salles_de(P):
    """à quelle salle appartient chaque point : la plus proche, la distance à la frontière, et un mélange doux des voisines"""
    d=np.stack([np.max(np.abs(P-np.array(c))/np.array(r),1) for c,r in SALLES3D.values()],1);o=np.sort(d,1);w=np.exp(-(d-o[:,:1])*14);return d.argmin(1),o[:,1]-o[:,0],w/w.sum(1,keepdims=True)
def teinte(P,N):
    """couleur de la roche, brillance du verre du plafond, veine dorée"""
    x,y,z=P.T;n=bx(P,7);b=bx(P,2.2,1);st=np.sin(y*1.15+bx(P,14,2)*2.6)*.5+.5
    c=mix((.105,.165,.215),(.20,.17,.27),L(-.6,.7,n));c=mix(c,(.24,.31,.34),st*.34);c=c*(1+.20*b[:,None])
    chaud=dans(P,322,-158,34,30)+dans(P,196,-62,18,18)+dans(P,311,-78,24,22)*.8;c=mix(c,(.36,.25,.20),np.clip(chaud,0,1)*.6)
    an=dans(P,22,-148,28,26);c=mix(c,(.17,.22,.33),an*.55);c=mix(c,(.40,.44,.56),an*L(.72,.96,np.sin(y*.9+bx(P,9,6)*3.2)*.5+.5)*.45)
    haut=L(.45,.80,N[:,1]);sable=np.array([.60,.44,.30]);sol=np.tile((.27,.25,.27),(len(P),1));sol=mix(sol,sable,np.clip(chaud,0,1))
    mou=np.clip(dans(P,246,-104,52,44)+dans(P,84,-34,20,17)*.9+dans(P,100,-86,58,42)*.45*L(-.2,.6,n),0,1);sol=mix(sol,(.085,.20,.175),mou*.9);sol=mix(sol,(.17,.30,.19),mou*L(.1,1.2,b)*.7);sol=mix(sol,(.22,.19,.20),mou*L(.3,1.4,-b)*.6)
    sol=mix(sol,(.23,.245,.31),an*.85);sol=mix(sol,(.16,.15,.22),an*L(.25,1.3,b)*.7)
    # le sentier usé de la harde
    d=np.min(np.linalg.norm(P[:,None,[0,2]]-CHEMIN[None,::3],axis=2),1) if len(P)<400000 else 9;sol=mix(sol,(.42,.35,.27),L(3.4,1.4,d+b*.6)*L(-56.,-58.5,y)*.85)
    c=mix(c,sol,haut);c=mix(c,(.10,.30,.22),mou*L(.05,.45,N[:,1])*.5*(1-haut))
    os_=dans(P,113,-150,27,14)*L(-59.2,-58.4,y)*L(-.4,-1.4,((np.abs(z+150)-13.2)))*L(74,77,x)*(y<-41.5)*(np.hypot((y+46),0)<20);os_=np.where(PROCHE_OS(P)<.9,1,0);c=mix(c,(.68,.61,.47),os_*1.);c=mix(c,(.36,.30,.24),os_*L(.2,1.,b)*.6)
    rc=np.where(PROCHE_RACINE(P)<.9,1.,0);c=mix(c,(.30,.17,.14),rc*.95);c=mix(c,(.46,.26,.17),rc*L(.1,1.,st))
    verre=L(-.25,-.6,N[:,1])*np.maximum(L(-37,-31,y)*dans(P,246,-104,48,40),np.maximum(L(-36,-30,y)*dans(P,322,-158,26,24)*.5,L(-26,-20,y)*dans(P,100,-86,50,36)*.55))
    veine=np.exp(-(np.abs(bx(P,11,5))/.045)**2)*L(.55,.2,np.abs(N[:,1]))*np.clip(dans(P,18,-92,34,30)+dans(P,14,5,20,22)+(x<34)*(z>-76)*1.,0,1)
    # le jardin, en aplats francs : de grandes zones de pierre bleue, violette et turquoise, des mousses vives, des racines orange
    J_=np.where((np.abs(x-248)<50)&(np.abs(z+104)<43),np.clip(GR.au_jardin(P)*3,0,1),0.);G_=np.where((x>145)&(x<213)&(np.abs(z+100)<21),1.,0.)*(1-J_);J_=np.maximum(J_,G_);i=np.flatnonzero(J_>0);p=P[i];b_,r_=GR.pierres(p);g1=bx(p,19,7);g2_=bx(p,14,8);n1=N[i,1]
    f=mix((.13,.25,.36),(.25,.20,.36),L(-.25,.25,g1+(p[:,1]+50)*.018));f=mix(f,(.11,.33,.35),L(.10,.45,g2_-(p[:,1]+56)*.03));f=f*(.80+.42*r_)[:,None]
    # la galerie : pierre bleu nuit en bas, bleu gris en haut, rien de vert dans la fosse
    gb=mix((.12,.20,.31),(.17,.24,.32),L(-80,-46,p[:,1]+g1*8));gb=mix(gb,(.24,.21,.35),L(.05,.4,g2_));gb=gb*(.80+.42*r_)[:,None];f=mix(f,gb,G_[i])
    s_=mix((.12,.31,.23),(.20,.41,.22),L(-.1,.1,bx(p,9,9)));f=mix(f,s_,L(.50,.72,n1)*.6*L(-72,-66,p[:,1]))       # la mousse et la terre sont peintes par la matière
    f=np.where((rc[i]>0)[:,None],mix((.42,.19,.14),(.72,.42,.22),L(-66,-50,p[:,1])*L(-24,-34,p[:,1])),f);c[i]=mix(c[i],f,J_[i])
    # les autres salles, dans le même dessin
    global CREUX,BOIS,VERT,VEINE;q,bord,w=salles_de(P);X=1-np.maximum(J_,0);i2=np.flatnonzero(X>0);p=P[i2];b2,r2=GR.pierres(p);h1=bx(p,17,7);h2=bx(p,12,8);f2=np.zeros((len(p),3))
    for k,(n_,t_) in enumerate(TONS.items()):
        ww=w[i2,cles.index(n_)][:,None];z_=mix(mix(t_[0],t_[1],L(-.3,.3,h1)),t_[2],L(.12,.42,h2));f2+=ww*z_
    ww=w[i2][:,[cles.index('g2'),cles.index('g4')]].sum(1)[:,None];f2+=ww*mix((.13,.25,.36),(.24,.21,.36),L(-.25,.25,h1));f2=f2*(.80+.42*r2)[:,None]
    ch=np.min(np.linalg.norm(p[:,None,[0,2]]-CHEMIN[None,::3],axis=2),1);ici=(q[i2]==cles.index('g6'))*L(4.0,2.4,ch+h2*.7)*(p[:,1]<-55)*(N[i2,1]>.6);f2=mix(f2,(.36,.28,.20),ici)      # la piste de la harde, tassée
    src=np.hypot((p[:,0]-80)/1.15,p[:,2]+31);f2=mix(f2,(.60,.36,.19),(q[i2]==cles.index('g8'))*L(13,8.5,src+h2*1.5));os2=(os_[i2]>.5);f2=np.where(os2[:,None],mix((.54,.46,.35),(.72,.64,.49),L(-.35,.25,bx(p,3.4,3))),f2)
    ra=rc[i2]>0;f2=np.where(ra[:,None],mix((.42,.19,.14),(.72,.42,.22),L(-68,-50,p[:,1])),f2);c[i2]=mix(c[i2],f2,X[i2])
    VERT=np.where(G_>0,L(-70,-64,y)*L(-47,-51,y),L(-35,-40,y));fi=FIBRES(P)*.5+.5;BOIS=(rc>0)*1.;CREUX=np.ones(len(P));CREUX[i2]=np.where(os2,1.,np.maximum(np.clip(b2/3,0,1),L(.45,.70,N[i2,1])));CREUX[i]=np.where(J_[i]>.5,np.maximum(np.clip(b_/3,0,1),L(.45,.70,n1)),CREUX[i])
    v2=L(.02,.10,bord)*(1-(os_>.5));v2[i2]*=1-ici;VERT=np.where(J_>.5,VERT,v2);VEINE=np.where((rc>0)|(os_>.5),0.,np.clip(dans(P,18,-92,34,30)+dans(P,14,5,20,22)+(x<34)*(z>-76)*1.+dans(P,-4,5,10,12),0,1))*(1-J_)*L(.55,.25,np.abs(N[:,1])-.3);CREUX=np.where(rc>0,fi[:,0],CREUX);VERT=np.where(rc>0,fi[:,1],VERT)
    return np.clip(c,0,1),verre,veine
def proche(seg):
    seg=[(np.array(a,float),np.array(b,float),ra,rb) for a,b,ra,rb in seg]
    def f(P):
        m=np.full(len(P),99.)
        for a,b,ra,rb in seg:
            i=np.flatnonzero(np.all((P>np.minimum(a,b)-4)&(P<np.maximum(a,b)+4),1))
            if len(i):d=b-a;t=np.clip((P[i]-a)@d/(d@d+1e-9),0,1);m[i]=np.minimum(m[i],np.linalg.norm(P[i]-a-t[:,None]*d,axis=1)-(ra+(rb-ra)*t))
        return m
    return f
def fibres(seg):
    """tour de la racine en chaque point (cosinus, sinus) : les fibres du bois suivent la racine, même couchée"""
    seg=[(np.array(a,float),np.array(b,float),ra,rb) for a,b,ra,rb in seg]
    def f(P):
        m=np.full(len(P),99.);o=np.zeros((len(P),2));o[:,0]=1.
        for a,b,ra,rb in seg:
            i=np.flatnonzero(np.all((P>np.minimum(a,b)-5)&(P<np.maximum(a,b)+5),1))
            if not len(i):continue
            d=b-a;t=np.clip((P[i]-a)@d/(d@d+1e-9),0,1);v=P[i]-a-t[:,None]*d;l=np.linalg.norm(v,axis=1);e=l-(ra+(rb-ra)*t);u=d/np.linalg.norm(d);x=np.array([.31,.22,.92])-u*(u@np.array([.31,.22,.92]));x/=np.linalg.norm(x);y=np.cross(u,x);k=np.flatnonzero(e<m[i]);j=i[k];m[j]=e[k];o[j]=np.stack([v[k]@x,v[k]@y],1)/(l[k,None]+1e-6)
        return o
    return f
# le chemin de la harde, dans la grande caverne : une boucle entre les piliers et les corniches
PTS=GR.HARDE
def boucle(p,n=12):
    q=np.vstack([p[-1],p,p[:2]]);o=[]
    for i in range(1,len(p)+1):
        for t in np.arange(n)/n:a,b,c,d=q[i-1:i+3];o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o)
CHEMIN=boucle(PTS)
# les racines et les os gardent leur trace, pour la couleur
SEG_R,SEG_O=[],[]
_r=C.racine
def suit(l):
    def g(pts,r,*a,**k):
        rr=r if isinstance(r,(list,tuple)) else [r]*len(pts);l.extend([(pts[i],pts[i+1],rr[i],rr[i+1]) for i in range(len(pts)-1)])
    return g
D=C.d.copy();SOL=C.sol;_p=C.pendentif;C.pendentif=lambda *a:None
C.racine=lambda pts,r,k=.8,rug=.12,plat=None:suit(SEG_R)(pts,r) if max(r if isinstance(r,(list,tuple)) else [r])<(4.4 if 143<pts[0][0]<290 and (pts[0][1]>-45 or pts[0][1]<-85) else 3.1) and pts[0][1]>-88.5 and (pts[0][0]>140) else None
np.random.seed(0);GR.remplir();C.racine=suit(SEG_O);GR.os();C.d=D
SEG_R+=[(p[i],p[i+1],r[i],r[i+1]) for p,r in GR.RACINES for i in range(3)]
SEG_O+=[((80,-57.6,-150),(94,-55.4,-150),4.6,6.6)]
PROCHE_RACINE,PROCHE_OS,FIBRES=proche(SEG_R),proche(SEG_O),fibres(SEG_R)
# ---------------------------------------------------------------- maillage, allégé puis éclairé
v,f=C.maille();v,f=fs.simplify(v.astype('f4'),f.astype('i4'),target_reduction=1-float(os.environ.get('TRI',230000))/len(f));v=v.astype(float);N=C.pente(v);J0=(PROCHE_OS(v)>.9)[:,None]*1.;N=N*(1-J0)+C.pente(v,1.7)*J0;N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9      # normales plus rondes dans les salles dessinées
k=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);s=np.sum(k*N[f].mean(1),1);f=f if np.median(s)<0 else f[:,::-1]    # Godot : face visible dans le sens horaire
print('maillage',len(v),len(f),round(time.time()-t0))
col,verre,veine=teinte(v,N);lum=C.eclaire(v,N,LAM,ambiant,DU_JOUR);part=C.part;lum=contraste(lum/(1+lum*.16));fin=col*lum*1.5
print('lumière',round(time.time()-t0),np.percentile(fin,[5,50,95,99.5]).round(3))
MA_,SE={},{}
def code(c):return np.sqrt(np.clip(c,0,4)/4)
cen=v[f].mean(1);dist=np.stack([np.max(np.abs(cen-np.array(c))/np.array(r),1) for c,r in SALLES3D.values()],1);qui=dist.argmin(1);qui[(cen[:,0]>30)&(cen[:,0]<48.8)&(cen[:,2]>-98.5)&(cen[:,2]<-70)]=cles.index('g9')    # l'alcôve et le recoin de la voix se voient depuis les cristaux
qui[(cen[:,0]<209.5)&(cen[:,1]>-56)&(cen[:,2]>-95)&(cen[:,2]<-85)&(PROCHE_RACINE(cen)<1.)]=cles.index('g4')    # le bout de la racine de la galerie reste d'une seule matière
for i,n in enumerate(cles):
    ff=f[qui==i];u,inv=np.unique(ff,return_inverse=True);MA_['roche_'+n]=(v[u],N[u],np.c_[code(fin[u]),verre[u]],np.c_[np.where(BOIS[u]>.5,1.,-VEINE[u]),CREUX[u]],inv.reshape(-1,3),np.c_[np.clip(col[u],0,1),part[u],VERT[u]]);print(n,len(ff),end=' ')
print()
# ---------------------------------------------------------------- semis : où poussent les plantes
A=np.linalg.norm(k,axis=1)/2;nf=N[f].mean(1);nf/=np.linalg.norm(nf,axis=1,keepdims=True)
def semer(nom,plante,masque,nombre,ech,incline=.0,ecart=.0,enfonce=.03,pend=False,cellule=26.,salle=None,droit=False):
    """tire des points sur les faces voulues, avec leur lumière ; un paquet par carré de terrain pour ne dessiner que l'utile"""
    w=A*masque
    if w.sum()<1:print('vide',nom);return
    i=R.choice(len(f),nombre,p=w/w.sum());a,b=np.sqrt(R.random(nombre)),R.random(nombre);p=v[f[i,0]]*(1-a)[:,None]+v[f[i,1]]*(a*(1-b))[:,None]+v[f[i,2]]*(a*b)[:,None];n=nf[i]
    if ecart:
        g=[];
        for j in range(nombre):
            if all((p[j]-p[q])@(p[j]-p[q])>ecart*ecart for q in g[-400:]):g.append(j)
        p,n=p[g],n[g]
    up=np.array([0,1,0.]) if not pend else np.array([0,1.,0]);ax=n*incline+up*(1-incline);ax/=np.linalg.norm(ax,axis=1,keepdims=True);q=R.random(len(p))*6.283;t=np.stack([np.cos(q),0*q,np.sin(q)],1) if not droit else np.cross((0,1.,0),ax)+1e-6;t-=ax*np.sum(t*ax,1)[:,None];t/=np.linalg.norm(t,axis=1)[:,None];b_=np.cross(ax,t);e=R.uniform(*ech,len(p))[:,None]
    l=C.eclaire(p+n*.3,np.tile((0,1.,0),(len(p),1))*.6+n*.4,LAM,ambiant);l=contraste(l/(1+l*.12))
    T_=np.c_[t*e,ax*e,b_*e,p-n*enfonce*0-ax*enfonce*e,np.clip(l/3,0,1),R.random(len(p))]
    for cl in np.unique(np.floor(p[:,[0,2]]/cellule),axis=0):
        j=np.all(np.floor(p[:,[0,2]]/cellule)==cl,1);SE['%s_%d_%d'%(nom,*[int(a)+20 for a in cl])]=(plante,T_[j]);SALLE_DE['%s_%d_%d'%(nom,*[int(a)+20 for a in cl])]=salle
    print(nom,len(p),end=' ')
SALLE_DE={};P_=cen;zone=lambda cx,cz,rx,rz:((np.abs(P_[:,0]-cx)<rx)&(np.abs(P_[:,2]-cz)<rz));plat=np.clip((nf[:,1]-.72)/.2,0,1);JA=zone(246,-104,44,37);eau=np.hypot((P_[:,0]-240)/11,(P_[:,2]+104)/9);NO=1-C.bruit(P_[:,0],P_[:,1]*0,P_[:,2],7.,2)*.8;NO=np.clip(NO,0,2)
bas=P_[:,1]<-55;libre=lambda *q:np.prod([np.hypot(P_[:,0]-a,P_[:,2]-b)>c for a,b,c in q],0)
semer('fougere','fougere',plat*JA*bas*(eau>1.05)*NO**2,620,(.8,1.7),.25,.7);GA=(zone(204.5,-100,6.5,11)+zone(154,-100,9,10))*(P_[:,1]>-63)*(P_[:,1]<-50);semer('fougereG','fougere',plat*GA,54,(.9,1.8),.25,.9);semer('mousseG','mousse',plat*GA,60,(.9,1.7),.6);semer('corolleG','corolle',plat*GA*np.clip(NO-.5,0,1),26,(.9,1.5),.15,.7);semer('mousse','mousse',plat*JA*(eau>.95),640,(.8,1.6),.6);semer('corolle','corolle',plat*JA*bas*(eau>1.05)*(eau<3.)*np.clip(NO-.6,0,1),260,(.8,1.5),.15,.6);semer('roseau','roseau',plat*JA*(eau>.72)*(eau<1.22),150,(.8,1.5),.1,.5)
semer('lanterne','lanterne',JA*(nf[:,1]<-.7)*(P_[:,1]>-44),95,(.8,1.9),0,2.6,-.1,True);semer('champi','champi',(nf[:,1]>.3)*(P_[:,1]<-50)*(1-JA*.6)*np.clip(NO-.9,0,1)*(zone(100,-86,58,42)*.4+zone(311,-90,26,40)+zone(180,-100,34,16)+zone(295,-130,14,24)+zone(112,-128,12,16)+zone(24,-50,14,30)+JA*.5+zone(196,-62,20,24)),330,(.8,1.9),.6,.8)
semer('fougereB','fougere',plat*(zone(84,-34,17,14)*2+zone(311,-78,20,18)*.6+zone(100,-86,52,37)*.35*NO**2)*(P_[:,1]<-60),260,(.7,1.4),.25,.9);semer('mousseB','mousse',plat*(zone(84,-34,17,14)*2+zone(100,-86,52,37)*.6*NO)*(P_[:,1]<-57),420,(.8,1.6),.6);semer('roseauB','roseau',plat*zone(80,-31,8,7),40,(.7,1.2),.1,.5)
CR=lambda cx,cz,rx,rz:zone(cx,cz,rx,rz)
semer('cristaux9','cristal_mauve',CR(18,-92,27,22)*(P_[:,1]<-50)*(nf[:,1]>-.2)*libre((18,-92,15),(44,-90,6),(20,-74,6)),46,(1.,2.8),.75,2.);semer('cristaux9b','cristal_bleu',CR(18,-92,27,22)*(nf[:,1]<.3)*(nf[:,1]>-.8),26,(2.4,5.),1.,4.,0,.35);semer('cristaux10','cristal_bleu',CR(24,-46,12,32)*(np.abs(nf[:,1])<.6),40,(.5,1.3),1.,1.4)
semer('cristaux4','cristal_bleu',CR(180,-100,27,12)*(P_[:,1]<-79),70,(1.4,3.6),.7,1.4);semer('cristaux6','cristal_bleu',CR(100,-86,56,40)*(np.abs(nf[:,1])<.5)*(P_[:,1]<-46)*np.clip(NO-1,0,1),40,(.8,2.2),1.,2.);semer('cristaux11','cristal_rose',(CR(238,-141,10,7)*(P_[:,1]>-38)+CR(177,-84,7,6)*(P_[:,1]>-42)+CR(24,8.5,5,5)*(P_[:,1]>-42))*(np.abs(nf[:,1])<.7),26,(.5,1.3),1.,1.);semer('cristaux1','cristal_bleu',CR(322,-158,27,24)*(np.abs(nf[:,1])<.5)*(P_[:,1]<-50),26,(.6,1.8),1.,2.);print()
for x,y,z,e,c,p in GEANTS:
    r_=np.random.default_rng(int(x));T_=[]
    for k in range(5):
        a=r_.random()*6.283;h=e*(1. if k==0 else r_.uniform(.28,.5));q=0 if k==0 else e*r_.uniform(.30,.50);X_=x+np.cos(a)*q;Z_=z+np.sin(a)*q;Y_=C.sol(X_,Z_,y+4);ax=np.array([-p[0]+(k>0)*np.cos(a)*.35,1.,-p[1]+(k>0)*np.sin(a)*.35]);ax/=np.linalg.norm(ax);t=np.cross(ax,(np.sin(a),0,np.cos(a)));t/=np.linalg.norm(t);bb=np.cross(t,ax)
        T_.append(np.r_[t*h*1.25,ax*h,bb*h*1.25,(X_,Y_-h*.10,Z_),(.30,.30,.32),r_.random()])
    SE['geant_%d'%int(x)]=('cristal_'+c,np.array(T_))
AN_=CR(20,-150,27,27)*(P_[:,2]<-126);BORD_=np.hypot(P_[:,0]-20,P_[:,2]+150)
semer('cristaux12','cristal_bleu',AN_*(P_[:,1]>-47)*(nf[:,1]<.1),34,(1.4,3.4),1.,3.);semer('cristaux13','cristal_mauve',AN_*(P_[:,1]<-55)*(BORD_>19.5)*(nf[:,1]>-.2)*libre((37,-135,6),(19,-131,5)),30,(.7,1.9),.7,1.6);semer('cristaux14','cristal_bleu',CR(46,-114,8,15)*(P_[:,2]<-101)*(np.abs(nf[:,1])<.6),14,(.5,1.2),1.,1.6)
semer('champiA','champi',plat*AN_*(BORD_>17)*np.clip(NO-.7,0,1)+plat*CR(45,-114,7,14)*(P_[:,2]<-100),46,(.8,1.7),.5,.9)
COLv=verre[f].mean(1)
exec(open('outils/grottes_garnir.py').read())
for n,m in {**FL.TOUT(),**OB.TOUT()}.items():MA_[n]=(m[0],m[1],m[2],m[3],m[4])
# ---------------------------------------------------------------- fichiers
os.makedirs('scenes/region/grottes',exist_ok=True)
for a in os.listdir('scenes/region/grottes'):os.remove('scenes/region/grottes/'+a)
exec(open('outils/percer.py').read().split('if __name__')[0]);percer(MA_,SE,'grottes')
J=dict(maillages={},semis={})
with open('/tmp/grottes.bin','wb') as h:
    def ec(a,t):o=h.tell();h.write(np.ascontiguousarray(a,dtype=t).tobytes());return o
    for n,(a,b,c,u,q,*w) in MA_.items():J['maillages'][n]=dict(n=len(a),nf=len(q),v=ec(a,'f4'),nr=ec(b,'f4'),c=ec(c,'f4'),u=ec(u,'f4'),f=ec(q,'i4'),**({'w':ec(w[0],'f4'),'nw':w[0].shape[1]} if w else {}))
    for n,(pl,T_) in SE.items():J['semis'][n]=dict(plante=pl,n=len(T_),d=ec(T_,'f4'))
json.dump(J,open('/tmp/grottes.json','w'));print('écrit',round(time.time()-t0))
exec(open('outils/grottes_scene.py').read())
