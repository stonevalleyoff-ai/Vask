"""Adapte des mouvements libres (Mesh2Motion, CC0) aux squelettes des pirates.
Usage : python3 adapter.py DOSSIER_DES_GLB sortie.json      puis godot -s outils/mouvements/ranger.gd
Chaque os garde la direction du mouvement d'origine ; le bassin suit la longueur des jambes du pirate."""
import json,struct,sys,os
import numpy as np
SRC,OUT=sys.argv[1],sys.argv[2]
ICI=os.path.dirname(os.path.abspath(__file__));MOD=ICI+'/../../modeles/'
FPS=30
# nom dans le jeu : (fichier, boucle, miroir, début, fin)
from liste import CLIPS

def glb(f):
    d=open(f,'rb').read();n=struct.unpack('<I',d[12:16])[0];j=json.loads(d[20:20+n]);b=d[20+n+8:]
    T={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'};C={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
    def acc(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0);c=C[a['type']];t=np.dtype(T[a['componentType']]);s=v.get('byteStride',0)
        if s and s!=t.itemsize*c:
            r=np.stack([np.frombuffer(b,t,c,o+k*s) for k in range(a['count'])])
        else:r=np.frombuffer(b,t,a['count']*c,o).reshape(a['count'],c)
        r=r.astype(float)
        if a.get('normalized'):r/=np.iinfo(t).max
        return r
    return j,acc
def qm(a,b):
    ax,ay,az,aw=np.moveaxis(a,-1,0);bx,by,bz,bw=np.moveaxis(b,-1,0)
    return np.stack([aw*bx+ax*bw+ay*bz-az*by,aw*by-ax*bz+ay*bw+az*bx,aw*bz+ax*by-ay*bx+az*bw,aw*bw-ax*bx-ay*by-az*bz],-1)
def qc(q):return q*np.array([-1,-1,-1,1.])
def qv(q,v):
    u=q[...,:3];w=q[...,3:];t=2*np.cross(u,v);return v+w*t+np.cross(u,t)
def nrm(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def cadre(a,b):
    """repère : a = axe principal, b = second axe redressé. Rend un quaternion."""
    a=nrm(a);c=nrm(np.cross(a,b));b=np.cross(c,a);m=np.stack(np.broadcast_arrays(a,b,c),-1)
    t=m[...,0,0]+m[...,1,1]+m[...,2,2];q=np.empty(m.shape[:-2]+(4,))
    k=np.stack([t,m[...,0,0],m[...,1,1],m[...,2,2]],-1).argmax(-1)
    for i in range(4):
        s=k==i
        if not s.any():continue
        M=m[s]
        if i==0:
            S=np.sqrt(np.maximum(t[s]+1,1e-9))*2;r=[(M[:,2,1]-M[:,1,2])/S,(M[:,0,2]-M[:,2,0])/S,(M[:,1,0]-M[:,0,1])/S,S/4]
        else:
            x=i-1;y=(x+1)%3;z=(x+2)%3;S=np.sqrt(np.maximum(1+M[:,x,x]-M[:,y,y]-M[:,z,z],1e-9))*2;r=[0]*4;r[x]=S/4;r[y]=(M[:,x,y]+M[:,y,x])/S;r[z]=(M[:,x,z]+M[:,z,x])/S;r[3]=(M[:,z,y]-M[:,y,z])/S
        q[s]=np.stack(r,-1)
    return q
def arbre(j):
    N=j['nodes'];P=[-1]*len(N)
    for i,n in enumerate(N):
        for c in n.get('children',[]):P[c]=i
    o=[];
    def v(i):
        o.append(i)
        for c in N[i].get('children',[]):v(c)
    for i in range(len(N)):
        if P[i]<0:v(i)
    return N,P,o
def lire(f,repos=False):
    """positions et rotations du monde, image par image"""
    j,acc=glb(f);N,P,O=arbre(j);a=j['animations'][0]
    T=max(acc(s['input']).max() for s in a['samplers']);t=np.arange(0,int(round(T*FPS))+1)/FPS
    if repos:t=t[:1]
    n=len(t);R=np.zeros((len(N),n,4));X=np.zeros((len(N),n,3));S=np.ones((len(N),n,3))
    for i,q in enumerate(N):R[i]=q.get('rotation',[0,0,0,1]);X[i]=q.get('translation',[0,0,0]);S[i]=q.get('scale',[1,1,1])
    for c in a['channels']:
        s=a['samplers'][c['sampler']];ti=acc(s['input'])[:,0];v=acc(s['output']);i=c['target']['node'];p=c['target']['path']
        if s.get('interpolation')=='CUBICSPLINE':v=v.reshape(len(ti),3,-1)[:,1]
        if p=='rotation':
            v=v.copy()
            for k in range(1,len(v)):
                if v[k]@v[k-1]<0:v[k]*=-1
        w=np.stack([np.interp(t,ti,v[:,k]) for k in range(v.shape[1])],-1)
        if p=='rotation':R[i]=nrm(w)
        elif p=='translation':X[i]=w
        elif p=='scale':S[i]=w
    GR=np.zeros_like(R);GX=np.zeros_like(X);GS=np.ones_like(S)
    for i in O:
        if P[i]<0:GR[i],GX[i],GS[i]=R[i],X[i],S[i]
        else:p=P[i];GR[i]=qm(GR[p],R[i]);GX[i]=GX[p]+qv(GR[p],GS[p]*X[i]);GS[i]=GS[p]*S[i]
    return {N[i]['name']:(GR[i],GX[i]) for i in range(len(N))}
def miroir(d):
    r={}
    for n,(q,x) in d.items():
        m=n[:-2]+('_r' if n.endswith('_l') else '_l') if n[-2:] in('_l','_r') else n
        r[m]=(q*np.array([1,-1,-1,1.]),x*np.array([-1,1,1]))
    return r
base=lire(SRC+'/rest-pose.glb',True)
RQ={n:v[0][0] for n,v in base.items()};RX={n:v[1][0] for n,v in base.items()}
bm=miroir({n:(v[0][:1],v[1][:1]) for n,v in base.items()});RQm={n:v[0][0] for n,v in bm.items()}
def delta(d,n,m=False):
    # rotation depuis la pose en T, dans les axes du modèle
    return qm(d[n][0],np.broadcast_to(qc((RQm if m else RQ)[n]),d[n][0].shape))
# axe de charnière des coudes et des genoux, mesuré sur les mouvements
CH={}
def charnieres():
    A={}
    for f in('jog','crouch-idle','sprint','pistol-idle','sit-ground-crying','shiver','idle-foldarms'):
        d=lire(f'{SRC}/{f}.glb')
        for c in'lr':
            for h,b,e in(('upperarm','lowerarm','hand'),('thigh','calf','foot')):
                u=nrm(d[f'{b}_{c}'][1]-d[f'{h}_{c}'][1]);v=nrm(d[f'{e}_{c}'][1]-d[f'{b}_{c}'][1]);x=np.cross(u,v)
                for o in(h,b):A.setdefault(f'{o}_{c}',[]).append(qv(qc(delta(d,f'{o}_{c}')),x))
    for k,v in A.items():CH[k]=nrm(np.concatenate(v).sum(0))
charnieres()
print({k:v.round(2).tolist() for k,v in CH.items()})
# la main qui vise : dans la pose de visée neutre, l'arme est droite devant
v=lire(SRC+'/pistol-aim-neutral.glb');VISE=qc(delta(v,'hand_r')[0])
OS=['bassin','buste','brasD','avantD','mainD','brasG','avantG','mainG','tete','cuisseD','tibiaD','piedD','cuisseG','tibiaG','piedG']
PA=[-1,0,1,2,3,1,5,6,1,0,9,10,0,12,13]
def cible(nom):
    j,acc=glb(f'{MOD}{nom}.glb');N,P,O=arbre(j);sk=j['skins'][0];G={}
    M={}
    ib=acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    X={N[n]['name']:np.linalg.inv(ib[k])[:3,3] for k,n in enumerate(sk['joints'])}
    noms=[N[n]['name'] for n in sk['joints']];pr=[p for m in j['meshes'] for p in m['primitives']]
    V=np.concatenate([acc(p['attributes']['POSITION']) for p in pr]);J=np.concatenate([acc(p['attributes']['JOINTS_0']) for p in pr]).astype(int);W=np.concatenate([acc(p['attributes']['WEIGHTS_0']) for p in pr])
    dom=np.array(noms)[J[np.arange(len(J)),W.argmax(1)]]
    m=V[dom=='mainD'];b=m[m[:,2]>m[:,2].max()-.02].mean(0)-X['mainD'];g=V[dom=='mainG'];l=g[g[:,1]<g[:,1].min()+.02].mean(0)-X['mainG']
    print(nom,'bouche',b.round(3),'bas de la main gauche',l.round(3),'sol',V[:,1].min().round(3))
    return X,b,l
def adapter(d,mi,X,lame):
    n=len(d['pelvis'][0]);D={}
    D['bassin']=delta(d,'pelvis',mi);D['buste']=delta(d,'spine_03',mi);D['tete']=delta(d,'head',mi)
    for c,s in(('D','r'),('G','l')):
        for (h,b,e),(H,B,E) in(((f'bras{c}',f'avant{c}',f'main{c}'),('upperarm','lowerarm','hand')),((f'cuisse{c}',f'tibia{c}',f'pied{c}'),('thigh','calf','foot'))):
            u,v=X[b]-X[h],X[e]-X[b];x=np.cross(u,v)
            for o,O_,t,(p,q) in((h,H,u,(H,B)),(b,B,v,(B,E))):
                sd=d[f'{q}_{s}'][1]-d[f'{p}_{s}'][1]
                # miroir : la charnière d'un côté est le reflet de celle de l'autre
                k=CH[f'{O_}_{s}'];
                if mi:k=CH[f"{O_}_{'l' if s=='r' else 'r'}"]*np.array([1,-1,-1])
                D[o]=qm(cadre(sd,qv(delta(d,f'{O_}_{s}',mi),k)),np.broadcast_to(qc(cadre(t,x)),(n,4)))
        D[f'pied{c}']=delta(d,f'foot_{s}',mi)
    D['mainD']=qm(delta(d,'hand_r',mi),VISE)
    # main gauche : avant-bras puis tranche de la main vers le bas (la lame sort par là)
    a=nrm(X['mainG']-X['avantG']);ra=nrm((RX['middle_01_l']-RX['hand_l']));rb=nrm(RX['pinky_01_l']-RX['index_01_l'])
    F=cadre(ra,rb);T=cadre(a,lame if lame is not None else np.array([0,-1,-.4]))
    D['mainG']=qm(qm(delta(d,'hand_l',mi),np.broadcast_to(F,(n,4))),np.broadcast_to(qc(T),(n,4)))
    return D
def fk(D,H,X):
    P={'bassin':H}
    for i,o in enumerate(OS):
        if PA[i]>=0:p=OS[PA[i]];P[o]=P[p]+qv(D[p],np.broadcast_to(X[o]-X[p],H.shape))
    return P
R={};NC={}
ALLURES=('marche','marche_calme','prudent','trot','sprint','recule','cote_g','cote_d','blesse','accroupi_marche','furtif')
CO=dict(D='r',G='l')
S2=dict(cuisseD='thigh_r',tibiaD='calf_r',piedD='foot_r',cuisseG='thigh_l',tibiaG='calf_l',piedG='foot_l',bassin='pelvis',tete='head',mainD='hand_r',mainG='hand_l',buste='spine_03',brasD='upperarm_r',brasG='upperarm_l',avantD='lowerarm_r',avantG='lowerarm_l')
def lisser(x,k):
    if len(x)<3:return x
    e=np.concatenate([x[:1]]*k+[x]+[x[-1:]]*k);w=np.hanning(2*k+1+2)[1:-1];w/=w.sum();return np.convolve(e,w,'valid')
for pir in('rodeur','ferrailleur'):
    X,b,l=cible(pir);lj=np.linalg.norm(X['tibiaD']-X['cuisseD'])+np.linalg.norm(X['piedD']-X['tibiaD']);ls=np.linalg.norm(RX['calf_r']-RX['thigh_r'])+np.linalg.norm(RX['foot_r']-RX['calf_r']);k=lj/ls;C={}
    for nom,(f,bcl,mi,t0,t1) in CLIPS.items():
        d=lire(f'{SRC}/{f}.glb')
        if t0 or t1:
            i0=int(t0*FPS);i1=int(t1*FPS) if t1 else None;d={n:(q[i0:i1],x[i0:i1]) for n,(q,x) in d.items()}
        if mi:d=miroir(d)
        n=len(d['pelvis'][0]);rac=d['root'][1]-d['root'][1][:1]*np.array([1,0,1]);rac=rac*np.array([1,0,1])
        D=adapter(d,mi,X,l if pir=='rodeur' else None)
        H=X['bassin']+(d['pelvis'][1]-rac-RX['pelvis'])*k
        P=fk(D,H,X)
        # hauteur : l'articulation la plus basse du modèle d'origine garde sa hauteur au sol
        sol=np.stack([(d[S2[o]][1][:,1]-(RX[S2[o]][1] if 'pied' in o else .09))*k-(P[o][:,1]-(X[o][1] if 'pied' in o else .09)) for o in OS],1);bas=np.stack([d[S2[o]][1][:,1]-(RX[S2[o]][1] if 'pied' in o else .09) for o in OS],1)
        w=np.exp(-np.maximum(bas-bas.min(1,keepdims=True),0)/.03);dy=(sol*w).sum(1)/w.sum(1);H=H+np.stack([0*dy,lisser(dy,2),0*dy],1)
        q=np.stack([D[o] if PA[i]<0 else qm(qc(D[OS[PA[i]]]),D[o]) for i,o in enumerate(OS)],1)
        if nom in ALLURES:
            # un seul cycle, qui commence quand le pied gauche est le plus en avant (ou le plus écarté)
            u=(P['piedG']-P['piedD'])[:-1,0 if 'cote' in nom else 2];a=np.abs(np.fft.rfft(u-u.mean()));cyc=int(a[1:5].argmax())+1;m=int(round((n-1)/cyc));i0=int(u[:m].argmax())
            I=(np.arange(m+1)+i0)%(n-1);q=q[I].copy();H=H[I].copy();D={o:v[I] for o,v in D.items()};n=m+1;NC[nom]=(cyc,m)
        for a in range(1,n):
            s=(q[a]*q[a-1]).sum(-1)<0;q[a][s]*=-1
        if bcl and n>4:
            # dernière image = première
            e=qm(qc(q[-1]),q[0]);e[e[:,3]<0]*=-1
            for a in range(max(0,n-6),n):
                t=(a-(n-7))/6 if n>6 else 1;q[a]=qm(q[a],nrm(np.concatenate([e[:,:3]*t,1-t+e[:,3:]*t],1)))
        # vitesse au sol d'une allure sur place : le pied posé recule
        P=fk(D,H,X);vit=[]
        for o in('piedD','piedG'):
            # la pointe du pied : celle qui pousse, même quand le talon est levé
            y0=X[o][1];p=P[o]+qv(D[o],np.broadcast_to(np.array([0,-y0+.02,.14]),P[o].shape));dv=np.diff(p,axis=0)*FPS;s=np.maximum(p[1:,1],p[:-1,1])<np.percentile(p[:,1],8)+.03
            if s.any():
                e=dv[s][:,[0,2]];v=np.median(e,0);g=e@v/max(np.linalg.norm(v),1e-6);vit.append(e[g>=np.percentile(g,50)].mean(0))
        vit=-np.mean(vit,0) if vit else np.zeros(2)
        C[nom]=dict(n=n,boucle=bcl,vit=[round(float(z),3) for z in vit],q=nrm(q).round(5).ravel().tolist(),h=(H-X['bassin']).round(4).ravel().tolist(),r=(rac*k).round(3).ravel().tolist() if np.abs(rac).max()>.05 else [])
    R[pir]=dict(clips=C,bouche=b.tolist(),lame=l.tolist())
    print(pir,{n:(c['n'],c['vit']) for n,c in C.items() if c['boucle']})
print('cycles',NC)
json.dump(dict(os=OS,parents=PA,ips=FPS,pirates=R),open(OUT,'w'))
print('fait',os.path.getsize(OUT)//1024,'Ko')
