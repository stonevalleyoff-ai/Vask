"""Le braisin : un petit de la Couveuse. Une bête trapue, grosse comme un chien, le dos couvert de bouts de basalte ; elle se roule en boule et fonce.
Cinq pièces, montées et animées par scripts/braisin.gd : la tête, un anneau du corps, le croupion, une patte, et la matière est celle de la Couveuse.
python3 outils/braisin.py puis godot --headless -s outils/vers_godot.gd -- /tmp/braisin.json /tmp/braisin.bin scenes/region/braisin/"""
import sys,os,math,json,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
import formes as FO
from formes import MAT,NU,PEINT,PIERRE,LUEUR
V=lambda *a:np.array(a,float);UP,X1,Z1=V(0,1,0),V(1,0,0),V(0,0,1);PI=math.pi;OR='#d99a3c';src=open('outils/forges_formes.py').read();exec(src[:src.index('H_=lambda')]);exec(src[src.index('def bloc2'):src.index('def orgue')])
g=np.random.default_rng(3);P_={}
def corps(nom,P,N,F,feu,scutes):
    """P : la peau (rocheuse, fendue de feu) ; scutes : des bouts de basalte plantés dessus"""
    L=[(np.array(P),np.array(N),np.c_[np.tile(V(.255,.205,.225),(len(P),1)),feu],np.array(F),0.)]
    if scutes.P:p,n,c,u,w,f=scutes.fini();c=c.copy();c[:,3]=0;L.append((p,n,c,f[:,::-1],0.))
    k=0;O=[[],[],[],[]]
    for p,n,c,f,_ in L:O[0].append(p);O[1].append(n);O[2].append(c);O[3].append(f+k);k+=len(p)
    P_[nom]=[np.concatenate(a) for a in O]
def coque(z0,z1,r0,r1,haut=.62,bas=.30,n=18,bout=0):
    """un anneau de carapace : rond dessus, plat dessous. bout : +1 fermé devant, -1 fermé derrière"""
    zs_=[(z0,r0),((z0+z1)/2,max(r0,r1)*1.04),(z1,r1)];
    if bout>0:zs_+=[(z1+.16,r1*.72),(z1+.24,.03)]
    if bout<0:zs_=[(z0-.20,.03),(z0-.13,r0*.72)]+zs_
    P,N,F=[],[],[];m=len(zs_)
    for z,r in zs_:
        for j in range(n):a=j*2*PI/n;s,c=math.sin(a),math.cos(a);y=c*r*(1. if c>0 else .58);P.append((s*r*1.10,y+.06,z));N.append((s,c*(1 if c>0 else 1.6),0))
    for i in range(m-1):
        for j in range(n):a,b=i*n+j,i*n+(j+1)%n;F+=[(a,b,b+n),(a,b+n,a+n)]
    P=np.array(P);F=np.array(F);nn=np.zeros_like(P);c=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])
    for i in range(3):np.add.at(nn,F[:,i],c)
    nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9)
    if (nn*(P-V(0,.06,(z0+z1)/2))).sum()<0:F=F[:,::-1];nn=-nn
    return P,nn,F
def planter(z0,z1,r,n,hmax,amax=1.15):
    M=FO.M();pris=[]
    for _ in range(400):
        a=g.uniform(-amax,amax);z=g.uniform(z0,z1);R=g.uniform(.075,.135)
        if any((a-b)**2*r*r+(z-y)**2<((R+q)*.86)**2 for b,y,q in pris):continue
        pris.append((a,z,R));d=V(math.sin(a)*1.05,math.cos(a),g.normal()*.10);o=V(math.sin(a)*r*1.06,math.cos(a)*r*.98+.03,z);prisme(M,o,d,R,hmax*(1-.45*abs(a)/amax)*g.uniform(.55,1.)+.06,FO.ton(['#4a3f4c','#3b3340','#5c4e57'][int(g.integers(3))],g.uniform(.9,1.2)),MAT,int(g.integers(5,7)),g.uniform(0,6),9.,.022)
        if len(pris)>=n:break
    return M
def feu_(P,N,k=.55):return np.clip(.16+k*np.clip(-N[:,1]*1.3+.25,0,1),0,1)
p,n,f=coque(-.155,.155,.42,.42);corps('anneau',p,n,f,feu_(p,n),planter(-.13,.13,.41,7,.24))
p,n,f=coque(-.15,.13,.33,.40,bout=-1);corps('croupion',p,n,f,feu_(p,n),planter(-.22,.10,.33,5,.17,.9))
# la tête : un coin large et bas, deux petits yeux de braise, des mandibules en pelle
p,n,f=coque(-.14,.12,.37,.27,bout=1);p[:,1]=np.where(p[:,2]>.05,p[:,1]*.80-.03,p[:,1]);M=planter(-.12,.08,.34,4,.13,.8)
for s in(-1,1):
    FO.tube(M,[V(s*.16,-.07,.22),V(s*.25,-.10,.40),V(s*.15,-.11,.56),V(s*.03,-.10,.62)],[.085,.085,.055,.012],'#6a5148',MAT,6);prisme(M,(s*.19,.13,.16),V(s*.5,.45,.75),.075,.05,'#1d1519',MAT,7,0,9.,.01)
corps('tete',p,n,f,feu_(p,n),M);q=P_['tete'];k=len(q[0]);Y=FO.M()
for s in(-1,1):prisme(Y,(s*.215,.155,.20),V(s*.5,.45,.75),.050,.035,'#ffcf66',MAT,7,0,9.,.008)
a,b,c,u,w,f=Y.fini();c=c.copy();c[:,3]=5.;P_['tete']=[np.r_[q[0],a],np.r_[q[1],b],np.r_[q[2],c],np.r_[q[3],f[:,::-1]+k]]
M=FO.M();FO.tube(M,[V(0,0,0),V(.16,.02,0),V(.27,-.09,.02),V(.30,-.24,.03)],[.085,.075,.055,.02],'#4b3a40',MAT,6);a,b,c,u,w,f=M.fini();c=c.copy();c[:,3]=0.;P_['patte']=[a,b,c,f[:,::-1]]
DO={};T=[];pos=0
def e(a):
    global pos
    b=np.ascontiguousarray(a).tobytes();T.append(b);o=pos;pos+=len(b);return o
for n,(P,N,C,F) in P_.items():
    N=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);DO[n]=dict(n=len(P),nf=len(F),nw=6,v=e(P.astype('<f4')),nr=e(N.astype('<f4')),c=e(np.clip(C,0,1).astype('<f4')),u=e(np.zeros((len(P),2),'<f4')),w=e(np.zeros((len(P),6),'<f4')),f=e(F[:,::-1].astype('<i4')));print(n,len(F))
os.makedirs('scenes/region/braisin',exist_ok=True);json.dump(dict(maillages=DO,semis={}),open('/tmp/braisin.json','w'));open('/tmp/braisin.bin','wb').write(b''.join(T))
