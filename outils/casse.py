"""Ce que les tirs cassent : les objets eux-mêmes (caissettes, bidons, amphores, lampes du camp) et surtout leurs morceaux.
Un vase est découpé d'avance en tessons qui se recollent exactement : à l'instant du choc, on voit le vase, et il s'ouvre.
Chaque objet est décrit posé à l'origine, haut selon Y. Un morceau = (maillage, centre, orientation, mesures, axe mince).
python3 outils/casse.py , puis  godot --headless -s outils/casse_range.gd   -> modeles/casse.res"""
import json,math,numpy as np
A=np.array;TAU=2*math.pi
MAT,PEINT,NU,VITRE,PIERRE,LUEUR=range(6)
hexa=lambda c:A([int(c[i:i+2],16)/255 for i in(1,3,5)])
G=A([.8,.8,.8])                      # gris : la couleur de l'objet prend sa place (shaders/decor.gdshader)
BOIS,BOIS2,ACIER=hexa('#c49a68'),hexa('#a87d50'),hexa('#7f8793')
class P:
    """petites pièces ; genre 'decor' : alpha = sorte de matière ; genre 'flore' : alpha = brillance"""
    def __init__(s,flore=False):s.flore=flore;s.V=[];s.N=[];s.C=[];s.F=[];s.k=0
    def add(s,v,n,c,k,f):
        v=A(v,float).reshape(-1,3);n=A(n,float).reshape(-1,3);n=np.repeat(n,len(v),0) if len(n)==1 else n;n=n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9)
        c=A(c,float).reshape(-1,3);c=np.repeat(c,len(v),0) if len(c)==1 else c;f=A(f,int).reshape(-1,3).copy()
        # Godot : vue de face, une facette tourne dans le sens des aiguilles d'une montre
        q=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);z=(q*n[f].mean(1)).sum(1)>0;f[z]=f[z][:,::-1]
        s.V.append(v);s.N.append(n);s.C.append(np.c_[c,np.full(len(v),k if s.flore else k/5.)]);s.F.append(f+s.k);s.k+=len(v)
    def quad(s,a,b,c,d,n,col,k):s.add([a,b,c,d],[n],col,k,[(0,1,2),(0,2,3)])
    def boite(s,c,d,col,k,ch=.0):
        """boîte de demi-côtés d ; ch : arêtes abattues"""
        c=A(c,float);d=A(d,float)
        for i in range(3):
            for g in(-1,1):
                n=np.zeros(3);n[i]=g;u=np.zeros(3);u[(i+1)%3]=1;w=np.zeros(3);w[(i+2)%3]=1;a,b=d[(i+1)%3]-ch,d[(i+2)%3]-ch;o=c+n*d[i]
                s.quad(o-u*a-w*b,o+u*a-w*b,o+u*a+w*b,o-u*a+w*b,n,col,k)
        if ch:
            for i in range(3):
                j,l=(i+1)%3,(i+2)%3
                for g in(-1,1):
                    for h in(-1,1):
                        n=np.zeros(3);n[j]=g;n[l]=h;e=np.zeros(3);e[i]=d[i]-ch;p=c.copy();p[j]+=g*d[j];p[l]+=h*(d[l]-ch);q=c.copy();q[j]+=g*(d[j]-ch);q[l]+=h*d[l]
                        s.quad(p-e,p+e,q+e,q-e,n,col*1.12 if col is not None else col,k)
    def tour(s,prof,col,k,nb=10,dedans=False):
        """profil (rayon, hauteur[, couleur[, brillance]]) tourné autour de Y"""
        r=A([p[0] for p in prof]);h=A([p[1] for p in prof]);a=np.arange(nb+1)*TAU/nb;g=np.c_[np.diff(h),-np.diff(r)];g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-9
        nn=np.r_[g[:1],g[:-1]+g[1:],g[-1:]]*(-1 if dedans else 1);V=[];N=[];C=[];F=[]
        for i in range(len(prof)):
            for q in a:V.append((r[i]*math.cos(q),h[i],r[i]*math.sin(q)));N.append((nn[i][0]*math.cos(q),nn[i][1],nn[i][0]*math.sin(q)));C.append(prof[i][2] if len(prof[i])>2 else col)
        for i in range(len(prof)-1):
            for j in range(nb):u,v=i*(nb+1)+j,(i+1)*(nb+1)+j;F+=[(u,v,u+1),(u+1,v,v+1)]
        s.add(V,N,C,k,F)
    def fini(s):
        v,n,c,f=np.concatenate(s.V),np.concatenate(s.N),np.concatenate(s.C),np.concatenate(s.F);u=np.zeros((len(v),2))
        if s.flore:u[:,1]=-1.
        return v,n,np.clip(c,0,1),u,f
MAILLES={};GENRES={}
def range_(nom,p,centre=None):
    """range un maillage ; rend son centre, autour duquel il tournera"""
    v,n,c,u,f=p.fini();o=(v.min(0)+v.max(0))/2 if centre is None else A(centre,float);MAILLES[nom]=(v-o,n,c,u,f,p.flore);return o
def lacet(a):c,s=math.cos(a),math.sin(a);return [c,0,-s,0,1,0,s,0,c]                     # trois axes, à la suite
ID=lacet(0)
# ------------------------------------------------------------------ poteries
def tesson(prof,i0,i1,secteurs,k,flore,col,sorte,ep=.05,zig=.10,bas=0.,haut=0.,chair=None):
    """morceau de paroi entre les étages i0 et i1 du profil, sur un secteur. bas, haut : dents de la cassure"""
    p=P(flore);S=TAU/secteurs;R=[];rg=range(i0,i1+1);e=A([(q[0],q[1]) for q in prof]);t=np.gradient(e,axis=0);nr=np.c_[t[:,1],-t[:,0]];nr/=np.linalg.norm(nr,axis=1,keepdims=True)+1e-9
    for i in rg:
        z=zig*(1 if i%2 else -1)
        for j in range(k+1):
            a=(j/k-.5)*S+z/max(.5,1.);h=e[i][1]+(bas if i==i0 else haut if i==i1 else 0)*(1 if j%2 else -1);r=e[i][0];R.append((a,r,h,nr[i]))
    c_=lambda i:A(prof[i][2],float) if len(prof[i])>2 else col
    ex=[(r*math.cos(a),h,r*math.sin(a)) for a,r,h,n in R];n_=[(n[0]*math.cos(a),n[1],n[0]*math.sin(a)) for a,r,h,n in R];de=[(max(.02,r-n[0]*ep)*math.cos(a),h-n[1]*ep*.4,max(.02,r-n[0]*ep)*math.sin(a)) for a,r,h,n in R]
    m=len(rg);F=[t for i in range(m-1) for j in range(k) for t in((i*(k+1)+j,(i+1)*(k+1)+j,i*(k+1)+j+1),(i*(k+1)+j+1,(i+1)*(k+1)+j,(i+1)*(k+1)+j+1))]
    C=[c_(i) for i in rg for _ in range(k+1)];p.add(ex,n_,C,sorte,F);ch=chair if chair is not None else col*1.18;p.add(de,-A(n_),A(C)*.42 if flore else [ch*.62],sorte if not flore else 0,F)
    bord=[j for j in range(k+1)]+[i*(k+1)+k for i in range(1,m)]+[(m-1)*(k+1)+j for j in range(k-1,-1,-1)]+[i*(k+1) for i in range(m-2,0,-1)];g=A(ex).mean(0)
    for q in range(len(bord)):
        a,b=bord[q],bord[(q+1)%len(bord)];d=np.cross(A(ex[b])-ex[a],A(de[a])-ex[a]);d=d if d.dot((A(ex[a])+ex[b])/2-g)>0 else -d
        if np.linalg.norm(d)>1e-7:p.quad(ex[a],ex[b],de[b],de[a],d,ch,0 if flore else sorte)
    return p
def poterie(nom,prof,coupes,secteurs,k,flore,col=None,sorte=PIERRE,entier=False,son='pot',forme=None,vie=1,ep=.05,matiere=None):
    """coupes : étages où le vase se fend. En bas une coupelle qui reste debout, en haut un col qui roule."""
    M=[];n=len(prof)-1;col=G if col is None else A(col,float);tranches=list(zip([0]+coupes,coupes+[n]));d=.045
    for q,(a,b) in enumerate(tranches):
        bas,haut=(0 if q==0 else d),(0 if b==n else d);tout=q==0 or q==len(tranches)-1 and len(tranches)>2
        if tout:
            # d'une seule pièce : tous les secteurs réunis
            p=P(flore)
            for s in range(secteurs):
                t=tesson(prof,a,b,secteurs,k,flore,col,sorte,ep,.10,bas,haut);base=p.k
                for V,N,C,F in zip(t.V,t.N,t.C,t.F):
                    c,z=math.cos(s*TAU/secteurs),math.sin(s*TAU/secteurs);r=A([[c,0,-z],[0,1,0],[z,0,c]]);p.V.append(V@r.T);p.N.append(N@r.T);p.C.append(C);p.F.append(F+base);p.k+=len(V)
            o=range_(f'{nom}_{q}',p);M.append([f'{nom}_{q}',list(o),ID,[1,1,1],1 if q==0 else -1])
        else:
            o=range_(f'{nom}_{q}',tesson(prof,a,b,secteurs,k,flore,col,sorte,ep,.10,bas,haut))
            for s in range(secteurs):
                f=-s*TAU/secteurs;c,z=math.cos(f),math.sin(f);M.append([f'{nom}_{q}',[o[0]*c+o[2]*z,o[1],-o[0]*z+o[2]*c],lacet(f),[1,1,1],0])
    if entier:p=P(flore);p.tour(prof,col,sorte,secteurs*k);p.tour([(max(.01,q[0]-.06),q[1]) for q in prof[-2:]]+[(0.01,prof[-1][1]-.25)],col*.4,sorte,secteurs*k,True);range_(nom,p,(0,0,0))
    GENRES[nom]=dict(maille=nom if entier else '',flore=flore,forme=forme,vie=vie,son=son,pieces=M,matiere=list(map(float,matiere if matiere is not None else col)))
OR_=A([.86,.62,.24]);P0=A([.62,.55,.42])
CR,CR2,NU_,TERRE,ORT=A([.64,.55,.42]),A([.52,.45,.36]),A([.12,.20,.36]),A([.58,.30,.20]),A([.82,.58,.22])      # celles de outils/temple_objets.py
poterie('jarre',[(.30,0,P0*.6),(.52,.22,P0*.85),(.64,.52,P0),(.66,.62,OR_),(.66,.70,OR_*1.1),(.62,.80,P0*1.05),(.40,1.10,P0*1.1),(.26,1.20,P0*.9),(.33,1.36,P0*1.2)],[1,3,6],5,2,True,P0,0,forme=['cyl',.62,1.30],ep=.07)
J=GENRES['jarre'];GENRES['jarre_cassee']=dict(J,pieces=[m for m in J['pieces'] if m[0] in('jarre_0','jarre_1')],forme=['cyl',.66,.62])
poterie('pot',[(.16,0,TERRE*.8),(.30,.20,TERRE),(.32,.36,TERRE*1.1),(.22,.55,TERRE),(.12,.62,ORT),(.17,.70,ORT*1.1)],[1,3],3,3,True,TERRE,0,forme=['cyl',.32,.70],ep=.045)
poterie('pot_bleu',[(.22,0,NU_*.8),(.27,.14,NU_*1.1),(.27,.30,CR),(.27,.62,NU_*1.2),(.16,.76,ORT),(.20,.84,ORT*1.1)],[1,3],3,3,True,NU_,0,forme=['cyl',.28,.84],ep=.045)
# amphore de la surface : rayon 1, hauteur 1, mise à ses mesures
ORG=OR_/1.0
poterie('amphore',[(.50,0),(1.,.34),(1.03,.42,ORG),(.98,.50),(.90,.60),(.45,.82),(.60,1.)],[1,4],5,2,False,None,PIERRE,entier=True,forme=['cyl',1.,1.],ep=.12)
# ------------------------------------------------------------------ caisses
def planche(nom,graine,court):
    """un bout de planche : peint devant, bois clair derrière et là où il a cassé. Boîte de côté 1"""
    r=np.random.default_rng(graine);p=P();n=4;y=np.linspace(-.5,.5,n+1);x=.5-A([0,.22,.04,.30,.10])*r.uniform(.6,1.2,5)*(1.5 if court else 1);f=[];d=[]
    for i in range(n):
        a,b,c,e=(-.5,y[i]),(x[i],y[i]),(x[i+1],y[i+1]),(-.5,y[i+1]);p.quad(*[(u,v,.5) for u,v in(a,b,c,e)],(0,0,1),G*(1. if i%2 else .95),PEINT);p.quad(*[(u,v,-.5) for u,v in(a,b,c,e)],(0,0,-1),BOIS2 if i%2 else BOIS,MAT)
        p.quad((x[i],y[i],.5),(x[i+1],y[i+1],.5),(x[i+1],y[i+1],-.5),(x[i],y[i],-.5),(1,0,0),BOIS*1.12,MAT)
    p.quad((-.5,-.5,.5),(-.5,-.5,-.5),(-.5,.5,-.5),(-.5,.5,.5),(-1,0,0),G*.8,PEINT)
    for s,k in((-.5,0),(.5,n)):p.quad((-.5,s,.5),(x[k],s,.5),(x[k],s,-.5),(-.5,s,-.5),(0,s,0),G*.85,PEINT)
    MAILLES[nom]=(*p.fini(),False)
planche('planche_a',3,False);planche('planche_b',8,True)
p=P();e=.485
for n,u in(((0,0,1),(1,0,0)),((0,0,-1),(1,0,0)),((1,0,0),(0,0,1)),((-1,0,0),(0,0,1))):
    n_,u_,h_=A(n,float),A(u,float),A([0,1.,0]);f=lambda a,y,z:n_*z+u_*a+h_*y
    p.quad(f(-e,.01,e),f(e,.01,e),f(e,.98,e),f(-e,.98,e),n,G*.34,PEINT)                      # le noir entre les planches
    for i in range(3):y=(i+.5)/3;p.quad(f(-.42,y-.15,.5),f(.42,y-.15,.5),f(.42,y+.15,.5),f(-.42,y+.15,.5),n,G*(1.,.92,1.05)[i],PEINT)
    for s in(-1,1):p.quad(f(s*.42,0,.512),f(s*.512,0,.512),f(s*.512,1.,.512),f(s*.42,1.,.512),n,G*.70,PEINT)
p.quad((-e,.975,-e),(e,.975,-e),(e,.975,e),(-e,.975,e),(0,1,0),G*.34,PEINT)
for i in range(3):z=(i-1)/3.;p.quad((-.5,1.,z-.15),(.5,1.,z-.15),(.5,1.,z+.15),(-.5,1.,z+.15),(0,1,0),G*(1.05,.98,1.1)[i],PEINT)
range_('caissette',p,(0,0,0));M=[];FACE=ID;DOS=lacet(math.pi);DR=lacet(math.pi/2);GA=lacet(-math.pi/2)
for f,n,l in((FACE,(0,0,1),(1,0,0)),(DOS,(0,0,-1),(-1,0,0)),(DR,(1,0,0),(0,0,-1)),(GA,(-1,0,0),(0,0,1))):
    for i in range(3):
        n_,l_=A(n,float),A(l,float);y=(i+.5)/3
        if f in(FACE,DOS):
            g=(.10,-.12,.05)[i]
            for nom,s in(('planche_a',-1),('planche_b',1)):
                L=.5+s*-g if s>0 else .5+g*-1;L=.5-g if s<0 else .5+g;c=l_*(s*(.5-L/2));B=A(f,float).reshape(3,3)
                if s>0:B=A([-B[0],-B[1],B[2]])                        # l'autre bout : la cassure regarde vers le milieu
                M.append([nom,list(c+n_*.47+A([0,y,0])),[float(v) for v in B.ravel()],[L,.31,.07],2])
        elif i!=1:M.append(['planche_a' if i else 'planche_b',list(n_*.47+A([0,y,0])),f,[.9,.31,.07],2])
for i in(-1,1):M.append(['planche_a',[0,.97,i*.25],[1.,0,0,0,0,-1.,0,1.,0],[.96,.42,.07],2])
GENRES['caissette']=dict(maille='caissette',flore=False,forme=['boite',1,1,1],vie=1,son='bois',pieces=M,matiere=list(map(float,BOIS)))
# ------------------------------------------------------------------ bidons
D=[(1,0),(1,.30),(1.06,.33),(1,.36),(1,.64),(1.06,.67),(1,.70),(1,.97),(.9,1.),(.86,.965),(0.01,.965)]
p=P();p.tour(D,G,PEINT,10);p.tour([(.0,.968),(.16,.968),(.16,1.03),(0.01,1.03)],ACIER,NU,6);range_('bidon',p,(0,0,0))
def froisse(v):
    a=np.arctan2(v[:,2],v[:,0]);h=v[:,1];e=np.exp(-((h-.52)/.20)**2);r=1-.42*e*(.65+.35*np.cos(2*a+.6))+.07*np.sin(5*a+h*9)*e;o=v.copy();o[:,0]=v[:,0]*r+.34*(h-.5)**2-.05;o[:,2]=v[:,2]*r+.12*(h-.5);o[:,1]=h*.84+.05*np.sin(3*a)*(h>.9)+.04*np.cos(2*a)*(h<.1);return o
p=P();p.tour([(.0,0),(1,0)]+[(1,.10)]+D[1:8],G,PEINT,12);p.tour([(.95,x) for x in(.08,.3,.5,.7,.965)],G*.35,PEINT,12,True)
for i in range(len(p.V)):p.V[i]=froisse(p.V[i])
range_('bidon_froisse',p);v=MAILLES['bidon_froisse'][0]
p=P();p.tour([(1.02,-.03),(1.02,.02),(.90,.035),(.84,.0),(0.01,.0)],G*1.05,PEINT,12);p.tour([(1.0,-.03),(0.01,-.03)],G*.5,PEINT,12,True);p.tour([(.0,.003),(.16,.003),(.16,.065),(0.01,.065)],ACIER,NU,6);range_('couvercle',p,(0,0,0))
p=P();q=[(-.5,-.35),(-.1,-.5),(.5,-.2),(.35,.3),(.0,.5),(-.45,.25)];z=lambda x,y:.18*x*x-.12*y
for s,c in((1,G),(-1,G*.45)):p.add([(x,y,z(x,y)+.02*s) for x,y in q],[(0,0,s)],c,PEINT,[(0,i,i+1) for i in range(1,5)])
range_('lambeau',p)
B=[['bidon_froisse',[0,.44,0],ID,[1,1,1],-1],['couvercle',[0,.98,0],ID,[1,1,1],1]]+[['lambeau',[.9*math.cos(a),h,.9*math.sin(a)],lacet(math.pi/2-a),[.75,.26,1.],2] for a,h in((.4,.55),(2.4,.7),(4.3,.35))]
GENRES['bidon']=dict(maille='bidon',flore=False,forme=['cyl',1.04,1.],vie=1,son='tole',pieces=B,matiere=[.55,.52,.50])
# ------------------------------------------------------------------ lampes du camp
SO,AM,ORA=hexa('#3b414c'),hexa('#ffb45a'),hexa('#c8703a')
p=P();p.tour([(0.01,0),(.1,.0),(.1,.05),(0.01,.05)],SO,PEINT,8);p.tour([(.075,.05),(.09,.14),(.07,.24)],AM,LUEUR,8);p.tour([(.0,.238),(.12,.24),(.09,.3),(.03,.34),(0.005,.34)],ORA,PEINT,8);range_('lampe',p,(0,0,0))
p=P();p.tour([(0.01,0),(.1,.0),(.1,.05),(0.01,.05)],SO,PEINT,8);a=range_('lampe_socle',p);p=P();p.tour([(.0,.238),(.12,.24),(.09,.3),(.03,.34),(0.005,.34)],ORA,PEINT,8);b=range_('lampe_toit',p)
p=P();p.add([(0,-.09,-.02),(.012,.02,.035),(0,.09,-.01)],[(1,0,0)],AM,LUEUR,[(0,1,2)]);p.add([(-.004,-.09,-.02),(.008,.02,.035),(-.004,.09,-.01)],[(-1,0,0)],AM*.8,LUEUR,[(0,1,2)]);MAILLES['verre']=(*p.fini(),False)
GENRES['lampe']=dict(maille='lampe',flore=False,forme=['cyl',.16,.36],vie=1,son='verre',pieces=[['lampe_socle',list(a),ID,[1,1,1],1],['lampe_toit',list(b),ID,[1,1,1],1]]+[['verre',[.075*math.cos(q),.14,.075*math.sin(q)],lacet(-q),[1,1,1],0] for q in np.arange(7)*TAU/7],matiere=list(map(float,AM)))
# ------------------------------------------------------------------ livres et coffres du temple
def livre(nom,c):p=P(True);p.boite((0,0,0),(.25,.062,.19),c,0,.012);p.boite((.012,0,0),(.247,.045,.197),CR*1.1,0);MAILLES[nom]=(*p.fini(),True)
for n,c in(('livre_a',NU_),('livre_b',TERRE),('livre_c',CR)):livre(n,c)
p=P(True);p.tour([(0.005,-.34),(.06,-.34),(.06,.34),(0.005,.34)],CR*1.1,0,7);MAILLES['rouleau']=(*p.fini(),True)
COUCHE=[1.,0,0,0,0,1.,0,-1.,0]
GENRES['pile']=dict(maille='',flore=True,forme=['cyl',.36,.68],vie=1,son='bois',pieces=[[n,[0,.08+i*.13,0],lacet(i*.7),[1,1,1],1] for i,n in enumerate(('livre_a','livre_b','livre_c','livre_b','livre_a'))]+[['rouleau',[-.32+.1*i,.07,0],COUCHE,[1,1,1],-1] for i in range(3)],matiere=list(map(float,CR)))
def panneau(nom,d,c,filet=None):
    p=P(True);p.boite((0,0,0),d,c,0,.02)
    if filet is not None:p.boite((0,d[1]*.72,0),(d[0]*1.02,d[1]*.16,d[2]*1.25),filet,0,.01)
    MAILLES[nom]=(*p.fini(),True)
panneau('coffre_long',(.44,.19,.04),CR2,OR_);panneau('coffre_cote',(.29,.19,.04),CR2*.95,OR_);panneau('coffre_dessus',(.47,.09,.31),NU_*1.2)
GENRES['coffre']=dict(maille='',flore=True,forme=['boite',1.1,.64,.72],vie=2,son='bois',pieces=[['coffre_long',[0,.21,.30],ID,[1,1,1],2],['coffre_long',[0,.21,-.30],DOS,[1,1,1],2],['coffre_cote',[.46,.21,0],DR,[1,1,1],2],['coffre_cote',[-.46,.21,0],GA,[1,1,1],2],['coffre_dessus',[0,.52,0],ID,[1,1,1],1]],matiere=list(map(float,CR2)))
# ------------------------------------------------------------------ rangement
b=b'';D={}
for n,(v,no,c,u,f,fl) in MAILLES.items():
    e=dict(n=len(v),nf=len(f),flore=bool(fl))
    for q,x,t in(('v',v,'f4'),('n_',no,'f4'),('c',c,'f4'),('u',u,'f4'),('f',f,'i4')):e[q]=len(b);b+=np.ascontiguousarray(x).astype(t).tobytes()
    D[n]=e
open('/tmp/casse.bin','wb').write(b);json.dump(dict(mailles=D,genres=GENRES),open('/tmp/casse.json','w'),default=float)
print({n:len(m[4]) for n,m in MAILLES.items()});print({n:len(g['pieces']) for n,g in GENRES.items()})
