# suite de aqueduc.py : ce que le temps, les plantes et les Oumé ont laissé dans l'aqueduc. Sur la roche, puis sur la maçonnerie.
SALLE_DE={};PORTEES=dict(mousse=32,champi=50,fougere=58,roseau=70,caillou=46,etagere=62,etagere_b=62,racines=75,liane=85,rocaille=75,stalac=85,stalag=60,jarre=60,jarre_cassee=50,tambour=75,bulbes=60,grande_fougere=105,corail=50,os_crane=45)
_vp=np.concatenate([a for a,_,_,_ in FACES]);_np=np.concatenate([b for _,b,_,_ in FACES]);_o=np.cumsum([0]+[len(a) for a,_,_,_ in FACES]);_fp=np.concatenate([q+o_ for (_,_,q,_),o_ in zip(FACES,_o)]);_sp=np.concatenate([np.full(len(q),s) for _,_,q,s in FACES])
class Sol_:pass
def hauteur(p):
    """vide sous un plafond, en mètres : rien ne doit pendre à hauteur de tête"""
    h=np.full(len(p),30.);
    for t in np.arange(29.,1.,-1.):h=np.where(Cl.v(p-np.array([0,t,0]))>0,t,h)
    return h
def surface(v,f,N,salle):
    s=Sol_();s.v,s.f=v,f;k=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);s.A=np.linalg.norm(k,axis=1)/2;s.n=N[f].mean(1);s.n/=np.linalg.norm(s.n,axis=1,keepdims=True)+1e-9;s.p=v[f].mean(1);s.s=salle
    s.air=-Cl.v(s.p+s.n*1.1);s.mur=-Cl.v(s.p+np.array([0,1.5,0]));s.sol=np.clip((s.n[:,1]-.72)/.2,0,1)*(s.air>.3);s.pied=s.sol*np.clip((2.6-s.mur)/1.4,0,1);s.paroi=(np.abs(s.n[:,1])<.55)*(s.air>.5);s.voute=np.clip((-s.n[:,1]-.45)/.3,0,1)*(s.air>.6);s.haut=hauteur(s.p);return s
RO=surface(v,f,N,np.array(cles)[qui]);MA=surface(_vp,_fp,_np,_sp)
def amas(S,e,k,s=.15):return np.clip(C.bruit(S.p[:,0]+k*17.,S.p[:,1]*.6,S.p[:,2]+k*5.,e,2)*1.6+s,0,1)
PEND=dict(liane=4.1,racines=2.7,stalac=1.8)
def met(S,salle,plante,m,nombre,ech,incline=0.,ecart=0.,enfonce=.04,droit=False,cellule=34.,k=0):
    w=S.A*m*(S.s==salle)*np.where(loin_du_jeu(S.p),1.,0.)
    if w.sum()<.5:print('vide',salle,plante);return
    i=R.choice(len(S.f),nombre,p=w/w.sum());a,b=np.sqrt(R.random(nombre)),R.random(nombre);t0_=S.v[S.f[i]];p=t0_[:,0]*(1-a)[:,None]+t0_[:,1]*(a*(1-b))[:,None]+t0_[:,2]*(a*b)[:,None];n=S.n[i]
    if ecart:
        g=[]
        for j in range(nombre):
            if all((p[j]-p[q])@(p[j]-p[q])>ecart*ecart for q in g[-400:]):g.append(j)
        p,n=p[g],n[g]
    ax=n*incline+np.array([0,1,0.])*(1-incline);ax/=np.linalg.norm(ax,axis=1,keepdims=True)+1e-9;q=R.random(len(p))*6.283;t=np.stack([np.cos(q),0*q,np.sin(q)],1) if not droit else np.cross((0,1.,0),ax)+1e-6;t-=ax*np.sum(t*ax,1)[:,None];t/=np.linalg.norm(t,axis=1)[:,None];b_=np.cross(ax,t);e=R.uniform(*ech,len(p))[:,None]
    if plante in PEND:e=np.minimum(e,np.maximum(.25,(S.haut[i][:len(p)] if not ecart else S.haut[i][g])-2.9)[:,None]/PEND[plante])
    l=Cl.eclaire(p+n*.4,np.tile((0,1.,0),(len(p),1))*.6+n*.4,LAM,ambiant);l=contraste(l/(1+l*.12));T_=np.c_[t*e,ax*e,b_*e,p-ax*enfonce*e,np.clip(l/3,0,1),R.random(len(p))];pre=f'{salle}_{plante}{"r" if S is RO else "p"}{k or ""}'
    for cl in np.unique(np.floor(p[:,[0,2]]/cellule),axis=0):j=np.all(np.floor(p[:,[0,2]]/cellule)==cl,1);c_='%s_%d_%d'%(pre,*[int(a)+20 for a in cl]);SE[c_]=(plante,T_[j]);SALLE_DE[c_]=salle
    print(pre,len(p),end=' ')
# ce qui doit rester libre : objets, machines, disques
JEU=np.array([(-15.2,-64.9,15.2,2.),(-46.5,-63.9,8,2.5),(-106,-49,7,8),(-60,-69.5,-62,6),(-34,-64,-86,10),(-35.5,-60,-55,3.4),(-15.5,-53,-46,3),(-116,-70,-104,3),(-76,-72,-79,2.5),(-81.9,-85.5,-128,3),(-73.8,-69.5,-128,2.4),(-30.6,-38.9,-55,3),(-108,-33.5,33.4,3),(-49.6,-64,-86,3.4),(-58,-75.3,9.8,2)],float)
def loin_du_jeu(p):return np.min(np.linalg.norm(p[:,None]-JEU[None,:,:3],axis=2)-JEU[None,:,3],1)>0
# --- partout : lianes sous les arcs, mousse sur les rebords, pierres au pied des murs
for s_,li,mo,ca,st,ra in(('q1',34,90,34,10,34),('q2',90,150,70,60,60),('q3',46,70,60,46,46),('q4',60,130,60,30,60),('q5',110,170,70,60,40),('q6',30,60,30,0,24),('q7',40,80,46,40,36),('q8',40,90,50,34,46),('q9',30,40,16,0,30),('q10',16,24,14,10,16)):
    met(MA,s_,'liane',MA.voute*amas(MA,5,1,.35),li,(.5,1.6),0,.8,-.04);met(MA,s_,'mousse',MA.pied*amas(MA,4,2,.2),mo//2,(.7,1.5),.6);met(MA,s_,'caillou',MA.pied*amas(MA,4,3,.3),ca,(.35,1.),.6,.6)
    met(RO,s_,'caillou',RO.pied*amas(RO,4,3,.4),ca//2+6,(.6,1.7),.6,.8);met(RO,s_,'mousse',RO.sol*amas(RO,4,2,.3),mo//2+10,(.8,1.7),.6)
    if st:met(RO,s_,'stalac',RO.voute,st,(.9,2.8),0,1.3,-.08)
    met(RO,s_,'racines',RO.voute*amas(RO,6,4,.3),ra,(.9,2.5),0,1.2,-.05);met(RO,s_,'etagere_b' if s_ in('q2','q5','q8') else 'etagere',RO.paroi*amas(RO,6,5,.15),26,(.45,1.2),1.,1.1,.02,True)
# --- à chacun son histoire
met(MA,'q1','jarre',MA.pied*amas(MA,4,6,.4),14,(.6,1.05),.05,.9,.03);met(MA,'q1','jarre_cassee',MA.pied,8,(.6,1.),.2,1.2);met(MA,'q1','tambour',MA.pied,2,(.7,.9),.1,3.,.03);met(MA,'q1','champi',MA.pied,16,(.6,1.3),.4,.8)
met(RO,'q2','rocaille',RO.sol*(RO.p[:,1]<-78),26,(1.2,2.8),.4,2.6,.12);met(RO,'q2','tambour',RO.sol*(RO.p[:,1]<-78),14,(1.4,2.2),.3,4.,.10);met(RO,'q2','grande_fougere',RO.pied*(RO.p[:,1]<-76),16,(1.2,2.4),0,3.,.04);met(RO,'q2','fougere',RO.sol*(RO.p[:,1]<-76)*amas(RO,6,6,.3),70,(1.,2.2),.25,.9);met(MA,'q2','jarre_cassee',MA.pied*(MA.p[:,1]>-66),12,(.6,1.),.2,2.);met(MA,'q2','bulbes',MA.pied*(MA.p[:,1]>-66),12,(.5,1.),.1,2.);met(RO,'q2','bulbes',RO.sol*amas(RO,5,7,.1),20,(1.,2.),.2,1.4);met(MA,'q2','tambour',MA.pied*(MA.p[:,1]>-66),3,(.7,.9),.1,6.,.03)
met(MA,'q3','jarre_cassee',MA.pied,14,(.6,1.1),.2,1.6);met(MA,'q3','tambour',MA.pied,4,(.8,1.2),.1,5.,.03);met(RO,'q3','rocaille',RO.pied,9,(.8,1.7),.4,2.6,.1);met(MA,'q3','jarre',MA.pied*amas(MA,4,6,.2),10,(.7,1.2),.05,1.,.03)
met(RO,'q4','bulbes',RO.sol*amas(RO,5,7,.2),26,(.7,1.5),.2,1.1);met(RO,'q4','fougere',RO.sol*amas(RO,5,6,.2),60,(.8,1.6),.25,.8);met(RO,'q4','rocaille',RO.pied,10,(.6,1.3),.4,2.4,.12)
met(MA,'q5','jarre',MA.pied*(MA.p[:,1]>-74)*amas(MA,4,6,.2),12,(.7,1.2),.05,1.1,.03);met(MA,'q5','jarre_cassee',MA.pied*(MA.p[:,1]>-74),10,(.7,1.1),.2,1.6);met(RO,'q5','tambour',RO.sol,12,(1.,1.7),.2,3.6,.08);met(RO,'q5','corail',RO.sol*amas(RO,4,8,.2),60,(.8,2.),.2,.9);met(RO,'q5','rocaille',RO.pied,12,(1.,2.),.4,2.6,.1);met(MA,'q5','bulbes',MA.pied*(MA.p[:,1]>-74),12,(.5,1.),.1,1.4);met(MA,'q5','etagere_b',MA.paroi*(MA.p[:,1]>-73)*amas(MA,5,9,.1),46,(.4,1.1),1.,1.,.02,True)
met(MA,'q6','jarre',MA.pied*amas(MA,4,6,.3),12,(.7,1.2),.05,1.,.03);met(MA,'q6','jarre_cassee',MA.pied,8,(.6,1.),.2,1.5);met(MA,'q6','tambour',MA.pied,3,(.8,1.),.1,4.,.03);met(MA,'q6','bulbes',MA.pied,12,(.5,1.),.1,1.3);met(MA,'q6','fougere',MA.pied*amas(MA,4,5,.2),24,(.6,1.2),.2,.7)
met(RO,'q7','fougere',RO.sol*amas(RO,5,6,.3),50,(.8,1.7),.25,.8);met(MA,'q7','jarre',MA.pied*amas(MA,4,6,.2),10,(.7,1.2),.05,1.,.03);met(RO,'q7','rocaille',RO.pied,9,(.7,1.6),.4,2.4,.12);met(RO,'q7','tambour',RO.sol,3,(.9,1.3),.2,4.,.08)
met(RO,'q8','bulbes',RO.pied*amas(RO,5,7,.3),30,(.6,1.3),.2,.9);met(RO,'q8','jarre_cassee',RO.pied,10,(.6,1.),.2,1.6);met(RO,'q8','fougere',RO.pied*amas(RO,4,5,.3),50,(.7,1.4),.25,.8);met(RO,'q8','liane',RO.voute,46,(.6,1.5),0,1.1,-.05)
met(MA,'q10','jarre',MA.pied,6,(.8,1.2),.05,1.,.03);met(RO,'q10','bulbes',RO.pied,8,(.6,1.1),.2,1.)
print();_t={n:len(m_[4]) for n,m_ in {**FL.TOUT(),**OB.TOUT()}.items()};_c={}
for n_,(p_,T__) in SE.items():k_=SALLE_DE.get(n_) or '?';_c[k_]=_c.get(k_,0)+len(T__)*_t.get(p_,90)
print('garniture',{k_:v_//1000 for k_,v_ in _c.items()})
