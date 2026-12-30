# suite de chutes.py : ce qui est propre au Défilé de l'ouest : la volée arrêtée, la grande chute figée, les séchoirs, le lointain
PAVE=lambda P:(np.abs(P[:,0]+84)<12.5)&(P[:,2]>0)&(P[:,1]>13.4)&(P[:,1]<15.)      # la corniche des séchoirs est pavée
M_JONC=lambda P:P[:,2]>CHZ+1.5;M_ARBRE=lambda P:(P[:,0]<-52)|(P[:,1]>8);M_SOUCHE=lambda P:P[:,0]<-56;DENSITE=1.
exec(open('outils/canyon_flore.py').read())
# ------------------------------------------------------------------ la volée arrêtée : onze bêtes en plein virage au-dessus du bassin
q=[];vol={k:[] for k in'abc'}
for k in range(11):
    t=k/10.;p=np.array([-106+40*t,37-21*t+2.5*math.sin(t*6),-22+33*t**1.3])+R.uniform(-2.6,2.6,3)*(1,.6,1);av=np.array([40.,-21+15*math.cos(t*6),43*t**.3+1e-3]);av/=np.linalg.norm(av)
    roulis=R.uniform(-.6,.6);cote=np.cross([0,1.,0],av);cote/=np.linalg.norm(cote);haut=np.cross(av,cote);cote,haut=cote*math.cos(roulis)+haut*math.sin(roulis),haut*math.cos(roulis)-cote*math.sin(roulis)
    s=R.uniform(1.,1.5);j=float(soleil(p[None],SOLEIL[None])[0]);lum=(OMBRE_+(PLEIN-OMBRE_)*j)/3.;vol['abc'[k%3]].append(np.concatenate([cote*s,haut*s,av*s,p,lum,[R.random()]]))
VOLEE=[]
for k,T in vol.items():semis('voliers_'+k,'volier_'+k,np.array(T));VOLEE.append('voliers_'+k)
# ------------------------------------------------------------------ l'eau arrêtée : la grande chute, ses éclaboussures, ses perles
fg=Fige();ZB=CH[1]+1.5;PERLES=[];r=np.random.default_rng(14)
def perles(p,nb,etale,taille=(.05,.15)):
    for _ in range(nb):PERLES.append((np.array(p)+r.normal(size=3)*etale,r.uniform(*taille)))
for i in range(8):
    x0=CH[0]-4.1+i*1.17+r.uniform(-.25,.25);z0=CH[1]+r.uniform(-.5,.5);r0=r.uniform(.5,.85);ph=r.uniform(0,6,3);bas=EAU-.4 if i not in(1,4,6) else r.uniform(5,24)
    yy=np.linspace(LEVRE+.5,bas,int((LEVRE-bas)/1.7)+2);P=np.stack([x0+.28*np.sin(yy*.21+ph[0]),yy,z0+1.5*(1-np.exp(-(LEVRE+.5-yy)/7.))],1)
    ra=r0*(1+.35*np.sin(yy*.55+ph[1])+.2*np.sin(yy*1.7+ph[2]))
    if bas>EAU:
        ra=ra*np.clip((yy-bas)/7.,0.02,1)
        for k in range(26):d=k*.34*(1+k*.05);PERLES.append((P[-1]+(r.normal()*.12*k**.5,-d,r.normal()*.1*k**.5),r.uniform(.07,.2)*max(.35,1-k*.03)))
    fg.tube(P,ra,ra*.45,8,i*.37,1.)
    for k in range(10):j=r.integers(2,len(P)-1);PERLES.append((P[j]+(r.choice([-1,1])*(ra[j]+r.uniform(.1,.8)),r.uniform(-1,1),r.uniform(-.3,.6)),r.uniform(.05,.13)))
NF=len(fg.f)                                                            # jusqu'ici : les filets, qu'on ne traverse pas
zz=np.arange(-65.5,CH[1]+.3,2.2);fg.tube(np.stack([zz*0+CH[0],59.2-.10*(zz+66)-2.85,zz],1),3.9,.4,8,0.,3.,(0,1.,0))    # la nappe, avant le saut
for i in range(18):                                                      # la couronne d'éclaboussures, arrêtée en plein jet
    a=r.uniform(-.2,3.34);dr=np.array([math.cos(a),0,max(math.sin(a),-.1)]);p0=np.array([CH[0]+r.uniform(-5,5),EAU-.1,ZB+r.uniform(-.4,.6)]);L=r.uniform(1.5,4.6);H=r.uniform(1.4,3.6);te=r.uniform(.4,.9)
    tt=np.linspace(0,te,7);P=p0+dr*L*tt[:,None]+np.array([0,1.,0])*H*4*(tt*(1-tt))[:,None];fg.tube(P,np.linspace(.2,.05,7),np.linspace(.16,.04,7),5,r.random(),.5,(0,1.,0));perles(P[-1]+dr*.3,5,.3)
for q_ in(3.2,5.,7.2):                                                   # les rides du bassin, figées elles aussi
    a=np.linspace(-.1,3.24,24);fg.tube(np.stack([CH[0]+np.cos(a)*q_*1.25,a*0+EAU+.04,ZB+np.sin(a)*q_],1),.26,.07,5,0.,.3,(0,1.,0))
for _ in range(260):                                                     # l'embrun : des perles qui ne tombent plus
    h=r.exponential(2.2);PERLES.append((np.array([CH[0]+r.normal()*4.2,EAU+.15+h,ZB+abs(r.normal())*2.6-.4]),r.uniform(.04,.12)))
FV=np.array(fg.v);FN=np.array(fg.n);jf=soleil(FV,np.tile(SOLEIL,(len(FV),1)))
FF=sens(FV,FN,fg.f);range_('fige_chute',FV,FN,np.stack([jf,jf*0+1,jf*0+1,jf*0+1],1),np.array(fg.u),FF[:NF]);range_('fige_embruns',FV,FN,np.stack([jf,jf*0+1,jf*0+1,jf*0+1],1),np.array(fg.u),FF[NF:])
o=np.array([(0,1,0),(1,0,0),(0,0,1),(-1,0,0),(0,0,-1),(0,-1,0)],float);range_('perle',o,o,np.ones((6,4)),np.zeros((6,2)),np.array([(0,1,2),(0,2,3),(0,3,4),(0,4,1),(5,2,1),(5,3,2),(5,4,3),(5,1,4)]))
pp=np.array([p for p,_ in PERLES]);ps=np.array([s for _,s in PERLES]);ok=dens(pp)<-.1;pp=pp[ok];ps=ps[ok];jp=soleil(pp,np.tile(SOLEIL,(len(pp),1)))
semis('perles','perle',np.concatenate([np.tile([1.,0,0],(len(pp),1))*ps[:,None],np.tile([0,1.25,0],(len(pp),1))*ps[:,None],np.tile([0,0,1.],(len(pp),1))*ps[:,None],pp,jp[:,None],jp[:,None]*0+1,jp[:,None]*0,jp[:,None]*0],1))
# ------------------------------------------------------------------ les séchoirs des Oumé : poteaux de pierre claire, toiles passées qui bougent encore
ZF=max(paroi(x,12.6) for x in(-93,-88,-82));ZD=min(paroi(x,16.) for x in(-93,-88,-82))        # le bord de la corniche, et son fond
m=FL.M()
SECHOIRS=[]
for k,x in enumerate((-92.5,-87.,-81.5,-76.)):
    z=ZF+1.3+.5*math.sin(k*2.1);H=3.3
    for s in(-1.7,1.7):
        m.tube([(x+s,14.,z),(x+s,14+H,z)],[.11,.085],6,[PIERRE_]*2,[0]*2,[0]*2,True,-1.);m.tube([(x+s,14+H-.5,z),(x+s,14+H-.38,z)],[.105,.105],6,[OR]*2,[0]*2,[0]*2,False,-1.);SECHOIRS.append((x+s,z))
    for h in(H-.12,H-1.2):m.tube([(x-1.95,14+h,z),(x+1.95,14+h,z)],[.04,.04],4,[PIERRE_]*2,[0]*2,[0]*2,True,-1.)
    toile(m,(x+1.55,14+H-.14,z),1.35,2.3+.3*math.sin(k),TOILES[k%4],k*1.3);toile(m,(x-.1,14+H-.14,z),1.4,1.5+.4*math.cos(k*2),TOILES[(k+2)%4],k*2.1+1)
    toile(m,(x+.9,14+H-1.22,z+.02),1.1,1.1,TOILES[(k+1)%4],k*.7+2)
range_('sechoirs',*m.fin())
# ------------------------------------------------------------------ le lointain : des buttes dans la brume, par-dessus le bord ouest
lointain(((-250,-40,34,78,1),(-300,60,45,96,2),(-235,95,26,60,3),(-330,-110,60,120,4),(-390,10,70,105,5),(-218,-115,22,52,6),(-285,150,40,84,7),(-205,30,15,40,8)))
print('semis',{n:sum(c for p,c in SEMES.values() if p==n) for n in PORTEE},'triangles de plantes',sum(TRI[p]*c for p,c in SEMES.values()),'perles',len(pp),'chute',len(fg.f))
