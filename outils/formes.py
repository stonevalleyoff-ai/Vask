"""Petites formes pour dessiner le décor : plaques aux bords taillés, tuyaux, pièces tournées, dessins peints.
Une forme va dans un maillage (M). Repère d'une face : (origine, u, v, n), n sort de la face.
Sortes de matière (voir shaders/decor.gdshader) : 0 mat, 1 métal peint, 2 métal nu, 3 obsidienne, 4 pierre oumée, 5 lumière."""
import math, numpy as np
MAT,PEINT,NU,VITRE,PIERRE,LUEUR=range(6)
A=np.array
def hexa(c):c=c.lstrip('#');return A([int(c[i:i+2],16)/255 for i in(0,2,4)])
def ton(c,k):return np.clip((hexa(c) if isinstance(c,str) else c)*k,0,1)
def unit(v):v=A(v,float);return v/(np.linalg.norm(v)+1e-12)
class M:
    """lo : la même chose en très simple, pour quand on la voit de loin"""
    def __init__(s,lo=None):s.lo=lo;s.P=[];s.N=[];s.C=[];s.U=[];s.W=[];s.F=[];s.k=0;s.t=0
    def add(s,P,N,col,k,F,uv=None,demi=None,double=True):
        if s.lo is not None and double:s.lo.add(P,N,col,k,F,uv,demi)
        P=np.asarray(P,float).reshape(-1,3);n=len(P);N=np.asarray(N,float).reshape(-1,3)
        if len(N)==1:N=np.repeat(N,n,0)
        col=hexa(col) if isinstance(col,str) else np.asarray(col,float)
        C=np.empty((n,4));C[:,:3]=col;C[:,3]=k/5.;F=np.asarray(F,int).reshape(-1,3)
        s.P.append(P);s.N.append(N);s.C.append(C);s.U.append(np.zeros((n,2)) if uv is None else np.asarray(uv,float).reshape(-1,2))
        W=np.zeros((n,2))
        if demi is not None:W[:]=demi
        s.W.append(W);s.F.append(F+s.k);s.k+=n;s.t+=len(F)
    def fini(s):
        P,N,C,U,W,F=[np.concatenate(a) for a in(s.P,s.N,s.C,s.U,s.W,s.F)]
        N=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
        a,b,c=P[F[:,0]],P[F[:,1]],P[F[:,2]];x=np.cross(b-a,c-a);ok=np.einsum('ij,ij->i',x,x)>1e-12;F=F[ok];x=x[ok]
        r=np.einsum('ij,ij->i',x,N[F].sum(1))>0;F[r]=F[r][:,[0,2,1]]
        return P.astype('f4'),N.astype('f4'),C.astype('f4'),U.astype('f4'),W.astype('f4'),F.astype('i4')
def rep(o,u,v,n=None):
    u=unit(u);v=unit(v);return A(o,float),u,v,unit(np.cross(u,v)) if n is None else unit(n)
def pt(R,a,b,c=0.):return R[0]+R[1]*a+R[2]*b+R[3]*c
def dep(R,a,b,c=0.,t=0.):
    """le même repère, déplacé et tourné de t dans le plan de la face"""
    ct,st=math.cos(t),math.sin(t);return pt(R,a,b,c),R[1]*ct+R[2]*st,R[2]*ct-R[1]*st,R[3]
_B=A([(-1,-1),(1,-1),(1,1),(-1,1)],float);_FP=[(0,1,2),(0,2,3)]+[t for i in range(4) for t in((4+i,4+(i+1)%4,(i+1)%4),(4+i,(i+1)%4,i))]
def plaque(m,R,cx,cy,w,h,col,k=PEINT,ch=.05,z=0.):
    """plaque de demi-côtés w et h, bords taillés vers l'intérieur"""
    if m.lo is not None:
        if w*h>.02:m.lo.add([pt(R,cx+a*w,cy+b*h,z) for a,b in _B],R[3],col,k,[(0,1,2),(0,2,3)],_B*A([w,h]),(w,h))
        lo,m.lo=m.lo,None;plaque(m,R,cx,cy,w,h,col,k,ch,z);m.lo=lo;return
    if ch<=.0125:m.add([pt(R,cx+a*w,cy+b*h,z) for a,b in _B],R[3],col,k,[(0,1,2),(0,2,3)],_B*A([w,h]),(w,h));return
    ch=min(ch,w*.4,h*.4);o,u,v,n=R;d=A([w,h]);i=_B*(d-ch);e=_B*d;q=np.r_[i,e]
    P=o+(q[:,:1]+cx)*u+(q[:,1:]+cy)*v+np.r_[np.full(4,z),np.full(4,z-ch)][:,None]*n
    N=np.r_[np.repeat(n[None],4,0),n+_B[:,:1]*u*.9+_B[:,1:]*v*.9];m.add(P,N,col,k,_FP,q,(w,h))
def pave(m,R,cx,cy,w,h,d,col,k=PEINT,ch=.02,z=0.,cotes=(1,1,1,1)):
    """boîte posée sur la face, d'épaisseur d"""
    ch=min(ch,w*.4,h*.4,d*.6);plaque(m,R,cx,cy,w,h,col,k,ch,z+d);ch=ch if ch>.0125 else 0;o,u,v,n=R;P=[];N=[];U=[];F=[];j=0
    for s,(a,b) in zip(cotes,((0,1),(1,2),(2,3),(3,0))):
        if not s:continue
        for q,zz in((a,z),(b,z),(b,z+d-ch),(a,z+d-ch)):P.append(o+u*(cx+_B[q,0]*w)+v*(cy+_B[q,1]*h)+n*zz)
        g=(_B[a]+_B[b])/2;N+= [u*g[0]+v*g[1]]*4;L=w if a%2==0 else h;U+=[(-L,-d/2),(L,-d/2),(L,d/2),(-L,d/2)];F+=[(j,j+1,j+2),(j,j+2,j+3)];j+=4
    if P:m.add(P,N,ton(col,.93),k,F,U,(max(w,h),max(d/2,.03)))
def bloc(m,c,ax,d,col,k=PEINT,ch=.03):
    """boîte libre : centre, trois axes, trois demi-côtés"""
    ax=[unit(a) for a in ax];c=A(c,float)
    for i in range(3):
        for s in(-1,1):plaque(m,(c+ax[i]*d[i]*s,ax[(i+1)%3],ax[(i+2)%3],ax[i]*s),0,0,d[(i+1)%3],d[(i+2)%3],col,k,ch)
def tour(m,R,cx,cy,prof,col,k=PEINT,nb=10,z=0.,net=False,ph=0.):
    """pièce tournée autour de n : prof = [(rayon, hauteur)...] ; net : arêtes vives entre les étages"""
    o,u,v,n=R;a=ph+np.arange(nb+1)*2*math.pi/nb;ca=np.cos(a)[:,None]*u+np.sin(a)[:,None]*v;c=o+u*cx+v*cy+n*z;pr=A(prof,float);seg=np.diff(pr,axis=0);nn=np.c_[seg[:,1],-seg[:,0]];nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9)
    P=[];N=[];F=[];q=nb+1
    def rang(i,no):P.append(c+ca*pr[i,0]+n*pr[i,1]);N.append(ca*no[0]+n*no[1])
    if net:
        for i in range(len(seg)):rang(i,nn[i]);rang(i+1,nn[i])
        rg=[(2*i,2*i+1) for i in range(len(seg))]
    else:
        for i in range(len(pr)):rang(i,nn[max(i-1,0)]+nn[min(i,len(seg)-1)])
        rg=[(i,i+1) for i in range(len(seg))]
    for a_,b_ in rg:
        for j in range(nb):i0,i1,j0,j1=a_*q+j,a_*q+j+1,b_*q+j,b_*q+j+1;F+=[(i0,i1,j1),(i0,j1,j0)]
    m.add(np.concatenate(P),np.concatenate(N),col,k,F)
def rivet(m,R,cx,cy,r=.045,col='#8d8f94',k=NU,z=0.):tour(m,R,cx,cy,[(r,0),(0,r*.85)],col,k,6,z)
def disque(m,R,cx,cy,r,col,k=PEINT,nb=12,z=.012):tour(m,R,cx,cy,[(r,0),(0,0)],col,k,nb,z,True)
def anneau(m,R,cx,cy,r0,r1,ep,col,k=PEINT,nb=14,z=0.):
    e=min(ep*.4,(r1-r0)*.3);tour(m,R,cx,cy,[(r1,0),(r1-e,ep),(r0+e,ep),(r0,0)],col,k,nb,z)
def tube(m,pts,r,col,k=PEINT,nb=6,bouts=True):
    """tuyau le long d'une ligne ; r peut varier"""
    if m.lo is not None:lo,m.lo=m.lo,None;tube(lo,pts,r,col,k,3,False);tube(m,pts,r,col,k,nb,bouts);m.lo=lo;return
    p=A(pts,float);L=len(p);r=np.broadcast_to(np.asarray(r,float),(L,));t=np.gradient(p,axis=0);t/=np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-9)
    a=A([0,1,0]) if abs(t[0][1])<.8 else A([1,0,0]);x=unit(np.cross(t[0],a));P=[];N=[]
    an=np.arange(nb)*2*math.pi/nb
    for i in range(L):
        x=unit(x-t[i]*x.dot(t[i]));y=np.cross(t[i],x);c=np.cos(an)[:,None]*x+np.sin(an)[:,None]*y;P.append(p[i]+c*r[i]);N.append(c)
    F=[]
    for i in range(L-1):
        for j in range(nb):a0,a1,b0,b1=i*nb+j,i*nb+(j+1)%nb,(i+1)*nb+j,(i+1)*nb+(j+1)%nb;F+=[(a0,a1,b1),(a0,b1,b0)]
    P=np.concatenate(P);N=np.concatenate(N)
    if bouts:
        q=len(P);P=np.r_[P,p[:1],p[-1:]];N=np.r_[N,-t[:1],t[-1:]];F+=[(q,j,(j+1)%nb) for j in range(nb)]+[(q+1,(L-1)*nb+j,(L-1)*nb+(j+1)%nb) for j in range(nb)]
    m.add(P,N,col,k,F)
def coude(pts,r=.12,n=3):
    """arrondit les angles d'une ligne brisée"""
    p=[A(q,float) for q in pts];o=[p[0]]
    for i in range(1,len(p)-1):
        a,b=unit(p[i-1]-p[i]),unit(p[i+1]-p[i]);l=min(r,np.linalg.norm(p[i-1]-p[i])*.45,np.linalg.norm(p[i+1]-p[i])*.45);q0,q1=p[i]+a*l,p[i]+b*l
        for t in np.linspace(0,1,n):o.append(q0*(1-t)**2+p[i]*2*t*(1-t)+q1*t*t)
    return o+[p[-1]]
def pend(a,b,fl,n=6):a,b=A(a,float),A(b,float);t=np.linspace(0,1,n+1)[:,None];return a*(1-t)+b*t-A([0,1,0])*fl*4*t*(1-t)
def _oreilles(p):
    p=[tuple(q) for q in p];ar=sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)));idx=list(range(len(p)))
    if ar<0:idx.reverse()
    cr=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);F=[];g=0
    while len(idx)>3 and g<500:
        g+=1
        for i in range(len(idx)):
            a,b,c=idx[i-1],idx[i],idx[(i+1)%len(idx)]
            if cr(p[a],p[b],p[c])<=1e-9:continue
            if any(cr(p[a],p[b],p[q])>=0 and cr(p[b],p[c],p[q])>=0 and cr(p[c],p[a],p[q])>=0 for q in idx if q not in(a,b,c)):continue
            F.append((a,b,c));idx.pop(i);break
        else:break
    if len(idx)==3:F.append(tuple(idx))
    return F
def plat(m,R,pts,col,k=MAT,z=.012):
    """forme peinte à plat"""
    m.add([pt(R,a,b,z) for a,b in pts],R[3],col,k,_oreilles(pts))
def feuille(m,R,pts,col,k=PEINT,ep=.05,z=0.):
    """plaque découpée : face, tranche"""
    plat(m,R,pts,col,k,z+ep);P=[];N=[];F=[];n=len(pts);ar=sum(pts[i][0]*pts[(i+1)%n][1]-pts[(i+1)%n][0]*pts[i][1] for i in range(n));s=1 if ar>0 else -1
    for i in range(n):
        a,b=pts[i],pts[(i+1)%n];no=R[1]*(b[1]-a[1])*s-R[2]*(b[0]-a[0])*s;j=len(P);P+=[pt(R,*a,z),pt(R,*b,z),pt(R,*b,z+ep),pt(R,*a,z+ep)];N+=[no]*4;F+=[(j,j+1,j+2),(j,j+2,j+3)]
    m.add(P,N,ton(col,.8),k,F)
def tache(m,R,cx,cy,r,col,rng,k=MAT,nb=11,z=.012,asp=1.):
    a=np.linspace(0,2*math.pi,nb,endpoint=False);q=r*rng.uniform(.72,1.12,nb);P=[pt(R,cx,cy,z)]+[pt(R,cx+math.cos(t)*l*asp,cy+math.sin(t)*l,z) for t,l in zip(a,q)];m.add(P,R[3],col,k,[(0,i+1,(i+1)%nb+1) for i in range(nb)])
def roue(m,R,cx,cy,r,dents,ep,col,k=PEINT,z=0.,ph=0.,trou_=True):
    p=[]
    for i in range(dents):
        for f,q in((-.30,.80),(-.20,1.),(.20,1.),(.30,.80)):a=ph+(i+f)*2*math.pi/dents;p.append((cx+math.cos(a)*r*q,cy+math.sin(a)*r*q))
    feuille(m,R,p,col,k,ep,z)
    if trou_ and r>.2:anneau(m,R,cx,cy,r*.22,r*.42,ep*.6,ton(col,1.2),k,10,z+ep*.7);disque(m,R,cx,cy,r*.24,'#17181c',MAT,8,z+ep+.004)
def main_noire(m,R,cx,cy,t,col='#1a1a20',z=.016,rot=0.):
    """l'emblème de la Main Noire : paume et cinq doigts, épais"""
    r=dep(R,cx,cy,0,rot);a=np.linspace(0,2*math.pi,10,endpoint=False);plat(m,r,[(math.cos(q)*t*.46,math.sin(q)*t*.42-t*.25) for q in a],col,MAT,z)
    for an,l,x,y,g in((.95,.62,-.30,-.20,.115),(.22,.80,-.27,.02,.10),(.03,.92,-.09,.08,.105),(-.16,.84,.10,.07,.10),(-.40,.66,.28,-.02,.09)):
        s,c=math.sin(an),math.cos(an);f=lambda u,v:(t*(x+u*c-v*s),t*(y+u*s+v*c));plat(m,r,[f(-g,-.12),f(g,-.12),f(g*1.05,l*.80),f(g*.6,l),f(-g*.6,l),f(-g*1.05,l*.80)],col,MAT,z)
CH={'0':'abcdef','1':'bc','2':'abged','3':'abgcd','4':'fgbc','5':'afgcd','6':'afgedc','7':'abc','8':'abcdefg','9':'abfgcd'}
def chiffre(m,R,cx,cy,t,s,col,z=.014):
    """un nombre au pochoir"""
    w,e=t*.52,t*.17
    for i,q in enumerate(s):
        x=cx+(i-(len(s)-1)/2)*t*.78
        for g in CH[q]:
            a,b,c,d={'a':(-w/2,t/2-e,w/2,t/2),'d':(-w/2,-t/2,w/2,-t/2+e),'g':(-w/2,-e/2,w/2,e/2),'f':(-w/2,.02*t,-w/2+e,t/2),'b':(w/2-e,.02*t,w/2,t/2),'e':(-w/2,-t/2,-w/2+e,-.02*t),'c':(w/2-e,-t/2,w/2,-.02*t)}[g];plat(m,R,[(x+a,cy+b),(x+c,cy+b),(x+c,cy+d),(x+a,cy+d)],col,MAT,z)
def eclat(m,p,axe,h,r,col,rng,k=VITRE,nb=5,penche=.18):
    """éclat de verre à facettes"""
    ax=unit(axe);a=A([0,1,0]) if abs(ax[1])<.8 else A([1,0,0]);x=unit(np.cross(ax,a));y=np.cross(ax,x);p=A(p,float);an=rng.uniform(0,6.28)+(np.arange(nb)+rng.uniform(-.22,.22,nb))*2*math.pi/nb;pe=(x*rng.uniform(-1,1)+y*rng.uniform(-1,1))*penche*h
    rg=[]
    for t,q in((0,1.),(rng.uniform(.45,.62),rng.uniform(.62,.85)),):rg.append([p+ax*(h*t*(1+rng.uniform(-.1,.1)*(t>0)))+pe*t*t+(x*math.cos(z)+y*math.sin(z))*r*q for z in an])
    s=p+ax*h+pe
    def tri(*q):n=np.cross(q[1]-q[0],q[2]-q[0]);c=sum(q)/3-p;c=c-ax*c.dot(ax);n=n if n.dot(c)>0 else -n;m.add(q,n,col,k,[(0,1,2)] if len(q)==3 else [(0,1,2),(0,2,3)])
    for i in range(nb):
        j=(i+1)%nb;tri(rg[0][i],rg[0][j],rg[1][j],rg[1][i]);tri(rg[1][i],rg[1][j],s)
