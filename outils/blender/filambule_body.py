# ======== le filambule : un échassier de pierre, qui boit l'eau des citernes à la trompe. Ses pattes sont cannelées comme des colonnes. Avant = -Y, au 1/5,6 de sa taille.
c_=Champ((0,-1.32,-.08),(.50,.90,2.50),.0135)
# --- le corps : court, bossu, ventre lourd qui pend entre les pattes
for y,x,z,h in((-.30,.235,2.02,.215),(-.06,.265,2.00,.225),(.18,.255,2.01,.205),(.38,.205,2.03,.165)):c_.ell((0,y,z),(x,.27,h),.14)
c_.ell((0,-.26,2.17),(.150,.21,.105),.10);c_.ell((0,.02,1.80),(.165,.26,.12),.10);c_.ell((0,.44,2.10),(.12,.15,.09),.08)
# le dos : un creux entre deux bosses, là où un homme peut tenir
c_.ell((0,.10,2.330),(.20,.21,.085),.06,op='-')
# --- l'encolure plongeante et la tête, petite, busquée
c_.cap((0,-.42,2.10),(0,-.68,2.05),.150,.112,.12);c_.ell((0,-.52,1.94),(.085,.17,.11),.09)
c_.ell((0,-.80,2.02),(.108,.155,.104),.07);c_.ell((0,-.90,1.985),(.082,.105,.085),.05);c_.ell((0,-.76,2.115),(.075,.095,.050),.04)
for y,z,rx,ry,rz in((-.80,2.135,.120,.120,.030),(-.70,2.190,.150,.120,.028),(-.60,2.245,.140,.110,.026)):c_.ell((0,y,z),(rx,ry,rz),.022,(-24,0,0))
for x,y,z in((.085,-.62,2.250),(.135,-.70,2.185),(.115,-.80,2.130)):c_.cap((x,y,z),(x*1.35,y+.13,z+.045),.030,.010,.03)
for s in(1,):c_.ell((.092,-.845,2.040),(.030,.036,.030),.02,op='-');c_.cap((.060,-.90,2.090),(.108,-.80,2.095),.020,.024,.03)
# --- la trompe : annelée, elle descend jusqu'à l'eau
TR=[(0,-.965,1.955),(0,-1.045,1.76),(0,-1.075,1.52),(0,-1.075,1.26),(0,-1.065,1.00),(0,-1.05,.74),(0,-1.04,.50),(0,-1.04,.28)]
RT=[.066,.056,.050,.046,.042,.038,.036,.036]
for i in range(7):c_.cap(TR[i],TR[i+1],RT[i],RT[i+1],.03)
c_.ell((0,-1.04,.255),(.050,.050,.032),.03)
for q in(-90,30,150):c_.cap((cos(rad(q))*.03,-1.04+sin(rad(q))*.03,.25),(cos(rad(q))*.085,-1.04+sin(rad(q))*.085,.185),.026,.012,.02);c_.ell((0,-1.04,.215),(.034,.034,.05),.015,op='-')
for i in range(7):
    for k in range(6):
        t=(k+.5)/6;p=[TR[i][q]*(1-t)+TR[i+1][q]*t for q in range(3)];r=RT[i]*(1-t)+RT[i+1]*t;c_.ell(p,(r*1.13,r*1.13,.013),.016)
c_.bruit(.0085,.10,4)
# --- les pattes : cannelées, un tambour au genou, une base sous le pied
A_=[('A',(.165,-.30,1.93),(.215,-.335,1.03),(.235,-.32,.0)),('R',(.160,.32,1.95),(.205,.365,1.05),(.225,.33,.0))]
def au_long(a,b,t):return tuple(a[i]*(1-t)+b[i]*t for i in range(3))
for n,h,g,p in A_:
    c_.ell((h[0]+.02,h[1],h[2]+.02),(.105,.150,.20),.09);c_.cap(h,g,.104,.080,.06);c_.cap(g,(p[0],p[1],.10),.082,.074,.04)
    c_.ell(g,(.112,.112,.060),.022);c_.ell((g[0],g[1],g[2]+.090),(.100,.100,.024),.012);c_.ell((g[0],g[1],g[2]-.090),(.102,.102,.024),.012)
    c_.ell((p[0],p[1],.115),(.100,.100,.028),.014);c_.ell((p[0],p[1],.045),(.138,.142,.048),.025);c_.ell((p[0],p[1],-.035),(.20,.20,.035),.01,op='-')
    for a,b,r0,r1,t0,t1 in((h,g,.104,.080,.26,.84),(g,(p[0],p[1],.10),.082,.074,.15,.90)):
        for k in range(8):
            q=2*pi*(k+.3)/8;u,w=au_long(a,b,t0),au_long(a,b,t1);ra,rb=r0+(r1-r0)*t0,r0+(r1-r0)*t1;c_.cap((u[0]+cos(q)*ra*1.03,u[1]+sin(q)*ra*1.03,u[2]),(w[0]+cos(q)*rb*1.03,w[1]+sin(q)*rb*1.03,w[2]),.021,.019,.010,op='-')
# --- queue courte, qui pend
QE=[(0,.52,2.08),(0,.66,1.96),(0,.72,1.76),(0,.73,1.56)]
for i in range(3):c_.cap(QE[i],QE[i+1],(.060,.040,.028)[i],(.040,.028,.018)[i],.05)
# --- plis du ventre et du cou
for i in range(9):
    y=-.32+.085*i
    for k in range(6):a=-1.25+k*.42;c_.cap((.235*sin(a),y+.015*k,1.985-.275*cos(a)*(1-.10*abs(i-4)/4)),(.235*sin(a+.42),y+.015*(k+1),1.985-.275*cos(a+.42)*(1-.10*abs(i-4)/4)),.0105,.0105,.02,op='-')
for y,z,r in((-.55,2.055,.128),(-.62,2.05,.120),(-.69,2.035,.112)):
    for k in range(12):a=2*pi*k/12;b=a+2*pi/12;c_.cap((r*sin(a),y,z+r*cos(a)),(r*sin(b),y,z+r*cos(b)),.009,.009,.018,op='-')
# croûte de calcaire sur l'échine
q_=random.Random(5)
for _ in range(90):
    y=q_.uniform(-.48,.50);x=q_.gauss(0,.085)
    if abs(x)>.19 or (-.08<y<.26 and abs(x)<.12):continue
    z=2.02+.235*(1-(x/.30)**2)**.5-.10*max(0,abs(y-.02)-.20);c_.ell((x,y,z-.02),(q_.uniform(.018,.044),q_.uniform(.018,.044),q_.uniform(.012,.034)),.02)
c_.bruit(.0026,.034,6)
OS_,GRIS,MOUSSE,BRUN=(.60,.53,.40),(.30,.31,.28),(.13,.26,.14),(.20,.14,.10)
def robe(P,N):
    x,y,z=np.abs(P[:,0]),P[:,1],P[:,2];b=bru(P,.21)*.6+bru(P,.06)*.4;c=mel(np.tile(OS_,(len(P),1)),GRIS,pas_(.45,.80,b)*.65)
    # la teinte de l'eau : verte au pied, une ligne sombre à chaque niveau
    c=mel(c,MOUSSE,pas_(.85,.10,z+(b-.5)*.45)*.85);c=mel(c,BRUN,np.exp(-((z-.36+(b-.5)*.10)/.035)**2)*.55)
    ve=pas_(-.05,-.75,N[:,2])*pas_(1.55,1.75,z);c=mel(c,(.56,.42,.36),ve*.75);dos=pas_(.25,.80,N[:,2]+(b-.5)*.6)*pas_(1.95,2.12,z);c=mel(c,(.33,.37,.24),dos*.70);c=mel(c,MOUSSE,dos*pas_(.52,.68,bru(P+4,.10))*.9)
    # tambours : des joints clairs, comme entre deux pierres
    j=np.abs(np.sin(z*pi/.205));jb=pas_(.14,.02,j)*pas_(1.62,1.50,z)*(np.abs(y)<.60);c=mel(c,(.86,.82,.70),jb*.55)
    for n_,h_,g_,p_ in A_:
        for a_,b_,r0,r1 in((h_,g_,.104,.080),(g_,(p_[0],p_[1],.10),.082,.074)):
            t_=np.clip((z-a_[2])/(b_[2]-a_[2]),-.2,1.2);e_=np.hypot(x-a_[0]-(b_[0]-a_[0])*t_,y-a_[1]-(b_[1]-a_[1])*t_);R_=r0+(r1-r0)*t_;c=mel(c,(.17,.14,.11),pas_(.97,.86,e_/R_)*(t_>.10)*(t_<.95)*(e_<R_*1.3)*.75)
    t=(y<-.93)&(z<1.97);c=np.where(t[:,None],mel(c,(.62,.44,.40),.35+.4*pas_(1.4,.3,z)),c);c=mel(c,(.80,.42,.40),pas_(.34,.24,z)*(y<-.93)*.8)
    v=np.abs(np.sin(y*9+x*5+bru(P,.22)*8));c=mel(c,(.42,.34,.40),pas_(.10,.0,v)*ve*.5);return mel(c,(.14,.11,.10),np.exp(-(((x-.092)/.034)**2+((y+.845)/.040)**2+((z-2.04)/.034)**2)*1.2)*.9)
corps=c_.maille('bras','peau',robe,1,.006)
M['cy']=mat('cy',(.30,1.,.80),emit=1.3);M['oeil']=mat('oeil',(.02,.02,.025),rough=.12)
def cote():
    ball((.090,-.845,2.038),.027,'oeil',(.7,1,1));ball((.108,-.858,2.050),.006,'cy')
    for a,b in(((.118,-.62,2.262),(.62,.90,.42)),((.180,-.585,2.225),(.9,.85,.10)),((.160,-.675,2.170),(1,.8,.1))):eclat(a,b,.10,.022,'corne',6,'corne')
    # points de lumière sous le ventre et le long des pattes
    for i in range(11):
        y=-.36+.075*i;p,n=touche(c_,(.115+.03*sin(i*1.9),y,1.2),(0,0,1))
        if p is not None:place(ball((0,0,0),.0125+.004*(i%3),'cy',(1,1,.5)),p,n)
    # algues et racines qui pendent du ventre et des coudes
    for i,(x,y,z,l) in enumerate(((.17,-.16,1.86,.34),(.20,.02,1.88,.46),(.19,.16,1.88,.28),(.10,.24,1.80,.40),(.09,-.22,1.78,.24),(.12,-.50,1.92,.30),(.06,-.58,1.90,.42),(.215,-.26,1.10,.20),(.205,.44,1.12,.24))):
        d=V((.02*sin(i*2),.03*cos(i*3),-1));p=V((x,y,z));loft([(p+V((0,0,.05)),.013,.007),(p+d*l*.35,.016,.006),(p+d*l*.7+V((.012*sin(i),0,0)),.011,.005),(p+d*l,.003,.003)],'algue','peau',n=5,sub=0);peindre(ROOT[-1],lambda P,N:mel(np.tile((.15,.27,.15),(len(P),1)),(.40,.50,.24),pas_(z-l*.4,z-l,P[:,2])))
sym(cote)
for i,(x,l) in enumerate(((0,.30),(.025,.22),(-.022,.25))):
    p=V((x,.735,1.57));loft([(p,.010,.010),(p+V((x*.5,.015,-l*.5)),.020,.016),(p+V((x,.02,-l)),.004,.004)],'algue','peau',n=6,sub=0);peindre(ROOT[-1],lambda P,N:np.tile((.24,.26,.15),(len(P),1)))
# petites pousses et cristaux sur l'échine
for i in range(16):
    y=-.44+.062*i+RG.uniform(-.02,.02);x=RG.uniform(-.10,.10)
    if -.07<y<.27:x=(1 if x>0 else -1)*RG.uniform(.15,.20)
    p,n=touche(c_,(x,y,2.6),(0,0,-1))
    if p is not None:d=(n+V((RG.uniform(-.4,.4),RG.uniform(-.2,.5),.2))).normalized();eclat(p,d,RG.uniform(.05,.12),RG.uniform(.012,.024),'verre' if i%3 else 'corne',5)
JJ=[('ventre',-1,(0,.06,2.0)),('buste',0,(0,-.20,2.02)),('cou',1,(0,-.44,2.08)),('tete',2,(0,-.70,2.05)),('bassin',0,(0,.28,2.03))]
for i in range(7):JJ.append(('trompe%d'%(i+1),3 if i==0 else 4+i,TR[i]))
for i in range(3):JJ.append(('queue%d'%(i+1),4 if i==0 else 11+i,QE[i]))
for s,q in(('G',1),('D',-1)):
    for (n,h,g,p),par in zip(A_,(1,4)):b=len(JJ);JJ+=[('haut'+n+s,par,(q*h[0],h[1],h[2])),('bas'+n+s,b,(q*g[0],g[1],g[2])),('pied'+n+s,b+1,(q*p[0],p[1],.12))]
def evite(d,base):pass
BOUTS={'tete':(0,-.94,1.99),'cou':(0,-.70,2.05),'ventre':(0,-.20,2.02),'buste':(0,-.44,2.08),'bassin':(0,.50,2.08),'trompe7':TR[7],'queue3':(0,.735,1.28)}
for s,q in(('G',1),('D',-1)):
    for n,h,g,p in A_:BOUTS['pied'+n+s]=(q*p[0],p[1]-.02,.0)
