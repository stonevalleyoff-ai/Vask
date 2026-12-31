"""Fabrique les pièces de l'Observatoire : les corniches de verre qui tombent, les échafaudages et les charges des dynamiteurs, l'explosion arrêtée,
les lentilles, l'iris du sol, le globe d'Oumara, le Seuil, et les Dunes vues d'en haut.
Usage : python3 outils/observatoire_pieces.py   puis   godot --headless -s outils/portes_range.gd -- observatoire_pieces observatoire_pieces
Matière : Bloc.peint()."""
import sys,os,json,math,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from formes import M as Tas,pt,plaque,pave,bloc,tour,disque,anneau,tube,plat,pend,unit,main_noire,rivet,PEINT,NU,MAT,LUEUR,PIERRE,VITRE
from scipy.spatial import ConvexHull
MA={};X,Y,Z=np.eye(3);T=math.tau;CL,CL2,CL3,OR,NUI='#dccfb4','#c9bb9f','#b7a688','#e0a83c','#3a4a68';BN,CR,ORA,ROU,BOI,BOI2='#434f68','#d8cba6','#c4652f','#8a4a33','#8a6242','#5a3d2c'
H=lambda p=(0,0,0):(np.array(p,float),X,-Z,Y);r=np.random.default_rng(31)
def garder(n,m):v,nr,c,u,w,f=m.fini();MA[n]=dict(v=v,n=nr,c=c,u=u,w=w,f=f)
def coque_(m,P,c,k=VITRE,demi=None,haut=None,hc=None):
    """l'enveloppe d'un nuage de points, une facette par face ; haut : la couleur des faces tournées vers le ciel"""
    P=np.array(P,float);Hu=ConvexHull(P);G={}
    for t,q in zip(Hu.simplices,Hu.equations):G.setdefault(tuple(np.round(q,3)),[]).append(t)
    for q,ts in G.items():
        n=np.array(q[:3]);v=[];f=[]
        for t in ts:
            t=list(t);t=t if np.dot(np.cross(P[t[1]]-P[t[0]],P[t[2]]-P[t[0]]),n)>=0 else t[::-1];o=len(v);v+=[P[i] for i in t];f.append((o,o+1,o+2))
        up_=haut is not None and n[1]>.9
        m.add(v,n,haut if up_ else c,hc if up_ else k,f,None,None if up_ else demi)
def dalle_(m,lx,lz,ep,g,c='#1a2030',sable='#5a4433',dents=.35):
    """un morceau de corniche : plat dessus, en pointe dessous"""
    P=[]
    for k in range(18):
        a=k*T/18;s=max(abs(math.cos(a)),abs(math.sin(a)));q=g.uniform(1-dents*.30,1.);P.append((lx/2*math.cos(a)/s*q,0,lz/2*math.sin(a)/s*q));P.append((lx/2*math.cos(a)/s*q*.97,-ep*.42*g.uniform(.6,1.2),lz/2*math.sin(a)/s*q*.97))
    for k in range(9):P.append((g.uniform(-.3,.3)*lx,-ep*g.uniform(.8,1.5),g.uniform(-.3,.3)*lz))
    coque_(m,P,c,VITRE,(1.2,1.2))
    for k in range(5):          # des langues de sable et de petites cassures sur le dessus
        x,z=g.uniform(-.32,.32)*lx,g.uniform(-.32,.32)*lz;q=g.uniform(.5,1.1);disque(m,H((x,0,z)),0,0,q,[sable,'#6b5240'][k%2],MAT,9,.006+.002*k)
def eclat_(m,p,e,g,c='#1c2334',n=12,al=(1.,.8,.7),k=VITRE):
    P=g.normal(size=(n,3));P/=np.linalg.norm(P,axis=1,keepdims=True);P*=g.uniform(.7,1.15,(n,1))*np.array(al);A_,_=np.linalg.qr(g.normal(size=(3,3)));coque_(m,P@A_*e+np.array(p,float),c,k,(1.8,1.8))
# ------------------------------------------------------------------ les corniches : quatre morceaux de falaise, tenus par les dynamiteurs avec des étais
def corniche(n,lx,lz,ep,s):
    g=np.random.default_rng(s);m=Tas();dalle_(m,lx,lz,ep,g)
    for k in range(3):                                              # des planches jetées par-dessus
        a=g.uniform(-.25,.25);d=np.array([math.cos(a),0,math.sin(a)]);bloc(m,(g.uniform(-.2,.2)*lx,.05,(-.28+.28*k)*lz),(d,Y,np.cross(d,Y)),(lx*.34,.045,.24),[BOI,'#7a5638',BOI2][k],MAT,.015)
    for sx in(-1,1):                                               # une bande peinte au bord : attention
        for k in range(5):x=sx*(lx*.40-.0);bloc(m,(x,.02,(-.36+.18*k)*lz),(X,Y,Z),(.13,.016,.065*lz),[ORA,CR][k%2],MAT,.0)
    return m
for n,lx,lz,ep,s in(('corniche_a',6.2,5.4,2.0,1),('corniche_b',4.4,4.6,1.7,2),('corniche_c',5.2,5.4,2.1,3),('corniche_d',3.2,3.4,1.3,4)):garder(n,corniche(n,lx,lz,ep,s))
# ------------------------------------------------------------------ un échafaudage de la Main Noire, 5 m sur 6, contre la paroi (la paroi est vers -z)
def echafaud(s,larg=5.,haut=6.):
    g=np.random.default_rng(s);m=Tas();w=larg/2;PO=[(x,z) for x in(-w,0,w) for z in(-.9,.9)]
    for x,z in PO:tube(m,[(x,-1.2,z),(x+g.normal()*.04,haut+g.uniform(.1,.9),z+g.normal()*.04)],.075,[ROU,BN][int(x>0)],PEINT,6)
    for y in(0.,haut*.5,haut):
        for z in(-.9,.9):tube(m,[(-w-.4,y-.1,z),(w+.4,y-.1+g.normal()*.05,z)],.06,ROU,PEINT,6)
        for x in(-w,0,w):tube(m,[(x,y-.1,-1.3),(x,y-.1,1.3)],.055,BN,PEINT,6)
        for k in range(6):
            if y and g.random()<.12:continue
            bloc(m,(g.normal()*.12,y+.02,-.80+k*.32),(unit((1,g.normal()*.012,g.normal()*.02)),Y,Z),(w+.2,.035,.14),[BOI,'#7a5638',BOI2,'#9a7350'][k%4],MAT,.012)
    for i in(0,1):
        for y in(0.,haut*.5):x0,x1=[(-w,0),(0,w)][i];x0,x1=(x0,x1) if (i+int(y>0))%2 else (x1,x0);tube(m,[(x0,y,.92),(x1,y+haut*.48,.92)],.035,'#6a6f7a',NU,5)
    x=-w+.55                                                       # l'échelle
    for q in(-.24,.24):tube(m,[(x+q,0,1.25),(x+q,haut+.9,1.02)],.04,BOI,MAT,5)
    for k in range(int(haut/.42)+1):tube(m,[(x-.24,.3+k*.42,1.24-.015*k),(x+.24,.3+k*.42,1.24-.015*k)],.026,BOI2,MAT,5)
    # la bâche et la main noire
    a=np.array([w*.42,haut*.5+1.4,.96]);l,h=1.55,1.25;P=[];N=8
    for i in range(N+1):
        for j in range(5):u=i/N;v=j/4;P.append((a[0]-l+2*l*u,a[1]+h-2*h*v-.18*math.sin(u*math.pi)*(1-v),a[2]+.10*math.sin(u*9+v*3)+.12*v))
    F=[t for i in range(N) for j in range(4) for t in((i*5+j,i*5+j+1,i*5+j+6),(i*5+j,i*5+j+6,i*5+j+5))];m.add(P,Z,ORA,MAT,F+[f[::-1] for f in F]);main_noire(m,(a+Z*.24,X,Y,Z),0,-.05,.72,'#1a1a20')
    # des caisses, un seau, une lampe, des cordes qui pendent
    for k,(x,y,e) in enumerate(((w*.55,0.,.42),(w*.80,0.,.34),(-w*.2,haut*.5,.40),(w*.62,haut*.5,.30),(-w*.55,haut,.36))):bloc(m,(x,y+.06+e*.8,-.1+.2*(k%2)),(unit((1,0,.2*k)),Y,unit((-.2*k,0,1))),(e,e*.8,e*.8),[BN,CR,ORA,'#5a6b86',BN][k],PEINT,.04);plaque(m,(np.array([x,y+.06+e*.8,-.1+.2*(k%2)+e*.82]),X,Y,Z),0,0,e*.5,e*.12,[CR,BN][k%2],MAT,.01)
    for k in range(4):x=-w+.9+k*1.2;y=haut*(.5 if k%2 else 1.);tube(m,pend((x,y-.1,.95),(x+.9,y-.1,.95),.7,6),.022,'#c9b791',MAT,4,False)
    tour(m,H((w*.1,haut*.5+.05,.55)),0,0,[(.10,0),(.15,.05),(.15,.24),(.09,.30)],'#ffcf7a',LUEUR,8);tour(m,H((-w*.6,haut+.05,.5)),0,0,[(.10,0),(.15,.05),(.15,.24),(.09,.30)],'#ffcf7a',LUEUR,8)
    return m
garder('echafaud_a',echafaud(5));garder('echafaud_b',echafaud(6,4.,4.6))
# ------------------------------------------------------------------ une charge : une caisse, neuf bâtons, un fil, un voyant (la lumière est posée par le script)
m=Tas();bloc(m,(0,.24,0),(X,Y,Z),(.52,.24,.36),BOI,MAT,.03)
for i in(-1,1):bloc(m,(i*.40,.24,0),(X,Y,Z),(.05,.26,.38),BOI2,MAT,.01)
main_noire(m,(np.array([0,.24,.365]),X,Y,Z),0,0,.20,'#1a1a20')
for k in range(9):x=-.34+.17*(k%5)+.085*(k//5);y=.56+.15*(k//5);tube(m,[(x,y,-.34),(x,y,.34)],.085,['#b8402c','#a8372a','#c4553a'][k%3],MAT,8);disque(m,(np.array([x,y,.345]),X,Y,Z),0,0,.05,'#e6d6b2',MAT,7,.004)
bloc(m,(0,.60,0),(X,Y,Z),(.47,.20,.05),'#2a2f3a',PEINT,.02);bloc(m,(.12,.90,0),(X,Y,Z),(.17,.10,.13),BN,PEINT,.03);tube(m,[(.1,1.0,0),(.02,1.18,.08),(-.18,1.12,.22),(-.40,.80,.38),(-.62,.10,.46),(-.9,.02,.5)],.018,'#e6b84a',MAT,4,False)
garder('charge',m)
# ------------------------------------------------------------------ l'explosion arrêtée : des langues de feu, des bouffées, des éclats. Tout s'est figé d'un coup
def bouffee(m,p,e,g,teinte,seg=(15,9)):
    """une boule de fumée ou de feu, un peu tordue ; teinte(point) dit sa couleur et sa sorte, face par face"""
    n,K=seg;P=[];a0,b0=g.uniform(0,6),g.uniform(0,6);s=g.uniform(.86,1.12,3)
    for i in range(K+1):
        b=-math.pi/2+math.pi*i/K
        for j in range(n):a=j*T/n;w=1+.09*math.sin(a*3+a0+b*2)+.07*math.sin(b*4+b0);P.append((math.cos(b)*math.cos(a)*w*s[0],math.sin(b)*w*s[1],math.cos(b)*math.sin(a)*w*s[2]))
    N_=np.array(P);P=N_*e+np.array(p,float);G={}
    for i in range(K):
        for j in range(n):
            q=[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j];G.setdefault(teinte(P[q].mean(0)),[]).append(q)
    for (c,k),l in G.items():i=np.array(l).ravel();m.add(P[i],N_[i],c,k,[t for o in range(len(l)) for t in((o*4,o*4+1,o*4+2),(o*4,o*4+2,o*4+3))])
# le feu brille presque deux fois plus que sa couleur (LUEUR) : on le pose sombre
F0,F1,F2,F3=('#8a6a34',LUEUR),('#7a3c10',LUEUR),('#4a1808',LUEUR),('#4a3a42',MAT);S1,S2=('#6a565a',MAT),('#8a7470',MAT)
def rang(q,d=0.):return F0 if q<.65+d else F1 if q<.81+d else F2 if q<.89+d else F3 if q<.99+d else S1 if q<1.12+d else S2
# une boule de feu entière, de rayon 1 à peu près : claire dans les creux, sombre en surface
for v in(0,1):
    m=Tas();g=np.random.default_rng(130+v)
    for k in range(34 if v==0 else 24):
        y=1-2*(k+.5)/(34 if v==0 else 24);a=k*2.39996+v;q=math.sqrt(1-y*y);d=np.array([math.cos(a)*q,y*.92+.06,math.sin(a)*q]);e=g.uniform(.27,.42)*(1.12 if y>0 else .92);h=g.uniform(-.05,.07);bouffee(m,d*g.uniform(.58,.74),e,g,lambda c,h=h:rang(np.linalg.norm(c),h),(13,8))
    garder(f'boule_{v}',m)
# une traînée : un éclat de falaise, et derrière lui le feu, puis la fumée. Le long de +y, l'éclat au bout
for v in range(2):
    m=Tas();g=np.random.default_rng(140+v);eclat_(m,(0,7.2,0),.95,g,al=(1.,.8,.7))
    for k in range(9):
        t=k/8;y=6.6-6.4*t;e=(.62+.30*math.sin(t*3.1))*(1-.35*t);bouffee(m,(g.normal()*.16*t,y,g.normal()*.16*t),e,g,lambda c,t=t:(F0 if t<.18 else F1 if t<.42 else F2 if t<.58 else F3 if t<.8 else S1),(9,6))
    garder(f'trainee_{v}',m)
for k in range(4):m=Tas();g=np.random.default_rng(40+k);eclat_(m,(0,0,0),1.,g,al=[(1.,.7,.6),(1.2,.5,.8),(.8,1.1,.6),(1.4,.45,.5)][k]);garder(f'eclat_{k}',m)
def boule(m,p,e,c,g,k=MAT):bouffee(m,p,e,g,lambda q:(c,k),(12,7))
# ------------------------------------------------------------------ une lentille : son pied, son cercle d'or ; le verre est à part. L'origine est au milieu du verre
m=Tas();tour(m,H((0,-2.2,0)),0,0,[(.86,0),(.90,.10),(.62,.24),(.30,.40),(.24,.92),(.38,1.02),(.38,1.10),(.16,1.16)],CL,PIERRE,18)
for y,q in((-2.10,.90),(-1.32,.27)):anneau(m,H((0,y,0)),0,0,q-.03,q+.05,.07,OR,LUEUR,20)
tube(m,[(math.cos(a)*.92,math.sin(a)*.92,0) for a in np.linspace(math.pi,T,13)],[.10]*13,CL2,PIERRE,8)
for s in(-1,1):tour(m,(np.array([s*.92,0,0]),Y,Z,X*s),0,0,[(.20,-.10),(.20,.06),(.12,.12),(0,.14)],NUI,PIERRE,10);disque(m,(np.array([s*1.07,0,0]),Y,Z,X*s),0,0,.09,OR,LUEUR,9)
garder('lentille_pied',m)
m=Tas();anneau(m,(np.zeros(3)-Z*.09,X,Y,Z),0,0,.62,.80,.18,CL,PIERRE,26);anneau(m,(Z*.095,X,Y,Z),0,0,.68,.73,.02,OR,LUEUR,26);anneau(m,(-Z*.095,X,Y,-Z),0,0,.68,.73,.02,OR,LUEUR,26)
for k in range(8):a=k*T/8;d=X*math.cos(a)+Y*math.sin(a);bloc(m,d*.80,(d,np.cross(Z,d),Z),(.06,.10,.13),NUI if k%2 else CL2,PIERRE,.02)
garder('lentille_cercle',m)
m=Tas();tour(m,(np.zeros(3),X,Y,Z),0,0,[(.62,0),(.45,.10),(.24,.16),(0,.18)],'#bfeef0',LUEUR,20);tour(m,(np.zeros(3),X,-Y,-Z),0,0,[(.62,0),(.45,.10),(.24,.16),(0,.18)],'#bfeef0',LUEUR,20);garder('lentille_verre',m)
# le cristal du milieu, sur ses trois pieds
m=Tas()
for k in range(3):a=k*T/3+.4;d=X*math.cos(a)+Z*math.sin(a);tube(m,[d*2.35+Y*.02,d*1.5+Y*.95,d*.62+Y*1.05],[.10,.08,.06],CL,PIERRE,7);disque(m,H(d*2.35),0,0,.24,CL2,PIERRE,10,.05)
anneau(m,H((0,1.0,0)),0,0,.50,.66,.12,OR,LUEUR,20);garder('cristal_pied',m)
m=Tas();P=[(math.cos(k*T/6)*.42,0,math.sin(k*T/6)*.42) for k in range(6)]+[(math.cos(k*T/6+.5)*.30,.42,math.sin(k*T/6+.5)*.30) for k in range(6)]+[(0,.95,0),(0,-.75,0)];coque_(m,P,'#9fdfe4',LUEUR);garder('cristal',m)
# ------------------------------------------------------------------ les sphères au plafond : trois cercles gradués, l'un dans l'autre, et l'étoile au milieu
for n,R_,w,nb in(('armille_a',4.3,.30,36),('armille_b',3.3,.26,28),('armille_c',2.3,.22,20)):
    m=Tas();anneau(m,(-Z*w*.5,X,Y,Z),0,0,R_-w*.5,R_+w*.5,w,CL2,PIERRE,60)
    for s in(-1,1):anneau(m,(Z*s*w*.52,X,Y*s,Z*s),0,0,R_-.05,R_+.05,.03,OR,LUEUR,60)
    for k in range(nb):a=k*T/nb;d=X*math.cos(a)+Y*math.sin(a);bloc(m,d*(R_+w*.5),(d,np.cross(Z,d),Z),(.07+.07*(k%4==0),.035,w*.4),[NUI,OR][k%4==0],PIERRE,.0)
    for k,a in enumerate((.6,2.7,4.4)):d=X*math.cos(a)+Y*math.sin(a);boule(m,d*R_,[.42,.34,.27][k]*(R_/4.3)**.5,[['#c78a52','#3f7f8a','#7a5a8a'],['#58a082','#a4583c','#c9bb9f'],['#e0a83c','#3f4f96','#86395f']][['armille_a','armille_b','armille_c'].index(n)][k],r,PIERRE)
    garder(n,m)
m=Tas();boule(m,(0,0,0),.75,'#ffdf9a',r,LUEUR);[tube(m,[u*.7*s,u*1.35*s],[.07,.01],OR,LUEUR,5) for u in(X,Y,Z,unit((1,1,0)),unit((1,-1,0)),unit((0,1,1)),unit((0,1,-1))) for s in(-1,1)];garder('armille_etoile',m)
# ------------------------------------------------------------------ l'iris du sol : dix lames qui rentrent dans la pierre (une lame, son axe vers +x)
def lame(R0,R1,n,ep,c,c2,fil):
    m=Tas();a=math.pi/n+.16;A_=np.linspace(-a,a,7);U=[(R0*math.cos(t),0,-R0*math.sin(t)) for t in A_];V=[(R1*math.cos(t),0,-R1*math.sin(t)) for t in A_];k=len(A_);P=np.array(U+V);F=[t for i in range(k-1) for t in((i,i+1,k+i+1),(i,k+i+1,k+i))];m.add(P,Y,c,PIERRE,F);m.add(P-Y*ep,-Y,c2,PIERRE,F)
    for Q,nn in((U,-X),(V,X)):m.add(np.concatenate([Q,np.array(Q)-Y*ep]),nn,c2,PIERRE,F)
    for i,s in((0,1),(k-1,-1)):q=np.array([U[i],V[i],np.array(V[i])-Y*ep,np.array(U[i])-Y*ep]);m.add(q,Z*s,c2,PIERRE,[(0,1,2),(0,2,3)])
    tube(m,[np.array(U[k//2])*1.0+Y*.012+X*.12,np.array(V[k//2])+Y*.012-X*.15],fil,OR,LUEUR,4,False);disque(m,H(((R0*.35+R1*.65),.0,0)),0,0,(R1-R0)*.10,NUI,PIERRE,10,.012);return m
garder('iris_lame',lame(.05,2.25,10,.14,CL2,CL3,.03));garder('seuil_lame',lame(.06,2.85,12,.16,CL2,NUI,.035))
# ------------------------------------------------------------------ le globe d'Oumara : des fils de lumière, quatre régions, et tout au fond, un cinquième lieu
R_=2.5;m=Tas();S_=lambda la,lo,q=R_:np.array([math.cos(la)*math.cos(lo)*q,math.sin(la)*q,math.cos(la)*math.sin(lo)*q]);FI='#4f8f9a'
for k in range(-3,4):la=k*math.pi/8.5;tube(m,[S_(la,j*T/36) for j in range(37)],.012,FI,LUEUR,3,False)
for k in range(12):tube(m,[S_(la,k*T/12) for la in np.linspace(-1.2,1.2,15)],.010,FI,LUEUR,3,False)
def tache_(la,lo,q,c,nb=9,s=1,bl=.28):
    n=S_(la,lo,1.);u=unit(np.cross(Y,n));v=np.cross(n,u);g=np.random.default_rng(s);w=1+g.uniform(-bl,bl,nb);P=[unit(n*R_+(u*math.cos(i*T/nb)+v*math.sin(i*T/nb))*q*w[i])*(R_+.02) for i in range(nb)];C_=n*(R_+.05);m.add([C_]+P,n,c,LUEUR,[(0,1+i,1+(i+1)%nb) for i in range(nb)]+[(0,1+(i+1)%nb,1+i) for i in range(nb)]);return n,u,v
REG=[(.42,.3,.92,'#7a4a34','#e0a83c'),(.10,2.0,.86,'#3f8f8a','#8fe9e0'),(.55,3.6,.74,'#b8a98a','#fff0c8'),(-.45,4.9,.88,'#8a3a22','#ff9a4a')]
for i,(la,lo,q,c,c2) in enumerate(REG):
    n,u,v=tache_(la,lo,q,c,11,i);o=n*(R_+.10);RR=(o,u,v,n)
    anneau(m,RR,0,0,q*.40,q*.46,.02,c2,LUEUR,20)
    if i==0:[tube(m,[pt(RR,q*.24*math.cos(a),q*.24*math.sin(a)),pt(RR,0,0,.02)],.02,c2,LUEUR,4,False) for a in(1.57,3.67,5.76)]          # les Dunes : un éclat
    if i==1:[tube(m,[pt(RR,q*(-.2+.2*j),q*.26),pt(RR,q*(-.2+.2*j)+.04,0),pt(RR,q*(-.2+.2*j),-q*.26)],.02,c2,LUEUR,4,False) for j in range(3)]     # les Chutes : trois filets
    if i==2:tube(m,[pt(RR,-q*.22,-q*.22),pt(RR,-q*.22,q*.08),pt(RR,0,q*.28),pt(RR,q*.22,q*.08),pt(RR,q*.22,-q*.22)],.02,c2,LUEUR,4,False)         # la Cité : une porte
    if i==3:[tube(m,[pt(RR,q*.10*math.cos(a),q*.10*math.sin(a)),pt(RR,q*.28*math.cos(a),q*.28*math.sin(a))],.02,c2,LUEUR,4,False) for a in np.arange(6)*T/6]   # les Forges : une braise
garder('globe',m)
m=Tas();RR=(-Y*(R_+.06),X,Z,-Y);disque(m,RR,0,0,.62,'#120f1c',MAT,20,.0);disque(m,(-Y*(R_-.02),X,-Z,Y),0,0,.62,'#120f1c',MAT,20,.0)
for q in(.62,.44,.26):anneau(m,RR,0,0,q-.03,q+.02,.03,'#ffe9b0',LUEUR,28)
disque(m,RR,0,0,.09,'#fff6df',LUEUR,10,.05);garder('globe_fond',m)
m=Tas();tour(m,H(),0,0,[(3.4,0),(3.4,.16),(3.0,.30),(2.6,.34),(2.5,.62),(1.2,.70),(.5,.9),(.3,1.6),(.55,1.86),(0,1.9)],CL2,PIERRE,34);anneau(m,H((0,.30,0)),0,0,2.75,2.86,.05,OR,LUEUR,40);anneau(m,H((0,.66,0)),0,0,1.5,1.58,.04,OR,LUEUR,30)
for k in range(12):a=k*T/12;d=X*math.cos(a)+Z*math.sin(a);bloc(m,d*3.18+Y*.24,(d,Y,np.cross(d,Y)),(.10,.05,.34),NUI,PIERRE,.02)
garder('globe_pied',m)
# ------------------------------------------------------------------ le Seuil : un grand anneau dressé contre le mur (il regarde vers +z ; l'origine est au milieu)
m=Tas();RR=(-Z*.1,X,Y,Z)
for k in range(24):
    a=(k+.5)*T/24;d=X*math.cos(a)+Y*math.sin(a);u=np.cross(Z,d);bloc(m,d*3.42+Z*(.30+.06*(k%2)),(d,u,Z),(.58+.05*(k%2),3.42*math.pi/24-.02,.42),[CL,CL2,CL,CL3][k%4],PIERRE,.07)
    if k%2:tour(m,(d*3.42+Z*.76,X,Y,Z),0,0,[(.24,0),(.24,.06),(.14,.12),(0,.13)],NUI,PIERRE,12);anneau(m,(d*3.42+Z*.88,X,Y,Z),0,0,.07,.11,.02,OR,LUEUR,10)
for q0,q1,z in((2.72,2.84,.62),(4.02,4.12,.50),(4.55,4.62,.12)):anneau(m,(Z*z,X,Y,Z),0,0,q0,q1,.06,OR,LUEUR,64)
for s in(-1,1):
    bloc(m,(s*3.1,-3.35,.75),(X,Y,Z),(1.15,.34,.80),CL2,PIERRE,.08);bloc(m,(s*3.2,-2.80,.62),(X,Y,Z),(.80,.24,.56),CL3,PIERRE,.06)
    for k in range(3):anneau(m,(np.array([s*(4.9+.55*k),.5+1.1*k,.02]),X,Y,Z),0,0,.30-.05*k,.36-.05*k,.05,OR,LUEUR,16)
garder('seuil_cadre',m)
# un bloc de voûte, tombé ou qui tombe encore : bombé dessus, son morceau de nervure dessous
for n,s in(('voute_a',1),('voute_b',2),('voute_c',3)):
    g=np.random.default_rng(60+s);m=Tas();lx,lz=[2.6,3.0,2.2][s-1],[2.4,2.0,2.6][s-1]
    for i in range(3):
        for j in range(2):
            bloc(m,((-1+i)*lx/3,-.36+.02*g.normal()-.05*abs(i-1),(-.5+j)*lz/2),(X,Y,Z),(lx/6-.015,.36*g.uniform(.86,1.),lz/4-.015),[CL,CL2,CL3][(i+j*2+s)%3],PIERRE,.06)
    bloc(m,(0,-.80,0),(X,Y,Z),(lx*.46,.14,.22),NUI,PIERRE,.04);tube(m,[(-lx*.46,-.96,0),(lx*.46,-.96,0)],.045,OR,LUEUR,5,False);garder(n,m)
# ------------------------------------------------------------------ les Dunes, vues d'en haut : le camp au pied, la tour du forage, les épaves, le temple au loin. Repère de la zone
m=Tas();g=np.random.default_rng(90);dx=lambda x,z,y=0.:np.array([x-335.5,y-12.,z+189.])
def boite_(x,y,z,c,k=MAT):p0=dx(x[0],z[0],y[0]);p1=dx(x[1],z[1],y[1]);bloc(m,(p0+p1)/2,(X,Y,Z),np.abs(p1-p0)/2,c,k,.0)
boite_((214,341),(-1.4,-.2),(-187,-43),'#2a2630')                              # la cour, plus sombre que le verre
for a,b,h,c in(((222,240),(-187,-172),3.6,ROU),((243,257),(-187,-172),3.8,BN),((270,293),(-187.4,-176),4.2,ROU),((258.4,300),(-174,-138),11.,'#39465e'),((214,218),(-186,-130),5.,BN),((300,341),(-134,-131.4),6.,ROU),((338,341),(-175,-132),6.,BN)):
    boite_(a,(-.2,h),b,c)
    for k in range(5):boite_((g.uniform(a[0],a[1]-2),0+g.uniform(a[0]+1,a[1])),(h,h+g.uniform(.2,.9)),(b[0]+k*(b[1]-b[0])/5,b[0]+(k+.7)*(b[1]-b[0])/5),[CR,ORA,ROU,'#5a6b86'][k%4]) if False else None
for k in range(46):x=g.uniform(218,337);z=g.uniform(-184,-60);p=dx(x,z,g.uniform(1.5,5.));bloc(m,p,(X,Y,Z),(.28,.22,.28),'#ffb85a',LUEUR,.0)
for k in range(60):x=g.uniform(218,337);z=g.uniform(-184,-60);e=g.uniform(.5,1.8);boite_((x-e,x+e),(-.2,g.uniform(.6,2.8)),(z-e*.7,z+e*.7),[CR,ORA,ROU,BN,'#5a6b86'][k%5])
for s,t in((-1,-1),(-1,1),(1,-1),(1,1)):p=dx(322.5+s*8,-160+t*7);tube(m,[p,dx(322.5+s*6.4,-160+t*5.6,20)],.5,BN,MAT,5)
boite_((313,332),(19,21),(-168,-152),'#39465e');tube(m,[dx(322.5,-160,19),dx(322.5,-160,2)],1.2,ROU,MAT,7)
for k in range(26):x=g.uniform(60,250);z=g.uniform(-70,60);h=g.uniform(4,22);p=dx(x,z,-6);bloc(m,p+Y*h/2,(unit((1,.2*g.normal(),0)),unit((-.1,1,.1)),Z),(g.uniform(3,9),h/2,g.uniform(2,5)),['#39465e',ROU,'#4a3f4c','#5a6b86'][k%4],MAT,.0)
for y0,y1,a,b,c,d in((-2,25,-160,-120,-150,-100),(25,50,-157,-124,-147,-105),(50,74,-153,-128,-142,-111),(74,112,-146,-135,-132,-120)):boite_((a,b),(y0,y1),(c,d),'#8f8272')
for k in range(5):boite_((-119.8,-119.2),(4+k*14,14+k*14),(-128+k*1.5,-122-k*1.5),'#c08a3a',LUEUR)
for k in range(64):
    x=g.uniform(-240,230);z=g.uniform(-150,190);p=dx(x,z,-14)
    if -170<x<-110 and -160<z<-90:continue
    h=g.uniform(14,60)*(1 if k%4 else 1.5);e=h*g.uniform(.10,.17);coque_(m,[p+np.array([math.cos(a)*e,0,math.sin(a)*e]) for a in np.arange(5)*T/5+g.random()]+[p+np.array([g.normal()*h*.10,h*.55,g.normal()*h*.10]),p+np.array([g.normal()*h*.12,h,g.normal()*h*.12])],'#1a1e2c',VITRE,(.10,.10))
q=dx(-180,140,-10)
for k in range(17):a=.35+k*.155;d=X*math.cos(a)+Y*math.sin(a);bloc(m,q+d*46,(d,np.cross(Z,d),Z),(3.4,3.2,3.),'#8f8272',MAT,.0)          # le grand anneau brisé
garder('lointain',m)
b=bytearray();d={}
for n,m in MA.items():
    e={'n':len(m['v']),'nf':len(m['f'])}
    for q,k,t in(('v','v','f4'),('nr','n','f4'),('c','c','f4'),('u','u','f4'),('w','w','f4'),('f','f','i4')):
        if k in m:e[q]=len(b);b+=np.ascontiguousarray(m[k],t).tobytes()
    d[n]=e
json.dump(d,open('/tmp/observatoire_pieces.json','w'));open('/tmp/observatoire_pieces.bin','wb').write(b);print('pièces :',{n:len(m['f']) for n,m in MA.items()})
