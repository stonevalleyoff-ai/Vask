# ======== l'Agrippe : grande grimpeuse du sanctuaire. Un corps de paresseux, une gueule de chauve-souris, une peau tendue entre les pattes pour planer.
# Mille ans sous les gouttes : son dos s'est couvert de calcaire et de mousse. Son ventre luit. Pose de repos : pattes écartées, comme en vol. Avant = -Y
c_=Champ((0,-1.62,-.52),(1.72,1.90,.52),.0165)
# --- tronc épais, épaules lourdes, bassin plus fin
c_.ell((0,-.34,.02),(.42,.48,.27),.14);c_.ell((0,.14,.0),(.37,.50,.24),.16);c_.ell((0,.62,-.01),(.30,.36,.20),.14);c_.ell((.24,-.50,.05),(.22,.24,.18),.12);c_.ell((0,-.30,.20),(.26,.46,.12),.12)
c_.cap((0,-.62,.03),(0,-.92,.02),.25,.21,.12)
# --- tête large et plate, museau court, gueule fendue jusqu'aux joues
c_.ell((0,-1.10,.05),(.31,.27,.19),.08);c_.ell((0,-1.33,.03),(.19,.14,.115),.07);c_.ell((.19,-1.10,.13),(.12,.17,.09),.06);c_.ell((0,-1.13,-.09),(.27,.29,.085),.05)
c_.ell((0,-1.33,-.035),(.36,.31,.030),.015,(6,0,0),'-');c_.ell((0,-1.18,-.030),(.19,.24,.055),.02,op='-')
c_.ell((.21,-1.225,.115),(.066,.050,.055),.02,op='-');c_.ell((.21,-1.20,.185),(.085,.06,.030),.04)                       # orbites, arcade
c_.cap((.045,-1.36,.175),(.33,-1.10,.250),.050,.040,.05)                                                              # arcade lourde, froncée
c_.ell((0,-1.435,.075),(.135,.055,.060),.03);c_.cap((0,-1.43,.10),(0,-1.36,.27),.045,.012,.03,((0,1,.3),.5));c_.cap((.06,-1.43,.10),(.115,-1.38,.21),.030,.008,.02,((0,1,.3),.5))      # nez en feuille
c_.ell((.050,-1.487,.060),(.030,.030,.022),.010,op='-');c_.ell((.25,-1.10,-.05),(.09,.20,.09),.06)                      # naseaux, joues
for k in range(3):c_.cap((.05,-1.42+.035*k,.150+.012*k),(.16,-1.37+.035*k,.140+.012*k),.010,.008,.018,op='-')            # museau plissé
# --- bras longs, avant-bras noueux ; pattes arrière plus courtes
BR=[(.27,-.47,.04),(.84,-.74,.11),(1.36,-1.02,.02)];JA=[(.20,.64,.0),(.64,.98,.09),(1.03,1.32,.0)]
c_.cap(BR[0],BR[1],.150,.098,.09);c_.ell((.52,-.58,.11),(.17,.11,.10),.07);c_.cap(BR[1],BR[2],.100,.072,.05);c_.ell((1.00,-.82,.10),(.17,.09,.075),.05);c_.ell(BR[1],(.095,.095,.085),.04);c_.ell((1.41,-1.05,.01),(.115,.105,.060),.04)
c_.cap(JA[0],JA[1],.165,.092,.09);c_.ell((.38,.80,.06),(.17,.13,.11),.07);c_.cap(JA[1],JA[2],.092,.062,.05);c_.ell(JA[1],(.088,.088,.078),.04);c_.ell((1.08,1.37,.0),(.105,.100,.055),.04)
GR=[]
for (px,py,pz),a0,l in((( 1.45,-1.08,.01),-34,.20),((1.11,1.41,.0),50,.16)):
    for da in(-34,0,34):
        a=rad(a0+da);d=(cos(a),sin(a));e=(px+d[0]*l,py+d[1]*l);c_.cap((px,py,pz),(*e,pz-.005),.048,.036,.03);c_.ell((*e,pz),(.044,.044,.038),.02);GR.append(((*e,pz-.01),(d[0],d[1])))
# --- queue courte, en rame
c_.chaine([(0,.92,.0),(0,1.22,.01),(0,1.55,.01),(0,1.78,.0)],[.13,.085,.052,.026],.07,((0,0,1),.75))
# --- côtes et peau du ventre
for i in range(8):
    y=-.46+.135*i;r_=.385-.012*i
    for k in range(4):a=.55+k*.30;c_.cap((r_*sin(a),y+.018*k,-.245*cos(a)),(r_*sin(a+.30),y+.018*k+.018,-.245*cos(a+.30)),.014,.014,.028,op='-')
c_.bruit(.010,.10,5)
NUITP,BLEUP,PRUNE,CHAIR,MOUSSE,PIERRE_=(.018,.028,.050),(.070,.105,.150),(.115,.040,.095),(.36,.17,.22),(.050,.150,.040),(.60,.53,.40)
def pelage(P,N):
    x,y,z=np.abs(P[:,0]),P[:,1],P[:,2];b=bru(P,.21)*.6+bru(P,.07)*.4;c=mel(np.tile(NUITP,(len(P),1)),BLEUP,pas_(.44,.58,b)*.85)
    # le dessus porte de la mousse, le dessous est de la peau nue, prune
    c=mel(c,MOUSSE,pas_(.50,.58,bru(P+3,.17))*pas_(.25,.55,N[:,2])*pas_(1.0,.55,x)*.9);v=pas_(-.05,-.40,N[:,2])*pas_(.62,.36,x)*pas_(1.0,.7,y);c=mel(c,mel(np.tile(PRUNE,(len(P),1)),CHAIR,pas_(.42,.60,bru(P+9,.12))*.8),v)
    # la face : nue, plus claire ; la gueule est rouge sombre
    f=pas_(-1.13,-1.24,y);c=mel(c,mel(np.tile((.045,.030,.055),(len(P),1)),(.135,.070,.105),pas_(.44,.56,bru(P+4,.09))),f*.95);c=mel(c,(.215,.085,.120),pas_(.21,.30,z)*pas_(-1.12,-.98,y)*pas_(.20,.30,x)*.9);c=mel(c,CHAIR,pas_(-1.36,-1.44,y)*.75);lv=np.exp(-((z+.040)/.050)**2)*pas_(-1.02,-1.12,y)*pas_(.30,.20,x);c=mel(c,(.30,.022,.030),lv*.95)
    c=mel(c,(.020,.016,.026),np.exp(-(((x-.21)/.085)**2+((y+1.225)/.08)**2+((z-.115)/.070)**2))*.95)
    m=np.maximum(pas_(1.28,1.42,x)*(y<0),pas_(.96,1.06,x)*(y>.9));return mel(c,(.105,.070,.085),m*.9)
corps=c_.maille('bras','peau',pelage,1,.012)
# --- la peau tendue entre les pattes : fine, prune, avec des veines qui luisent un peu
nu,nv=40,16;v=[];f=[];UV=[]
AV=[np.array(p) for p in((.30,-.40,-.05),(.55,-.60,-.02),(.84,-.72,.04),(1.10,-.86,.02),(1.38,-1.00,-.02))];AR=[np.array(p) for p in((.24,.60,-.04),(.42,.82,-.02),(.64,.96,.04),(.84,1.15,.02),(1.05,1.31,-.02))]
def ligne(L,t):k=min(3,int(t*4));w=t*4-k;return L[k]*(1-w)+L[k+1]*w
for h in(1,-1):
    for i in range(nu+1):
        u=i/nu
        for j in range(nv+1):
            t=j/nv;p=ligne(AV,t)*(1-u)+ligne(AR,t)*u;s_=sin(u*pi);p[0]-=.20*s_*t**1.6-.02*s_*sin(u*17)*t;p[2]+=.10*s_*t-.03*s_+.012*sin(u*23+t*4)*t+h*.005;v.append(tuple(p));UV.append((u,t))
n1=(nu+1)*(nv+1)
for i in range(nu):
    for j in range(nv):a=i*(nv+1)+j;b=a+nv+1;f.append((a,b,b+1,a+1));f.append((n1+a,n1+a+1,n1+b+1,n1+b))
for i in range(nu):
    for j in(0,nv):a=i*(nv+1)+j;b=a+nv+1;f.append((a,b,n1+b,n1+a)[::1 if j else -1])
for j in range(nv):
    for i in(0,nu):a=i*(nv+1)+j;f.append((a,a+1,n1+a+1,n1+a)[::1 if i else -1])
UV=np.array(UV)
def voile_c(P,N):
    u,t=UV.T if len(P)==len(UV) else np.zeros((2,len(P)));b=bru(P,.16);c=mel(np.tile((.060,.022,.058),(len(P),1)),(.185,.060,.120),pas_(.42,.60,b)*.8);c=mel(c,(.34,.13,.17),pas_(.80,.96,t)*.8)
    ve=np.abs(np.sin(u*9.4+np.sin(t*5+u*4)*.8+t*1.4));br=np.abs(np.sin(u*23+t*9+b*5));c=mel(c,(.13,.62,.55),np.maximum(pas_(.13,.05,ve),pas_(.12,.05,br)*(t>.35)*.7)*pas_(1.,.85,t)*.9);return c
M['aile']=matiere_peinte('aile',rough=.5,emis=.16)
def voiles():o=add(mesh(v,f),'jambe','aile');peindre(o,voile_c)
sym(voiles)
# --- le ventre : une grappe de poches qui luisent
M['cy']=mat('cy',(.16,.92,.80),emit=1.5)
for y,x,r_ in((-.30,0,.088),(-.12,.085,.080),(.06,0,.096),(.06,.165,.060),(.24,.085,.080),(.40,0,.080),(-.28,.150,.058),(.40,.140,.054),(.55,.050,.052)):
    for s in((1,-1) if x else (1,)):
        p,n=touche(c_,(x*s,y,-1.),(0,0,1))
        if p is not None:ball(V(p)-V(n)*r_*.28*0+V((0,0,.0)),r_,'cy',(1,1.15,.62))
# --- les crochets : trois par patte, longs, recourbés vers le bas
def crochets():
    for (x,y,z),(dx,dy) in GR:
        g_=1. if y<0 else .8;q=[(x-dx*.03,y-dy*.03,z+.012),(x+dx*.13*g_,y+dy*.13*g_,z+.020),(x+dx*.25*g_,y+dy*.25*g_,z-.045),(x+dx*.31*g_,y+dy*.31*g_,z-.150*g_),(x+dx*.30*g_,y+dy*.30*g_,z-.225*g_)];R4=[.040,.036,.028,.017,.004];vv=[];ff=[];n=7
        for i,c in enumerate(q):
            a=np.array(q[min(i+1,4)])-np.array(q[max(i-1,0)]);a/=np.linalg.norm(a);l_=np.array([-dy,dx,0.]);h_=np.cross(a,l_)
            for k in range(n):w=2*pi*k/n;vv.append(tuple(np.array(c)+(l_*cos(w)*.72+h_*sin(w))*R4[i]))
        for i in range(4):
            for k in range(n):b=(k+1)%n;ff.append((i*n+k,i*n+b,(i+1)*n+b,(i+1)*n+k))
        ff+=[tuple(range(n))[::-1],tuple(range(4*n,5*n))];o=add(mesh(vv,ff),'crochet','corne',smooth=False)
sym(crochets)
# --- les oreilles : deux grandes feuilles creuses, déchirées au bord
def oreilles():
    A,B=np.array((.235,-1.01,.17)),np.array((.60,-.72,.56));ax=B-A;l=np.linalg.norm(ax);ax/=l;w=np.cross(ax,(-.30,.95,-.1));w/=np.linalg.norm(w);n_=np.cross(w,ax);vv=[];ff=[];nu,nv=7,6
    for h in(1,-1):
        for i in range(nu+1):
            t=i/nu;lg=.155*(sin(pi*min(1,t*.86+.17))**.8)*(1-t**6);lg*=1-.22*(i in(3,5))
            for j in range(nv+1):u=j/nv*2-1;q=A+ax*l*t+w*u*lg-n_*(.075*(1-u*u)*(1-t*.6))+n_*h*.007;vv.append(tuple(q))
    k=(nu+1)*(nv+1)
    for i in range(nu):
        for j in range(nv):a=i*(nv+1)+j;b=a+nv+1;ff+=[(a,b,b+1,a+1),(k+a,k+a+1,k+b+1,k+b)]
        for j in(0,nv):a=i*(nv+1)+j;b=a+nv+1;ff.append((a,b,k+b,k+a)[::1 if j else -1])
    o=add(mesh(vv,ff),'oreille','peau');peindre(o,lambda P,N:mel(np.tile((.050,.034,.060),(len(P),1)),(.30,.12,.16),pas_(.03,-.01,np.abs(((P-A)@w))-.070)*(np.arange(len(P))>=(0))*.9))
sym(oreilles)
# --- les dents, en deux rangs, celles des coins plus longues
def dents():
    for x,y,l in((.035,-1.455,.055),(.085,-1.440,.085),(.130,-1.405,.120),(.165,-1.345,.075),(.190,-1.275,.060),(.205,-1.20,.050)):eclat((x,y+.012,-.004),(x*.25,-.12,-1),l,.013,'corne',5,'dent',.25);eclat((x*.96,y+.030,-.070),(x*.25,-.10,1),l*.8,.012,'corne',5,'dentbas',.25)
sym(dents)
for s in(1,-1):ball((s*.212,-1.232,.112),.058,'noir');ball((s*.222,-1.258,.112),.043,'ambre')
# --- le poil : long et mouillé aux bras, sur les épaules et autour du cou
q_=np.random.default_rng(6)
def poils():
    def pose(o,d,sens,lon,larg,cl):
        p,n=touche(c_,o,d)
        if p is not None and p[0]>.01:meche(p,n,sens,lon,larg,cl,leve=.22,racine=lambda P,N:np.tile(NUITP,(len(P),1)))
    for (a,b),nb,l in(((BR[0],BR[1]),46,.26),((BR[1],BR[2]),40,.24),((JA[0],JA[1]),34,.20),((JA[1],JA[2]),20,.16)):
        a,b=np.array(a),np.array(b)
        for _ in range(nb):
            t=q_.uniform(.05,.92);c=a+(b-a)*t;w=q_.uniform(-.2,pi+.2);l_=np.cross((b-a)/np.linalg.norm(b-a),(0,0,1.));o=c+(l_*cos(w)+np.array((0,0,1.))*max(.05,sin(w)))*.5;d=c-o;pose(tuple(o),tuple(d/np.linalg.norm(d)),tuple((b-a)*.6+l_*cos(w)*.5+np.array((0,.35,-.25))),l*q_.uniform(.7,1.25),q_.uniform(.022,.040),MOUSSE if q_.random()<.20 else BLEUP if q_.random()<.7 else (.17,.22,.27))
    for _ in range(80):
        y=q_.uniform(-.92,-.50);w=q_.uniform(.0,2.1);o=(1.*sin(w),y,1.*cos(w)+.02);d=(-sin(w),0,-cos(w));pose(o,d,(.25*sin(w),1.,.1),q_.uniform(.20,.38),q_.uniform(.026,.046),(.17,.22,.27) if q_.random()<.35 else BLEUP)
    for _ in range(60):
        y=q_.uniform(-.5,.75);w=q_.uniform(1.05,1.75);o=(1.*sin(w),y,1.*cos(w));d=(-sin(w),0,-cos(w));pose(o,d,(.3,1.,-.3),q_.uniform(.16,.28),q_.uniform(.022,.038),MOUSSE if q_.random()<.3 else BLEUP)
sym(poils)
# --- le calcaire du dos : de grosses dalles crème, soulevées, qui laissent voir le poil entre elles
V0,V1,V2=(.30,.25,.18),(.56,.49,.37),(.80,.74,.60)
M['cristal']=aplat('cristal',rough=.85,spec=.2,arete=(.90,.85,.70),facettes=True,rampe=True)
croute(c_,corps,lambda P,N:pas_(.30,.52,N[:,2])*pas_(.40,.28,np.abs(P[:,0]))*pas_(-.74,-.62,P[:,1])*pas_(.92,.78,P[:,1])*pas_(.02,.08,P[:,2]),lambda P:.135-.045*np.clip(np.abs(P[:,1]-.05),0,1),3,.022,.10)
for y,l in((-.55,.20),(-.36,.30),(-.14,.36),(.08,.30),(.30,.24),(.50,.17)):
    p,n=touche(c_,(q_.uniform(-.05,.05),y,1.),(0,0,-1))
    if p is not None:eclat(p,(q_.uniform(-.2,.2),.75,1.),l,.062,'verreclair',6,'pointe',.2,.8)
JJ=[('corps',-1,(0,.16,.0)),('buste',0,(0,-.30,.02)),('tete',1,(0,-.88,.03)),('machoire',2,(0,-1.02,-.07)),('queue1',0,(0,.92,.0)),('queue2',4,(0,1.36,.01))]
for s,q in(('G',1),('D',-1)):
    b=len(JJ);JJ+=[('bras'+s,1,(q*.27,-.47,.04)),('avant'+s,b,(q*.84,-.74,.11)),('main'+s,b+1,(q*1.36,-1.02,.02)),('cuisse'+s,0,(q*.20,.64,.0)),('tibia'+s,b+3,(q*.64,.98,.09)),('pied'+s,b+4,(q*1.03,1.32,.0))]
for o in ROOT:
    n_=o.name.split('.')[0]
    if n_=='dentbas':o['bone']='machoire'
    elif n_ in('dent','oreille'):o['bone']='tete'
BOUTS={'tete':(0,-1.46,.05),'machoire':(0,-1.42,-.11),'buste':(0,-.78,.02),'corps':(0,.80,.0),'queue2':(0,1.80,.0)}
for s,q in(('G',1),('D',-1)):BOUTS['main'+s]=(q*1.66,-1.22,.0);BOUTS['pied'+s]=(q*1.26,1.60,.0)
def evite(d,base):
    # la peau tendue ne suit que les pattes et les flancs ; les dalles du dos ne suivent que le tronc
    if base=='jambe':d[2:6]+=.8
    if base in('plaque','pointe'):d[2:]+=.8
