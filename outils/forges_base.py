# Outils communs aux zones des Forges du soir : sculpter la roche dans un volume. Se lance par exec() depuis outils/forges.py ou outils/marteaux.py,
# qui a déjà posé PAS, LO, HI (la boîte du volume), LAVE (le niveau de la braise) et GRAINE.
xs,ys,zs=[np.arange(LO[i],HI[i]+.01,PAS) for i in range(3)];X,Y,Z=[a.astype('f4') for a in np.meshgrid(xs,ys,zs,indexing='ij')]
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k):return -smin(-a,-b,k)
def lis(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def bruit3(e,g):
    a=np.random.default_rng(g).random([int((HI[i]-LO[i])/e)+4 for i in range(3)]).astype('f4');return map_coordinates(a,[(X-LO[0])/e+1,(Y-LO[1])/e+1,(Z-LO[2])/e+1],order=2,mode='nearest')
def coin(c,h,m=2.):return tuple(slice(max(0,int((c[i]-h[i]-m-LO[i])/PAS)),int((c[i]+h[i]+m-LO[i])/PAS)+2) for i in range(3))
# D > 0 : de la roche
D=np.full(X.shape,8.,'f4');g=np.random.default_rng(66)
def creuse(c,r,k=1.5,p=2.4):
    c,r=np.array(c,float),np.array(r,float);sl=coin(c,r,3.);q=((np.abs(X[sl]-c[0])/r[0])**p+(np.abs(Y[sl]-c[1])/r[1])**p+(np.abs(Z[sl]-c[2])/r[2])**p)**(1/p);D[sl]=smin(D[sl],(q-1)*r.min(),k)
def roc(c,r,k=.8,ang=0.,inc=0.,dur=3.2):
    """un rocher à facettes rondes"""
    c,r=np.array(c,float),np.array(r,float);sl=coin(c,(r.max(),)*3,1.5);dx,dy,dz=X[sl]-c[0],Y[sl]-c[1],Z[sl]-c[2];ca,sa=math.cos(ang),math.sin(ang);x,z=dx*ca+dz*sa,-dx*sa+dz*ca;ci,si=math.cos(inc),math.sin(inc);x,y=x*ci+dy*si,-x*si+dy*ci
    q=((np.abs(x)/r[0])**dur+(np.abs(y)/r[1])**dur+(np.abs(z)/r[2])**dur)**(1/dur);D[sl]=smax(D[sl],(1-q)*r.min(),k)
def trace_(P,pas=1.):
    P=np.array(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for i in range(1,len(Q)-2):
        n=max(1,int(np.linalg.norm(Q[i+1]-Q[i])/pas))
        for t in np.arange(n)/n:o.append(.5*(2*Q[i]+(Q[i+1]-Q[i-1])*t+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*t**2+(3*Q[i]-Q[i-1]-3*Q[i+1]+Q[i+2])*t**3))
    return np.array(o+[P[-1]])
def sentier(P,l,ep=5.,h=5.):
    """une corniche : de la roche dessous, du vide dessus, et un sol bien plat"""
    for p in trace_(P,1.1):
        sl=coin(p,(l+2,max(ep,h)+1,l+2));d=np.hypot(X[sl]-p[0],Z[sl]-p[2]);y=Y[sl]-p[1];D[sl]=np.maximum(D[sl],np.minimum(np.minimum(l-d+.35*y*(y<0),-y),y+ep));
    for p in trace_(P,1.1):sl=coin(p,(l+1,h+1,l+1));d=np.hypot(X[sl]-p[0],Z[sl]-p[2]);y=Y[sl]-p[1];D[sl]=np.minimum(D[sl],-np.minimum(np.minimum(l-.35-d,y),h-y))
def plateau(c,r,ep,h=8.,k=.6):
    sl=coin(c,(r+3,max(ep,h)+2,r+3));d=np.hypot(X[sl]-c[0],Z[sl]-c[2]);y=Y[sl]-c[1];b=r+.9*np.sin(np.arctan2(Z[sl]-c[2],X[sl]-c[0])*5+c[0])*(y<-.5);D[sl]=np.maximum(D[sl],np.minimum(np.minimum(b-d+.22*np.minimum(y,0)*-1*0,-y),y+ep));D[sl]=np.minimum(D[sl],-np.minimum(np.minimum(r-.3-d,y),h-y)*1.)
N1=bruit3(9.,1)-.5;N2=bruit3(4.2,2)-.5
def champ(P,A_=None):A_=D if A_ is None else A_;return map_coordinates(A_,((np.asarray(P,float)-LO)/PAS).T,order=1,mode='nearest')
def normales(v,f):
    n=np.zeros_like(v);c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for i in range(3):np.add.at(n,f[:,i],c)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
def rocher(n):
    """la peau de la roche, en n triangles : points, faces, normales"""
    vv,ff,_,_=marching_cubes(D,0.,spacing=(PAS,)*3);vv=vv+LO;ff=ff[:,::-1];vv,ff=fs.simplify(vv.astype('f4'),ff.astype('i4'),target_count=n);vv,ff=affiner(vv,ff,4.5);nr=normales(vv,ff)
    if (champ(vv-nr*.6)-champ(vv+nr*.6)).mean()<0:ff=ff[:,::-1];nr=-nr
    print('roche',len(ff),round(time.time()-t0,1));return vv,ff,nr
def affiner(v,f,lmax,tours=3):
    """coupe les trop longues arêtes en deux, sans laisser de fente : la lumière est rangée dans les points, il en faut assez"""
    for _ in range(tours):
        e=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1);u,iv=np.unique(e,axis=0,return_inverse=True);iv=iv.ravel();lg=np.linalg.norm(v[u[:,0]]-v[u[:,1]],axis=1);co=lg>lmax
        if not co.any():break
        num=np.full(len(u),-1);num[co]=len(v)+np.arange(co.sum());v=np.concatenate([v,(v[u[co,0]]+v[u[co,1]])/2]);m=num[iv].reshape(3,-1).T;o=[f[(m<0).all(1)]];n=(m>=0).sum(1)
        for r in range(3):
            a,b,c=f[:,r],f[:,(r+1)%3],f[:,(r+2)%3];ab,bc,ca=m[:,r],m[:,(r+1)%3],m[:,(r+2)%3]
            k=(n==1)&(ab>=0);o+=[np.c_[a[k],ab[k],c[k]],np.c_[ab[k],b[k],c[k]]]
            k=(n==2)&(ca<0);o+=[np.c_[a[k],ab[k],c[k]],np.c_[ab[k],b[k],bc[k]],np.c_[ab[k],bc[k],c[k]]]
            if r==0:k=n==3;o+=[np.c_[a[k],ab[k],ca[k]],np.c_[ab[k],b[k],bc[k]],np.c_[ca[k],bc[k],c[k]],np.c_[ab[k],bc[k],ca[k]]]
        f=np.concatenate(o)
    return v.astype('f4'),f.astype('i4')
def boite(c,h,k=1.,p=7.):
    """creuse une salle aux murs presque droits ; c : son milieu, h : ses demi-côtés"""
    creuse(c,h,k,p)
def bati_(c,h,k=.3,p=9.):
    """remet de la roche, en pavé"""
    c,h=np.array(c,float),np.array(h,float);sl=coin(c,h,2.);q=((np.abs(X[sl]-c[0])/h[0])**p+(np.abs(Y[sl]-c[1])/h[1])**p+(np.abs(Z[sl]-c[2])/h[2])**p)**(1/p);D[sl]=smax(D[sl],(1-q)*h.min(),k)
