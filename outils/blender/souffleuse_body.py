# ======== la Souffleuse : la bête des Profondeurs. Un corps de fourmilier géant, des bras de taupe, une trompe évasée, et sous la gorge une poche où le feu couve.
# Elle mange du sable, elle souffle du verre : son dos en est couvert. Debout, sol en z = 0. Avant = -Y
c_=Champ((0,-2.00,-.04),(1.02,2.02,1.66),.0165)
# --- un tronc en tonneau, une bosse aux épaules, des reins plus bas
c_.ell((0,.02,.93),(.43,.66,.38),.14);c_.ell((0,-.36,1.13),(.41,.38,.36),.16);c_.ell((0,.52,.84),(.35,.36,.32),.14);c_.ell((.26,-.38,1.02),(.21,.26,.28),.12);c_.ell((0,-.02,.66),(.32,.55,.20),.14)
c_.cap((0,-.66,1.10),(0,-1.02,1.00),.27,.215,.14)
# --- la tête : un coin osseux, des joues gonflées, une trompe qui s'évase comme une canne de verrier
c_.ell((0,-1.16,1.00),(.205,.25,.175),.10);c_.ell((.13,-1.18,.93),(.115,.17,.115),.07);c_.cap((0,-1.30,.965),(0,-1.60,.84),.135,.092,.08);c_.cap((0,-1.60,.84),(0,-1.80,.755),.090,.098,.04);c_.ell((0,-1.845,.735),(.138,.050,.130),.05,(23,0,0))
c_.cap((0,-1.92,.70),(0,-1.70,.795),.088,.050,.015,op='-')
c_.cap((.045,-1.43,1.045),(.235,-1.10,1.155),.056,.070,.045);c_.ell((.172,-1.235,1.030),(.050,.050,.046),.02,op='-')           # arcade, orbite
c_.ell((.215,-1.00,1.10),(.045,.085,.075),.04);c_.ell((.245,-1.03,1.10),(.022,.050,.042),.02,op='-')                        # l'oreille, un simple trou bordé
for k in range(7):y=-1.42-.052*k;z=.918-.0225*k;c_.ell((0,y,z+.035),(.135-.006*k,.010,.085),.022,(23,0,0),'-')                 # la trompe est annelée
for k in range(4):c_.cap((.03,-1.02+.055*k,1.20+.01*k),(.17,-.98+.055*k,1.15+.01*k),.012,.010,.022,op='-')
# --- des bras de taupe : épaules énormes, avant-bras courts, mains en pelle, tournées vers le dedans
BR=[(.37,-.44,1.02),(.62,-.32,.60),(.55,-.52,.17)];JA=[(.27,.50,.80),(.44,.30,.45),(.37,.58,.14)]
c_.cap(BR[0],BR[1],.215,.150,.12);c_.ell((.50,-.44,.86),(.18,.20,.22),.10);c_.cap(BR[1],BR[2],.155,.120,.08);c_.ell((.63,-.36,.62),(.13,.14,.13),.05);c_.ell((.52,-.60,.12),(.17,.17,.105),.07);c_.ell((.60,-.42,.40),(.15,.13,.17),.06)
c_.cap(JA[0],JA[1],.205,.120,.11);c_.ell((.34,.46,.70),(.17,.21,.19),.08);c_.cap(JA[1],JA[2],.110,.080,.06);c_.ell((.37,.50,.075),(.115,.185,.070),.05)
GR=[(.40,-.735,.085,-.10),(.49,-.770,.095,-.02),(.585,-.765,.095,.05),(.665,-.715,.085,.14)]
for x,y,z,a in GR:c_.cap((x*.92+.04,-.60,.12),(x,y,z),.062,.050,.035)
PO=[(.31,.335,.05),(.375,.325,.05),(.44,.345,.05)]
for x,y,z in PO:c_.cap((.37,.46,.07),(x,y,z),.052,.040,.03)
# --- la queue, lourde, qui traîne
c_.chaine([(0,.82,.86),(0,1.10,.66),(0,1.42,.42),(0,1.74,.27),(0,1.90,.24)],[.215,.165,.120,.080,.045],.09,((0,0,1),.9))
# --- côtes, plis du cou et des coudes
for i in range(7):
    y=-.30+.135*i
    for k in range(4):a=.75+k*.30;c_.cap((.43*sin(a),y+.03*k,.90-.36*cos(a)),(.43*sin(a+.30),y+.03*k+.03,.90-.36*cos(a+.30)),.015,.015,.030,op='-')
for k in range(4):c_.ell((0,-.72-.085*k,1.09-.02*k),(.34-.02*k,.012,.30),.028,(14,0,0),'-')
c_.bruit(.011,.11,9)
SUIE,CENDRE,TAUPE,CHAUD,SABLEC=(.026,.021,.026),(.135,.104,.092),(.070,.050,.048),(.42,.155,.055),(.46,.33,.20)
def pelage(P,N):
    x,y,z=np.abs(P[:,0]),P[:,1],P[:,2];b=bru(P,.24)*.6+bru(P,.08)*.4;c=mel(np.tile(TAUPE,(len(P),1)),CENDRE,pas_(.45,.57,b)*.9)
    c=mel(c,SABLEC,pas_(.52,.60,bru(P+3,.19))*pas_(.35,.60,N[:,2])*.75)                                                      # du sable collé sur le dessus
    c=mel(c,SUIE,pas_(.52,.20,z)*(y<1.)*.9);c=mel(c,SUIE,pas_(.44,.56,bru(P+7,.15))*pas_(-.2,-.6,N[:,2])*.55)                 # pattes et ventre noirs de suie
    v=pas_(.10,-.35,N[:,2])*pas_(.40,.24,x)*pas_(-.45,-.65,y)*pas_(-1.35,-1.15,y);c=mel(c,(.30,.115,.070),v*.9)              # la peau de la gorge, rougie
    t=pas_(-1.34,-1.44,y);c=mel(c,(.052,.036,.040),t*.9);c=mel(c,CHAUD,pas_(-1.70,-1.80,y)*.95);c=mel(c,(.95,.52,.14),pas_(-1.835,-1.865,y))   # la trompe, brûlée au bout
    a=np.abs(np.sin((y+1.42)/.052*pi));c=mel(c,(.18,.085,.060),t*pas_(.75,.95,a)*pas_(-1.78,-1.70,y)*.8)
    c=mel(c,(.050,.038,.042),pas_(-1.02,-1.12,y)*pas_(.95,1.06,z)*pas_(.46,.54,bru(P+2,.10))*.9);c=mel(c,(.018,.014,.018),np.exp(-(((x-.185)/.070)**2+((y+1.235)/.070)**2+((z-1.03)/.060)**2))*.95);return c
corps=c_.maille('bras','peau',pelage,1,.012)
# --- la poche : tendue, veinée, avec des braises dedans
g_=Champ((0,-1.32,.36),(.40,-.46,1.06),.013);g_.ell((0,-.88,.70),(.255,.285,.235),.08);g_.ell((.09,-.98,.66),(.17,.17,.17),.07);g_.ell((0,-.72,.74),(.19,.17,.16),.08)
for k in range(5):g_.cap((.30*sin(.5+k*.55),-1.12,.72-.24*cos(.5+k*.55)),(.27*sin(.5+k*.55),-.66,.74-.20*cos(.5+k*.55)),.010,.010,.03,op='-')
g_.bruit(.006,.09,4)
def poche(P,N):
    x,y,z=np.abs(P[:,0]),P[:,1],P[:,2];b=bru(P,.10);c=mel(np.tile((.33,.095,.040),(len(P),1)),(.74,.27,.070),pas_(.42,.58,b));a=np.arctan2(x,.72-z)
    ve=np.abs(np.sin(a*5.7+np.sin(y*14)*.6+b*2));c=mel(c,(.13,.030,.030),pas_(.16,.06,ve)*.9);return mel(c,TAUPE,pas_(.80,.92,z)*.9)
g_.maille('gorge','peau',poche,1,.010)
M['cy']=mat('cy',(1.,.55,.14),emit=1.5)
q_=np.random.default_rng(4)
def braises():
    for a,y,r_ in((.10,-.98,.042),(.45,-.86,.050),(.85,-.99,.036),(1.15,-.82,.040),(.30,-.74,.030),(.75,-.74,.034),(.05,-.84,.036),(1.35,-.95,.026)):
        o=(1.*sin(a),y,.70-1.*cos(a));d=(-sin(a),0,cos(a));p,n=touche(g_,o,d)
        if p is not None:o_=ball(V(p)-V(n)*r_*.45,r_,'cy',(1,1,1));ROOT[-1].name='braise'
sym(braises)
# --- l'œil, petit, enfoncé
for s in(1,-1):ball((s*.165,-1.245,1.028),.040,'noir');ball((s*.176,-1.262,1.028),.027,'ambre')
# --- les griffes : quatre pelles à chaque main, usées ; trois ergots derrière
def griffes():
    for i,(x,y,z,a) in enumerate(GR):
        l=(.26,.34,.33,.24)[i];d=np.array((a*.6-.10,-1.,0));d/=np.linalg.norm(d);u=np.array((-d[1],d[0],0));q=[(0,.020),(.35,.035),(.70,.005),(1.,-.060)];R4=[(.050,.034),(.050,.030),(.036,.020),(.010,.006)];vv=[];ff=[];n=7
        for (t,h),(rx,rz) in zip(q,R4):
            c=np.array((x,y,z))+d*(t*l-.03)+np.array((0,0,h))
            for k in range(n):w=2*pi*k/n;vv.append(tuple(c+u*cos(w)*rx+np.array((0,0,1.))*sin(w)*rz))
        for i_ in range(3):
            for k in range(n):b=(k+1)%n;ff.append((i_*n+k,i_*n+b,(i_+1)*n+b,(i_+1)*n+k))
        ff+=[tuple(range(n))[::-1],tuple(range(3*n,4*n))];add(mesh(vv,ff),'crochet','corne',smooth=False)
    for x,y,z in PO:eclat((x,y+.02,z),((x-.37)*1.2,-1,-.25),.13,.026,'corne',5,'ergot',.2)
sym(griffes)
# --- le poil : roussi, court, en crinière sur la bosse, long aux bras
def poils():
    def pose(o,d,sens,lon,larg,cl):
        p,n=touche(c_,o,d)
        if p is not None and p[0]>.01:meche(p,n,sens,lon,larg,cl,leve=.22,racine=lambda P,N:np.tile(SUIE,(len(P),1)))
    for (a,b),nb,l in(((BR[0],BR[1]),44,.24),((BR[1],BR[2]),30,.20),((JA[0],JA[1]),30,.18)):
        a,b=np.array(a),np.array(b);ax=(b-a)/np.linalg.norm(b-a);l_=np.cross(ax,(0,1.,0));l_/=np.linalg.norm(l_);h_=np.cross(ax,l_)
        for _ in range(nb):t=q_.uniform(.05,.9);c=a+(b-a)*t;w=q_.uniform(0,2*pi);o=c+(l_*cos(w)+h_*sin(w))*.6;d=c-o;pose(tuple(o),tuple(d/np.linalg.norm(d)),tuple(ax+np.array((0,.2,-.2))),l*q_.uniform(.7,1.2),q_.uniform(.022,.040),CENDRE if q_.random()<.4 else TAUPE)
    for _ in range(90):
        y=q_.uniform(-1.0,-.45);w=q_.uniform(.3,1.7);o=(1.*sin(w),y,1.05+1.*cos(w));pose(o,(-sin(w),0,-cos(w)),(.25*sin(w),1.,-.25),q_.uniform(.18,.34),q_.uniform(.024,.044),(.40,.22,.11) if q_.random()<.35 else TAUPE)
    for _ in range(60):
        y=q_.uniform(-.3,.95);w=q_.uniform(1.0,1.7);o=(1.*sin(w),y,.9+1.*cos(w));pose(o,(-sin(w),0,-cos(w)),(.3,.9,-.5),q_.uniform(.14,.26),q_.uniform(.020,.036),CENDRE if q_.random()<.3 else TAUPE)
sym(poils)
# --- le verre du dos : de grosses coulées soulevées, et tout un bosquet qui y a pris
V0,V1,V2=(.012,.045,.040),(.045,.175,.135),(.36,.74,.56)
M['cristal']=aplat('cristal',rough=.25,spec=.5,arete=(.62,.95,.78),facettes=True,rampe=True)
croute(c_,corps,lambda P,N:pas_(.30,.52,N[:,2])*pas_(.42,.30,np.abs(P[:,0]))*pas_(-.72,-.60,P[:,1])*pas_(1.15,1.0,P[:,1])*pas_(.72,.80,P[:,2]),lambda P:.15-.05*np.clip(np.abs(P[:,1]-.05),0,1),3,.024,.10)
for x,y,l,r_,dx in((0,-.52,.30,.055,.0),(.13,-.40,.42,.060,.30),(-.12,-.34,.56,.070,-.22),(.05,-.16,.74,.082,.10),(-.17,-.06,.46,.060,-.42),(.18,.06,.52,.064,.38),(-.04,.16,.60,.072,-.08),(.13,.32,.38,.054,.28),(-.12,.38,.42,.056,-.26),(.0,.56,.34,.052,.05),(.02,.80,.24,.044,.0),(.0,1.02,.18,.036,.05)):
    p,n=touche(c_,(x,y,2.),(0,0,-1))
    if p is not None:eclat(p,(dx+q_.uniform(-.1,.1),.45,1.),l,r_,'verreclair',6,'pointe',.2,.8)
def cornes():
    for x,y,l,r_,ax in((.10,-1.10,.30,.040,(.35,.75,.75)),(.165,-1.03,.40,.046,(.75,.80,.50)),(.205,-.98,.24,.034,(1.1,.60,.15)),(.045,-1.20,.17,.030,(.10,.55,.90))):
        p,n=touche(c_,(x,y,2.),(0,0,-1))
        if p is not None:eclat(p,ax,l,r_,'verreclair',5,'corne',.2,.8);ROOT[-1]['bone']='tete'
sym(cornes)
def croc():eclat((.115,-1.30,.86),(.35,-.75,-.75),.26,.030,'corne',6,'croc',.25);ROOT[-1]['bone']='tete'
sym(croc)
JJ=[('corps',-1,(0,.38,.92)),('buste',0,(0,-.18,1.04)),('cou',1,(0,-.72,1.08)),('tete',2,(0,-1.02,1.01)),('trompe',3,(0,-1.42,.92)),('gorge',2,(0,-.70,.78)),('queue1',0,(0,.82,.86)),('queue2',6,(0,1.28,.53))]
for s,q in(('G',1),('D',-1)):
    b=len(JJ);JJ+=[('bras'+s,1,(q*.37,-.44,1.02)),('avant'+s,b,(q*.62,-.32,.60)),('main'+s,b+1,(q*.55,-.52,.17)),('cuisse'+s,0,(q*.27,.50,.80)),('tibia'+s,b+3,(q*.44,.30,.45)),('pied'+s,b+4,(q*.37,.58,.14))]
for o in ROOT:
    n_=o.name.split('.')[0]
    if n_ in('gorge','braise'):o['bone']='gorge'
BOUTS={'trompe':(0,-1.88,.72),'gorge':(0,-1.12,.62),'queue2':(0,1.92,.24)}
for s,q in(('G',1),('D',-1)):BOUTS['main'+s]=(q*.52,-.86,.07);BOUTS['pied'+s]=(q*.37,.30,.05)
def evite(d,base):
    if base in('plaque','pointe'):d[8:]+=.8
    d[5]+=.6 if base=='bras' else 0.
