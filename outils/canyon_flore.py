# suite de canyon_peau.py : ce qui pousse et ce qui pend, pour toutes les zones du canyon. La zone a déjà posé PAVE(P) (là où rien ne pousse),
# M_JONC, M_ARBRE, M_SOUCHE (où ces plantes ont le droit d'être), DENSITE (1 pour le Défilé), SUSPENDUS et PAS_ (les rochers en l'air).
import grottes_flore as FL
cs=FL.cs
VF,VC,VJ,BOIS=(.10,.26,.08),(.25,.46,.15),(.44,.56,.20),(.36,.24,.16)
OMBRE_,PLEIN=np.array([.46,.55,.76]),np.array([1.06,.97,.80])           # la lumière des plantes : à l'ombre, au soleil
# ------------------------------------------------------------------ modèles
def m_fougere():
    m=FL.M();r=np.random.default_rng(2)
    for i in range(5):a=i*1.257+r.uniform(-.25,.25);m.lame((0,0,0),cs(a),r.uniform(.9,1.5),.15,r.uniform(1.3,1.9),VF,VC,0.,3)
    return m.fin()
def m_herbe():
    m=FL.M();r=np.random.default_rng(3)
    for i in range(4):a=r.uniform(0,6.28);m.lame((r.uniform(-.1,.1),0,r.uniform(-.1,.1)),cs(a),r.uniform(.4,.8),.035,r.uniform(.5,1.1),(.18,.36,.10),VJ,0.,2)
    return m.fin()
def m_coussin():
    m=FL.M();m.tour([(1.,-.05,VF,0),(.92,.20,(.20,.40,.12),0),(.55,.42,VC,0),(.0,.52,(.40,.60,.19),0)],6,0.,.04,-1.);return m.fin()
def m_liane():
    m=FL.M();r=np.random.default_rng(5)
    for i in range(2):
        dx,dz=r.uniform(-.4,.4,2);L=r.uniform(3.4,4.6);P=[(dx*t*.6+.07*math.sin(t*4+i*2),-L*t,dz*t*.6+.07*math.cos(t*3+i)) for t in np.linspace(0,1,8)]
        m.tube(P,[.028,.026,.024,.022,.02,.018,.015,.01],3,[BOIS,(.22,.30,.12),VF,VF,VF,VC,VC,VC],[0]*8,list(np.linspace(0,1,8)**1.3),True)
        for k in(1,3,4,6):
            p=P[k];a=r.uniform(0,6.28);m.lame(p,cs(a),r.uniform(.4,.6),.12,1.5,(.16,.36,.10),VC if k%2 else VJ,0.,2)
    return m.fin()
def m_pendante():
    m=FL.M();r=np.random.default_rng(6)
    for i in range(4):
        dx,dz=r.uniform(-.35,.35,2);L=r.uniform(.7,1.7);m.tube([(dx*.3,0,dz*.3),(dx*.8,-L*.5,dz*.8),(dx,-L,dz)],[.045,.035,.012],3,[VF,VC,VJ],[0,0,0],[0,.4,1.],True)
    return m.fin()
def dome(m,c,r,h,c0,c1,flex=0.):
    o=len(m.v);m.tour([(r*.55,-h*.55,c0,0),(r,-h*.1,c0,0),(r*.86,h*.45,c1,0),(r*.45,h*.85,c1,0),(0.,h,c1,0)],6,flex,.05,-1.)
    for i in range(o,len(m.v)):m.v[i]=tuple(np.array(m.v[i])+np.array(c))
def m_arbuste():
    m=FL.M();T=[(0,0,0),(.12,.7,.05),(-.05,1.5,.18),(.15,2.2,.1)];m.tube(T,[.16,.12,.09,.05],5,[BOIS]*4,[0]*4,[0,0,.05,.1],True,-1.)
    m.tube([(.1,.9,.05),(.7,1.5,-.3),(1.,1.9,-.4)],[.08,.06,.03],4,[BOIS]*3,[0]*3,[0,.05,.1],True,-1.);m.tube([(-.02,1.3,.15),(-.6,1.8,.5)],[.07,.03],4,[BOIS]*2,[0]*2,[.05,.1],True,-1.)
    for c,r,h in(((.15,2.5,.1),1.05,.7),((1.05,2.1,-.45),.8,.55),((-.7,2.,.55),.7,.5),((.2,3.,-.2),.6,.45)):dome(m,c,r,h,VF,(.26,.48,.15),.12)
    return m.fin()
def m_buisson():
    m=FL.M();dome(m,(0,.35,0),.8,.55,VF,(.24,.46,.14),.1);dome(m,(.6,.25,.3),.55,.42,VF,VC,.1);dome(m,(-.45,.22,-.4),.5,.38,(.12,.30,.10),(.34,.52,.18),.1);return m.fin()
def m_souche():
    """bois mort, blanchi : un tronc couché et ses moignons"""
    m=FL.M();G1,G2=(.40,.31,.24),(.52,.42,.32);m.tube([(-1.3,.12,0),(-.5,.2,.08),(.4,.26,-.05),(1.2,.42,.1),(1.7,.75,.2)],[.24,.23,.2,.14,.05],6,[G1,G2,G2,G1,G1],[0]*5,[0]*5,True,-1.)
    m.tube([(.3,.25,-.03),(.5,.7,-.4),(.45,1.05,-.75)],[.09,.06,.02],4,[G1,G2,G2],[0]*3,[0]*3,True,-1.);m.tube([(-.6,.2,.05),(-.85,.55,.45)],[.08,.02],4,[G1,G2],[0]*2,[0]*2,True,-1.);m.tube([(1.1,.4,.1),(1.35,.5,.6),(1.3,.8,.95)],[.06,.04,.01],4,[G1,G2,G2],[0]*3,[0]*3,True,-1.)
    return m.fin()
def m_fleur():
    m=FL.M();r=np.random.default_rng(8)
    for i in range(4):
        x,z=r.uniform(-.25,.25,2);h=r.uniform(.25,.5);m.tube([(x*.4,0,z*.4),(x,h,z)],[.012,.01],3,[VF,VC],[0,0],[0,.8],False);o=len(m.v)
        m.tour([(.0,h+.02,(1.,.9,.5),.2),(.08,h+.045,(.97,.96,.90),.08)],5,.8)
    return m.fin()
def m_jonc():
    m=FL.M();r=np.random.default_rng(9)
    for i in range(5):
        x,z=r.uniform(-.3,.3,2);h=r.uniform(.9,1.8);dx,dz=r.uniform(-.2,.2,2);m.tube([(x,-.3,z),(x+dx*.4,h*.55,z+dz*.4),(x+dx,h,z+dz)],[.024,.02,.012],3,[VF,VC,(.80,.76,.52)],[0]*3,[0,.35,1.])
    return m.fin()
def m_nid():
    m=FL.M();m.tour([(.20,.0,(.30,.20,.13),0),(.44,.06,BOIS,0),(.42,.20,(.50,.36,.22),0),(.30,.24,(.44,.30,.18),0),(.20,.10,(.26,.17,.11),0)],8,0.,.03,-1.)
    for x,z in((.07,.04),(-.08,.03),(0,-.09)):dome(m,(x,.16,z),.075,.09,(.74,.82,.78),(.86,.90,.84))
    return m.fin()
def m_caillou():
    m=FL.M();m.tour([(.0,-.5,(.62,.43,.28),0),(.62,-.38,(.64,.45,.29),0),(.97,-.04,(.70,.50,.32),0),(.84,.30,(.78,.58,.38),0),(.44,.48,(.82,.62,.41),0),(.0,.53,(.82,.62,.41),0)],7,0.,.10,-1.);return m.fin()
def m_volier(haut):
    """bête de falaise, arrêtée en plein vol : corps fuselé, museau en coin, deux ailes de peau tendue, queue en fouet"""
    m=FL.M();DOS,VENTRE,PEAU,PEAU2=(.15,.22,.26),(.76,.68,.52),(.40,.28,.32),(.62,.50,.46)
    m.tube([(0,0,-.55),(0,.02,-.25),(0,.04,.1),(0,.03,.4),(0,-.02,.62),(0,-.05,.78)],[.04,.13,.17,.13,.08,.02],6,[DOS,DOS,DOS,DOS,VENTRE,VENTRE],[0]*6,[0]*6,True)
    m.tube([(0,0,-.55),(0,.05,-1.1),(0,.12,-1.7)],[.035,.02,.006],3,[DOS,DOS,PEAU],[0]*3,[0]*3,True)
    for s in(-1,1):
        m.tube([(s*.05,.1,.42),(s*.12,.2,.22)],[.03,.008],3,[DOS,VENTRE],[0]*2,[0]*2,True)              # deux cornes couchées
        S,E,T1,T2,T3,B=[np.array(p,float) for p in((s*.12,.05,.18),(s*.78,.22+.45*haut,.34),(s*1.55,.08+1.*haut,.02),(s*1.2,.04+.7*haut,-.5),(s*.6,.0+.3*haut,-.58),(s*.12,.0,-.36))]
        i=[m.pt(p,c) for p,c in((S,PEAU),(E,PEAU),(T1,PEAU2),(T2,PEAU2),(T3,PEAU2),(B,PEAU))];m.f+=[(i[0],i[1],i[2]),(i[0],i[2],i[3]),(i[0],i[3],i[4]),(i[0],i[4],i[5])]
        m.tube([S,E,T1],[.035,.028,.008],3,[DOS]*3,[0]*3,[0]*3,True);m.tube([E,T2],[.02,.006],3,[DOS]*2,[0]*2,[0]*2,True);m.tube([E,T3],[.02,.006],3,[DOS]*2,[0]*2,[0]*2,True)
    return m.fin()
MODELES=dict(souche=m_souche(),buisson=m_buisson(),fougere=m_fougere(),herbe=m_herbe(),coussin=m_coussin(),liane=m_liane(),pendante=m_pendante(),arbuste=m_arbuste(),fleur=m_fleur(),jonc=m_jonc(),nid=m_nid(),caillou=m_caillou(),volier_a=m_volier(-.35),volier_b=m_volier(.1),volier_c=m_volier(.55))
for n,(v,nr,c,u,f) in MODELES.items():range_(n,v,nr,c,u,f)
TRI={n:len(m[4]) for n,m in MODELES.items()}
# ------------------------------------------------------------------ semis
def points(nb):
    a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]];ar=np.linalg.norm(np.cross(b-a,c-a),axis=1);i=R.choice(len(F),nb,p=ar/ar.sum());u=R.random(nb);w=R.random(nb);k=u+w>1;u[k]=1-u[k];w[k]=1-w[k]
    bar=np.stack([1-u-w,u,w],1)[:,:,None];P=(V[F[i]]*bar).sum(1);Nn=(N[F[i]]*bar).sum(1);Nn/=np.linalg.norm(Nn,axis=1,keepdims=True);return P,Nn,(COUL[F[i]]*bar).sum(1)
def poses(P,Nn,jour,ech=(.7,1.3),penche=.5,enfonce=.05,large=1.):
    n=len(P);up=np.array([0,1.,0])*(1-penche)+Nn*penche;up/=np.linalg.norm(up,axis=1,keepdims=True);a=R.uniform(0,6.283,n);z0=np.stack([np.cos(a),0*a,np.sin(a)],1)
    x=np.cross(up,z0);x/=np.linalg.norm(x,axis=1,keepdims=True);z=np.cross(x,up);s=R.uniform(*ech,n)[:,None]
    lum=(OMBRE_+(PLEIN-OMBRE_)*np.clip(jour,0,1)[:,None])*R.uniform(.85,1.12,n)[:,None]/3.
    return np.concatenate([x*s*large,up*s,z*s*large,P-up*enfonce,lum,R.random(n)[:,None]],1)
PORTEE=dict(souche=110,buisson=120,herbe=52,fleur=52,caillou=50,coussin=80,fougere=76,jonc=70,pendante=90,liane=150,arbuste=260,nid=60)
SEMES={}
def poser(plante,T,pave=True):
    if not len(T):return
    pas=34. if PORTEE.get(plante,99)<90 else 66.;k=np.stack([(T[:,9]+162)//pas,(T[:,11]+66)//pas],1).astype(int) if pave else np.zeros((len(T),2),int)
    if pave and 'CASE' in globals():k=np.stack([((T[:,9]+180)//CASE[0]).astype(int)*10+((T[:,10]+60)//CASE[1]).astype(int),((T[:,11]+66)//CASE[0]).astype(int)],1)      # une zone haute se découpe aussi par étages
    for a,b in sorted(set(map(tuple,k))):
        q=T[(k[:,0]==a)&(k[:,1]==b)];n=f'{plante}_{a}_{b}' if pave else plante+'s';semis(n,plante,q);SEMES[n]=(plante,len(q))
P,Nn,C=points(int(90000*DENSITE));ny=Nn[:,1];y=P[:,1];jour=C[:,0];vert=C[:,1]+(R.random(len(P))-.5)*.25;hum=humide(P)
dalle=PAVE(P)                                                           # là où c'est pavé, rien ne pousse
sec=(y>EAU+.12)&~dalle&(frais(P)<.2)
def choix(masque,part,maxi):
    maxi=int(maxi*DENSITE);i=np.flatnonzero(masque&(R.random(len(P))<part));return i if len(i)<=maxi else R.choice(i,maxi,False)
for plante,i,kw in(('herbe',choix(sec&(ny>.75)&(vert>.38),.75,1500),dict(ech=(.7,1.5),penche=.3)),
                   ('fougere',choix(sec&(ny>.55)&(vert>.50)&(hum+.25*(1-jour)>.30),.55,650),dict(ech=(.6,1.5),penche=.4)),
                   ('buisson',choix(sec&(ny>.72)&(vert>.40)&((lit(mur0,P)>-9)|(hum>.45)|(y>5)),.30,170),dict(ech=(.6,1.5),penche=.2,enfonce=.1)),
                   ('coussin',choix(sec&(ny>.45)&(vert>.46),.30,440),dict(ech=(.35,1.1),penche=1.,enfonce=.02)),
                   ('fleur',choix(sec&(ny>.8)&(vert>.30)&(vert<.62)&(jour>.5),.5,380),dict(ech=(.8,1.4),penche=.2)),
                   ('jonc',choix((ny>.8)&(y>EAU-.55)&(y<EAU+.2)&M_JONC(P),.9,230),dict(ech=(.7,1.3),penche=.0,enfonce=0.)),
                   ('souche',choix(sec&(ny>.8)&(y<4)&M_SOUCHE(P)&((hum>.5)|(lit(mur0,P)>-8)),.02,24),dict(ech=(.7,1.5),penche=.6,enfonce=.02)),
                   ('arbuste',choix(sec&(ny>.82)&(vert>.34)&((y>5)|(lit(mur0,P)>-7))&M_ARBRE(P),.25,60),dict(ech=(.75,1.5),penche=.0,enfonce=.2)),
                   ('nid',choix(sec&(ny>.86)&(y>11)&(y<50)&globals().get('M_NID',lambda P:np.ones(len(P),bool))(P),.02,16),dict(ech=(.9,1.4),penche=.6,enfonce=.0))):
    poser(plante,poses(P[i],Nn[i],jour[i],**kw))
# les cailloux : par tas, au pied des parois et des gros blocs, jamais semés partout
c_=np.flatnonzero(sec&(ny>.7)&(vert<.40)&(lit(mur0,P)>-7));c_=R.choice(c_,min(46,len(c_)),False);tas=[]
for q in c_:
    for _ in range(int(R.integers(3,9))):d=R.normal(size=2)*1.5;p=P[q]+np.array([d[0],3.,d[1]]);tas.append(p)
tas=np.array(tas);bas=np.array([float(next((h for h in np.arange(0,7,.1) if dens(np.array([p-(0,h,0)]))[0]>0),7.)) for p in tas]);tas=(tas-np.c_[bas*0,bas,bas*0])[bas<6.5];nt=normale(tas);ok=nt[:,1]>.5;tas=tas[ok];nt=nt[ok]
poser('caillou',poses(tas,nt,soleil(tas,nt),ech=(.14,.75),penche=.8,enfonce=.02))
# les lianes pendent du bord des corniches, là où il y a du vide dessous ; les touffes, sous les surplombs
i=np.flatnonzero((ny>-.5)&(ny<.3)&(y>6)&(frais(P)<.2)&(dens(P+Nn*.9+np.array([0,-1.5,0]))<-.4)&(dens(P+Nn*.9+np.array([0,-3.2,0]))<-.5)&(R.random(len(P))<.20))
nl=int(260*globals().get('LIANES',1.));i=i if len(i)<=nl else R.choice(i,nl,False);T=poses(P[i]+Nn[i]*.3,Nn[i],jour[i],ech=(.6,1.35),penche=0.,enfonce=0.);poser('liane',T)
i=choix((ny<-.4)&(y>1.5)&(frais(P)<.2)&globals().get('M_PEND',lambda P:np.ones(len(P),bool))(P),.30,340);poser('pendante',poses(P[i]+Nn[i]*.08,Nn[i],jour[i],ech=(.7,1.6),penche=0.,enfonce=0.))
# les miettes du coup de mine, restées en l'air entre les gros rochers
q=[]
for x,y_,z,r in SUSPENDUS+[(a,b-1.,c,2.) for a,b,c in PAS_]:
    for k in range(5):
        d=R.normal(size=3);d/=np.linalg.norm(d);q.append(np.array([x,y_,z])+d*r*R.uniform(1.25,2.3))
if q:
    q=np.array(q);q=q[dens(q)<-.5];d=R.normal(size=(len(q),3));d/=np.linalg.norm(d,axis=1,keepdims=True)
    poser('caillou',poses(q,d,soleil(q,np.tile(SOLEIL,(len(q),1))),ech=(.15,.6),penche=1.,enfonce=0.),False)
class Fige:
    def __init__(s):s.v=[];s.n=[];s.u=[];s.f=[];s.k=0
    def tube(s,P,ra,rb,nb=8,u0=0.,du=1.,ref=(0,0,1.)):
        P=np.array(P,float);k=len(P);ra=np.broadcast_to(ra,k);rb=np.broadcast_to(rb,k);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
        for i in range(k):
            t=P[min(i+1,k-1)]-P[max(i-1,0)];t/=np.linalg.norm(t);x=np.cross(t,ref);x/=np.linalg.norm(x)+1e-9;y=np.cross(t,x)
            for j in range(nb+1):
                a=6.2832*j/nb;s.v.append(P[i]+x*math.cos(a)*ra[i]+y*math.sin(a)*rb[i]);nn=x*math.cos(a)*rb[i]+y*math.sin(a)*ra[i];s.n.append(nn/(np.linalg.norm(nn)+1e-9));s.u.append((u0+du*j/nb,L[i]/10.))
        for i in range(k-1):
            for j in range(nb):a=s.k+i*(nb+1)+j;s.f+=[(a,a+nb+1,a+1),(a+1,a+nb+1,a+nb+2)]
        s.k+=k*(nb+1)
PIERRE_,OR=(.80,.74,.62),(.84,.62,.24);TOILES=[(1.,.93,.78),(.60,.82,.78),(.52,.58,.84),(1.,1.,.96)]
def toile(m,a,larg,haut,c,ph):
    """un drap pendu par le haut : a = son coin, il s'étend vers -x"""
    o=len(m.v);nx,ny_=4,6
    for j in range(ny_+1):
        for i in range(nx+1):
            t=j/ny_;u=i/nx;bas=haut*(1+.06*math.sin(u*7+ph))*t;m.pt((a[0]-larg*u,a[1]-bas,a[2]+.10*math.sin(u*5+ph+t*3)*t),np.array(c)*(1.06 if (i+int(ph*3))%2 else .92)*(1-.12*t),0.,.9*t**1.4)
    for j in range(ny_):
        for i in range(nx):q=o+j*(nx+1)+i;m.f+=[(q,q+nx+1,q+1),(q+1,q+nx+1,q+nx+2)]
def lointain(buttes):
    """des buttes dans la brume : (x, z, rayon, hauteur, graine)"""
    LV=[];LN=[];LF=[]
    for cx,cz,q_,h,g in buttes:
        rr=np.random.default_rng(g);nb=14;o=len(LV);bos=1+.22*rr.uniform(-1,1,nb);prof=[(1.7,-30),(1.35,h*.18),(1.12,h*.34),(1.08,h*.58),(.95,h*.62),(.92,h*.9),(.72,h*.94),(.6,h)]
        for q,yy_ in prof:
            for j in range(nb):a=6.2832*j/nb;LV.append((cx+math.cos(a)*q_*q*bos[j],yy_,cz+math.sin(a)*q_*q*bos[j]))
        for i in range(len(prof)-1):
            for j in range(nb):a=o+i*nb+j;b=o+i*nb+(j+1)%nb;LF+=[(a,a+nb,b),(b,a+nb,b+nb)]
        c_=len(LV);LV.append((cx,h,cz));LF+=[(o+(len(prof)-1)*nb+j,c_,o+(len(prof)-1)*nb+(j+1)%nb) for j in range(nb)]
    LV=np.array(LV,float);LF=np.array(LF);LN=np.zeros_like(LV);k=np.cross(LV[LF[:,1]]-LV[LF[:,0]],LV[LF[:,2]]-LV[LF[:,0]])
    for i in range(3):np.add.at(LN,LF[:,i],k)
    LN/=np.linalg.norm(LN,axis=1,keepdims=True)+1e-9
    if (LN[:,1]*(LV[:,1]>0)).sum()<0:LN=-LN
    LF=sens(LV,LN,LF)
    range_('roche_loin',LV,LN,np.stack([(LN@SOLEIL>.05)*1.,LN[:,0]*0,LN[:,0]*0+1,LN[:,0]*0],1),np.zeros((len(LV),2)),LF)
