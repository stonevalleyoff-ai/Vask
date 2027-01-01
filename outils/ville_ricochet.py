"""Les jeux de ricochet de la ville : des miroirs de bronze, et des timbres cachés dans leur boîte de pierre. co : la liste des formes solides de la zone, à poser d'abord."""
import numpy as np,formes as FO,ville_bati as VB
V=VB.V;UP=VB.UP;MAT,FAC,NU,FEN,PIERRE,LUEUR=range(6);BRZ='#a8843f';C1,C2,C3='#5f6a8c','#a3a2b4','#475272';co=[]
def bronze(m,c,n,l,h,pied=False,ep=.12):
    """un miroir de bronze : on tire dessus. pied : il tient sur deux montants, au lieu d'un mur"""
    n=FO.unit(n);x=FO.unit(np.cross(UP,n));v=np.cross(n,x);c=np.array(c,float);R=(c,x,v,n);FO.pave(m,R,0,0,l,h,ep,BRZ,NU,.05);[FO.anneau(m,R,0,0,q*min(l,h),q*min(l,h)+.07,.03,'#d9b468',NU,24,ep) for q in(.35,.62,.86)];FO.disque(m,R,0,0,.12,'#d9b468',NU,10,ep+.02);P=[FO.pt(R,a*l,b_*h,ep) for a,b_ in((-1,-1),(1,-1),(1,1),(-1,1))];co.append(P);[co.append([P[i],P[(i+1)%4],P[(i+1)%4]-n*.6,P[i]-n*.6]) for i in range(4)];FO.pave(m,R,0,0,l+.10,h+.10,.05,C3,PIERRE,.03,-.02)
    if pied:
        FO.pave(m,(c-n*.10,x,v,-n),0,0,l+.05,h+.05,.12,C1,PIERRE,.03)
        for s in(-1,1):q=c+x*s*(l*.7)-n*.16;FO.bloc(m,q-UP*(h+.4),(x,UP,n),(.16,h*.6+.4,.22),C2,PIERRE,.04);FO.bloc(m,q-UP*(h+.95),(x,UP,n),(.34,.14,.5),C1,PIERRE,.04)
def cachette(m,t,vers_,prof=1.5,d=.95):
    """une boîte de pierre ouverte d'un seul côté, le timbre au fond : rend (position, direction)"""
    n=FO.unit(vers_);x=FO.unit(np.cross(UP,n));v=np.cross(n,x);t=np.array(t,float);F=t+n*prof;B=t-n*.25
    for a,b_,s in((x,v,1),(x,v,-1),(v,x,1),(v,x,-1)):q=[B+a*s*d-b_*d,F+a*s*d-b_*d,F+a*s*d+b_*d,B+a*s*d+b_*d];VB.quad(m,*q,-a*s,'#56618a',PIERRE);co.append(q);o=[p+a*s*.22 for p in q];VB.quad(m,*o,a*s,C1,PIERRE);VB.quad(m,q[1],q[2],o[2],o[1],n,C2,PIERRE)
    q=[B-x*d-v*d,B+x*d-v*d,B+x*d+v*d,B-x*d+v*d];VB.quad(m,*q,n,'#2a3252',PIERRE);co.append(q);return (t,n)
