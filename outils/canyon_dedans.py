# suite de canyon_peau.py, quand la zone pose DEDANS : les pièces et les galeries sous la roche.
# On y taille de grosses pierres aux bords ronds, séparées par de vrais creux, et on calcule la lumière des lampes sur chacune.
# La pierre ne dépasse jamais l'ancien mur : on creuse seulement les joints. Le choc, lui, garde le mur lisse (maillages choc_...).
# DEDANS=dict(taille=(large, haut, large), creux=profondeur, triangles=nombre pour toute la zone, lampes=[(x,y,z,force,portée)], libre=fonction)
# Le même calcul est dans shaders/canyon.gdshader (fonction pierre) : mêmes nombres, lus dans scenes/region/pierres.res. Changer l'un, c'est changer l'autre.
_g=np.round(np.random.default_rng(5).random((32,32,32,4))*255)/255
if not os.path.exists('scenes/region/pierres.res'):open('/tmp/pierres.bin','wb').write((_g*255).astype('u1').reshape(1024,32,4).tobytes())       # rangé par outils/pierres_range.gd
def pierres_(P,tout=False):
    """distance au joint le plus proche (m), et un nombre propre à la pierre"""
    T_=np.array(DEDANS['taille']);W=P+np.stack([np.sin(P[:,1]*1.1+P[:,2]*.7),.5*np.sin(P[:,0]*.9+P[:,2]*.8+1.),np.sin(P[:,0]*.8+P[:,1]*1.3+2.)],1)*.22
    c=np.floor(W/T_-.5).astype(int);D1=np.full(len(P),1e9);D2=D1.copy();S1=np.zeros((len(P),3));S2=S1.copy();I=np.zeros(len(P))
    for i in(0,1):
        for j in(0,1):
            for k in(0,1):
                q=c+(i,j,k);g=_g[q[:,0]%32,q[:,1]%32,q[:,2]%32];s=(q+.5+(g[:,:3]-.5)*.72)*T_;e=W-s;d=(e*e).sum(1);a=d<D1;b=~a&(d<D2)
                D2=np.where(a,D1,np.where(b,d,D2));S2=np.where(a[:,None],S1,np.where(b[:,None],s,S2));D1=np.where(a,d,D1);S1=np.where(a[:,None],s,S1);I=np.where(a,g[:,3],I)
    return (D2-D1)/(2*np.linalg.norm(S2-S1,axis=1)+1e-6),I
def couvert(P,Nn):
    """1 sous un toit de roche, 0 à ciel ouvert"""
    o=P+Nn*.8;m=np.zeros(len(P))
    for dx,dz in((0,0),(.35,.1),(-.3,.25),(.05,-.4),(-.2,-.25)):
        u=np.array([dx,1.,dz]);h=np.zeros(len(P),bool)
        for t in np.arange(.5,DEDANS.get('plafond',13.),.5):h|=dens(o+u*t)>0
        m+=h/5.
    return m*(1-DEDANS['lisse'](P,Nn)) if 'lisse' in DEDANS else m             # lisse : ce qui garde son enduit (les façades)
def clos(P,Nn):
    """1 dans une vraie pièce ou une galerie, 0 sous un simple surplomb : la part des murs proches, tout autour"""
    o=P+Nn*1.1;m=np.zeros(len(P))
    for a in np.arange(0,360,45):
        u=np.array([math.cos(math.radians(a)),0,math.sin(math.radians(a))]);h=np.zeros(len(P),bool)
        for t in np.arange(1.,DEDANS.get('piece',9.),1.):h|=dens(o+u*t)>0
        m+=h/8.
    return lis(.55,.80,m)
def resserrer(v,f,dans,lmax):
    """coupe en deux les arêtes trop longues entre points choisis, sans ouvrir de fente avec le reste du maillage"""
    E=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1);ue,ie=np.unique(E,axis=0,return_inverse=True);ie=ie.reshape(3,-1).T;co=dans[ue].all(1)&(np.linalg.norm(v[ue[:,0]]-v[ue[:,1]],axis=1)>lmax);mi=np.full(len(ue),-1);mi[co]=len(v)+np.arange(co.sum())
    v=np.concatenate([v,v[ue[co]].mean(1)]);dans=np.concatenate([dans,np.ones(co.sum(),bool)]);m=mi[ie];k=(m>=0).sum(1);out=[f[k==0]]
    g,q=f[k==3],m[k==3];out+=[np.stack([g[:,0],q[:,0],q[:,2]],1),np.stack([g[:,1],q[:,1],q[:,0]],1),np.stack([g[:,2],q[:,2],q[:,1]],1),q]
    for r in range(3):
        a=np.roll(np.arange(3),-r);s_=(k==1)&(m[:,r]>=0);g,q=f[s_][:,a],m[s_][:,r];out+=[np.stack([g[:,0],q,g[:,2]],1),np.stack([q,g[:,1],g[:,2]],1)]
        s_=(k==2)&(m[:,r]<0);g,q=f[s_][:,a],m[s_][:,a];out+=[np.stack([q[:,1],g[:,2],q[:,2]],1),np.stack([g[:,0],g[:,1],q[:,1]],1),np.stack([g[:,0],q[:,1],q[:,2]],1)]
    return v,np.concatenate(out),dans,int(co.sum())
def _taille():
    v,f,_,_=marching_cubes(D,0,spacing=(PAS,)*3);v=v+LO;loin=DEDANS['loin'](v) if 'loin' in DEDANS else (lit(mur0,v)>11)&(v[:,1]>30);f=f[~loin[f].all(1)];u,inv=np.unique(f,return_inverse=True);v=v[u];f=inv.reshape(-1,3)
    n=normale(v);c=couvert(v,n);dans=(c>.5)&(n[:,1]<.62);i=np.flatnonzero(dans);dans[i]=clos(v[i],n[i])>.3
    if DEDANS.get('libre'):dans&=~DEDANS['libre'](v)
    for q in range(DEDANS.get('finesse',1)):v,f,dans,_=resserrer(v,f,dans,.1)
    # on pose les points neufs exactement sur la roche ; ceux qui frôlent un joint glissent dessus, pour que le creux soit net ; puis on creuse
    n=normale(v);v=np.where(dans[:,None],v+n*np.clip(dens(v),-.3,.3)[:,None],v);n=normale(v);c=couvert(v,n);w=np.where(dans,lis(.45,.85,c)*(1-lis(.30,.62,n[:,1])),0)
    i=np.flatnonzero(w>0);w[i]*=clos(v[i],n[i])                              # le relief coûte cher : on le garde pour les pièces, le dessin suffit ailleurs
    i=np.flatnonzero(w>.2);p=v[i]
    for q in range(2):
        b,_=pierres_(p);g=np.stack([(pierres_(p+e)[0]-pierres_(p-e)[0])/.08 for e in np.eye(3)*.04],1);g-=n[i]*(g*n[i]).sum(1,keepdims=True);l2=(g*g).sum(1)+1e-3
        p=p-g*np.where((b<DEDANS.get('aimant',.15))&(l2>.3),b/l2,0)[:,None]
    v[i]=p;b,_=pierres_(v)
    if DEDANS.get('doux'):w=w*DEDANS['doux'](v)
    # un mur mince se creuse moins : sinon deux creux dos à dos s'y rejoindraient, et on verrait au travers
    ep=np.full(len(v),2.);i=np.flatnonzero(w>0)
    for t in np.arange(1.9,.15,-.1):ep[i[dens(v[i]-n[i]*t)<0]]=t
    v=v-n*np.minimum(w*(DEDANS['creux']*np.exp(-(b/DEDANS.get('bord',.22))**1.6)+DEDANS.get('recul',.08)),ep*.30)[:,None]
    print('dedans',int(dans.sum()),'points de mur',len(f),'triangles avant tri',round(time.time()-t0,1))
    v,f=fs.simplify(v.astype('f4'),f.astype('i4'),target_reduction=1-DEDANS['triangles']/len(f));v=v.astype(float)
    # le sol des pièces est plat, le tri n'y laisse presque rien : on lui rend des points, pour que la lumière des lampes s'y pose
    n=normale(v);pres=lambda q:np.min([np.linalg.norm(q-np.array(l[:3]),axis=1)/l[4] for l in DEDANS['lampes']],axis=0)<1.75
    sol_=(couvert(v,n)>.4)&pres(v)
    for q in range(6):
        v,f,sol_,k=resserrer(v,f,sol_,DEDANS.get('maille',1.6))
        if not k:break
    n=normale(v);a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]                      # toutes les faces dans le même sens, d'un seul coup : une par une, le fond d'un joint se retournait et laissait un trou
    if (np.einsum('ij,ij->i',np.cross(b-a,c-a),n[f].sum(1))>0).mean()>.5:f=f[:,[0,2,1]]
    # le tri laisse parfois un tout petit trou à trois côtés : on le bouche
    E=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]).tolist();D_=set(map(tuple,E));seul={}
    for a_,b_ in D_:
        if (b_,a_) not in D_:seul.setdefault(b_,[]).append(a_)
    plus=set()
    for a_ in seul:
        for b_ in seul[a_]:
            for c_ in seul.get(b_,[]):
                if a_ in seul.get(c_,[]):q=(a_,b_,c_);r=q.index(min(q));plus.add(q[r:]+q[:r])
    if plus:f=np.concatenate([f,np.array(sorted(plus))])
    return v,n,f,lis(.35,.8,couvert(v,n))
V2,N2,F2,SOUS=_taille()
def lampes_(P,Nn):
    """la lumière des lampes : combien, et d'où elle vient ; une paroi peut faire de l'ombre à une autre"""
    s=np.zeros(len(P));V_=np.zeros((len(P),3))
    for x,y,z,f,r in DEDANS['lampes']:
        L=np.array([x,y,z])-P;d=np.linalg.norm(L,axis=1);i=np.flatnonzero(d<r*2.4)
        if not len(i):continue
        v=np.ones(len(i))
        for t in(.15,.3,.45,.6,.75):v=np.minimum(v,np.clip(.5-dens(P[i]+Nn[i]*.45+L[i]*t)/.5,0,1))
        q=f*np.exp(-(d[i]/r)**2)*(.10+.90*v);s[i]+=q;V_[i]+=q[:,None]*L[i]/(d[i,None]+1e-6)
    return s,V_/(np.linalg.norm(V_,axis=1,keepdims=True)+1e-6)
_q,_d=lampes_(V2,N2);_e=np.clip(dens(V2)/np.maximum(np.linalg.norm(np.stack([lit(g,V2) for g in GR],1),axis=1),.4),0,.6)*(SOUS>.05)            # _e : de combien le point a été creusé
PIERRE=np.stack([np.clip(_q/2.5,0,1),SOUS,_d[:,0]*.5+.5,_d[:,2]*.5+.5,_d[:,1],_e],1)
_j=soleil(V2,N2);_c=np.clip(-dens(V2+N2*2.5)/2.5,0,1)*np.clip(-dens(V2+N2*6.)/6.,0,1)**.5;_l=lueur(V2,N2)
_lisse=V,N,JOUR,LUEUR;V,N,JOUR,LUEUR=V2,N2,_j,_l                       # les réglages d'une zone peuvent lire la peau : ils voient la nouvelle
_vo=globals().get('VERT_OMBRE',0.);_vo=_vo(V2) if callable(_vo) else _vo
_v=np.clip(lis(.30,.75,N2[:,1])*(.14+.56*humide(V2)+globals().get('VERT_HAUT',.30)*lis(6,16,V2[:,1]))+(bruit2(V2[:,0],V2[:,2],13,31)-.5)*.5,0,1)*(1-frais(V2))*np.clip(_j+_l*1.6+.12,_vo,1)
if 'LUEUR_MIN' in globals():_l=np.where(SOUS>.5,_l,np.maximum(_l,LUEUR_MIN(V2)))          # sous un toit, les lampes ont leur propre calcul : ici, seulement ce que le dehors renvoie
if 'VERT_MAX' in globals():_v=np.minimum(_v,VERT_MAX(V2))
V,N,JOUR,LUEUR=_lisse
_C=np.stack([_j,_v,_c,frais(V2)],1);_U=np.stack([_l,1.-en_bloc(V2)],1);_ou=MORCEAUX if 'MORCEAUX' in globals() else (lambda P:np.full(len(P),-1))
for v_,n_,c_,u_,f_,w_,nom_ in((V2,N2,_C,_U,F2,PIERRE,'roche_'),(V,N,COUL,np.stack([LUEUR,1.-en_bloc(V)],1),F,None,'choc_')):
    q_=_ou(v_[f_].mean(1))
    for q in np.unique(q_):
        g_=f_[q_==q];k_,inv=np.unique(g_,return_inverse=True);range_(nom_+ZONE+(f'_{q}' if q>=0 else ''),v_[k_],n_[k_],c_[k_],u_[k_],inv.reshape(-1,3),w_[k_] if w_ is not None else None)
print('pierres taillées',len(V2),'points',len(F2),'triangles, dont dedans',int((SOUS[F2].mean(1)>.5).sum()),'lumière moyenne',round(float(PIERRE[SOUS>.5,0].mean()*2.5),2),round(time.time()-t0,1))
def pierre_de(P,Nn):
    """les mêmes données pour un tas de roche à part (un éboulis) : tout y est sous un toit, rien n'est creusé"""
    q,d=lampes_(P,Nn);return np.stack([np.clip(q/2.5,0,1),np.ones(len(P)),d[:,0]*.5+.5,d[:,2]*.5+.5,d[:,1],np.zeros(len(P))],1)
