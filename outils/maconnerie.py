"""Pierre taillée : on assemble des volumes exacts (manifold3d), on casse, on use, puis on en tire un maillage prêt à éclairer.
Repère du jeu : y en haut. Utilisé par aqueduc_pierre.py."""
import numpy as np, manifold3d as m3
M,CS=m3.Manifold,m3.CrossSection
pi=np.pi
def bo(x,y,z):
    a=np.array([min(x),min(y),min(z)],float);b=np.array([max(x),max(y),max(z)],float);return M.cube(tuple(b-a)).translate(tuple(a))
def cy(x,z,y0,y1,r0,r1=None,n=16,tour=0.):return M.cylinder(y1-y0,r0,r1 if r1 is not None else r0,n).rotate((0,0,tour)).rotate((-90,0,0)).translate((x,y0,z))
def xy(poly,z0,z1):return CS([np.array(poly if aire(poly)>0 else poly[::-1],float)]).extrude(z1-z0).translate((0,0,z0))
def aire(p):p=np.array(p,float);q=np.roll(p,-1,0);return float(np.sum(p[:,0]*q[:,1]-q[:,0]*p[:,1])/2)
def zy(poly,x0,x1):
    """profil (z, y) tiré le long de x"""
    return xy(poly,0,x1-x0).transform(np.array([[0,0,1,x0],[0,1,0,0],[1,0,0,0]],float))
def ouv(c,l,y0,ys,n=10,e=1.):
    """contour d'une ouverture en plein cintre : milieu, demi-largeur, bas, naissance de l'arc"""
    return [(c-l,y0),(c+l,y0)]+[(c+l*np.cos(a),ys+l*e*np.sin(a)) for a in np.linspace(0,pi,n)]
def rect(a,b,c,d):return [(a,c),(b,c),(b,d),(a,d)]
def tourne(m,x,z,a):
    """tourne autour de la verticale de (x,z)"""
    return m.translate((-x,0,-z)).rotate((0,np.degrees(a),0)).translate((x,0,z))
def anneau(x,z,y0,y1,r0,r1,n=32):return cy(x,z,y0,y1,r1,n=n)-cy(x,z,y0-1,y1+1,r0,n=n)
def casse(x,y,z,r,g=0,e=(1,1,1)):
    """un éclat de pierre en creux : boule cabossée à grosses facettes"""
    q=np.random.default_rng(int(abs(x*7+y*13+z*3)*10)+g);k=q.normal(size=(9,3));k/=np.linalg.norm(k,axis=1)[:,None];a=q.uniform(.62,.95,9)
    m=M.sphere(1.25,10)
    for u,v in zip(k,a):m=m.trim_by_plane(tuple(-u),-float(v))
    return m.scale(tuple(r*np.array(e,float))).translate((x,y,z))
def moellon(x,y,z,t,g=0):
    """un bloc tombé, de travers"""
    q=np.random.default_rng(int(abs(x*11+z*5)*10)+g);return casse(0,0,0,.62,g+int(abs(x)*3)).scale(tuple(np.array(t)*q.uniform(.85,1.15,3))).rotate(tuple(q.uniform(-22,22,3)+np.array([0,q.uniform(0,360),0]))).translate((x,y,z))
def colonne(x,z,y0,y1,r=1.05,n=14,haut=True):
    f=cy(x,z,y0+.9,y1-(1.1 if haut else 0),r,r*.90,n)
    m=f+bo((x-r*1.5,x+r*1.5),(y0-.4,y0+.45),(z-r*1.5,z+r*1.5))+cy(x,z,y0+.45,y0+.95,r*1.36,r*1.12,n)
    return m+cy(x,z,y1-1.2,y1-.45,r*.95,r*1.5,n)+bo((x-r*1.6,x+r*1.6),(y1-.5,y1+.2),(z-r*1.6,z+r*1.6)) if haut else m
def somme(l):return M.batch_boolean(l,m3.OpType.Add)
def balayer(pts,prof,ferme=True):
    """profil (côté, hauteur) tiré le long d'une ligne ; rend un volume. Le profil tourne avec la ligne, sans pencher."""
    p=np.array(pts,float);t=np.gradient(p,axis=0);t[:,1]=0;t/=np.linalg.norm(t,axis=1)[:,None];c=np.stack([-t[:,2],0*t[:,0],t[:,0]],1)
    k=len(prof);V=np.concatenate([p[i]+np.outer([a for a,b in prof],c[i])+np.outer([b for a,b in prof],(0,1,0)) for i in range(len(p))]);F=[]
    for i in range(len(p)-1):
        for j in range(k):a,b=i*k+j,i*k+(j+1)%k;F+=[(a,b,b+k),(a,b+k,a+k)]
    import mapbox_earcut as ec
    T=ec.triangulate_float64(np.array(prof,float),np.array([k],np.uint32)).reshape(-1,3);F+=[tuple(q) for q in T]+[tuple(q[::-1]+(len(p)-1)*k) for q in T];F=np.array(F)
    # l'orientation du bouchon suit celle des flancs
    for sens in(1,-1):
        for bouchon in(1,-1):
            G=F.copy();nb=len(T)*2;G[-nb:]=G[-nb:][:,::bouchon];G=G[:,::sens];m=M(m3.Mesh(V.astype('f4'),G.astype('u4')))
            if m.status()==m3.Error.NoError and m.volume()>0:return m
    raise ValueError('balayage')
def sortir(m,pas=1.6,use=.05,C=None,pli=.80):
    """maillage : découpé assez fin pour la lumière, un peu usé, arêtes vives. C : roche, pour jeter ce qui est enfoui"""
    q=m.refine_to_length(pas).to_mesh();V=np.array(q.vert_properties)[:,:3].astype(float);F=np.array(q.tri_verts).astype(int)
    if C is not None and use:V=V+np.stack([C.bruit(V[:,0]+k*9.1,V[:,1],V[:,2],2.1,2) for k in range(3)],1)*use
    if C is not None:
        e=C.v(V);F=F[(e[F]<1.15).any(1)]
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);a=np.linalg.norm(n,axis=1);F,n,a=F[a>1e-7],n[a>1e-7],a[a>1e-7];u=n/a[:,None]
    # normale de chaque coin : moyenne des faces voisines qui regardent presque pareil
    co=F.ravel();fa=np.repeat(np.arange(len(F)),3);o=np.argsort(co,kind='stable');cs=co[o];d=np.r_[0,np.flatnonzero(np.diff(cs))+1,len(cs)];deb=np.zeros(len(co),int);nb=np.zeros(len(co),int);l=np.diff(d);deb[o]=np.repeat(d[:-1],l);nb[o]=np.repeat(l,l)
    i=np.repeat(np.arange(len(co)),nb);dec=np.arange(len(i))-np.repeat(np.cumsum(nb)-nb,nb);v=fa[o[deb[i]+dec]];ok=np.sum(u[v]*u[fa[i]],1)>pli;N=np.zeros((len(co),3))
    for k in range(3):N[:,k]=np.bincount(i[ok],n[v[ok],k],len(co))
    N/=np.linalg.norm(N,axis=1)[:,None]+1e-12;cle=np.c_[co,np.round(N*24)].astype(int);_,pr,inv=np.unique(cle,axis=0,return_index=True,return_inverse=True)
    return V[co[pr]],N[pr],inv.reshape(-1,3)[:,::-1]
def occuper(ms,C):
    """grille : vrai là où il y a de la pierre, pour les ombres"""
    from PIL import Image,ImageDraw
    from caverne import PAS
    o=np.zeros(C.n,bool);m=somme(ms).rotate((90,0,0))                       # y devient z : on coupe par étages. (x,y,z)->(x,-z,y)
    for j in range(C.n[1]):
        s=m.slice(float(C.lo[1]+j*PAS))
        if s.is_empty():continue
        im=Image.new('1',(int(C.n[0]),int(C.n[2])))
        d=ImageDraw.Draw(im)
        for p in sorted(s.to_polygons(),key=lambda p:-abs(aire(p))):
            q=[((x-C.lo[0])/PAS,(-y-C.lo[2])/PAS) for x,y in p]
            if len(q)>2:d.polygon(q,fill=1 if aire(p)>0 else 0)
        o[:,j,:]=np.array(im).T
    return o
