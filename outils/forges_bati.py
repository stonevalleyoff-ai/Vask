# suite de forges.py : ce qui est bâti. Des orgues de basalte, les machines des Oumé qui tournent encore, et le forage de la Main Noire.
# ------------------------------------------------------------------ les orgues : des colonnes à six pans, partout
OL,OP=tas('orgues_loin'),tas('orgues_pres',True);g=np.random.default_rng(5)
bete=V(-25.,LAVE,-27.)
for k in range(90):
    a=g.uniform(0,2*PI);q=g.uniform(.80,.95);x,z=47*q*math.cos(a),-4+48*q*math.sin(a)
    if math.hypot(x-bete[0],z-bete[2])<18 or (abs(x-20)<14 and abs(z-4)<5) or any(math.hypot(x-c[0]-n[0]*8,z-c[2]-n[2]*8)<8 for c,n,_ in FOURS) or math.hypot(x-CH[0]+2,z-CH[2]-6)<7:continue
    hm=g.uniform(4,15) if z<22 else g.uniform(4,20);orgue(OL,x,z,int(g.integers(5,13)),g.uniform(2.2,4.6),hm*.35,hm)
for x,z,n,R,a,b in((-13,16,9,3.4,3,9),(9,10,7,2.6,2,6),(22,-33,12,4.2,5,13),(12,-30,7,2.8,2,7),(-4,8,5,2.,1.5,4),(-24,14,8,3.,4,10),(34,-38,10,3.6,6,14)):orgue(OL,x,z,n,R,a,b)
# celles du plafond pendent, la pointe en bas
for k in range(34):
    a=g.uniform(0,2*PI);q=math.sqrt(g.uniform(.05,.72));x,z=50*q*math.cos(a),-4+50*q*math.sin(a)
    if math.hypot(x-FOR[0],z-FOR[2])<9 or (z>14 and abs(x)<16):continue
    y=-14+38*(max(0.,1-q**2.4))**(1/2.4)+2.5;h=g.uniform(5,15)*(1.2-.6*q);orgue(OL,x,z,int(g.integers(4,10)),g.uniform(1.8,3.8),h*.35,h,y,-1)
# ------------------------------------------------------------------ les Oumé : pierre noircie, filets d'or
OU,OUS=tas('oume'),tas('oume_sol',True)
for i,(c,n,r) in enumerate(FOURS):four(c,n,r,i,((1,),(-1,),(-1,1),(-1,1))[i])
# la roue à braise : elle trempe dans le lac et monte le feu aux forges. Elle tourne toute seule depuis mille ans
RO=V(20.,-26.5,4.);RR=11.
ROUE=T_()
for sg in(-1,1):
    o=Z1*1.5*sg;R=FO.rep(o,X1*sg,UP);FO.anneau(ROUE,R,0,0,RR-1.5,RR-.3,.5,PO2,PIERRE,36);FO.anneau(ROUE,R,0,0,RR-1.05,RR-.8,.62,OR,NU,36);FO.anneau(ROUE,R,0,0,4.1,4.9,.45,PO2,PIERRE,24);FO.tour(ROUE,R,0,0,[(1.9,0),(1.9,.5),(1.2,.9),(1.2,1.2),(0,1.3)],FER,NU,12)
    for j in range(9):
        a=j*2*PI/9;d=V(math.cos(a),math.sin(a),0);t=V(-d[1],d[0],0);FO.bloc(ROUE,o+d*(RR*.5)+Z1*sg*.2,(d,t,Z1),(RR*.37,.42,.24),PO,PIERRE,.1);FO.bloc(ROUE,o+d*(RR*.5)+Z1*sg*.47,(d,t,Z1),(RR*.33,.09,.05),OR,NU,.02)
for j in range(18):
    a=j*2*PI/18;d=V(math.cos(a),math.sin(a),0);t=V(-d[1],d[0],0);q=d*(RR-.2)
    FO.bloc(ROUE,q-t*.9,(d,t,Z1),(1.05,.13,1.45),PO2,PIERRE,.04);FO.bloc(ROUE,q+d*.95-t*.45,(d,t,Z1),(.12,.5,1.35),FER,NU,.04)
    for sg in(-1,1):FO.bloc(ROUE,q+Z1*1.35*sg-t*.40,(d,t,Z1),(1.,.5,.1),FER,NU,.04)
    FO.bloc(ROUE,q+t*.35,(d,t,Z1),(.86,.74,1.20),BR,LUEUR,.45)
for sg in(-1,1):
    for dx in(-1,1):poutre(OU,RO+V(dx*6.5,-12.,sg*4.2),RO+V(dx*.7,.4,sg*3.1),1.5,PO2,PIERRE,1.7,4.)
    bl(OU,RO+V(0,.2,sg*3.2),(1.8,1.5,.9),PO,PIERRE,ch=.2);FO.tour(OU,FO.rep(RO+V(0,.2,sg*4.1),X1*sg,UP),0,0,[(1.1,0),(1.1,.25),(.7,.4),(0,.45)],OR,NU,12);poutre(OU,RO+V(-4.2,-6.5,sg*3.8),RO+V(4.2,-6.5,sg*3.8),.9,PO2,PIERRE,1.,3.)
# la conduite : un canal de pierre sur des piles, où la braise coule encore jusqu'au grand four
CAN=[V(19,-21.6,-1.2),V(14.8,-22.3,-13),V(8,-23.5,-30),V(1.5,-24.6,-46)]
CAN=trace_(CAN,3.)
for a,b in zip(CAN[:-1],CAN[1:]):
    t=FO.unit(b-a);s=FO.unit(np.cross(UP,t));u=np.cross(t,s);l=np.linalg.norm(b-a)/2+.05;FO.bloc(OU,(a+b)/2-u*.55,(t,u,s),(l,.45,1.7),PO2,PIERRE,.1)
    for sg in(-1,1):FO.bloc(OU,(a+b)/2+s*sg*1.5+u*.25,(t,u,s),(l,.55,.3),PO,PIERRE,.1);FO.bloc(OU,(a+b)/2+s*sg*1.82+u*.1,(t,u,s),(l,.08,.04),OR,NU,.02)
for k in range(1,len(CAN)-1,3):
    p=CAN[k];prisme(OU,(p[0],LAVE-1,p[2]),UP,1.2,p[1]-LAVE-.1,PO2,PIERRE,8,.39,4.,.15);FO.tour(OU,RY(p-UP*2.6),0,0,[(1.25,0),(1.6,.5),(1.6,.9),(2.2,1.6)],PO,PIERRE,8)
# le balcon de la sortie : un dallage en éventail, un garde-corps de bornes et de chaînes, et le grand sceau
sol_rond(OUS,ENT,5.9,PO)
# les marches, entre deux rampes de pierre
for i in range(12):h=.3*(i+1);bl(OUS,(0,h/2-.1,34.9+.33*i),(2.5-.04*(i%2),h/2+.1,.2),[PO,PO2][i%2],PIERRE,ch=.04)
for sg in(-1,1):
    for i in range(4):bl(OUS,(sg*2.95,.75+i*.9-.5,35.2+i*1.),(.42,1.+i*.45,.56),[PO2,PO][i%2],PIERRE,ch=.1);bl(OU,(sg*2.95,1.32+i*1.35,35.2+i*1.),(.2,.05,.3),OR,NU,ch=.02)
BOR=[]
for k in range(13):
    a=-PI/2+(k-6)*.36+.18;p=ENT+V(math.cos(a)*5.9,0,math.sin(a)*5.9)
    if p[0]>3.6 and p[2]>30. or p[2]>36:continue
    BOR.append(p);prisme(OUS,p-UP*.3,UP,.21,1.05,PO2,PIERRE,8,.39,2.,.05);FO.tour(OUS,RY(p+UP*.74),0,0,[(.16,0),(.22,.05),(.22,.12),(.15,.24),(.05,.32),(0,.33)],OR,NU,8)
for a,b in zip(BOR[:-1],BOR[1:]):
    chaine_(OU,a+UP*.62,b+UP*.62,.10,FER,.2)
arc=V(0,HE,40.)
for j in range(11):
    a=PI*(j+.5)/11;d=V(math.cos(a),math.sin(a),0);t=V(-d[1],d[0],0);FO.bloc(OUS,arc+UP*2.3+d*3.55,(d,t,Z1),(.75,.56,.9),[PO,PO2][j%2],PIERRE,.1);FO.bloc(OUS,arc+UP*2.3+d*2.82-Z1*.5,(d,t,Z1),(.06,.5,.12),OR,NU,.02)
for sg in(-1,1):
    for j in range(3):bl(OUS,arc+V(sg*3.32,.35+j*.78,0),(.72+.08*(j%2),.38,.95),[PO2,PO][j%2],PIERRE,ch=.08)
# le sceau d'or sur l'île : « plus bas, on ne creuse pas ». Le foret est passé au travers, et quelque chose l'a soulevé par en dessous
SC=V(FOR[0],ILE[1],FOR[2]);sol_rond(OUS,ILE+V(0,-.02,0),11.2,PO2,16,6)
for j in range(16):
    a=j*2*PI/16+.1;d=V(math.cos(a),0,math.sin(a));t=V(-d[2],0,d[0]);sou=(.25+.55*g.random())*(1. if j not in(2,3,4,9) else 1.5);ax=FO.unit(d*math.cos(sou)+UP*math.sin(sou));n_=np.cross(t,ax)*-1;n_=n_ if n_[1]>0 else -n_;w=3.9*math.tan(PI/16)*.93
    c=SC+d*3.25+ax*.95+UP*.1;FO.bloc(OUS,c,(ax,t,n_),(1.05,w,.17),PO,PIERRE,.06);FO.bloc(OU,c+n_*.18+ax*.55,(ax,t,n_),(.12,w*.92,.03),OR,NU,.01);FO.bloc(OU,c+n_*.18-ax*.35,(ax,t,n_),(.07,w*.85,.03),OR,NU,.01);FO.tour(OU,FO.rep(c+n_*.19+ax*.1,ax,t),0,0,[(.26,0),(.26,.03),(.14,.03),(.14,0)],OR,NU,10)
# les ateliers, au fond : des cheminées, et des rangées de niches où le feu couve. Ça donne l'échelle
g=np.random.default_rng(21)
for y,n,w,h in((-22.,30,1.25,1.5),(-9.,24,1.0,1.3),(4.,18,.85,1.1)):
    for k in range(n):
        a=k*2*PI/n+y*.37
        if g.random()<.22 or (.9<a%(2*PI)<2.25 and y>-15):continue
        niche_(a,y+.8*math.sin(a*3),w,h)
for k in range(15):
    a=-2.9+k*.415+g.normal()*.05;q=g.uniform(36,41);x,z=q*math.cos(a),-4+q*math.sin(a)
    if math.hypot(x-bete[0],z-bete[2])<19 or z>22 or math.hypot(x-OUE[0],z-OUE[2])<15 or any(math.hypot(x-c[0]-n[0]*8,z-c[2]-n[2]*8)<7.5 for c,n,_ in FOURS) or math.hypot(x-CH[0],z-CH[2]-5)<7 or (x>26 and z>-8):continue
    r=g.uniform(1.7,2.7);H=g.uniform(16,38);y=LAVE-1
    prisme(OU,(x,y,z),UP,r*1.35,7.,PO2,PIERRE,8,.39,3.5,.3);prisme(OU,(x,y+6.9,z),UP,r,H,PO,PIERRE,8,.39,3.5,.25,bas=1.12);FO.tour(OU,RY(V(x,y+6.9+H-.2,z)),0,0,[(r*1.05,0),(r*1.35,.7),(r*1.35,1.5),(r*.95,1.5)],PO2,PIERRE,8,ph=.39);FO.disque(OU,RY(V(x,y+6.9+H+.9,z)),0,0,r*.98,BR,LUEUR,8)
    for t in np.arange(.18,.95,.19):FO.anneau(OU,RY(V(x,y+6.9+H*t,z)),0,0,r*1.0,r*1.14,.3,OR if int(t*10)%2 else FER,NU,8)
    for i in range(8):
        t=i*PI/4;d=V(math.cos(t),0,math.sin(t))
        for w in(.28,.66):
            if g.random()<.55:FO.bloc(OU,V(x,y+6.9+H*w,z)+d*r*.985,(np.cross(UP,d),UP,d),(.2,.95,.06),BR,LUEUR,.02)
# ------------------------------------------------------------------ la Main Noire
PI_,PIS=tas('pirate'),tas('pirate_sol',True)
TOP=V(FOR[0],8.,FOR[2])
for j,(a,cas) in enumerate(((.5,0),(2.3,0),(3.95,1),(5.5,0))):
    d=V(math.cos(a),0,math.sin(a));pied=SC+d*8.6
    if cas:treillis(PI_,pied,pied+(TOP-pied)*.42+V(-1.3,-.6,1.),.75,.6,4,.26,BL,ORA);treillis(PI_,TOP+d*.9-UP*1.,TOP+d*2.9-UP*11,.45,.55,4,.24,BL,ORA)
    else:treillis(PI_,pied,TOP+d*.9-UP*1,.75,.42,9,.26,[BL,BL2][j%2],[ORA,CR,ORA,CR][j])
    bl(PIS,pied+UP*.25,(1.2,.35,1.2),FER,NU,(d,UP,np.cross(d,UP)),.08)
    for s1 in(-1,1):
        for s2 in(-1,1):FO.rivet(PI_,RY(pied+V(s1*.85,.6,s2*.85)),0,0,.14)
FO.tour(PI_,RY(TOP-UP*1.4),0,0,[(0,0),(1.9,0),(2.2,.3),(2.2,2.),(1.6,2.5),(1.6,3.3),(.9,3.8),(0,3.8)],BL,PEINT,12,net=True);FO.anneau(PI_,RY(TOP-UP*.6),0,0,2.1,2.5,.45,ORA,PEINT,14)
for a in(.3,1.9,3.4,4.9):d=V(math.cos(a),0,math.sin(a));FO.tube(PI_,[TOP+d*1.3+UP*2,TOP+d*1.9+UP*12,TOP+d*2.1+UP*31],.13,ENCRE,PEINT,5,False)
# la tige du foret : elle descend droit, puis elle est tordue et rejetée hors du trou
tg=[TOP-UP*1.4,TOP-UP*12,SC+V(.1,10,0),SC+V(.9,5.2,.6),SC+V(2.6,2.9,2.),SC+V(4.9,2.6,4.1),SC+V(6.6,1.,5.6)];tg=trace_(tg,1.2);FO.tube(PIS,tg,.42,FER,NU,8)
for i in range(2,len(tg)-1,3):t=FO.unit(tg[i+1]-tg[i]);x=FO.unit(np.cross(t,X1));FO.tour(PI_,FO.rep(tg[i]-t*.25,x,np.cross(t,x)),0,0,[(.44,0),(.58,.06),(.58,.44),(.44,.5)],[ORA,ROU][i%2],PEINT,8)
# la tête de forage, mordue : trois cônes à dents, l'un arraché
tf=SC+V(8.,.9,6.6);dr=FO.unit(V(1.2,-.35,.9));x=FO.unit(np.cross(dr,UP));y=np.cross(dr,x)
FO.tour(PIS,FO.rep(tf-dr*1.6,x,y),0,0,[(.5,0),(1.1,.5),(1.3,1.1),(1.3,1.7),(.9,1.9),(0,2.)],ORA,PEINT,10)
for j in range(2):
    a=j*2.1+.4;c=tf+dr*.5+(x*math.cos(a)+y*math.sin(a))*.62;ax=FO.unit(dr+(x*math.cos(a)+y*math.sin(a))*-.5);xx=FO.unit(np.cross(ax,UP));yy=np.cross(ax,xx);FO.tour(PI_,FO.rep(c,xx,yy),0,0,[(.66,0),(.66,.3),(.42,.72),(.15,1.)],FER,NU,10)
    for q in range(3):
        for w in range(9):b=w*2*PI/9+q*.3;rr=.62-.17*q;p=c+ax*(.25+q*.26)+(xx*math.cos(b)+yy*math.sin(b))*rr;FO.tour(PI_,FO.rep(p,np.cross(ax,xx*math.cos(b)+yy*math.sin(b)),ax),0,0,[(.10,0),(0,.2)],CR,NU,4)
# la passerelle, du chemin à l'île : des tôles et des câbles. Le milieu est tombé
PA,PB=V(26.2,-15.03,-13.3),V(11.,-17.95,-11.6);passerelle(PA,PB,1.35,(4,5),11)
for p in(PA+V(.6,0,0),PB-V(.9,0,0)):
    for q in(-1,1):poutre(PIS,p+Z1*q*1.75-UP*.5,p+Z1*q*1.75+UP*3.1,.26,BL);FO.disque(PI_,RY(p+Z1*q*1.75+UP*3.1),0,0,.2,ORA)
PC,PD=V(-10.6,-17.98,-6.4),V(-17.6,-18.55,-3.)
# le camp laissé en plan : caisses, bidons, lanternes, casques, étendard
g=np.random.default_rng(9)
for c,d,a,col in(((-6.5,-17.95,-15.5),(.8,.55,.6),.4,BL),((-7.9,-17.95,-14.2),(.6,.45,.6),1.2,CR),((-6.7,-16.85,-15.3),(.55,.4,.45),.7,ORA),((5.,-17.95,-20.),(.9,.6,.7),.2,ORA),((3.1,-17.95,-20.6),(.6,.5,.6),.9,BL2),((36.8,-15,-18.6),(.8,.55,.6),.5,BL),((38.4,-15,-17.4),(.6,.5,.55),1.3,ORA),((-4.4,0.02,33.4),(.7,.5,.55),.5,BL),((-4.9,.02,32.),(.5,.38,.5),1.1,CR),((-30,-21,-.9),(.8,.5,.6),.2,BL2)):caisse(PIS,c,d,a,col)
for c,col,cu in(((-8.4,-17.95,-16.4),ORA,None),((6.7,-17.95,-19.1),BL2,None),((7.5,-17.95,-18.),ORA,2.2),((35.2,-15,-19.4),CR,None),((-4.2,.05,34.8),ORA,None),((-3.6,.05,30.),ROU,1.),((9.2,-17.95,-3.2),ROU,.4),((-31.5,-21,.1),ORA,None)):bidon(PIS,c,col,cu)
for c,a,col in(((3.,-17.9,-5.),.3,ORA),((-3.4,-17.9,-6.4),2.,CR),((-9.2,-17.9,-9.7),4.,ORA),((33.,-14.95,-17.3),1.,ORA),((2.6,.1,28.),5.,CR)):casque(PI_,c,a,col)
# l'étendard à la main noire, planté de travers
etendard((-8.6,-18,-18.),6.4,.5);etendard((-5.3,0,30.2),4.0,-.5,1.3,2.2)
# la grue à cage, au bord de l'île, et sa cage ouverte d'un coup de griffe
gp=V(-3.,-18,-20.5);prisme(PIS,gp,UP,.75,1.1,BL,PEINT,8,0,2.);treillis(PI_,gp+UP*1.,gp+UP*9,.4,.4,5,.16,BL,CR);treillis(PI_,gp+UP*8.6,gp+V(-7.5,11.5,-6.),.35,.2,6,.13,ORA,BL);chaine_(PI_,gp+V(-7.5,11.4,-6.),gp+V(-7.5,-1.5,-6.),.16,FER)
cg=gp+V(-7.5,-4.3,-6.)
for j in range(10):
    a=j*2*PI/10;d=V(math.cos(a),0,math.sin(a));
    if j in(1,2):FO.tube(PI_,[cg+d*1.15+UP*2.5,cg+d*1.9+UP*1.5,cg+d*2.3+UP*.7],.07,ROU,PEINT,5)
    else:poutre(PI_,cg+d*1.15,cg+d*1.15+UP*2.6,.11,ROU)
for y in(0,2.6):FO.anneau(PI_,RY(cg+UP*y),0,0,1.0,1.35,.16,BL,PEINT,12)
FO.disque(PI_,RY(cg),0,0,1.2,FER,NU);poutre(PI_,cg+UP*2.7,cg+UP*3.,.3,FER,NU)
# ------------------------------------------------------------------ chaînes géantes, creusets, rail du plafond
CHN=tas('chaines')
for a,b,r,fl in(((-20,20,20),(-33,-4,-28),.55,7.),((26,16,26),(44,-2,-10),.5,6.),((8,23,-4),(41,8,-34),.5,7.),((-10,23,-26),(-36,6,-8),.55,8.),((-14,24,10),(-14,-14,10),.45,0),((38,14,-29),(38,-21,-29),.45,0),((-37,10,-13),(-37,-22,-13),.45,0),((21,20,20),(21,-10,20),.4,0)):chaine_(CHN,a,b,r,FER,fl)
for p in((-14,-19.3,10),(38,-26.4,-29),(-37,-27.2,-13),(21,-15.3,20)):creuset(p)
# des lanternes oubliées, encore allumées
for c,r in((V(2.35,HE+1.5,39.0),9.),(V(-3.4,-15.9,-15.2),9.),(V(35.2,-12.4,-18.8),9.),(V(-3.7,2.0,34.2),9.),(V(3.7,2.0,35.),9.),(V(-34.5,-18.6,-.2),9.),(V(12.3,-15.1,-9.9),7.),(V(38.5,-9.3,8.6),8.),(V(27.,-2.4,24.5),8.),(V(-12.6,-6.2,24.4),8.),(V(7.,-21.8,-60.5),9.),(V(-43.2,-17.1,-48.6),8.)):lanterne(c,r)
# des griffures : quatre sillons d'un coup, le fond encore rouge
for dx,dz,a,L in((4.6,2.2,.35,3.4),(2.6,5.,1.25,3.),(-4.2,2.8,2.5,3.2),(-4.6,-2.6,3.6,2.6)):griffure(SC+V(dx,0,dz),a,L)
griffure((29.5,-15.,-13.),.1,3.)
# des rails, de l'île jusqu'à la porte ronde, et deux wagonnets
RA=trace_([(-5.5,-17.9,-7.5),(-11,-17.95,-6),(-18,-18.55,-3),(-26,-19.95,1),(-33,-20.95,4),(-43,-21.35,8.2)],.9)
for a,b in zip(RA[:-1],RA[1:]):
    t=FO.unit(b-a);s=FO.unit(np.cross(UP,t));m=(a+b)/2
    for q in(-.55,.55):FO.bloc(PI_,m+s*q+UP*.13,(t,UP,s),(np.linalg.norm(b-a)/2+.02,.05,.045),FER,NU,.01)
    FO.bloc(PI_,m+UP*.05,(t,UP,s),(.12,.05,.95),ROU,MAT,.02)
# au-dessus du vide, les rails passent sur un pont de bois : des planches, et de longues pattes qui descendent dans la braise
g=np.random.default_rng(4)
for i,(a,b) in enumerate(zip(RA[:-1],RA[1:])):
    m=(a+b)/2;t=FO.unit(b-a);s=FO.unit(np.cross(UP,t));L=np.linalg.norm(b-a)
    if champ([m-UP*.35])[0]>.0:continue
    # ici les planches ont brûlé : il faut sauter, et c'est par ce trou qu'on voit ses yeux
    for q in(() if -19.2<m[0]<-16.3 else (-.27,.27)):w=1.45+g.uniform(-.15,.12);FO.bloc(PIS,m+t*q*L-UP*.05+s*g.uniform(-.06,.06),(FO.unit(t+s*g.normal()*.03),UP,s),(L*.235,.07,w),[ROU,'#6b4636','#4c3430'][int(g.integers(3))],MAT,.02)
    for q in(-1,1):FO.bloc(PI_,m+s*q*.95-UP*.28,(t,UP,s),(L/2+.03,.16,.11),'#4c3430',MAT,.02)
    if i%5==2:
        for q in(-1,1):poutre(PI_,m+s*q*.95-UP*.3,(*(m+s*q*3.1)[[0]],LAVE-.5,(m+s*q*3.1)[2]),.30,ROU,MAT,None,3.5)
        for h in(3.,7.,11.5):
            k_=h/(m[1]-LAVE);A0,B0=m+s*(.95+2.15*k_)-UP*h,m-s*(.95+2.15*k_)-UP*h;poutre(PI_,A0,B0,.18,ORA if h==3. else ROU,MAT);poutre(PI_,A0,m-s*(.95+2.15*(k_-.16))-UP*(h-2.7),.14,ROU,MAT)
        poutre(PI_,m+s*1.35-UP*.1,m+s*1.42+UP*1.1,.1,ROU,MAT);poutre(PI_,m-s*1.35-UP*.1,m-s*1.42+UP*1.1,.1,ROU,MAT)
k=int(len(RA)*.64);wagon(RA[k]+UP*.14,math.atan2(*(RA[k+1]-RA[k])[[2,0]]));wagon((-35.2,-21.,8.6),1.2,1.25)
# la porte ronde, à l'ouest : elle roule dans la roche quand les trois cloches ont sonné
PW=V(-44.6,-18.5,8.4);cadre_rond(PW,X1);BATTANT=T_();disque_rond(BATTANT,V(0,0,0),X1)
HER=T_()
for q in range(5):poutre(HER,(0,0,(q-2)*.75),(0,4.4,(q-2)*.75),.2,FER,NU)
for y in(.9,2.4,3.9):poutre(HER,(.02,y,-1.9),(.02,y,1.9),.22,ROU,PEINT,.3)
for q in(-1,1):
    for k in range(4):bl(OUS,(-40.6+q*2.25,-20.7+k*1.3,15.2),(.42,.64,.6),[PO,PO2][k%2],PIERRE,ch=.08)
bl(OUS,(-40.6,-15.7,15.2),(2.9,.5,.7),PO2,PIERRE,ch=.12);bl(OU,(-40.6,-15.7,14.45),(1.6,.12,.05),OR,NU,ch=.02)
# ------------------------------------------------------------------ les chemins du haut et du bas
# à l'est, un escalier d'orgues monte devant le four, jusqu'à un quai
MAR=[(37.6,21.6,-6.4),(40.4,19.2,-4.9),(42.2,15.9,-3.4),(43.2,12.2,-1.9),(43.6,8.4,-.4),(43.2,4.6,1.1),(41.6,1.2,2.6)];g=np.random.default_rng(15)
for x,z,y in MAR:prisme(OP,(x,LAVE-1,z),UP,1.45,y-LAVE+1,FO.ton(GRIS,g.uniform(.9,1.1)),MAT,6,g.uniform(0,1),4.5);orgue(OL,x+.4,z,6,2.5,(y-LAVE)*.35,(y-LAVE)*.8,pen=.0)
QA,QB=V(41.,4.,-.9),V(32.6,4.,-2.6);t=FO.unit(QB-QA);s_=FO.unit(np.cross(UP,t));L=np.linalg.norm(QB-QA)
for i in range(6):FO.bloc(OUS,QA+t*L*(i+.5)/6-UP*.35,(t,UP,s_),(L/12-.03,.35,1.25),[PO,PO2][i%2],PIERRE,.08);[FO.bloc(OU,QA+t*L*(i+.5)/6+s_*q*1.28-UP*.3,(t,UP,s_),(L/12-.1,.06,.03),OR,NU,.01) for q in(-1,1)]
prisme(OUS,(QB[0],LAVE-1,QB[2]),UP,1.35,3.95-LAVE+1,PO2,PIERRE,8,.39,4.,.12);FO.tour(OU,RY(QB-UP*2.2),0,0,[(1.4,0),(1.75,.5),(1.75,.9),(2.3,1.5)],PO,PIERRE,8);prisme(OUS,(QA[0]+.2,LAVE-1,QA[2]),UP,1.,3.6-LAVE+1,PO2,PIERRE,8,.39,4.,.12)
# le rail du creuset : il passe d'un quai à l'autre, sous la voûte
RC0,RC1=V(29.6,4.,-3.6),V(6.9,4.,-11.3);t=FO.unit(RC1-RC0);s_=FO.unit(np.cross(UP,t))
for q in(-.5,.5):poutre(CHN,RC0-t*3+s_*q+UP*8.6,RC1+t*1.5+s_*q+UP*8.6,.26,FER,NU,.4)
for i in range(6):p=RC0+(RC1-RC0)*(i/5)+UP*8.6;poutre(CHN,p-s_*.9,p+s_*.9,.22,ROU);chaine_(CHN,p+UP*.2,(p[0],24.,p[2]),.26,FER)
CREU=T_();OU_,OU=OU,CREU;creuset((0,-2.95,0),False);OU=OU_;FO.disque(CREU,RY(V(0,-.06,0)),0,0,1.95,NOIR,MAT,12);[poutre(CREU,(q*.25,2.2,0),(q*.25,8.3,0),.16,FER,NU) for q in(-1,1)]
for q in(-.9,.7):prisme(CREU,(q,-.3,q*.6),UP,.55,.32,GRIS,MAT,5,q,9.,.07)
# le nid de la tour : un plancher de récup, tout en haut, et la cloche haute
NID=V(FOR[0],4.,FOR[2]);g=np.random.default_rng(16)
for i in range(22):
    a=i*2*PI/22;d=V(math.cos(a),0,math.sin(a));FO.bloc(PIS,NID+d*3.45-UP*.07+UP*g.uniform(-.02,.02),(d,UP,np.cross(d,UP)),(1.15+g.uniform(-.1,.12),.07,.46),[ROU,'#6b4636',BL2,'#4c3430'][int(g.integers(4))],MAT if i%4!=2 else PEINT,.02)
    if i%2==0:poutre(PI_,NID+d*4.35-UP*.1,NID+d*4.45+UP*1.05,.09,ROU);poutre(PI_,NID+d*2.2-UP*.3,NID+d*4.4-UP*.25,.16,BL)
for i in range(22):
    a,b=i*2*PI/22,(i+1)*2*PI/22
    if -.1<(a+.2)%(2*PI)<.9:continue
    FO.tube(PI_,[NID+V(math.cos(t_)*4.45,1.0,math.sin(t_)*4.45) for t_ in(a,(a+b)/2,b)],.05,ENCRE,PEINT,4,False)
# le trottoir de la conduite : on y tombe par le trou de la passerelle, et on suit la braise jusqu'aux fours
TRO=[V(17.4,-21.9,-9.),V(17.9,-22.05,-14.),V(14.6,-22.75,-21.),V(11.2,-23.45,-30.),V(8.4,-23.75,-38.),V(8.4,-23.8,-43.)];TRO=trace_(TRO,2.2);g=np.random.default_rng(17)
for i,(a,b) in enumerate(zip(TRO[:-1],TRO[1:])):
    t=FO.unit(b-a);s_=FO.unit(np.cross(UP,t));FO.bloc(OUS,(a+b)/2-UP*.28,(t,FO.unit(np.cross(t,s_)),s_),(np.linalg.norm(b-a)/2-.02,.28,1.25+g.uniform(-.1,.1)),FO.ton([PO,PO2][i%2],g.uniform(.9,1.1)),PIERRE,.07)
    if i%4==1:prisme(OU,((a+b)/2)*V(1,0,1)+UP*(LAVE-1),UP,.8,a[1]-LAVE+.5,PO2,PIERRE,8,.39,4.,.1)
# pour remonter : l'échafaudage des pirates, contre le pilier
for (x,y,z),w in zip(((21.2,-20.4,-16.6),(24.2,-18.7,-18.6),(25.4,-16.9,-21.2)),(1.5,1.4,1.4)):
    for q in(-.9,-.3,.3,.9):FO.bloc(PIS,V(x+q*w*.8,y-.07,z),(X1,UP,Z1),(w*.22,.07,w),[ROU,'#6b4636'][q>0],MAT,.02)
    for q in(-1,1):
        for e in(-1,1):poutre(PI_,(x+q*w*.8,LAVE-.5,z+e*w*.9),(x+q*w*.8,y-.1,z+e*w*.9),.16,ROU,MAT,None,3.5)
        poutre(PI_,(x+q*w*.8,y-.3,z-w*.9),(x+q*w*.8,y-4.,z+w*.9),.11,ORA,PEINT,None,6.)
# la chambre du chauffeur : un lit de pierre, une table mise pour un, des pelles, et la cloche basse
CF=V(9.6,-23.9,-59.3);bl(OUS,CF+V(-3.5,.3,-1.6),(.75,.3,1.3),PO2,PIERRE,ch=.08);bl(OU,CF+V(-3.5,.68,-1.6),(.66,.10,1.2),'#7a4a44',MAT,ch=.05);bl(OU,CF+V(-3.5,.85,-2.5),(.5,.12,.25),CR,MAT,ch=.05);bl(OUS,CF+V(3.3,.42,1.3),(.7,.08,.9),PO,PIERRE,ch=.04);prisme(OUS,CF+V(3.3,-.1,1.3),UP,.25,.5,PO2,PIERRE,6)
for dx,dz,r_ in((3.1,.8,.22),(3.5,1.7,.14)):FO.tour(OU,RY(CF+V(dx,.5,dz)),0,0,[(r_*.5,0),(r_,.1),(r_*1.05,.12),(r_*.8,.1),(0,.05)],CR,PIERRE,10)
for q in range(4):poutre(OU,CF+V(-4.2+q*.35,0,2.6),CF+V(-4.5+q*.35,1.9,3.2),.07,'#6b4636',MAT);bl(OU,CF+V(-4.2+q*.35,.2,2.6),(.16,.22,.03),FER,NU,ch=.02)
for q in range(9):a=q*.72;prisme(OU,CF+V(3.6+.5*math.cos(a),-.05,-2.6+.5*math.sin(a)),UP,.26,.25+.3*(q%3),ENCRE,MAT,5,a,9.,.05)
niche_(-1.3+.0,-21.,.8,.9) if False else None
# le bivouac : une toile, un feu mort, et trois colonnes pour remonter
for a,b in((V(-13.2,-8,24.),V(-11.6,-5.9,23.6)),(V(-13.2,-8,27.6),V(-11.6,-5.9,27.4))):poutre(PI_,a,b,.1,ROU,MAT)
Q=[V(-13.4,-7.95,23.6),V(-13.4,-7.95,28.),V(-11.5,-5.9,27.6),V(-11.5,-5.9,23.4)];[PI_.add(np.array(Q)+V(.5,.5,0)*e,V(-1,1,0)*(1 if e>=0 else -1)*-1,CR,MAT,[(0,1,2),(0,2,3)]) for e in(.02,-.02)]
for q in range(7):a=q*.9;prisme(PIS,CAMP+V(1.2+.5*math.cos(a),-.1,-.6+.5*math.sin(a)),UP,.18,.3,ENCRE,MAT,5,a,9.,.04)
MAR2=[(-9.4,30.1,-5.9),(-7.7,27.5,-3.8),(-5.3,25.8,-1.7)]
for x,z,y in MAR2:prisme(OP,(x,-17.,z),UP,1.1,y+17.,GRIS,MAT,6,.3,4.5)
# trois potences pour trois cloches ; la cloche elle-même se balance, elle est à part
CLO=[gp+V(-4.3,8.3,-3.4),CF+V(0,3.9,-3.3),NID+V(-3.4,3.7,-2.9)];poutre(PI_,CLO[0]+UP*.1,CLO[0]+UP*2.2,.12,FER,NU);poutre(OU,CLO[1]-X1*1.3+UP*.15,CLO[1]+X1*1.3+UP*.15,.24,OR,NU);poutre(PI_,NID+V(-3.4,0,-2.2),NID+V(-3.4,4.,-2.2),.2,BL);poutre(PI_,NID+V(-3.4,3.9,-2.0),NID+V(-3.4,3.9,-3.3),.16,ORA)
for q in(-1,1):prisme(OU,CLO[1]+V(q*1.4,-3.95,0),UP,.2,4.3,PO2,PIERRE,6)
CLOC=cloche_()
# ------------------------------------------------------------------ le petit : éclats, os, outils, fumerolles
ME=tas('menu',False,46.);g=np.random.default_rng(31)
ch1=trace_([(8,-.3,33),(14,-1.5,32.5),(24,-4.5,27),(33,-8,18),(38,-11.5,6),(37,-14,-5),(35,-15,-12)],3.);t1=np.gradient(ch1,axis=0)
for p,t in zip(ch1,t1):
    s=FO.unit(np.cross(t,UP))
    for q in(-1,1):eclats(p+s*q*g.uniform(2.1,2.9),.9,int(g.integers(4,10)),g.uniform(.35,.8))
for c,r,n in(((0,0,32),5.8,16),((-4.4,0,35.),1.4,12),((4.4,0,35.),1.4,14),((34,-15,-14),8.,70),((0,-18,-10),11.5,90),((-33,-21,4),6.6,60),((-22,-19.3,-1),2.,14),((0,HE,46),2.5,30)):eclats(c,r,n,.55)
for c,a,l in(((2.1,-17.88,-4.6),.7,.6),((-3.9,-17.88,-7.1),2.,.5),((-2.9,-17.88,-6.9),1.1,.42),((33.6,-14.9,-16.9),.3,.55),((-33.,-20.9,6.1),1.9,.9),((-31.6,-20.9,6.7),.4,.7),((-34.1,-20.9,6.4),2.7,.8)):os_(c,a,l)
# un îlot au milieu du lac, pour plus tard
prisme(OP,(28.4,LAVE-1,-34.),UP,1.7,3.1,GRIS,MAT,6,.4);orgue(OP,30.6,-35.4,6,1.5,2.,5.)
# des gradins de basalte près du chemin, à portée de main
g=np.random.default_rng(77)
for x,z,y,n,R,a,b in((-6.9,34.5,-1.5,9,1.9,2.,6.),(6.7,37.5,-1.5,9,2.0,3.,8.),(-5.2,37.6,-.5,7,1.4,2.,6.),(28.2,31.,-5.5,9,2.2,1.5,5.),(38.,24.5,-8.5,9,2.4,2.,6.),(43.5,10.5,-12,9,2.6,2.,7.),(42.5,-3.,-15,9,2.4,2.,7.),(41.5,-19.5,-15.4,11,2.7,1.5,6.),(-7.6,-21.,-18.6,8,1.8,.7,3.),(9.,-19.4,-18.6,7,1.6,.6,2.6),(-33.4,12.2,-21.5,7,1.7,1.5,5.),(-32.6,-3.6,-21.5,7,1.5,1.,4.)):orgue(OP,x,z,n,R,a,b,y)
