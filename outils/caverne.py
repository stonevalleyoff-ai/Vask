"""Moteur de cavernes : on creuse et on remplit un champ de distance, puis on en tire un maillage éclairé d'avance.
d > 0 : roche, d < 0 : air. Un pas de grille = PAS mètres. Utilisé par grottes.py."""
import numpy as np
from scipy.ndimage import map_coordinates
from skimage.measure import marching_cubes
PAS=1.
class Caverne:
    def __init__(s,lo,hi,graine=3):
        s.lo=np.array(lo,float);s.n=(np.ceil((np.array(hi)-s.lo)/PAS)+1).astype(int);s.d=np.full(s.n,6.,'f4');r=np.random.default_rng(graine);s.G=r.normal(size=(48,48,48)).astype('f4')
    def grille(s,lo,hi):
        a=np.clip(np.floor((np.array(lo)-s.lo)/PAS).astype(int),0,s.n-1);b=np.clip(np.ceil((np.array(hi)-s.lo)/PAS).astype(int)+1,1,s.n)
        return tuple(slice(a[i],b[i]) for i in range(3)),*np.meshgrid(*[s.lo[i]+PAS*np.arange(a[i],b[i],dtype='f4') for i in range(3)],indexing='ij')
    def bruit(s,x,y,z,e,o=1):
        f=0;a=1
        for i in range(o):f=f+a*map_coordinates(s.G,[(x/e+7*i)%48,(y/e+3*i)%48,(z/e+11*i)%48],order=1,mode='grid-wrap').reshape(x.shape);e=e/2.1;a*=.5
        return f
    def creuser(s,sl,v,k=2.):o=s.d[sl];h=np.clip(k-np.abs(o-v),0,None)/k;s.d[sl]=np.minimum(o,v)-h*h*k*.25
    def remplir(s,sl,v,k=1.):v=-v;o=s.d[sl];h=np.clip(k-np.abs(o-v),0,None)/k;s.d[sl]=np.maximum(o,v)+h*h*k*.25
    # --- vides
    def salle(s,c,r,sol,rugueux=1.4,ech=9.,puiss=2.4,k=2.5):
        """ellipsoïde bosselé, coupé par un sol : hauteur, ou fonction(x,z)"""
        c,r=np.array(c,float),np.array(r,float);sl,x,y,z=s.grille(c-r-4,c+r+4);q=(np.abs((x-c[0])/r[0])**puiss+np.abs((y-c[1])/r[1])**puiss+np.abs((z-c[2])/r[2])**puiss)**(1/puiss)
        v=(q-1)*min(r)*(1+0*q)+s.bruit(x,y,z,ech,3)*rugueux
        f=(sol(x[:,0,:],z[:,0,:])[:,None,:] if callable(sol) else sol)-y;h=np.clip(1.6-np.abs(v-f),0,None)/1.6;s.creuser(sl,np.maximum(v,f)+h*h*.4,k)
    def galerie(s,pts,r,rugueux=.7,k=2.,haut=1.25,plat=True):
        """tunnel le long de points au sol (x,y,z) ; r : rayon ou liste"""
        p=[np.array(a,float) for a in pts];r=r if isinstance(r,(list,tuple)) else [r]*len(p)
        for i in range(len(p)-1):
            a,b=p[i],p[i+1];m=max(r)*1.6+4;sl,x,y,z=s.grille(np.minimum(a,b)-m,np.maximum(a,b)+m);d=b-a;t=np.clip(((x-a[0])*d[0]+(z-a[2])*d[2]+(y-a[1])*d[1]*0)/(d[0]**2+d[2]**2+1e-6),0,1) if plat else np.clip(((x-a[0])*d[0]+(y-a[1])*d[1]+(z-a[2])*d[2])/(d@d),0,1)
            R=r[i]+(r[i+1]-r[i])*t;yy=a[1]+d[1]*t+(R*.55 if plat else 0);v=np.sqrt((x-a[0]-d[0]*t)**2+((y-yy)/haut)**2+(z-a[2]-d[2]*t)**2)-R+s.bruit(x,y,z,5.,2)*rugueux
            if plat:f=a[1]+d[1]*t-y+s.bruit(x,y*0,z,4.)*.10;v=np.maximum(v,f)
            s.creuser(sl,v,k)
    def boite_vide(s,x,y,z,rugueux=.25,k=.8):
        lo=np.array([x[0],y[0],z[0]]);hi=np.array([x[1],y[1],z[1]]);sl,X,Y,Z=s.grille(lo-3,hi+3);s.creuser(sl,s._boite(X,Y,Z,lo,hi,.4)+s.bruit(X,Y,Z,4.,1)*rugueux*(Y>y[0]+.8),k)
    @staticmethod
    def _boite(X,Y,Z,lo,hi,rr):
        c,h=(lo+hi)/2,(hi-lo)/2-rr;q=[np.abs(P-c[i])-h[i] for i,P in enumerate((X,Y,Z))];return np.sqrt(sum(np.maximum(a,0)**2 for a in q))+np.minimum(np.maximum(np.maximum(q[0],q[1]),q[2]),0)-rr
    # --- pleins
    def corniche(s,x,y,z,rugueux=.5,k=1.2,rr=.6):
        """replat de roche : le dessus reste plat"""
        lo=np.array([x[0],y[0],z[0]]);hi=np.array([x[1],y[1],z[1]]);sl,X,Y,Z=s.grille(lo-4,hi+4);b=s.bruit(X,Y,Z,5.,2)*rugueux*np.clip((hi[1]-.6-Y)/1.5,0,1);s.remplir(sl,np.maximum(s._boite(X,Y,Z,lo,hi,rr)+b,Y-hi[1]),k)
    def pilier(s,x,z,y0,y1,r0,r1,rugueux=.7,k=3.):
        """colonne qui s'évase aux deux bouts"""
        m=max(r0,r1)+6;sl,X,Y,Z=s.grille((x-m,y0-1,z-m),(x+m,y1+1,z+m));t=np.clip((Y-y0)/(y1-y0),0,1);R=r0+(r1-r0)*t-.45*min(r0,r1)*np.sin(np.pi*t);s.remplir(sl,np.maximum(np.hypot(X-x,Z-z)-R+s.bruit(X,Y,Z,5.,2)*rugueux,np.maximum(y0-Y,Y-y1)),k)
    def racine(s,pts,r,k=.8,rugueux=.12,plat=None):
        """capsules enchaînées : racines, ossements. plat : aplatit le dessus pour y marcher"""
        p=[np.array(a,float) for a in pts];r=r if isinstance(r,(list,tuple)) else [r]*len(p)
        for i in range(len(p)-1):
            a,b=p[i],p[i+1];m=max(r)+3;sl,x,y,z=s.grille(np.minimum(a,b)-m,np.maximum(a,b)+m);d=b-a;t=np.clip(((x-a[0])*d[0]+(y-a[1])*d[1]+(z-a[2])*d[2])/(d@d+1e-9),0,1);R=r[i]+(r[i+1]-r[i])*t;v=np.sqrt((x-a[0]-d[0]*t)**2+(y-a[1]-d[1]*t)**2+(z-a[2]-d[2]*t)**2)-R+s.bruit(x,y,z,2.5)*rugueux
            if plat:v=np.maximum(v,y-(a[1]+d[1]*t+R*plat))
            s.remplir(sl,v,k)
    def pendentif(s,x,z,y,l,r):s.racine([(x,y+1.5,z),(x,y-l*.4,z),(x,y-l,z)],[r,r*.5,.12],1.6,.2)
    # --- lecture
    def v(s,P,o=1):return map_coordinates(s.d,((P-s.lo)/PAS).T,order=o,mode='nearest')
    def pente(s,P,e=.7):
        g=np.stack([s.v(P+np.eye(3)[i]*e)-s.v(P-np.eye(3)[i]*e) for i in range(3)],-1);return -g/(np.linalg.norm(g,axis=1,keepdims=True)+1e-9)
    def maille(s):
        s.d[[0,-1]]=3;s.d[:,[0,-1]]=3;s.d[:,:,[0,-1]]=3;v,f,_,_=marching_cubes(s.d,0,spacing=(PAS,)*3);return v+s.lo,f
    def sol(s,x,z,y):
        """hauteur du sol sous (x,y,z)"""
        ys=np.arange(y,y-40,-.1);q=s.v(np.stack([np.full_like(ys,x),ys,np.full_like(ys,z)],-1));i=np.flatnonzero(q>0);return float(ys[i[0]]) if len(i) else y-40.
    # --- lumière
    def ombre(s,P,L,n=26):
        """part de lumière qui arrive de L en P : marche douce dans le champ"""
        d=L-P;l=np.linalg.norm(d,axis=1);o=np.ones(len(P));
        for t in np.linspace(.04,.94,n):q=s.v(P+d*t);o=np.minimum(o,np.clip(.5-q*1.6/(1+.12*l*t),0,1))
        return o
    def eclaire(s,P,N,lampes,ambiant,jour=()):
        """lampes : (position, couleur, portée, force, doux). Rend une couleur linéaire par point.
        s.part garde, pour chaque point, la part de lumière venue des êtres vivants et celle venue du jour (couleurs citées dans jour)"""
        P=np.asarray(P,float);Q=P+N*.55;C=np.zeros((len(P),3));occ=np.zeros(len(P))
        for t,w in((1.,.30),(2.5,.28),(5.,.24),(9.,.18)):occ+=w*np.clip(-s.v(P+N*t)/t,0,1)
        C+=(occ**1.3)[:,None]*ambiant(P,N);D=np.zeros((len(P),2));lu=np.array([.30,.50,.20])
        for p,c,r,f,doux in lampes:
            p=np.array(p,float);d=p-Q;l=np.linalg.norm(d,axis=1);i=np.flatnonzero(l<r)
            if not len(i):continue
            nl=np.sum(N[i]*d[i],1)/(l[i]+1e-6);e=np.clip((nl+doux)/(1+doux),0,1)*(1-(l[i]/r)**2)**2*f/(1+(l[i]/(r*.42))**2);j=np.flatnonzero(e>.004)
            if len(j):w=e[j]*s.ombre(Q[i[j]],p[None]);C[i[j]]+=w[:,None]*np.array(c);D[i[j],int(tuple(c) in jour)]+=w*(np.array(c)@lu)
        s.part=np.clip(D/(C@lu+1e-6)[:,None],0,1);return C
