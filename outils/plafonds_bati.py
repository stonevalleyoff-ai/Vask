# suite de plafonds.py : ce qu'il y a dans le quartier. D'abord ce qui est à l'endroit, puis, après LAMPES_E, tout ce qui pend (coordonnées E_(u, h, v)).
g=np.random.default_rng(404);FE,FE2,FE3='#4b5566','#5a6476','#414a5c';BLE,ROS,VER='#5d8fa3','#b9673f','#7f8f5a'
def hasard(*c):return c[int(g.integers(len(c)))]
def jarre_(m,p,r,h,col,pan=True):p=V(*p);FO.tour(m,RY(p),0,0,[(r*.55,0),(r*.95,h*.3),(r,h*.5),(r*.72,h*.8),(r*.42,h*.9),(r*.55,h)],col,MAT,10);pan and FO.anneau(m,RY(p+UP*h*.48),0,0,r*.95,r*1.04,h*.07,OR,NU,10)
# ------------------------------------------------------------------ les plaques de fer : ce qui porte. Un bord d'or dit jusqu'où.
def rue(m,d,P,l,pas=1.55,bord=True,or_=.07):
    """une rue de plaques le long de P (points), l : sa demi-largeur"""
    Q=trace_(P,pas);nb=max(1,int(round(l*2/1.6)))
    for i in range(len(Q)-1):
        a,b=Q[i],Q[i+1];L=np.linalg.norm(b-a);t=(b-a)/L;s=FO.unit(np.cross(t,UP));n=np.cross(s,t);c=(a+b)/2-n*.12
        for k in range(nb):FO.bloc(m,c+s*(-l+(k+.5)*2*l/nb),(t,n,s),(L/2*.985,.12,l/nb*.975),FO.ton(hasard(FE,FE2,FE3),g.uniform(.9,1.1)),NU if g.random()<.22 else PEINT,.03)
        if bord:
            for q in(-1,1):FO.bloc(d,c+s*q*(l+or_)+n*.03,(t,n,s),(L/2*.97,.15,or_),OR,NU,.015)
def place_(m,d,c,r1,r0=0.,pas=1.9):
    """une place ronde, en couronnes"""
    k=max(1,int(round((r1-r0)/pas)));R_=np.linspace(r0,r1,k+1)
    for a,b in zip(R_[:-1],R_[1:]):
        q=(a+b)/2;n=max(5,int(round(2*PI*q/2.1)))
        for i in range(n):
            t=(i+.5*(int(a*3)%2))*2*PI/n;e=V(math.cos(t),0,math.sin(t));s=V(-e[2],0,e[0]);FO.bloc(m,V(*c)+e*q-UP*(.135+.010*(i%2)+.005*(i==n-1)),(s,UP,e),(q*math.tan(PI/n)*1.0+.10*(b-a)/2,.12,(b-a)/2*.97),FO.ton(hasard(FE,FE2,FE3),g.uniform(.9,1.1)),NU if g.random()<.2 else PEINT,.03)
    FO.anneau(d,RY(V(*c)-UP*.16),0,0,r1+.0,r1+.14,.2,OR,NU,40)
def carre_(m,d,c,du,dv,pas=1.7):
    nu,nv=max(1,int(round(du*2/pas))),max(1,int(round(dv*2/pas)))
    for i in range(nu):
        for k in range(nv):FO.bloc(m,V(*c)+V(-du+(i+.5)*2*du/nu,-.12,-dv+(k+.5)*2*dv/nv),(X1,UP,Z1),(du/nu*.975,.12,dv/nv*.975),FO.ton(hasard(FE,FE2,FE3),g.uniform(.9,1.1)),NU if g.random()<.2 else PEINT,.03)
    for q in(-1,1):FO.bloc(d,V(*c)+V(0,-.09,q*(dv+.07)),(X1,UP,Z1),(du+.14,.15,.07),OR,NU,.015);FO.bloc(d,V(*c)+V(q*(du+.07),-.09,0),(X1,UP,Z1),(.07,.15,dv),OR,NU,.015)
# ------------------------------------------------------------------ l'arrivée : la porte posée à l'envers, le quai, l'îlot et son socle
for q in(-1,1):FO.bloc(OUS,W_(-44.2,41.6,-11+q*2.55),(X1,UP,Z1),(.55,2.5,.42),PO,PIERRE,.1)
FO.bloc(OUS,W_(-44.2,44.1,-11),(X1,UP,Z1),(.6,.4,3.),POC,PIERRE,.1);FO.bloc(OU,W_(-43.5,43.9,-11),(X1,UP,Z1),(.08,.10,2.5),OR,NU,.02)
for k in range(7):t=PI+PI*(k+.5)/7;FO.bloc(OU,W_(-44.2,41.9,-11)+V(0,math.sin(t)*2.45,math.cos(t)*2.3),(V(0,math.sin(t),math.cos(t)),V(0,math.cos(t),-math.sin(t)),X1),(.3,.5,.5),[POC,PO][k%2],PIERRE,.08)
for k,(p,r) in enumerate([(ILE,3.3)]+PAS_):sol_rond(OU,p-UP*.02,r,hasard(PO,POC),11,3 if k==0 else 2)
SOC=ILE+V(.6,0,0);FO.tour(OUS,RY(SOC),0,0,[(1.15,0),(1.15,.18),(.9,.28),(.62,.4),(.55,.62),(.8,.72),(.8,.84),(0,.84)],POC,PIERRE,14);FO.anneau(OU,RY(SOC+UP*.74),0,0,.78,.88,.10,OR,NU,16)
for a in range(4):t=a*PI/2+.78;c=ILE+V(math.cos(t),0,math.sin(t))*2.75;prisme(OUS,c-UP*.2,UP,.26,1.5,PO2,PIERRE,6,t,9.,.08);FO.tour(OU,RY(c+UP*1.3),0,0,[(.2,0),(.26,.12),(.16,.3),(0,.36)],OR,NU,8)
caisse(PIS,E0+V(-.6,0,1.9),(.55,.4,.45),.3,BL);bidon(PIS,E0+V(.4,0,2.2),ROU);chut(E0+V(-1.9,2.3,-2.5),(0,0,1),.8)
LAMPES+=[(E0+V(0,2.8,0),V(1.,.70,.40),10.),(ILE+V(.6,2.2,0),V(1.,.80,.46),11.),(PAS_[0][0]+UP*3,V(1.,.62,.34),10.),(PAS_[1][0]+UP*3.4,V(1.,.62,.34),11.)];FO.tour(OU,RY(SOC+UP*.84),0,0,[(.30,0),(.24,.03),(0,.05)],BR,LUEUR,12)
# des orgues au bord du lac, et au pied des parois
for cu,cv,ru,rv,n in((-30,-11,12,11.5,26),(4,0,21,19,46),(30,-29,14.5,12.5,30),(30,27,14.5,15,34),(-27,25,10.5,10.5,18)):
    for k in range(n):
        t=g.uniform(0,2*PI);q=g.uniform(.80,1.0);u,v=cu+math.cos(t)*ru*q,cv+math.sin(t)*rv*q;p=W_(u,LAVE+1,v)
        if champ([p])[0]<-3.2 or min(np.hypot(*(p-c)[[0,2]])-r for c,r in PAS_+[(ILE,3.7),(BAS,3.6),(E0,4.)])<1.2:continue
        orgue(OL,p[0],p[2],int(g.integers(3,8)),g.uniform(.9,1.8),1.,g.uniform(2.5,7.5))
for k in range(5):t=k*1.3;c=BAS+V(math.cos(t),0,math.sin(t))*2.9;prisme(OU,c-UP*.2,UP,.28,g.uniform(.7,2.2),PO2,PIERRE,6,t,9.,.1)
FO.tour(OUS,RY(BAS+V(-.9,0,.7)),0,0,[(.7,0),(.6,.3),(.85,.5),(.85,.62),(0,.62)],PO,PIERRE,10);LAMPES.append((BAS+UP*2.4,V(1.,.74,.42),8.))
# ------------------------------------------------------------------ le puits de la sortie : des plaques entre les paliers, qui tournent
AIO=tas('aimant_or')
for i in range(5):
    A_=np.linspace(th(i)+2,th(i+1)-9,8);rue(AIM,AIO,[zp(a,0,ZR)*V(1,0,1)+UP*(-(YF[i]+4.7)) for a in A_][::1],1.25)
for P,N in zip(AIM.P+AIO.P,AIM.N+AIO.N):P[:,1]*=-1;N[:,1]*=-1                       # dessinées à l'envers, puis remises en place
for i,y in enumerate(YF):
    for a in np.arange(th(i)-20,th(i)+21,13.3):p=zp(a,y,ZR);t=math.radians(a);e=V(math.cos(t),0,math.sin(t));FO.bloc(OU,p-UP*.02,(V(-e[2],0,e[0]),UP,e),(.68,.06,1.5),hasard(PO,POC,PO2),PIERRE,.04)
    p=zp(th(i),y+2.0,9.2);LAMPES.append((zp(th(i),y+2.4,7.2),V(1.,.72,.42),12.));LAMPES.append((zp(th(i)+40,y+1.2,4.5),V(1.,.52,.26),9.));q_=zp(th(i)+13,y+.055,ZR);i<5 and [FO.anneau(OU,RY(q_),0,0,r_,r_+.10,.02,OR,NU,20) for r_ in(.45,.85)];FO.tour(OU,RY(p),0,0,[(0,0),(.2,.1),(.26,.3),(.2,.5),(0,.6)],BR,LUEUR,8);FO.anneau(OU,RY(p+UP*.28),0,0,.25,.33,.06,OR,NU,10)
for k in range(40):
    a=g.uniform(0,360);y=g.uniform(40,63);r=next((r for r in np.arange(7.,13,.2) if champ([zp(a,y,r)])[0]>.1),None)
    if r is None:continue
    e=V(math.cos(math.radians(a)),0,math.sin(math.radians(a)))
    if r>8.2:prisme(OL,zp(a,y,r+.3)-UP*.6,UP+e*g.uniform(-.2,.1),g.uniform(.3,.7),g.uniform(1.2,3.4),hasard(NOIR,GRIS,ENCRE),MAT,6,k,4.,.1)
# ce que les forgerons y avaient rangé : des étagères, des jarres, des lanternes au bout de leur chaîne
for i,y in enumerate(YF):
    for a,r in((th(i)-17,7.7),(th(i)-9,8.)):q=zp(a,y,r);[jarre_(OUS,q+V(g.uniform(-.35,.35),-.05,g.uniform(-.35,.35)),g.uniform(.18,.32),g.uniform(.45,.9),hasard(BLE,ROS,CR,VER)) for _ in range(2)]
    t=math.radians(th(i)+22);e=V(math.cos(t),0,math.sin(t));prisme(OUS,zp(th(i)+24,y-.2,7.7),UP,.28,1.3,PO2,PIERRE,6,t,9.,.08);FO.tour(OU,RY(zp(th(i)+24,y+1.1,7.7)),0,0,[(.2,0),(.26,.12),(.16,.3),(0,.36)],OR,NU,8)
for k in range(9):a=k*47.;y1=63.5;l=g.uniform(4,16);r=g.uniform(0,3.);p=zp(a,y1,r);chaine_(CHN,p,p-UP*l,.10,FER,0);FO.tour(OU,RY(p-UP*(l+.62)),0,0,[(0,0),(.24,.12),(.3,.35),(.2,.6),(0,.66)],BR,LUEUR,9);LAMPES.append((p-UP*(l+.3),V(1.,.70,.38),9.))
# la porte de l'Écho : deux battants ronds, l'un à l'endroit, l'autre à l'envers
c=FIN+V(0,2.3,3.9);R=FO.rep(c,X1,UP,-Z1);FO.tour(OUS,R,0,0,[(2.5,-.3),(2.5,.1),(2.2,.2),(0,.2)],PO2,PIERRE,24);FO.anneau(OU,R,0,0,1.75,1.95,.30,OR,NU,24);FO.anneau(OU,R,0,0,2.4,2.9,.36,POC,PIERRE,18)
for sg in(-1,1):
    FO.tour(OU,FO.rep(c+UP*.62*sg-Z1*.22,X1*sg,UP*sg,-Z1),0,0,[(.34,0),(.30,.08),(0,.10)],OR,NU,12);FO.bloc(OU,c+UP*(.62+.72)*sg-Z1*.25,(X1,UP,Z1),(.10,.34,.06),OR,NU,.02);[FO.bloc(OU,c+UP*(.62+.35)*sg+X1*q*.5-Z1*.25,(FO.unit(X1*q+UP*sg*.5),FO.unit(UP*sg-X1*q*.5),Z1),(.30,.07,.06),OR,NU,.02) for q in(-1,1)]
FO.bloc(OU,c-Z1*.24,(X1,UP,Z1),(2.1,.035,.05),OR,NU,.01);LAMPES.append((FIN+V(0,3.4,.5),V(1.,.80,.48),8.))
for q in(-1,1):prisme(OUS,FIN+V(q*3.1,-.1,2.9),UP,.42,3.2,PO,PIERRE,8,.39,9.,.12);FO.tour(OU,RY(FIN+V(q*3.1,3.1,2.9)),0,0,[(.5,0),(.55,.15),(.3,.4),(0,.5)],OR,NU,10)
# la trappe qui descend vers le Relais
FO.anneau(OUS,RY(TROU-UP*.05),0,0,1.15,1.75,.35,POC,PIERRE,16);FO.disque(OU,RY(TROU+UP*.04),0,0,1.2,'#100c12',MAT,16);FO.anneau(OU,RY(TROU+UP*.28),0,0,1.12,1.26,.08,OR,NU,16);LAMPES.append((TROU+UP*2.3,V(1.,.70,.40),7.));caisse(PIS,TROU+V(1.3,0,-1.6),(.4,.35,.35),.4,CR)
# =================================================================== LE QUARTIER, À L'ENVERS : ici, h monte vers la braise
LAMPES_E=[len(LAMPES),0];NORMAUX=(OU,OUS,PI_,PIS,ME);OU,OUS,PI_,PIS,ME=eOU,eOUS,eOU,eOUS,eME
def lampion(p,h=2.6,r=9.,col='#3a3440'):
    """un réverbère : un pied de fer, une lanterne ronde"""
    p=V(*p);FO.tour(OUS,RY(p),0,0,[(.26,0),(.26,.10),(.10,.22),(.07,.5),(.07,h-.3),(.14,h-.22),(0,h-.2)],col,NU,8);FO.tour(OU,RY(p+UP*(h-.2)),0,0,[(0,0),(.20,.10),(.27,.3),(.20,.5),(0,.6)],BR,LUEUR,9);FO.anneau(OU,RY(p+UP*(h+.08)),0,0,.26,.34,.06,OR,NU,10);LAMPES.append((p+UP*(h+.1),V(1.,.74,.42),r))
def ballon(p,l,r=.30):
    """une lanterne pendue pour de vrai : vue d'ici, elle flotte au bout de sa chaîne, vers la braise"""
    p=V(*p);b=p+UP*l+V(g.normal()*.12,0,g.normal()*.12);FO.tube(OU,[p,(p+b)/2+V(.05,0,.03),b],.022,FER,NU,4,False);FO.tour(OU,RY(b),0,0,[(0,0),(r*.7,r*.3),(r,r),(r*.7,r*1.7),(0,r*2)],BR,LUEUR,9);FO.anneau(OU,RY(b+UP*r*.95),0,0,r*.97,r*1.15,r*.2,OR,NU,10);LAMPES.append((b+UP*r,V(1.,.70,.38),7.5+r*6))
def table_(p,a=0.,l=1.1,k=3):
    p=V(*p);x=V(math.cos(a),0,math.sin(a));z=V(-x[2],0,x[0]);FO.bloc(OUS,p+UP*.78,(x,UP,z),(l,.06,.55),'#7a5a44',MAT,.03);[FO.bloc(OUS,p+x*q*l*.72+UP*.36,(x,UP,z),(.09,.36,.42),'#6a4c3a',MAT,.03) for q in(-1,1)]
    for i in range(k):jarre_(OU,p+UP*.84+x*(i-(k-1)/2)*l*.62+z*g.uniform(-.2,.2),g.uniform(.09,.17),g.uniform(.18,.42),hasard(BLE,ROS,CR,VER),i%2==0)
def tabouret(p):FO.tour(OUS,RY(V(*p)),0,0,[(.28,0),(.18,.12),(.18,.30),(.33,.40),(.32,.47),(0,.49)],hasard(PO,POC),PIERRE,9)
def enclume(p,a=0.):
    p=V(*p);x=V(math.cos(a),0,math.sin(a));z=V(-x[2],0,x[0]);prisme(OUS,p,UP,.42,.55,'#6a4c3a',MAT,8,0,9.,.05);FO.bloc(OUS,p+UP*.66,(x,UP,z),(.30,.11,.2),FER,NU,.03);FO.bloc(OUS,p+UP*.86,(x,UP,z),(.62,.11,.24),FER,NU,.04);FO.tour(OU,FO.rep(p+UP*.87+x*.6,z,UP,x),0,0,[(.19,0),(.12,.25),(0,.5)],FER,NU,8)
    b=p+UP*1.05+x*.1;FO.tube(OU,[b-z*.45+UP*.12,b+z*.1+UP*.05],.03,'#7a5a44',MAT,5);FO.bloc(OU,b+z*.16+UP*.07,(x,UP,z),(.16,.09,.09),FER,NU,.02)
def forgeron(p,a=0.):
    """un petit foyer de forge, son soufflet, sa hotte"""
    p=V(*p);x=V(math.cos(a),0,math.sin(a));z=V(-x[2],0,x[0]);FO.bloc(OUS,p+UP*.45,(x,UP,z),(1.1,.45,.75),PO,PIERRE,.08);FO.bloc(OU,p+UP*.93,(x,UP,z),(.72,.05,.45),BR,LUEUR,.02);[FO.bloc(OUS,p+x*q*1.0+UP*1.5,(x,UP,z),(.13,.65,.62),PO2,PIERRE,.05) for q in(-1,1)];FO.tour(OU,RY(p+UP*2.1),0,0,[(1.15,0),(1.15,.15),(.5,.9),(.42,1.9),(.55,2.0),(.55,2.15),(.3,2.15)],PO,PIERRE,8);FO.anneau(OU,RY(p+UP*3.1),0,0,.47,.56,.1,OR,NU,10)
    FO.bloc(OU,p+x*1.7+UP*.55,(x,FO.unit(UP+x*.3),z),(.5,.10,.34),'#7a5a44',MAT,.03);FO.bloc(OU,p+x*1.7+UP*.78,(x,FO.unit(UP+x*.1),z),(.42,.14,.28),ROS,MAT,.05);LAMPES.append((p+UP*1.35-z*.5,V(1.,.52,.18),7.))
def rack(p,a=0.,l=1.5):
    p=V(*p);x=V(math.cos(a),0,math.sin(a));z=V(-x[2],0,x[0]);[FO.bloc(OUS,p+x*q*l+UP*1.0,(x,UP,z),(.07,1.0,.09),'#6a4c3a',MAT,.02) for q in(-1,1)];[FO.bloc(OU,p+UP*h,(x,UP,z),(l,.05,.07),'#7a5a44',MAT,.02) for h in(.9,1.85)]
    for i in range(int(l*3.4)):
        q=p+x*(-l+.25+i*.3)+z*.12+UP*1.85;L=g.uniform(.5,.9);FO.tube(OU,[q,q-UP*L],.025,'#7a5a44',MAT,4);[lambda:FO.bloc(OU,q-UP*L,(x,UP,z),(.11,.08,.08),FER,NU,.02),lambda:FO.anneau(OU,FO.rep(q-UP*L,x,UP),0,0,.07,.13,.05,OR,NU,8),lambda:prisme(OU,q-UP*(L-.1),-UP,.07,.3,FER,NU,4,0,9.,.02)][i%3]()
def logis(cu,cv,h,wu,wv,H,portes,toit=True,col=None,fond=True,corniche=True):
    """une maison de forgeron : murs de pierre à panneaux d'enduit, porte en arc, toit de plaques où l'on marche. portes : [(côté, position, demi-largeur)], côté parmi n s e o"""
    col=col or hasard('#a08a72','#97806f','#8f9a94');c=E_(cu,h,cv);S_={'n':(c-Z1*wv,X1,Z1,wu),'s':(c+Z1*wv,X1,-Z1,wu),'e':(c+X1*wu,Z1,-X1,wv),'o':(c-X1*wu,Z1,X1,wv)}
    for k,(o,t,n,l) in S_.items():
        tr_=[(p-w,p+w) for s_,p,w in portes if s_==k];X_=sorted({-l,l,*[x for a,b in tr_ for x in(a,b)]})
        for x0,x1 in zip(X_[:-1],X_[1:]):
            ouvert=any(a<=x0+.01 and b>=x1-.01 for a,b in tr_);y0=2.45 if ouvert else 0.
            FO.bloc(OUS,o+t*(x0+x1)/2+UP*(y0+H)/2,(t,UP,n),((x1-x0)/2+.02,(H-y0)/2,.20),PO,PIERRE,.05)
            if not ouvert:
                m=max(1,int(round((x1-x0)/1.5)))
                for i in range(m):q=o+t*(x0+(x1-x0)*(i+.5)/m)+UP*(H*.52);e=(x1-x0)/m/2*.84;[FO.bloc(OU,q+n*sd*.21,(t,UP,n),(e,H*.36,.04),FO.ton(col,g.uniform(.92,1.06)),MAT,.03) for sd in(-1,1)];FO.bloc(OU,q-n*.26+UP*(H*.28),(FO.unit(t+UP),FO.unit(UP-t),n),(.13,.13,.03),hasard(BLE,ROS,OR),MAT,.0)
            else:
                for q in(x0,x1):FO.bloc(OUS,o+t*q+UP*1.25,(t,UP,n),(.17,1.25,.34),POC,PIERRE,.06)
                FO.bloc(OU,o+t*(x0+x1)/2+UP*2.55,(t,UP,n),((x1-x0)/2+.35,.16,.36),POC,PIERRE,.05);FO.bloc(OU,o+t*(x0+x1)/2+UP*2.55-n*.38,(t,UP,n),((x1-x0)/2*.8,.05,.03),OR,NU,.01)
    for sx in(-1,1):
        for sz in(-1,1):prisme(OUS,c+X1*sx*wu+Z1*sz*wv-UP*.1,UP,.34,H+.1,POC,PIERRE,6,.5,9.,.08)
    if fond:carre_(eAIM,eOU,c+UP*.02,wu-.2,wv-.2)
    if toit:carre_(eAIM,eOU,c+UP*(H+.26),wu+.45,wv+.45)
    if corniche:
        for q in(-1,1):FO.bloc(OU,c+Z1*q*(wv+.30)+UP*(H-.05),(X1,UP,Z1),(wu+.3,.10,.14),OR,NU,.02);FO.bloc(OU,c+X1*q*(wu+.30)+UP*(H-.05),(X1,UP,Z1),(.14,.10,wv+.3),OR,NU,.02)
    return c
def linge(a,b,n):
    """une corde à linge : pendue pour de vrai, elle s'envole vers la braise"""
    a,b=E_(*a),E_(*b);L=np.linalg.norm(b-a);t=(b-a)/L;P=[a+(b-a)*k/10+UP*.5*math.sin(PI*k/10) for k in range(11)];FO.tube(OU,P,.02,CR,MAT,4,False)
    for i in range(n):
        u=(i+.7)/(n+.4);q=a+(b-a)*u+UP*.5*math.sin(PI*u);h=g.uniform(.5,1.);w=g.uniform(.25,.42);FO.bloc(OU,q+UP*h,(t,UP,np.cross(t,UP)),(w,h,.015),hasard(BLE,ROS,CR,VER,'#a08a72'),MAT,.0);FO.bloc(OU,q+UP*(h*2-.12),(t,UP,np.cross(t,UP)),(w,.04,.02),OR,NU,.0)
# ------------------------------------------------------------------ les rues
R_=lambda P:[E_(*p) for p in P]
place_(eAIM,eOU,E_(4,0,0),10.4,3.6);rue(eAIM,eOU,R_([(-24.6,7.4,-11),(-22.8,7.4,-11),(-20.9,7.36,-11),(-18.9,6.,-11)]+RUE1[2:]),1.9);rue(eAIM,eOU,R_(RUE3),1.9);rue(eAIM,eOU,R_(RUE4),1.9);rue(eAIM,eOU,R_(RUE5),1.75);rue(eAIM,eOU,R_(GAL),1.5)
# le perron, au-dessus de l'îlot : quatre colonnes, et la plaque où l'on se colle la première fois
carre_(eAIM,eOU,E_(-23.2,7.42,-11),2.0,2.6)
for q in(-1,1):
    for t in(-1,1):prisme(eOUS,E_(-22.5+q*2.2,-.4,-11+t*2.2),UP,.40,7.5,PO,PIERRE,8,.39,4.,.1);FO.anneau(eOU,RY(E_(-22.5+q*2.2,6.5,-11+t*2.2)),0,0,.38,.52,.14,OR,NU,12)
for q in(-1,1):lampion(E_(-20.6,7.1,-11+q*2.05),1.7,7.)
# la chambre du vestibule : une marche plus loin, de l'autre côté du perron
rue(eAIM,eOU,R_([(-25.2,7.4,-11.),(-27.8,6.6,-10.6),(-30.,5.2,-9.4)]),1.3);carre_(eAIM,eOU,E_(-34.4,3.9,-6.6),3.0,2.6)
for q in(-1,1):
    for t in(-1,1):prisme(eOUS,E_(-34.4+q*2.7,-.4,-6.6+t*2.3),UP,.30,4.3,PO2,PIERRE,6,.39,4.,.08)
q=E_(-35.6,3.92,-7.6);FO.tour(OUS,RY(q),0,0,[(1.0,0),(1.12,.14),(1.06,.34),(.9,.38),(0,.34)],POC,PIERRE,14);FO.tour(OU,RY(q+UP*.34),0,0,[(.88,0),(.86,.12),(.7,.18),(0,.16)],BLE,MAT,14);FO.tour(OU,RY(q+V(-.4,.48,0)),0,0,[(.28,0),(.30,.08),(.2,.16),(0,.17)],CR,MAT,9);table_(E_(-33.2,3.92,-4.7),0.,.8,3);tabouret(E_(-34.9,3.92,-5.));ballon(E_(-32.3,3.9,-8.7),2.2)
for p_,a in((E_(-31,0,-17.5),.4),(E_(-37,0,-14),1.3),(E_(-27,0,-4.5),2.)):table_(p_,a);tabouret(p_+V(math.cos(a+1.6),0,math.sin(a+1.6))*1.1);tabouret(p_-V(math.cos(a+1.6),0,math.sin(a+1.6))*1.1)
for p_,l in((E_(-25,0,-17),4.5),(E_(-36,0,-18),6.),(E_(-38,0,-10),3.5),(E_(-29,0,-13.5),7.5),(E_(-24,0,-4),5.)):ballon(p_,l,.36)
# ------------------------------------------------------------------ la place : le haut fourneau, et la rampe qui s'enroule autour
CF=E_(4,0,0);prof=[(3.6,-.3),(3.6,.9),(3.15,1.3),(3.05,5.),(2.75,5.4),(2.7,9.4),(2.4,9.8),(2.3,13.2),(2.75,13.6),(2.75,14.3),(1.9,14.3),(1.7,13.)]
FO.tour(eOUS,RY(CF),0,0,prof,PO,PIERRE,16);[FO.anneau(eOU,RY(CF+UP*y),0,0,r,r+.16,.28,OR,NU,20) for y,r in((1.15,3.2),(5.1,2.95),(9.5,2.6),(13.45,2.7))]
for k in range(4):
    t=k*PI/2+.55;e=V(math.cos(t),0,math.sin(t));s=V(-e[2],0,e[0]);FO.bloc(eOU,CF+e*3.15+UP*1.95,(s,UP,e),(.62,.62,.12),BR,LUEUR,.03);[FO.bloc(eOUS,CF+e*3.3+s*q*.85+UP*1.9,(s,UP,e),(.24,.95,.34),POC,PIERRE,.06) for q in(-1,1)];FO.bloc(eOUS,CF+e*3.3+UP*2.95,(s,UP,e),(1.15,.26,.36),POC,PIERRE,.06);[FO.bloc(eOU,CF+e*3.34+s*q*.28+UP*1.95,(s,UP,e),(.04,.62,.05),FER,NU,.01) for q in(-1,0,1)];LAMPES.append((CF+e*4.6+UP*1.9,V(1.,.50,.16),8.))
HEL=[CF+V(math.cos(t),0,math.sin(t))*4.45+UP*(.05+13.3*i/40) for i,t in enumerate(np.linspace(.2,.2-2*PI*1.55,41))]+[CF+V(math.cos(t),0,math.sin(t))*r+UP*h for t,r,h in((.2-2*PI*1.55-.26,3.9,13.8),(.2-2*PI*1.55-.55,2.9,14.4))];rue(eAIM,eOU,HEL,.95,1.25)
for i in range(4,40,7):p=HEL[i];e=FO.unit((p-CF)*V(1,0,1));poutre(eOU,p-UP*.3+e*.6,p-UP*1.7-e*1.3,.16,FER,NU);i%2==0 and FO.tour(eOU,RY(p+e*.98+UP*.0),0,0,[(.06,0),(.06,.9),(.13,.95),(0,1.15)],OR,NU,7)
place_(eAIM,eOU,CF+UP*14.5,2.95,1.75,1.2);FO.anneau(eOUS,RY(CF+UP*14.5),0,0,1.55,1.8,.5,OR,NU,20)
FEU['fontaine']=joindre([ruban([V(4+OX+.3*math.sin(i*.8),YM-14.2-i*1.18,OZ+.25*math.cos(i)) for i in range(11)],[.95-.03*i for i in range(11)],4,.5),ruban([V(4+OX+.2+.3*math.sin(i*.8),YM-14.2-i*1.18,OZ+.3*math.cos(i)) for i in range(11)][::-1],[.6]*11,4,.5)])
# ------------------------------------------------------------------ autour de la place : des maisons, et des toits d'où l'on voit tout
M_=dict(fondeur=logis(-7.6,-12.2,0.,3.1,2.9,3.1,[('s',.6,.85)]),sud=logis(3.,13.6,0.,3.4,2.5,2.9,[('n',-.6,.85)]),est=logis(17.6,-.6,0.,2.4,3.3,3.3,[('o',.4,.85)]),nord=logis(4.,-13.6,0.,2.9,2.3,4.4,[('s',0.,.85)]))
for P,l in(([(-5.9,0,-8.),(-6.8,0,-9.4)],1.3),([(2.6,0,9.6),(2.4,0,11.3)],1.3),([(13.4,0,-.4),(15.3,0,-.2)],1.3),([(4,0,-9.6),(4,0,-11.4)],1.3)):rue(eAIM,eOU,R_(P),l)
def marches_h(u,v,a,n,h0,h1,l=.9):
    """des caisses de fer, en escalier, pour atteindre un toit"""
    x=V(math.cos(a),0,math.sin(a));z=V(-x[2],0,x[0])
    for i in range(n):h=h0+(h1-h0)*(i+1)/n;FO.bloc(eAIM,E_(u,h/2,v)+x*i*1.75,(x,UP,z),(.72,h/2,l),hasard(FE,FE2,FE3),PEINT,.05);FO.bloc(eOU,E_(u,h-.05,v)+x*i*1.75,(x,UP,z),(.76,.05,l+.04),OR,NU,.015)
marches_h(-1.9,-11.4,PI,1,0,1.25);marches_h(-3.0,-13.2,PI,1,1.2,2.45);marches_h(8.1,12.6,0,1,0,1.2);marches_h(8.1,14.6,0,1,1.2,2.4)
marches_h(8.3,-12.6,0,1,0,1.25);marches_h(8.3,-14.6,0,1,1.25,2.5);marches_h(7.9,-16.,PI,1,2.5,3.6)
# dedans
c=M_['fondeur'];table_(c+V(-1.6,.04,-1.9),0.,1.0,4);tabouret(c+V(-1.6,.04,-.8));rack(c+V(1.2,.04,-2.5),0.,1.3);FO.tour(OUS,RY(c+V(-1.9,.04,1.5)),0,0,[(.9,0),(1.0,.14),(.95,.34),(.8,.38),(0,.34)],POC,PIERRE,12);FO.tour(OU,RY(c+V(-1.9,.38,1.5)),0,0,[(.78,0),(.76,.12),(.6,.18),(0,.16)],ROS,MAT,12);ballon(c+V(.4,.1,.2),1.7,.24);jarre_(OUS,c+V(2.4,.04,1.9),.34,.85,BLE)
c=M_['sud'];forgeron(c+V(1.6,.04,1.2),PI,);enclume(c+V(-.8,.04,.6),.4);ballon(c+V(-2.3,.1,-1.2),1.5,.22);jarre_(OUS,c+V(-2.6,.04,1.6),.3,.7,ROS)
c=M_['est'];table_(c+V(.9,.04,-1.9),PI/2,.9,3);tabouret(c+V(-.2,.04,-1.9));rack(c+V(1.8,.04,1.5),PI/2,1.2);ballon(c+V(0,.1,.8),1.9,.24)
c=M_['nord'];[jarre_(OUS,c+V(-2.2+.8*k,.04,-1.5),.28,.5+.14*(k%3),hasard(BLE,ROS,CR,VER)) for k in range(6)];table_(c+V(-1.4,.04,.7),0.,.8,3);ballon(c+V(.8,.1,0),2.6,.26)
# la rue vit encore : étals, enclumes, lampions, linge qui s'envole
forgeron(E_(-3.2,0,-6.9),2.5);enclume(E_(-.9,0,-7.7),.6);forgeron(E_(11.6,0,4.6),.6+PI);enclume(E_(9.3,0,5.8),2.1);rack(E_(-5.6,0,3.6),PI/2+.3,1.4);table_(E_(-4.6,0,6.1),.7);tabouret(E_(-5.2,0,5.1));tabouret(E_(-3.7,0,6.9));table_(E_(11.9,0,-4.2),-.6);tabouret(E_(11.,0,-3.2))
for p_ in((-5.6,0,-2.2),(-2.2,0,8.4),(9.4,0,8.6),(12.9,0,1.9),(8.6,0,-9.1),(.6,0,-9.5)):lampion(E_(*p_))
for p_,l in(((-13,0,2),6.),((-11,0,8),8.),((17,0,-9),7.),((16,0,9),5.5),((-3,0,16),6.5),((10,0,17.),8.5),((-14,0,-3),9.),((11,0,-16.5),7.5),((21,0,4),8.),((-1,0,-17),9.)):ballon(E_(*p_),l,g.uniform(.3,.5))
linge((-4.4,3.9,-11.),(1.,4.9,-12.6),5);linge((6.9,3.4,12.),(15.6,3.9,2.6),8);linge((-.4,3.2,12.4),(-5.8,2.6,7.4),4);linge((7.,5.2,-12.6),(15.4,4.2,-3.4),8)
for p_ in((-12.5,0,-.5),(-10.5,0,3.8),(14.5,0,7.6),(-1,0,-11.5),(13.8,0,-8.2)):q=E_(*p_);[jarre_(OUS,q+V(g.uniform(-.7,.7),-.1,g.uniform(-.7,.7)),g.uniform(.2,.38),g.uniform(.5,1.),hasard(BLE,ROS,CR,VER)) for _ in range(3)]
# ------------------------------------------------------------------ les aimants qui battent, puis la galerie de l'est
place_(eAIM,eOU,E_(20.,0,-20.4),2.5);place_(eAIM,eOU,E_(37.4,0,-35.6),3.0);ELEC=[(24.6,0,-22.6),(28.9,0,-25.4),(33.3,0,-23.6),(36.3,0,-27.),(33.,0,-30.6)]
for q in((18.2,0,-21.6),(35.4,0,-37.6),(39.6,0,-37.)):lampion(E_(*q),2.2)
for k in range(9):t=k*.75;ballon(E_(30+13.*math.cos(t),0,-29+11.*math.sin(t)),g.uniform(3,9),g.uniform(.3,.45))
rack(E_(37.6,0,-38.),0.,1.2)
for i,(u,h,v) in enumerate([(41.,.9,-27.),(41.,2.,-18.5),(40.5,1.8,-9.5),(40.3,.6,0.),(40.5,.1,7.5)]):q=-1 if i%2 else 1;FO.tour(OU,RY(E_(u+q*1.9,h+1.6,v)),0,0,[(0,0),(.17,.08),(.22,.25),(.17,.42),(0,.5)],BR,LUEUR,8);FO.anneau(OU,RY(E_(u+q*1.9,h+1.83,v)),0,0,.21,.28,.05,OR,NU,10);LAMPES.append((E_(u+q*1.5,h+1.85,v),V(1.,.74,.44),8.))
Q=trace_(R_(GAL[1:-1]),2.6)
for i,p in enumerate(Q[1:-1]):t=FO.unit(Q[i+2]-Q[i]);s=FO.unit(np.cross(t,UP));FO.tube(OU,[p+s*math.cos(w)*2.15+UP*(1.3+math.sin(w)*2.35) for w in np.linspace(-.3,PI+.3,9)],.17,POC,PIERRE,6);[FO.bloc(OU,p+t*1.3+s*q*2.25+UP*1.35,(t,UP,s),(.95,.95,.08),hasard('#a08a72','#8f9a94','#97806f'),MAT,.05) for q in(-1,1)]
rue(eAIM,eOU,R_([(39.2,1.28,-5.2),(36.,1.25,-5.5)]),1.3);carre_(eAIM,eOU,E_(33.8,1.25,-6.),2.3,2.2);c=E_(33.6,1.25,-6.);enclume(c+V(-.9,.02,-.9),.9);rack(c+V(-.4,.02,-1.9),0.,1.2);table_(c+V(-1.5,.02,1.1),PI/2,.8,3);LAMPES.append((c+V(.4,2.4,.4),V(1.,.74,.44),8.));ballon(c+V(.9,.05,.9),1.6,.22)
# ------------------------------------------------------------------ le pont roulant : deux rails, et le chariot qui va et vient (à part)
RA,RB=E_(22.4,0,19.6),E_(35.2,0,34.6);place_(eAIM,eOU,RA-FO.unit(RB-RA)*1.2,2.6);place_(eAIM,eOU,RB+FO.unit(RB-RA)*3.4,3.);tR=FO.unit(RB-RA);sR=V(-tR[2],0,tR[0])
for q in(-1,1):
    poutre(eOU,RA+sR*q*1.5-UP*.15+tR*1.4,RB+sR*q*1.5-UP*.15+tR*.4,.22,FER,NU);[FO.bloc(eOU,RA+tR*(2.+2.6*k)+sR*q*1.5-UP*.36,(tR,UP,sR),(.16,.24,.3),PO2,PIERRE,.04) for k in range(7)]
# des bras de pierre en travers des rails : on passe de l'autre côté, ou on saute par-dessus
for k,(f_,q) in enumerate(((.29,-1),(.50,1),(.71,-1))):p=RA+(RB-RA)*f_+sR*q*2.55;prisme(eOUS,p-UP*.4,UP,.38,2.6,PO,PIERRE,8,.39,9.,.1);FO.bloc(eOUS,p-sR*q*1.25+UP*.72,(sR,UP,tR),(1.25,.30,.28),POC,PIERRE,.06);FO.bloc(eOU,p-sR*q*2.52+UP*.72,(sR,UP,tR),(.06,.34,.32),OR,NU,.02);FO.anneau(eOU,RY(p+UP*1.7),0,0,.36,.48,.12,OR,NU,10)
place_(eAIM,eOU,E_(38.5,0,17.2),2.3);SAUT=[(38.9,0,21.8),(39.6,0,26.4),(38.6,0,30.8)]
for i,p_ in enumerate(SAUT):carre_(eAIM,eOU,E_(*p_),1.35,1.25)
for q in((20.2,0,16.9),(40.4,0,37.),(36.4,0,39.6),(40.3,0,16.)):lampion(E_(*q),2.2)
for k in range(9):t=k*.75+.3;ballon(E_(30+12.5*math.cos(t),0,27+13.*math.sin(t)),g.uniform(3,9),g.uniform(.3,.45))
# la cabine du pontier, à mi-chemin : un saut de côté
PON=E_(25.4,0,31.8);rue(eAIM,eOU,[E_(28.6,0,29.4)-V(.1,0,0),E_(27.,0,30.6)],1.1);logis(24.6,32.6,0.,2.2,2.,2.8,[('e',-.6,.8)],True);c=E_(24.6,0,32.6);table_(c+V(-.9,.04,.9),0.,.8,2);tabouret(c+V(-.9,.04,0));ballon(c+V(.4,.1,.4),1.5,.2)
# les herses, au bout de la place : deux, l'une derrière l'autre ; leurs montants
def montants(p,d):
    d=FO.unit(V(*d));s=V(-d[2],0,d[0])
    for q in(-1,1):prisme(OUS,p+s*q*2.25-UP*.3,UP,.45,4.1,POC,PIERRE,8,.39,9.,.1);FO.anneau(OU,RY(p+s*q*2.25+UP*3.1),0,0,.42,.56,.14,OR,NU,12)
    FO.bloc(OU,p+UP*4.1,(s,UP,d),(2.7,.34,.42),PO,PIERRE,.08)
HE1,HE2=E_(-9.4,0,14.),E_(-13.4,0,16.8);DH=FO.unit(E_(-15.5,0,18.)-E_(-7.5,0,12.5));[montants(p,DH) for p in(HE1,HE2)]
for k,p in enumerate((HE1,HE2)):FO.tour(OU,FO.rep(p+UP*4.1-DH*.44,V(-DH[2],0,DH[0]),UP,-DH),0,0,[(.3,0),(.26,.08),(0,.1)],BR if k==0 else BR,LUEUR,12)
lampion(E_(-5.2,0,13.6),2.4);lampion(E_(-21.6,0,19.4),2.,7.)
# les maisons du fond, celles où l'on n'entre pas : une fenêtre allumée par-ci par-là, des cheminées, et le basalte qui pousse entre elles
def masure(u,v,a,w,l,H):
    p=E_(u,0,v)
    if champ([(p[0],YM-1.2,p[2])])[0]>-1.0:return False
    x=V(math.cos(a),0,math.sin(a));z=V(-x[2],0,x[0]);FO.bloc(OUS,p+UP*(H/2-.3),(x,UP,z),(w,H/2+.3,l),hasard(PO,PO2,'#5b5160'),PIERRE,.10);FO.bloc(OU,p+UP*(H+.12),(x,UP,z),(w+.3,.14,l+.3),hasard(FE,FE2,PO2),PEINT,.05);FO.bloc(OU,p+UP*(H-.10),(x,UP,z),(w+.14,.07,l+.14),OR,NU,.02)
    for sg in(-1,1):
        for q in(-1,1):
            al=g.random()<.45;c=p+z*sg*(l+.01)+x*q*w*.52+UP*H*.56;FO.bloc(OU,c,(x,UP,z),(w*.24,H*.17,.05),BR if al else '#241f2b',LUEUR if al else MAT,.0);FO.bloc(OU,c-UP*(H*.17+.08),(x,UP,z),(w*.30,.06,.12),POC,PIERRE,.02)
            if al and q>0:LAMPES.append((c+z*sg*.9,V(1.,.58,.26),5.5))
        FO.bloc(OU,p+z*sg*(l+.02)+UP*.95,(x,UP,z),(.42,.95,.06),'#5d4636',MAT,.03);FO.bloc(OU,p+x*sg*(w+.01)+UP*H*.5,(z,UP,x),(l*.72,H*.30,.05),hasard('#a08a72','#8f9a94','#97806f',BLE,ROS),MAT,.03)
    q=p+x*w*.5*(1 if g.random()<.5 else -1)+z*l*.3+UP*H;FO.tour(OU,RY(q),0,0,[(.34,0),(.28,.9),(.40,1.0),(.40,1.2),(.22,1.2)],PO,PIERRE,8);return True
pris_=[((4,0),11.6)]+[((p[0],p[2]),3.3) for P in(RUE1,RUE3,RUE4,RUE5,GAL,[(40,1.2,-5),(34,1.2,-6)]) for p in trace_(P,1.5)]+[((u,v),2.9) for u,h,v in ELEC+SAUT]+[((-22.5,-11),4.5),((-34.4,-6.6),4.6),((-7.6,-12.2),5.),((3,13.6),5.2),((17.6,-.6),5.),((4,-13.6),5.),((20,-20.4),4.2),((37.4,-35.6),4.6),((38.5,17.2),4.),((24.6,32.6),4.4),((34,-6),4.5),((17.7,-8.1),4.6),((15,-6),3.),((9.2,-14.5),3.),((9,13.6),3.)]+[((p[0]-OX,p[2]-OZ),3.6) for p in(RA+(RB-RA)*t for t in np.linspace(-.1,1.2,10))]
n_m=0
for _ in range(900):
    u,v=g.uniform(-41,43),g.uniform(-41,41);w,l=g.uniform(1.2,2.1),g.uniform(1.,1.6)
    if n_m>=40 or (u<-15 and v>13) or any(math.hypot(u-c[0],v-c[1])<r+w*.8 for c,r in pris_):continue
    if masure(u,v,g.uniform(0,PI),w,l,g.uniform(1.8,3.4)):n_m+=1;pris_.append(((u,v),w+1.5))
n_o=0
for _ in range(1500):
    u,v=g.uniform(-43,44),g.uniform(-43,43);p=E_(u,0,v)
    if n_o>=70 or (u<-15 and v>13) or champ([(p[0],YM-1.,p[2])])[0]>-.5 or any(math.hypot(u-c[0],v-c[1])<r+.7 for c,r in pris_):continue
    orgue(eME if n_o%3 else OUS,p[0],p[2],int(g.integers(3,8)),g.uniform(.6,1.3),.2,g.uniform(.8,3.2),-.4);n_o+=1;pris_.append(((u,v),1.3))
print('maisons',n_m,'orgues',n_o)
enclume(E_(22.,0,-24.6),.5);rack(E_(25.,0,-19.6),.4,1.3);table_(E_(33.6,0,-37.),.3);forgeron(E_(22.6,0,23.6)*V(1,1,1)+V(-2.2,0,2.4),2.2);enclume(E_(34.6,0,38.2),1.2);rack(E_(40.8,0,34.6),PI/2,1.3);table_(E_(41.4,0,19.4),1.3,.9);table_(E_(17.3,0,20.3),.8,.9)
# une plaque penchée au-dessus de l'îlot, et le monte-charge qui remonte vers la place
rue(eAIM,eOU,R_([(13.2,0,-5.6),(15.2,0,-6.6)]),1.2)
LAMPES_E[1]=len(LAMPES);OU,OUS,PI_,PIS,ME=NORMAUX
# ------------------------------------------------------------------ ce qui bouge. Ces pièces-là sont dessinées comme le monde les voit : la face qui porte regarde vers le bas, à y = 0
ELE=T_()
for q in range(8):t=q*PI/4+PI/8;e=V(math.cos(t),0,math.sin(t));FO.bloc(ELE,e*.98+UP*.14,(V(-e[2],0,e[0]),UP,e),(.42+.28,.14,.50),[FE,FE2][q%2],PEINT,.03)
FO.tour(ELE,RY(V(0,.06,0)),0,0,[(.95,-.05),(.95,.2),(0,.2)],FE3,NU,12);FO.tour(ELE,FO.rep(V(0,0,0),X1,-Z1,-UP),0,0,[(.55,-.05),(.55,.0),(0,.0)],FE2,NU,12);FO.tour(ELE,RY(V(0,.28,0)),0,0,[(.7,0),(.5,.5),(.3,.7),(.3,1.6)],PO2,PIERRE,8)
ELL=T_();FO.anneau(ELL,FO.rep(V(0,-.005,0),X1,-Z1,-UP),0,0,1.12,1.30,.012,'#ffc44a',VITRE,24);FO.anneau(ELL,FO.rep(V(0,-.005,0),X1,-Z1,-UP),0,0,.58,.70,.012,'#ffc44a',VITRE,18)
for q in range(4):t=q*PI/2;e=V(math.cos(t),0,math.sin(t));FO.bloc(ELL,e*.90-UP*.006,(e,UP,V(-e[2],0,e[0])),(.16,.006,.05),'#ffc44a',VITRE,.0)
CHA=T_()
for i in range(3):
    for k in range(3):FO.bloc(CHA,V((i-1)*1.1,.13,(k-1)*1.0),(X1,UP,Z1),(.53,.13,.48),FO.ton(hasard(FE,FE2,FE3),g.uniform(.9,1.1)),PEINT,.03)
for q in(-1,1):FO.bloc(CHA,V(0,.10,q*1.58),(X1,UP,Z1),(1.72,.17,.07),OR,NU,.015);FO.bloc(CHA,V(q*1.72,.10,0),(X1,UP,Z1),(.07,.17,1.5),OR,NU,.015);[FO.tour(CHA,FO.rep(V(t*1.15,.34,q*1.5),X1,UP),0,0,[(.24,-.08),(.24,.08),(0,.1)],FER,NU,10) for t in(-1,1)]
HER=T_()
for k in range(7):FO.tube(HER,[(0,1.95,-1.8+.6*k),(0,5.5,-1.8+.6*k)],.06,FER,NU,6)
for h in(2.1,3.8,5.3):FO.bloc(HER,V(0,h,0),(X1,UP,Z1),(.07,.09,1.95),OR if h>3 else FE,NU,.02)
LEV=T_();FO.tube(LEV,[(0,0,0),(0,-1.3,0)],.08,FER,NU,7);FO.tour(LEV,FO.rep(V(0,-1.25,0),X1,-Z1,-UP),0,0,[(0,0),(.17,.1),(.2,.25),(.12,.42),(0,.46)],OR,NU,10)
