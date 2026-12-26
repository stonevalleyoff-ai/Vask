# ======== la Tympane : salamandre aveugle des grottes, six pattes, un éventail de membranes pour toute oreille. Avant = -Y, à la moitié de sa taille.
c_=Champ((0,-1.60,-.03),(1.02,2.95,.95),.0155)
# --- tronc bas et long, plus large que haut
for y,x,z,h in((-.52,.30,.40,.205),(-.22,.285,.375,.20),(.12,.30,.37,.20),(.46,.275,.365,.185),(.80,.26,.355,.175)):c_.ell((0,y,z),(x,.34,h),.16)
c_.ell((0,-.50,.53),(.19,.27,.155),.12);c_.ell((.13,-.50,.52),(.13,.20,.13),.09);c_.ell((0,.74,.45),(.17,.22,.12),.12);c_.ell((0,.42,.13),(.24,.26,.07),.12,op='-');c_.cap((0,-.55,.40),(0,-.95,.40),.21,.19,.12,((0,0,1),.88))
# --- tête : large, plate, sans yeux ; gueule fendue loin derrière
c_.ell((0,-1.10,.385),(.255,.30,.150),.09);c_.ell((0,-1.33,.350),(.195,.17,.105),.08);c_.ell((0,-1.12,.285),(.215,.29,.085),.07)
c_.ell((0,-1.36,.318),(.34,.36,.017),.012,(4,0,0),'-');c_.ell((0,-1.22,.318),(.165,.24,.040),.02,op='-');c_.ell((.215,-1.02,.300),(.05,.06,.022),.02,op='-')
for i in range(3):c_.cap((.17+.02*i,-1.33+.11*i,.375+.012*i),(.215+.012*i,-1.25+.11*i,.372+.012*i),.012,.012,.03)
c_.ell((.075,-1.480,.395),(.016,.022,.012),.010,op='-')
# le pavillon : un creux au front, où vibre le tympan
c_.ell((0,-1.03,.560),(.150,.155,.095),.05);c_.ell((0,-1.045,.625),(.112,.118,.080),.03,op='-')
# crête charnue d'où part l'éventail
c_.ell((0,-.82,.46),(.235,.085,.205),.08)
# --- pattes : larges, coudes levés sur les côtés comme un lézard
A_=[('A',(.20,-.56,.40),(.50,-.60,.47),(.640,-.74,.10)),('M',(.21,.12,.38),(.53,.10,.46),(.675,.06,.10)),('R',(.19,.80,.37),(.49,.86,.45),(.625,1.02,.10))]
DO=[]
for n,h,co,po in A_:
    c_.ell((h[0]+.04,h[1],h[2]),(.13,.165,.13),.09);c_.cap(h,co,.112,.082,.08);c_.ell((h[0]+.12,h[1],h[2]+.06),(.11,.09,.06),.05);c_.cap(co,po,.082,.054,.03);c_.ell((co[0]+.01,co[1],co[2]+.015),(.070,.070,.055),.035);c_.ell((po[0]+.01,po[1]-.02,.050),(.100,.095,.042),.035)
    for a,l in((-62,.20),(-22,.25),(16,.25),(56,.20)):
        d=(cos(rad(a-28)),-sin(rad(28-a)) if 0 else sin(rad(a-28)));e=(po[0]+.01+d[0]*l,po[1]-.02+d[1]*l);m_=(po[0]+.01+d[0]*l*.55,po[1]-.02+d[1]*l*.55);c_.cap((po[0]+.01+d[0]*.05,po[1]-.02+d[1]*.05,.050),(*m_,.056),.034,.026,.03);c_.cap((*m_,.056),(*e,.026),.026,.024,.02);c_.ell((*e,.022),(.045,.045,.020),.015);DO.append((e,d))
# --- queue longue, comprimée sur les côtés comme une rame
qe=[(0,1.02,.345),(0,1.36,.325),(0,1.72,.290),(0,2.08,.240),(0,2.42,.180),(0,2.72,.125)]
for i in range(5):c_.cap(qe[i],qe[i+1],[.175,.135,.100,.070,.045][i],[.135,.100,.070,.045,.020][i],.08,((1,0,0),.80))
for i in range(14):y=1.05+.115*i;c_.cap((0,y,.50-.022*i),(0,y+.12,.485-.022*i),.030,.028,.05,((1,0,0),.45))
# --- plis des flancs, peau trop grande pour elle
for i in range(11):
    y=-.34+.105*i
    if abs(y-.12)<.09:continue
    for k in range(5):a=.35+k*.32;c_.cap((.315*sin(a)*.99,y+.02*k,.375-.205*cos(a)),(.315*sin(a+.32)*.99,y+.02*k+.02,.375-.205*cos(a+.32)),.011,.011,.022,op='-')
for y,r in((-.66,.21),(-.74,.205)):
    for k in range(9):a=pi*k/9;c_.cap((r*sin(a),y,.40-r*cos(a)),(r*sin(a+.35),y,.40-r*cos(a+.35)),.011,.011,.02,op='-')
q_=random.Random(11)
for _ in range(120):
    # verrues de roche, serrées sur l'échine
    y=q_.uniform(-.72,.95);x=min(.2,abs(q_.gauss(0,.10)));z=.585-.9*x*x-.10*max(0,y-.4);c_.ell((x,y,z-.02),(q_.uniform(.012,.028),)*2+(q_.uniform(.010,.022),),.02)
c_.bruit(.0075,.090,4);c_.bruit(.0030,.034,6)
PALE_,ROSE_,LIL,ENC=(.70,.60,.54),(.68,.30,.31),(.40,.31,.42),(.050,.036,.095)
def robe(P,N):
    x,y,z=np.abs(P[:,0]),P[:,1],P[:,2];b=bru(P,.19)*.6+bru(P,.055)*.4;c=mel(np.tile(PALE_,(len(P),1)),ROSE_,pas_(.42,.74,b)*.55)
    dos=pas_(.0,.62,N[:,2]+(b-.5)*.5)*pas_(.34,.50,z+pas_(.9,2.6,y)*.30);c=mel(c,LIL,dos*.85);t=pas_(.50,.66,bru(P+5,.115));c=mel(c,ENC,dos*t*.95);c=mel(c,(.74,.30,.30),pas_(.42,.68,x)*.55);c=mel(c,ENC,pas_(.55,.70,bru(P+2,.075))*pas_(.25,.45,z)*.45*(1-dos))
    # veines sous la peau
    v=np.abs(np.sin((y*6.5+x*3+bru(P,.24)*7)));c=mel(c,(.30,.16,.42),pas_(.10,.0,v)*(1-dos)*.50);c=mel(c,(.70,.42,.40),pas_(.12,.02,z)*.6)
    lv=np.exp(-((z-.318)/.032)**2)*pas_(-.96,-1.05,y);c=mel(c,(.34,.035,.075),lv*.95);return mel(c,(.62,.22,.26),pas_(-1.36,-1.52,y)*.6)
corps=c_.maille('bras','peau',robe,1,.014)
M['cy']=mat('cy',(.62,.36,1.),emit=1.4);M['holo']=matiere_peinte('holo',rough=.35,coat=.6,bump=.10,ech=30,dirt=.15,spec=.6)
# --- l'éventail : huit rayons, une membrane festonnée. Angle 0 = en haut.
AN=[-128,-92,-56,-20,20,56,92,128];LO=[.60,.80,.94,1.00,1.00,.94,.80,.60];CE=V((0,-.84,.45))
def ray(a,t,l):
    """point de l'éventail : angle, part du rayon ; légère coupe vers l'avant"""
    a=rad(a);r=.16+l*t*.92;return V((sin(a)*r*1.02,CE.y-.02-.16*t**1.6+.05*sin(t*pi),CE.z+cos(a)*r*.92))
nu,nv=84,14;v=[];f=[];UV=[]
for h in(1,-1):
    for i in range(nu+1):
        u=i/nu*7;k=min(6,int(u));w=u-k;a=AN[k]+(AN[k+1]-AN[k])*w;l=LO[k]*(1-w)+LO[k+1]*w;l*=1-.17*sin(w*pi)**.8*(1+.25*sin(k*2.3))+.018*sin(u*21)
        for j in range(nv+1):
            t=j/nv;p=ray(a,t,l);p.y+=h*.004+.055*sin(w*pi)*t*(1-.3*t)+.010*sin(t*19+u*2);v.append(tuple(p));UV.append((u,t,w,k))
n1=(nu+1)*(nv+1)
for i in range(nu):
    for j in range(nv):a=i*(nv+1)+j;b=a+nv+1;f.append((a,b,b+1,a+1));f.append((n1+a,n1+a+1,n1+b+1,n1+b))
for i in range(nu):a=i*(nv+1)+nv;b=a+nv+1;f.append((a,b,n1+b,n1+a))
UV=np.array(UV)
def voile_c(P,N):
    if len(P)!=len(UV):return np.tile((.5,.2,.4),(len(P),1))
    u,t,w,k=UV.T;b=bru(P,.16)*.6+bru(P,.05)*.4;c=mel(np.tile((.30,.10,.27),(len(P),1)),(.80,.34,.46),pas_(.10,.75,t+(b-.5)*.5));c=mel(c,(1.,.66,.52),pas_(.80,1.,t)*.75)
    # ramures : elles partent des rayons et se divisent vers le bord
    e=np.abs(np.sin((w-.5)*(5+t*13)+np.sin(t*9+k)*.55+(b-.5)*2.0));c=mel(c,(.20,.05,.30),pas_(.17,.03,e)*pas_(.05,.25,t)*.75);o_=np.exp(-((t-.52)/.055)**2)+np.exp(-((t-.74)/.035)**2)*.7;return mel(c,(.55,.45,1.),np.clip(o_*(.35+b),0,1)*.75)
voile_=add(mesh(v,f),'cape','holo');peindre(voile_,voile_c)
for a,l in zip(AN,LO):
    ps=[(ray(a,t,l*1.02)+V((0,.014,0)),.036*(1-t)**.8+.009,.030*(1-t)**.8+.008) for t in np.linspace(0,1,9)];loft(ps,'hose','peau',n=8,sub=0);peindre(ROOT[-1],lambda P,N:mel(np.tile((.42,.30,.40),(len(P),1)),(.72,.60,.58),pas_(.5,1.1,np.linalg.norm(P-np.array(CE),axis=1))));e=ray(a,1.02,l*1.02);eclat(e,(e-CE),.085,.013,'corne',5,'griffe')
# le tympan, au fond du pavillon
ball((0,-1.045,.572),.102,'holo',(1,1.05,.16));peindre(ROOT[-1],lambda P,N:mel(np.tile((.95,.62,.60),(len(P),1)),(.45,.22,.75),pas_(.02,.10,np.hypot(P[:,0],P[:,1]+1.045))))
V0,V1,V2=(.055,.018,.130),(.30,.16,.62),(.80,.66,1.)
# --- barbillons autour de la gueule, dents de cristal, griffes
def gueule():
    for i in range(7):
        t=i/6;x=.028+.185*sin(min(1,t*1.1+.05)*pi*.5);y=-1.475+.42*t**1.3
        for h,(o_,l) in enumerate((((x,y,.60),.070),((x*.93,y+.02,.05),.055))):
            p,n=touche(c_,(o_[0]*.93,o_[1]+.015,.318),(0,0,1 if h==0 else -1))
            if p is not None:eclat(p,(.12,-.10,-1 if h==0 else 1),l*(1.15-.5*t)*RG.uniform(.75,1.2),.0125,'verreclair',4,'dent',.35)
    for x,y,z,l,d in((.10,-1.46,.375,.26,(.6,-1,.25)),(.17,-1.36,.355,.22,(1,-.75,-.1)),(.20,-1.25,.295,.17,(1,-.3,-.6))):
        d=V(d).normalized();p=V((x,y,z));loft([(p-d*.02,.017,.017),(p+d*l*.4+V((0,0,.02)),.011,.011),(p+d*l*.8+V((0,0,-.015)),.007,.007),(p+d*l+V((0,0,-.05)),.003,.003)],'barbe','peau',n=6,sub=0);peindre(ROOT[-1],lambda P,N:np.tile((.60,.34,.38),(len(P),1)))
    for e,d in DO:eclat((e[0]+d[0]*.030,e[1]+d[1]*.030,.030),(d[0],d[1],-.18),.060,.0125,'corne',4,'ongle',.3)
sym(gueule)
# --- éclats poussés dans la peau, en grappes ; les gros, eux, sont ajoutés par le jeu
def grappes():
    for y,z,k in((-.46,1,5),(-.06,1,4),(.34,1,5),(.70,1,4),(1.22,1,3)):
        for i in range(k):
            x=.10+.045*i+RG.uniform(-.02,.02);yy=y+RG.uniform(-.09,.09);p,n=touche(c_,(x,yy,1.2),(0,0,-1))
            if p is not None:d=(n+V((RG.uniform(0,.6),RG.uniform(-.1,.5),0))).normalized();eclat(p,d,RG.uniform(.05,.12),RG.uniform(.012,.022),'verreclair' if i%2 else 'verre',5)
    for i in range(9):
        y=-.42+.155*i;p,n=touche(c_,(1.2,y,.36+.03*sin(i*1.7)),(-1,0,0))
        if p is not None:place(ball((0,0,0),.0165,'cy',(1,1,.5)),p,n)
sym(grappes)
JJ=[('ventre',-1,(0,.12,.37)),('buste',0,(0,-.40,.39)),('cou',1,(0,-.72,.40)),('tete',2,(0,-.92,.40)),('machoire',3,(0,-.98,.31)),('bassin',0,(0,.66,.36))]+[('queue%d'%(i+1),5 if i==0 else 5+i,qe[i]) for i in range(5)]
for i,(a,l) in enumerate(zip(AN,LO)):
    s='D' if a<0 else 'G';k=(3-i) if a<0 else (i-4);b=len(JJ);JJ+=[('ev%d%s'%(k+1,s),2,tuple(ray(a,0,l))),('ex%d%s'%(k+1,s),b,tuple(ray(a,.5,l)))]
for s,q in(('G',1),('D',-1)):
    for (n,h,co,po),par in zip(A_,(1,0,5)):b=len(JJ);JJ+=[('haut'+n+s,par,(q*h[0],h[1],h[2])),('bas'+n+s,b,(q*co[0],co[1],co[2])),('pied'+n+s,b+1,(q*po[0],po[1],po[2]))]
# les rayons de l'éventail ne tirent que sur la membrane et leurs propres griffes : les pattes avant passent tout près
EVN=[i for i,j in enumerate(JJ) if j[0][:2] in('ev','ex')];AUT=[i for i,j in enumerate(JJ) if j[0][:2] not in('ev','ex') and j[0] not in('cou','tete')]
def evite(d,base):d[AUT if base in('cape','hose','griffe') else EVN]+=.8
BOUTS={'tete':(0,-1.42,.43),'machoire':(0,-1.42,.27),'cou':(0,-.92,.40),'ventre':(0,-.34,.38),'buste':(0,-.70,.40),'bassin':(0,.98,.35),'queue5':(0,2.75,.12)}
for i,(a,l) in enumerate(zip(AN,LO)):s_='D' if a<0 else 'G';k=(3-i) if a<0 else (i-4);BOUTS['ex%d%s'%(k+1,s_)]=tuple(ray(a,1,l))
