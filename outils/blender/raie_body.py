# ======== la raie de verre : 5 m d'envergure, taillée pour le piqué. Avant = -Y. x>0 = gauche
c_=Champ((0,-1.9,-.5),(.95,3.5,.6),.014)
c_.ell((0,.05,.02),(.50,.95,.22),.1);c_.ell((0,-.55,.03),(.44,.52,.20),.12);c_.ell((0,.55,.04),(.26,.70,.15),.1);c_.cap((0,-.9,.10),(0,1.0,.13),.10,.05,.08)
c_.cap((.26,-.95,-.02),(.40,-1.32,-.05),.115,.085,.07,((0,0,1),.62));c_.cap((.40,-1.32,-.05),(.34,-1.62,-.13),.085,.030,.03,((0,0,1),.62))   # cornes de tête
c_.ell((.40,-.86,.075),(.11,.16,.085),.05);c_.ell((0,-1.08,-.02),(.30,.17,.055),.03,op='-');c_.ell((.455,-.93,.085),(.055,.075,.045),.02,op='-')
c_.chaine([(0,1.0,.06),(0,1.6,.05),(0,2.3,.09),(0,3.1,.20)],[.12,.075,.048,.026],.06)
for i in range(5):c_.ell((.30-.018*i,-.45+.105*i,-.165-.004*i),(.075,.014,.05),.012,op='-')   # ouïes
c_.bruit(.004,.05,3)
NUIT,CIEL,NACRE,BRAISE=(.010,.024,.044),(.020,.075,.105),(.60,.52,.42),(1.,.42,.05)
def dos(P,N,ub=None):
    x,y=np.abs(P[:,0]),P[:,1];b=bru(P*np.array([1,1,1]),.22)*.6+bru(P,.07)*.4;c=mel(np.tile(NUIT,(len(P),1)),CIEL,pas_(.40,.72,b));oc=np.abs(np.sin((x*2.1+y*1.3)*3.4+b*3.2));c=mel(c,(.055,.40,.40),pas_(.86,.95,oc)*.95)
    v=pas_(.1,-.35,N[:,2]);x_,y_=np.abs(P[:,0]),P[:,1];ra=pas_(.35,.75,np.sin(x_*15-y_*5+b*3.2)*.5+.5)*pas_(.22,.40,x_);c=mel(c,mel(np.tile((.045,.215,.250),(len(P),1)),(.42,.80,.74),ra*.85),v*.94);c=mel(c,(.62,.80,.72),v*pas_(.30,.02,x_)*pas_(.25,.75,b)*.75);return mel(c,(1.,.34,.05),v*pas_(.62,.74,bru(P,.055))*pas_(.55,.10,x_)*.8)
corps=c_.maille('bras','peau',dos,2)
# ailes : grande lame arrière, bord d'attaque épais, bord de fuite déchiqueté
nu,nv=46,22
def prof(u):
    """bord d'attaque, bord de fuite, hauteur, épaisseur le long de l'aile (u de 0 à 1)"""
    x=.30+2.25*u;av=-.72+.10*sin(u*pi)*-1.6+1.62*u**2.1;ar=.80-.62*sin(min(1,u*1.15)*pi)**.8*.75+.55*u**1.5;ar=max(ar,av+.02)
    return x,av,ar,.02+.34*sin(u*pi*.62)-.18*u**3,.135*(1-u)**1.25+.012
v=[];f=[];UV=[]
for h in(1,-1):
    for i in range(nu+1):
        u=i/nu;x,av,ar,z,e=prof(u);ar+=.055*abs(sin(u*pi*7))*(u>.12)*(1-u*.5)
        for j in range(nv+1):
            t=j/nv;s_=e*(1-t)**.75*min(1,(t*9)**.5);co=.5+.5*cos((u*7-t*1.2)*2*pi);nerv=.014*(co**6)*(1-t)*(1-u*.6)
            v.append((x+.10*t*u,av+(ar-av)*t,z+.05*sin(t*pi)*(1-u)+h*(s_+.003+nerv)));UV.append((u,t,h,co))
n1=(nu+1)*(nv+1)
for i in range(nu):
    for j in range(nv):
        a=i*(nv+1)+j;b=a+nv+1;f.append((a,b,b+1,a+1));f.append((n1+a,n1+a+1,n1+b+1,n1+b))
for i in range(nu):
    for j in(0,nv):a=i*(nv+1)+j;b=a+nv+1;f.append((a,b,n1+b,n1+a)[::1 if j else -1])
for j in range(nv):a=nu*(nv+1)+j;f.append((a,a+1,n1+a+1,n1+a)[::-1])
UV=np.array(UV)
def aile_c(P,N):
    u,t,h,co=UV.T if len(P)==len(UV) else np.zeros((4,len(P)));b=bru(P,.18)*.6+bru(P,.06)*.4;base=dos(P,np.stack([0*u,0*u,h],1))
    memb=pas_(.16,.42,t)*pas_(.75,.45,co)*pas_(.05,.2,u);base=mel(base,mel(np.tile((.022,.150,.180),(len(P),1)),(.11,.52,.48),pas_(.35,1,t+.3*b)),memb*.92)
    base=mel(base,(.55,.92,.82),pas_(.93,1.,t)*pas_(.1,.2,u));ner=pas_(.86,.98,co)*pas_(.03,.12,t)*pas_(.95,.7,t)*(h<0);return mel(base,BRAISE,ner*.85)
M['aile']=matiere_peinte('aile',rough=.28,coat=.8,bump=.12,ech=22,dirt=.4,spec=.6,emis=.10)
def ailes():o=add(mesh(v,f),'jambe','aile');peindre(o,aile_c)
sym(ailes)
# petites ailes arrière
def ailerons():
    q=[(.16,.72,.06),(.62,1.02,.13),(.88,1.42,.20),(.52,1.30,.10),(.12,1.36,.06)];vv=[V(a)+V((0,0,e)) for e in(.022,-.018) for a in q];n=5;ff=[tuple(range(5)),tuple(range(5,10))[::-1]]+[(i,i+5,(i+1)%5+5,(i+1)%5) for i in range(5)]
    o=add(mesh(vv,ff),'aileron','cristal',smooth=False);teinte_verre(o,lambda P:(np.abs(P[:,0])-.1)/.75)
sym(ailerons)
# lames de verre sur le bord d'attaque et l'échine
def lames():
    for i in range(15):
        u=.16+.80*i/14;x,av,ar,z,e=prof(u);l=.24*(1-u*.45)*RG.uniform(.8,1.15);eclat((x,av+.03,z),(.72,-.34+u*1.05,.06),l,.040*(1-u*.4),'verre' if i%3 else 'verreclair',5)
    x,av,ar,z,e=prof(.985);eclat((x-.02,av+.02,z),(.8,.95,.10),.52,.055,'verreclair',5,plat=.4)
    for i in range(4):eclat((.36-.012*i,-1.42+.07*i,-.06),(.9,-.5,.1),.07,.016,'verreclair',4)
    for x,z in((.10,-.045),(.19,-.04),(.265,-.03)):eclat((x,-1.075,z-.02),(0,-.4,1),.055,.013,'verreclair',4,'dent',.3)
    for x in(.05,.15,.23):eclat((x,-1.10,.035),(0,-.35,-1),.06,.013,'verreclair',4,'dent',.3)
sym(lames)
for i in range(9):
    y=-.55+.20*i;p,n=touche(c_,(0,y,1.),(0,0,-1))
    if p is not None:eclat(p,(0,.85,1),.23*(1-abs(i-3)*.075),.045,'verre' if i%2 else 'verreclair',5,plat=.45)
# dard : trois lames au bout de la queue
for a,l in((0,.62),(38,.40),(-38,.40)):eclat((0,3.05,.19),(sin(rad(a)),cos(rad(a)),.20),l,.060,'verreclair' if a==0 else 'verre',5,'dard',.2,.38)
for s in(1,-1):ball((s*.448,-.925,.087),.046,'noir');ball((s*.468,-.945,.090),.034,'ambre')
JJ=[('corps',-1,(0,0,.02)),('tete',0,(0,-.65,.03)),('queue1',0,(0,1.0,.06)),('queue2',2,(0,1.7,.05)),('queue3',3,(0,2.4,.10))]
for s,q in(('G',1),('D',-1)):b=len(JJ);JJ+=[('aile1'+s,0,(q*.38,0,.05)),('aile2'+s,b,(q*1.10,.05,.28)),('aile3'+s,b+1,(q*1.85,.35,.30)),('aileron'+s,0,(q*.2,.9,.07)),('corne'+s,1,(q*.28,-1.0,-.02))]
