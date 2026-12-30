# Outils communs aux zones du canyon des Chutes suspendues. Se lance par exec() depuis le script d'une zone (outils/chutes.py, outils/terrasses.py),
# qui a déjà posé PAS, LO, HI (la boîte du volume) et EAU (le niveau de l'eau).
SOLEIL=np.array([.22,1.48,-1.]);SOLEIL/=np.linalg.norm(SOLEIL)        # vers l'étoile
xs,ys,zs=[np.arange(LO[i],HI[i]+.01,PAS) for i in range(3)]
X,Y,Z=np.meshgrid(xs,ys,zs,indexing='ij');x2=X[:,0,:];z2=Z[:,0,:]
def lis(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k):return -smin(-a,-b,k)
def bruit2(x,z,e,g):
    a=np.random.default_rng(g).random((48,48));x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float));s=x.shape
    return map_coordinates(a,[(x.ravel()+400)/e%44+2,(z.ravel()+400)/e%44+2],order=3,mode='wrap').reshape(s)
def bruit3(e,g):
    a=np.random.default_rng(g).random([int((HI[i]-LO[i])/e)+4 for i in range(3)]);return map_coordinates(a,[(X-LO[0])/e+1,(Y-LO[1])/e+1,(Z-LO[2])/e+1],order=3,mode='nearest')
def capsule2(x,z,pts):
    d=np.full(np.shape(x),1e9)
    for (ax,az),(bx,bz) in zip(pts,pts[1:]):
        ux,uz=bx-ax,bz-az;t=np.clip(((x-ax)*ux+(z-az)*uz)/(ux*ux+uz*uz),0,1);d=np.minimum(d,np.hypot(x-ax-t*ux,z-az-t*uz))
    return d
def base(axe_y):
    """repère dont l'axe y suit une direction donnée"""
    y=np.array(axe_y,float);y/=np.linalg.norm(y);x=np.cross(y,[0,0,1.]);x/=np.linalg.norm(x);z=np.cross(x,y);return x,y,z
def tr3(b,o):x,y,z=b;return 'Transform3D(%s, %.3f, %.3f, %.3f)'%(', '.join('%.4f'%v for v in(x[0],y[0],z[0],x[1],y[1],z[1],x[2],y[2],z[2])),*o)
