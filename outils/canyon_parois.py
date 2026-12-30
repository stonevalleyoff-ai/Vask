# suite de canyon_base.py : les strates, puis le volume D (positif : la roche). La zone a déjà posé mur0 (distance à la paroi, sans relief),
# poids (1 là où la paroi doit rester lisse), sol et bord (hauteurs du fond et du plateau), et MILIEU(x) : le z du milieu du canyon.
# des strates inégales : épaisses ou minces, certaines débordent en vraie corniche, d'autres à peine
_r=np.random.default_rng(7);EP=_r.uniform(4.5,10.5,40);BORDS=np.r_[-40,-40+np.cumsum(EP)];SAIL=_r.choice([.4,.9,1.5,2.5,3.4],40,p=[.25,.25,.2,.2,.1])
def strate_y(x,y,z):return y+(bruit2(x,z,60,7)-.5)*8+x*.03
k=np.clip(np.searchsorted(BORDS,strate_y(X,Y,Z))-1,0,39);f=(strate_y(X,Y,Z)-BORDS[k])/EP[k]
saillie=SAIL[k]*(1-.65*poids)[:,None,:]*lis(.50,.64,f)*(1-lis(.90,1.,f))
CALME=globals().get('CALME',0.)                                        # là où la roche a été taillée : elle bouge moins
mur=mur0+saillie+(bruit3(14,1)-.5)*5*(1-CALME)+(bruit3(5,2)-.5)*1.4*(1-CALME)+((bruit2(x2,z2,9,21)-.5)*3.6*(1-.6*poids))[:,None,:]     # et des contreforts
del k
D=smax(sol[:,None,:]-Y,np.minimum(mur,bord[:,None,:]-Y),2.2)
del f,saillie
def coin(c,r,m=3.):
    lo=np.maximum(((np.array(c)-np.array(r)-m-LO)/PAS).astype(int),0);hi=np.minimum(((np.array(c)+np.array(r)+m-LO)/PAS).astype(int)+2,D.shape)
    return tuple(slice(a,b) for a,b in zip(lo,hi))
def ell(sl,c,r,tourne=0.):
    dx,dy,dz=X[sl]-c[0],Y[sl]-c[1],Z[sl]-c[2];co,si=math.cos(tourne),math.sin(tourne);dx,dz=dx*co+dz*si,dz*co-dx*si
    return (1-np.sqrt((dx/r[0])**2+(dy/r[1])**2+(dz/r[2])**2))*min(r)
ROCS=[]
def roc(c,r,k=1.,tourne=0.,plat=None):
    ROCS.append((np.array(c,float),np.array(r,float)));sl=coin(c,r);e=ell(sl,c,r,tourne)
    if plat is not None:e=np.minimum(e,plat-Y[sl])
    D[sl]=smax(D[sl],e,k)
def vide(c,r,k=1.5,tourne=0.):
    sl=coin(c,r);D[sl]=smin(D[sl],-ell(sl,c,r,tourne),k)
def paroi(x,y,cote=1):
    """z de la paroi (sud : cote = 1, nord : -1), en partant du milieu du canyon"""
    for z in np.arange(0,90,.25)*cote+MILIEU(x):
        if map_coordinates(D,[[(x-LO[0])/PAS],[(y-LO[1])/PAS],[(z-LO[2])/PAS]],order=1)[0]>0:return float(z)
    return 90.*cote
