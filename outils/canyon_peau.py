# suite de canyon_parois.py : la peau du volume, sa lumière calculée d'avance, et le rangement. La zone a déjà posé ZONE (son nom),
# humide(P) (où tout verdit) et frais(P) (la roche fraîchement cassée).
D[[0,-1]]=3;D[:,0]=3;D[:,:,[0,-1]]=3
if 'CIEL' in globals():D[:,int((CIEL-LO[1])/PAS):]=np.minimum(D[:,int((CIEL-LO[1])/PAS):],-2)      # au-dessus de cette hauteur, rien n'arrête la lumière, même au bord du volume
print('volume',D.shape,round(time.time()-t0,1))
# ------------------------------------------------------------------ la peau
GR=np.gradient(D,PAS)
def lit(a,P,o=1):return map_coordinates(a,((P-LO)/PAS).T,order=o,mode='nearest')
def dens(P):return lit(D,P)
def normale(P):
    n=-np.stack([lit(g,P) for g in GR],1);return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9)
def soleil(P,N,loin=110.):
    """part de soleil reçue : 1 en plein jour, 0 dans l'ombre des parois ; le bord de l'ombre est doux"""
    o=P+N*.9;v=np.ones(len(P))
    for t in np.arange(1.5,loin,1.25):v=np.minimum(v,np.clip(-dens(o+SOLEIL*t)/(.07*t)+.5,0,1))
    return v*(N@SOLEIL>-.05)
def sens(v,n,f):
    """Godot veut ses faces dans le sens des aiguilles d'une montre, vues de dehors"""
    f=np.array(f);a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]];k=np.einsum('ij,ij->i',np.cross(b-a,c-a),n[f].sum(1))>0;f[k]=f[k][:,[0,2,1]];return f
def peau():
    v,f,_,_=marching_cubes(D,0,spacing=(PAS,)*3);v=v+LO
    # du plateau, on ne garde que le bord : le reste ne se voit jamais d'en bas
    loin=(lit(mur0,v)>11)&(v[:,1]>30);f=f[~loin[f].all(1)]
    u,inv=np.unique(f,return_inverse=True);v=v[u];f=inv.reshape(-1,3)
    v,f=fs.simplify(v.astype('f4'),f.astype('i4'),target_reduction=max(0.,1-float(os.environ.get('TRI',globals().get('TRIANGLES',46000)))/len(f)));v=v.astype(float)
    n=normale(v);return v,n,sens(v,n,f)
V,N,F=peau();print('peau',len(V),'points',len(F),'triangles',round(time.time()-t0,1))
JOUR=soleil(V,N)
def lueur(P,Nn):
    """ce que la roche au soleil renvoie vers l'ombre : on regarde si l'air, au-dessus, est éclairé"""
    o=P+Nn*1.5;s=0.
    for h,w in((5,.3),(11,.3),(19,.25),(30,.15)):q=o+np.array([0,h,0.]);s=s+w*soleil(q,np.tile(SOLEIL,(len(q),1)),70.)*(dens(q)<0)
    return s
def en_bloc(P):
    """sur un rocher posé, coincé ou suspendu : là, pas de terre"""
    m=np.zeros(len(P),bool)
    for c,r_ in ROCS:m|=(((P-c)/(r_+1.2))**2).sum(1)<1
    return m
CREUX=np.clip(-dens(V+N*2.5)/2.5,0,1)*np.clip(-dens(V+N*6.)/6.,0,1)**.5
LUEUR=lueur(V,N)
_vo=globals().get('VERT_OMBRE',0.);_vo=_vo(V) if callable(_vo) else _vo     # la part de verdure qui tient dans l'ombre : un nombre, ou une fonction des points
VERT=np.clip(lis(.30,.75,N[:,1])*(.14+.56*humide(V)+globals().get('VERT_HAUT',.30)*lis(6,16,V[:,1]))+(bruit2(V[:,0],V[:,2],13,31)-.5)*.5,0,1)*(1-frais(V))*np.clip(JOUR+LUEUR*1.6+.12,_vo,1)   # pas de mousse dans le noir
if 'LUEUR_MIN' in globals():LUEUR=np.maximum(LUEUR,LUEUR_MIN(V))       # une zone peut faire ressortir une pierre claire dans l'ombre
if 'VERT_MAX' in globals():VERT=np.minimum(VERT,VERT_MAX(V))          # une zone peut plafonner sa verdure par endroits
COUL=np.stack([JOUR,VERT,CREUX,frais(V)],1)
# ------------------------------------------------------------------ rangement : même format que les grottes (outils/vers_godot.gd)
BIN=bytearray();MA={};SE={}
def range_(n,v,nr,c,u,f,w=None):
    e={'n':len(v),'nf':len(f)}
    if w is not None:e['nw']=w.shape[1]
    for q,a,t in(('v',v,'f4'),('nr',nr,'f4'),('c',c,'f4'),('u',u,'f4'),('f',f,'i4'))+((('w',w,'f4'),) if w is not None else ()):e[q]=len(BIN);BIN.extend(np.ascontiguousarray(a,t).tobytes())
    MA[n]=e
def semis(n,plante,T):
    SE[n]={'plante':plante,'n':len(T),'d':len(BIN)};BIN.extend(np.ascontiguousarray(T,'f4').tobytes())
if 'DEDANS' in globals():exec(open('outils/canyon_dedans.py').read())      # les murs des pièces, taillés en vraies pierres
elif 'MORCEAUX' in globals():                                             # une très grande zone se découpe : on ne dessine que les morceaux qu'on a devant les yeux
    ou_=MORCEAUX(V[F].mean(1))
    for q in np.unique(ou_):
        f_=F[ou_==q];u_,inv=np.unique(f_,return_inverse=True);range_(f'roche_{ZONE}_{q}',V[u_],N[u_],COUL[u_],np.stack([LUEUR,1.-en_bloc(V)],1)[u_],inv.reshape(-1,3))
else:range_('roche_'+ZONE,V,N,COUL,np.stack([LUEUR,1.-en_bloc(V)],1),F)
