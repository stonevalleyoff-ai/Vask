"""Chaque zone s'arrête net au plan de ses portes coulissantes : la roche et la pierre qui dépassent sont coupées, au triangle près.
Appelé par grottes.py, aqueduc.py et temple.py juste avant d'écrire leurs fichiers. Seul, il recoupe des fichiers déjà écrits :
  python3 outils/percer.py grottes aqueduc temple     (lit et réécrit /tmp/<zone>.json et .bin)
puis outils/vers_godot.gd avec le filtre roche_ et pierre_, puis outils/vues.gd et outils/vues.py."""
import numpy as np
# x du plan, côté gardé (+1 : les x plus grands), jusqu'où on enlève, hauteurs et largeurs concernées. Les portes : voir scripts/porte.gd
COUPES=dict(
 grottes=[(-2.5,1,-14,(-67,-57),(-1,11))],
 aqueduc=[(-2.5,-1,8,(-68,-56),(-1,11)),(-117.2,1,-130,(-76,-63),(-112,-96))],
 temple=[(-117.2,-1,-104,(-76,-64),(-110,-98)),(-121.,-1,-104,(-2,14),(-120,-104)),(-163.,1,-172,(-2,9),(-120,-104))])
def couper(m,X,g,L,Y,Z):
    a,b,c,u,q,*w=[np.asarray(e) for e in m];P=np.c_[a,b,c,u,*w].astype(float);n=[k.shape[1] for k in(a,b,c,u,*w)];t=P[q][:,:,:3];d=(t[:,:,0]-X)*g
    m_=t.mean(1);ici=(m_[:,1]>Y[0])&(m_[:,1]<Y[1])&(m_[:,2]>Z[0])&(m_[:,2]<Z[1])&((m_[:,0]-L)*g>0)&(d.min(1)<-1e-6)
    if not ici.any():return m,0
    reste=[q[~ici]];neufs=[];k=len(P)
    for i in np.flatnonzero(ici&(d.max(1)>1e-6)):
        s=[]
        for j in range(3):
            A,B=q[i,j],q[i,(j+1)%3];p,r=d[i,j],d[i,(j+1)%3]
            if p>=0:s.append(A)
            if (p>=0)!=(r>=0):f=p/(p-r);neufs.append(P[A]+(P[B]-P[A])*f);s.append(k);k+=1
        for j in range(1,len(s)-1):reste.append(np.array([[s[0],s[j],s[j+1]]]))
    q=np.vstack(reste).astype(int);P=np.vstack([P]+[neufs]) if neufs else P;g_,q_=np.unique(q,return_inverse=True);P=P[g_];o=np.cumsum([0]+n);M=[P[:,o[j]:o[j+1]] for j in range(len(n))]
    return (M[0],M[1],M[2],M[3],q_.reshape(-1,3),*M[4:]),int(ici.sum())
def percer(MA_,SE,zone):
    for X,g,L,Y,Z in COUPES.get(zone,()):
        for n in list(MA_):
            if n.startswith(('roche_','pierre_')):
                MA_[n],k=couper(MA_[n],X,g,L,Y,Z)
                if k:print('percer',zone,n,'x =',X,':',k,'triangles')
        # les plantes qui poussaient là, et celles que le cadre couvrirait
        for n,(pl,T) in list(SE.items()):
            p=T[:,9:12];h=((p[:,0]-X)*g<1.)&((p[:,0]-L)*g>0)&(p[:,1]>Y[0])&(p[:,1]<Y[1])&(p[:,2]>Z[0])&(p[:,2]<Z[1])
            if h.any():print('percer',zone,n,int(h.sum()),'plantes');SE[n]=(pl,T[~h])
def refaire(zone):
    import json
    J=json.load(open(f'/tmp/{zone}.json'));B=open(f'/tmp/{zone}.bin','rb').read();MA_,SE={},{};li=lambda o,n,k,t='f4':np.frombuffer(B,t,int(n)*k,int(o)).reshape(-1,k)
    for n,m in J['maillages'].items():MA_[n]=(li(m['v'],m['n'],3),li(m['nr'],m['n'],3),li(m['c'],m['n'],4),li(m['u'],m['n'],2),li(m['f'],m['nf'],3,'i4'),*([li(m['w'],m['n'],int(m['nw']))] if 'w' in m else []))
    for n,s in J['semis'].items():SE[n]=(s['plante'],li(s['d'],s['n'],16))
    percer(MA_,SE,zone);J=dict(maillages={},semis={})
    with open(f'/tmp/{zone}.bin','wb') as h:
        def ec(a,t):o=h.tell();h.write(np.ascontiguousarray(a,dtype=t).tobytes());return o
        for n,(a,b,c,u,q,*w) in MA_.items():J['maillages'][n]=dict(n=len(a),nf=len(q),v=ec(a,'f4'),nr=ec(b,'f4'),c=ec(c,'f4'),u=ec(u,'f4'),f=ec(q,'i4'),**({'w':ec(w[0],'f4'),'nw':w[0].shape[1]} if w else {}))
        for n,(pl,T_) in SE.items():J['semis'][n]=dict(plante=pl,n=len(T_),d=ec(T_,'f4'))
    json.dump(J,open(f'/tmp/{zone}.json','w'))
if __name__=='__main__':
    import sys
    for z in sys.argv[1:]:refaire(z)
