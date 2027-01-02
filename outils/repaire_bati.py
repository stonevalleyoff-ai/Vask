# suite de repaire.py : ce que la Main Noire a bâti. De la récup sur pilotis, des bidons pour flotter, et du chiffon sur tout ce qui pourrait sonner.
TOLE=[BL,BL2,CR,ROU,ORA]
def pieu(x,z,y):prisme(PI_,(x,LAVE-1.5,z),UP,.17,y-LAVE+1.5,[ROU,BL,FER][int(g.integers(3))],PEINT,6,0,4.,.03)
def pont_(x,z,hx,hz,y=YP,long=True,col=None):
    """un ponton : des planches de tôle, des longerons, des pieux, des bidons dessous. Le dessus est à la hauteur y"""
    n=max(3,int(round((hz if long else hx)*2/1.05)));L=(hz if long else hx)/n
    for i in range(n):
        t=-(hz if long else hx)+L*(2*i+1);c=col or [BL2,FER,BL,ROU,FER,CR,BL2,GRIS][int(g.integers(8))];e=g.uniform(-.14,.10);p=V(x+(e if long else t),y-.09-.02*g.random(),z+(t if long else e));bl(PIS,p,((hx+.05,.09,L*.95) if long else (L*.95,.09,hz+.05)),c,NU if c==FER else PEINT,ch=.03)
        if i%2:
            for q in(-.8,0.,.8):bl(PI_,p+(V(hx*q,.10,0) if long else V(0,.10,hz*q)),(.05,.02,L*.5) if long else (L*.5,.02,.05),FER,NU,ch=.0)
    for q in(-1,0,1):
        a,b=(V(x+q*hx*.9,y-.34,z-hz),V(x+q*hx*.9,y-.34,z+hz)) if long else (V(x-hx,y-.34,z+q*hz*.9),V(x+hx,y-.34,z+q*hz*.9));poutre(PI_,a,b,.26,ORA if q else BL,PEINT)
    for sx in(-1,1):
        for k in range(max(2,int(hz/2.6)+1)):pieu(x+sx*hx*.92,z-hz*.92+2*hz*.92*k/max(1,int(hz/2.6)),y+(.0 if g.random()<.6 else .9))
    for k in range(int(hx*hz*.28)):bidon(PI_,(x+g.uniform(-.8,.8)*hx,y-1.35,z+g.uniform(-.8,.8)*hz),[ORA,BL,ROU][k%3],g.uniform(0,6))
def rambarde(P,h=1.05):
    """des piquets et un câble ; on passe entre deux morceaux"""
    P=[V(*p) for p in P]
    for a,b in zip(P[:-1],P[1:]):
        n=max(1,int(np.linalg.norm(b-a)/1.7));Q=[a+(b-a)*i/n for i in range(n+1)]
        for i,p in enumerate(Q):poutre(PI_,p-UP*.2,p+UP*(h+.08*(i%2)),.09,[BL,ROU,ORA][i%3])
        for y in(h-.08,h*.52):FO.tube(PI_,[q+UP*(y-.05*(j%2)) for j,q in enumerate(Q)],.035,ENCRE,PEINT,4,False)
def mur_(a,b,h,col,ouv=(),ep=.09,cotes=1):
    """un mur de tôle ondulée de a à b (au pied), avec ses ouvertures : (de, à, bas, haut), en mètres"""
    a,b=V(*a),V(*b);L=np.linalg.norm(b-a);t=(b-a)/L;n=np.cross(t,UP);X=sorted({0.,L,*[min(L,max(0.,v)) for o in ouv for v in o[:2]]})
    for x0,x1 in zip(X[:-1],X[1:]):
        if x1-x0<.05:continue
        o=[o for o in ouv if o[0]<=x0+.01 and o[1]>=x1-.01];T=[(0.,h)] if not o else [(0.,o[0][2]),(o[0][3],h)]
        for y0,y1 in T:
            if y1-y0<.05:continue
            m=max(1,int(round((x1-x0)/1.5)))
            for i in range(m):u0,u1=x0+(x1-x0)*i/m,x0+(x1-x0)*(i+1)/m;FO.bloc(PIS,a+t*(u0+u1)/2+UP*(y0+y1)/2,(t,UP,n),((u1-u0)/2,(y1-y0)/2,ep),FO.ton(col if g.random()>.16 else TOLE[int(g.integers(5))],g.uniform(.86,1.08)),PEINT,.02)
            for i in range(int((x1-x0)/.5)):
                for s in(-1,1):FO.bloc(PI_,a+t*(x0+.25+i*.5)+UP*(y0+y1)/2+n*s*ep,(t,UP,n),(.07,(y1-y0)/2-.06,.045),FO.ton(col,.9),PEINT,.02)
    for o in ouv:
        for u in o[:2]:poutre(PI_,a+t*u+UP*o[2],a+t*u+UP*o[3],.2,ORA,PEINT)
        poutre(PI_,a+t*o[0]+UP*o[3],a+t*o[1]+UP*o[3],.2,ORA,PEINT)
def cabane(x,z,y,hx,hz,h,col,s=(),n=(),e=(),o=()):
    """un conteneur : ouvertures au sud (+z), au nord, à l'est (+x), à l'ouest, mesurées depuis le coin le plus petit"""
    mur_((x-hx,y,z+hz),(x+hx,y,z+hz),h,col,s);mur_((x-hx,y,z-hz),(x+hx,y,z-hz),h,col,n);mur_((x+hx,y,z-hz),(x+hx,y,z+hz),h,col,e);mur_((x-hx,y,z-hz),(x-hx,y,z+hz),h,col,o)
    m=max(2,int(hz*2/1.3)) if hz>hx else max(2,int(hx*2/1.3))
    for i in range(m):
        t=(2*i+1)/m-1
        if hz>hx:bl(PIS,(x,y+h+.07,z+hz*t),(hx+.16,.08,hz/m*.97),FO.ton(col,g.uniform(.8,1.1)),PEINT,ch=.03)
        else:bl(PIS,(x+hx*t,y+h+.07,z),(hx/m*.97,.08,hz+.16),FO.ton(col,g.uniform(.8,1.1)),PEINT,ch=.03)
    for sx in(-1,1):
        for sz in(-1,1):poutre(PI_,(x+sx*hx,y,z+sz*hz),(x+sx*hx,y+h+.1,z+sz*hz),.24,ROU,PEINT)
def chut(c,n,e=1.):
    """la pancarte qu'ils ont peinte partout : une cloche, barrée"""
    c=V(*c);n=FO.unit(V(*n));s=np.cross(UP,n);FO.bloc(PI_,c,(s,UP,n),(.62*e,.62*e,.05),CR,PEINT,.03);R=(c+n*.065,s*e,UP*e,n);FO.plat(PI_,R,[(-.36,-.22),(.36,-.22),(.30,-.10),(.22,.14),(.10,.30),(-.10,.30),(-.22,.14),(-.30,-.10)],ENCRE);FO.plat(PI_,R,[(-.09,-.36),(.09,-.36),(.09,-.24),(-.09,-.24)],ENCRE);FO.plat(PI_,(c+n*.08,s*e,UP*e,n),[(-.52,-.44),(-.40,-.54),(.52,.44),(.40,.54)],ORA)
def chiffon(c,r,col=CR):
    """un tissu noué autour de ce qui pourrait sonner"""
    c=V(*c);FO.tour(PI_,RY(c-UP*r*.7),0,0,[(r*.7,0),(r*1.05,r*.35),(r*1.1,r*.8),(r*.9,r*1.2),(r*.5,r*1.45),(0,r*1.5)],col,MAT,9);FO.tour(PI_,RY(c-UP*r*.1),0,0,[(r*1.14,0),(r*1.18,r*.09),(r*1.12,r*.18)],ROU,MAT,9)
    for q in(-1,1):FO.bloc(PI_,c+V(q*r*.25,-r*.3,r*1.15),(X1,FO.unit(V(q*.3,1,0)),Z1),(r*.10,r*.42,.02),col,MAT,.0)
g=np.random.default_rng(193)
for x,z,a,b in PT.values():pont_(x,z,a,b,YP,b>=a)
pont_(-203.,-151.4,2.3,3.);pont_(-203.,-152.,1.,1.,YP+.05)
# ------------------------------------------------------------------ le poste de garde
rambarde([(-208.6,YP,-130.1),(-212.4,YP,-130.1)]);rambarde([(-215.6,YP,-130.1),(-219.4,YP,-130.1),(-219.4,YP,-132.4)]);rambarde([(-208.6,YP,-130.1),(-208.6,YP,-132.4)]);rambarde([(-208.6,YP,-136.6),(-208.6,YP,-138.9),(-212.6,YP,-138.9)]);rambarde([(-219.4,YP,-136.6),(-219.4,YP,-138.9),(-216.,YP,-138.9)])
cabane(-217.2,-136.9,YP,1.7,1.6,2.5,BL2,s=[(.9,2.2,0.,2.05)],e=[(1.,2.2,.9,1.8)]);chut((-217.2,YP+2.0+.9,-135.2),(0,0,1),.9);caisse(PIS,(-209.8,YP,-132.6),(.7,.5,.5),.2,BL);caisse(PIS,(-209.7,YP+1.,-132.5),(.45,.35,.4),.6,CR);bidon(PIS,(-211.2,YP,-131.),ORA);bidon(PIS,(-210.4,YP,-131.1),ROU)
# ------------------------------------------------------------------ les pontons de l'ouest : caisses, fûts, filets
rambarde([(-240.4,YP,-132.6),(-236,YP,-132.6),(-231.6,YP,-132.6),(-231.6,YP,-134.6)]);rambarde([(-240.4,YP,-132.6),(-240.4,YP,-138.6)])
for c,d,a,co in(((-238.6,YP,-134.3),(.8,.6,.6),.1,CR),((-238.4,YP+1.2,-134.3),(.5,.4,.5),.5,BL),((-234.,YP,-139.9),(.9,.55,.6),.0,ORA),((-239.,YP,-139.6),(.6,.5,.5),.7,BL2),((-256.6,YP,-146.6),(.8,.6,.7),.3,BL),((-256.8,YP,-148.4),(.6,.9,.6),.1,CR),((-251.4,YP,-155.4),(.9,.6,.6),.0,BL2),((-256.9,YP,-155.2),(.6,.5,.6),.4,ORA)):caisse(PIS,c,d,a,co)
for c,co,k in(((-233.,YP,-133.8),ORA,None),((-232.6,YP,-140.2),ROU,None),((-252.2,YP,-146.),BL,None),((-251.4,YP,-146.5),ORA,None),((-257.4,YP,-152.),ROU,1.2)):bidon(PIS,c,co,k)
rambarde([(-258.4,YP,-145.1),(-253.4,YP,-145.1)]);rambarde([(-258.4,YP,-145.1),(-258.4,YP,-156.9)]);etendard((-257.8,YP,-145.8),5.,.2,1.5,2.6);etendard((-208.9,YP,-138.6),5.4,2.9,1.5,2.8)
mur_((-255.8,YP,-150.),(-252.4,YP,-150.),1.3,BL)
# ------------------------------------------------------------------ les baraques
cabane(-185.6,-154.5,YP,1.8,3.4,2.7,BL,e=[(2.3,3.7,0.,2.1),(5.2,6.2,1.,1.8)]);cabane(-173.6,-154.5,YP,1.8,3.4,2.7,CR,o=[(3.1,4.5,0.,2.1),(.7,1.7,1.,1.8)]);cabane(-185.6,-165.4,YP,1.8,3.4,2.7,ROU,e=[(2.3,3.7,0.,2.1)],s=[(1.1,2.3,0.,2.1)]);cabane(-173.6,-165.4,YP,1.8,3.4,2.7,BL2,o=[(2.9,4.3,0.,2.1),(5.2,6.2,1.,1.8)])
YU=YP+2.86;bl(PIS,(-179.6,YU-.06,-169.4),(7.7,.07,1.85),FER,NU,ch=.02);cabane(-179.6,-169.4,YU,7.6,1.8,2.5,ORA,s=[(.7,2.2,0.,2.05),(5.2,6.6,.9,1.7),(8.8,10.2,.9,1.7),(13.,14.5,0.,2.05)],o=[(1.,2.6,0.,2.05)]);pont_(-188.4,-169.6,1.5,2.,YU)
cabane(-173.6,-153.6,YU,1.7,1.9,2.3,BL,o=[(1.,2.4,0.,2.)],s=[(.8,2.6,.9,1.8)])
# on grimpe par les caisses, derrière la baraque bleue et dans la cour
for c,d,a,co in(((-182.6,YP,-150.6),(.7,.55,.7),.1,CR),((-182.9,YP+1.1,-150.9),(.45,.4,.45),.5,ORA),((-176.,YP,-161.2),(.8,.7,.6),.1,BL),((-182.2,YP,-161.),(.5,.45,.5),.9,CR)):caisse(PIS,c,d,a,co)
bl(PIS,(-185.6,YU+.02,-159.95),(.8,.07,2.3),CR,PEINT,ch=.02)
for z in(-153.,-155.6):bl(PIS,(-186.7,YP+.45,z),(.5,.10,.95),BL2,PEINT);bl(PI_,(-186.7,YP+.62,z),(.46,.09,.9),CR,MAT);bl(PI_,(-186.7,YP+.76,z+.65),(.34,.09,.2),'#7c6a58',MAT)
for z in(-164.,-166.8):bl(PIS,(-172.5,YP+.45,z),(.5,.10,.95),BL,PEINT);bl(PI_,(-172.5,YP+.62,z),(.46,.09,.9),'#7c6a58',MAT)
# la cour : une table, des bancs, un brasero, du linge
bl(PIS,(-179.4,YP+.78,-155.6),(1.3,.07,.55),CR,PEINT);[bl(PI_,(-179.4+q,YP+.38,-155.6),(.1,.38,.4),ROU,PEINT) for q in(-1,1)];[bl(PIS,(-179.4,YP+.42,-155.6+q),(1.2,.06,.2),BL,PEINT) for q in(-1.05,1.05)]
for x,h in((-180.1,.16),(-179.2,.2),(-178.6,.14)):FO.tour(PI_,RY(V(x,YP+.85,-155.5)),0,0,[(.07,0),(.08,h),(.06,h),(.05,.03)],FER,NU,7)
bidon(PIS,(-179.,YP,-160.),ROU);FO.tour(PI_,RY(V(-179.,YP+.84,-160.)),0,0,[(.28,0),(.2,.14),(0,.2)],BR,LUEUR,7);LAMPES.append((V(-179.,YP+1.5,-160.),V(1.,.62,.28),10.))
Q=[V(-183.8,YU+1.6,-157.),V(-179.6,YU+1.1,-156.6),V(-175.4,YU+1.6,-156.)];FO.tube(PI_,trace_(Q,.7),.03,ENCRE,PEINT,4,False)
for k,x in enumerate((-182.3,-181.,-178.6,-177.2)):FO.bloc(PI_,V(x,YU+.75,-156.7),(X1,UP,Z1),(.42,.5+.1*(k%2),.03),[CR,BL,ORA,'#7c6a58'][k],MAT,.0)
rambarde([(-188.,YP,-148.6),(-182.2,YP,-148.6)]);rambarde([(-177.4,YP,-148.6),(-171.2,YP,-148.6)]);rambarde([(-188.,YP,-173.3),(-171.2,YP,-173.3)]);rambarde([(-187.8,YU+2.6,-171.),(-172.2,YU+2.6,-171.)],.8)
chut((-183.7,YP+2.1,-157.6),(1,0,0),.9);chut((-175.4,YP+2.1,-152.),(-1,0,0),.9);chut((-179.6,YU+1.9,-167.5),(0,0,1),1.1);etendard((-187.6,YU+.1,-151.4),4.4,1.6,1.5,2.4)
passerelle((-187.6,YU+2.66,-170.6),(-206.4,-28.2,-198.6),1.15,(3,4,7),11);prisme(PI_,(-206.4,-33,-198.6),UP,.3,4.9,ROU,PEINT,6)
# la baraque soudée, sous la grue : ce qu'ils ne veulent pas qu'on trouve
cabane(-203.,-152.2,YP+.1,1.7,1.5,2.3,BL2,s=[(.9,2.5,0.,2.)])
# ------------------------------------------------------------------ la grue
GR=V(-203.,0,-152.);treillis(PI_,(GR[0],LAVE-1,GR[2]-3.4),(GR[0],-15.,GR[2]-3.4),1.15,.85,7,.24,BL,ROU);treillis(PI_,(GR[0]+3.5,-11.7,GR[2]-1.3),(-220.6,-11.2,-163.9),.75,.5,9,.18,ORA,BL);cabane(GR[0],GR[2]-3.4,-15.,1.5,1.5,2.1,ORA,s=[(.5,2.5,.8,1.7)],o=[(.8,2.2,0.,1.9)]);bl(PIS,(GR[0]-2.2,-15.05,GR[2]-3.4),(.8,.08,1.1),FER,NU)
# des marches clouées autour du mât : on monte à la cabine en tournant
for i in range(9):
    a=math.radians(74+46*i);d=V(math.cos(a),0,math.sin(a));s=np.cross(UP,d);p=V(GR[0],YP+2.5+1.5*(i+1),GR[2]-3.4)+d*2.05;FO.bloc(PIS,p-UP*.07,(s,UP,d),(.85,.07,.74),[BL2,CR,ROU,BL][i%4],PEINT,.03);poutre(PI_,p-UP*.15-d*.5,p-UP*1.1-d*1.1,.12,ORA);poutre(PI_,p-UP*.15+s*.6,p-UP*.15+s*.6-d*1.1,.10,ROU)
chaine_(CHN,(-220.8,-11.6,-163.9),(-221.9,-24.7,-165.8),.16,FER,0)
# ------------------------------------------------------------------ l'arme : une cage vide, tenue par trois bras, et un long canon d'anneaux
A0=CE+UP*.1;FO.tour(PIS,RY(A0),0,0,[(4.6,0),(4.6,.28),(4.2,.42),(0,.42)],BL2,PEINT,20);FO.anneau(PI_,RY(A0+UP*.36),0,0,3.3,3.6,.14,OR,NU,22);CG=CE+V(0,4.6,0)
for k in range(3):
    a=k*2*PI/3+.5;d=V(math.cos(a),0,math.sin(a));s=np.cross(UP,d);Q=[A0+d*3.9,A0+d*4.3+UP*1.9,A0+d*3.7+UP*3.7,A0+d*2.3+UP*4.5]
    for p,q,w in zip(Q[:-1],Q[1:],(.62,.50,.38)):poutre(PIS,p,q,w,[BL,BL2,ORA][k],PEINT);FO.tube(PI_,trace_([p+s*.4,(p+q)/2+s*.55,q+s*.3],.6),.07,ENCRE,PEINT,5,False)
    FO.tour(PI_,FO.rep(CG+d*2.3,-d,UP),0,0,[(.42,0),(.34,.3),(.14,.75),(.05,.95)],FER,NU,9);FO.tour(PI_,FO.rep(CG+d*2.1,-d,UP),0,0,[(.5,0),(.5,.14),(.4,.14)],OR,NU,12)
for k in range(8):
    a=k*PI/4;d=V(math.cos(a),0,math.sin(a));FO.tube(PI_,[CG+d*math.sin(t)*1.25+UP*math.cos(t)*1.45 for t in np.linspace(.18,PI-.18,8)],.055,OR if k%2 else FER,NU,5)
for y in(-.75,0.,.75):FO.anneau(PI_,RY(CG+UP*y),0,0,math.sqrt(max(.05,1-(y/1.45)**2))*1.25-.05,math.sqrt(max(.05,1-(y/1.45)**2))*1.25+.07,.09,FER,NU,18)
FO.tour(PI_,RY(CG+UP*1.4),0,0,[(.4,0),(.5,.15),(.3,.4),(.1,.7),(0,.7)],ORA,PEINT,10)
cd=FO.unit(V(-.72,.34,-.5));cs=FO.unit(np.cross(UP,cd));cu=np.cross(cd,cs)
for k in range(6):o=CG+cd*(2.9+k*1.35);FO.anneau(PI_,FO.rep(o,cs,cu),0,0,.85-.07*k,1.12-.06*k,.34,[BL,CR,BL2][k%3],PEINT,14);FO.anneau(PI_,FO.rep(o+cd*.36,cs,cu),0,0,.78-.07*k,.86-.07*k,.10,OR,NU,14)
for q in range(4):a=q*PI/2+.6;poutre(PI_,CG+cd*2.5+(cs*math.cos(a)+cu*math.sin(a))*1.05,CG+cd*10.2+(cs*math.cos(a)+cu*math.sin(a))*.72,.13,ROU,PEINT)
poutre(PIS,A0+V(-3.2,.2,-2.6),CG+cd*6.2-cu*1.0,.34,BL,PEINT);poutre(PIS,A0+V(-5.,-.3,-1.4),CG+cd*6.2-cu*1.0,.26,ROU,PEINT)
# ses câbles, ses batteries, et une bâche qui n'en couvre que la moitié
for i,(x,z) in enumerate(((-227.8,-159.6),(-216.4,-159.2),(-214.6,-170.))):
    bl(PIS,(x,CE[1]+.75,z),(.95,.75,.7),[BL,CR,BL2][i],PEINT);bl(PI_,(x,CE[1]+1.55,z),(.8,.06,.55),FER,NU);[FO.tour(PI_,RY(V(x+q,CE[1]+1.58,z)),0,0,[(.14,0),(.14,.22),(.06,.3),(0,.3)],OR,NU,8) for q in(-.45,0,.45)];d=V(CE[0]-x,0,CE[2]-z);FO.tube(PI_,trace_([V(x,CE[1]+1.,z)+FO.unit(d)*.9,V(x,CE[1]+.12,z)+d*.35,V(x,CE[1]+.12,z)+d*.5,A0+UP*.5-FO.unit(d)*3.8],.8),.11,ENCRE,PEINT,6,False)
B_=[];n_=7
for i in range(n_):
    for j in range(n_):u,v=i/(n_-1),j/(n_-1);a=-1.75+1.5*u;r=5.3-2.4*v+.18*math.sin(i*2.1+j);B_.append(CE+V(math.cos(a)*r,.25+4.4*math.sin(v*1.5)+.14*math.sin(i*1.7+j*2.3),math.sin(a)*r))
F_=[(i*n_+j,(i+1)*n_+j,(i+1)*n_+j+1) for i in range(n_-1) for j in range(n_-1)]+[(i*n_+j,(i+1)*n_+j+1,i*n_+j+1) for i in range(n_-1) for j in range(n_-1)];B_=np.array(B_);NB_=np.array([FO.unit(V(p[0]-CE[0],2.2,p[2]-CE[2])) for p in B_])
for s_ in(1,-1):PI_.add(B_+NB_*.03*s_,NB_*s_,'#7c6a58',MAT,[f if s_>0 else f[::-1] for f in F_])
for c,co in(((-229.6,CE[1],-163.),ORA),((-229.8,CE[1],-164.),ROU),((-218.,CE[1],-173.6),BL)):bidon(PIS,c,co)
caisse(PIS,(-213.9,CE[1],-163.6),(.9,.6,.6),1.4,ORA);caisse(PIS,(-226.,CE[1],-173.),(.8,.5,.6),.5,CR);chut((-222.,CE[1]+1.2,-155.8),(0,0,1),1.);poutre(PI_,(-222.,CE[1]-.2,-155.9),(-222.,CE[1]+.7,-155.9),.12,ROU)
# ------------------------------------------------------------------ la fonderie
Y=FON[1]
for x,z,h in((-261.,-166.2,5.),(-261.,-179.8,5.2),(-272.6,-166.,6.2),(-273.,-181.,6.4)):poutre(PIS,(x,Y-.4,z),(x,Y+h,z),.3,BL)
for i in range(8):t=i/7;bl(PIS,(-267.+.0*i,Y+5.15+.0*t+.55*math.sin(i*1.4)*.1,-166.2-1.95*i),(6.9,.07,.94),[BL2,ROU,BL,CR,FER,BL,ORA,BL2][i],PEINT,(FO.unit(V(1,-.095,0)),FO.unit(V(.095,1,0)),Z1),.02)
creuset((-274.6,Y-.1,-171.6));chaine_(CHN,(-274.6,Y+5.3,-171.6),(-274.6,Y+11,-171.6),.14,FER,0);wagon((-267.2,Y+.05,-172.1),.4);wagon((-269.6,Y+.05,-173.15),.42)
for q in(-.5,.5):poutre(PI_,(-272.5,Y+.05,-174.4+q*1.1),(-259.,Y+.05,-168.6+q*1.1),.12,FER,NU)
bl(PIS,(-268.6,Y+.86,-180.6),(2.1,.09,.7),CR,PEINT);[bl(PIS,(-268.6+q,Y+.42,-180.6),(.14,.42,.55),ROU,PEINT) for q in(-1.8,1.8)]
for k in range(6):bl(PI_,(-270.3+k*.66,Y+1.0,-180.9),(.2,.05,.12),[ORA,OR,FER][k%3],NU)
bl(PIS,(-273.9,Y+.5,-178.4),(.62,.5,.62),BL2,PEINT);bl(PI_,(-273.9,Y+1.02,-178.4),(.5,.03,.5),OR,NU)
for i in range(5):bl(PIS,(-262.6-.9*i,Y+.2,-182.3+.1*(i%2)),(.38,.2,.55),NOIR,PIERRE);bl(PI_,(-262.6-.9*i,Y+.41,-182.3+.1*(i%2)),(.25,.02,.42),BR if i<2 else '#3a3038',LUEUR if i<2 else PIERRE,ch=.0)
chut((-261.2,Y+2.1,-166.),(.3,0,1),.9);etendard((-260.6,Y,-181.8),5.2,1.2,1.5,2.6)
for c,co in(((-271.4,Y,-166.6),ORA),((-270.6,Y,-166.2),BL),((-262.4,Y,-167.),ROU)):bidon(PIS,c,co)
chiffon((-266.6,Y+1.15,-180.6),.24);chiffon((-274.6,Y+5.0,-171.6),.3,'#7c6a58')
# ------------------------------------------------------------------ le quai, la rive du nord, la porte du forage
for c,d,a,co in(((-218.8,QU[1],-117.4),(.8,.6,.6),.2,BL),((-218.9,QU[1]+1.2,-117.3),(.5,.4,.5),.6,ORA),((-209.,QU[1],-117.8),(.7,.55,.6),.1,CR),((-208.6,NO[1],-198.),(.8,.6,.6),.3,BL2),((-219.6,NO[1],-197.4),(.7,.5,.6),.1,ORA),((-247.4,XO[1],-205.6),(.9,.6,.6),.0,BL),((-255.4,XO[1],-199.6),(.7,.55,.6),.4,CR)):caisse(PIS,c,d,a,co)
chut((-216.9,-31.3,-113.4),(.45,0,1),1.);chut((-209.9,-30.7,-205.6),(-.2,0,1),1.);etendard((-219.6,NO[1],-204.),5.6,.3,1.7,3.);etendard((-208.,QU[1],-113.6),5.,2.6,1.6,2.8)
# des bottes entourées de chiffon, alignées à l'entrée, et une liste de noms
for k in range(6):
    p=V(-217.6+.42*k,QU[1],-112.6+.07*(k%2))
    for q in(-.09,.09):FO.tour(PI_,RY(p+X1*q),0,0,[(.08,0),(.09,.2),(.10,.42),(.07,.42)],BL,MAT,7);FO.tour(PI_,RY(p+X1*q+Z1*.05),0,0,[(.13,0),(.14,.09),(.09,.17)],CR,MAT,7)
FO.bloc(PI_,(-211.,-30.9,-113.3),(FO.unit(V(1,0,-.25)),UP,FO.unit(V(.25,0,1))),(.7,1.,.05),CR,PEINT,.03)
for k in range(9):
    R=(V(-211.,-30.9,-113.3)+FO.unit(V(.25,0,1))*.065,FO.unit(V(1,0,-.25)),UP,FO.unit(V(.25,0,1)));y=.78-k*.19;FO.plat(PI_,R,[(-.55,y),(.05+.3*g.random(),y),(.05+.3*g.random(),y+.07),(-.55,y+.07)],ENCRE)
    if k<7:FO.plat(PI_,R,[(-.6,y+.0),(.5,y+.05),(.5,y+.09),(-.6,y+.04)],ORA,z=.01)
mur_((XO[0]-3.6,XO[1],-206.8),(XO[0]+3.6,XO[1],-206.8),4.6,ROU,ouv=[(1.5,5.7,0.,3.7)],ep=.2);[poutre(PI_,(XO[0]+q*2.1,XO[1],-206.3),(XO[0]+q*2.1,XO[1]+3.9,-206.3),.4,ORA) for q in(-1,1)];poutre(PI_,(XO[0]-2.3,XO[1]+3.9,-206.3),(XO[0]+2.3,XO[1]+3.9,-206.3),.4,ORA)
# ------------------------------------------------------------------ le Relais : des postes, un siège, une antenne qui sort par la cheminée
YR=-10.6;bl(PIS,(-214.,YR+.45,-211.6),(2.6,.45,.55),BL2,PEINT);bl(PI_,(-214.,YR+.94,-211.5),(2.5,.04,.5),CR,PEINT)
for k,(x,h) in enumerate(((-215.8,.75),(-214.5,1.),(-213.2,.7),(-212.1,.9))):bl(PI_,(x,YR+.96+h/2,-211.85),(.52,h/2,.28),[BL,ORA,BL2,ROU][k],PEINT);[FO.plat(PI_,(V(x-.28+.28*q,YR+1.15+.25*(k%2),-211.56),X1,UP,Z1),[(.09*math.cos(t),.09*math.sin(t)) for t in np.linspace(0,2*PI,9)[:-1]],BR if (k+q)%3==0 else ENCRE,LUEUR if (k+q)%3==0 else MAT) for q in range(3)]
FO.tour(PI_,FO.rep(V(-214.5,YR+1.75,-211.5),Z1,X1),0,0,[(.30,0),(.26,.06),(.05,.10)],FER,NU,12);treillis(PI_,(-214.5,YR+2.,-212.2),(-214.5,2.,-214.2),.35,.18,7,.10,ROU,BL);FO.tour(PIS,RY(V(-214.2,YR,-210.3)),0,0,[(.34,0),(.1,.05),(.1,.5),(.36,.55),(.36,.66),(0,.66)],ORA,PEINT,9)
# la bouche de fer, au plafond : ceux d'en haut descendaient par là, la tête en bas
AIM=tas('aimant',True);YC=YR+5.
for k in range(12):
    a=k*2*PI/12;d=V(math.cos(a),0,math.sin(a));s_=V(-d[2],0,d[0]);FO.bloc(AIM,V(CHE[0],YC+.12,CHE[2])+d*2.02,(s_,UP,d),(.50,.12,.64),['#4b5566','#5a6476','#414a5c'][k%3],NU if k%4==1 else PEINT,.03);FO.bloc(OU,V(CHE[0],YC+.10,CHE[2])+d*2.70,(s_,UP,d),(.66,.15,.06),OR,NU,.015)
    if k%3==0:poutre(OU,V(CHE[0],YC+.2,CHE[2])+d*2.3,V(CHE[0],YC+2.2,CHE[2])+d*2.5,.16,FER,NU)
FO.anneau(OUS,RY(V(CHE[0],YC+.02,CHE[2])),0,0,1.34,1.62,3.,PO2,PIERRE,16);FO.anneau(OU,RY(V(CHE[0],YC-.05,CHE[2])),0,0,1.28,1.42,.16,OR,NU,16);LAMPES.append((V(CHE[0],YC+2.6,CHE[2]),V(1.,.62,.32),7.))
FO.disque(OU,FO.rep(V(CHE[0],-.4,CHE[2]),X1,Z1,-UP),0,0,1.7,'#a8451c',VITRE,14)
for x in(-207.,-208.8):caisse(PIS,(x,YR,-211.),(.7,.5,.6),.2,CR)
for q in range(5):bl(PI_,(-218.4+q*.5,YR+.02,-206.8),(.2,.012,.28),'#cbb894',MAT,(V(math.cos(q*2.),0,math.sin(q*2.)),UP,V(-math.sin(q*2.),0,math.cos(q*2.))),.0)
for c,r in((V(-211.2,-30.6,-113.6),8.),(V(-219.,-30.4,-120.2),8.),(V(-209.,-30.6,-136.),8.),(V(-240.,-30.6,-140.4),8.),(V(-252.4,-30.6,-156.),8.),(V(-189.4,-30.6,-141.4),8.),(V(-182.9,-30.6,-172.4),8.),(V(-211.9,-30.3,-161.6),9.),(V(-229.4,-30.3,-170.),9.),(V(-262.,-30.5,-175.6),9.),(V(-208.4,-30.3,-202.6),8.),(V(-246.4,-30.4,-199.),8.),(V(-217.6,-8.8,-206.6),7.),(V(-209.4,-8.9,-206.4),8.)):lanterne(c,r,(YP if any(abs(c[0]-x)<a and abs(c[2]-z)<b for x,z,a,b in PT.values()) else None))
for i in(3,12,21,28):p=V(*SPI[i]);q=FO.unit(V(p[0]-PU[0],0,p[2]-PU[2]));c=V(PU[0],p[1]+2.7,PU[2])+q*5.9;FO.bloc(OU,c,(np.cross(UP,q),UP,q),(.30,.62,.16),OR,NU,.04);FO.bloc(OU,c-q*.14,(np.cross(UP,q),UP,q),(.20,.48,.06),BR,LUEUR,.02);LAMPES.append((c-q*.9,V(1.,.74,.38),11.))
for c,r,n in((QU,6.,26),(CE,9.,34),(FON,8.6,34),(NO,7.4,26),(XO,5.6,20)):eclats(c,r,n,.45)
# des lampes sans pied, dedans
for c,r in((V(-185.6,YP+2.2,-154.5),6.),(V(-173.6,YP+2.2,-165.4),6.),(V(-185.6,YP+2.2,-165.4),6.),(V(-179.6,YU+2.1,-169.4),7.),(V(-267.,Y+4.2,-173.),12.),(V(-214.,YR+3.,-208.),9.),(V(-214.,-28.,-219.),9.),(V(-214.,-18.,-219.),9.),(V(-203.,YP+2.,-152.),5.)):FO.tour(PI_,RY(c),0,0,[(.10,0),(.14,.12),(.06,.2)],BR,LUEUR,7);LAMPES.append((c-UP*.15,V(1.,.68,.34),r))
# ------------------------------------------------------------------ ce qui bouge, à part
# la porte du forage : une grande tôle qui monte ; l'origine est au sol, elle ferme le long de x
PFO=T_()
for k in range(4):FO.bloc(PFO,V(0,1.85,-1.56+1.04*k),(X1,UP,Z1),(.09,1.85,.51),[BL2,ROU,BL,BL2][k],PEINT,.03)
for h in(.35,1.85,3.35):
    for s_ in(-1,1):FO.bloc(PFO,V(s_*.13,h,0),(X1,UP,Z1),(.05,.14,2.05),FER,NU,.02)
for s_ in(-1,1):FO.bloc(PFO,V(s_*.17,1.1,0),(X1,UP,Z1),(.05,.10,1.0),ORA,PEINT,.02)
PLA=T_()
for i in range(4):FO.bloc(PLA,V(-1.5+i,-.10,0),(X1,UP,Z1),(.47,.10,1.3),[BL2,FER,ROU,BL][i],NU if i==1 else PEINT,.03)
for q in(-1,1):FO.bloc(PLA,V(0,-.32,q*.85),(X1,UP,Z1),(1.95,.13,.11),ORA,PEINT,.02)
for x in(-1.1,1.1):R=FO.rep(V(x,-.68,-1.1),X1,UP);FO.tour(PLA,R,0,0,[(0,0),(.33,0),(.35,.06),(.33,.12),(.33,.7),(.35,.75),(.33,.8),(.33,2.1),(.35,2.16),(.33,2.2),(0,2.2)],ROU if x<0 else BL,PEINT,10)
COR=T_();poutre(COR,(0,-2.3,0),(0,.0,0),.16,ROU);R=FO.rep(V(0,0,-.35),X1,UP);FO.tour(COR,R,0,0,[(.12,0),(.16,.3),(.24,.7),(.42,1.05),(.62,1.25),(.66,1.3),(.56,1.28),(.2,.8)],ORA,PEINT,14);FO.tour(COR,FO.rep(V(0,0,-.35),X1,UP),0,0,[(0,-.25),(.2,-.25),(.24,-.1),(.14,.05)],BL,PEINT,10);FO.bloc(COR,V(0,-.35,-.25),(X1,UP,Z1),(.22,.2,.25),BL2,PEINT,.03)
LEV=T_();FO.tube(LEV,[(0,0,0),(0,1.5,0)],.08,FER,NU,7);FO.tour(LEV,RY(V(0,1.4,0)),0,0,[(0,0),(.17,.1),(.2,.25),(.12,.42),(0,.46)],ORA,PEINT,10);CLOC=cloche_()
