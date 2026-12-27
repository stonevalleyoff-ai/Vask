"""Objets qui remplissent les grottes : pierres, os, racines, lianes, champignons d'étagère, restes oumés.
Mêmes données que grottes_flore.py. uv y = -1 : matière dure, éclairée en deux tons. Tous restent légers : ils sont répétés par centaines."""
import numpy as np
from grottes_flore import M,cs,cristal
A=lambda *c:np.array(c,float)
PIERRE,PIERRE2=A(.21,.31,.40),A(.29,.33,.43);RAC,RAC2=A(.44,.22,.13),A(.62,.34,.18);OS_,OS2=A(.80,.72,.55),A(.60,.51,.38);OR_=A(.86,.60,.22);PALE_=A(.60,.54,.43)
def rot(ax):
    ax=np.array(ax,float);ax/=np.linalg.norm(ax);x=np.cross(ax,(0,0,1) if abs(ax[2])<.9 else (1,0,0));x/=np.linalg.norm(x);return x,ax,np.cross(ax,x)
def bloc(m,p,r,c,n=6,ax=(0,1,0),prof=((.0,.82),(.34,1.),(.74,.72),(1.,.0)),a=0.,seed=0,flex=0.,clair=1.22):
    """forme ronde posée : r=(large, haut, profond), profil (hauteur, rayon)"""
    x,y,z=rot(ax);q=np.random.default_rng(seed+int(abs(p[0]*97+p[2]*57)*10));j=q.uniform(.86,1.14,n);o=len(m.v);ph=q.random()*6.28;k=len(prof)
    for i,(h,e) in enumerate(prof):
        t=i/(k-1)
        for s in range(n):c_,s_=cs(6.2832*s/n+ph);m.pt(np.array(p)+x*c_*r[0]*e*j[s]+z*s_*r[2]*e*j[s]+y*h*r[1],c*(.62+(clair-.62)*t),a,flex,-1.)
    for i in range(k-1):
        for s in range(n):
            u,v=o+i*n+s,o+i*n+(s+1)%n;m.f+=[(u,u+n,v)] if prof[i+1][1]<=1e-6 else [(u,u+n,v),(v,u+n,v+n)]
def tige(m,pts,r,c0,c1,n=5,flex=0.,a=0.,bout=True):
    k=len(pts);m.tube(pts,r,n,[c0+(c1-c0)*i/(k-1) for i in range(k)],[a*i/(k-1) for i in range(k)],[flex*i/(k-1) for i in range(k)],bout,-1.)
def caillou():
    m=M();r=np.random.default_rng(1)
    for i in range(6):
        a=i*1.05+r.uniform(-.3,.3);d=(0 if i==0 else r.uniform(.42,.85));e=(.42 if i==0 else r.uniform(.12,.27));bloc(m,(d*np.cos(a),-.05,d*np.sin(a)),(e,e*.8,e*.9),PIERRE if i%2 else PIERRE2,6,seed=i)
    return m.fin()
def stalac():
    m=M();r=np.random.default_rng(2)
    for i in range(5):
        a=i*1.3;d=0 if i==0 else r.uniform(.25,.62);l=1.7 if i==0 else r.uniform(.45,1.1);w=.13+l*.10;x,z=d*np.cos(a),d*np.sin(a);tige(m,[(x,.25,z),(x,-l*.18,z),(x+.03,-l*.58,z),(x,-l,z)],[w*1.6,w,w*.5,.02],PIERRE*1.5,PIERRE2*1.9,6,bout=False)
    return m.fin()
def stalag():
    m=M();r=np.random.default_rng(3)
    for i in range(4):
        a=i*1.7;d=0 if i==0 else r.uniform(.35,.7);l=1.2 if i==0 else r.uniform(.3,.7);w=.16+l*.14;x,z=d*np.cos(a),d*np.sin(a);bloc(m,(x,-.1,z),(w,l,w),PIERRE2 if i%2 else PIERRE,6,prof=((0,1.35),(.18,.9),(.6,.55),(.92,.30),(1.,0)),seed=i)
    return m.fin()
def racines():
    """pendent d'un plafond"""
    m=M();r=np.random.default_rng(4)
    for i in range(5):
        a=i*1.3;l=2.6 if i==0 else r.uniform(.9,2.1);w=.085 if i==0 else r.uniform(.035,.06);x,z=.3*np.cos(a)*(i>0),.3*np.sin(a)*(i>0);u,v=r.uniform(-.3,.3,2);P=[(x*.6,.25,z*.6),(x+u*.4,-l*.3,z-v*.3),(x-u*.3,-l*.65,z+v*.4),(x+u*.5,-l,z+v*.2)];tige(m,P,[w*1.7,w,w*.7,.012],RAC*1.15,RAC2*1.25,4,.25,bout=False)
        if i<3:p=np.array(P[1]);q=r.uniform(-.5,.5,2);tige(m,[p,p+(q[0]*.6,-l*.12,q[1]*.6),p+(q[0],-l*.32,q[1])],[w*.6,w*.45,.01],RAC,RAC2,3,.25,bout=False)
    return m.fin()
def liane():
    """pend d'un plafond ou d'un rebord, quatre mètres"""
    m=M();r=np.random.default_rng(5);T0,T1=A(.08,.30,.22),A(.22,.58,.32)
    for k in range(2):
        l=4. if k==0 else 2.6;ph=k*2.;P=[(.16*np.sin(t*5+ph)+k*.25,.2-l*t,.13*np.cos(t*4+ph)) for t in np.linspace(0,1,6)];m.tube(P,[.026,.022,.02,.017,.013,.008],3,[T0]*6,[0]*6,[0,.1,.25,.45,.7,.95],False)
        for i in range(10 if k==0 else 6):
            t=(i+.6)/(10.4 if k==0 else 6.4);p=np.array((np.interp(t,np.linspace(0,1,6),[q[0] for q in P]),.2-l*t,np.interp(t,np.linspace(0,1,6),[q[2] for q in P])));a=i*2.3+k;d=A(np.cos(a),-.55,np.sin(a));s=A(-np.sin(a),0,np.cos(a));e=r.uniform(.17,.27);o=len(m.v);f=.95*t
            for v,c in((p,T0),(p+d*e*.55+s*e*.42,T1*.85),(p+d*e*.55-s*e*.42,T1),(p+d*e*1.25,T1*1.15)):m.pt(v,c,0,f,-1.)
            m.f+=[(o,o+1,o+2),(o+1,o+3,o+2)]
    return m.fin()
def etagere(c=A(.80,.42,.20),c2=A(.98,.78,.50),lum=.0):
    """champignons en étagère : y sort de la paroi, z monte"""
    m=M();n=6
    for i,(x,z,w) in enumerate(((0,0,.66),(.46,.50,.40),(-.34,-.52,.36))):
        # un coussin épais, bombé dessus, clair sur le bord, sombre dessous
        o=len(m.v);h=.46*w
        for e,dz,cc,a in((.0,h*1.05,c*.70,0),(.70,h*.92,c,0),(1.,h*.30,c2,lum),(.92,-h*.18,c2*.62,lum),(.0,-h*1.15,c*.34,lum*.4)):
            for j in range(n):t=np.pi*j/(n-1);m.pt((x+np.cos(t)*w*e*.95,-.05+np.sin(t)*w*e*.85,z+dz),cc,a,0,-1.)
        for k in range(4):
            for j in range(n-1):u=o+k*n+j;m.f+=[(u,u+1,u+n),(u+1,u+n+1,u+n)]
    return m.fin()
def os_cotes():
    """une petite cage à demi enterrée"""
    m=M()
    tige(m,[(-1.1,.42,0),(-.4,.60,.03),(.4,.58,-.02),(1.1,.36,0)],[.07,.10,.10,.05],OS2,OS_,5)
    for i,x in enumerate((-.75,-.38,0.,.38,.75)):
        w=.62-abs(i-2)*.09
        for s in(-1,1):
            if (i,s)==(3,1):continue
            tige(m,[(x,.54,0),(x+.04,.60,s*w*.55),(x+.09,.30,s*w),(x+.07,-.1,s*w*.92)],[.05,.048,.04,.03],OS_,OS2,4,bout=False)
    return m.fin()
def os_crane():
    m=M();bloc(m,(0,-.04,0),(.34,.44,.30),OS_,8,prof=((0,.7),(.3,1.),(.68,.82),(.93,.42),(1.,0)),seed=2);bloc(m,(.38,-.03,0),(.26,.24,.17),OS_*.94,6,prof=((0,.9),(.5,1.),(.9,.6),(1.,0)),seed=3)
    for s in(-1,1):
        bloc(m,(.20,.20,s*.17),(.085,.085,.085),A(.07,.05,.06),5,ax=(.55,.35,s*.8),prof=((0,1.),(.9,.8),(1.,0)));tige(m,[(-.12,.34,s*.2),(-.22,.48,s*.42),(-.10,.70,s*.55)],[.06,.045,.01],OS_,OS2,4,bout=False)
    for a,x,z,l in((.6,-.75,.45,.9),(2.2,.25,-.75,.75),(1.1,-.55,-.55,.6)):
        u=A(np.cos(a),0,np.sin(a));p=A(x,.05,z);tige(m,[p,p+u*l*.12,p+u*l*.85,p+u*l],[.085,.045,.045,.085],OS_,OS2,5)
    return m.fin()
def nid():
    m=M();r=np.random.default_rng(8);B0,B1=A(.26,.16,.10),A(.46,.30,.18)
    for i in range(15):a=i*.419+r.uniform(-.1,.1);q=r.uniform(.42,.56);b=a+r.uniform(.6,1.);tige(m,[(q*np.cos(a),r.uniform(0,.08),q*np.sin(a)),(q*1.1*np.cos((a+b)/2),r.uniform(.10,.20),q*1.1*np.sin((a+b)/2)),(q*np.cos(b),r.uniform(.04,.24),q*np.sin(b))],[.03,.026,.012],B0,B1,3,bout=False)
    for i in range(8):a=i*2.4;q=.09*np.sqrt(i)*1.2;bloc(m,(q*np.cos(a),.02+.03*(8-i)/8,q*np.sin(a)),(.10,.15,.10),A(.72,.40,.18) if i%3 else A(.55,.60,.24),5,seed=i)
    return m.fin()
def bulbes():
    """bulbes dorés sur tiges courbes, une lueur douce"""
    m=M();r=np.random.default_rng(9);T0,T1=A(.10,.20,.13),A(.28,.40,.20)
    for i in range(4):
        a=i*1.6;h=r.uniform(.45,.95);q=r.uniform(.12,.3);p=A(q*1.7*np.cos(a),h,q*1.7*np.sin(a));m.tube([(q*.4*np.cos(a),0,q*.4*np.sin(a)),(q*np.cos(a),h*.75,q*np.sin(a)),p],[.03,.022,.016],3,[T0,T1,T1],[0,0,.1],[0,.3,.6],False);o=len(m.v);e=r.uniform(.10,.16)
        for w,y,c,l in((.25,.05,A(.55,.42,.20),.2),(1.,-.5*e*2,A(.78,.42,.14),.20),(.72,-1.25*e*2,A(.90,.58,.22),.36),(.0,-1.75*e*2,A(.80,.46,.16),.28)):
            for j in range(6):c_,s_=cs(j*1.0472);m.pt(p+(c_*w*e,y,s_*w*e),c,l,.6)
        for k in range(3):
            for j in range(6):u,v=o+k*6+j,o+k*6+(j+1)%6;m.f+=[(u,u+6,v),(v,u+6,v+6)]
    return m.fin()
def corail():
    """doigts pâles qui poussent sur les vieux os"""
    m=M();r=np.random.default_rng(10);C0,C1=A(.26,.22,.36),A(.58,.52,.70)
    for i in range(7):
        a=i*.9;q=.10+.30*r.random();h=r.uniform(.35,1.)*(1.2-q);u=A(np.cos(a),0,np.sin(a));p=u*q;m.tube([p,p+u*.08+(0,h*.5,0),p+u*.03+(0,h,0)],[.085,.07,.075],5,[C0,C0*.6+C1*.4,C1],[0,.05,.16],[0,0,.05],True,-1.)
        if i%2:k=p+u*.07+A(0,h*.45,0);w=A(-u[2],0,u[0])*(1 if i%4==1 else -1);m.tube([k,k+w*.14+(0,.10,0),k+w*.18+(0,.32,0)],[.05,.05,.055],4,[C0,C0*.6+C1*.4,C1],[0,.05,.16],[0,0,.05],True,-1.)
    return m.fin()
def cheminee():
    """cheminées de la source : pierre rouille, lèvre crème, eau claire dedans"""
    m=M();R0,R1,CR=A(.42,.19,.10),A(.70,.38,.18),A(.92,.80,.58)
    for i,(x,z,h,w) in enumerate(((0,0,1.15,.42),(.62,.22,.62,.30),(-.30,.58,.44,.26),(-.52,-.30,.75,.28))):
        n=7;o=len(m.v);r=np.random.default_rng(i);j=r.uniform(.88,1.12,n)
        for e,y,c,a in((1.55,-.1,R0,0),(1.18,h*.22,R1,0),(1.05,h*.24,R0,0),(.95,h*.58,R1,0),(.86,h*.60,R0,0),(.90,h*.93,CR,0),(.78,h,CR*1.05,0),(.58,h*.94,CR*.7,0),(.0,h*.86,A(.14,.52,.60),.5)):
            for s in range(n):c_,s_=cs(6.2832*s/n);m.pt((x+c_*w*e*j[s],y,z+s_*w*e*j[s]),c,a,0,-1.)
        for k in range(8):
            for s in range(n):u,v=o+k*n+s,o+k*n+(s+1)%n;m.f+=[(u,u+n,v),(v,u+n,v+n)]
    return m.fin()
def jarre(cassee=False):
    """jarre oumée : ronde comme un galet, cerclée d'or au cordeau"""
    m=M();n=10;P0=A(.62,.55,.42);P=[(.30,0,P0*.6),(.52,.22,P0*.85),(.64,.52,P0),(.66,.62,OR_),(.66,.70,OR_*1.1),(.62,.80,P0*1.05),(.40,1.10,P0*1.1),(.26,1.20,P0*.9),(.28,1.30,OR_*1.1),(.33,1.36,P0*1.2),(.22,1.30,P0*.3)]
    if cassee:P=P[:5]
    o=len(m.v);r=np.random.default_rng(3);haut=r.uniform(-.16,.14,n)
    for i,(q,h,c) in enumerate(P):
        for s in range(n):c_,s_=cs(6.2832*s/n);m.pt((q*c_,h+(haut[s] if cassee and i>=3 else 0),q*s_),c,.25 if c[0]>.8 and c[2]<.3 else 0,0,-1.)
    if cassee:
        for s in range(n):c_,s_=cs(6.2832*s/n);m.pt((.5*c_,.10,.5*s_),P0*.28,0,0,-1.)
        P=P+[0]
    for i in range(len(P)-1):
        for s in range(n):u,v=o+i*n+s,o+i*n+(s+1)%n;m.f+=[(u,u+n,v),(v,u+n,v+n)]
    if cassee:
        for a in(.4,2.6,4.4):
            u=A(np.cos(a),0,np.sin(a));w=A(-u[2],0,u[0]);p=u*.95;k=len(m.v)
            for v,c in((p-w*.2,P0*.7),(p+u*.24+(0,.10,0),P0*1.1),(p+w*.22,P0),(p+u*.08+(0,.16,0),OR_)):m.pt(v,c,0,0,-1.)
            m.f+=[(k,k+1,k+3),(k+1,k+2,k+3)]
    return m.fin()
def tambour():
    """morceau de colonne oumée, couché : pierre pâle, un filet d'or, un cercle gravé au bout"""
    m=M();n=9;w=.62
    for x0,l in((-.72,1.25),(.95,.62)):
        o=len(m.v);L=[(x0,w*.0,PALE_*.7),(x0,w*.42,PALE_*.7),(x0,w*.46,OR_),(x0,w*.60,OR_),(x0,w*.64,PALE_*.8),(x0,w*.94,PALE_*.95),(x0+.06,w,PALE_*1.1),(x0+l*.45,w,PALE_),(x0+l*.45,w*.95,OR_),(x0+l*.55,w*.95,OR_),(x0+l*.55,w,PALE_),(x0+l,w*.97,PALE_*1.05),(x0+l-.05,0,PALE_*.6)]
        for i,(x,e,c) in enumerate(L):
            for s in range(n):c_,s_=cs(6.2832*s/n);m.pt((x,w*.82+c_*e,s_*e*(1 if x0<0 else .98)+(0 if x0<0 else .16)),c,.22 if c[0]>.8 else 0,0,-1.)
        for i in range(len(L)-1):
            for s in range(n):u,v=o+i*n+s,o+i*n+(s+1)%n;m.f+=[(u,u+n,v),(v,u+n,v+n)]
    return m.fin()
def grande_fougere():
    """fougère arborescente, plus haute que Soren"""
    m=M();r=np.random.default_rng(12);T0,T1=A(.22,.15,.11),A(.32,.22,.15);V0,V1=A(.04,.20,.16),A(.17,.50,.28);H=2.5
    n=7;o=len(m.v);P=[(0,-.15,0),(.06,.5,.02),(-.03,1.0,.05),(.04,1.5,0),(0,2.,.03),(.02,H,0)]
    for i,p in enumerate(P):
        for k,(e,dy,c) in enumerate(((.24-.02*i,0,T1),(.20-.018*i,.10,T0))):
            for s in range(n):c_,s_=cs(6.2832*s/n);m.pt((p[0]+c_*e,p[1]+dy,p[2]+s_*e),c,0,0,-1.)
    for i in range(11):
        for s in range(n):u,v=o+i*n+s,o+i*n+(s+1)%n;m.f+=[(u,u+n,v),(v,u+n,v+n)]
    for k in range(9):
        a=k*.698+r.uniform(-.15,.15);l=r.uniform(1.7,2.5);d=A(np.cos(a),0,np.sin(a));q=A(-d[2],0,d[0]);N=6;ax=[A(0,H+.05,0)+d*l*t+A(0,l*(.75*t-1.05*t*t),0) for t in np.linspace(0,1,N+1)]
        for i in range(N):
            # deux rangées de folioles larges : une fronde dessinée, pas un nuage de feuilles
            p,p1=ax[i],ax[i+1];w=.52*np.sin(np.pi*min(1.,.22+.80*(i+.5)/N));f=((i+1)/N)*.45
            for s in(-1,1):
                b=len(m.v);m.pt(p,V0,0,f);m.pt(p1,V0*1.3,0,f);m.pt(p*.35+p1*.65+q*s*w+d*.16+(0,-w*.42,0),V1*(1.08 if s>0 else .86),0,f+.12);m.f.append((b,b+1,b+2))
    return m.fin()
def eclat_noir():
    v,n,c,u,f=cristal((.035,.05,.075),(.13,.19,.26),5,5);c[:,3]=0;u[:,1]=-1;return v,n,c,u,f
def rocaille():
    """gros morceau anguleux tombé du plafond, avec ses éclats"""
    m=M()
    for i,(x,z,e) in enumerate(((0,0,.95),(.95,.35,.45),(-.55,.80,.38),(.15,-.95,.30))):bloc(m,(x,-.12,z),(e,e*.85,e*.8),PIERRE if i%2 else PIERRE2,6,ax=(.18*(i%2),1,.12),prof=((0,.95),(.45,1.),(.85,.66),(1.,0)),seed=i+20)
    return m.fin()
TOUT=lambda:dict(caillou=caillou(),rocaille=rocaille(),stalac=stalac(),stalag=stalag(),racines=racines(),liane=liane(),etagere=etagere(),etagere_b=etagere(A(.12,.34,.42),A(.42,.86,.86),.35),os_cotes=os_cotes(),os_crane=os_crane(),nid=nid(),bulbes=bulbes(),corail=corail(),cheminee=cheminee(),
    jarre=jarre(),jarre_cassee=jarre(True),tambour=tambour(),grande_fougere=grande_fougere(),eclat_noir=eclat_noir())
if __name__=='__main__':
    for n,m in TOUT().items():print(n,len(m[0]),len(m[4]))
