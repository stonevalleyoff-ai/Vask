# suite de forage.py : ce qu'il y a dans le puits, couche par couche. Repère d'un endroit : loc(angle, rayon, de côté, hauteur).
def ax_(a):d=dir_(a);return d,V(-d[2],0,d[0])
def loc(a,u,v,y):d,s=ax_(a);return V(AX,y,AZ)+d*u+s*v
def mur(a,y,r0=6.):d=dir_(a);return next((r for r in np.arange(r0,21,.2) if champ([(AX+d[0]*r,y,AZ+d[2]*r)])[0]>.05),None)
def hasard(*c):return c[int(g.integers(len(c)))]
g=np.random.default_rng(271);OS='#c9b894';VN='#31456a';EAU=V(.16,.52,.74);JOUR=V(1.,.86,.62)
# ------------------------------------------------------------------ les marches
def planche_(a,y):
    d,s=ax_(a);r=R(y)-2.3;c=loc(a,r,0,y)
    for k in range(3):FO.bloc(PIS,c-UP*(.08+.015*(k%2))+s*(k-1)*.98+d*g.uniform(-.12,.12),(s,UP,d),(.47,.08,1.35),[BL2,CR,ROU,BL,FER,ORA][int(g.integers(6))],PEINT,.03)
    for q in(-1,1):b=c+s*q*.95;poutre(PI_,b-UP*.24-d*1.2,b-UP*.24+d*3.4,.15,ROU);poutre(PI_,b-UP*.3-d*.7,b-UP*2.2+d*2.6,.13,[ORA,BL][q>0])
    if g.random()<.5:bidon(PI_,c+d*1.1+s*g.uniform(-.8,.8),hasard(ORA,BL,ROU))
def dalle_(a,y):
    """ce qui reste d'un escalier oumé : une marche large, son nez d'or, et la console qui la porte"""
    d,s=ax_(a);c=loc(a,R(y)-2.2,0,y);FO.bloc(OUS,c-UP*.20,(s,UP,d),(1.12,.20,1.45),hasard(PO,PO2,POC),PIERRE,.07);FO.bloc(OU,c-UP*.16-d*1.46,(s,UP,d),(1.0,.05,.04),OR,NU,.01)
    for k in range(3):FO.bloc(OUS,c-UP*(.62+.42*k)+d*(.5+.55*k),(s,UP,d),(.8-.12*k,.22,1.2),PO2 if k%2 else PO,PIERRE,.06)
def os_marche(a,y):
    """une côte de géant, qui sort de la paroi et se courbe vers le vide"""
    d,s=ax_(a);r=R(y);Q=trace_([loc(a,r+2.,0,y+.7),loc(a,r-.6,0,y-.25),loc(a,r-2.6,.1,y-.52),loc(a,r-4.3,.2,y-1.3),loc(a,r-5.4,.3,y-3.1),loc(a,r-5.7,.35,y-5.)],.7);t=np.linspace(0,1,len(Q));FO.tube(PIS,Q,.78-.62*t**1.6,OS,MAT,9);FO.bloc(PIS,loc(a,r-2.3,0,y-.16),(s,UP,d),(1.02,.16,1.75),OS,MAT,.12)
    for q in(-1,1):FO.tube(PI_,[loc(a+q*3.2,r+1.5,0,y+1.6),loc(a+q*2.4,r-1.1,0,y+.9),loc(a+q*.9,r-2.2,0,y-.1)],[.3,.22,.1],OS,MAT,6)
for a,y,s_ in M1+M3+M5:
    if s_=='p':planche_(a,y)
    elif s_=='o':dalle_(a,y)
    elif s_=='c':os_marche(a,y)
    elif s_=='v':
        for k in range(5):q=pt(a,y,R(y)-.5);prisme(ME,q+V(g.uniform(-1.6,1.6),-.5,g.uniform(-1.6,1.6)),V(g.normal()*.3,1,g.normal()*.3)-dir_(a)*.2,g.uniform(.12,.3),g.uniform(.6,1.9),VN,PIERRE,5,g.uniform(0,6),9.,.05)
# ------------------------------------------------------------------ la tige de la foreuse, du bas jusqu'en haut : on la suit des yeux
for i,y in enumerate(np.arange(17.2,89.,4.4)):FO.tour(PIS,RY(V(AX,y,AZ)),0,0,[(.50,0),(.50,3.9),(.72,3.95),(.72,4.35),(.50,4.4)],[FER,'#57505c','#6a5f5c'][i%3],NU if i%3 else PEINT,10);FO.anneau(PI_,RY(V(AX,y+4.02,AZ)),0,0,.70,.80,.24,ORA if i%2 else ROU,PEINT,10)
# des tuyaux et des câbles cloués à la paroi : ils montent en vrac, et sautent d'une console à l'autre
def montante(a0,y0,y1,r,col,tors=0.,pas=3.2,k=PEINT):
    Q=[]
    for i,y in enumerate(np.arange(y0,y1,pas)):
        a=a0+tors*(y-y0)+1.6*math.sin(i*1.7+a0);m=mur(a,y)
        if m is None:continue
        Q.append(pt(a,y,m-r-.22))
    if len(Q)<3:return
    FO.tube(PI_,trace_(Q,1.4),r,col,k,7)
    for q in Q[::2]:d=FO.unit(V(q[0]-AX,0,q[2]-AZ));FO.bloc(PI_,q+d*(r+.1),(V(-d[2],0,d[0]),UP,d),(r+.12,.09,.3),FER,NU,.02)
for a0,y0,y1,r,col,t_ in((112,-29,14,.24,ORA,0),(117,-29,37,.13,BL2,.15),(121,-29,60,.07,ENCRE,-.1),(214,-34,2,.17,ROU,.2),(252,18,60,.20,BL,.1),(257,18,88,.07,ENCRE,.05),(20,41,86,.16,ORA,.1),(150,28,58,.28,BL2,-.2),(156,28,58,.10,CR,-.2),(330,-8,12,.15,CR,0)):montante(a0,y0,y1,r,col,t_)
# ------------------------------------------------------------------ couche 1 : le carreau. Des orgues, un éboulis, ce qui est tombé d'en haut
for k in range(44):
    a=g.uniform(0,360);r=g.uniform(11.2,14.2);p=pt(a,0,r)
    if abs((a-88+180)%360-180)<20:continue
    orgue(OL,p[0],p[2],int(g.integers(4,9)),g.uniform(.9,1.7),2.2,g.uniform(4.,8.5)*(.6+.4*(r>12.8)))
for k in range(26):
    a=g.uniform(0,360);y=g.uniform(-27,-13);m=mur(a,y)
    if m is None or any(abs((a-b+180)%360-180)<12 and -3<y-h<4.5 for b,h,_ in M1):continue
    orgue(OL,*pt(a,0,m+.5)[[0,2]],int(g.integers(4,8)),g.uniform(.8,1.4),1.,g.uniform(1.6,3.4),y-1.5,pen=.12)
for a,r,y,L_s in((75,9.5,-35.6,7.),(170,9.8,-35.2,8.),(300,8.8,-35.4,6.)):o=pt(a,y,r);d,s=ax_(a);treillis(PI_,o,o+UP*L_s*.72+d*3.+s*L_s*.4,.7,.5,5,.18,hasard(ORA,BL),ROU)
# le quai d'entrée : des caisses laissées en plan, un lit de camp, des traces vers le haut
caisse(PIS,(-254.4,E0[1],-213.4),(.8,.55,.6),.2,BL);caisse(PIS,(-254.2,E0[1]+1.1,-213.5),(.5,.4,.5),.6,ORA);caisse(PIS,(-247.9,E0[1],-212.8),(.7,.6,.6),.1,CR);bidon(PIS,(-247.6,E0[1],-214.2),ROU);bidon(PIS,(-248.3,E0[1],-214.7),ORA,.6);wagon((-254.6,E0[1],-216.4),1.2,.0);eclats(E0,5.,30,.45);chut((-253.2,E0[1]+2.5,-210.4),(.5,0,-1),.9)
mur_((-253.6,-32.4,-206.2),(-248.4,-32.4,-206.2),4.8,ROU,ouv=[(.9,4.3,0.,3.7)],ep=.16)
for k in range(5):bl(PI_,(-251.9+.5*k,E0[1]+.02,-212.6-.9*k),(.13,.012,.22),'#2a2028',MAT,(V(1,0,.3),UP,V(-.3,0,1)),.0)
# ------------------------------------------------------------------ couche 2 : autour de la Vis. Des racleurs, des rails, la cabine du foreur pendue à la paroi
for a in(20,95,150,235,265,345):
    d,s=ax_(a)
    for q in(-1,1):poutre(PI_,loc(a,7.9,q*.55,-12.5),loc(a,7.9,q*.55,15.5),.20,[BL,ROU][q>0],PEINT)
    for i,y in enumerate(np.arange(-11,15,3.3)):
        m=mur(a,y,7.) or 12.
        poutre(PI_,loc(a,7.9,-.55,y),loc(a,7.9,.55,y+1.6),.12,ORA);poutre(PI_,loc(a,7.9,0,y),loc(a,m+.4,0,y+.5*(-1)**i),.22,FER,NU)
        if i%3==1:FO.bloc(PI_,loc(a,6.5,0,y+.9),(s,UP,d),(.16,.5,1.1),FER,NU,.03);FO.bloc(PI_,loc(a,5.75,0,y+.9),(s,UP,d),(.24,.62,.14),'#8f8a86',NU,.03)
CB=V(AX-9.3,3.,AZ);cabane(CB[0],CB[2],CB[1],2.2,2.,2.4,ORA,e=[(1.2,2.8,0.,2.05)],s=[(.6,2.2,.9,1.7)],n=[(1.4,3.6,1.,1.8)],o=[(1.2,2.8,0.,2.05)]);bl(PIS,(CB[0]+.35,CB[1]-.08,CB[2]),(2.65,.09,2.05),FER,NU);[poutre(PI_,(CB[0]+2.2,CB[1]-.2,CB[2]+q*1.7),(CB[0]-3.4,CB[1]-3.2,CB[2]+q*1.7),.24,BL) for q in(-1,1)]
bl(PIS,(CB[0]-.3,CB[1]+.5,CB[2]-1.55),(1.1,.5,.35),BL2,PEINT);[FO.tube(PI_,[(CB[0]-1.+.45*k,CB[1]+1.,CB[2]-1.45),(CB[0]-1.+.45*k,CB[1]+1.45,CB[2]-1.2)],.04,[ORA,CR,FER,ORA][k],NU,5) for k in range(4)];FO.tour(PIS,RY(V(CB[0]-.3,CB[1],CB[2]-.5)),0,0,[(.3,0),(.1,.05),(.1,.42),(.34,.47),(.34,.57),(0,.57)],ROU,PEINT,9)
bl(PI_,(CB[0]+.2,CB[1]+.10,CB[2]+1.3),(.8,.10,.42),'#7c6a58',MAT);chaine_(CHN,(CB[0]-1.,CB[1]+2.6,CB[2]),pt(180,13.,11.4),.13,FER,.3);chaine_(CHN,(CB[0]+1.6,CB[1]+2.6,CB[2]+1.2),pt(172,13.,10.6),.13,FER,.3)
for c,d_i,a_i,co in((pt(40,S1[1],11.8),(.8,.6,.6),.4,BL2),(pt(58,S1[1],12.2),(.6,.5,.5),.9,ORA),(pt(306,S2[1],12.4),(.8,.55,.6),.3,CR),(pt(292,S2[1],12.6),(.6,.6,.6),.0,BL)):caisse(PIS,c,d_i,a_i,co)
etendard(pt(36,S1[1],9.6),4.6,2.5,1.4,2.3);bidon(PIS,pt(300,S2[1],13.),ROU);bidon(PIS,pt(296.5,S2[1],12.6),ORA)
# ------------------------------------------------------------------ couche 3 : la maison coupée en deux
def piece_(nom,ouvre=()):
    a,y,w=PIE[nom];d,s=ax_(a);L=lambda u,v,h=0.:loc(a,u,v,y+h);f=(s,UP,d);nv=int(w*2/1.5)
    for i,u in enumerate(np.arange(12.5,19.2,1.1)):
        for k in range(nv):
            v=-w+(k+.5)*2*w/nv
            if u<13 and g.random()<.34:continue
            e=-.10*(u<14)*g.random();FO.bloc(OUS,L(u+.02,v,-.11+e*.5),f,(w/nv*.96,.11,.53),FO.ton(hasard(PO,POC,PO2),g.uniform(.92,1.12)),PIERRE,.04)
    # la tranche : on voit l'épaisseur du sol, des murs et du plafond, comme dans une maison de poupée
    for v in(-w-.25,w+.25):
        for h in np.arange(0,4.2,.72):FO.bloc(OUS,L(12.5+g.uniform(-.25,.5),v,h+.34),f,(.48,.34,.9),hasard(PO,POC),PIERRE,.08)
    for k in range(nv+1):v=-w-.1+(k)*(2*w+.2)/nv;FO.bloc(OUS,L(12.4+g.uniform(-.2,.6),v,-.58),f,(w/nv*.95,.34,.8),hasard(PO,PO2),PIERRE,.08);FO.bloc(OU,L(12.6+g.uniform(-.2,.5),v,4.35),f,(w/nv*.95,.32,.8),hasard(PO,PO2),PIERRE,.08)
    # les murs : des pilastres, une frise d'or, un plafond à côtes
    for sg in(-1,1):
        for u in(14.2,16.3,18.4)[:2 if sg in ouvre else 3]:FO.bloc(OU,L(u,sg*(w-.02),1.9),f,(.18,2.1,.28),POC,PIERRE,.06)
        FO.bloc(OU,L(16.,sg*(w-.02),2.9),f,(.07,.07,3.),OR,NU,.02)
        for u in(15.25,17.35)[:1 if sg in ouvre else 2]:FO.bloc(OU,L(u,sg*(w+.10),1.5),f,(.10,1.5,.85),'#a08a72',MAT,.04)
    for u in(13.6,15.6,17.6):FO.tube(OU,[L(u,v,4.25-.55*(abs(v)/w)**2.4) for v in np.linspace(-w,w,9)],.16,POC,PIERRE,6)
    # le mur du fond : des panneaux d'enduit clair, une frise de losanges
    for k in range(nv):
        v=-w+(k+.5)*2*w/nv
        if nom=='table' and(abs(v+.9)<2. or v>2.2) or any(v*sg>w-1.4 for sg in ouvre):continue
        FO.bloc(OU,L(19.0,v,1.75),f,(w/nv*.90,1.55,.10),FO.ton('#a8927a',g.uniform(.9,1.06)),MAT,.05);[FO.bloc(OU,L(18.88,v+(j-1)*.42,3.0),(FO.unit(s+UP),FO.unit(UP-s),d),(.12,.12,.03),['#5d8fa3','#b9673f',OR][(k+j)%3],MAT,.0) for j in range(3)]
    LAMPES.append((L(15.6,0,3.3),V(1.,.74,.44),13.));return L,d,s,f,w
def jarre_(m,p,r,h,col,pan=True):p=V(*p);FO.tour(m,RY(p),0,0,[(r*.55,0),(r*.95,h*.3),(r,h*.5),(r*.72,h*.8),(r*.42,h*.9),(r*.55,h)],col,MAT,10);pan and FO.anneau(m,RY(p+UP*h*.48),0,0,r*.95,r*1.04,h*.07,OR,NU,10)
L,d,s,f,w=piece_('table')                                    # la table est mise
FO.tour(OUS,RY(L(15.3,-.4)),0,0,[(.5,0),(.34,.1),(.26,.5),(.5,.66),(1.35,.70),(1.35,.80),(0,.80)],POC,PIERRE,16);FO.anneau(OU,RY(L(15.3,-.4,.78)),0,0,1.16,1.24,.04,OR,NU,18)
for k in range(5):
    t=k*2*PI/5+.5;q=L(15.3,-.4)+V(math.cos(t),0,math.sin(t))*.92;FO.tour(OU,RY(q+UP*.81),0,0,[(.10,0),(.19,.10),(.17,.10),(.06,.03),(0,.03)],['#5d8fa3','#b9673f',CR,'#5d8fa3','#b9673f'][k],MAT,9);o=L(15.3,-.4)+V(math.cos(t),0,math.sin(t))*1.95
    if k!=2:FO.tour(OUS,RY(o),0,0,[(.30,0),(.20,.12),(.20,.32),(.36,.42),(.34,.50),(0,.52)],PO if k%2 else POC,PIERRE,10)
    else:FO.tour(OU,FO.rep(o+UP*.34,UP,V(math.cos(t),0,math.sin(t))),0,0,[(.30,0),(.20,.12),(.20,.32),(.36,.42),(.34,.50),(0,.52)],POC,PIERRE,10)
jarre_(OU,L(15.3,-.35,.80),.16,.42,'#b9673f');FO.tour(OU,RY(L(15.05,-.1,.80)),0,0,[(.2,0),(.3,.06),(.28,.07),(0,.04)],CR,MAT,10)
for q in(-1,1):FO.bloc(OUS,L(18.6,-.9+q*1.25,1.1),f,(.34,1.1,.5),PO,PIERRE,.1)
for k in range(7):t=PI*(k+.5)/7;FO.bloc(OUS,L(18.55,-.9+math.cos(t)*1.3,2.05+math.sin(t)*1.0),(s*math.cos(t)*1.3+UP*math.sin(t),UP*math.cos(t)-s*math.sin(t),d),(.34,.32,.52),[POC,PO][k%2],PIERRE,.08)
FO.bloc(OUS,L(18.95,-.9,1.5),f,(1.1,1.5,.1),'#1d191f',MAT,.0);FO.bloc(OU,L(18.6,-.9,.1),f,(.8,.10,.34),'#4c4448',MAT,.04);[prisme(OU,L(18.5,-1.3+.3*k,.2),V(.2*(k-1),.4,.3),.07,.7,'#2a2226',MAT,5,0,9.,.02) for k in range(4)];FO.bloc(OU,L(18.35,-.9,3.45),f,(.5,.2,.08),OR,NU,.04)
for h in(.9,1.6,2.3):
    FO.bloc(OUS,L(16.6,-w+.28,h),f,(.26,.05,1.5),'#7a5a44',MAT,.02)
    for k in range(6):jarre_(OU,L(15.35+.5*k+g.uniform(-.07,.07),-w+.28,h+.05),g.uniform(.11,.19),g.uniform(.24,.48),hasard('#5d8fa3','#b9673f',CR,'#7f8f5a','#a08a72'),k%2==0)
# la tenture, devant le passage de la réserve : on la traverse
for k in range(6):FO.bloc(OU,L(18.0+.07*math.sin(k*2.2),2.05+.42*k,1.35),f,(.22,1.35,.02),['#5d8fa3',CR,'#b9673f'][k%3],MAT,.0)
FO.tube(OU,[L(18.,1.7,2.75),L(18.,4.6,2.75)],.05,OR,NU,6);jarre_(OUS,L(18.,-3.6),.42,1.0,'#b9673f');jarre_(OUS,L(17.3,-3.7),.3,.7,'#5d8fa3');eclats(L(13.4,1.5),2.2,10,.25,(PO,PO2))
c_=CA+V(1.2,0,2.6);[jarre_(OUS,CA+V(x_,.0,z_),.22,.56,co) for x_,z_,co in((2.45,1.5,'#b9673f'),(2.55,2.1,'#5d8fa3'),(2.5,2.75,CR),(.1,2.6,'#b9673f'),(-.05,3.2,'#7f8f5a'))];LAMPES.append((c_+UP*1.5,V(1.,.72,.42),5.))
L,d,s,f,w=piece_('lits',(-1,1))                                     # la chambre : trois lits ronds, et un jouet
for k,(u,v) in enumerate(((13.3,-2.7),(17.5,-1.7),(17.5,1.0))):
    q=L(u,v);FO.tour(OUS,RY(q),0,0,[(1.0,0),(1.12,.14),(1.06,.34),(.9,.38),(0,.34)],POC,PIERRE,14);FO.tour(OU,RY(q+UP*.34),0,0,[(.88,0),(.86,.12),(.7,.18),(0,.16)],['#5d8fa3','#b9673f','#7f8f5a'][k],MAT,14);FO.tour(OU,RY(q+d*.45+UP*.48),0,0,[(.28,0),(.30,.08),(.2,.16),(0,.17)],CR,MAT,9);FO.anneau(OU,RY(q+UP*.16),0,0,1.07,1.15,.06,OR,NU,16)
FO.tube(OU,[L(15.6,-1.4,4.0),L(15.6,-1.4,3.1)],.02,OR,NU,4)
for k in range(5):t=k*2*PI/5;q=L(15.6,-1.4,3.1)+V(math.cos(t),0,math.sin(t))*.75;FO.tube(OU,[L(15.6,-1.4,3.1),q],.02,OR,NU,4);FO.tube(OU,[q,q-UP*(.4+.15*(k%2))],.012,ENCRE,MAT,4);FO.tour(OU,RY(q-UP*(.62+.15*(k%2))),0,0,[(0,0),(.13,.1),(0,.24)],['#5d8fa3',OR,'#b9673f',CR,OR][k],MAT,8)
for k,(u,v,h,e) in enumerate(((14.6,1.3,0,.16),(14.95,1.5,0,.14),(14.75,1.4,.3,.13),(15.5,2.2,0,.12))):FO.bloc(OU,L(u,v,h+e),(s*math.cos(k)+d*math.sin(k),UP,d*math.cos(k)-s*math.sin(k)),(e,e,e),['#b9673f','#5d8fa3',OR,CR][k],MAT,.03)
FO.tour(OU,RY(L(14.3,.2)),0,0,[(0,0),(.16,.16),(.18,.22),(.03,.26),(.03,.36),(0,.36)],'#b9673f',MAT,9)
# sur le mur, la taille des enfants, année après année
for k in range(9):FO.bloc(OU,L(17.3,w-.01,.72+.11*k+.02*(k%3)),f,(.02,.012,.16+.10*(k%4==3)),OR if k%4==3 else CR,NU,.0)
jarre_(OUS,L(18.6,-.35),.2,.5,CR);caisse(PIS,L(15.0,3.9),(.45,.35,.4),.3,BL);bidon(PI_,L(14.1,4.1),ROU)
L,d,s,f,w=piece_('atelier',(-1,))                                  # l'atelier : un métier, une toile à moitié faite
for q in(-1,1):FO.bloc(OUS,L(17.2,-.9+q*1.5,1.35),f,(.12,1.35,.16),'#7a5a44',MAT,.04);FO.bloc(OUS,L(17.2,-.9+q*1.5,.1),f,(.16,.10,.6),'#7a5a44',MAT,.03)
for h in(.55,2.6):FO.tube(OU,[L(17.2,-2.6,h),L(17.2,.8,h)],.10,'#8d6b4f',MAT,8)
for k in range(19):FO.tube(OU,[L(17.2,-2.15+.139*k,.6),L(17.2,-2.15+.139*k,2.55)],.012,CR,MAT,3,False)
for k in range(9):
    h=.64+.10*k;FO.bloc(OU,L(17.17,-.9,h+.05),f,(1.28,.05,.02),['#5d8fa3','#5d8fa3',CR,OR,CR,'#b9673f','#b9673f',CR,'#5d8fa3'][k],MAT,.0)
    if k in(2,4):[FO.bloc(OU,L(17.14,-1.95+.35*j,h+.05),(FO.unit(s+UP),FO.unit(UP-s),d),(.05,.05,.02),'#35566a',MAT,.0) for j in range(7)]
FO.bloc(OU,L(17.05,.1,1.62),f,(.34,.05,.04),OR,NU,.02)
for k in range(5):FO.tube(OU,[L(13.2+1.25*k,-w+.5,3.55),L(13.2+1.25*k,w-.5,3.55)],.03,'#7a5a44',MAT,4)
for u,v,h,c_ in((14.45,-2.9,1.5,'#5d8fa3'),(14.45,-1.9,1.2,'#b9673f'),(14.45,2.1,1.6,CR),(15.7,2.9,1.3,'#7f8f5a'),(15.7,1.9,1.7,'#5d8fa3'),(13.2,3.1,1.1,'#b9673f')):FO.bloc(OU,L(u,v,3.5-h/2),f,(.42,h/2,.02),c_,MAT,.0);FO.bloc(OU,L(u,v,3.5-h+.12),f,(.42,.04,.03),OR,NU,.0)
for k in range(7):q=L(18.3+.2*(k%2),1.1+.42*k,.2+.3*(k%3==1));FO.tour(OU,RY(q-UP*.2),0,0,[(0,0),(.16,.07),(.2,.2),(.14,.33),(0,.38)],['#5d8fa3','#b9673f',CR,'#7f8f5a',OR][k%5],MAT,8)
FO.bloc(OUS,L(18.4,2.4,.0),f,(1.6,.02,.6),'#7a5a44',MAT,.0);FO.tour(OUS,RY(L(16.,-.7)),0,0,[(.30,0),(.20,.12),(.20,.32),(.36,.42),(.34,.50),(0,.52)],POC,PIERRE,10)
# les tentures qui cachent l'escalier
def tenture_(a,cols):
    d,s=ax_(a)
    for k in range(6):FO.bloc(OU,loc(a,16.75+.43*k,.06*math.sin(k*2.1),(PIE['lits'][1] if a<200 else PIE['atelier'][1])+1.28),(d,UP,s),(.22,1.22,.02),cols[k%3],MAT,.0)
    y=(PIE['lits'][1] if a<200 else PIE['atelier'][1])+2.52;FO.tube(OU,[loc(a,16.4,0,y),loc(a,19.3,0,y)],.05,OR,NU,6)
tenture_(165.2,('#b9673f',CR,'#7f8f5a'));tenture_(194.8,('#5d8fa3',CR,'#7f8f5a'));tenture_(255.2,('#b9673f','#5d8fa3',CR))
# ------------------------------------------------------------------ l'escalier de la maison : des marches usées, une rampe d'or, des lampions
def marches_(P,l=1.35,pas=.62):
    Q=trace_([tuple(p) for p in P],.12);s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q[:,[0,2]],axis=0),axis=1))];n=int(s_[-1]/pas)
    for k in range(n):
        u=(k+.5)*pas;i=int(np.searchsorted(s_,u));p=Q[min(i,len(Q)-1)];q=Q[min(i+4,len(Q)-1)]-Q[max(i-4,0)];t=FO.unit(V(q[0],0,q[2]));n_=np.cross(t,UP);FO.bloc(OU,V(p[0],p[1]-.03,p[2]),(n_,UP,t),(l,.10,pas*.52),FO.ton([PO,POC,PO2][k%3],g.uniform(.92,1.1)),PIERRE,.03)
        if k%2==0:FO.bloc(OU,V(p[0],p[1]+.085,p[2])+t*-pas*.44,(n_,UP,t),(l*.9,.012,.03),OR,NU,.0)
for P_ in(ESC[1:-1],ESC2[1:-1]):marches_(P_)
for a,y in [(34+24*i,20.3+6.5*(8+24*i)/134) for i in range(6)]+[(208,28.),(238,31.9)]:
    d,s=ax_(a);c=loc(a,21.55,0,y+1.7);FO.tour(OU,RY(c-UP*.25),0,0,[(0,0),(.17,.08),(.22,.25),(.17,.42),(0,.5)],BR,LUEUR,8);FO.anneau(OU,RY(c-UP*.02),0,0,.21,.28,.05,OR,NU,10);LAMPES.append((c-d*.4,V(1.,.74,.44),7.5));FO.bloc(OU,loc(a+4,21.75,0,y+1.1),(s,UP,d),(.8,.05,.06),OR,NU,.02);FO.bloc(OU,loc(a+10,21.8,0,y+1.5),(s,UP,d),(1.0,.75,.10),'#a8927a',MAT,.05);[FO.bloc(OU,loc(a+10,21.68,(j-1)*.5,y+1.5),(FO.unit(s+UP),FO.unit(UP-s),d),(.16,.16,.03),['#5d8fa3','#b9673f',OR][(j+int(a))%3],MAT,.0) for j in range(3)]
for P_ in(ESC[2:-2],ESC2[2:-2]):
    Q_=trace_([tuple(p) for p in P_],.9)
    for i in range(1,len(Q_)-1):
        p=Q_[i];d=FO.unit(V(p[0]-AX,0,p[2]-AZ));s=V(-d[2],0,d[0]);a=math.degrees(math.atan2(d[2],d[0]))%360;r=np.hypot(p[0]-AX,p[2]-AZ)
        if i%3==0:FO.tube(OU,[p+d*math.cos(w_)*1.5+UP*(1.25+math.sin(w_)*1.62) for w_ in np.linspace(-.1,PI+.1,9)],.13,POC,PIERRE,6)
        if any(abs(a-b)<6 for b,_ in JOUR_):continue
        if i%3==1:FO.bloc(OU,p-d*1.52+UP*1.35,(s,UP,d),(.98,.95,.08),'#a8927a' if i%2 else '#8f9a94',MAT,.05);FO.bloc(OU,p-d*1.42+UP*.28,(s,UP,d),(1.1,.06,.06),OR,NU,.02);[FO.bloc(OU,p-d*1.42+s*(j-1)*.55+UP*(1.35+.35*((j+i)%2)),(FO.unit(s+UP),FO.unit(UP-s),d),(.13,.13,.03),['#5d8fa3','#b9673f',OR][(j+i)%3],MAT,.0) for j in range(3)]
        if i%6==4:jarre_(OU,p+d*1.15+UP*.05,.17,.44,hasard('#5d8fa3','#b9673f',CR,'#7f8f5a'))
for a,y in JOUR_:d,s=ax_(a);[FO.bloc(OU,loc(a,19.0,q*.95,y+1.5),(s,UP,d),(.12,.85,.5),POC,PIERRE,.05) for q in(-1,1)];FO.bloc(OU,loc(a,19.0,0,y+.66),(s,UP,d),(1.1,.10,.6),PO,PIERRE,.04);jarre_(OU,loc(a,19.05,.3,y+.76),.11,.26,hasard('#5d8fa3','#b9673f',CR),False)
# ------------------------------------------------------------------ la galerie des mineurs : des rails, des étais, des lampes, et un éboulement sous lequel on rampe
Q=trace_([tuple(p) for p in GAL[1:-1]],1.);T_g=[FO.unit(V(*(Q[min(i+1,len(Q)-1)]-Q[max(i-1,0)])*V(1,0,1))) for i in range(len(Q))]
for q in(-.42,.42):FO.tube(PI_,[p+np.cross(t,UP)*q+UP*.10 for p,t in zip(Q,T_g)],.055,FER,NU,4,False)
for i,(p,t) in enumerate(zip(Q,T_g)):
    n_=np.cross(t,UP);FO.bloc(PI_,p+UP*.02,(n_,UP,t),(.72,.05,.11),hasard('#5b4636',ROU,'#4b3a30'),MAT,.02)
    if i%6==3:
        for q in(-1,1):poutre(PI_,p+n_*q*1.45-UP*.2,p+n_*q*1.2+UP*2.55,.22,hasard('#6b5140','#5b4636',BL),MAT)
        poutre(PI_,p-n_*1.5+UP*2.55,p+n_*1.5+UP*2.55,.24,hasard('#6b5140',ORA,'#5b4636'),MAT)
    if i%8==5:c=p+n_*(1.1 if i%2 else -1.1)+UP*2.1;FO.tour(PI_,RY(c-UP*.16),0,0,[(.10,0),(.13,.16),(.09,.3)],BR,LUEUR,8);FO.tour(PI_,RY(c+UP*.14),0,0,[(.19,0),(.12,.1),(0,.12)],ORA,PEINT,8);LAMPES.append((c,V(1.,.66,.34),8.5))
    if i%9==7:eclats(p+n_*g.uniform(-1,1)*1.1,.8,6,.3)
    # des parois habillées : des orgues serrées, des planches de soutien, des outils oubliés
    sg=1 if (i//3)%2 else -1
    if i%3==1:
        for k in range(4):o=p+n_*sg*(1.55+.28*(k%2))+t*(k-1.5)*.42-UP*.5;prisme(ME,o,FO.unit(UP+n_*sg*.06),.24,g.uniform(.9,2.6),FO.ton(hasard(NOIR,GRIS,ENCRE),g.uniform(.95,1.2)),MAT,6,k,9.,.06)
    if i%6==0:
        for k in range(3):FO.bloc(PI_,p-n_*sg*1.5+t*(k-1)*.34+UP*1.15,(FO.unit(t+UP*.05*(k-1)),UP,n_),(.15,1.15+.12*(k%2),.05),hasard('#6b5140','#5b4636',ROU,BL),MAT,.02)
    if i%12==9:q=p-n_*sg*1.25;poutre(PI_,q-UP*.1,q+UP*1.25-n_*sg*.25,.06,'#6b5140',MAT);FO.bloc(PI_,q+UP*1.25-n_*sg*.25,(t,UP,n_),(.36,.05,.05),FER,NU,.02)
for q,h in((1.42,2.12),(-1.38,1.9)):FO.tube(PI_,[p+np.cross(t,UP)*q+UP*(h-.16*math.sin(i*.9)**2) for i,(p,t) in enumerate(zip(Q,T_g))],.05 if q>0 else .09,ENCRE if q>0 else ROU,PEINT,5,False)
wagon(Q[int(len(Q)*.45)],math.atan2(T_g[int(len(Q)*.45)][2],T_g[int(len(Q)*.45)][0])) if False else None
iE=int(len(Q)*.62);p,t=Q[iE],T_g[iE];n_=np.cross(t,UP);PE=p
for k,(u,v_,h,r,w_) in enumerate(((-.5,-1.2,1.84,.75,.6),(.1,.2,1.95,.9,.55),(.5,1.25,1.95,.8,.6),(-.2,-.6,2.6,.9,.7),(.3,.9,2.6,.9,.7),(0,-1.5,.75,.5,.9),(.1,1.6,.7,.5,.9))):c=p+t*u+n_*v_+UP*h;FO.bloc(PIS,c,(FO.unit(n_+UP*.12*(-1)**k),FO.unit(UP-n_*.12*(-1)**k),t),(r*.85,.38 if k<5 else .7,w_),hasard(NOIR,GRIS,ENCRE),MAT,.14)
for k in range(2):poutre(PI_,p+t*(.9-1.8*k)-n_*1.5+UP*(.3+1.7*k),p+t*(1.-1.8*k)+n_*1.4+UP*(2.05-.0*k),.2,'#6b5140',MAT)
iW=int(len(Q)*.30);p,t=Q[iW],T_g[iW];n_=np.cross(t,UP);FO.bloc(PIS,p+n_*1.15+UP*.45,(t,UP,n_),(.9,.45,.35),BL2,PEINT,.04);bidon(PI_,p+n_*1.1+t*1.4,ORA);caisse(PIS,p-n_*1.25+t*.6,(.4,.35,.35),math.atan2(t[2],t[0]),CR)
# ------------------------------------------------------------------ le cou du géant : on marche dans ses vertèbres
Q=trace_([tuple(p) for p in COU[1:-1]],1.);T_g=[FO.unit(Q[min(i+1,len(Q)-1)]-Q[max(i-1,0)]) for i in range(len(Q))]
for i in range(2,len(Q)-2,2):
    p,t=Q[i],T_g[i];n_=FO.unit(np.cross(t,UP));e=1+.08*math.sin(i*1.3);FO.tube(OU,[p+n_*math.cos(w_)*1.62*e+UP*(1.15+math.sin(w_)*1.72*e) for w_ in np.linspace(-.5,PI+.5,11)],[.13,.16,.19,.21,.22,.26,.22,.21,.19,.16,.13],FO.ton(OS,1-.05*(i%4)),MAT,6);FO.bloc(OU,p+UP*2.95*e,(n_,FO.unit(UP-t*.4),t),(.16,.34,.3),OS,MAT,.06)
    for q in(-1,1):FO.bloc(OU,p+n_*q*1.35*e+UP*.06,(n_,UP,t),(.34,.16,.34),OS,MAT,.06)
    for q in(-1,1):prisme(ME,p+t*1.+n_*q*1.75+UP*g.uniform(-.2,1.6),-n_*q+UP*g.uniform(-.3,1.)+t*g.normal()*.5,g.uniform(.12,.28),g.uniform(.5,1.1),FO.ton(VN,g.uniform(.9,1.6)),PIERRE,5,i,9.,.05)
    if i%6==2:c=p+n_*(1.3 if i%4 else -1.3)+UP*1.5;prisme(OU,c+n_*(.35 if i%4 else -.35)-UP*.5,UP,.13,1.1,V(.42,.62,.80),VITRE,5,i,9.,.04);prisme(OU,c+n_*(.35 if i%4 else -.35)-UP*.5+t*.2,FO.unit(UP+t*.4),.09,.7,V(.42,.62,.80),VITRE,5,i,9.,.03);LAMPES.append((c,V(.55,.78,1.),7.5))
# ce qui reste du reste : des pans de mur, une colonne, une porte qui ne donne sur rien
for a,y,n in((60,29.5,5),(104,31.5,4),(132,20.,5),(228,21.5,6),(300,26.5,5),(20,30.,4),(160,35.,5),(205,36.5,4)):
    m=mur(a,y)
    if m is None:continue
    for k in range(n*3):dx,dy=(k%3-1)*1.05+.5*((k//3)%2),(k//3)*.66;FO.bloc(OU,loc(a,m+.15+g.uniform(-.25,.2),dx,y+dy),(ax_(a)[1],UP,ax_(a)[0]),(.5,.31,.55),hasard(PO,POC,PO2),PIERRE,.08)
    FO.bloc(OU,loc(a,m-.45,0,y+n*.66),(ax_(a)[1],UP,ax_(a)[0]),(1.5,.07,.1),OR,NU,.02)
a=250;m=mur(a,39.5) or 14.
for q in(-1,1):FO.bloc(OU,loc(a,m-.2,q*1.1,38.4),(ax_(a)[1],UP,ax_(a)[0]),(.25,1.3,.5),POC,PIERRE,.08)
FO.bloc(OU,loc(a,m,0,38.3),(ax_(a)[1],UP,ax_(a)[0]),(.9,1.2,.2),'#5d4636',MAT,.05);FO.bloc(OU,loc(a,m-.2,0,39.9),(ax_(a)[1],UP,ax_(a)[0]),(1.5,.25,.6),PO,PIERRE,.08);FO.tour(OU,FO.rep(loc(a,m-.25,.5,38.3),UP,ax_(a)[1]),0,0,[(.10,-.1),(.1,.1),(0,.1)],OR,NU,8)
# ------------------------------------------------------------------ couche 4 : la nappe. L'eau brille derrière la pierre, et elle trouve toutes les fentes
def rideau_(a,y1,y0,w,r=None,bomb=.5):
    d,s=ax_(a);r=r or (mur(a,y1) or 13.);n=max(3,int((y1-y0)/2.2));nw=max(3,int(w/.8));P=[];U=[];N=[];F=[]
    for i in range(n+1):
        t=i/n;h=y1+(y0-y1)*t;rr=r-.5-bomb*min(1,t*4)-.9*t**2
        for k in range(nw+1):q=k/nw;P.append(loc(a,rr-.3*math.cos((q-.5)*PI),(q-.5)*w*(1+.25*t)*(1-max(0.,(t-.45)/.55)**1.7),h));U.append(((y1-y0)*t,q));N.append(-d)
    for i in range(n):
        for k in range(nw):b=i*(nw+1)+k;F+=[(b,b+1,b+nw+2),(b,b+nw+2,b+nw+1)]
    return np.array(P),np.array(N),np.array(U),np.array(F)
FEU['eau']=joindre([rideau_(*q) for q in((118,57.,38.6,2.4),(160,60.,31.,3.2),(212,58.5,36.,1.6),(250,61.,42.,2.2),(300,59.5,37.,3.),(326,55.,41.,1.4),(12,60.,41.5,1.8),(TO,39.2,17.5,4.2,8.6,.2))])
for k in range(34):
    a=g.uniform(0,360);y=g.uniform(41.5,60.5);m=mur(a,y);h=g.uniform(.7,2.6)
    if m is None or abs((a-90+180)%360-180)<22 and y<58:continue
    d,s=ax_(a);p=pt(a,y,m+.02);t=g.normal()*.35
    for j in range(3):q=p+(UP*math.cos(t)+s*math.sin(t))*(j-1)*h*.62+s*g.uniform(-.1,.1);FO.bloc(OU,q,(s*math.cos(t)-UP*math.sin(t),UP*math.cos(t)+s*math.sin(t),d),((.17 if j==1 else .10)+.05*g.random(),h*.34,.16),EAU*g.uniform(.9,1.2),VITRE,.04)
    if k%3==0:LAMPES.append((pt(a,y,m-1.6),V(.24,.72,1.),11.))
for k in range(60):
    a=g.uniform(0,360);y=g.uniform(40,62);m=mur(a,y)
    if m is None or any(abs((a-b+180)%360-180)<10 and -1<y-h<5 for b,h in((0,39.2),(66,39.5),(98,59.6))):continue
    p=pt(a,y,m+.3);L_g=g.uniform(1.,3.6);r=g.uniform(.25,.6);FO.tube(OL,trace_([p,p-dir_(a)*.5-UP*.2,p-dir_(a)*(.7+.1*L_g)-UP*L_g*.6,p-dir_(a)*(.75+.1*L_g)-UP*L_g],.5),np.linspace(r,.06,len(trace_([p,p-dir_(a)*.5-UP*.2,p-dir_(a)*(.7+.1*L_g)-UP*L_g*.6,p-dir_(a)*(.75+.1*L_g)-UP*L_g],.5))),hasard('#3b6076','#2f4d66','#477086'),MAT,8)
# la pompe des pirates, et le bâti de la noria
c=S4+dir_(66)*1.9;FO.tour(PIS,RY(c-UP*.02),0,0,[(.9,0),(.9,.2),(.62,.3),(.62,1.3),(.74,1.36),(.5,1.7),(0,1.75)],BL2,PEINT,12);FO.anneau(PI_,FO.rep(c+UP*1.0-dir_(66)*.66,ax_(66)[1],UP),0,0,.34,.44,.1,ORA,PEINT,14);[FO.tube(PI_,[c+UP*1.0-dir_(66)*.7,c+UP*(1.0+.38*math.sin(t))-dir_(66)*.7+ax_(66)[1]*.38*math.cos(t)],.035,ORA,PEINT,5) for t in(.3,1.87,3.44,5.)]
FO.tube(PI_,trace_([c+UP*.5,c+UP*.3+ax_(66)[1]*1.5,c+UP*.9+ax_(66)[1]*2.6+dir_(66)*.9,pt(80,42.5,14.)],.7),.17,ROU,PEINT,8);caisse(PIS,S4+ax_(66)[1]*-1.9+dir_(66)*1.5,(.6,.5,.5),.5,CR);chut(S4+UP*2.6+dir_(66)*2.9-ax_(66)[1]*1.,-dir_(66),.7)
NO_=V(AX,39.,AZ+7.1)
for y in(NO_[1],NO_[1]+21.):poutre(PI_,(AX-13.4,y,NO_[2]-.9),(AX+1.2,y,NO_[2]-.9),.42,BL,PEINT);poutre(PI_,(AX-13.4,y-2.6,NO_[2]-.9),(AX-6.,y-.2,NO_[2]-.9),.28,ROU,PEINT);FO.tour(PIS,FO.rep(V(AX,y,NO_[2]),Z1,UP),0,0,[(.34,-1.1),(.34,-.2),(1.2,-.16),(1.35,0),(1.2,.16),(.34,.2),(.34,.9),(0,.95)],FER,NU,14);FO.anneau(PI_,FO.rep(V(AX-.19,y,NO_[2]),-Z1,UP),0,0,1.18,1.42,.12,ORA,PEINT,14)
# ------------------------------------------------------------------ couche 5 : le verre noir, et le géant qui dort dedans
for k in range(120):
    a=g.uniform(0,360);y=g.uniform(62.5,88.5);m=mur(a,y)
    if m is None or any(abs((a-b+180)%360-180)<11 and -.8<y-h<4.6 for b,h,_ in M5) or any(abs((a-b+180)%360-180)<24 and -.5<y-h<5. for b,h in((195,65.4),(336,74.2),(130,83.))):continue
    d,s=ax_(a);e=g.random()**2;prisme(OL,pt(a,y,m+.6),-d+UP*g.uniform(-.5,.9)+s*g.normal()*.5,.16+.55*e,.9+2.6*e+g.random()*.6,FO.ton(VN,g.uniform(.8,1.5)),PIERRE,int(g.integers(4,7)),g.uniform(0,6),5.,.07+.06*e)
Q=[];a0=262
for i in range(13):y=61.5+1.75*i;a=a0+7*math.sin(i*.42);m=mur(a,y) or 12.;Q.append(pt(a,y,m-.35))
for i,q in enumerate(Q):d=FO.unit(V(q[0]-AX,0,q[2]-AZ));s=V(-d[2],0,d[0]);FO.bloc(OU,q,(s,UP,d),(.62,.62,.6),FO.ton(OS,1-.03*(i%3)),MAT,.18);FO.bloc(OU,q-d*.8+UP*.1,(s,FO.unit(UP+d*.4),d),(.14,.5,.5),OS,MAT,.06);[FO.bloc(OU,q+s*sg*.95,(FO.unit(s*sg+UP*.3),UP,d),(.5,.14,.2),OS,MAT,.05) for sg in(-1,1)]
for i,sg,l in((1,-1,1.),(2,1,1.),(8,-1,.8),(9,1,.9),(10,-1,.7),(11,1,.6)):q=Q[i];a=a0;m=R(q[1]);P_=[pt(a+sg*t*52*l,q[1]-.6-3.4*t*t*l+.9*math.sin(t*PI),(mur(a+sg*t*52*l,q[1]-1.) or m)-.1-.55*math.sin(t*PI)) for t in np.linspace(.03,1,9)];FO.tube(OU,P_,np.linspace(.42,.12,9),OS,MAT,7)
# le crâne, au-dessus du palier : on passe entre ses dents pour entrer dans la niche
d,s=ax_(195);o=loc(195,14.2,0,S6[1]+4.5);RC=(o,s*1.2,UP*.74,-d);FO.tour(OU,RC,0,0,[(2.3,-1.6),(2.75,-.4),(2.7,.7),(2.2,1.7),(1.5,2.4),(.9,2.7)],OS,MAT,14)
FO.tour(OU,(loc(195,12.6,0,S6[1]+3.95),s*1.15,UP*.66,FO.unit(-d-UP*.10)),0,0,[(1.9,-.6),(1.75,.6),(1.45,1.9),(1.3,2.9),(1.05,3.6),(.5,3.95),(0,4.)],OS,MAT,12)
for q in(-1,1):
    FO.tour(OU,FO.rep(loc(195,12.05,q*1.95,S6[1]+5.25),s,UP,FO.unit(-d+s*q*.55+UP*.35)),0,0,[(.95,-.5),(.92,.12),(.74,.06),(0,-.35)],'#1d1926',MAT,12);FO.tube(OU,trace_([loc(195,13.2,q*2.9,S6[1]+5.9),loc(195,11.7,q*2.3,S6[1]+6.25),loc(195,10.7,q*1.2,S6[1]+5.85),loc(195,10.,q*.5,S6[1]+5.3)],.6),.34,OS,MAT,7)
    FO.tube(OU,trace_([loc(195,13.6,q*2.2,S6[1]+6.2),loc(195,12.9,q*3.4,S6[1]+7.6),loc(195,11.4,q*4.2,S6[1]+8.3),loc(195,9.8,q*4.3,S6[1]+8.1)],.7),[.55,.50,.44,.38,.32,.26,.2,.14,.10,.07][:len(trace_([loc(195,13.6,q*2.2,S6[1]+6.2),loc(195,12.9,q*3.4,S6[1]+7.6),loc(195,11.4,q*4.2,S6[1]+8.3),loc(195,9.8,q*4.3,S6[1]+8.1)],.7))] if len(trace_([loc(195,13.6,q*2.2,S6[1]+6.2),loc(195,12.9,q*3.4,S6[1]+7.6),loc(195,11.4,q*4.2,S6[1]+8.3),loc(195,9.8,q*4.3,S6[1]+8.1)],.7))<=10 else .3,OS,MAT,8)
    FO.tour(OU,FO.rep(loc(195,8.85,q*.55,S6[1]+4.05),s,UP,FO.unit(-d+UP*.5)),0,0,[(.26,-.1),(.22,.05),(0,-.1)],'#1d1926',MAT,8)
    FO.tube(OU,trace_([loc(195,14.,q*2.9,S6[1]+3.4),loc(195,12.9,q*2.85,S6[1]+.9),loc(195,11.,q*2.3,S6[1]+.15),loc(195,8.6,q*1.3,S6[1]+.1),loc(195,7.9,q*.3,S6[1]+.08)],.6),.30,OS,MAT,7)
    for k in range(7):
        t=k/6;gr=k in(5,);prisme(OU,loc(195,12.6-3.6*t,q*(2.15-1.15*t),S6[1]+3.05),-UP+s*q*.08,.05,(1.75 if gr else .75+.25*(k%2)),OS,MAT,6,k,9.,.02,bas=5.4 if gr else 4.)
        prisme(OU,loc(195,12.0-3.5*t,q*(2.45-1.6*t),S6[1]+.2),UP+s*q*.1,.05,(1.15 if gr else .5),OS,MAT,6,k,9.,.02,bas=4.4 if gr else 3.2)
# la cage du treuil, au bout du sas ; et tout en haut, le plancher du hangar : le jour passe entre les planches
d,s=ax_(130);f=(s,UP,d);CG=loc(130,16.6,0,S8[1]);FO.bloc(PIS,CG-UP*.02,f,(1.5,.08,1.5),FER,NU,.02)
for q in(-1,1):
    for t in(-1,1):FO.bloc(PIS,CG+s*q*1.45+d*t*1.4+UP*1.6,f,(.10,1.6,.10),ORA,PEINT,.02)
    for h in(.6,1.2,1.8):FO.tube(PI_,[CG+s*q*1.45-d*1.4+UP*h,CG+s*q*1.45+d*1.4+UP*h],.04,ROU,PEINT,5)
FO.bloc(PI_,CG+UP*3.2,f,(1.6,.09,1.6),BL2,PEINT,.03);[FO.bloc(PI_,CG+d*1.5+s*(k-2)*.6+UP*1.6,f,(.26,1.55,.05),[BL,CR,BL2,ROU,BL][k],PEINT,.02) for k in range(5)];chaine_(CHN,CG+UP*3.3,CG+UP*5.5,.15,FER,0);caisse(PIS,loc(130,13.2,-1.5,S8[1]),(.5,.4,.45),.3,CR);[FO.bloc(PIS,loc(130,9.2+.92*k,0,S8[1]+.03+.012*(k%2)),f,(1.55+g.uniform(-.1,.12),.06,.43),[BL2,ROU,CR,BL,FER,ORA][k%6],PEINT,.02) for k in range(7)]
for q in(-1,1):FO.bloc(PIS,loc(130,14.85,q*2.1,S8[1]+1.9),f,(.32,2.,.2),[BL,ROU][q>0],PEINT,.03);poutre(PI_,loc(130,12.2,q*2.15,S8[1]-.2),loc(130,12.2,q*1.9,S8[1]+3.9),.24,ORA);poutre(PI_,loc(130,9.8,q*2.3,S8[1]-.2),loc(130,9.8,q*2.,S8[1]+4.),.24,BL)
for u in(9.8,12.2):poutre(PI_,loc(130,u,-2.1,S8[1]+3.8),loc(130,u,2.1,S8[1]+3.8),.26,ROU)
FO.bloc(PIS,loc(130,14.85,0,S8[1]+4.05),f,(2.3,.35,.2),BL2,PEINT,.03);eclats(loc(130,12.,0,S8[1]),2.,12,.3,(VN,'#27344a'));FO.tube(PI_,trace_([loc(130,8.8,1.9,S8[1]+3.4),loc(130,11.,2.,S8[1]+2.9),loc(130,13.4,2.,S8[1]+3.3),loc(130,16.,1.7,S8[1]+3.4)],.8),.07,ENCRE,PEINT,5,False);chut(loc(130,14.6,0,S8[1]+3.3)*0+loc(130,14.58,1.3,S8[1]+2.9)*0+loc(130,11.4,-1.95,S8[1]+2.2),ax_(130)[1],.6);bidon(PIS,loc(130,10.2,2.2,S8[1]),ORA);bidon(PIS,loc(130,9.6,2.5,S8[1]),ROU);etendard(loc(130,10.2,-2.5,S8[1]),4.2,1.4,1.3,2.2)
YT=89.6
for k in range(18):
    x=-12.4+1.46*k;h=math.sqrt(max(0.,13.2**2-x*x))
    if h<2:continue
    for sg in(-1,1):
        if k in(6,11) and sg>0:continue
        FO.bloc(PIS,V(AX+x,YT+.05*(k%3),AZ+sg*h/2),(X1,UP,Z1),(.60,.10,h/2*.99),[BL2,ROU,CR,BL,FER,ROU][k%6],PEINT,.03)
for z in(-7.,-1.4,1.4,7.):poutre(PI_,(AX-12.,YT-.45,AZ+z),(AX+12.,YT-.45,AZ+z),.5,BL,PEINT,.6)
FO.tour(PIS,RY(V(AX,YT-2.6,AZ)),0,0,[(.9,0),(1.5,.3),(1.5,1.3),(1.1,1.7),(1.1,2.3),(0,2.3)],ORA,PEINT,14);[chaine_(CHN,pt(a,YT-.6,5.),pt(a,YT-l,5.),.15,FER,0) for a,l in((40,9.),(160,6.),(285,12.))]
# le ciel du hangar, derrière les planches
FO.tour(PI_,RY(V(AX,YT+1.5,AZ)),0,0,[(13.5,0),(0,.05)],'#ffe2ae',VITRE,20,net=True)
# des lampes de chantier le long des rails de la Vis, et des lampions oumés dans la maison
for a,y,co in((20,-6.,0),(95,-2.,0),(150,-8.,0),(235,-5.,0),(265,3.,0),(345,6.,0),(95,9.,0),(150,11.5,0),(20,12.,0),(235,12.5,0)):
    c=loc(a,7.4,0,y);FO.tour(PI_,RY(c),0,0,[(.10,0),(.15,.14),(.13,.3),(.05,.36)],BR,LUEUR,8);FO.tour(PI_,RY(c+UP*.34),0,0,[(.24,0),(.14,.12),(0,.14)],ORA,PEINT,8);LAMPES.append((c-dir_(a)*.3,V(1.,.66,.34),10.))
for a,y in((70,28.),(110,31.),(145,33.),(225,26.),(310,28.5),(335,32.)):
    m=mur(a,y)
    if m:c=pt(a,y,m-.5);FO.tour(OU,RY(c-UP*.3),0,0,[(.0,0),(.2,.1),(.26,.3),(.2,.5),(0,.6)],BR,LUEUR,8);FO.anneau(OU,RY(c-UP*.02),0,0,.25,.33,.06,OR,NU,10);FO.tube(OU,[c+UP*.3,c+UP*.7+dir_(a)*.7],.05,OR,NU,5);LAMPES.append((c-dir_(a)*.5,V(1.,.74,.44),12.))
for a,y,r,p in((200,86.,5.,20.),(40,85.,6.,20.),(300,80.,7.,18.),(120,76.,7.,17.),(230,71.,7.,16.),(20,69.,7.,16.)):LAMPES.append((pt(a,y,r),JOUR*.8,p))
# la porte à l'envers : le seuil et les marches sont au plafond, l'imposte est par terre ; derrière, les Plafonds
PE=V(-233.4,39.2,-229.);r_=FO.rep(PE+UP*1.95,Z1,UP,-X1);FO.anneau(OUS,r_,0,0,2.02,2.5,.55,POC,PIERRE,22);FO.anneau(OU,r_,0,0,1.93,2.06,.66,OR,NU,22)
for k in range(5):FO.bloc(OUS,PE+V(-.9-.62*k,4.35-.5+.17*k,0),(Z1,UP,X1),(1.7+.06*k,.17*(5-k)*.5+.12,.31),hasard(PO,PO2,POC),PIERRE,.05);FO.bloc(OU,PE+V(-1.2-.62*k,4.35-.5+.17*k-.17*(5-k)*.5-.08,0),(Z1,UP,X1),(1.6+.06*k,.03,.03),OR,NU,.01)
for q in(-1,1):
    c=PE+V(-3.1,4.1,q*1.55);prisme(OU,c,-UP,.17,1.25,PO2,PIERRE,8,.39,9.,.05);FO.tour(OU,FO.rep(c-UP*1.25,X1,Z1,-UP),0,0,[(.10,0),(.24,.10),(.28,.32),(.20,.52),(0,.58)],BR,LUEUR,9);FO.anneau(OU,FO.rep(c-UP*1.3,X1,Z1,-UP),0,0,.26,.34,.07,OR,NU,10);LAMPES.append((c-UP*1.6+V(-.3,0,-q*.3),V(1.,.72,.40),9.))
    jp=PE+V(-4.2,4.25,q*1.35);FO.tour(OU,FO.rep(jp,X1,Z1,-UP),0,0,[(.20,0),(.34,.18),(.36,.45),(.22,.72),(.26,.82),(.20,.82)],hasard('#5d8fa3','#b9673f','#7f8f5a'),PIERRE,11)
    FO.bloc(OU,PE+V(-.34,2.9,q*1.28),(Z1,UP,X1),(.10,.30,.05),OR,NU,.02)
[FO.tour(OU,FO.rep(PE+V(-4.3+.2*k,4.3,.9*(k%2)-.3),X1,Z1,-UP),0,0,[(.03,0),(.05,.3),(.02,.5),(0,.52)],'#6f8f4e',MAT,5) for k in range(5)]
FO.disque(OU,FO.rep(V(-228.5,41.2,-229.),Z1,UP,-X1),0,0,3.4,'#8a2f16',VITRE,18)
eclats(S3+V(3.,0,0),2.2,12,.3,(PO,PO2,POC));LAMPES.append((PE+V(3.4,2.4,0),V(1.,.42,.16),9.))
# ------------------------------------------------------------------ les lanternes des pirates, le long du chemin
for c,r in((V(-253.6,-30.,-212.),9.),(pt(66,-28.6,11.8),9.),(pt(300,S2[1]+2.2,11.2),9.),(pt(66,S4[1]+2.1,14.3),8.),(pt(8,S3[1]+2.2,13.),9.),(pt(52,S1[1]+2.2,12.4),9.),(loc(130,11.6,1.9,S8[1]+2.1),9.),(pt(102,S5[1]+2.1,16.4),8.)):lanterne(c,r)
for i in(3,7,11,14):a,y,_=M1[i];m=mur(a,y+2.6) or 13.;c=pt(a,y+2.5,m-.45);FO.bloc(PI_,c+dir_(a)*.3,(ax_(a)[1],UP,ax_(a)[0]),(.16,.3,.2),BL,PEINT,.03);FO.tour(PI_,RY(c-UP*.16),0,0,[(.11,0),(.14,.16),(.1,.32)],BR,LUEUR,8);LAMPES.append((c-dir_(a)*.3,V(1.,.68,.34),9.))
LAMPES+=[(V(CB[0]-.2,CB[1]+2.,CB[2]),V(1.,.7,.36),6.),(CG+UP*2.6,V(1.,.8,.5),8.),(loc(195,14.6,0,S6[1]+2.2),V(1.,.74,.42),6.)];FO.tour(PI_,RY(V(CB[0]-.2,CB[1]+2.1,CB[2])),0,0,[(.10,0),(.14,.12),(.06,.2)],BR,LUEUR,7)
for c,r,n in((S1,4.,16),(S2,4.,14),(S4,3.,10),(S5,3.,12),(S6,3.,12),(S8,3.,10)):eclats(c,r,n,.34,(NOIR,ENCRE,GRIS) if c[1]<60 else (VN,'#27344a','#10161f'))
# ------------------------------------------------------------------ ce qui bouge : la Vis et son trépan, les barreaux du treuil, le levier, la porte
VIS=T_();PV,Y0,RV=6.,-11.,5.2;TROUS_V=((430,468),(800,838),(1190,1228));nv=12;A_=np.arange(0,1680+.1,15.)
for a,b in zip(A_[:-1],A_[1:]):
    if any(t0_-3<(a+b)/2<t1_+3 for t0_,t1_ in TROUS_V):continue
    P=lambda q,r,e=0.:V(math.cos(math.radians(q))*r,Y0+PV*q/360-e,math.sin(math.radians(q))*r);i=int(a/20);col=[FER,BL2,'#57505c',ROU,FER,BL][i%6];k=NU if col==FER else PEINT;B=(1.,1.6,2.3,3.2,4.2,RV)
    for r0,r1 in zip(B[:-1],B[1:]):
        q=[P(a,r0),P(b,r0),P(b,r1),P(a,r1)];n=FO.unit(np.cross(q[3]-q[0],q[1]-q[0]));n=n if n[1]>0 else -n;face(VIS,q,n,FO.ton(col,1. if r0<3. else 1.08),k);face(VIS,[x-UP*.2 for x in q],-n,FO.ton(col,.8),k)
    e=dir_((a+b)/2);face(VIS,[P(a,RV),P(b,RV),P(b,RV,.2),P(a,RV,.2)],e,ORA,PEINT);face(VIS,[P(a,RV-.01,-.02),P(b,RV-.01,-.02),P(b,RV-.34,-.02),P(a,RV-.34,-.02)],UP,ORA,PEINT)
for t0_,t1_ in TROUS_V:
    for q,sg in((t0_,1),(t1_,-1)):
        o=V(0,Y0+PV*q/360,0)
        for r in(1.7,2.9,4.1):e=dir_(q);t=V(-e[2],0,e[0]);FO.bloc(VIS,o+e*r+t*sg*.25-UP*(.22+.1*(r>3)),(e,FO.unit(UP+t*sg*.8),t),(.5,.05,.5),ROU,PEINT,.02)
FO.tour(VIS,RY(V(0,Y0-1.2,0)),0,0,[(1.1,0),(1.1,29.2),(.8,29.6),(0,29.6)],'#57505c',NU,12);[FO.anneau(VIS,RY(V(0,y,0)),0,0,1.05,1.24,.3,ORA,PEINT,12) for y in np.arange(Y0+1.5,17,3.)]
for q,r in((250,4.4),(330,1.9),(620,4.4),(700,1.9),(1010,4.4),(1100,1.9),(1400,4.4),(1500,1.9)):o=V(0,Y0+PV*q/360,0)+dir_(q)*r;prisme(VIS,o-UP*.25,V(.1*math.sin(q),1,.1*math.cos(q)),g.uniform(.55,.75),g.uniform(.9,1.2),hasard(NOIR,GRIS,'#4a3c3e'),MAT,6,q,9.,.12);prisme(VIS,o-UP*.2+dir_(q+80)*.9,UP,.35,.7,ENCRE,MAT,5,q,9.,.06)
# le trépan : trois cônes à dents, sous la Vis
FO.tour(VIS,RY(V(0,Y0-3.2,0)),0,0,[(2.2,0),(3.,.8),(3.1,1.6),(1.1,2.4)],BL2,PEINT,12)
for k in range(3):
    a=k*120+20;d,s=ax_(a);o=V(0,Y0-3.4,0)+d*1.7;n=FO.unit(-UP*.8-d*.55);RC=FO.rep(o,s,np.cross(n,s),n);FO.tour(VIS,RC,0,0,[(1.5,0),(1.6,.5),(1.15,1.3),(.5,2.),(0,2.1)],FER,NU,12)
    for h,r,m in((.45,1.58,9),(1.15,1.2,7),(1.8,.66,4)):
        for j in range(m):t=j*2*PI/m+h;q=o+(RC[1]*math.cos(t)+RC[2]*math.sin(t))*r+n*h;prisme(VIS,q,FO.unit(RC[1]*math.cos(t)+RC[2]*math.sin(t)+n*.5),.20,.5,'#a89c8c',NU,4,t,9.,.05)
HER=T_()
for k in range(6):FO.tube(HER,[(0,.0,-1.7+.68*k),(0,3.6,-1.7+.68*k)],.06,FER,NU,6)
for h in(.3,1.9,3.5):FO.bloc(HER,V(0,h,0),(X1,UP,Z1),(.07,.09,1.9),ORA if h>1 else ROU,PEINT,.02)
LEV=T_();FO.tube(LEV,[(0,0,0),(0,1.5,0)],.08,FER,NU,7);FO.tour(LEV,RY(V(0,1.4,0)),0,0,[(0,0),(.17,.1),(.2,.25),(.12,.42),(0,.46)],ORA,PEINT,10)
# la sortie, côté camp : un cadre et un portique ; les battants fermés ; puis les battants ouverts et la cage montée
TR0,TR1,TR2=T_(),T_(),T_()
for q in(-1,1):FO.bloc(TR0,V(0,.16,q*1.62),(X1,UP,Z1),(1.8,.20,.18),BL2,PEINT,.03);FO.bloc(TR0,V(q*1.62,.16,0),(X1,UP,Z1),(.18,.20,1.46),[ROU,ORA][q>0],PEINT,.03);poutre(TR0,(-1.55,0,q*1.95),(-.35,4.0,q*.55),.22,ORA);poutre(TR0,(-1.55,0,q*1.95),(-1.55,.5,q*1.5),.18,ROU);FO.tour(TR0,FO.rep(V(-2.5,.5,q*.62),Z1*q,UP),0,0,[(.34,0),(.34,.06),(.12,.08),(0,.1)],ROU,PEINT,12)
poutre(TR0,(-.35,4.0,-.75),(-.35,4.0,.75),.26,BL);poutre(TR0,(-.35,4.0,0),(-2.5,.5,0),.16,ROU);FO.tour(TR0,FO.rep(V(-.1,3.75,-.12),Z1,UP),0,0,[(.32,0),(.26,.06),(.26,.18),(.32,.24),(0,.24)],FER,NU,14);FO.tour(TR0,FO.rep(V(-2.5,.5,-.56),Z1,UP),0,0,[(.22,0),(.22,1.12),(0,1.12)],FER,NU,12);FO.tube(TR0,[(-2.4,.7,0),(-.35,3.95,0)],.035,ENCRE,PEINT,5,False)
FO.bloc(TR0,V(2.15,.09,0),(FO.unit(V(1,-.30,0)),FO.unit(V(.30,1,0)),Z1),(.62,.05,1.2),FER,NU,.02);FO.bloc(TR0,V(-1.9,1.5,1.25),(Z1,UP,X1),(.55,.42,.05),CR,PEINT,.03)
for r_ in((-.17,0,.06,.24),(.17,0,.06,.24),(0,.26,.34,.05),(0,-.26,.34,.05)):FO.plat(TR0,(V(-1.84,1.5,1.25),-Z1,UP,X1),[(r_[0]+a_*r_[2],r_[1]+b_*r_[3]) for a_,b_ in((-1,-1),(1,-1),(1,1),(-1,1))],ENCRE)
for q in(-1,1):
    FO.bloc(TR1,V(0,.37,q*.74),(X1,UP,Z1),(1.58,.05,.71),[BL,ROU][q>0],PEINT,.03)
    for x in(-1.1,0,1.1):FO.bloc(TR1,V(x,.44,q*.74),(X1,UP,Z1),(.08,.04,.66),FER,NU,.01)
    FO.bloc(TR1,V(0,.47,q*.12),(X1,UP,Z1),(.5,.05,.05),ORA,PEINT,.02)
    n_=FO.unit(V(0,1,q*.42));FO.bloc(TR2,V(0,.40,q*1.55)+n_*.72,(X1,n_,np.cross(X1,n_)),(1.58,.72,.05),[BL,ROU][q>0],PEINT,.03)
    for x in(-1.1,0,1.1):FO.bloc(TR2,V(x,.40,q*1.55)+n_*.72-np.cross(X1,n_)*.06*(1 if np.cross(X1,n_)[2]*q>0 else -1),(X1,n_,np.cross(X1,n_)),(.08,.66,.04),FER,NU,.01)
    for x in(-1.15,1.15):FO.bloc(TR2,V(x,1.75,q*1.1),(X1,UP,Z1),(.08,1.4,.08),ORA,PEINT,.02)
    for h in(.9,1.4,1.9):FO.tube(TR2,[(-1.15,h,q*1.1),(1.15,h,q*1.1)],.035,ROU,PEINT,5)
FO.bloc(TR2,V(0,.36,0),(X1,UP,Z1),(1.35,.05,1.3),FER,NU,.02);FO.bloc(TR2,V(0,3.2,0),(X1,UP,Z1),(1.35,.07,1.25),BL2,PEINT,.03);[FO.bloc(TR2,V(-1.2,1.75,(k-1.5)*.55),(X1,UP,Z1),(.05,1.35,.24),[BL,CR,ROU,BL2][k],PEINT,.02) for k in range(4)];FO.tour(TR2,RY(V(.6,2.85,0)),0,0,[(.10,0),(.14,.14),(.08,.3)],BR,LUEUR,8)
