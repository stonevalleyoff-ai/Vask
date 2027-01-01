# suite de archives.py : la lumière, les meubles, les tiroirs, les rayonnages qui roulent, la chambre, puis ce qui se joue, et la scène.
bas_=unary_union([CA,CR,RO,CW,VA,CE,S2_]);S.ombres(unary_union([VE,NE,PG_,S1,ES,bas_]),0.,[(bas_,HB),(ES,-4.),(S1,10.6)]);gm=np.random.default_rng(5)
# ------------------------------------------------------------------ contre les murs
def niche_(m,R,r):VD.niche(m,R,r,0.,1.6)
for i,(p,u,v,n,lg,nom) in enumerate(S.pans):
    q=p-S.O;a,b=q[0],q[2];R=(p,u,UP,n);mm=S.m(a,b,'pan')
    if NE.buffer(.1).contains(Point(a,b)) and not(abs(a)<3.2 and b>8.) and not(a>9.6 and b<-13.9):
        sud=b>9.4
        if not sud or abs(a)>12.2:biblio(mm,R,lg/2,.1,7.0,gm,.38,.62 if i%7==0 else .94,.62)
        if not sud and not(a<-14.9 and -6.9<b<-3.1):biblio(S.m(a,b,'haut'),R,lg/2,YG+.06,YG+5.2,gm,.36,.9,.64)
        if sud and abs(a)<12.2:biblio(mm,R,lg/2,.1,6.2,gm,.36,.9,.62)
    elif VE.buffer(.1).contains(Point(a,b)) and abs(a)>3.9:
        if i%2:biblio(mm,R,lg/2,.1,3.4,gm,.30,.8,.6)
    elif S1.buffer(.1).contains(Point(a,b)) and a<-27.7:biblio(mm,R,lg/2,.1,2.5,gm,.28,.95,.56)
    elif S2_.buffer(.1).contains(Point(a,b)) and a<-27.7:biblio(mm,R,lg/2,1.1 if b<-24.9 else .1,2.5,gm,.28,.95,.56)
# ------------------------------------------------------------------ le vestibule : le comptoir des retards
m=T('meubles_vest');FO.bloc(m,L(2.2,.55,11.2),(X1,UP,Z1),(1.1,.55,.42),BOIS,MAT,.04);FO.bloc(m,L(2.2,1.14,11.2),(X1,UP,Z1),(1.25,.06,.55),BOI3,MAT,.02);VM.cube(co,L(2.2,.6,11.2),X1,Z1,(1.15,.6,.5));FO.tour(m,H(L(1.5,1.2,11.2)),0,0,[(.16,0),(.16,.03),(.05,.06),(.13,.10),(.10,.18),(0,.20)],OR,NU,12);epars(m,L(2.7,1.2,11.2),3,gm,.3)
for k in range(9):FO.bloc(m,L(-2.9+.02*math.sin(k*2),.05+.085*k,10.4),(VM.axes(k*.7)[0],UP,VM.axes(k*.7)[1]),(.24,.04,.17),LIV[k%10],MAT,.01)
FO.plaque(m,(L(0,.012,12.2),X1,-Z1,UP),0,0,1.5,3.6,TAPIS,MAT,.0);[FO.plaque(m,(L(s*1.36,.016,12.2),X1,-Z1,UP),0,0,.05,3.5,OR,NU,.0) for s in(-1,1)]
# ------------------------------------------------------------------ le globe, au milieu des rayons, et le lustre
m=T('globe');pG=L(0,0,-2.5);FO.tour(m,H(pG),0,0,[(1.5,0),(1.5,.2),(1.1,.3),(.9,.7),(1.1,.9)],BOIS,MAT,20);VM.cube(co,pG+UP*.5,X1,Z1,(1.,.5,1.));a=np.linspace(-PI/2,PI/2,13);FO.tour(m,H(pG+UP*3.),0,0,[(1.75*math.cos(t),1.75*math.sin(t)) for t in a],'#2f4f7a',MAT,26);co.extend([np.array([pG+UP*3+V(1.6*math.cos(t)*math.cos(f),1.6*math.sin(f),1.6*math.sin(t)*math.cos(f)) for t in np.arange(10)*PI/5]) for f in(-.7,0,.7,1.2)]);[co.append([pG+UP*y0+V(r0*math.cos(t),0,r0*math.sin(t)),pG+UP*y0+V(r0*math.cos(t+PI/5),0,r0*math.sin(t+PI/5)),pG+UP*y1+V(r1*math.cos(t+PI/5),0,r1*math.sin(t+PI/5)),pG+UP*y1+V(r1*math.cos(t),0,r1*math.sin(t))]) for t in np.arange(10)*PI/5 for y0,r0,y1,r1 in((1.3,.4,2.,1.35),(2.,1.35,3.,1.7),(3.,1.7,4.,1.35))]
for k in range(3):b=FO.unit(V(math.sin(k*1.9),.5+.6*k,math.cos(k*2.3)));x=FO.unit(np.cross(b,V(.3,1,.1)));y=np.cross(b,x);FO.tube(m,[pG+UP*3+(x*math.cos(t)+y*math.sin(t))*(1.98+.12*k) for t in np.linspace(0,2*PI,33)],.045,OR,NU,6,False)
gs=np.random.default_rng(3)
for k in range(46):
    d=FO.unit(V(*gs.normal(size=3)));p=pG+UP*3+d*1.765;x=FO.unit(np.cross(d,V(.2,1,.3)));FO.disque(m,(p,x,np.cross(d,x),d),0,0,gs.uniform(.03,.10) if k%5 else .2,'#ffe2a0',LUEUR,7,.0)
m=T('lustre');pL=L(0,10.6,-1.5)
for r,y in((3.2,0.),(2.0,.9)):FO.anneau(m,(pL+UP*y,X1,Z1,UP),0,0,r-.16,r+.10,.16,OR,NU,40);[FO.plaque(m,(pL+UP*y+V(math.cos(t),0,math.sin(t))*(r+.11),V(-math.sin(t),0,math.cos(t)),UP,V(math.cos(t),0,math.sin(t))),0,.05,.03,.24,'#e0b868',NU,.0) for t in np.arange(12)*PI/6]
for k in range(6):t=k*PI/3;FO.tube(m,[pL+V(3.2*math.cos(t),.1,3.2*math.sin(t)),pL+V(2.*math.cos(t),.95,2.*math.sin(t)),pL+V(0,3.2,0)],.035,BOI2,MAT,5)
# ------------------------------------------------------------------ ce que la Main Noire a fait : des rayons vidés, des caisses, un projecteur
m=T('pillage');rp=np.random.default_rng(6)
for u,v,n_ in((-13.4,-9.,16),(-10.5,-10.,10),(7.5,5.,14),(13.5,3.,18),(-4.5,5.,9),(1.5,-10.,12),(10.5,-4.,9),(-13.6,4.,12),(-7.5,-1.,8),(13.4,-9.,10)):epars(m,L(u,0,v),n_,rp,1.5);feuilles(m,L(u+.5,0,v-.4),n_,rp,2.2)
for u,v,l in((13.9,8.7,.1),(-13.9,-13.,1.5),(-13.9,8.7,PI-.1),(13.9,-13.,-1.5)):VM.caisses(m,co,L(u,0,v),l,rp)
FO.main_noire(m,(L(-7.5,4.9,9.1),-X1,UP,-Z1),0,0,1.3,'#14141c');VB.quad(m,*[L(u,y,9.08) for u,y in((-5.9,6.6),(-9.1,6.6),(-8.9,3.3),(-6.2,3.4))],-Z1,'#a8522c',MAT)
def projecteur(u,y,v,l):
    q=L(u,y,v);d=VM.axes(l)[1];[FO.tube(m,[q+VM.axes(a)[0]*.45,q+UP*1.9],.03,'#5b6470',NU,5) for a in(0,2.1,4.2)];FO.bloc(m,q+UP*2.0,(VM.axes(l)[0],UP,d),(.26,.18,.14),'#2c3550',MAT,.02);FO.disque(m,(q+UP*2.0+d*.15,VM.axes(l)[0],UP,d),0,0,.13,'#fff0c8',LUEUR,12,.02);C.lampe(*(q+UP*2.1+d*1.2),1.1,10.,True)
projecteur(13.2,0,-6.4,-2.2);projecteur(-13.2,0,5.8,2.4);projecteur(13.6,YG,-12.6,-2.4)
for u,v,n_ in((-13.5,-12.5,8),(13.5,7.5,14),(5.,-12.6,9),(-13.4,2.,7)):epars(m,L(u,YG,v),n_,rp,1.);feuilles(m,L(u,YG,v),n_,rp,1.6)
for k,(u,v) in enumerate(((-9.,-12.9),(6.,-12.9),(13.9,-5.),(13.9,2.6))):                                 # des pupitres sur la galerie
    l=0. if k<2 else -PI/2;x,z=VM.axes(l);p=L(u,YG,v);FO.bloc(m,p+UP*.5,(x,UP,z),(.07,.5,.07),BOIS,MAT,.01);FO.bloc(m,p+UP*1.05,(x,FO.unit(UP+z*.0-z*.45),FO.unit(z+UP*.45)),(.38,.03,.26),BOI3,MAT,.01);VM.cube(co,p+UP*.5,x,z,(.3,.5,.25))
# ------------------------------------------------------------------ le puits du catalogue : des tiroirs, des tiroirs, des tiroirs
def tiroirs(m,R,l,y0,y1,r,w=.98,h=.62):
    nx=max(1,int(2*l/w));w=2*l/nx;ny=max(1,int((y1-y0)/h));h=(y1-y0)/ny;VB.quad(m,*[R[0]+R[1]*x+UP*y+R[3]*.02 for x,y in((-l,y0),(l,y0),(l,y1),(-l,y1))],R[3],BOI2,MAT)
    for i in range(nx):
        for j in range(ny):
            x,y=-l+w*(i+.5),y0+h*(j+.5);s=.03+(.34 if r.random()<.05 else 0.);p=R[0]+R[1]*x+UP*y;c=[BOIS,'#714530','#84543a','#6a4434'][int(r.integers(4))];FO.bloc(m,p+R[3]*(s/2+.02),(R[1],UP,R[3]),(w/2-.035,h/2-.03,s/2),c,MAT,.0);FO.plaque(m,(p+R[3]*(s+.03),R[1],UP,R[3]),0,.07,.16,.10,'#d8c8a4',MAT,.0);FO.plaque(m,(p+R[3]*(s+.035),R[1],UP,R[3]),0,-.10,.09,.035,OR,NU,.0)
            if s>.1:VB.quad(m,*[p+R[1]*a+UP*(h/2-.05)+R[3]*b for a,b in((-w/2+.06,.03),(w/2-.06,.03),(w/2-.06,s),(-w/2+.06,s))],UP,'#e0d4b8',MAT)
rt=np.random.default_rng(12)
PO_={('v',-15.6):(-6.3,-3.7,YG,YG+3.4),('u',-12.):(-24.4,-21.6,HB,HB+3.2),('v',-27.5):(-8.,-5.4,10.6,13.5)}                      # les portes, dans chaque mur : de, à, bas, haut
for (a0,a1,fix,ax,nn) in((-27.5,-15.6,-12.,'u',Z1),(-27.5,-15.6,0.,'u',-Z1),(-12.,0.,-27.5,'v',X1),(-12.,0.,-15.6,'v',-X1)):
    po=PO_.get((ax,fix));B_=[a0,a1]+([po[0],po[1]] if po else [])
    for q in np.linspace(a0,a1,5)[1:-1]:all(abs(q-w)>1.2 for w in B_) and not(po and po[0]<q<po[1]) and B_.append(float(q))
    B_=sorted(B_)
    for i,(b0,b1) in enumerate(zip(B_[:-1],B_[1:])):
        c=(b0+b1)/2;p=(c,fix) if ax=='u' else (fix,c);bandes=[(HB+.1,14.-.1)] if not(po and po[0]-.01<b0 and b1<po[1]+.01) else [z for z in((HB+.1,po[2]-.02),(po[3]+.02,13.9)) if z[1]-z[0]>.7]
        for a_,b_ in bandes:
            c_=(a_+b_)/2
            for lo,hi in([(a_,c_),(c_,b_)] if b_-a_>8 else [(a_,b_)]):tiroirs(T(f'tiroirs_{ax}{int(fix)}_{i//2}_{int(lo)//8}'),(L(p[0],0,p[1]),np.cross(UP,nn),UP,nn),(b1-b0)/2-.02,lo,hi,rt)
TIR=[]
def grand_tiroir(u,v,y,nn,l=1.25,pr=1.5):
    """un tiroir géant, ouvert, plein de fiches : on marche dessus"""
    u_=np.cross(UP,nn);p=L(u,y,v)+nn*(pr/2);m=T('tiroirs_ouverts');FO.bloc(m,p-UP*.34,(u_,UP,nn),(l,.30,pr/2),BOIS,MAT,.03);FO.bloc(m,p+nn*(pr/2+.04)-UP*.30,(u_,UP,nn),(l+.08,.40,.05),BOI3,MAT,.03);FO.anneau(m,(p+nn*(pr/2+.10)-UP*.30,u_,UP,nn),0,0,.12,.17,.05,OR,NU,14);VM.cube(co,p-UP*.30,u_,nn,(l,.30,pr/2+.06))
    for k in range(9):q=p+u_*(-l+.2+k*(2*l-.4)/8)-UP*.06;FO.bloc(m,q,(u_,UP,nn),(.05,.05,pr/2-.12),['#e0d4b8','#d0c2a0','#c9b48a'][k%3],MAT,.0)
    TIR.append(P_(p))
bloc_plein(-18.,-15.6,YG-.5,YG,-6.8,-3.2,BOIS,'tiroirs_palier',MAT)
for u,v,y,nn in((-17.6,-12.,-4.6,Z1),(-20.5,-12.,-.6,Z1),(-26.2,-12.,3.2,Z1),(-27.5,-3.,6.4,X1),(-21.,0.,7.4,-Z1),(-21.6,-12.,8.2,Z1),(-25.8,-12.,10.,Z1)):grand_tiroir(u,v,y,nn)
bloc_plein(-28.,-26.2,10.1,10.6,-8.1,-5.3,BOIS,'tiroirs_palier',MAT)
m=T('fond_puits');[epars(m,L(-21.5+6*math.cos(k*1.7)*.7,HB,-6+6*math.sin(k*1.7)*.7),9,rp,1.2) for k in range(7)];feuilles(m,L(-21.5,HB,-6),70,rp,6.);FO.tour(m,H(L(-21.5,HB+.012,-6)),0,0,[(3.1,0),(2.95,.006)],OR,NU,40);FO.disque(m,(L(-21.5,HB+.01,-6),X1,-Z1,UP),0,0,2.9,TAPIS,MAT,40,.0)
# une échelle sur rail, cassée en deux
VM.echelle(m,co,L(-26.9,HB,-2.),PI/2,rp)
# ------------------------------------------------------------------ les rayonnages qui roulent : ils n'étaient pas rangés pareil
RV=[-16.,-19.,-22.,-25.,-28.,-31.];LG=1.2;EP=.45;HR=4.3
#      passage aujourd'hui, passage autrefois (None : il n'y en a pas)
GAP=[(-11.,-25.4),(-25.4,-11.),(-11.,-19.6),(-25.4,-11.),(None,-21.4),(-11.,None)]
CLO=[(1,-18.2),(2,-15.4),(3,-15.4),(4,-16.)]                                                                # les cloisons : dans l'allée n, à cette abscisse
def rayonnage(nom,u0,u1,v,r,ors=False,cs=None):
    """un morceau de rang, de u0 à u1, livres des deux côtés"""
    c=(u0+u1)/2;l=(u1-u0)/2;p=L(c,HB,v)
    if ors:m=T(nom);FO.bloc(m,p+UP*HR/2,(X1,UP,Z1),(l,HR/2,EP),'#ffffff',MAT,.04);[FO.bloc(m,p+UP*(.3+.62*k)+Z1*s*EP,(X1,UP,Z1),(l,.04,.05),'#ffffff',MAT,.0) for k in range(7) for s in(-1,1)]
    else:
        n=max(1,round(2*l/2.4));w=2*l/n
        for k in range(n):
            q=L(u0+w*(k+.5),HB,v);m=T(nom) if nom else S.m(u0+w*(k+.5),v,'roule');FO.bloc(m,q+UP*(HR-.04),(X1,UP,Z1),(w/2,.06,EP+.04),BOI3,MAT,.02);FO.bloc(m,q+UP*.10,(X1,UP,Z1),(w/2,.06,EP),BOI2,MAT,.01)
            for s in(-1,1):biblio(m,(q,X1*s,UP,Z1*s),w/2-.06,.18,HR-.1,r,.42,.93,.66,False);[FO.bloc(m,q+X1*t*(w/2-.03)+UP*HR/2+Z1*s*EP/2,(X1,UP,Z1),(.04,HR/2,EP/2),BOI3,MAT,.0) for t in(-1,1)]
    cs is None and VM.cube(co,p+UP*HR/2,X1,Z1,(l,HR/2,EP));cs is not None and VM.cube(cs,p+UP*HR/2,X1,Z1,(l,HR/2,EP))
def rangee(nom,quads):Q=VB.triangles(quads);T(nom+'_solide').add(Q,UP,'#ffffff',0,np.arange(len(Q)).reshape(-1,3),None,None,False)
rr=np.random.default_rng(9);PRES=[];PASS=[]
for i,(v,(a,b)) in enumerate(zip(RV,GAP)):
    bords=sorted([c for c in(a,b) if c is not None]);u=-27.5
    for c in bords:rayonnage(None,u,c-LG,v,rr);u=c+LG
    rayonnage(None,u,-8.5,v,rr)
    m=T('rails');[FO.bloc(m,L(-18,HB+.012,v+s*.3),(X1,UP,Z1),(9.5,.012,.03),OR,NU,.0) for s in(-1,1)]
    if b is not None:                                                                                    # ce qui bouche aujourd'hui le passage d'autrefois : un rayon monté sur roues, avec son volant
        n=f'present_rang{i}';cs=[];rayonnage(n,b-LG,b+LG,v,rr,False,cs);m=T(n)
        for s in(-1,1):q=L(b,HB+1.35,v+s*(EP+.16));FO.anneau(m,(q,X1*s,UP,Z1*s),0,0,.26,.33,.05,OR,NU,20);[FO.tube(m,[q-V(math.cos(t),math.sin(t),0)*.28,q+V(math.cos(t),math.sin(t),0)*.28],.022,OR,NU,5) for t in(0,PI/3,2*PI/3)];FO.tube(m,[q,q-Z1*s*.2],.05,OR,NU,6)
        rangee(n,cs);PRES.append(n)
    if a is not None:n=f'passe_rang{i}';cs=[];rayonnage(n,a-LG,a+LG,v,rr,True,cs);rangee(n,cs);PASS.append(n)
for k,u in CLO:v0=RV[k-1]-EP;v1=RV[k]+EP;c=L(u,HB+HR/2,(v0+v1)/2);bloc_plein(u-.3,u+.3,HB,HB+HR,v1,v0,BOIS,'roule',MAT);m=S.m(u,(v0+v1)/2,'roule');[FO.pave(m,(L(u+s*.3,HB,(v0+v1)/2),Z1*-s,UP,X1*s),0,2.1,.75,1.6,.03,BOI2,MAT,.02) for s in(-1,1)]
m=T('fond_roule');[epars(m,L(u,HB,v),n_,rp,1.) for u,v,n_ in((-16,-14.4,8),(-10.,-17.5,7),(-24.,-20.5,5),(-12.,-23.5,9),(-20.,-26.5,6),(-15.,-29.5,8),(-22,-32.5,10))];[feuilles(m,L(u,HB,v),14,rp,2.) for u,v in((-18,-14.4),(-22.,-17.5),(-12.,-20.5),(-20.,-29.5),(-14.,-32.5))]
# ------------------------------------------------------------------ la chambre de la clé
m=T('chambre');pV=L(cV[0],HB,cV[1]);FO.tour(m,H(pV),0,0,[(2.4,0),(2.4,.16),(2.1,.2),(2.1,.34),(.72,.40),(.5,.7),(.46,1.05),(.66,1.15),(.66,1.25),(0,1.27)],'#8a7086',PIERRE,24);[FO.tour(m,H(pV),0,0,[(r,y),(r+.03,y+.05)],OR,NU,24) for r,y in((2.41,.05),(.67,1.17))];VM.cube(co,pV+UP*.17,X1,Z1,(1.8,.17,1.8));VM.cube(co,pV+UP*.62,X1,Z1,(.5,.62,.5))
for k in range(5):FO.plat(m,(pV+UP*(1.28)+V(.3*math.cos(k*1.3),0,.3*math.sin(k*1.3)),X1,UP,Z1),[(-.10,0),(.10,0),(.02,.16+.1*(k%3))],'#8fd0e0',MAT,.01)            # la cloche de verre, cassée
for r0,r1 in((3.2,3.32),(5.5,5.62)):FO.tour(m,H(pV+UP*.012),0,0,[(r1,0),(r0,.006)],OR,NU,40)
for k in range(12):
    a=k*PI/6+PI/12;d=V(math.cos(a),0,math.sin(a))
    if abs(d[2])<.35:continue
    R=(pV+d*6.44,np.cross(UP,-d),UP,-d);FO.pave(m,R,0,2.1,1.05,1.7,.10,'#3c3048',PIERRE,.04);FO.anneau(m,R,0,2.2,.62,.78,.16,'#9a8498',PIERRE,20);FO.disque(m,R,0,2.2,.62,'#6a5268',PIERRE,20,.12);FO.anneau(m,R,0,2.2,.24,.30,.20,OR,NU,14);[FO.plaque(m,FO.dep(R,math.cos(t)*.46,2.2+math.sin(t)*.46,.14,t),0,0,.07,.02,OR,NU,.0) for t in np.arange(8)*PI/4]
feuilles(m,pV+V(-3.5,0,1.),16,rp,2.);epars(m,pV+V(3.4,0,-2.6),7,rp,1.)
FO.tour(m,H(pV+UP*7.5),0,0,[(1.5,-.02),(1.3,-.3),(0,-.36)],OR,NU,20)
# ------------------------------------------------------------------ les deux recoins
m=T('recoins');p=L(-31.,10.6,-6.7);FO.bloc(m,p+UP*.38,(X1,UP,Z1),(.5,.04,.8),BOI3,MAT,.02);[FO.tour(m,H(p+V(a*.4,0,b*.7)),0,0,[(.04,0),(.03,.36)],BOIS,MAT,6) for a in(-1,1) for b in(-1,1)];VM.cube(co,p+UP*.2,X1,Z1,(.5,.2,.8));VM.coussins(m,co,L(-29.4,10.6,-8.6),.3,rp);epars(m,p+UP*.43,3,rp,.5);FO.plaque(m,(L(-30.4,10.612,-6.7),X1,-Z1,UP),0,0,1.9,2.2,'#2f4f7a',MAT,.0)
p=L(-32.6,HB,-23.4);FO.bloc(m,p+UP*.28,(X1,UP,Z1),(1.0,.28,.62),BOIS,MAT,.04);FO.bloc(m,p+UP*.62,(X1,UP,Z1),(.96,.10,.58),'#3f6a58',MAT,.06);FO.bloc(m,p+UP*.74-X1*.7,(X1,UP,Z1),(.22,.08,.36),'#e0d4b8',MAT,.05);VM.cube(co,p+UP*.34,X1,Z1,(1.,.34,.62));p=L(-29.2,HB,-24.5);FO.bloc(m,p+UP*.72,(X1,UP,Z1),(.8,.04,.34),BOI3,MAT,.02);[FO.tour(m,H(p+V(a*.7,0,b*.26)),0,0,[(.04,0),(.03,.7)],BOIS,MAT,6) for a in(-1,1) for b in(-1,1)];VM.cube(co,p+UP*.38,X1,Z1,(.8,.38,.34));epars(m,p+UP*.76,2,rp,.5);FO.tour(m,H(p+UP*.76+X1*.5),0,0,[(0,0),(.07,0),(.09,.10),(.075,.10),(.06,.03)],'#a85f48',MAT,8);FO.disque(m,(L(-30.8,HB+.012,-23.4),X1,-Z1,UP),0,0,1.1,'#8c3a36',MAT,24,.0)
# ------------------------------------------------------------------ les lampes
for s in(-1,1):S.lanterne(L(s*3.2,3.5,10.8),.9,8.,None,1.);S.lanterne(L(s*3.2,3.5,14.8),.8,8.,None,.9)
for k in range(6):t=k*PI/3+PI/6;p=pL+V(3.2*math.cos(t),-.45,3.2*math.sin(t));VZ.lanterne(T('lustre'),None,p,None,1.1)
C.lampe(*(pL-UP*.5),1.5,19.,True)
for (u,v),n in sorted(NOE.items())[::3]:S.lanterne(L(u,HE+.66,v),.62,7.5,None,.9,True)
for u,v in((-13.6,-13.),(13.6,-13.),(-13.9,6.8),(13.9,6.8),(-13.9,-1.),(13.9,-8.),(0.,-13.4),(-7.,-13.4),(7.,-13.4)):S.lanterne(L(u,YG+2.9,v),.75,9.,None,.95)
for u,v in((-14.2,-9.),(14.2,-2.),(-14.2,2.5),(0,-13.2),(8.,-13.2),(14.2,-11.)):S.lanterne(L(u,YG-1.1,v),.75,8.,None,.9)
for u,y,v in((-16.4,11.2,-7.2),(-16.4,11.2,-2.8),(-26.6,13.,-4.4),(-26.6,4.6,-9.),(-16.6,2.,-10.9),(-21.5,-1.5,-.8),(-26.6,-4.2,-6.),(-16.5,-4.,-5.),(-25.,HB+3.4,-11.2),(-21.,HB+3.4,-11.2),(-21.5,6.,-11.)):VZ.lanterne(S.T(f'lanternes_{int((u+200)//22)}_{int((v+200)//22)}'),None,L(u,y,v),None,1.)
for u,v in((-18.6,-5.),(-24.6,-5.),(-21.5,-9.5),(-21.5,-1.5),(-25.8,-10.4),(-17.,-10.4)):C.lampe(*L(u,9.6,v),.85,8.,True)
S.lanterne(L(-23.,HB+2.7,-12.5),.6,6.)
for u,v in((-26.6,-14.4),(-18.,-14.4),(-9.6,-14.4),(-22.,-17.5),(-13.,-17.5),(-26.6,-20.5),(-20.,-20.5),(-9.6,-20.5),(-26.6,-23.5),(-19.,-23.5),(-12.,-23.5),(-26.6,-26.5),(-20.,-26.5),(-12.,-26.5),(-26.6,-29.5),(-18.,-29.5),(-9.6,-29.5),(-24.,-32.5),(-16.,-32.5),(-10.,-32.5)):S.lanterne(L(u,HB+3.5,v),.72,8.,None,.85)
S.lanterne(L(-6.8,HB+2.7,-32.6),.6,6.);S.lanterne(L(9.6,HB+2.7,-32.6),.6,6.)
for k in range(6):a=k*PI/3+PI/6;S.lanterne(pV+V(5.5*math.cos(a),4.4,5.5*math.sin(a)),.8,8.5,None,1.)
for v,y in((-28.,-2.9),(-22.,.2),(-16.,2.6)):S.lanterne(L(11.5,y,v),.85,8.,None,.95)
S.lanterne(L(-31.,10.6+2.2,-8.6),.8,6.);S.lanterne(L(-31.,HB+2.3,-22.6),.8,6.)
C.finir(f'scenes/region/{ZONE}');from PIL import Image;Image.fromarray(np.full(C.H.shape,255,'u1'),'L').save('/tmp/ombre.png')
exec(open('outils/archives_scene.py').read())
