"""Le décor qui se voit mais n'arrête rien (étals, tas de tôle, tentures, grandes feuilles) doit quand même cacher Soren aux pirates.
Relit ce que outils/regard.gd a sorti, garde ce qui bouche vraiment la vue loin des murs, et en fait des écrans pour la seule couche du regard.
python3 outils/regard.py dunes_region aqueduc temple   puis   godot --headless -s outils/regard_range.gd -- dunes_region aqueduc temple"""
import json,sys,collections,numpy as np
from scipy import ndimage
C=.25;F=3;P=C/F                                         # case d'un quart de mètre, elle-même vue en 3x3x3
SANS={'ombre','flot','rai','transparent','eau','halo','lueur','brume'}
def semer(t,pas):
    """des points sur chaque triangle, serrés de pas"""
    a,b,c=t[:,0],t[:,1],t[:,2];n=np.maximum(np.ceil(np.maximum(np.linalg.norm(b-a,axis=1),np.maximum(np.linalg.norm(c-a,axis=1),np.linalg.norm(c-b,axis=1)))/pas).astype(int),1);n=np.minimum(n,400)
    for k in np.unique(n):
        q=np.nonzero(n==k)[0];u,v=np.meshgrid(np.arange(k+1)/k,np.arange(k+1)/k);w=u+v<=1.0001;u,v=u[w],v[w];l=max(1,400_000//len(u))
        for i in range(0,len(q),l):
            r=q[i:i+l];p=a[r][:,None]+(b-a)[r][:,None]*u[None,:,None]+(c-a)[r][:,None]*v[None,:,None];yield p.reshape(-1,3),np.repeat(r,len(u))
for zone in sys.argv[1:]:
    d=json.load(open(f'/tmp/regard_{zone}.json'));B=np.fromfile(f'/tmp/regard_{zone}.bin','<f4');T=[];tout=collections.Counter()
    def lire(k):
        L=[o for o in d[k] if o['matiere'] not in SANS and not any(x in o['nom'] for x in('ombre_','Porte','Lointain'))];t=np.concatenate([B[o['o']//4:o['o']//4+o['n']*9].reshape(-1,3,3) for o in L]);q=np.concatenate([np.full(o['n'],i) for i,o in enumerate(L)]);return t.astype(float),q,[o['nom'] for o in L]
    V,vi,vn=lire('vus');S,_,_=lire('solides')
    for a in d['aires']:
        o=np.array([a['x'],a['y'],a['z']],float);N=np.array([int(a['l']/C),8,int(a['h']/C)])          # deux mètres de haut
        dans=lambda t:((t.max(1)>o-.3)&(t.min(1)<o+N*C+.3)).all(1)
        g=np.zeros(N*F,bool);qui={};t=V[dans(V)];ti=vi[dans(V)];nom=np.full(N,-1)
        for p,q in semer(t,P*.7):i=np.floor((p-o)/P).astype(int);m=((i>=0)&(i<N*F)).all(1);i=i[m];g[i[:,0],i[:,1],i[:,2]]=True;j=i//F;nom[j[:,0],j[:,1],j[:,2]]=ti[q[m]]
        s=np.zeros(N+4,bool);t=S[dans(S)]
        for p,_ in semer(t,C*.6):i=np.floor((p-o)/C).astype(int)+2;m=((i>=0)&(i<N+4)).all(1);i=i[m];s[i[:,0],i[:,1],i[:,2]]=True
        s=ndimage.binary_dilation(s,np.ones((3,1,3)))[2:-2,2:-2,2:-2]                                 # contre un mur, le mur suffit
        G=g.reshape(N[0],F,N[1],F,N[2],F);px=G.any(1).mean((2,4));pz=G.any(5).mean((1,3));plein=(np.maximum(px,pz)>=.55)&~s;plein[:,0]=False
        lab,n=ndimage.label(plein,np.ones((3,3,3)));garde=np.zeros_like(plein);c=collections.Counter()
        for k,b in enumerate(ndimage.find_objects(lab),1):
            e=[(x.stop-x.start)*C for x in b];haut=b[1].stop*C
            if max(e[0],e[2])>=.5 and haut>=.75 and b[1].start*C<1.3:
                w=lab[b]==k;garde[b]|=w;z=nom[b][w];c[vn[np.bincount(z[z>=0]).argmax()]]+=int(w.sum())
        # du plus grand pavé au plus petit : quelques centaines de boîtes au lieu de milliers de cases
        r=garde.copy();L=[]
        for x,y,z in np.argwhere(garde):
            if not r[x,y,z]:continue
            x1=x+1
            while x1<N[0] and r[x1,y,z]:x1+=1
            z1=z+1
            while z1<N[2] and r[x:x1,y,z1].all():z1+=1
            y1=y+1
            while y1<N[1] and r[x:x1,y1,z:z1].all():y1+=1
            r[x:x1,y:y1,z:z1]=False;L.append([*(o+np.array([x,y,z])*C),*(np.array([x1-x,y1-y,z1-z])*C)])
        T+=L;tout+=c;print(zone,a['nom'],'cases',int(garde.sum()),'boites',len(L),c.most_common(9))
    json.dump(T,open(f'/tmp/regard_{zone}_ecrans.json','w'),default=float)
