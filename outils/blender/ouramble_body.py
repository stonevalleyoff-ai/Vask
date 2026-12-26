# ======== l'ouramble : grand brouteur des grottes, six pattes, le dos plat couvert de mousse. Avant = -Y, au tiers de sa taille.
c_=Champ((0,-1.85,-.02),(.80,1.55,1.75),.0155)
c_.ell((0,.08,1.00),(.47,.86,.35),.12);c_.ell((0,-.46,1.05),(.44,.44,.36),.14);c_.ell((0,.60,1.00),(.42,.44,.35),.14);c_.ell((0,.10,.80),(.40,.70,.26),.14)
c_.cap((0,-.74,1.05),(0,-1.16,.82),.27,.19,.12);c_.cap((0,-.72,.88),(0,-1.12,.70),.20,.14,.10)
c_.ell((0,-1.30,.74),(.195,.27,.170),.07);c_.cap((0,-1.42,.66),(0,-1.66,.56),.150,.120,.06,((0,0,1),.72));c_.ell((0,-1.70,.545),(.150,.085,.075),.05)
c_.cap((.06,-1.22,.90),(.155,-1.36,.84),.055,.045,.03);c_.ell((.165,-1.385,.765),(.050,.055,.036),.012,op='-');c_.cap((.02,-1.60,.500),(.14,-1.52,.525),.020,.014,.012,op='-');c_.ell((.075,-1.755,.585),(.024,.030,.018),.010,op='-')
A_=[('A',(.30,-.56,.88),(.385,-.52,.50),(.365,-.58,.20)),('M',(.32,.07,.86),(.415,.12,.48),(.390,.05,.20)),('R',(.30,.66,.88),(.385,.60,.50),(.365,.70,.20))]
for n,h,co,po in A_:
    c_.ell(((h[0]+co[0])/2-.02,(h[1]+co[1])/2,.74),(.150,.215 if n!='M' else .165,.25),.09);c_.cap(h,co,.165,.135,.09);c_.cap(co,po,.132,.105,.04);c_.ell((co[0]+.03,co[1]-.02,co[2]+.01),(.115,.115,.09),.05)
    c_.cap(po,(po[0],po[1]-.01,.07),.108,.142,.05);c_.ell((po[0],po[1]-.02,.045),(.165,.175,.058),.03)
    for i in range(3):a=-.75+.75*i;c_.ell((po[0]+.125*sin(a),po[1]-.03-.135*cos(a),.040),(.055,.060,.042),.018)
qe=[(0,.96,1.02),(0,1.16,.88),(0,1.30,.64),(0,1.36,.40)];c_.chaine(qe,[.16,.095,.062,.040],.07)
# plis de peau : cou, aisselles, ventre
for y,z,r in((-.80,.98,.30),(-.92,.92,.27),(-1.04,.86,.24)):
    for i in range(12):a=pi*(i-.5)/11-.3;c_.cap((r*sin(a)*.98,y,z-r*cos(a)),(r*sin(a+.29)*.98,y,z-r*cos(a+.29)),.014,.014,.022,op='-')
c_.bruit(.0085,.085,4);c_.bruit(.0035,.034,6)
ARD,PRU,VEN,MOU_=(.095,.105,.150),(.150,.095,.165),(.36,.32,.30),(.075,.205,.110)
def robe(P,N):
    x,y,z=np.abs(P[:,0]),P[:,1],P[:,2];b=bru(P,.17)*.6+bru(P,.05)*.4;c=mel(np.tile(ARD,(len(P),1)),PRU,pas_(.35,.7,b));c=mel(c,(.24,.27,.33),pas_(.55,.85,bru(P+3,.08))*.6)
    c=mel(c,VEN,pas_(-.05,-.75,N[:,2])*.75*pas_(.40,.60,z));c=mel(c,(.05,.055,.075),pas_(.30,.05,z)*.7);ray=pas_(.45,.9,np.sin(y*13+b*4)*.5+.5)*pas_(.60,.75,z)*pas_(1.24,1.05,z)*pas_(.18,.34,x);c=mel(c,(.045,.05,.085),ray*.65)
    mo=pas_(.35,.75,N[:,2])*pas_(1.12,1.24,z)*pas_(-.98,-.72,y);c=mel(c,MOU_,mo*pas_(.25,.45,b));c=mel(c,(.16,.30,.12),mo*pas_(.55,.75,b)*.7)
    mus=pas_(-1.42,-1.62,y);return mel(c,(.33,.25,.27),mus*.75)
corps=c_.maille('bras','peau',robe,1,.012)
M['cy']=mat('cy',(.10,.85,1.),emit=1.5);RG=random.Random(8)
for s in(1,-1):
    ball((s*.168,-1.392,.764),.037,'noir');ball((s*.183,-1.404,.766),.026,'ambre');ball((s*.198,-1.415,.767),.011,'noir',(.7,1,1.8))
def flancs():
    # points lumineux : une ligne le long du flanc, plus petite vers la queue
    for i in range(13):
        y=-.98+.155*i;z=.96+.10*sin(i*.9)-(.10 if i<2 else 0);p,n=touche(c_,(1.2,y,z),(-1,0,0))
        if p is not None:place(ball((0,0,0),.026*(1.1-abs(i-6)*.06),'cy',(1,1,.45)),p,n)
    for i in range(5):
        p,n=touche(c_,(.9,-1.20-.07*i,.83-.045*i),(-1,0,.1))
        if p is not None:place(ball((0,0,0),.013,'cy',(1,1,.5)),p,n)
sym(flancs)
def plaques_():
    # quelques dalles de verre sur les épaules et les hanches
    for y,z,l in((-.62,1.28,.115),(-.40,1.25,.13),(-.52,1.10,.10),(.62,1.24,.12),(.80,1.14,.09),(.48,1.10,.10),(-.28,1.07,.075)):
        p,n=touche(c_,(1.3,y,z+.25),(-1,0,-.28))
        if p is not None:plaque(p,n,(0,1,-.3),l,'verre' if RG.random()<.6 else 'verreclair',.034,7)
    for i,(y,l) in enumerate(((-1.27,.15),(-1.18,.20),(-1.08,.14))):p,n=touche(c_,(.10+.02*i,y,1.6),(0,0,-1));p is not None and eclat(p,(.45,.9,1.1),l,.030,'verreclair' if i==1 else 'verre',5)
sym(plaques_)
def mousse():
    q=random.Random(4)
    for _ in range(170):
        y=q.uniform(-.86,.94);x=q.uniform(.0,.40);p,n=touche(c_,(x,y,1.75),(0,0,-1))
        if p is None or n.z<.45:continue
        meche(p,n,(q.uniform(-.6,1),q.uniform(-1,1),0),q.uniform(.07,.13),q.uniform(.014,.024),mel(np.array([[.10,.30,.13]]),(.30,.46,.16),np.array([q.random()]))[0],leve=q.uniform(.35,.95),racine=robe)
    for _ in range(34):
        y=q.uniform(-.7,.85);x=q.uniform(.36,.47);p,n=touche(c_,(1.2,y,1.14+q.uniform(-.05,.08)),(-1,0,-.05))
        if p is not None:meche(p,(n.x,n.y,n.z),(0,0,-1),q.uniform(.16,.30),.020,(.12,.27,.12),leve=.12,racine=robe)
    for i in range(7):
        # barbe de filaments lumineux
        x=.02+.021*i;y=-1.60+.055*i;p,n=touche(c_,(x,y,.2),(0,0,1))
        if p is not None:
            l=.17+.05*sin(i*2.1);loft([(p+V((0,0,.02)),.010,.010),(p+V((.01,.015,-l*.5)),.007,.007),(p+V((.0,.03,-l)),.005,.005)],'hose','peau',n=6,sub=0);peindre(ROOT[-1],lambda P,N:mel(np.tile((.2,.17,.2),(len(P),1)),(.35,.75,.78),pas_(.0,1.,(p.z-P[:,2])/l)));ball(p+V((0,.032,-l-.012)),.014,'cy')
sym(mousse)
def champs():
    # champignons du dos, sur les bords : le milieu reste libre pour y marcher
    for x,y,h in((.33,-.55,.13),(.38,-.42,.085),(.30,.78,.14),(.36,.66,.09),(.40,.15,.10),(.37,.05,.06)):
        p,n=touche(c_,(x,y,1.75),(0,0,-1))
        if p is None:continue
        d=(n+V((.25,0,.6))).normalized();cyl(p-d*.02,p+d*h,.016,'corne',.012,8,0);lathe([(.012,-.012),(h*.62,-.010),(h*.66,.006)],'cy',p+d*h,d,14,0);lathe([(h*.66,.006),(h*.52,.030),(h*.22,.048),(.001,.052)],'verre',p+d*h,d,14,0)
sym(champs)
for i,p in enumerate(spline(qe,4)[-5:]):p.x=0;ball(p+V((0,.03,0)),.022-.002*i,'cy',(1,1,1))
JJ=[('bassin',-1,(0,.55,1.0)),('ventre',0,(0,.10,1.02)),('buste',1,(0,-.40,1.04)),('cou',2,(0,-.74,1.0)),('tete',3,(0,-1.16,.80)),('machoire',4,(0,-1.36,.62)),('queue1',0,qe[0]),('queue2',6,qe[1]),('queue3',7,qe[2])]
for s,q in(('G',1),('D',-1)):
    for (n,h,co,po),par in zip(A_,(2,1,0)):b=len(JJ);JJ+=[('haut'+n+s,par,(q*h[0],h[1],h[2])),('bas'+n+s,b,(q*co[0],co[1],co[2])),('pied'+n+s,b+1,(q*po[0],po[1],po[2]))]
