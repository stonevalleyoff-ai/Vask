# suite de canyon_parois.py, pour les zones bâties autour d'un centre (la cité, le chantier) : tout se dit en angle, distance et hauteur.
# La zone a déjà posé RAD, r2, a2 (rayon et angle de chaque colonne du volume), MN (distance à la paroi) et D (la roche).
def ecart(a):return ((a2-a+180)%360)-180
def etage_(y0,y1):return slice(max(0,int((y0-LO[1])/PAS)),int((y1-LO[1])/PAS)+2)
def boite(signe,a,r0,r1,y0,y1,l,t=0.,arr=0.,k=.3):
    """une boîte tournée vers le centre : de r0 à r1, de y0 à y1, large de l, décalée de t le long de la paroi. signe : +1 on bâtit, -1 on creuse"""
    rm=(r0+r1)/2;h=np.array([(r1-r0)/2,(y1-y0)/2,l/2]);c,s=math.cos(a*RAD),-math.sin(a*RAD);T=(-math.sin(a*RAD),-math.cos(a*RAD));o=np.array([rm*c+t*T[0],(y0+y1)/2,rm*s+t*T[1]])
    e=math.hypot(h[0],h[2]);sl=coin(o,(e,h[1],e),1.5);dx,dz=X[sl]-o[0],Z[sl]-o[2]
    q=[np.abs(dx*c+dz*s)-(h[0]-arr),np.abs(Y[sl]-o[1])-(h[1]-arr),np.abs(dx*T[0]+dz*T[1])-(h[2]-arr)];m=np.maximum(np.maximum(q[0],q[1]),q[2])
    v=-m if not arr else arr-(np.sqrt(sum(np.maximum(x,0)**2 for x in q))+np.minimum(m,0))
    D[sl]=(smax(D[sl],v,k) if k else np.maximum(D[sl],v)) if signe>0 else (smin(D[sl],-v,k) if k else np.minimum(D[sl],-v))
def rampe(a0,y0,a1,y1,m0,m1,haut):
    """une montée qui tourne avec la paroi, de l'angle a0 à l'angle a1, entre m0 et m1 mètres de profondeur. La roche est remplie dessous"""
    global D
    n=abs(a1-a0);t=np.clip((ecart((a0+a1)/2)*(1 if a1>a0 else -1)+n/2)/n,0,1);b=(n/2-np.abs(ecart((a0+a1)/2)))*RAD*r2;sy=(y0+(y1-y0)*t)[:,None,:];s=etage_(min(y0,y1)-5,max(y0,y1)+haut+1)
    c=np.minimum(MN-m0,m1-MN);D[:,s]=np.maximum(D[:,s],np.minimum(np.minimum(np.minimum(c+.7,b[:,None,:]+.5),sy-Y[:,s]),Y[:,s]-sy+4.))
    v=np.minimum(np.minimum(c,b[:,None,:]),np.minimum(Y[:,s]-sy,sy+haut-Y[:,s]));D[:,s]=smin(D[:,s],-v,.3)
def trace_(P,pas=1.):
    """une ligne souple qui passe par les points P, un point tous les « pas » mètres"""
    P=np.array(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for i in range(1,len(Q)-2):
        n=max(1,int(np.linalg.norm(Q[i+1]-Q[i])/pas))
        for t in np.arange(n)/n:o.append(.5*(2*Q[i]+(Q[i+1]-Q[i-1])*t+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*t**2+(3*Q[i]-Q[i-1]-3*Q[i+1]+Q[i+2])*t**3))
    return np.array(o+[P[-1]])
def couloir(P,larg,haut,dessous=0.):
    """creuse un passage le long de P (le milieu de son sol). dessous : l'épaisseur de roche remise sous le sol, s'il passe dans le vide"""
    P=trace_(P)
    for bati in((True,False) if dessous else (False,)):
        for a,b in zip(P[:-1],P[1:]):
            c=(a+b)/2;h=np.abs(b-a)/2+larg/2+1.4;sl=coin((c[0],c[1]+(-dessous/2 if bati else haut/2),c[2]),(h[0],abs(b[1]-a[1])/2+(dessous if bati else haut)/2+.6,h[2]),.6);dx,dz=b[0]-a[0],b[2]-a[2]
            t=np.clip(((X[sl]-a[0])*dx+(Z[sl]-a[2])*dz)/(dx*dx+dz*dz+1e-9),0,1);d=np.hypot(X[sl]-a[0]-dx*t,Z[sl]-a[2]-dz*t);yf=a[1]+(b[1]-a[1])*t
            if bati:D[sl]=np.maximum(D[sl],np.minimum(np.minimum(larg/2+.9-d,yf-Y[sl]),Y[sl]-yf+dessous))
            else:D[sl]=np.minimum(D[sl],-np.minimum(np.minimum(larg/2-d,Y[sl]-yf),yf+haut-Y[sl]))
COULEES=[]
def coulee(P,larg,ruptures=()):
    """un torrent figé posé au fond d'un passage : un creux en U, où l'on glisse. ruptures : (de, à) en mètres, là où il manque un morceau"""
    COULEES.append((trace_(P,1.1),larg,ruptures))
def morceaux_(P,ruptures):
    """les bouts d'une coulée, entre ses ruptures : pour chacun, ses points et la hauteur du tremplin"""
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];d=0.;o=[]
    for a,b in list(ruptures)+[(L[-1]+1,0)]:
        i=(L>=d)&(L<=a);q=P[i].copy()
        if b:q[:,1]+=.55*lis(a-3.,a,L[i])
        o.append(q);d=b
    return o
def cuve(x,z,rx,rz,y,prof):
    """un bassin en ovale, dans un sol à la hauteur y"""
    sl=coin((x,y,z),(rx,prof,rz),1.);e=np.hypot((X[sl]-x)/rx,(Z[sl]-z)/rz);D[sl]=np.minimum(D[sl],-np.minimum(np.minimum((1.06-e)*min(rx,rz),Y[sl]-(y-prof*lis(1.05,.62,e))),y+1.-Y[sl]))
def ranger_coulees():
    """le dessin des coulées, une fois la lumière calculée : un creux en U, plus clair au bord. Il devient le nœud Glisse, où l'on file"""
    gv,gn,gu,gf=[],[],[],[]
    for P_,larg,rup in COULEES:
        for q in morceaux_(P_,rup):
            t=np.gradient(q,axis=0);t[:,1]=0;t/=np.linalg.norm(t,axis=1,keepdims=True);c_=np.stack([-t[:,2],0*t[:,0],t[:,0]],1);u=np.linspace(-1,1,9);o=len(gv);k_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
            G=q[:,None,:]+c_[:,None,:]*(u*larg/2)[None,:,None]+np.array([0,1.,0])*(.08+(lis(0.,4.,k_)*lis(0.,3.,k_[-1]-k_))[:,None]*(.02+.62*np.abs(u)**2.6)[None,:])[:,:,None];n_=np.cross(np.gradient(G,axis=1),np.gradient(G,axis=0));n_/=np.linalg.norm(n_,axis=2,keepdims=True);n_*=np.sign(n_[...,1:2]+1e-9)
            for i in range(len(q)):
                for j in range(9):gv.append(G[i,j]);gn.append(n_[i,j]);gu.append((j/4.,k_[i]/6.))
            for i in range(len(q)-1):
                for j in range(8):a=o+i*9+j;gf+=[(a,a+9,a+1),(a+1,a+9,a+10)]
    GV=np.array(gv);GN=np.array(gn);jf=soleil(GV,np.tile(SOLEIL,(len(GV),1)));range_('glisse',GV,GN,np.stack([jf,jf*0+1,jf*0+1,jf*0+1],1),np.array(gu),sens(GV,GN,gf))
