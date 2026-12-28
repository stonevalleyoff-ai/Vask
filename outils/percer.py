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
def soustraire(P,q,boites):
    """retire d'un maillage tout ce qui se trouve dans des boîtes (x0,x1,y0,y1,z0,z1) ; P : un point par ligne, xyz puis ses autres valeurs"""
    P=np.asarray(P,float);q=np.asarray(q,int)
    for b in boites:
        t=P[q][:,:,:3];lo,hi=np.array(b[::2],float),np.array(b[1::2],float);ici=np.all((t.max(1)>lo+1e-6)&(t.min(1)<hi-1e-6),1);reste=[q[~ici]];neufs=[];k=len(P);val=lambda i:P[i] if i<len(P) else neufs[i-len(P)]
        for tri in q[ici]:
            poly=[int(i) for i in tri]
            for ax in range(3):
                for g,lim in((1,lo[ax]),(-1,hi[ax])):
                    if len(poly)<3:break
                    d=[(val(i)[ax]-lim)*g for i in poly];de,ho=[],[]                 # d > 0 : du côté de la boîte
                    for j in range(len(poly)):
                        A,B=poly[j],poly[(j+1)%len(poly)];u,w=d[j],d[(j+1)%len(poly)]
                        if u>=0:de.append(A)
                        if u<=0:ho.append(A)
                        if u*w<0:neufs.append(val(A)+(val(B)-val(A))*(u/(u-w)));de.append(k);ho.append(k);k+=1
                    if len(ho)>2 and min(d)<0:reste+=[np.array([[ho[0],ho[j],ho[j+1]]]) for j in range(1,len(ho)-1)]
                    poly=de if max(d)>0 else []
        q=np.vstack(reste).astype(int);P=np.vstack([P]+[neufs]) if neufs else P;g_,q=np.unique(q,return_inverse=True);P=P[g_];q=q.reshape(-1,3)
    return P,q
def evider(bl,boites):
    """le sable n'entre pas dans le temple : on creuse le relief de blocs.py avant de l'écrire"""
    P,q=soustraire(np.c_[np.array(bl.V,float),np.array(bl.N,float)],np.array(bl.F)-1,boites);bl.V[:]=[tuple(v) for v in P[:,:3]];bl.N[:]=[tuple(v) for v in P[:,3:]];bl.F[:]=[tuple(int(i)+1 for i in t) for t in q]
def coquille(O,B,groupe,nom,murs,matiere):
    """un gros bloc devient creux : son dessin reste, sa collision n'est plus que ces murs-là"""
    i=next(k for k,t in enumerate(O) if t.startswith(f'[node name="{nom}" type="StaticBody3D" parent="{groupe}"]'));del O[i]
    for m in murs:B(groupe,'Coquille',*m,matiere);O[-1]=O[-1].rstrip('\n')+'\nnu = true\n'
def decaler(chemin,D):
    """une scène dessinée autour de sa propre origine rejoint les coordonnées de la région"""
    import re
    s=open(chemin).read();B=re.split(r'(?=^\[)',s,flags=re.M);f3=lambda v:', '.join('%.3f'%a for a in v)
    def plus(t):
        q=re.search(r'^transform = Transform3D\(([^)]*)\)',t,re.M)
        if not q:h,r=t.split('\n',1);return h+f'\ntransform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, {f3(D)})\n'+r
        v=q[1].split(',');p=[float(a)+d for a,d in zip(v[9:],D)];return t[:q.start()]+'transform = Transform3D('+','.join(v[:9])+', '+f3(p)+')'+t[q.end():]
    for i,t in enumerate(B):
        m=re.match(r'\[node name="([^"]+)"(?: type="([^"]+)")?.*? parent="([^"]+)"',t)
        if not m:continue
        if m[3]=='.' and m[1] not in('Environnement','Etoile','Contrejour','HUD','Salles','Objets','Pirates','Libres') or m[3] in('Salles','Objets','Pirates','Libres'):t=plus(t)
        B[i]=re.sub(r'^depart = Vector3\(([^)]*)\)',lambda q:'depart = Vector3('+f3([float(a)+d for a,d in zip(q[1].split(','),D)])+')',t,flags=re.M)
    open(chemin,'w').write(''.join(B))
def trouer_habits(nom,boites):
    """l'habillage d'une façade, percé là où se trouve une porte (/tmp/<nom>_habits.*)"""
    import json
    J=json.load(open(f'/tmp/{nom}_habits.json'));C=J['casse'];J=J['mailles'];B=open(f'/tmp/{nom}_habits.bin','rb').read();b=b'';T=(('v',3),('n_',3),('c',4),('u',2),('w',2));D={}
    for n,m in J.items():
        A=[np.frombuffer(B,'f4',m['n']*k,m[c]).reshape(-1,k) for c,k in T];F=np.frombuffer(B,'i4',m['nf']*3,m['f']).reshape(-1,3);P=A[0]
        if any((P.max(0)>np.array(q[::2])).all() and (P.min(0)<np.array(q[1::2])).all() for q in boites):
            R,G=soustraire(np.hstack(A),F,boites)
            if len(G)!=len(F) or len(R)!=len(P):print('façade percée',n,len(F),'->',len(G))
            F=G.astype('i4');o=np.cumsum([0]+[k for _,k in T]);A=[R[:,o[i]:o[i+1]].astype('f4') for i in range(5)]
        if not len(F):continue
        e={'n':len(A[0]),'nf':len(F)}
        for (c,_),x in zip(T,A):e[c]=len(b);b+=x.astype('f4').tobytes()
        e['f']=len(b);b+=F.astype('i4').tobytes();D[n]=e
    open(f'/tmp/{nom}_habits.bin','wb').write(b);C=[o for o in C if not any(all(q[2*i]-.25<o[1][9+i]<q[2*i+1]+.25 for i in range(3)) for q in boites)];json.dump(dict(mailles=D,casse=C),open(f'/tmp/{nom}_habits.json','w'))
if __name__=='__main__':
    import sys
    for z in sys.argv[1:]:refaire(z)
