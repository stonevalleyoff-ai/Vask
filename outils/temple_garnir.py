# suite de temple.py : tout ce que les Oumé ont laissé, et ce que mille ans y ont ajouté
SALLE_DE={};PORTEES=dict(mousse=30,champi=44,caillou=42,racines=70,liane=80,rocaille=70,jarre=52,jarre_cassee=44,tambour=70,pot=34,pot_bleu=34,pile=36,table=48,coffre=44,sable=60,dalle_cassee=48,lampe=80,etagere=56,corail=44,bulbes=48)
_vp=np.concatenate([a for a,_,_,_ in FACES]);_np=np.concatenate([b for _,b,_,_ in FACES]);_o=np.cumsum([0]+[len(a) for a,_,_,_ in FACES]);_fp=np.concatenate([q+o_ for (_,_,q,_),o_ in zip(FACES,_o)]);_sp=np.concatenate([np.full(len(q),s) for _,_,q,s in FACES])
class Sol_:pass
def hauteur(p):
    h=np.full(len(p),30.)
    for t in np.arange(29.,1.,-1.):h=np.where(Cl.v(p-np.array([0,t,0]))>0,t,h)
    return h
def surface(v,f,N,salle):
    s=Sol_();s.v,s.f=v,f;k=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);s.A=np.linalg.norm(k,axis=1)/2;s.n=N[f].mean(1);s.n/=np.linalg.norm(s.n,axis=1,keepdims=True)+1e-9;s.p=v[f].mean(1);s.s=salle
    s.air=-Cl.v(s.p+s.n*1.1);s.mur=-Cl.v(s.p+np.array([0,1.5,0]));s.sol=np.clip((s.n[:,1]-.72)/.2,0,1)*(s.air>.3);s.pied=s.sol*np.clip((2.4-s.mur)/1.2,0,1);s.paroi=(np.abs(s.n[:,1])<.55)*(s.air>.5);s.voute=np.clip((-s.n[:,1]-.45)/.3,0,1)*(s.air>.6);s.haut=hauteur(s.p);return s
v_,f_,N_r=MA_['roche_t5'][0],MA_['roche_t5'][4],MA_['roche_t5'][1];RO=surface(v_,f_,N_r,np.full(len(f_),'t5'));MA=surface(_vp,_fp,_np,_sp)
def amas(S,e,k,s=.15):return np.clip(C.bruit(S.p[:,0]+k*17.,S.p[:,1]*.6,S.p[:,2]+k*5.,e,2)*1.6+s,0,1)
def zone(S,x,y,z):return (S.p[:,0]>x[0])&(S.p[:,0]<x[1])&(S.p[:,1]>y[0])&(S.p[:,1]<y[1])&(S.p[:,2]>z[0])&(S.p[:,2]<z[1])
PEND=dict(liane=4.1,racines=2.7)
JEU=np.array([(-127,-72,-104,4.4),(-139.5,-70,-133.6,4),(-131,0,-145,3.4),(-119,10.4,-157,3.4),(-120,-72,-104,4),(-139.5,-72,-124,3),(X4,Y4,Z4,7),(-150,Y4,Z4,3.4),(-129,Y4,Z4,3),(-158,Y4,Z4,3),(-155,Y3,Z3,4.6),(-117.5,Y3,-148,4.4),(-114,Y3,Z3,4),(XG,Y3,ZG_,11.4),(-107,Y3,Z3,4),(-130.8,0,-149,4),(-124,0,-158,3),(-157,0,-112,4),(-138,0,-112,1),(X1,YT,-149,3.4),(X1,Y6,-164.6,3.4),(-122,Y6,Z6,3.4),(-101.6,Y6,Z7,3),(-151,7,-105,2.5),(-154,8,-110,3.5),(-162,-72,-92.6,3),(-172.6,-72,-92.6,3),*[(x,0,-112,3.4) for x in range(-156,-122,4)],*[(X1,0,z,2.6) for z in(-108,-116,-120)],*[(x,Y3,Z3,2.5) for x in PRES],(-139.4,Y4,-158.6,2.4)])
def loin_du_jeu(p):return np.min(np.linalg.norm(p[:,None]-JEU[None,:,:3],axis=2)-JEU[None,:,3],1)>0
def ranger(pre,plante,salle,T_,cellule=34.):
    for cl in np.unique(np.floor(T_[:,[9,11]]/cellule),axis=0):j=np.all(np.floor(T_[:,[9,11]]/cellule)==cl,1);c_='%s_%d_%d'%(pre,*[int(a)+20 for a in cl]);SE[c_]=(plante,T_[j]);SALLE_DE[c_]=salle
LAMS=[(a,b,c,f*(.22 if b==JO else 1),d) for a,b,c,f,d in LAM]                # la grande porte est fermée quand on arrive
def eclairer(p,n):l=Cl.eclaire(p+n*.4,np.tile((0,1.,0),(len(p),1))*.6+n*.4,LAMS,ambiant);l=contraste(l/(1+l*.12));return np.clip(l/3,0,1)
def met_(S,salle,plante,m,nombre,ech,incline=0.,ecart=0.,enfonce=.03,droit=False,k=0):
    w=S.A*m*(S.s==salle)*np.where(loin_du_jeu(S.p),1.,0.)
    if w.sum()<.5:print('vide',salle,plante);return
    i=R.choice(len(S.f),nombre,p=w/w.sum());a,b=np.sqrt(R.random(nombre)),R.random(nombre);t0_=S.v[S.f[i]];p=t0_[:,0]*(1-a)[:,None]+t0_[:,1]*(a*(1-b))[:,None]+t0_[:,2]*(a*b)[:,None];n=S.n[i];h=S.haut[i]
    if ecart:
        g=[]
        for j in range(nombre):
            if all((p[j]-p[q])@(p[j]-p[q])>ecart*ecart for q in g[-400:]):g.append(j)
        p,n,h=p[g],n[g],h[g]
    ax=n*incline+np.array([0,1,0.])*(1-incline);ax/=np.linalg.norm(ax,axis=1,keepdims=True)+1e-9;q=R.random(len(p))*6.283;t=np.stack([np.cos(q),0*q,np.sin(q)],1) if not droit else np.cross((0,1.,0),ax)+1e-6;t-=ax*np.sum(t*ax,1)[:,None];t/=np.linalg.norm(t,axis=1)[:,None];b_=np.cross(ax,t);e=R.uniform(*ech,len(p))[:,None]
    if plante in PEND:e=np.minimum(e,np.maximum(.25,h-2.9)[:,None]/PEND[plante])
    ranger(f'{salle}_{plante}{"r" if S is RO else "p"}{k or ""}',plante,salle,np.c_[t*e,ax*e,b_*e,p-ax*enfonce*e,eclairer(p,n),R.random(len(p))]);print(salle,plante,len(p),end=' ')
def pose(salle,plante,liste,k=''):
    """à la main : (x, y, z, lacet, taille)"""
    a=np.array(liste,float);p=a[:,:3];y=a[:,3];e=a[:,4:5];t=np.stack([np.cos(y),0*y,-np.sin(y)],1);ax=np.tile((0,1.,0),(len(a),1));b_=np.cross(t,ax);ranger(f'{salle}_{plante}_m{k}',plante,salle,np.c_[t*e,ax*e,b_*e,p,eclairer(p+np.array([0,.3,0]),ax),R.random(len(a))])
# ---------------------------------------------------------------- le cellier : des étagères pleines, rangées par quelqu'un de très fier
lots={k:[] for k in('jarre','pot','pot_bleu','jarre_cassee','pile')}
for x in XV:
    for z,s in((-121,1),(-87,-1)):
        if x==-139.5 and z==-121:continue
        for r_,h in enumerate((0.,1.43,2.78,4.13)):
            u=-2.7
            while u<2.7:
                g=R.random();n_,e=('jarre',R.uniform(.52,.66)) if g<.34 and r_ in(0,3) else ('pot',R.uniform(.9,1.25)) if g<.62 else ('pot_bleu',R.uniform(.9,1.2)) if g<.88 else ('pile',.8) if g<.94 else (None,1)
                if n_ and abs(abs(u)-.0)>.28 and abs(abs(u)-3.1)>.3:lots[n_].append((x+u,Y5+h+(.0 if r_ else 0),z+s*R.uniform(.45,.68),R.random()*6.28,e))
                u+=R.uniform(.52,.86)
for n_,l in lots.items():
    if l:pose('t5',n_,l)
met_(MA,'t5','jarre',MA.pied*(MA.p[:,1]<-72.5)*amas(MA,5,6,.4),44,(.8,1.35),.03,1.15,.02);met_(MA,'t5','jarre_cassee',MA.sol*(MA.p[:,1]<-72.5)*amas(MA,6,3,.2),20,(.7,1.15),.2,1.9);met_(MA,'t5','caillou',MA.sol*(MA.p[:,1]<-72.5)*amas(MA,5,4,.3),70,(.35,.95),.6,.8);met_(MA,'t5','racines',MA.voute*amas(MA,8,4,.15),70,(.9,2.3),0,1.4,-.05);met_(MA,'t5','liane',MA.voute*amas(MA,7,1,.1),36,(.6,1.3),0,1.4,-.04)
met_(MA,'t5','mousse',MA.sol*(MA.p[:,1]<-72.5)*amas(MA,6,2,.1),90,(.7,1.5),.6);met_(MA,'t5','champi',MA.pied*(MA.p[:,1]<-72.5)*amas(MA,6,8,.1),40,(.6,1.3),.4,.9);met_(MA,'t5','dalle_cassee',MA.sol*(MA.p[:,1]<-72.5),14,(.8,1.3),.3,3.);met_(MA,'t5','etagere',MA.paroi*amas(MA,6,5,.0),40,(.4,1.),1.,1.4,.02,True);met_(MA,'t5','coffre',MA.pied*(MA.p[:,1]<-72.5),7,(1.,1.5),.0,4.,.0)
met_(RO,'t5','caillou',RO.sol,34,(.5,1.4),.6,.7);met_(RO,'t5','rocaille',RO.pied,9,(.5,1.1),.4,2.,.1);met_(RO,'t5','racines',RO.voute,22,(.6,1.4),0,1.,-.05);met_(RO,'t5','champi',RO.pied*amas(RO,4,8,.4),26,(.6,1.3),.4,.7);met_(RO,'t5','corail',RO.pied*(RO.p[:,2]<-95),16,(.6,1.2),.2,.8)
# ---------------------------------------------------------------- le sanctuaire : des lampes, des offrandes, tout à leur propre gloire
pose('t4','lampe',[(X4+9.0*np.cos(a),Y4,Z4+9.0*np.sin(a),a,1.25) for a in np.arange(8)*np.pi/4+np.pi/8+.20]);print()
met_(MA,'t4','pot_bleu',MA.pied*(MA.p[:,1]<-69.6)*amas(MA,4,3,.4),46,(.8,1.4),.02,.8,.0);met_(MA,'t4','jarre',MA.pied*(MA.p[:,1]<-69.6)*amas(MA,4,6,.1),12,(.7,1.1),.03,1.8,.02);met_(MA,'t4','coffre',MA.pied*(MA.p[:,1]<-69.6),8,(.9,1.3),.0,3.,.0);met_(MA,'t4','pile',MA.pied*(MA.p[:,1]<-69.6),14,(.9,1.3),.0,1.6,.0);met_(MA,'t4','caillou',MA.sol*(MA.p[:,1]<-69.6),26,(.25,.6),.6,1.4);met_(MA,'t4','liane',MA.voute*(MA.p[:,1]<-56),26,(.5,1.),0,1.3,-.04)
met_(MA,'t4','pot',MA.pied*(MA.p[:,2]<-158),12,(.7,1.),.0,.6,.0,k=2);pose('t4','table',[(-141.6,Y4,-163.0,.3,1.)]);pose('t4','lampe',[(-138.0,Y4,-163.4,0,.8)],'b')
met_(MA,'t0','racines',MA.voute,14,(.4,.9),0,.8,-.04);met_(MA,'t0','liane',MA.paroi*(MA.n[:,1]<0),20,(.5,1.),0,1.,-.02)
# ---------------------------------------------------------------- les presses, le gardien, l'escalier
met_(MA,'t3','caillou',MA.sol*amas(MA,6,3,.3),46,(.4,1.2),.6,1.);met_(MA,'t3','rocaille',MA.sol*(MA.p[:,1]<-26),14,(.8,1.7),.4,3.,.1);met_(MA,'t3','dalle_cassee',MA.sol,20,(.8,1.6),.4,2.4);met_(MA,'t3','jarre',MA.pied*(MA.p[:,1]>-17)*amas(MA,4,6,.4),16,(.8,1.2),.03,1.2,.02);met_(MA,'t3','lampe',MA.pied*zone(MA,(-157,-152),(-17,-15),(-150,-136)),3,(1.1,1.3),.0,4.,.0);met_(MA,'t3','lampe',MA.pied*zone(MA,(-121,-114),(-17,-15),(-150,-136)),4,(1.1,1.3),.0,4.,.0,k=2);met_(MA,'t3','liane',MA.voute*amas(MA,6,1,.2),40,(.5,1.2),0,1.3,-.04);met_(MA,'t3','mousse',MA.sol*(MA.p[:,1]<-26),40,(.8,1.6),.6);met_(MA,'t3','champi',MA.sol*(MA.p[:,1]<-26)*amas(MA,5,8,.2),50,(.8,1.8),.3,.8)
pose('t11','lampe',[(XG+12.4*np.cos(a),Y3,ZG_+12.4*np.sin(a),a,1.4) for i_,a in enumerate(np.arange(12)*np.pi/6) if i_!=6]);met_(MA,'t11','dalle_cassee',MA.sol*(np.hypot(MA.p[:,0]-XG,MA.p[:,2]-ZG_)>11.2),16,(.7,1.3),.3,2.);met_(MA,'t11','caillou',MA.sol*(np.hypot(MA.p[:,0]-XG,MA.p[:,2]-ZG_)>10.8),50,(.3,.8),.6,.9);met_(MA,'t11','pot_bleu',MA.pied*amas(MA,4,3,.3),26,(.9,1.4),.02,.9,.0);met_(MA,'t11','jarre_cassee',MA.pied,14,(.7,1.1),.2,1.7);met_(MA,'t11','liane',MA.voute*(MA.p[:,1]<-2),30,(.5,1.),0,1.4,-.04)
met_(MA,'t12','pot',MA.pied*(MA.n[:,1]>.95),10,(.8,1.2),.0,1.2,.0);met_(MA,'t12','caillou',MA.sol,20,(.25,.6),.6,1.)
# ---------------------------------------------------------------- le grand hall : du sable sous la porte, des offrandes, des lampes, des livres à leur gloire
met_(MA,'t1','sable',MA.sol*(MA.p[:,1]<.6)*np.clip((MA.p[:,0]+146)/22,0,1)*np.clip(1.3-np.abs(MA.p[:,2]+112)/9,0,1),60,(.8,2.6),.5,1.2,.05);met_(MA,'t1','sable',MA.pied*(MA.p[:,1]<.6)*(MA.p[:,0]>-146),40,(.8,2.2),.5,1.6,.05,k=2)
pose('t1','lampe',[(x+s*2.6,0,z,0,1.45) for x,s in((-149.6,1),(-130.4,-1)) for z in(-141.,-131.5,-122.)]+[(-155.6,0,z,0,1.4) for z in(-115.6,-108.4)]+[(X1+d,0,-131.4,0,1.5) for d in(-3.6,3.6)]);met_(MA,'t1','pot_bleu',MA.pied*(MA.p[:,1]<.6)*amas(MA,5,3,.4),60,(.9,1.5),.02,.9,.0);met_(MA,'t1','jarre',MA.pied*(MA.p[:,1]<.6)*amas(MA,5,6,.1),24,(.8,1.35),.03,1.8,.02);met_(MA,'t1','pile',MA.pied*amas(MA,5,7,.2),34,(1.,1.5),.0,1.4,.0);met_(MA,'t1','coffre',MA.pied*(MA.p[:,1]<.6),12,(1.1,1.6),.0,3.6,.0);met_(MA,'t1','caillou',MA.sol*amas(MA,6,4,.2),70,(.3,.9),.6,1.2);met_(MA,'t1','dalle_cassee',MA.sol*(MA.p[:,1]<.6)*(MA.p[:,2]>-109),16,(1.,2.),.4,2.);met_(MA,'t1','liane',MA.voute*(MA.p[:,1]<14.8),70,(.8,1.7),0,1.4,-.04);met_(MA,'t1','liane',MA.voute*(MA.p[:,1]>14.8)*amas(MA,8,2,.0),40,(1.,1.8),0,2.,-.04,k=2);met_(MA,'t1','pot',MA.pied*(MA.p[:,1]>9.8)*(MA.p[:,1]<10.8),44,(.9,1.4),.0,1.1,.0);met_(MA,'t1','table',MA.sol*zone(MA,(-157,-149),(9.8,10.8),(-140,-121)),3,(1.,1.2),.0,5.,.0);met_(MA,'t1','table',MA.sol*zone(MA,(-131,-123),(9.8,10.8),(-140,-121)),3,(1.,1.2),.0,5.,.0,k=2)
# ---------------------------------------------------------------- les fresques, le gouffre, les miroirs
pose('t6','lampe',[(x,Y6,Z6+s*5.0,0,1.3) for x in(-150.2,-144.2,-135.8,-129.8) for s in(-1,1)]);met_(MA,'t6','pile',MA.pied*zone(MA,(-157,-123),(10,11),(-163,-151)),26,(1.,1.5),.0,1.4,.0);met_(MA,'t6','pot_bleu',MA.pied*zone(MA,(-157,-123),(10,11),(-163,-151))*amas(MA,4,3,.3),34,(.9,1.4),.0,.9,.0);met_(MA,'t6','coffre',MA.pied*zone(MA,(-157,-123),(10,11),(-163,-151)),6,(1.,1.4),.0,4.,.0);met_(MA,'t6','liane',MA.voute*(MA.p[:,2]<-166),30,(.9,1.8),0,1.4,-.04);met_(MA,'t6','rocaille',MA.sol*(MA.p[:,1]<-6),10,(1.4,2.8),.4,4.,.1);met_(MA,'t6','racines',MA.voute*(MA.p[:,2]<-166),26,(1.,2.4),0,1.6,-.05);met_(MA,'t6','champi',MA.sol*(MA.p[:,1]<-6),40,(1.2,2.6),.4,1.1)
met_(MA,'t7','pot_bleu',MA.pied*(MA.p[:,0]<-111)*amas(MA,4,3,.3),18,(.9,1.3),.0,.9,.0);pose('t7','lampe',[(x,Y6,z,0,1.2) for x in(-118.6,-103.4) for z in(-163.6,-150.4)]);met_(MA,'t7','pile',MA.pied*(MA.p[:,0]<-111),6,(1.,1.3),.0,2.,.0)
print();_t={n:len(m_[4]) for n,m_ in {**FL.TOUT(),**OB.TOUT(),**TO.TOUT()}.items()};_c={}
for n_,(p_,T__) in SE.items():k_=SALLE_DE[n_];_c[k_]=_c.get(k_,0)+len(T__)*_t[p_]
print('garniture',{k_:v_//1000 for k_,v_ in _c.items()})
