"""Calcule quelles salles on voit depuis chaque endroit d'une zone. Le jeu ne dessine que celles-là : rien ne manque à l'écran, rien n'est dessiné pour rien.
Usage, après toute fabrication d'une zone :
  godot --headless -s outils/vues.gd -- grottes aqueduc temple     puis     python3 outils/vues.py grottes aqueduc temple
Il faut : pip install embreex scipy. Écrit scenes/region/<zone>_vues.tres, lu par scripts/vues.gd."""
import sys,os,json,base64,time,numpy as np
from scipy.spatial import cKDTree
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
FIN,GROS=2.,4.                      # pas des points de mesure, et des cases gardées
RAYONS=int(os.environ.get('RAYONS',4000))
def lire(zone):
    d=json.load(open(f'/tmp/vues_{zone}.json'));b=open(f'/tmp/vues_{zone}.bin','rb').read();o=0;T=[];Q=[];OB=[];OQ=[]
    for k,v in enumerate(d['vues']):
        n=int(v['tri']);t=np.frombuffer(b,'f4',n*9,o).reshape(-1,3,3);o+=n*36;m=int(v['objets']);p=np.frombuffer(b,'f4',m*3,o).reshape(-1,3);o+=m*12
        T.append(t);Q.append(np.full(n,k));OB.append(p);OQ.append(np.full(m,k))
    return d,np.vstack(T).astype(float),np.hstack(Q),np.vstack(OB),np.hstack(OQ)
def calculer(zone,montrer=False):
    t0=time.time();d,T,Q,OB,OQ=lire(zone);noms=[v['nom'] for v in d['vues']];S=rs.EmbreeScene();TriangleMesh(S,T.astype('f4'))
    N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);N/=-(np.linalg.norm(N,axis=1)[:,None]+1e-12)      # Godot : face visible dans le sens horaire
    # chaque triangle porte sa salle, et celles dont un objet est posé contre lui : on ne verra pas un champignon apparaître
    M=(1<<Q).astype(np.int64);c=T.mean(1);A=cKDTree(c)
    for k in range(len(noms)):
        p=OB[OQ==k]
        if len(p):
            for l in A.query_ball_point(p,1.5):M[l]|=1<<k
    def ray(o,v):r=S.run(o.astype('f4'),v.astype('f4'),output=True);return r['primID'],r['tfar']
    lo=np.floor(T.min((0,1))/GROS)*GROS;hi=np.ceil(T.max((0,1))/GROS)*GROS;sh=np.round((hi-lo)/FIN).astype(int);ix=np.stack(np.meshgrid(*[np.arange(a) for a in sh],indexing='ij'),-1).reshape(-1,3);P=lo+(ix+.5)*FIN+(.013,.007,.017)
    # l'air : autour, presque toutes les parois se présentent de face
    v=np.array([(x,y,z) for x in(-1,0,1) for y in(-1,0,1) for z in(-1,0,1) if x or y or z],float)+.0131;v/=np.linalg.norm(v,axis=1)[:,None];face=np.zeros(len(P));tot=np.zeros(len(P));bas=np.zeros(len(P),bool)
    for w in v:
        i,t=ray(P,np.tile(w,(len(P),1)));h=i>=0;tot+=h;face+=h&(N[np.maximum(i,0)]@w<0)
        if w[1]<-.98:bas=h&(N[np.maximum(i,0)]@w<0)
    air=(tot>13)&(face>=tot*.9)&bas;P=P[air];print(zone,noms,'triangles',len(T),'points',len(P),round(time.time()-t0),'s')
    r=np.random.default_rng(4);k=np.arange(RAYONS)+.5;y=1-2*k/RAYONS;q=np.sqrt(1-y*y);D=np.stack([np.cos(k*2.399963)*q,y,np.sin(k*2.399963)*q],1);V=np.zeros(len(P),np.int64);part=np.zeros((len(P),len(noms)),np.float32)
    for w in D:
        i,t=ray(P,w+r.normal(0,.012,(len(P),3)));h=i>=0;V[h]|=M[i[h]]
        if montrer:part[np.flatnonzero(h),Q[i[h]]]+=1
    # cases gardées : tout ce qu'on voit depuis la case et ses voisines, pour ne jamais être en retard
    g=np.round((hi-lo)/GROS).astype(int);C=((P-lo)/GROS).astype(int);G=np.zeros(g,np.int64)
    for a in(-1,0,1):
        for b in(-1,0,1):
            for e in(-1,0,1):
                # un point compte pour sa case, et pour la voisine s'il en est à moins de 2,1 m
                f=(P-lo)-C*GROS;ok=np.ones(len(P),bool)
                for x,s in enumerate((a,b,e)):
                    if s<0:ok&=f[:,x]<2.1
                    if s>0:ok&=f[:,x]>GROS-2.1
                n=C+(a,b,e);ok&=np.all((n>=0)&(n<g),1);np.bitwise_or.at(G,tuple(n[ok].T),V[ok])
    os_=G.transpose(1,2,0).reshape(g[1]*g[2],g[0]).astype('<u2');data=base64.b64encode(os_.tobytes()).decode()      # une ligne par (y, z), une colonne par x
    assert len(noms)<=16
    open(f'scenes/region/{zone}_vues.tres','w').write(f'''[gd_resource type="Image" format=4]

[resource]
data = {{
"data": PackedByteArray("{data}"),
"format": "RedGreen",
"height": {os_.shape[0]},
"mipmaps": false,
"width": {os_.shape[1]}
}}
metadata/origine = Vector3({lo[0]:g}, {lo[1]:g}, {lo[2]:g})
metadata/cases = Vector3i({g[0]}, {g[1]}, {g[2]})
metadata/pas = {GROS}
metadata/noms = PackedStringArray({', '.join('"%s"'%n for n in noms)})
''')
    u=G[G>0];nb=np.array([bin(int(x)).count('1') for x in u]);print('  cases',len(u),'sur',G.size,'; salles dessinées : moyenne %.1f, au plus %d'%(nb.mean(),nb.max()),round(time.time()-t0),'s');return d,noms,P,V,part/RAYONS
if __name__=='__main__':
    for z in sys.argv[1:] or ['grottes','aqueduc','temple']:calculer(z)
