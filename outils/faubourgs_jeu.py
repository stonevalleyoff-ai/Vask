# suite de faubourgs.py : les lanternes, les monuments, les recoins, puis tout ce qui se joue, et la scène.
def pierre_piece(m,co,c,x,z,lx,lz,y0,h,col=PC,trou=None):
    """une petite pièce enterrée : c son centre au sol, x et z ses axes, trou : le côté ouvert (0 : -z)"""
    for i,(a,b,l,p) in enumerate(((x,z,lx,lz),(x,-z,lx,lz),(z,x,lz,lx),(z,-x,lz,lx))):
        o=c-b*p
        for u0,u1,h0,h1 in([(-l,l,0,h)] if trou!=i else [(-l,-trou_l,0,h),(trou_l,l,0,h),(-trou_l,trou_l,2.3,h)]):q=[o+a*u0+UP*h0,o+a*u1+UP*h0,o+a*u1+UP*h1,o+a*u0+UP*h1];VB.quad(m,*q,b,col,FO.PIERRE);co.append(q)
        if trou!=i:FO.bloc(m,o+UP*.12+b*.05,(a,UP,b),(l,.12,.07),PS,FO.PIERRE,.03)
        FO.bloc(m,o+UP*(h-.12)+b*.08,(a,UP,b),(l,.12,.10),PS,FO.PIERRE,.03)
    for y,n,k in((0.,UP,'#4a4f66'),(h,-UP,PO)):q=[c-x*lx-z*lz+UP*y,c+x*lx-z*lz+UP*y,c+x*lx+z*lz+UP*y,c-x*lx+z*lz+UP*y];VB.quad(m,*q,n,k,FO.PIERRE);co.append(q)
def boite_dens(c,x,z,lx,lz,h):
    c=np.array(c,float);return lambda P:(lambda d:np.max(np.stack([np.abs(d@x)-lx,np.abs(d@z)-lz,-d[:,1],d[:,1]-h]),0))(np.asarray(P,float)-c)
def boite_murs(c,x,z,lx,lz,saute=None,pas=1.5):
    L=[]
    for i,(a,b,l,p) in enumerate(((x,z,lx,lz),(x,-z,lx,lz),(z,x,lz,lx),(z,-x,lz,lx))):
        if i==saute:continue
        a=a if np.dot(np.cross(a,UP),b)>0 else -a;k=max(1,int(2*l/pas));L+=[(c-b*p+a*(-l+(j+.5)*2*l/k),a,UP,b,2*l/k) for j in range(k)]
    return L
co=[];SECRETS={}
# ------------------------------------------------------------------ sous le quai : la chambre du passeur d'eau
N3,U3=V(nN[0],0,nN[1]),V(uN[0],0,uN[1]);FY=VP.CANAL_F;cN=V(pN[0],FY,pN[1])+N3*4.0;mq=ha.MAILLES.setdefault('maison_quai',FO.M());trou_l=1.1
pierre_piece(mq,co,cN,U3,N3,2.3,2.3,FY,2.6,PC,0)
for s in(-1,1):q=[V(pN[0],FY,pN[1])+U3*s*1.1,cN-N3*2.3+U3*s*1.1];q=[q[0],q[1],q[1]+UP*2.3,q[0]+UP*2.3];VB.quad(mq,*q,-U3*s,PS,FO.PIERRE);co.append(q)
q=[V(pN[0],FY,pN[1])-U3*1.1,V(pN[0],FY,pN[1])+U3*1.1,cN-N3*2.3+U3*1.1,cN-N3*2.3-U3*1.1];VB.quad(mq,*q,UP,'#3c4560',FO.PIERRE);co.append(q);q=[p+UP*2.3 for p in q];VB.quad(mq,*q,-UP,PO,FO.PIERRE);co.append(q)
R=(V(pN[0],FY,pN[1])-N3*.03,U3,UP,-N3);m=T('quais');[FO.pave(m,R,x,1.15,.18,1.15,.20,'#9a9cb0',PIERRE,.04) for x in(-1.28,1.28)];FO.pave(m,R,0,2.48,1.5,.20,.26,'#9a9cb0',PIERRE,.04);SECRETS['quai']=(cN,U3,N3,2.3,2.3,2.6);LAMPES.append((cN[0],FY+2.,cN[2],1.1,7.))
# ------------------------------------------------------------------ sous le pont cassé : un balcon accroché à la falaise
zB=float(VP.ravin(7.2))+RL;yB=sol1(7.2,zB+1)-3.5;cB=V(7.2,yB,zB-1.5);m=T('pont_casse');FO.bloc(m,cB+V(0,-.2,.9),(X1,UP,Z1),(2.4,.2,2.45),'#6c7490',PIERRE,.05);VM.cube(co,cB+V(0,-.2,.9),X1,Z1,(2.4,.2,2.45));FO.bloc(m,cB+V(1.2,.65,1.5),(X1,UP,Z1),(.8,.65,1.6),'#7a819c',PIERRE,.05);VM.cube(co,cB+V(1.2,.65,1.5),X1,Z1,(.8,.65,1.6))
for s in(-1,1):FO.bloc(m,cB+V(s*1.6,-.9,.7),(X1,UP,FO.unit(V(0,1,1.2))),(.22,.35,1.0),'#4c5878',PIERRE,.05)
garde_=[(cB+V(-2.3,0,1.4),cB+V(-2.3,0,-1.45)),(cB+V(-2.3,0,-1.45),cB+V(2.3,0,-1.45)),(cB+V(2.3,0,-1.45),cB+V(2.3,0,1.4))];[garde(p,q,m,.7,1.3) for p,q in garde_]
SECRETS['balcon']=(cB,)
# ------------------------------------------------------------------ la cour murée : une cour sans rue
murees=[]
for i in{b['ilot'] for b in maisons if b.get('cour') is not None}:
    L=[b for b in maisons if b['ilot']==i];cr=L[0]['cour'];u=unary_union([b['p'].buffer(.55) for b in L]);murees.append((-cr.boundary.difference(u).length+min(0,cr.area-90)*.0,cr.area,i,cr))
murees=[c for c in murees if c[0]>-.6 and c[1]>24];murees.sort(key=lambda c:d2(c[3].centroid.coords[0],(-30,250)));print('cours murées :',[(round(c[1]),pas_(*c[3].centroid.coords[0])) for c in murees[:5]])
cour=murees[0][3];cc=np.array(cour.representative_point().coords[0]) if not cour.contains(cour.centroid) else np.array(cour.centroid.coords[0]);cc=V(cc[0],sol1(*cc),cc[1]);SECRETS['cour']=(cc,)
m=de_pres(cc);VM.tour(m,cc,[(1.5,0),(1.5,.45),(1.35,.5),(1.3,.35),(0,.34)],'#8b8ea2',PIERRE,18);VM.tour(m,cc+UP*.36,[(1.3,0),(0,.01)],'#2a5a86',MAT,18);VM.tour(m,cc,[(.3,0),(.2,.9),(.6,1.1),(.62,1.2),(.1,1.2),(.08,1.7),(0,1.9)],'#a7a9bc',PIERRE,12);VM.cube(co,cc+UP*.24,X1,Z1,(1.2,.24,1.2))
for k in range(9):a=k*.698;P=[cc+UP*1.72+V(math.cos(a),0,math.sin(a))*r*.95+UP*(.55*math.sin(r*3.1)-r*.95) for r in np.linspace(.05,1.1,7)];FO.tube(m,P,[.02,.03,.03,.028,.024,.03,.05],'#9fd0e8',LUEUR if k%3==0 else MAT,5,False)          # le jet d'eau, arrêté
g=np.random.default_rng(3)
for k in range(5):a=k*1.2566+.4;q=np.array([cc[0],cc[2]])+np.array([math.cos(a),math.sin(a)])*2.5;cour.buffer(-.6).contains(Point(*q)) and [VM.arbre,VM.banc][k%2](m,co,V(q[0],sol1(*q),q[1]),-a-PI/2,g)
bL=min((b for b in maisons if b['ilot']==murees[0][2] and b['toit'] not in('dome','voute')),key=lambda b:b['H']);kL=max((i for i in range(len(bL['P'])) if cour.buffer(.3).contains(Point(*((bL['P'][i]+bL['ar'][0][i])/2+bL['ar'][3][i]*.8)))),key=lambda i:bL['ar'][2][i]);pL=(bL['P'][kL]+bL['ar'][0][kL])/2+bL['ar'][3][kL]*.75;eL=V(bL['ar'][1][kL][0],0,bL['ar'][1][kL][1]);zL=V(bL['ar'][3][kL][0],0,bL['ar'][3][kL][1])
for w,h,o in((.9,.95,-.75),(.75,1.95,.8)):FO.bloc(m,V(pL[0],sol1(*pL)+h/2,pL[1])+eL*o,(eL,UP,zL),(w,h/2,.6),'#6e4d3c',MAT,.03);FO.bloc(m,V(pL[0],sol1(*pL)+h-.06,pL[1])+eL*o,(eL,UP,zL),(w+.03,.06,.63),'#8a6448',MAT,.02);VM.cube(co,V(pL[0],sol1(*pL)+h/2,pL[1])+eL*o,eL,zL,(w,h/2,.6))
SORTIE=[pL,bL];print('sortie de la cour : toit à',bL['H'])
C.lampe(cc[0],cc[1]+1.6,cc[2],.8,8.)
# ------------------------------------------------------------------ le mât des veilleurs : trop haut pour tout le monde, sauf par un portail
L=sorted([b for b in maisons if b.get('dessus') is not None and b['toit']=='terrasse' and not b['tour'] and not b.get('ouverte') and 6.<b['H']<8.5 and Polygon(b['dessus']).buffer(-2.6).area>3.],key=lambda b:d2(b['c'],(48,262)));bm=L[0];pm=np.array(Polygon(bm['dessus']).buffer(-2.6).representative_point().coords[0]);yt=bm['sol']+bm['H'];cM=V(pm[0],yt,pm[1]);yM2=yt+10.5;print('mât :',pas_(*cM));m=T('mat')
FO.tour(m,H(cM),0,0,[(1.0,0),(1.0,.3),(.7,.5),(.5,2.),(.42,9.),(.8,9.9),(2.5,10.2),(2.55,10.5),(0,10.5)],'#7a819c',PIERRE,14);VM.cube(co,cM+UP*5.,X1,Z1,(.5,5.,.5));co.append(np.array([V(cM[0]+2.5*math.cos(a),yM2,cM[2]+2.5*math.sin(a)) for a in np.linspace(0,2*PI,14,False)]))
for k in range(14):a,e=k*2*PI/14,(k+1)*2*PI/14;p,q=[cM+UP*10.5+V(math.cos(t),0,math.sin(t))*2.42 for t in(a,e)];FO.tube(m,[p+UP*.6,q+UP*.6],.04,OR,NU,5,False);FO.tube(m,[p,p+UP*.6],.03,'#46507a',NU,4,False)
DALLES=[('DalleHaut',cM+UP*(10.5+2.42)+V(0,0,-1.0),(3.2,4.8)),('DalleBas',cM+UP*1.62+V(0,0,1.25),(3.2,3.2))]
for n,p,t in DALLES:
    FO.bloc(m,p-Z1*.31,(X1,UP,Z1),(t[0]/2,t[1]/2,.28),'#d8d2c4',MAT,.04)
    for s in(-1,1):FO.bloc(m,p+X1*s*(t[0]/2+.09)-Z1*.2,(X1,UP,Z1),(.09,t[1]/2+.16,.24),OR,NU,.02);FO.bloc(m,p+UP*s*(t[1]/2+.07)-Z1*.2,(X1,UP,Z1),(t[0]/2+.1,.07,.24),OR,NU,.02)
SECRETS['mat']=(cM+UP*10.5,);C.lampe(cM[0],yM2+1.6,cM[2],.9,7.,True)
# ------------------------------------------------------------------ le timbre du pont de l'est : deux miroirs de bronze, un de chaque côté de la porte
import ville_ricochet as RI;RI.co=co;m=T('pont_est');zq=PE[1]+3.2;qT,qA,qB,qP=V(xe-6.2,yE+1.9,zq+3.2),V(xe-11.3,yE+1.9,zq-1.4),V(xe+5.2,yE+1.9,zq+7.6),V(xe-1.6,yE+1.7,zq+11.)          # du timbre au tireur : le miroir du bord du ravin, celui de la façade d'en face
nm=lambda a,o,b:FO.unit(FO.unit(a-o)+FO.unit(b-o));tE=RI.cachette(m,qT,FO.unit(qA-qT),1.15,.85);RI.bronze(m,qA,nm(qT,qA,qB),1.25,1.15,True);RI.bronze(m,qB,nm(qA,qB,qP),1.25,1.15,True);TIR_EST=[qP,qB]
# ------------------------------------------------------------------ la gare, vue du dehors
xg,zg,_=VP.MONUMENTS['gare'];VO.poser(T);y=sol1(xg,zg)
for k in range(28):a,e=k*2*PI/28,(k+1)*2*PI/28;co.append([V(xg+29*math.cos(a),y-1,zg+29*math.sin(a)),V(xg+29*math.cos(e),y-1,zg+29*math.sin(e)),V(xg+29*math.cos(e),y+12,zg+29*math.sin(e)),V(xg+29*math.cos(a),y+12,zg+29*math.sin(a))])
VO.porche_solide(co,xg,zg-28.9,y)
C.lampe(xg,y+3.4,zg-31.6,1.25,11.,True);C.lampe(xg,y+3.0,zg-35.,.8,9.,False)
C.bati(VO.rond(27.,24,(xg,zg)),y+20)
# ------------------------------------------------------------------ la ville au loin, et son sol
n=VZ.loin(T,A,lambda b:id(b) not in ids);json.dump([i for i,b in enumerate(A.B) if id(b) in ids],open('outils/ville_fb.json','w'));print('au loin :',n)
g_=box(-420,-420,440,560).difference(unary_union([quartier.buffer(-.5),plan['fosse'].buffer(.3),canal.buffer(1.),plan['falaise']]))
for i in range(4):
    for j in range(4):VZ.surface(T(f'plaine_{i}{j}'),g_.intersection(box(-420+215*i,-420+245*j,-205+215*i,-175+245*j)),sol,16.,'#454e6c',MAT)
# ------------------------------------------------------------------ les lanternes
lanternes=[];pris=[]
def essayer(p,e):
    if any(math.hypot(p[0]-q[0],p[2]-q[2])<e for q in pris):return False
    pris.append(p);return True
rg=np.random.default_rng(5);ordre=list(maisons+voisines);rg.shuffle(ordre)
for b in ordre:
    Q,d,l,nn=b['ar'];ca_,ru=A.murs(b);cand=[i for i in range(len(l)) if ru[i] and l[i]>2.4 and ca_[i]<b['sol']+3]
    for i in sorted(cand,key=lambda i:-l[i])[:2]:
        for s in(.16,.84):
            q=b['P'][i]+d[i]*l[i]*s;y=sol1(*q)+2.9;p=V(q[0]+nn[i][0]*.68,y,q[1]+nn[i][1]*.68)
            if any(tous.geometries[k].contains(Point(p[0]+nn[i][0]*.4,p[2]+nn[i][1]*.4)) for k in tous.query(Point(p[0],p[2]).buffer(1.))):continue
            if essayer(p,8.6 if b['fb'] else 12.):lanternes.append((p,nn[i],None,(b['fb'],b['ilot'])));break
for x,z,q in VP.PLACES:
    if FB.contains(Point(x,z)):
        for k in range(max(4,int(q*.55))):a=k*2*PI/max(4,int(q*.55))+.4;p=V(x+math.cos(a)*q*.80,0,z+math.sin(a)*q*.80);p[1]=sol1(p[0],p[2])+3.3;essayer(p,4.) and lanternes.append((p,None,p[1]-3.3,None))
for l,e in((q0,1.1),(q1,-1.1)):
    L=l.offset_curve(e)
    for t in np.arange(6.,L.length,15.):x,z=L.interpolate(t).coords[0];p=V(x,sol1(x,z)+3.2,z);not pres_esc(x,z) and essayer(p,7.) and lanternes.append((p,None,p[1]-3.2,None))
for x,z in((XM-3.6,PM[1]+5.4),(XM+3.6,PM[1]+5.4),(xe-3.6,PE[1]+5.4),(xe+3.6,PE[1]+5.4),(-5.4,zc+RL+2.5),(5.4,zc+RL+2.5),(-7,365.5),(7,365.5)):y=sol1(x,z);lanternes.append((V(x,y+3.3,z),None,y,None))
lanternes.append((cB+V(-2.0,1.9,1.2),None,yB,None))
for k in(1,3,5):z,y=f_(k/7);[lanternes.append((V(XM+s*2.75,y+2.6,z),None,y,None)) for s in(-1,1)]
for k,(p,n,pied,il) in enumerate(lanternes):
    if il:a=('' if il[0] else 'v')+str(il[1]);VZ.lanterne(T('pres_'+a),None,p,n);VZ.lanterne(FO.M(),T('mi_'+a),p,n)
    else:c=coin(p);VZ.lanterne(T('presl_'+c),None,p,n,1.15,pied);VZ.lanterne(FO.M(),T('mil_'+c),p,n,1.15,pied);portee['presl_'+c]=(0,52);portee['mil_'+c]=(52,0)
    C.lampe(*p,1.05 if pied is None else 1.15,11.5 if pied is None else 12.5)
for l in lamp:C.lampe(l[0],l[1],l[2],l[3]*1.25,l[4]+1.5)
for p in kios:C.lampe(*p,.8,8.5,True)
for k in YB:C.lampe(TOURS[k][0],YB[k]+2.6,TOURS[k][1],.75,8.,True)
for k,b in DED.items():                                                             # la lumière des maisons ouvertes tombe dans la rue
    i,t=b['trou'];q=b['P'][i]+b['ar'][1][i]*t+b['ar'][3][i]*.8;C.lampe(q[0],b['sol']+1.6,q[1],.9,8.)
print(len(lanternes),'lanternes',round(time.time()-t0,1));C.finir(f'scenes/region/{ZONE}')
# ------------------------------------------------------------------ les pièces qui bougent
p0=V(0,0,0);m=T('piece_cloche');FO.tour(m,H(p0-UP*1.65),0,0,[(.98,0),(1.02,.10),(.86,.34),(.70,.80),(.62,1.20),(.46,1.46),(.16,1.56),(.14,1.66)],'#b88a44',NU,20);FO.tour(m,H(p0-UP*1.65),0,0,[(.94,.02),(.62,.6),(.5,1.2)],'#5a4430',MAT,16);[FO.anneau(m,H(p0-UP*1.65),0,0,r,r+.05,.05,'#e0b868',NU,20,z) for r,z in((.86,.30),(.655,.95))];FO.bloc(m,p0+UP*.06,(X1,UP,Z1),(.85,.12,.14),'#6e4d3c',MAT,.03);FO.tube(m,[p0-UP*.3,p0-UP*1.6],.05,'#5a4a4a',NU,6);FO.tour(m,H(p0-UP*1.82),0,0,[(0,0),(.15,.08),(.15,.2),(0,.28)],'#8a7a5a',NU,9)
RZ=(p0,X1,UP,Z1);m=T('piece_cadran');FO.disque(m,RZ,0,0,1.27,'#ffd488',LUEUR,28,.0);[FO.plaque(m,FO.dep(RZ,math.cos(q*PI/6)*1.06,math.sin(q*PI/6)*1.06,.02,q*PI/6),0,0,.13 if q%3==0 else .09,.04,'#3a3050',MAT,.0) for q in range(12)];FO.anneau(m,RZ,0,0,1.26,1.34,.05,OR,NU,28)
for n,l,w,a in(('heures',.62,.075,1.99),('minutes',1.0,.045,1.02)):m=T('piece_'+n);R=FO.dep(RZ,0,0,.05 if n=='heures' else .08,a);FO.plat(m,R,[(-.18,-w),(l*.75,-w*1.4),(l,0),(l*.75,w*1.4),(-.18,w)],'#2f2848',MAT,.0);FO.disque(m,RZ,0,0,.10,'#2f2848',MAT,10,.09)
m=T('piece_battant');a=np.linspace(-PI/2,PI/2,15);F1=[(0,-2.28)]+[(math.cos(t)*2.28,math.sin(t)*2.28) for t in a]+[(0,2.28)]
for s in(-1,1):
    R=(p0,X1*s,UP,Z1*s);pts=[(x*s,y) for x,y in F1];FO.plat(m,R,pts,'#5d6b92',PIERRE,.16)
    for r0,r1,c_ in((1.95,2.12,OR),(1.25,1.36,OR),(.0,.0,OR)):
        if r1:
            for i in range(12):t0_,t1_=-PI/2+i*PI/12,-PI/2+(i+1)*PI/12;q=[(math.cos(t)*r*s,math.sin(t)*r) for r,t in((r0,t0_),(r1,t0_),(r1,t1_),(r0,t1_))];FO.plat(m,R,q,c_,NU,.19)
    for k in range(5):t=-PI/2+(k+.5)*PI/5;q=FO.dep(R,math.cos(t)*1.65*s,math.sin(t)*1.65,.16);FO.tour(m,q,0,0,[(.17,0),(.15,.06),(0,.08)],'#a9adc4',MAT,10)
    FO.plaque(m,R,.10*s,0,.09,2.2,'#a9adc4',MAT,.0,.17);FO.tour(m,FO.dep(R,.34*s,0,.16),0,0,[(.26,0),(.26,.08),(.15,.12),(.13,.05),(0,.05)],OR,NU,14)
CO1,CO2='#7a5a8a','#c9bda8';m=T('piece_allumeur_corps');FO.tour(m,H(p0+UP*.34),0,0,[(.12,0),(.30,.08),(.36,.26),(.33,.48),(.22,.62),(.14,.66)],'#8a7348',NU,12);FO.tour(m,H(p0+UP*.34),0,0,[(.37,.24),(.385,.30),(.37,.36)],OR,NU,12);FO.disque(m,(p0+V(0,.66,-.335),-X1,UP,-Z1),0,0,.12,'#ffb860',LUEUR,12,.02);FO.anneau(m,(p0+V(0,.66,-.335),-X1,UP,-Z1),0,0,.12,.17,.05,OR,NU,12);[FO.tube(m,[p0+V(-.34,.86,0),p0+V(-.46,.62,.05),p0+V(-.40,.42,-.10)],[.06,.055,.04],'#6a5a48',NU,6)];FO.tour(m,H(p0+V(-.40,.36,-.10)),0,0,[(.07,-.06),(.09,.04),(.05,.10)],OR,NU,8)
for k in range(5):FO.plaque(m,(p0+V(-.16+.08*k,.92,.18),X1,FO.unit(UP+Z1*-.9),FO.unit(Z1+UP*.4)),0,-.25-.03*(k%2),.045,.30,[CO1,FO.ton(CO1,.85)][k%2],MAT,.0)                          # une petite cape
m=T('piece_allumeur_tete');FO.tour(m,H(p0),0,0,[(.10,0),(.21,.06),(.26,.20),(.23,.36),(.12,.46),(0,.49)],'#8a7348',NU,12);FO.tour(m,H(p0+UP*.36),0,0,[(.33,-.02),(.34,.02),(.16,.12),(.10,.30),(0,.36)],CO1,MAT,12)
for s in(-1,1):FO.disque(m,(p0+V(s*.105,.21,-.225),-X1,UP,-Z1),0,0,.055,'#ffd890',LUEUR,10,.025);FO.anneau(m,(p0+V(s*.105,.21,-.225),-X1,UP,-Z1),0,0,.055,.08,.04,OR,NU,10)
m=T('piece_allumeur_bras');FO.tube(m,[p0,p0+V(.08,-.22,-.04),p0+V(.02,-.34,-.22)],[.06,.055,.04],'#6a5a48',NU,6);FO.tube(m,[p0+V(.02,-.85,-.10),p0+V(.02,-.34,-.24),p0+V(.02,1.5,-.42)],.026,'#6e4d3c',MAT,6);FO.tour(m,H(p0+V(.02,1.62,-.43)),0,0,[(.03,-.14),(.08,-.05),(.09,.05),(.05,.15),(0,.2)],'#ffbe6a',LUEUR,8);FO.tour(m,H(p0+V(.02,1.62,-.43)),0,0,[(.10,.12),(.05,.20),(0,.28)],OR,NU,8)
m=T('piece_allumeur_jambe');FO.tube(m,[p0,p0-UP*.34],[.06,.05],'#6a5a48',NU,6);FO.bloc(m,p0+V(0,-.38,-.05),(X1,UP,Z1),(.09,.04,.15),'#8a7348',NU,.03)
# ------------------------------------------------------------------ le solide
coll.append(VB.triangles(co));cd=[]
PANS={}
for k,b in DED.items():PANS[k]=VD.dedans(b,cd,'m_'+k,np.random.default_rng(b['g']))
coll.append(VB.triangles(cd));m=T('solide');Q=np.concatenate(coll);Q=Q[np.isfinite(Q).all(1)];m.add(Q,UP,'#ffffff',0,np.arange(len(Q)).reshape(-1,3),None,None,False)
# ------------------------------------------------------------------ les nœuds du jeu
O=BL.O;tr=BL.tr;P_=lambda p:tuple(round(float(v),3) for v in p);vers=lambda p,q:math.atan2(-(q[0]-p[0]),-(q[2]-p[2]))
def noeud(g,n,p,script,plus='',genre='Node3D',lacet=0.):O.append(f'[node name="{n}" type="{genre}" parent="{g}"]\ntransform = {tr(*P_(p),lacet)}\nscript = ExtResource("{script}")\n{plus}\n')
def repere(n,p,l):O.append(f'[node name="{n}" type="Marker3D" parent="."]\ntransform = {tr(*P_(p),l)}\nmetadata/lacet = {l:.3f}\n')
BL.groupe('Horloges')
for k,n in(('A','l\'horloge du pain'),('B','l\'horloge des lavoirs'),('C','l\'horloge des tisserands')):noeud('Horloges','Horloge'+k,(TOURS[k][0],YB[k],TOURS[k][1]),'horloge',f'cle = "horloge_{k.lower()}"\nnom = "{n}"')
for k,p in enumerate(TOILES):noeud('Horloges',f'Toile{k+1}',p,'toile','rayon = 1.95\nrebond = 7.6','StaticBody3D')
BL.groupe('Ponts');noeud('Ponts','PorteMarche',(XM,yM,PM[1]+3.2),'porte_pont','besoin = 3\nrefus = "Le pont du marché. Trois lampes éteintes au-dessus de la porte, et trois horloges arrêtées dans le quartier."');noeud('Ponts','PorteEst',(xe,yE,PE[1]+3.2),'porte_pont','besoin = 1\ntimbres = [NodePath("../TimbreEst")]\nfait = "pont_est"\nrefus = "Le pont de l\'est. Une seule lampe, éteinte. Et au-dessus du ravin, derrière une niche de pierre, quelque chose en bronze."')
noeud('Ponts','VersLesHauts',(xe,10.6,PE[1]-2*RL-2.4),'passage','taille = Vector3(4.6, 4.4, 1.6)\nvers = "jardins"\ncode = "jt1"\nentree = "faubourgs"');z_=FO.unit(tE[1]);x_=FO.unit(np.cross(UP,z_));O.append(f'[node name="TimbreEst" type="StaticBody3D" parent="Ponts"]\ntransform = {VS.tr3((x_,np.cross(z_,x_),z_),P_(tE[0]))}\nscript = ExtResource("timbre")\nnote = 1.12\nrebonds = 2\n')
noeud('Ponts','VersLeMarche',(XM,10.6,PM[1]-2*RL-2.4),'passage','taille = Vector3(4.6, 4.4, 1.6)\nvers = "marche"\ncode = "mc1"\nentree = "faubourgs"');noeud('Ponts','VersLaGare',(0,2.2,zg-29.7),'passage','taille = Vector3(6.4, 5, 1.6)\nvers = "gare"\ncode = "ga1"\nentree = "faubourgs"')
BL.groupe('Passe');O.append('[node name="GrandPont" type="StaticBody3D" parent="Passe"]\nscript = ExtResource("souvenir_ville")\ndessin = ExtResource("x_passe_pont")\nchoc = ExtResource("x_passe_pont_solide")\n');noeud('Passe','LieuPont',(0,sol1(0,zc+RL+4),zc+RL+4.5),'lieu_memoire','rayon = 9.0\nduree = 15.0\nphrase = "Le grand pont. Toute la ville passait ici."')
for k,(x_,v_) in enumerate(((-2.2,1.7),(.3,2.1),(2.,1.5),(-1.,1.9),(1.2,2.3))):
    ch=[(x_,sol1(0,zc+RL+8),zc+RL+8.+k)]+[(x_,f0(t)[1]+.05,f0(t)[0]) for t in(.0,.25,.5,.75,1.)];par=[[],['On arrive. Non, pas encore. Là, on arrive.'],[],['Vous avez fermé le gaz ?'],['J\'ai oublié quelque chose. Je ne sais plus quoi. Tant pis.']][k];O.append(f'[node name="Passant{k+1}" type="Node3D" parent="Passe"]\ntransform = {tr(*P_(ch[0]))}\nscript = ExtResource("petit_oume")\nchemin = PackedVector3Array({", ".join(f"{c:.2f}" for p in ch for c in p)})\nvitesse = {v_}\n'+(f'paroles = PackedStringArray("{par[0]}")\n' if par else ''))
noeud('Ponts','VersLeCadran',(0,10.6,zc-RL-2.2),'passage','taille = Vector3(8.4, 4.6, 1.8)\nvers = "cadran"\ncode = "cd1"\nentree = "faubourgs"');repere('Arrivee_cadran',(0,sol1(0,zc+RL+6)+.1,zc+RL+6.),PI)
DEPART=(0.,sol1(0,356.5)+.1,356.5);repere('Arrivee_gare',DEPART,0.);repere('Arrivee_marche',(XM,9.1,PM[1]-2*RL+1.5),PI);repere('Arrivee_jardins',(xe,9.1,PE[1]-2*RL+1.5),PI)
BL.groupe('Mat')
for n,p,t in DALLES:noeud('Mat',n,p,'dalle',f'taille = Vector2({t[0]}, {t[1]})','StaticBody3D')
# l'Allumeur : une grande boucle par les avenues
boucle=[(0,340),(-2,318),(-24,308),(-46,293),(-70,284),(-92,276),(-100,240),(-105,214),(-80,198),(-52,214),(-28,222),(-10,240),(4,224),(30,234),(60,238),(82,246),(72,268),(52,279),(28,300),(8,318),(2,336)]
aven=unary_union([LineString(VP._lisser(c)).buffer(w-.7) for c,w in VP.AVENUES if len(c)]+[Point(x,z).buffer(q-1.) for x,z,q in VP.PLACES]).intersection(FB)
import heapq
def chemin(points,pas=1.):
    """le plus court par les avenues, en gardant ses distances avec les tours, les puits et les murs"""
    ob=[Point(*TOURS[k]).buffer(4.6) for k in TOURS]+[Point(-46,300).buffer(2.2),Point(52,286).buffer(2.2),Point(-60,206).buffer(1.9),Point(0,352).buffer(1.9)];lib=aven.difference(unary_union(ob)).difference(unary_union([b['p'].buffer(1.0) for b in maisons]));import shapely;shapely.prepare(lib);xs=np.arange(-118,119,pas);zs_=np.arange(180,372,pas);G=np.stack(np.meshgrid(xs,zs_,indexing='ij'),-1);ok=shapely.contains(lib,shapely.points(G));out=[]
    def pres(p):d=np.where(ok,np.hypot(G[...,0]-p[0],G[...,1]-p[1]),1e9);return np.unravel_index(d.argmin(),d.shape)
    N=[pres(p) for p in points]+[pres(points[0])]
    for a,b in zip(N[:-1],N[1:]):
        D={a:0.};pr={};q=[(0.,a)]
        while q:
            d,u=heapq.heappop(q)
            if u==b:break
            if d>D[u]:continue
            for i in(-1,0,1):
                for j in(-1,0,1):
                    w=(u[0]+i,u[1]+j)
                    if (i or j) and 0<=w[0]<ok.shape[0] and 0<=w[1]<ok.shape[1] and ok[w]:
                        e=d+math.hypot(i,j)
                        if e<D.get(w,1e9):D[w]=e;pr[w]=u;heapq.heappush(q,(e,w))
        if b not in D:print('coupé',points[N.index(a)]);continue
        c=[b]
        while c[-1]!=a:c.append(pr[c[-1]])
        out+=c[::-1][:-1]
    p=np.array([G[i] for i in out]);k=np.ones(7)/7;p=np.stack([np.convolve(np.r_[p[-3:,i],p[:,i],p[:3,i]],k,'valid') for i in(0,1)],1);return p[::3]
RONDE=chemin(boucle);RONDE=np.r_[RONDE,RONDE[:1]];print('ronde :',round(float(np.hypot(*np.diff(RONDE,axis=0).T).sum())),'m')
noeud('.','Allumeur',(0,0,0),'allumeur','ronde = PackedVector3Array('+', '.join(f'{x:.2f}, {sol1(x,z):.2f}, {z:.2f}' for x,z in RONDE)+')\ndepart = 12.0')
noeud('.','PapillonsDeNuit',(0,0,0),'papillons','lanternes = PackedVector3Array('+', '.join(f'{p[0]:.1f}, {p[1]:.1f}, {p[2]:.1f}' for p,_,_,il in lanternes if il is None or il[0])+')','MultiMeshInstance3D')
# ------------------------------------------------------------------ l'habillage des dedans
GARDE=dict(ha.MAILLES)
def extra(ch):
    ha.MAILLES.update(GARDE)
    for k,b in DED.items():
        for (Q,ra),f in zip(VD.meubler(k,b,PANS[k],'m_'+k,np.random.default_rng(b['g']+1)),range(9)):LAMPES.append((Q[0],PANS[k][f][1]-1.15,Q[2],1.15,max(6.,ra+4.)));CENTRES.setdefault(k,[]).append((Q,ra))
    m=ha.MAILLES.setdefault('detail_quai',FO.M());c,x,z,lx,lz,h=SECRETS['quai'];RE=RC.Recoin(boite_dens(c,x,z,lx,lz,h));g=np.random.default_rng(5);VD.garnir(RE,m,boite_murs(c,x,z,lx,lz,0),[lambda m,R,r:VD.lit(m,FO.pt(R,.2,0,.55),math.atan2(R[1][0],R[1][2]),VD.BL_,.95),lambda m,R,r:RE.corde(m,FO.pt(R,0,0,.5),1.2),RE.rayons([VD.fiole,VD.livre,VD.pain],1.3),lambda m,R,r:RE.tonneau(m,FO.pt(R,0,0,.45),.95),RE.m_carte(.7,.5),RE.tenture(VD.BL_,VD.CL,VD.OR,.5,1.3,2.2)],g);RE.tapis(m,c+UP*.02,1.2,[VD.BL_,VD.CL,VD.OR]);RE.tabouret(m,c+x*.5);VD.lampion(m,c+UP*2.1)
    for q in(1,2,3):RE.bougie(m,c-x*1.5+z*(q*.3-.4),1.2)
    m=ha.MAILLES.setdefault('detail_tour_b',FO.M());c=V(TOURS['B'][0],VP.CANAL_F,TOURS['B'][1]);g=np.random.default_rng(6)
    for k in range(11):a=k*.571+.5;p=c+RC.rond(a,4.9);abs(math.sin(a))<.3 and math.cos(a)<0 or [VD.cuve,lambda m,p,r:RE.panier(m,p,1.2),lambda m,p,r:RE.pot(m,p,r,1.6)][k%3](m,p,g)
    for k in range(4):VM.linge(m,c+UP*2.9+RC.rond(.8+k*1.57,5.6),c+UP*2.9+RC.rond(2.2+k*1.57,5.6),g)
    for x,y,z,f,q in LAMPES[:6]:VD.lampion(m,V(x,y+.1,z))
    m=ha.MAILLES['maison_tour_b'];g=np.random.default_rng(61);FY=VP.CANAL_F
    for i in range(16):                                                           # la citerne
        p,q=[c+RC.rond(t,RC_) for t in(a16[i],a16[i+1])];w=(a16[i]+a16[i+1])/2
        if math.cos(w)<-.97:continue
        n=-RC.rond(w,1.);R=((p+q)/2,np.cross(UP,n),UP,n);VD.parement(m,R,1.12,3.3,g);i%3==1 and VD.niche(m,R,g,0.,2.45)
    for k in range(6):                                                            # le tunnel, travée par travée
        x=xq+1.+k*3.3+1.65
        for z,n in((c[2]-1.21,Z1),(c[2]+1.21,-Z1)):R=(V(x,FY,z),np.cross(UP,n),UP,n);VD.parement(m,R,1.40,2.8,g,frise=True);(k+(z>c[2]))%2 and VD.niche(m,R,g,.5*(-1)**k,2.35)
        FO.tube(m,[V(x-1.6,FY+2.66,c[2]-.98),V(x+1.6,FY+2.66,c[2]-.98)],.09,'#8a7348',FO.NU,7);k%2==0 and VM.linge(ha.MAILLES['detail_tour_b'],V(x,FY+2.6,c[2]-1.1),V(x+.3,FY+2.6,c[2]+1.1),g)
    yc=FY+3.3
    for s,ax in((1,0),(-1,0),(1,1),(-1,1)):                                       # le puits : des assises nettes, une bande claire tous les deux mètres, des veilleuses
        e=V(1,0,0) if ax==0 else V(0,0,1);n=-e*s;o=V(c[0],yc,c[2])+e*s*1.3;R=(o,np.cross(UP,n),UP,n);H_=YB['B']-yc
        for j in range(int(H_/2.2)):FO.pave(m,R,0,1.0+j*2.2,1.28,.16,.035,['#c2bcc4','#58a0a8'][j%2],FO.PIERRE,.01);[FO.pave(m,R,x_*.64+(.32 if i_%2 else -.1),1.5+j*2.2+i_*.42,.27,.17,.03,FO.ton('#8f93a8',g.uniform(.80,1.1)),FO.PIERRE,.015) for i_ in range(3) for x_ in(-1,0,1) if g.random()<.72 and abs(x_*.64+(.32 if i_%2 else -.1))<1.0]
        for j in range(3):q=FO.pt(R,.75*(-1)**j,3.4+j*5.6,.08);FO.bloc(m,q-UP*.16,(R[1],UP,R[3]),(.13,.03,.09),OR,FO.NU,.01);FO.tour(m,H(q-UP*.12+n*.03),0,0,[(.04,0),(.075,.08),(.06,.18),(0,.24)],'#ffb45c',FO.LUEUR,7)
CENTRES={};ha.habiller(ZONE,lambda x,z:sol1(x,z),{'':dict(genre='oume',propre=1,dens=0.)},extra)
# ------------------------------------------------------------------ salles, reprises, objets
O.append('[node name="Salles" type="Node3D" parent="."]\n');FD=-24.
def recoin(c,n,Q,r,h,lacet=0.):Q=np.array(Q,float);BL.salle(c,n,(Q[0]-r,Q[0]+r),(Q[1]-.8,Q[1]+h),(Q[2]-r,Q[2]+r),P_(Q+UP*.1),lacet,FD,secret=True)
recoin('fbs1','La chambre du passeur d\'eau',SECRETS['quai'][0],2.6,2.8);recoin('fbs2','Le balcon sous le pont',cB,2.6,3.);recoin('fbs3','La cour sans porte',cc,3.4,4.);recoin('fbs4','Le mât des veilleurs',cM+UP*10.5,2.7,4.)
CO_='Trois horloges sont arrêtées dans le quartier. Fais sonner leurs cloches : le pont du marché attend les trois';YS=(-40,70);se=lambda x,z:(x,sol1(x,z)+.1,z)
BL.salle('fb1','La place de la gare',(-170,170),YS,(312,486),DEPART,0.,FD,CO_);BL.salle('fb3','Le quartier des lavoirs',(-170,-38),YS,(196,312),se(-88.6,262),PI/2,FD,'La porte de la tour est murée. Cherche par le canal');BL.salle('fb4','Le quartier des tisserands',(48,170),YS,(196,312),se(85,243),0.,FD,'Les toiles roses montent jusqu\'à la cloche. Garde Saut appuyé');BL.salle('fb2','Le quartier du pain',(-38,48),YS,(196,312),se(4,248),0.,FD,'Des marches font le tour de la tour');BL.salle('fb5','Le bord du ravin',(-170,170),YS,(96,196),se(0,zc+RL+5),0.,FD,CO_)
O.append('[node name="Reprises" type="Node3D" parent="."]\n')
def reprise(n,p,q,r=6.):O.append(f'[node name="{n}" type="Marker3D" parent="Reprises"]\ntransform = {tr(*P_(np.array(p,float)+UP*.1))}\nmetadata/lacet = {vers(p,q):.3f}\nmetadata/rayon = {r}\n')
S=lambda x,z:(x,sol1(x,z),z);reprise('Gare',S(0,358),(0,0,0),9.);reprise('PontMarche',S(XM,PM[1]+8),(XM,0,0),7.);reprise('PontCasse',S(0,zc+RL+5),(0,0,0),7.);reprise('PontEst',S(xe,PE[1]+8),(xe,0,0),7.);reprise('SurLePont',(XM,f_(.75)[1],f_(.75)[0]),(XM,0,0),9.)
for k,(a,b) in dict(TourPain=((4,245.5),'A'),TourLavoirs=((-88.6,262),'B'),TourTisserands=((85,243),'C')).items():reprise(k,S(*a),(TOURS[b][0],0,TOURS[b][1]),6.)
for k in YB:reprise('Clocher'+k,(TOURS[k][0]+2.3,YB[k],TOURS[k][1]+.3),(TOURS[k][0],0,TOURS[k][1]),5.)
for k,(p,u,n) in enumerate(ESC):reprise(f'Quai{k+1}',S(*(p+n*1.6)),(*(p-n*9),0)[0:1]+(0,(p-n*9)[1]),4.)
hT=DED['tablee'];qT=hT['esc'][0]+np.array([math.cos(hT['esc'][1]+.25),math.sin(hT['esc'][1]+.25)])*2.7;reprise('Toits',(qT[0],hT['sol']+hT['H'],qT[1]),(4,0,236),3.);reprise('Lavoirs',(TOURS['B'][0]-3.6,VP.CANAL_F,TOURS['B'][1]),(TOURS['B'][0],0,TOURS['B'][1]),5.);reprise('Balcon',cB,(7,0,0),2.5);reprise('Mat',cM+UP*10.5+V(0,0,1.2),(0,0,400),2.5)
for i,(x,z,_) in enumerate(VP.PLACES):FB.contains(Point(x,z)) and i and reprise(f'Place{i}',S(x+4.5,z+4.5),(0,0,150),8.)
O.append('[node name="Pirates" type="Node3D" parent="."]\n[node name="Objets" type="Node3D" parent="."]\n')
ce=lambda k,f=0:CENTRES[k][f];pres=lambda k,f,a,d=.0:P_(ce(k,f)[0]+RC.rond(a,max(.3,ce(k,f)[1]-.55-d))+UP*.05)
BL.objet('CarnetTablee',*pres('tablee',0,2.2),7,'Un mot sur la table, traduit : « Le rang sept descend à la troisième cloche. Laissez la soupe, on n\'a droit qu\'à un sac. Non, Ilo, pas la chaise. »')
BL.objet('CarnetEcole',*pres('ecole',0,1.),7,'Le cahier de l\'école : « Aujourd\'hui, on apprend à descendre sans pousser. Ceux qui ont poussé recommenceront demain. » Il n\'y a pas de page pour demain.')
BL.objet('CarnetHorloger',*pres('horloger',1,.6),7,'Notes de l\'horloger : « On m\'a demandé d\'arrêter les trois horloges à la même minute. J\'ai répondu que ça ne se faisait pas. On m\'a répondu que l\'heure ne servait plus à personne. »')
BL.objet('CarnetPasseur',*pres('passeur',1,.8),7,'Le registre du passeur : « Le pont ne s\'ouvre qu\'aux trois cloches. C\'est la règle depuis toujours, à cause des voleurs. » Quelqu\'un a ajouté, d\'une autre main : « Quels voleurs ? »')
BL.objet('CarnetVeilleur',*pres('veilleur',0,2.6),7,'Une page du veilleur : « J\'ai remonté l\'Allumeur avant de partir. Il en a pour une nuit. » Il n\'y a eu qu\'une nuit.')
BL.objet('EclatLavandiere',*pres('lavandiere',0,1.),6,'Éclat de mémoire oumé, au fond d\'une poche, dans le linge.');BL.objet('EclatMusicien',*pres('musicien',1,2.),6,'Éclat de mémoire oumé. Il vibre un peu, comme une corde.')
BL.objet('MotTisserande',*pres('tisserande',1,.5),4,'Un mot oumé, brodé sur un drap : « ensemble ». Il est barré, puis brodé une deuxième fois.')
c,x,z,*_=SECRETS['quai'];BL.objet('EclatQuai',*P_(c+x*1.2+z*.6+UP*.05),6,'Éclat de mémoire oumé, sous un oreiller. Ici, quelqu\'un dormait au ras de l\'eau.')
BL.objet('MotBalcon',*P_(cB+V(-1.3,.05,.3)),4,'Un mot oumé, gravé dans la rambarde : « pas maintenant ». Quelqu\'un est resté longtemps devant ce pont.')
BL.objet('MotCour',*P_(cc+V(1.9,.05,.9)),4,'Un mot oumé, sur la margelle : « revenir ». L\'eau s\'est arrêtée en plein jet.')
BL.objet('ReserveMat',*P_(cM+UP*10.55+V(1.2,0,.6)),0,'Réserve d\'énergie : 20 points de plus, pour toujours. D\'ici, on voit toute la ville. Rien n\'y bouge, sauf une petite lumière, qui fait sa ronde.')
BL.groupe('Indices')
BL.panneau('Indices',4.,sol1(4,247)+1,247.,'Des marches font le tour de la tour. Elles montent jusqu\'à la cloche.',5);BL.panneau('Indices',-91.5,sol1(-92,262)+1,262.,'La porte de la tour est murée. De l\'eau goutte derrière : il y a un passage dessous, côté canal.',4.5);BL.panneau('Indices',84.5,sol1(85,240)+1,240.,'Des toiles roses, tendues de plus en plus haut. Elles tiennent encore.',5)
BL.panneau('Indices',0.,sol1(0,zc+RL+4)+1,zc+RL+4.,'Le grand pont n\'est plus là. Ses pierres se sont arrêtées en tombant.',6);BL.panneau('Indices',xq-4.,VP.CANAL_F+1,262.,'Un tunnel, au ras de l\'eau. Il passe sous les maisons.',5);BL.panneau('Indices',*P_(cM+V(0,1.,5.)),'De la pierre claire en bas, de la pierre claire tout en haut. D\'ici, le plateau la cache : il faut du recul.',4)
S_=''.join(f'[node name="Lampe{i+1}" type="OmniLight3D" parent="."]\ntransform = {tr(*P_((x,y,z)))}\nlight_color = Color(1, 0.76, 0.46, 1)\nlight_energy = {f:.2f}\nomni_range = {q:.1f}\nomni_attenuation = 1.1\ndistance_fade_enabled = true\ndistance_fade_begin = 34.0\ndistance_fade_length = 8.0\nlight_cull_mask = 4294967293\n\n' for i,(x,y,z,f,q) in enumerate(LAMPES))
D=T.ecrire(ZONE+'_ville');EXT=dict(souvenir_ville='souvenir_ville',lieu_memoire='lieu_memoire',petit_oume='petit_oume',timbre='timbre',horloge='horloge_ville',porte_pont='porte_pont',allumeur='allumeur',papillons='papillons',toile='toile_tendue',dalle='dalle_portail',solide='solide')
GX=''.join(f'[ext_resource type="ArrayMesh" path="res://scenes/region/faubourgs/{n}.res" id="x_{n}"]\n' for n in D if n.startswith('passe_'));VS.ecrire(ZONE,'Faubourgs',DEPART,[n for n in D if not n.startswith(('piece_','passe_'))],C.cadre(),EXT,'\nvent = -31.0\nmines_attente = 9999.0\nniveau_eau = %.2f'%(VP.CANAL_F+.62),S_,portee,solides=('solide',),globals_x=GX)
json.dump(dict(TIR_EST=[P_(q) for q in TIR_EST],TOURS=TOURS,YB=YB,MARCHES=MARCHES,TOILES=TOILES,REPOS=REPOS,PORTES={k:[P_(VD.V(*(b['P'][b['trou'][0]]+b['ar'][1][b['trou'][0]]*b['trou'][1]+b['ar'][3][b['trou'][0]]*s)[:1],b['sol'],(b['P'][b['trou'][0]]+b['ar'][1][b['trou'][0]]*b['trou'][1]+b['ar'][3][b['trou'][0]]*s)[1])) for s in(1.4,-1.2)] for k,b in DED.items()},CENTRES={k:[P_(c[0]) for c in v] for k,v in CENTRES.items()},ESC=[[P_(V(p[0],sol1(*p),p[1])),P_(V(u[0],0,u[1])),P_(V(n[0],0,n[1]))] for p,u,n in ESC],SECRETS={k:P_(v[0]) for k,v in SECRETS.items()},PONT=[XM,yM,PM[1]],SORTIE=[P_(V(SORTIE[0][0],sol1(*SORTIE[0])+1.95,SORTIE[0][1])+eL*.8),P_(V(SORTIE[0][0],bL['sol']+bL['H'],SORTIE[0][1])+eL*.8-zL*2.6)],DALLES=[P_(p) for _,p,_ in DALLES],QUAI=[P_(V(pN[0],VP.CANAL_F,pN[1])),P_(N3)],ESCA={k:round(b['esc'][1],4) for k,b in DED.items() if b.get('esc')},HAUTS={k:P_(V(b['esc'][0][0],b['sol']+b['H'],b['esc'][0][1])) for k,b in DED.items() if b.get('esc')}),open(f'/tmp/{ZONE}_reperes.json','w'));print(round(time.time()-t0,1),'s')
