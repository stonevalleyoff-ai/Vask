"""Habille les blocs d'une région : leur collision ne change pas, mais leur dessin est refait d'un seul tenant.
Pour chaque bloc immobile : plaques, planches, pierres ou facettes selon sa matière. Puis, le long des murs, aux plafonds et au
pied des parois, des objets tirés au sort dans la liste du lieu (tuyaux, coffrets, affiches, ferraille, sable...).
Appelé par region_dunes.py et arene.py, juste avant d'écrire la scène :  habiller('dunes', hauteur_du_sol)
Il reste un fichier brut dans /tmp, que  godot --headless -s outils/habits.gd  range dans scenes/region/<nom>_habits.scn."""
import re, math, json, zlib, numpy as np
import blocs
from formes import *
ROCHE,PALE,DORE,SOMBRE,COQUE,ROUILLE,VERRE,FERME=range(8)
CREME,ORANGE,BLEUN,CUIR,ACIER,NOIR,CUIVRE,OR_='#d8c49a','#c8703a','#2f3e58','#75502f','#7f8793','#1d1e24','#b0673c','#d8963c'
AMBRE,TURQ,VERT_,ROUGE_='#ffb45a','#59d8c8','#7dffa8','#ff5a3c'
PAL={ # matière : (couleurs courantes, couleurs d'accent, dessous)
 COQUE:(['#52627a','#5a6b82','#4a5a70','#566780'],[CREME,CREME,ORANGE,'#39445a'],'#242a35'),
 ROUILLE:(['#a95c39','#9a5033','#b56a42','#8c4a34'],[CREME,'#5b6d86','#6b3a2b','#cf8550'],'#2b1f1d'),
 SOMBRE:(['#444953','#4c525d','#3e434c','#484c54'],['#5b6d86','#6a4a3a','#33373f',CREME],'#1c1e23')}
# morceaux du décor que des scripts font bouger ou disparaître : ils gardent leur propre dessin
ENTIERS=('Temple',)                        # blocs dessinés même sous le sable : creux, on verrait au travers
SANS=[]                                    # volumes où l'on ne perce pas de fenêtre : une grande porte, par exemple (x0,x1,y0,y1,z0,z1)
MOBILE=('Tete','Tige','Spire','Barreau','Traverse','Grille','PorteCamp','Herse','Trappe','PorteEntree','PorteForage','PorteArmurerie','FondDuPuits')
GRIMPE=('Tole','Blindage','Lame','MurDore','Dore','Mur1','Pied','Montant','Barricade','Conteneur','Caisse','Statue','Colonne','Pylone','Temple','Linteau','Jambage')
# ------------------------------------------------------------------ lecture des blocs
class Bl:pass
def lire(O):
    L=[];gene=[]
    for i,t in enumerate(O):
        for m in re.finditer(r'\[node name="([^"]+)"([^\]]*)\]\n((?:(?!\[node ).*\n?)*)',t):
            tf=re.search(r'transform = Transform3D\(([^)]*)\)',m[3]);par=re.search(r'parent="([^"]+)"',m[2]);par=par[1] if par else ''
            if not tf:continue
            v=[float(x) for x in tf[1].split(',')];B=A(v[:9]).reshape(3,3);o=A(v[9:])
            if 'ExtResource("bloc")' in m[3]:
                b=Bl();b.i=i;b.nom=m[1];b.base=re.sub(r'\d+$','',m[1]);b.gr=par;b.B=B;b.o=o;b.t=A([float(x) for x in re.search(r'taille = Vector3\(([^)]*)\)',m[3])[1].split(',')]);b.m=int(re.search(r'matiere = (\d)',m[3])[1])
                b.mob=b.m==FERME or b.nom.startswith(MOBILE) or 'visible = false' in m[3];b.rng=np.random.default_rng(zlib.crc32((par+m[1]).encode()));L.append(b)
            elif par not in('Salles','Pirates','Libres','.'):gene.append((o,1.5 if 'instance' in m[2] and par!='Objets' else 1.1))
            elif par=='.' and 'Marker' in t:gene.append((o,1.))
    return L,gene
class Champ:
    """questions sur le lieu : est-on dans un bloc ? où est le sol, le plafond ?"""
    def __init__(s,L,terre,gene):
        f=[b for b in L if not b.mob];s.L=f;s.B=A([b.B for b in f]);s.o=A([b.o for b in f]);s.h=A([b.t/2 for b in f]);s.terre=terre;s.go=A([g[0] for g in gene]) if gene else np.zeros((0,3));s.gr=A([g[1] for g in gene]);s.c={};s.gal=False
    def dedans(s,P,sauf=-1,e=.004):
        """P : (n,3) ; vrai si le point est dans un bloc"""
        P=np.asarray(P,float).reshape(-1,3);q=np.einsum('bij,nbi->nbj',s.B,P[:,None]-s.o);r=(np.abs(q)<=s.h+e).all(2)
        if sauf>=0:r[:,sauf]=False
        return r.any(1)
    def ter(s,x,z):
        k=(round(x*2)/2,round(z*2)/2)
        if k not in s.c:s.c[k]=float(s.terre(*k))
        return s.c[k]
    def sol(s,p):
        q=np.einsum('bij,bi->bj',s.B,p-s.o);y=s.o[:,1]+s.h[:,1];ok=(np.abs(s.B[:,1,1])>.999)&(np.abs(q[:,0])<=s.h[:,0])&(np.abs(q[:,2])<=s.h[:,2])&(y<=p[1]+.05);t=s.ter(p[0],p[2]);t=t if t<=p[1]+.3 else -1e3
        return max(t,y[ok].max() if ok.any() else -1e3)
    def plafond(s,p):
        q=np.einsum('bij,bi->bj',s.B,p-s.o);y=s.o[:,1]-s.h[:,1];ok=(np.abs(q[:,0])<=s.h[:,0])&(np.abs(q[:,2])<=s.h[:,2])&(y>=p[1]-.05);return y[ok].min() if ok.any() else 1e3
    def enfoui(s,p,e=.25):
        """sous le sable, et pas dans une galerie (qui a un plafond)"""
        return not s.gal and s.ter(p[0],p[2])>=p[1]+e and s.plafond(p)>1e2
    def gene(s,p,e=0.):return len(s.go)>0 and bool(((np.abs(s.go[:,1]-p[1])<3)&(np.hypot(s.go[:,0]-p[0],s.go[:,2]-p[2])<s.gr+e)).any())
# ------------------------------------------------------------------ maillages, rangés par lieu
MAILLES={}
def coque_(g):
    if 'coque_'+g not in MAILLES:MAILLES['loin_'+g]=M();MAILLES['coque_'+g]=M(MAILLES['loin_'+g])
    return MAILLES['coque_'+g]
def menu(p,pas=12.):return MAILLES.setdefault('menu_%d_%d_%d'%(p[0]//pas,p[1]//12,p[2]//pas),M())
def detail(p,pas=16.):return MAILLES.setdefault('detail_%d_%d_%d'%(p[0]//pas,p[1]//24,p[2]//pas),M())
def decoupe(w,h,maxi,mini,r):
    """coupe un rectangle en plaques inégales"""
    o=[];p=[(-w/2,-h/2,w/2,h/2)]
    while p:
        a,b,c,d=p.pop();l,k=c-a,d-b
        if max(l,k)<=maxi and (max(l,k)<mini*2.2 or r.random()<.45):o.append(((a+c)/2,(b+d)/2,l/2,k/2));continue
        t=r.uniform(.36,.64)
        if l>=k*r.uniform(.75,1.2):x=a+l*t;p+=[(a,b,x,d),(x,b,c,d)]
        else:y=b+k*t;p+=[(a,b,c,y),(a,y,c,d)]
    return o
def ondule(m,R,cx,cy,w,h,col,r,vert=True):
    """tôle ondulée"""
    if m.lo is not None:lo,m.lo=m.lo,None;plaque(lo,R,cx,cy,w,h,ton(col,.9),PEINT,0);ondule(m,R,cx,cy,w,h,col,r,vert);m.lo=lo;return
    o,u,v,n=R;L,H=(w,h) if vert else (h,w);nb=max(2,int(round(L*2/.36)));x=np.linspace(-L,L,nb*2+1);z=np.where(np.arange(len(x))%2,-.075,-.004);P=[];N=[];U=[];F=[]
    a,b=(u,v) if vert else (v,u)
    for i,(p,q) in enumerate(zip(x,z)):
        for s in(-1,1):P.append(o+u*cx+v*cy+a*p+b*(H*s)+n*q);N.append(n+a*(.0 if i%2 else 0));U.append((p,H*s) if vert else (H*s,p))
    P=A(P);N=[];Q=[];V=[]
    for i in range(len(x)-1):
        d=a*(x[i+1]-x[i])+n*(z[i+1]-z[i]);no=unit(np.cross(d,b));no=no if no.dot(n)>0 else -no;j=len(Q);Q+=[P[2*i],P[2*i+1],P[2*i+3],P[2*i+2]];V+=[U[2*i],U[2*i+1],U[2*i+3],U[2*i+2]];N+=[no]*4;F+=[(j,j+1,j+2),(j,j+2,j+3)]
    m.add(Q,N,col,PEINT,F,V,(w,h))
def creux(m,R,cx,cy,w,h,pf,fond_,r,pal):
    """plaque manquante : on voit l'intérieur, ses renforts et ses tuyaux"""
    if m.lo is not None:lo,m.lo=m.lo,None;plaque(lo,R,cx,cy,w,h,fond_,MAT,0);creux(m,R,cx,cy,w,h,pf,fond_,r,pal);m.lo=lo;return
    o,u,v,n=R;m.add([pt(R,cx+a*w,cy+b*h,-pf) for a,b in _BB],n,fond_,MAT,[(0,1,2),(0,2,3)])
    P=[];N=[];F=[];j=0
    for i in range(4):
        a,b=_BB[i],_BB[(i+1)%4];g=-(A(a)+A(b))/2;P+=[pt(R,cx+a[0]*w,cy+a[1]*h,0),pt(R,cx+b[0]*w,cy+b[1]*h,0),pt(R,cx+b[0]*w,cy+b[1]*h,-pf),pt(R,cx+a[0]*w,cy+a[1]*h,-pf)];N+=[u*g[0]+v*g[1]]*4;F+=[(j,j+1,j+2),(j,j+2,j+3)];j+=4
    m.add(P,N,ton(fond_,1.7),NU,F);q=min(.05,pf*.35);c=[CUIVRE,ACIER,ORANGE,CREME]
    for i in range(int(r.integers(1,4))):
        if w>h:y=cy+h*r.uniform(-.7,.7);tube(m,[pt(R,cx-w,y,-pf+q),pt(R,cx+w,y,-pf+q)],q,c[r.integers(4)],NU,5,False)
        else:x=cx+w*r.uniform(-.7,.7);tube(m,[pt(R,x,cy-h,-pf+q),pt(R,x,cy+h,-pf+q)],q,c[r.integers(4)],NU,5,False)
    if pf>.1:
        x=cx+w*r.uniform(-.3,.3);tube(m,[pt(R,x-w*.5,cy-h,-pf*.55),pt(R,x+w*.5,cy+h,-pf*.55)],.035,ton(fond_,2.4),NU,4,False)
_BB=((-1,-1),(1,-1),(1,1),(-1,1))
def faces(b):
    for i in range(3):
        for s in(-1,1):
            n=b.B[:,i]*s
            if abs(b.B[1,1])>.99 or i==1:
                j=2 if i==0 else 0;u=b.B[:,j];v=b.B[:,1] if i!=1 else b.B[:,2];tu=b.t[j];tv=b.t[1] if i!=1 else b.t[2]
            else:j=2 if i==0 else 0;u=b.B[:,j];v=b.B[:,1];tu,tv=b.t[j],b.t[1]
            if np.cross(u,v).dot(n)<0:u=-u                       # sinon les nombres seraient à l'envers
            yield i,s,(b.o+n*b.t[i]/2,u,v,n),tu,tv,b.t[i]
def visibles(ch,k,R,rects):
    """garde les plaques dont au moins un point n'est ni contre un autre bloc ni sous le sable"""
    if not rects:return[]
    P=[]
    for x,y,w,h in rects:
        for a,b in((0,0),(-.86,-.86),(.86,-.86),(.86,.86),(-.86,.86)):P.append(pt(R,x+a*w,y+b*h,.05))
    P=A(P);d=ch.dedans(P,k).reshape(-1,5);o=[]
    for i,q in enumerate(rects):
        l=[P[i*5+j] for j in range(5) if not d[i,j]]
        if l and (ch.L[k].nom.startswith(ENTIERS) or not all(ch.enfoui(p) for p in l)):o.append(q)
    return o
# ------------------------------------------------------------------ une face selon sa matière
def face_metal(ch,k,b,m,i,s,R,tu,tv,ep,S):
    r=b.rng;base,acc,fond_=S.get('pal',{}).get(b.m,PAL[b.m]);haut=i==1;grand=S.get('loin',False);aire=tu*tv;maxi=7.5 if grand else float(np.clip(aire**.5/4.6,3.4,6.))
    R=(R[0]-R[3]*(b.dec),)+R[1:]
    if min(tu,tv)<.75 or aire<1.6:                         # petite pièce : une plaque par morceau
        nb=max(1,int(round(max(tu,tv)/3.4)));L=[((q+.5)/nb*tu-tu/2,0,tu/nb/2,tv/2) if tu>tv else (0,(q+.5)/nb*tv-tv/2,tu/2,tv/nb/2) for q in range(nb)];c=base[r.integers(len(base))] if not hasattr(b,'col') else b.col;b.col=c
        for q in visibles(ch,k,R,L):plaque(m,R,*q,ton(c,r.uniform(.92,1.08)),PEINT,.045)
        return
    if haut:L=decoupe(tu,tv,maxi*.95,1.5,r)
    elif tv>3.4 and tu>2. and not grand:                      # socle, corps, bandeau
        a,c=r.uniform(.5,.8),r.uniform(.45,.7);L=[(x,y-tv/2+a/2,w,h) for x,y,w,h in decoupe(tu,a,3.4,2.2,r)]+[(x,y+tv/2-c/2,w,h) for x,y,w,h in decoupe(tu,c,4.2,2.6,r)]+[(x,y+(a-c)/2,w,h) for x,y,w,h in decoupe(tu,tv-a-c,maxi,1.1,r)]
    else:L=decoupe(tu,tv,maxi,1.1 if not grand else 3.,r)
    pf=min(.17,ep*.3)
    for x,y,w,h in visibles(ch,k,R,L):
        q=r.random();c=ton(base[r.integers(len(base))],r.uniform(.93,1.07));yy=(pt(R,x,y)[1]);bandeau=not haut and tv>3.4 and y+h>tv/2-.02 and h<.4
        if haut and s>0:
            if b.m==SOMBRE and q<.15 and min(w,h)>.45 and pf>.08:             # caillebotis
                lo,m.lo=m.lo,None;plaque(lo,R,x,y,w,h,ton(c,.6),PEINT,0);m.add([pt(R,x+e*w,y+f*h,-pf) for e,f in _BB],R[3],fond_,MAT,[(0,1,2),(0,2,3)]);nb=int(max(w,h)*2/.2);G=[]
                for z in range(nb+1):
                    t=-1+2*z/nb
                    G.append((x+t*w*.985,y,.028,h) if w>h else (x,y+t*h*.985,w,.028))
                for t in(-.97,0,.97):G.append((x,y+t*h,w,.03) if w>h else (x+t*w,y,.03,h))
                for e,f,g,l in G:m.add([pt(R,e+a_*g,f+b_*l,0) for a_,b_ in _BB],R[3],'#6a717c',NU,[(0,1,2),(0,2,3)])
                m.lo=lo;continue
            if q>.94:c=ton(acc[r.integers(len(acc))],.8)
            plaque(m,R,x,y,w,h,c,PEINT,.035)
            if q<.25 and min(w,h)>.4:
                md=menu(pt(R,x,y))
                for e,f in _BB:disque(md,R,x+e*(w-.14),y+f*(h-.14),.05,ton(c,.62),NU,6,.004)
            continue
        if haut:plaque(m,R,x,y,w,h,ton(c,.85),PEINT,.05);continue
        if bandeau:plaque(m,R,x,y,w,h,acc[b.i%3] if S.get('bande',1) else c,PEINT,.05);continue
        if q<.07 and .4<min(w,h) and max(w,h)<2.4 and pf>.07:creux(m,R,x,y,w,h,pf,fond_,r,base);continue
        if q<(.27 if b.m==ROUILLE else .11) and not grand and min(w,h)>.4:ondule(m,R,x,y,w,h,c if r.random()<.7 else acc[r.integers(len(acc))],r,r.random()<.8);continue
        if q>.86:c=ton(acc[r.integers(len(acc))],r.uniform(.9,1.05))
        plaque(m,R,x,y,w,h,c,PEINT,.055 if not grand else .16)
        if grand:continue
        q=r.random();md=menu(pt(R,x,y,.1))
        if q<.36 and min(w,h)>.42:                             # gros rivets
            for e,f in _BB:rivet(md,R,x+e*(w-.16),y+f*(h-.16),.05,ton(c,.72))
        elif q<.52 and min(w,h)>.5:                            # ouïes
            for z in(-.2,0,.2):pave(md,R,x,y+z,min(w*.6,.6),.045,.05,ton(c,.6),PEINT)
        elif q<.60 and min(w,h)>.6:                            # plaque rapportée, de travers
            pave(md,dep(R,x+w*r.uniform(-.3,.3),y+h*r.uniform(-.3,.3),0,r.uniform(-.25,.25)),0,0,min(w*.55,.8),min(h*.5,.55),.035,acc[r.integers(len(acc))],PEINT,.02)
def face_pierre(ch,k,b,m,i,s,R,tu,tv,ep,S):
    """pierre oumée : assises de blocs arrondis, filets d'or, disques"""
    r=b.rng;grand=max(tu,tv)>24;R=(R[0]-R[3]*b.dec,)+R[1:];base=['#d2b799','#c8ab8b','#dac2a6','#c0a183'];an=lambda c:ton(c,r.uniform(.94,1.05))
    if min(tu,tv)<.7:
        nb=max(1,int(round(max(tu,tv)/2.2)));L=[((q+.5)/nb*tu-tu/2,0,tu/nb/2,tv/2) if tu>tv else (0,(q+.5)/nb*tv-tv/2,tu/2,tv/nb/2) for q in range(nb)]
        for q in visibles(ch,k,R,L):plaque(m,R,*q,an(base[r.integers(4)]),PIERRE,.07)
        return
    if i==1:
        for q in visibles(ch,k,R,decoupe(tu,tv,6. if grand else 2.9,1.,r)):plaque(m,R,*q,ton(an(base[r.integers(4)]),.92),PIERRE,.05 if s>0 else .1)
        return
    H=r.uniform(3.6,4.6) if grand else r.uniform(.85,1.25);nb=max(1,int(round(tv/H)));ho=r.dirichlet(np.full(nb,30.))*tv;y=-tv/2;L=[]
    for z,h in enumerate(ho):
        l=h*r.uniform(1.3,1.9);n_=max(1,int(round(tu/l)));x=-tu/2;d=r.dirichlet(np.full(n_,18.))*tu
        for w in d:L.append((x+w/2,y+h/2,w/2,h/2));x+=w
        y+=h
    or_l={int(nb*.68)} if tv>2.4 else set();y0=[-tv/2+sum(ho[:z]) for z in range(nb)]
    for x,y,w,h in visibles(ch,k,R,L):
        plaque(m,R,x,y,w,h,an(base[r.integers(4)]),PIERRE,.30 if grand else .10)
        if h>.38 and r.random()<(.10 if grand else .09) and w>h*.8:           # disque gravé
            q=min(w,h)*.68;anneau(m,R,x,y,q*.62,q,q*.14,ton(base[1],1.05),PIERRE,14);disque(m,R,x,y,q*.36,OR_,PIERRE,10,q*.10)
    for z in or_l:
        for q in visibles(ch,k,R,[((e+.5)/max(1,round(tu/4))*tu-tu/2,y0[z],tu/max(1,round(tu/4))/2,.05 if not grand else .22) for e in range(max(1,round(tu/4)))]):plaque(m,R,*q,OR_,PIERRE,.02,.03 if not grand else .06)
    if grand and tv>18:                                        # hautes fenêtres arrondies, éclairées de l'intérieur
        n_=int(tu/9)
        for z in range(n_):
            x=(z+.5)/n_*tu-tu/2;y=tv*(-.06 if z%2 else .06);
            if ch.dedans([pt(R,x,y,.6)])[0]:continue
            w,h=1.15,tv*.27;f_=pt(R,x,y,0)
            if any(a[0]<f_[0]<a[1] and a[2]-h<f_[1]<a[3]+h and a[4]-w*1.5<f_[2]<a[5]+w*1.5 for a in SANS):continue
            w,h=1.15,tv*.27;a=np.linspace(0,math.pi,7);arc=[(x+math.cos(t)*w,y+h+math.sin(t)*w) for t in a];p=[(x-w,y-h),(x+w,y-h)]+arc;e=[(x+(q-x)*1.45,y+(c-y)*1.07) for q,c in p]
            feuille(m,R,e,'#b89a78',PIERRE,.35);plat(m,R,[(x+(q-x)*1.2,y+(c-y)*1.03) for q,c in p],OR_,PIERRE,.38);plat(m,R,p,'#2a2430',MAT,.40);plat(m,R,[(x+(q-x)*.5,y-h*.15+(c-y)*.7) for q,c in p],'#c8873a',LUEUR,.42)
def face_or(ch,k,b,m,i,s,R,tu,tv,ep,S):
    """métal oumé, doré : longues bandes lisses. Sur les murs où l'on court, elles filent dans le sens de la course"""
    r=b.rng;R=(R[0]-R[3]*b.dec,)+R[1:]
    if min(tu,tv)<.7:L=[(0,0,tu/2,tv/2)]
    else:
        nb=max(1,int(round(tv/1.5)));L=[]
        for z in range(nb):
            n_=max(1,int(round(tu/5.)));d=r.dirichlet(np.full(n_,14.))*tu;x=-tu/2
            for w in d:L.append((x+w/2,-tv/2+(z+.5)*tv/nb,w/2,tv/nb/2));x+=w
    for x,y,w,h in visibles(ch,k,R,L):
        plaque(m,R,x,y,w,h,ton('#c4803a',r.uniform(.93,1.07)),PIERRE,.05)
        if h>.5 and w>1 and i!=1:
            for f in(-.42,.42):pave(m,R,x,y+f*h,w-.12,.035,.02,'#e3aa55',PIERRE,.01)
            if r.random()<.3:anneau(m,R,x+w*r.uniform(-.5,.5),y,h*.16,h*.26,.02,'#e3aa55',PIERRE,12)
def rocher(ch,k,b,m,S):
    """bloc de verre noir : dessus plat, flancs à facettes"""
    r=b.rng;sx,sy,sz=b.t/2;pas=2.6 if max(sx,sz)<14 else 5.5;P=[]
    def bord(a,c,ch_):
        L=np.hypot(*(A(c)-A(a)));n=max(1,int(round(L/pas)))
        for t in range(n):P.append(A(a)+(A(c)-A(a))*((t+(r.uniform(-.22,.22) if t else 0))/n))
    gal=ch.gal;c=.02 if gal else min(.45,sx*.35,sz*.35);co=[(-sx+c,-sz),(sx-c,-sz),(sx,-sz+c),(sx,sz-c),(sx-c,sz),(-sx+c,sz),(-sx,sz-c),(-sx,-sz+c)]
    for q in range(8):bord(co[q],co[(q+1)%8],c)
    P=A(P);n=len(P);g=np.maximum(np.linalg.norm(P/A([sx,sz]),axis=1,keepdims=True),1e-6);D=P/np.maximum(np.linalg.norm(P,axis=1,keepdims=True),1e-6);am=min(.26,sx*.22,sz*.22)
    nb=max(1,int(round(b.t[1]/(2.4 if b.t[1]<14 else 5.))));ys=[sy,sy-min(.16,b.t[1]*.2)]+list(np.linspace(sy,-sy,nb+1)[1:]);Q=[]
    for z,y in enumerate(ys):e=(0. if gal else .07 if z==0 else 0.)*np.ones(n) if z<2 else r.uniform(-.14,-.02,n) if gal else r.uniform(-.02,am,n);yy=y+(r.uniform(-.3,.3,n)*(b.t[1]/nb) if 1<z<len(ys)-1 else 0);Q.append(np.c_[P[:,0]-D[:,0]*e,np.full(n,y)+yy-y,P[:,1]-D[:,1]*e])
    W=[b.o+q@b.B.T for q in Q];up=b.B[:,1];cols=[ton('#33424c',f) for f in(.85,1.,1.15)];fin=(float(np.clip(1.7/(max(b.t)/14),.22,1.7)),0)
    # dessus
    ct=b.o+up*sy
    if not ch.dedans([ct+up*.05],k)[0] or n>6:m.add(np.r_[ct[None],W[0]],up,cols[1],VITRE,[(0,z+1,(z+1)%n+1) for z in range(n)],None,fin)
    for z in range(len(W)-1):
        for q in range(n):
            j=(q+1)%n;a,c_,d,e=W[z][q],W[z][j],W[z+1][j],W[z+1][q];mi=(a+c_+d+e)/4;s=mi-b.o;s=s-up*s.dot(up)
            if ch.dedans([mi+unit(s)*.12,(a+c_)/2+unit(s)*.12,(d+e)/2+unit(s)*.12],k).all() or ch.enfoui(A([mi[0],max(a[1],c_[1]),mi[2]])+unit(s)*.3,.4):continue
            if z==0:no=unit(unit(s)+up);m.add([a,c_,d,e],no,cols[1] if gal else '#7fa0a4',VITRE,[(0,1,2),(0,2,3)],None,fin);continue
            for T in((a,c_,d),(a,d,e)):
                no=np.cross(T[1]-T[0],T[2]-T[0])
                if np.linalg.norm(no)<1e-6:continue
                no=no if no.dot(s)>0 else -no;m.add(T,no,cols[r.integers(3)],VITRE,[(0,1,2)],None,fin)
    # dessous : s'il est à l'air, il pend en éclats
    dn=b.o-up*(sy+.1)
    if not ch.dedans([dn],k)[0] and (ch.gal or ch.ter(dn[0],dn[2])<dn[1]-.4) and abs(up[1])>.95:
        m.add(np.r_[(b.o-up*sy)[None],W[-1]],-up,cols[0],VITRE,[(0,z+1,(z+1)%n+1) for z in range(n)],None,fin)
        if ch.sol(dn-A([0,.1,0]))<dn[1]-3.4 and not ch.gal:
            for z in range(int(min(14,2+sx*sz*.9))):p=b.o+b.B@A([r.uniform(-.8,.8)*sx,-sy,r.uniform(-.8,.8)*sz]);eclat(m,p,-up,r.uniform(.5,2.2)*min(1,sx/2),r.uniform(.16,.42),cols[1],r)
def treillis(b,m,S):
    """pylône : quatre montants, des croix, un cœur sombre"""
    sx,sy,sz=b.t/2;r=b.rng;c=PAL[b.m][0][0] if b.m!=SOMBRE else '#565d69';e=min(.16,sx*.24);f=lambda x,y,z:b.o+b.B@A([x,y,z]);bloc(m,b.o,b.B.T,(sx*.55,sy,sz*.55),'#22242b',PEINT,.02)
    for x in(-1,1):
        for z in(-1,1):bloc(m,f(x*(sx-e),0,z*(sz-e)),b.B.T,(e,sy,e),ton(c,r.uniform(.9,1.1)),PEINT,.03)
    nb=max(1,int(round(b.t[1]/max(1.8,sx*2.4))));y=np.linspace(-sy,sy,nb+1)
    for q in range(nb):
        for a,c_ in(((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))):
            s=1 if q%2 else -1;p,q_=f(a[0]*(sx-.03),y[q] if s>0 else y[q+1],a[1]*(sz-.03)),f(c_[0]*(sx-.03),y[q+1] if s>0 else y[q],c_[1]*(sz-.03));tube(m,[p,q_],e*.42,ton(c,.85),PEINT,4,False)
            if nb<8 or q%2:tube(m,[f(a[0]*(sx-.03),y[q],a[1]*(sz-.03)),f(c_[0]*(sx-.03),y[q],c_[1]*(sz-.03))],e*.5,ORANGE if q%3==1 else ton(c,.95),PEINT,4,False)
def conteneur(ch,k,b,m,S):
    """caisse de transport : tôle ondulée, cadre, portes au bout, numéro"""
    r=b.rng;c=[ORANGE,'#4f6078','#8a4a36',CREME,'#3c4a5c'][int(r.integers(5))];sombre=ton(c,.62)
    for i,s,R,tu,tv,ep in faces(b):
        if not visibles(ch,k,R,[(0,0,tu/2,tv/2)]):continue
        if i==1:
            plaque(m,R,0,0,tu/2,tv/2,ton(c,.9),PEINT,.05)
            if s>0:
                for q in np.arange(-max(tu,tv)/2+.5,max(tu,tv)/2-.3,.7):pave(m,R,*((q,0,.1,tv/2-.2) if tu>tv else (0,q,tu/2-.2,.1)),.012,ton(c,.78),PEINT,.01)
            continue
        e=.11
        for x,y,w,h in((0,-tv/2+e,tu/2,e),(0,tv/2-e,tu/2,e),(-tu/2+e,0,e,tv/2-2*e),(tu/2-e,0,e,tv/2-2*e)):plaque(m,R,x,y,w,h,sombre,PEINT,.03)
        ondule(m,R,0,0,tu/2-2*e,tv/2-2*e,c,r)
        if tu>3.2:
            x=tu*r.uniform(-.25,.2);pave(m,R,x,.15,.95,.42,.012,CREME if c!=CREME else BLEUN,PEINT,.01);chiffre(m,R,x,.15,.52,str(r.integers(100,999)),NOIR if c!=CREME else CREME,.018)
            if r.random()<.5:x=-x+.4;pave(m,R,x,.1,.5,.55,.012,NOIR,PEINT,.01);main_noire(m,R,x,.02,.42,CREME,.018)
        else:
            for x in(-.42,.42):tube(m,[pt(R,x-.18*np.sign(x),-tv/2+.15,.03),pt(R,x-.18*np.sign(x),tv/2-.15,.03)],.028,ACIER,NU,5);pave(m,R,x,-.1,.2,.05,.07,ORANGE if c!=ORANGE else CREME,PEINT)
            pave(m,R,0,0,.02,tv/2-.25,.01,NOIR,MAT,.004)
def barricade(b,m,S):
    r=b.rng;sx,sy,sz=b.t/2;long_=0 if sx>sz else 2;L=b.t[long_];x=-L/2;P=[CREME,ORANGE,'#5b6d86','#8c4a34','#6b4a35','#444953'];ep=min(sx,sz)
    while x<L/2-.05:
        w=min(r.uniform(.3,.72),L/2-x);h=b.t[1]*r.uniform(.86,1.06);c=A([0.,-sy+h/2,0.]);c[long_]=x+w/2;d=A([ep*r.uniform(.6,.98)]*3);d[long_]=w/2-.015;d[1]=h/2;t=r.uniform(-.05,.05);ax=[b.B[:,0],b.B[:,1],b.B[:,2]];bloc(m,b.o+b.B@c,ax,d,P[r.integers(6)],PEINT,.03);x+=w
    for s in(-1,1):
        c=A([0.,sy*r.uniform(-.2,.5),0.]);c[2-long_]=s*(ep+.03);d=A([.03,.09,.03]);d[long_]=L/2;bloc(m,b.o+b.B@c,b.B.T,d,NOIR if s>0 else ACIER,PEINT,.015)
def caisson(ch,k,b,m,S):
    """caisse : cadre épais et croix"""
    r=b.rng;c=ton(['#7a5a3a','#5b6d86','#a95c39','#6b7c55'][int(r.integers(4))],1.)
    for i,s,R,tu,tv,ep in faces(b):
        if not visibles(ch,k,R,[(0,0,tu/2,tv/2)]):continue
        e=min(.13,tu*.12,tv*.12);R2=(R[0]-R[3]*.05,)+R[1:];plaque(m,R2,0,0,tu/2-e,tv/2-e,c,PEINT,.02)
        for x,y,w,h in((0,-tv/2+e,tu/2,e),(0,tv/2-e,tu/2,e),(-tu/2+e,0,e,tv/2-2*e),(tu/2-e,0,e,tv/2-2*e)):plaque(m,R,x,y,w,h,ton(c,1.25),PEINT,.03)
        if i!=1 and tu>1 and tv>1:
            l=math.hypot(tu,tv)/2-e*2.4;t=math.atan2(tv,tu);pave(m,dep(R,0,0,-.05,t),0,0,l,e*.7,.045,ton(c,1.15),PEINT)
            for q,w in _BB:rivet(menu(b.o),R,q*(tu/2-e),w*(tv/2-e),.04)
def statue(b,m,S):
    """gardien oumé : trapu, rond, un disque d'or pour visage"""
    r=b.rng;R=(b.o-A([0,b.t[1]/2,0]),b.B[:,0],-b.B[:,2],A([0,1.,0]));H=b.t[1];w=b.t[0]/2;c='#cdb092';pave(m,R,0,0,w,w,.9,'#bb9f80',PIERRE,.1)
    tour(m,R,0,0,[(w*.86,.9),(w*.98,1.6),(w*.9,H*.46),(w*.62,H*.60),(w*.5,H*.64)],c,PIERRE,12);tour(m,R,0,0,[(w*.45,H*.62),(w*.82,H*.70),(w*.9,H*.80),(w*.74,H*.92),(w*.3,H*.995),(0,H)],ton(c,1.06),PIERRE,12)
    F=rep(b.o+A([0,H*.29,0])+b.B[:,2]*w*.78,b.B[:,0],(0,1,0));anneau(m,F,0,0,.3,.52,.16,'#b89a78',PIERRE,14);tour(m,F,0,0,[(.3,.05),(.2,.14),(0,.17)],OR_,PIERRE,12)
    for s in(-1,1):p=lambda x,y,z:b.o+b.B@A([x*w*s,y-H/2,z*w]);tube(m,[p(.8,H*.55,0),p(1.0,H*.42,.35),p(.7,H*.34,.8),p(.2,H*.33,.98)],[.3,.26,.2,.16],ton(c,.96),PIERRE,8)
    F2=rep(b.o+A([0,-H*.16,0])+b.B[:,2]*w*.98,b.B[:,0],(0,1,0));anneau(m,F2,0,0,.2,.3,.05,OR_,PIERRE,12)
def colonne(b,m,S):
    r=b.rng;R=(b.o-A([0,b.t[1]/2,0]),b.B[:,0],-b.B[:,2],A([0,1.,0]));w=min(b.t[0],b.t[2])/2;H=b.t[1];p=[(w,0),(w,.7),(w*.8,1.),(w*.78,H*.5),(w*.8,H-1.2),(w,H-.8),(w,H)];tour(m,R,0,0,p,'#cdb092',PIERRE,14)
    for y in np.arange(1.,H-1,2.6):tour(m,R,0,0,[(w*.79,y),(w*.84,y+.06),(w*.84,y+.2),(w*.79,y+.26)],OR_,PIERRE,14)
def lit(b,m,S):
    r=b.rng;bloc(m,b.o-A([0,.05,0]),b.B.T,(b.t[0]/2,b.t[1]/2-.05,b.t[2]/2),'#4a4f5a',NU,.02);R=(b.o+A([0,b.t[1]/2-.1,0]),b.B[:,0],-b.B[:,2],A([0,1.,0]));w,l=b.t[0]/2-.04,b.t[2]/2-.04;c=['#7d3f34','#4c607a','#7a6a45','#5a4a5e'][int(r.integers(4))]
    pave(m,R,0,0,w,l,.1,CREME,MAT,.04);pave(m,R,r.uniform(-.05,.05),-l*.25,w+.03,l*.68,.15,c,MAT,.05);pave(m,dep(R,0,l*.75,0,r.uniform(-.2,.2)),0,0,w*.7,l*.18,.2,ton(CREME,1.1),MAT,.06)
def nervure(ch,k,b,m,S):
    """arc de coque : poutre à trous"""
    r=b.rng;c=hexa(PAL[b.m][0][int(r.integers(4))]) if b.m!=SOMBRE else hexa('#5a6272');L=int(np.argmax(b.t))
    for i,s,R,tu,tv,ep in faces(b):
        nb=max(1,int(round(max(tu,tv)/3.)));cu=tu>tv;Q=[((q+.5)/nb*tu-tu/2,0,tu/nb/2,tv/2) if cu else (0,(q+.5)/nb*tv-tv/2,tu/2,tv/nb/2) for q in range(nb)]
        for x,y,w,h in visibles(ch,k,R,Q):
            plaque(m,R,x,y,w,h,ton(c,r.uniform(.92,1.08)),PEINT,.06);l=min(w,h)
            if i!=L and l>.22 and not S.get('loin'):
                if max(w,h)>1:
                    disque(m,R,x,y,l*.55,'#191b21',MAT,8,.006);anneau(menu(pt(R,x,y)),R,x,y,l*.46,l*.62,.05,ton(c,.8),PEINT,10)
                for e in(-.8,.8):rivet(menu(pt(R,x,y)),R,*((x+e*w,y) if cu else (x,y+e*h)),.055)
# ------------------------------------------------------------------ dispersion des objets
def semer_details(ch,k,b,S):
    import details as D
    r=b.rng;genre=S.get('genre','epave');dens=S.get('dens',1.)
    if b.base in('Crane','Fulgurite') or b.m in(ROCHE,VERRE,DORE,FERME) or S.get('loin') or b.base in GRIMPE and genre!='x':return
    oum=b.m==PALE
    for i,s,R,tu,tv,ep in faces(b):
        up=R[3][1]
        if abs(up)<.05 and tu>1.5 and tv>1.7:
            x=-tu/2+r.uniform(.6,1.2);tient=None
            while x<tu/2-.6:
                h0=pt(R,x,tv/2-.1,.42);y0=ch.sol(h0);bas=h0[1]-(tv-.1);yb=max(y0,bas);H=min(ch.plafond(h0),h0[1]+.1)-yb;dehors=ch.plafond(h0)>1e2;st=('oume' if oum else genre if not dehors else 'dehors_camp' if genre=='camp' else 'dehors')
                surmur=yb-bas                                                 # part du mur sous le sol
                def pose(f,y,Hl,larg=.75):
                    Q=[pt(R,x+a,yy,zz) for a in(-larg,0,larg) for yy in(y-tv/2+.2,y-tv/2+min(Hl,2.4)*.5,y-tv/2+min(Hl,2.4)-.1) for zz in(.12,.34)];P=[pt(R,x+a,yy,-.04) for a in(-larg,larg) for yy in(y-tv/2+.2,y-tv/2+min(Hl,2.4)-.1)]
                    if ch.dedans(Q,k).any() or not ch.dedans(P).all():return False
                    o=pt(R,x,y-tv/2,.0)
                    if ch.gene(o+A([0,1,0])+R[3]*.3):return False
                    f(detail(o),(o,R[1],R[2],R[3]),Hl,r,S);return True
                if H>1.8 and y0>-500 and yb-y0<.4:
                    fait=False
                    if r.random()<.80*dens and D.MURS[st]:
                        for _ in range(3):
                            if pose(D.tire(r,S.get('murs') or D.MURS[st]),surmur,H):fait=True;break
                    if r.random()<(.42 if fait else .75)*dens:pose(D.tire(r,S.get('pieds') or D.PIEDS[st]),surmur,H,.6)
                y=surmur+4.4+r.uniform(-.4,.6)                               # au-dessus, sur les hauts murs
                while y<tv-2. and not oum and y0>-1e4:
                    if r.random()<.42*dens:pose(D.LIBRES[int(r.integers(len(D.LIBRES)))],y,min(3.,tv-y))
                    y+=r.uniform(2.6,4.)
                x+=r.uniform(1.5,2.7)/max(.5,dens)
            # sable contre les murs du dehors
            if not S.get('propre') and tu>2:
                for q in range(max(1,int(tu/7))):
                    x=r.uniform(-.5,.5)*(tu-1.5);p=pt(R,x,tv/2-.1,.5)
                    if ch.plafond(p)<1e2 and not oum:continue
                    y=ch.ter(p[0],p[2]);y0=ch.sol(p)
                    if abs(y0-y)>.12 or y<p[1]-tv or r.random()>.8*S.get('sable',1.):continue
                    L=min(r.uniform(2.5,7.),(tu/2-abs(x))*2+1.);o=pt(R,x,0,0);o[1]=y
                    if L<1.4 or ch.gene(o,.8) or ch.dedans([o+R[3]*.5+R[1]*a+A([0,.3,0]) for a in(-L*.4,0,L*.4)],k).any():continue
                    D.congere(detail(o),(o,R[1],R[2],R[3]),L,r.uniform(.35,.95),r.uniform(.9,1.9),r)
            # bord déchiré en haut des coques
            if b.m in(COQUE,ROUILLE) and ep<1.4 and s>0 and S.get('dechire',genre=='epave') and tv>2:
                p=pt(R,0,tv/2+.4,-ep/2)
                if not ch.dedans([p],k)[0] and ch.plafond(p)>1e2:D.lambeaux(detail(p),(pt(R,0,tv/2,-ep/2),R[1],R[2],R[3]),tu,r,PAL[b.m][0][0])
        elif up<-.95 and tu*tv>5 and not oum and D.HAUTS[genre]:              # plafonds
            for q in range(max(1,int(tu*tv/7.5*dens))):
                x,y=r.uniform(-.5,.5)*(tu-1.2),r.uniform(-.5,.5)*(tv-1.2);p=pt(R,x,y,.05)
                if ch.dedans([p],k)[0]:continue
                H=p[1]-ch.sol(p)
                if H<2.75 or H>40:continue
                l=r.uniform(.9,2.);t=0. if r.random()<.5 else math.pi/2;Rr=dep(R,x,y,0,t)
                if ch.dedans([pt(Rr,a,0,.1) for a in(-l,l)],k).any() or not ch.dedans([pt(Rr,a,0,-.05) for a in(-l,l)]).all():continue
                S['_l']=l;D.tire(r,D.HAUTS[genre])(detail(p),Rr,H,r,S)
        elif up>.95 and tu*tv>4 and b.m==SOMBRE:                              # sols : taches, boulons, traces
            for q in range(int(tu*tv/6*dens)):
                x,y=r.uniform(-.5,.5)*(tu-1),r.uniform(-.5,.5)*(tv-1);p=pt(R,x,y,.06)
                if ch.dedans([p,p+A([0,.4,0])],k).any() or ch.sol(p+A([0,.1,0]))>p[1]+.05 or ch.gene(p):continue
                m=detail(p);z=r.random();Rr=dep(R,x,y,0,r.uniform(0,6))
                if z<.25:
                    for a in range(int(r.integers(2,6))):roue(m,Rr,r.normal(0,.3),r.normal(0,.3),r.uniform(.04,.09),6,.03,ACIER,NU)
                elif z<.36 and ch.plafond(p)>1e2:tache(m,Rr,0,0,r.uniform(.4,1.1),D.SABLE,r,MAT,z=.014,asp=1.7)      # le sable n'entre pas sous un toit
                elif z<.44:
                    for a in range(4):plat(m,Rr,[(a*.22-.5,-.3),(a*.22-.4,-.3),(a*.22-.2,.3),(a*.22-.3,.3)],CREME if a%2 else ORANGE,MAT,.012)
                elif z<.56:D.ferraille(m,(p-A([0,.06,0]),R[1],A([0,1.,0]),R[2]),2,r,S)
_CU=[(0,1,3),(0,3,2),(4,5,7),(4,7,6),(0,1,5),(0,5,4),(2,3,7),(2,7,6),(0,2,6),(0,6,4),(1,3,7),(1,7,5)]
def ombre_relief(f,x0,x1,z0,z1,pas=3.6,trou=None):
    """le relief en plus grossier, un peu rentré : il ne sert qu'aux ombres portées"""
    xs=np.arange(x0,x1+.1,pas);zs=np.arange(z0,z1+.1,pas);X,Z=np.meshgrid(xs,zs);e=1.2;Y=f(X,Z);nx=-(f(X+e,Z)-f(X-e,Z))/(2*e);nz=-(f(X,Z+e)-f(X,Z-e))/(2*e);l=np.sqrt(nx**2+nz**2+1);n=len(xs)
    P=np.stack([X-nx/l*.5,Y-.5/l,Z-nz/l*.5],-1).reshape(-1,3);N=np.stack([nx/l,1/l,nz/l],-1).reshape(-1,3);F=[]
    for j in range(len(zs)-1):
        for i in range(n-1):
            if trou and trou((xs[i]+xs[i+1])/2,(zs[j]+zs[j+1])/2):continue
            a=j*n+i;F+=[(a,a+n,a+1),(a+1,a+n,a+n+1)]
    MAILLES.setdefault('ombre_relief%d'%len(MAILLES),M()).add(P,N,'#000000',MAT,F)
def p_ok(b):
    if b.o[1]>36 and b.t[0]*b.t[2]>60 and b.B[1,1]>.99 and b.t[1]<3:return False      # les planchers perchés à 40 m ne mettent pas le camp dans le noir
    return max(b.t)>.5 and sorted(b.t)[1]>.15
def ombre(b):
    """la boîte du bloc, un peu rentrée, qui ne sert qu'aux ombres portées"""
    h=np.maximum(b.t/2-.06,b.t*.3);P=[b.o+b.B@(h*A([x,y,z])) for x in(-1,1) for y in(-1,1) for z in(-1,1)]
    MAILLES.setdefault('ombre_%d_%d'%(b.o[0]//60,b.o[2]//60),M()).add(P,[p-b.o for p in P],'#000000',MAT,_CU)
def dessiner(ch,k,b,S):
    if p_ok(b):ombre(b)
    m=coque_(S.get('morceau',b.gr)+('' if S.get('loin') else '_%d_%d'%(b.o[0]//26,b.o[2]//26)));n=b.base;p=min(b.t);b.dec=b.rng.uniform(0,.012)
    if n=='Conteneur':return conteneur(ch,k,b,m,S)
    if n=='Barricade':return barricade(b,m,S)
    if n in('Caisse','Socle') and p>.6 and b.m!=DORE:return caisson(ch,k,b,m,S)
    if n in('Crane','Fulgurite'):
        import mises_en_scene as mi
        m=MAILLES.setdefault('grand_%s'%b.nom+b.gr[:2],M());bas=b.o-A([0,b.t[1]/2,0])
        return mi.crane(m,bas+A([-1.2,1.1,0]),0.,3.3,b.rng) if n=='Crane' else mi.fulgurite(m,bas+A([0,1.,0]),b.t[1]*1.15,b.rng)
    if n=='Statue':return statue(b,m,S)
    if n=='Colonne':return colonne(b,m,S)
    if n in('Lit','PetitLit','Couchette'):return lit(b,m,S)
    if n in('Pylone','Patte','Mat','Antenne','Grue') and p>.45:return treillis(b,m,S)
    if n in('Nervure','Cote','Arc','Arceau') and b.m!=PALE:return nervure(ch,k,b,m,S)
    if b.m in(ROCHE,VERRE) and p>.5:return rocher(ch,k,b,m,S)
    if p<.13 and b.m in(PALE,VERRE,ROCHE):
        for i,s,R,tu,tv,ep in faces(b):plaque(m,R,0,0,tu/2,tv/2,['#33424c','#d8c49a','#c4933a','#444953','#5b6d86','#a95c39','#4fb8ae'][b.m],LUEUR if n=='Voyant' else [VITRE,MAT,PIERRE,PEINT,PEINT,PEINT,VITRE][b.m],.01)
        return
    f={PALE:face_pierre,DORE:face_or,ROCHE:face_pierre,VERRE:face_pierre}.get(b.m,face_metal)
    for i,s,R,tu,tv,ep in faces(b):f(ch,k,b,m,i,s,R,tu,tv,ep,S)
def habiller(nom,terre,styles,extra=None,dessin=None):
    """styles : début du nom du lieu -> réglages. extra(ch) : pièces posées à la main. dessin(ch,k,b) : remplace le style par défaut"""
    O=blocs.O;L,gene=lire(O);ch=Champ(L,terre,gene);MAILLES.clear();import details as D;D.CASSE.clear();cherche=lambda g:next((dict(v) for k,v in styles.items() if g.startswith(k)),{})
    for k,b in enumerate(ch.L):
        if dessin:ombre(b);dessin(ch,k,b);continue
        S=cherche(b.gr);ch.gal=S.get('galerie',False);dessiner(ch,k,b,S);semer_details(ch,k,b,S)
    if extra:extra(ch)
    # les blocs habillés ne gardent que leur collision
    nus={(b.gr,b.nom) for b in ch.L}
    for i,t in enumerate(O):
        O[i]=re.sub(r'(\[node name="([^"]+)" type="StaticBody3D" parent="([^"]+)"[^\]]*\]\n(?:(?!\[node ).*\n)*?matiere = \d)',lambda q:q[1]+('\nnu = true' if (q[3],q[2]) in nus else ''),t)
    b=b'';d={}
    T={}
    for n,m in MAILLES.items():
        if not m.k:continue
        P,N,C,U,W,F=m.fini();e={'n':len(P),'nf':len(F)};q=n.split('_')[0];T[q]=T.get(q,0)+len(F)
        for q,x in zip(('v','n_','c','u','w','f'),(P,N,C,U,W,F)):e[q]=len(b);b+=x.tobytes()
        d[n]=e
    open(f'/tmp/{nom}_habits.bin','wb').write(b);json.dump(dict(mailles=d,casse=D.CASSE),open(f'/tmp/{nom}_habits.json','w'));print('habillage',len(ch.L),'blocs,',len(d),'maillages,','triangles :',T,'cassables :',len(D.CASSE))
    O.append('[node name="Habits" parent="." instance=ExtResource("habits")]\n')
