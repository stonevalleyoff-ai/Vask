# ======== le colosse de verre, version bête : épaules énormes, gueule ouverte, croûte de verre brisé. Avant = -Y. x>0 = sa gauche
c_=Champ((0,-1.55,-.02),(1.50,1.25,2.80),.0165)
# tronc : bosse haute, taille creuse
c_.ell((0,.54,1.06),(.32,.32,.31),.1);c_.ell((0,.24,1.18),(.35,.42,.33),.14);c_.ell((0,-.14,1.52),(.60,.48,.50),.15);c_.ell((0,.06,1.96),(.58,.45,.34),.14)
c_.cap((0,-.18,1.90),(0,-.74,1.74),.34,.21,.10);c_.cap((.16,-.10,2.10),(.62,-.16,1.92),.21,.21,.12)
c_.ell((.25,-.54,1.44),(.27,.15,.21),.04);c_.cap((.54,0,1.66),(.28,.42,1.18),.25,.16,.09);c_.ell((.20,.74,1.00),(.19,.19,.24),.07)
for i in range(4):c_.cap((.40-.03*i,-.30+.03*i,1.24-.075*i),(.16,-.36+.05*i,1.18-.075*i),.035,.030,.035)     # côtes
# bras géants
c_.ell((.76,-.22,1.74),(.36,.38,.39),.10);c_.cap((.84,-.24,1.62),(.97,-.24,1.02),.23,.165,.06);c_.ell((.88,-.42,1.36),(.15,.14,.25),.045);c_.ell((.95,-.05,1.32),(.16,.16,.29),.045)
c_.cap((.97,-.26,1.0),(.89,-.64,.38),.20,.165,.07);c_.ell((1.03,-.36,.80),(.23,.23,.31),.07);c_.ell((.88,-.48,.72),(.15,.16,.25),.05);c_.cap((1.10,-.30,.98),(.98,-.60,.46),.06,.045,.04)
# mains : appui sur les phalanges, pouce vers l'intérieur
c_.cap((.89,-.64,.38),(.875,-.76,.21),.165,.165,.05,((0,1,.6),.86))
for i in range(4):
    x=.745+.092*i;y=-.85-.025*(1.5-abs(i-1.5));c_.cap((x,y+.09,.24),(x,y-.06,.13),.070,.068,.022);c_.cap((x,y-.06,.115),(x,y+.045,.056),.064,.052,.018)
c_.cap((.75,-.69,.26),(.645,-.80,.13),.068,.055,.03);c_.cap((.645,-.80,.13),(.64,-.89,.07),.052,.042,.02)
# jambes ramassées
c_.cap((.29,.54,1.00),(.52,.22,.62),.27,.185,.10);c_.cap((.52,.24,.60),(.50,.60,.20),.17,.105,.06);c_.ell((.52,.45,.44),(.13,.15,.2),.05)
c_.cap((.50,.62,.12),(.52,.24,.085),.115,.105,.05,((0,0,1),.8))
for i in range(4):x=.465+.066*i;c_.cap((x,.20,.078),(x+.014*(i-1),.06+.02*i,.048),.047,.037,.015)
c_.cap((.41,.44,.08),(.29,.23,.055),.062,.047,.03)
# tête : basse, projetée en avant, gueule ouverte
c_.ell((0,-.86,1.79),(.20,.25,.185),.09);c_.cap((0,-.60,2.00),(0,-1.00,1.95),.075,.050,.07);c_.ell((.165,-.80,1.83),(.09,.15,.13),.06)
c_.cap((.022,-1.128,1.862),(.150,-1.075,1.905),.052,.056,.020);c_.cap((.150,-1.075,1.905),(.235,-.96,1.955),.056,.040,.025);c_.ell((.185,-.98,1.745),(.080,.125,.085),.045)
MU=lambda y:-1.03+(y+1.03)*.56 if y<-1.03 else y                 # museau raccourci
c_.cap((0,-.98,1.735),(0,-1.150,1.700),.158,.140,.05,((0,0,1),.80));c_.ell((0,-1.262,1.752),(.092,.045,.050),.03)
for i in range(3):c_.cap((.045+.012*i,-1.12-.030*i,1.838-.028*i),(.142-.004*i,-1.12-.030*i,1.750-.018*i),.022,.018,.016)                  # babines retroussées
c_.cap((.165,-.86,1.60),(.100,-1.115,1.440),.074,.058,.04);c_.cap((0,-1.150,1.432),(.100,-1.115,1.440),.060,.058,.03);c_.ell((0,-.96,1.475),(.14,.18,.050),.05);c_.cap((.185,-.84,1.70),(.165,-.88,1.58),.080,.074,.04)
c_.ell((0,-1.10,1.562),(.114,.180,.064),.018,op='-');c_.ell((.100,-1.112,1.838),(.050,.052,.026),.014,op='-');c_.ell((.043,-1.302,1.752),(.023,.024,.018),.010,op='-')
c_.cap((0,-.90,1.500),(0,-1.09,1.494),.066,.050,.015,((0,0,1),.45))                    # langue
c_.cap((.215,-.76,1.90),(.285,-.70,1.96),.050,.022,.03,((0,1,0),.5))                    # oreilles
c_.bruit(.0095,.085,1);c_.bruit(.0040,.035,2)
def peau_c(P,N):
    x=np.abs(P[:,0]);y,z=P[:,1],P[:,2];b=bru(P,.16)*.6+bru(P,.05)*.4;base=mel(np.tile((.095,.066,.058),(len(P),1)),(.050,.040,.044),pas_(.35,.7,b))
    face=pas_(-.92,-1.04,y)*pas_(1.36,1.42,z);base=mel(base,(.055,.044,.052),face*.9);base=mel(base,(.135,.100,.105),face*pas_(.48,.75,b)*.7)
    gueule=pas_(.122,.100,x)*pas_(-.90,-.97,y)*pas_(1.462,1.485,z)*pas_(1.635,1.615,z);base=mel(base,(.20,.020,.022),gueule);base=mel(base,(.42,.10,.10),gueule*pas_(1.525,1.505,z)*pas_(.06,.045,x))
    pau=pas_(.30,.05,z);base=mel(base,(.085,.070,.066),pau*.8);return mel(base,(.40,.24,.115),pas_(.45,.9,N[:,2])*pas_(.45,.7,b)*pas_(.9,.2,z)*.5)
T_=lambda t=None:None
corps=c_.maille('bras','peau',peau_c,2,tordu=.055)
# yeux enfoncés, crocs, défenses : la droite est cassée
for s in(1,-1):ball((s*.096,-1.090,1.830),.029,'noir');ball((s*.099,-1.102,1.829),.0205,'ambre');ball((s*.100,-1.1205,1.828),.0070,'noir',(.42,1,1.5))
for s in(1,-1):
    eclat((s*.088,-1.190,1.640),(s*.12,-.18,-1),.160,.027,'corne',5,'croc',.25);eclat((s*.108,-1.130,1.470),(s*.45,-.35,1),.235 if s>0 else .095,.034 if s>0 else .036,'corne',6,'croc',.2)
    for i in range(3):
        eclat((s*(.112+.007*i),-1.120+.070*i,1.632-.002*i),(s*.10,0,-1),(.060,.070,.048)[i],.016,'corne',4,'dent',.3);eclat((s*(.118+.012*i),-1.060+.066*i,1.490+.010*i),(s*.10,-.05,1),(.062,.048,.058)[i],.016,'corne',4,'dent',.3)
    for x in(.020,.056):eclat((s*x,-1.232,1.640),(0,-.1,-1),.046,.0135,'corne',4,'dent',.3);eclat((s*x,-1.180,1.478),(0,-.15,1),.042,.0135,'corne',4,'dent',.3)
def griffes():
    for i in range(4):x=.465+.066*i+.014*(i-1);eclat((x,.04+.02*i,.050),(0,-1,-.30),.115,.024,'corne',5,'ongle',.25)
    for i in range(4):x=.745+.092*i;eclat((x,-.90,.115),(.05*(i-1.5),-1,-.42),.165,.030,'verreclair',5,'ongle',.22)
    eclat((.64,-.92,.068),(-.2,-1,-.25),.10,.024,'verreclair',5,'ongle',.25)
sym(griffes)
# croûte de verre : énorme sur le bras droit et la bosse, en lambeaux ailleurs. Rien n'est symétrique
def dens(P,N):
    x,y,z=P.T;b=bru(P+11,.26);d=.0*x
    d=np.maximum(d,pas_(1.62,1.90,z)*pas_(-.62,-.38,y)*1.1)                                     # bosse
    d=np.maximum(d,pas_(-.52,-.70,x)*pas_(.42,.58,z)*1.15)                                       # bras droit entier
    d=np.maximum(d,pas_(.60,.76,x)*pas_(1.28,1.46,z)*1.0);d=np.maximum(d,pas_(.80,.92,x)*pas_(1.02,.90,z)*pas_(.44,.54,z)*.92)   # épaule et avant-bras gauches
    d=np.maximum(d,pas_(-.25,-.42,y)*pas_(1.02,1.16,z)*pas_(1.86,1.70,z)*pas_(-1.0,-.92,y)*pas_(.75,.62,np.abs(x))*.90)            # poitrail
    d=np.maximum(d,pas_(.30,.44,np.abs(x))*pas_(.50,.62,z)*pas_(1.05,.95,z)*pas_(.05,.15,y)*.80);d=np.maximum(d,pas_(.25,.45,y)*pas_(1.2,1.4,z)*.95)
    return d*pas_(-1.0,-.90,y)*pas_(.22,.52,b+.16)
def tail(P):
    x,y,z=P.T;return .070+.115*pas_(.35,.75,bru(P+5,.34))+.085*pas_(1.7,1.95,z)*pas_(-.55,-.2,y)+.050*pas_(-.6,-.85,x)
CS,CR,OUV,CNO=croute(c_,corps,dens,tail,graine=4,jeu=.036,plaies=.085)
def lueur(P,N):
    """chair à vif : fentes entre les dalles, et cases sans verre"""
    a=np.stack([np.linalg.norm(P-c,axis=1)/r for c,r in zip(CS,CR)],1);o=np.argsort(a,1)[:,:2];d1=np.take_along_axis(a,o[:,:1],1)[:,0];d2=np.take_along_axis(a,o[:,1:],1)[:,0];r1=CR[o[:,0]]
    ec=(d2-d1)*r1;fente=pas_(.062,.032,ec)*pas_(1.22,.98,d1)*pas_(-1.02,-.94,P[:,1]);plaie=OUV[o[:,0]]*pas_(1.0,.62,d1);return np.maximum(fente*pas_(.050,.008,ec),plaie*(.35+.65*pas_(.35,.65,bru(P,.05)))),np.maximum(fente,plaie),pas_(1.9,1.2,d1)
def peau_f(P,N):
    v,z_,pr=lueur(P,N);c=peau_c(P,N);c=mel(c,(.050,.115,.110),pr*pas_(.4,.7,bru(P,.06))*.6);c=mel(c,(.115,.012,.014),z_);v=v*(.30+.70*pas_(.35,.68,bru(P,.035)));c=mel(c,(.90,.10,.018),v);return np.concatenate([c,(v*.5)[:,None]],1)
corps.data.color_attributes.remove(corps.data.color_attributes['teinte']);peindre(corps,peau_f)
# éclats qui percent la croûte : gerbes désordonnées, penchées vers l'arrière
q_=random.Random(12)
for c,n,b in CROUTE:
    if q_.random()<(.62 if c.z>1.75 else .34):
        g=sum((p-c).length for p in b)/len(b)
        for _ in range(q_.randint(1,4)):
            haut=max(0,min(1,(c.z-1.35)/.6));l=q_.uniform(.10,.26)+haut*q_.choice((.0,.10,.22,.46));d=n*q_.uniform(.7,1.2)+V((q_.uniform(-.55,.55),.35+q_.uniform(-.25,.55),q_.uniform(-.1,.7)));o=c+V((q_.uniform(-g,g)*.6,q_.uniform(-g,g)*.6,0));p,nn=touche(c_,o+n*.35,-n)
            if p is not None:eclat(p,d,l,.028+l*.13*q_.uniform(.7,1.3),'verre' if q_.random()<.66 else 'verreclair',q_.choice((4,5,6)),plat=q_.uniform(.45,.9))
# masque de verre brisé sur l'œil droit, éclats de front
for o,l,w,d in(((-.17,-1.03,1.955),.15,.045,(-.6,-.1,1)),((-.10,-1.07,1.945),.20,.040,(-.1,.05,1)),((-.21,-.94,1.86),.12,.050,(-1,.2,.35)),((-.05,-1.0,1.99),.13,.035,(.1,.3,1)),((-.17,-1.05,1.77),.09,.040,(-1,-.5,-.1)),((.06,-.86,2.03),.16,.036,(.2,.6,1)),((.17,-.99,1.965),.07,.026,(.5,.1,1))):eclat(o,d,l,w,'verre',5)
# fourrure : crinière, avant-bras, flancs, cuisses ; longue, épaisse, en désordre
FO,BR,GR=(.040,.030,.032),(.125,.078,.055),(.30,.255,.225)
CC=np.array([c for c,_,_ in CROUTE])
def poils():
    q=random.Random(21)
    def pose_(o,d,sens,l0,l1,w0,w1,le,cl,marge=.075):
        p,n=touche(c_,o,d)
        if p is None or (p.y<-.98 and p.z>1.40):return
        if np.linalg.norm(CC-np.array(p),axis=1).min()<marge:return
        s_=V(sens)+V((q.uniform(-.28,.28),q.uniform(-.28,.28),q.uniform(-.2,.2)));touffe(p,n,s_,q.uniform(l0,l1),q.uniform(w0,w1)*1.25,mel(np.array([FO]),cl,np.array([q.random()**1.4]))[0],leve=q.uniform(*le),racine=peau_c)
    for s in(1,-1):
        for _ in range(85):pose_((s*q.uniform(.02,.42),q.uniform(-.98,-.42),2.6),(0,0,-1),(s*.35,.75,-.35),.26,.44,.042,.066,(.12,.34),GR if q.random()<.35 else BR)      # crinière
        for _ in range(70):pose_((s*1.7,q.uniform(-1.0,-.40),q.uniform(1.42,2.02)),(-s,0,0),(0,.45,-1),.24,.40,.040,.062,(.08,.26),BR)                                   # cou
        for _ in range(42):pose_((s*q.uniform(.0,.24),-1.6,q.uniform(1.16,1.50)),(0,1,0),(s*.1,0,-1),.20,.34,.036,.054,(.06,.18),BR,.10)                                    # barbe et poitrail
        for _ in range(100):pose_((s*1.7,q.uniform(-.75,.10),q.uniform(.44,1.32)),(-s,0,0),(0,.55,-.85),.20,.38,.034,.056,(.06,.24),BR)                                     # bras
        for _ in range(34):pose_((s*q.uniform(.72,1.1),.9,q.uniform(.5,1.3)),(0,-1,0),(0,.5,-1),.24,.42,.038,.058,(.12,.32),BR)
        for _ in range(80):pose_((s*1.4,q.uniform(-.1,.95),q.uniform(.45,1.55)),(-s,0,0),(0,.35,-1),.18,.32,.034,.052,(.05,.18),BR)                                          # flancs, cuisses
        for _ in range(42):pose_((s*q.uniform(.03,.42),1.6,q.uniform(.80,1.75)),(0,-1,0),(0,.15,-1),.20,.34,.038,.056,(.06,.2),GR if q.random()<.4 else BR)
        for _ in range(26):pose_((s*q.uniform(.05,.45),q.uniform(.1,.7),2.6),(0,0,-1),(s*.2,1,-.2),.22,.36,.040,.060,(.10,.26),GR)
poils()
# points sensibles : la chair visible, échantillonnée
def points_faibles():
    me=corps.data;n=len(me.vertices);P=np.zeros(n*3);me.vertices.foreach_get('co',P);P=P.reshape(-1,3);N=np.zeros(n*3);me.vertices.foreach_get('normal',N);N=N.reshape(-1,3);v,z_,_=lueur(P,N);i=np.nonzero(z_>.6)[0];np.random.default_rng(0).shuffle(i);S=[];M_=[]
    for k in i:
        if not S or np.linalg.norm(np.array(S)-P[k],axis=1).min()>.13:S.append(P[k]);M_.append(N[k])
    return S,M_
JJ=[('bassin',-1,(0,.52,1.06)),('ventre',0,(0,.22,1.2)),('buste',1,(0,-.1,1.52)),('cou',2,(0,-.42,1.86)),('tete',3,(0,-.76,1.78)),('machoire',4,(0,-.86,1.62))]
for s,q in(('G',1),('D',-1)):
    b=len(JJ);JJ+=[('epaule'+s,2,(q*.62,-.2,1.78)),('bras'+s,b,(q*.82,-.24,1.64)),('avant'+s,b+1,(q*.97,-.25,1.02)),('main'+s,b+2,(q*.89,-.64,.36)),('cuisse'+s,0,(q*.29,.54,1.0)),('tibia'+s,b+4,(q*.52,.23,.61)),('pied'+s,b+5,(q*.50,.62,.16))]
FIN={'tete':(0,-1.18,1.76),'machoire':(0,-1.15,1.44)}
