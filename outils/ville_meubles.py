"""Ce qui meuble les rues et les toits de la Cité : tout ce que les Oumé ont laissé dehors le soir du départ. Dessiné avec la matière de la ville."""
import math,numpy as np,formes as FO
MAT,FAC,NU,FEN,PIERRE,LUEUR=range(6);UP=np.array([0,1.,0]);PI=math.pi
def V(x,y,z):return np.array([x,y,z],float)
B1,B2,B3='#6e4d3c','#8a6448','#4d372f';P1,P2,P3='#5a6684','#8b8ea2','#3f4a68';OR='#c89a48';FEU='#ff9c44';ETO=['#8a3f4c','#2f6f7c','#a3713a','#4d4f8f','#7a4a78','#c9bda8']
def H(p):return (np.array(p,float),V(1,0,0),V(0,0,-1),UP)
def axes(l):return V(math.cos(l),0,-math.sin(l)),V(math.sin(l),0,math.cos(l))      # la droite, et l'avant
def cube(coll,c,x,z,d):
    if coll is None:return
    c=np.array(c,float);q=[c+x*a*d[0]+UP*b*d[1]+z*e*d[2] for a in(-1,1) for b in(-1,1) for e in(-1,1)]
    for f in((0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)):coll.append([q[i] for i in f])
def tour(m,p,pr,c,k=MAT,n=8):FO.tour(m,H(p),0,0,pr,c,k,n)
def jarre(m,p,e=1.,c='#8a5a48',k=0):tour(m,p,[(.16*e,0),(.30*e,.20*e),(.33*e,.46*e),(.20*e,.74*e),(.15*e,.80*e),(.21*e,.88*e),(.15*e,.86*e)],c,MAT,9);k and tour(m,p,[(.335*e,.40*e),(.335*e,.48*e)],OR,NU,9)
def jarres(m,co,p,l,g):
    x,z=axes(l)
    for i,(a,b,e) in enumerate(((-.45,.0,1.15),(.15,.12,.85),(.52,-.05,1.0))):jarre(m,p+x*a+z*b,e*g.uniform(.85,1.1),['#8a5a48','#4a6c84','#a08a74'][int(g.integers(3))],i==0)
    cube(co,p+UP*.45,x,z,(.75,.45,.36))
def caisses(m,co,p,l,g):
    x,z=axes(l)
    def une(c,e,w):
        a,b=axes(l+w);FO.bloc(m,c,(a,UP,b),(e,e*.8,e),B2,MAT,.02)
        for s in(-1,1):FO.bloc(m,c+UP*s*e*.62,(a,UP,b),(e*1.04,e*.10,e*1.04),B3,MAT,.0);FO.bloc(m,c+a*s*e*.86,(a,UP,b),(e*.10,e*.82,e*1.05),B3,MAT,.0)
        cube(co,c,a,b,(e,e*.8,e))
    une(p+UP*.40-x*.35,.5,.1);une(p+UP*.32+x*.55,.4,-.2);g.random()<.6 and une(p+UP*1.12-x*.25,.4,.4)
def banc(m,co,p,l,g):
    x,z=axes(l);FO.bloc(m,p+UP*.44,(x,UP,z),(.95,.06,.24),P2,PIERRE,.03)
    for s in(-1,1):FO.bloc(m,p+x*s*.65+UP*.2,(x,UP,z),(.12,.2,.2),P1,PIERRE,.02)
    if g.random()<.4:tour(m,p+x*.4+UP*.5,[(0,0),(.07,0),(.09,.10),(.075,.10),(.06,.03)],'#a85f48',MAT,8)                  # une tasse, oubliée
    cube(co,p+UP*.25,x,z,(.95,.25,.24))
def table(m,co,p,l,g):
    x,z=axes(l);tour(m,p,[(.22,0),(.16,.06),(.07,.3),(.10,.62),(.50,.68),(.54,.74),(0,.75)],B2,MAT,12)
    for k in range(3):q=p+V(math.cos(k*2.1+l)*.85,0,math.sin(k*2.1+l)*.85);tour(m,q,[(.13,0),(.06,.2),(.16,.40),(.18,.44),(0,.45)],B1,MAT,8);a=p+(q-p)*.35+UP*.755;tour(m,a,[(.11,0),(.12,.02),(0,.015)],'#c9bda8',MAT,8);k<2 and tour(m,a+V(.02,0,.16),[(.04,0),(.055,.08),(.03,.05)],'#5a86a8',MAT,6)
    tour(m,p+UP*.75,[(.06,0),(.09,.09),(.05,.2),(.03,.22),(.045,.26)],'#8a3f4c',MAT,7);cube(co,p+UP*.38,x,z,(.4,.38,.4))
def charrette(m,co,p,l,g):
    x,z=axes(l);c=p+UP*.72;FO.bloc(m,c,(x,UP,z),(.95,.05,.42),B2,MAT,.01)
    for s in(-1,1):
        FO.bloc(m,c+z*s*.42+UP*.18,(x,UP,z),(.97,.16,.03),B1,MAT,.01);w=p+z*s*.52+UP*.50-x*.2;R=(w,x,UP,z);FO.anneau(m,R,0,0,.40,.50,.06,B3,MAT,14,-.03)
        for k in range(4):a=k*PI/4;FO.tube(m,[w-(x*math.cos(a)+UP*math.sin(a))*.42,w+(x*math.cos(a)+UP*math.sin(a))*.42],.025,B1,MAT,4,False)
        FO.tube(m,[c+z*s*.30+x*.9,c+z*s*.28+x*1.7-UP*.60],.035,B1,MAT,5)
    for k in range(5):q=c+x*g.uniform(-.7,.7)+z*g.uniform(-.25,.25)+UP*.10;tour(m,q,[(0,0),(.20,.02),(.24,.14),(.14,.28),(0,.31)],ETO[int(g.integers(6))],MAT,8)
    cube(co,p+UP*.5,x,z,(.95,.5,.5))
def arbre(m,co,p,l,g):
    """un arbre en pot, taillé en boule"""
    tour(m,p,[(.38,0),(.50,.42),(.56,.46),(.56,.56),(.44,.56),(.42,.48)],P2,PIERRE,10);tour(m,p+UP*.48,[(.44,0),(0,.04)],'#3a2c2a',MAT,10);h=g.uniform(1.0,1.6);FO.tube(m,[p+UP*.45,p+UP*(.5+h*.5)+V(.08,0,.04),p+UP*(.5+h)],[.08,.06,.05],B1,MAT,6,False);c=p+UP*(.8+h)
    for k in range(5):a=k*1.2566;q=c+V(math.cos(a)*.34,g.uniform(-.12,.2),math.sin(a)*.34);r=g.uniform(.30,.42);FO.tour(m,H(q),0,0,[(0,-r*.8),(r*.8,-r*.45),(r,.1*r),(r*.6,.75*r),(0,r)],['#2f6a62','#3d7a66','#2a5a66'][k%3],MAT,7)
    for k in range(6):a=g.uniform(0,6.28);q=c+V(math.cos(a)*.62,g.uniform(-.2,.35),math.sin(a)*.62);tour(m,q,[(0,-.05),(.06,0),(0,.06)],'#e8d9b8',MAT,5)
    cube(co,p+UP*.28,V(1,0,0),V(0,0,1),(.45,.28,.45))
def echelle(m,co,p,l,g):
    x,z=axes(l)
    for s in(-1,1):FO.tube(m,[p+x*s*.22+z*.45,p+x*s*.18+UP*2.7-z*.28],.03,B2,MAT,5)
    for k in range(7):t=(k+.6)/7.4;FO.tube(m,[p-x*.21+z*(.45-.73*t)+UP*2.7*t,p+x*.21+z*(.45-.73*t)+UP*2.7*t],.022,B1,MAT,4,False)
def paniers(m,co,p,l,g):
    x,z=axes(l)
    for a,e in((-.35,1.),(.25,.8)):q=p+x*a;tour(m,q,[(.20*e,0),(.31*e,.18*e),(.33*e,.38*e),(.28*e,.36*e),(.2*e,.2*e)],'#8f7048',MAT,9);[tour(m,q+V(math.cos(k*1.6)*.13*e,.30*e,math.sin(k*1.6)*.13*e),[(0,-.02),(.09*e,.04*e),(.07*e,.13*e),(0,.16*e)],['#a8603c','#7a8f4a','#8a3f4c'][k%3],MAT,6) for k in range(4)]
def etal(m,co,p,l,g):
    """un étal replié : la toile, les bacs, tout est resté"""
    x,z=axes(l);c1,c2=ETO[int(g.integers(5))],ETO[5];FO.bloc(m,p+UP*.46,(x,UP,z),(1.15,.46,.40),B1,MAT,.02);FO.bloc(m,p+UP*.96+z*.05,(x,UP,z),(1.25,.05,.50),B2,MAT,.01)
    for s in(-1,1):FO.tube(m,[p+x*s*1.15-z*.35,p+x*s*1.15-z*.35+UP*2.55],.035,B3,MAT,5);FO.tube(m,[p+x*s*1.15+z*.5+UP*.95,p+x*s*1.15+z*.5+UP*2.2],.03,B3,MAT,5)
    for k in range(6):
        a=-1.25+k*2.5/6;b=a+2.5/6;P=[p+x*a-z*.42+UP*2.62,p+x*b-z*.42+UP*2.62,p+x*b+z*.62+UP*2.20,p+x*a+z*.62+UP*2.20];n=UP+z*.4;m.add(P,n,[c1,c2][k%2],MAT,[(0,1,2),(0,2,3)],None,None,False);m.add(P,-n,FO.ton([c1,c2][k%2],.6),MAT,[(0,1,2),(0,2,3)],None,None,False);m.add([P[3],P[2],P[2]-UP*.22,(P[3]+P[2])/2-UP*.30,P[3]-UP*.22],z,[c1,c2][k%2],MAT,[(0,1,2),(0,2,3),(0,3,4)],None,None,False)
    for k in range(6):q=p+x*(-1.0+k*.4)+UP*1.01+z*.08;tour(m,q,[(0,0),(.14,.0),(.16,.08),(.10,.17),(0,.19)],['#a8603c','#7a8f4a','#8a3f4c','#b8904a'][int(g.integers(4))],MAT,7)
    cube(co,p+UP*.5,x,z,(1.2,.5,.45))
    if co is not None:co.append([p+x*-1.25-z*.42+UP*2.62,p+x*1.25-z*.42+UP*2.62,p+x*1.25+z*.62+UP*2.20,p+x*-1.25+z*.62+UP*2.20])
def puits(m,co,p,l,g):
    tour(m,p,[(1.25,0),(1.25,.16),(1.0,.18),(1.0,.78),(1.12,.80),(1.12,.95),(.78,.95),(.78,.2)],P2,PIERRE,14);tour(m,p+UP*.45,[(.80,0),(0,.01)],'#16305a',MAT,14);x,z=axes(l)
    for s in(-1,1):FO.tube(m,[p+x*s*.95+UP*.9,p+x*s*.95+UP*2.3,p+x*s*.5+UP*2.75,p+UP*2.85],.07,OR,NU,6,False)
    tour(m,p+UP*2.8,[(.0,-.16),(.14,0),(0,.3)],OR,NU,8);FO.tube(m,[p+UP*2.7,p+UP*1.35],.015,B3,MAT,3,False);tour(m,p+UP*1.05,[(.13,0),(.17,.28),(.15,.28),(.1,.05)],B2,MAT,8);cube(co,p+UP*.47,x,z,(.92,.47,.92))
def statue(m,co,p,l,g):
    """un Oumé de pierre : une silhouette longue, sans visage, qui montre le bas de la ville"""
    x,z=axes(l);tour(m,p,[(.95,0),(.95,.25),(.75,.3),(.70,.95),(.82,1.0),(.82,1.15),(0,1.16)],P1,PIERRE,10);q=p+UP*1.15;FO.tube(m,[q,q+UP*.9+z*.04,q+UP*1.9,q+UP*2.3],[.42,.34,.24,.13],P2,PIERRE,8);tour(m,q+UP*2.3,[(.10,0),(.22,.16),(.24,.38),(.12,.62),(0,.7)],P2,PIERRE,9)
    FO.tube(m,[q+UP*2.05+x*.2,q+UP*1.7+x*.55+z*.25,q+UP*1.25+x*.7+z*.75],[.12,.09,.05],P2,PIERRE,6);FO.tube(m,[q+UP*2.05-x*.2,q+UP*1.5-x*.42+z*.1,q+UP*1.1-x*.2+z*.35],[.12,.09,.06],P2,PIERRE,6);cube(co,p+UP*.6,x,z,(.75,.6,.75))
RUE=[jarres,caisses,banc,table,charrette,arbre,echelle,paniers,etal]
# ------------------------------------------------------------------ sur les toits
def cheminee(m,co,p,l,g):
    h=g.uniform(1.1,1.8);x,z=axes(l);FO.bloc(m,p+UP*h*.5,(x,UP,z),(.42,h*.5,.36),P1,PIERRE,.03);FO.bloc(m,p+UP*(h+.05),(x,UP,z),(.50,.07,.44),P2,PIERRE,.02)
    for s in(-1,1):tour(m,p+x*s*.2+UP*(h+.1),[(.11,0),(.14,.25),(.17,.3),(.12,.3),(.1,.05)],'#8a5a48',MAT,8)
    cube(co,p+UP*(h*.5+.05),x,z,(.46,h*.5+.05,.40))
def citerne(m,co,p,l,g):
    for k in range(3):a=k*2.09+l;FO.tube(m,[p+V(math.cos(a)*.6,0,math.sin(a)*.6),p+V(math.cos(a)*.5,.75,math.sin(a)*.5)],.05,B3,MAT,5,False)
    tour(m,p+UP*.7,[(0,0),(.66,.02),(.74,.4),(.70,1.05),(.45,1.35),(.12,1.45),(.12,1.6),(0,1.62)],'#3f6a7a',MAT,12);[tour(m,p+UP*.7,[(q,y),(q,y+.07)],OR,NU,12) for y,q in((.15,.71),(.95,.725))];cube(co,p+UP*1.0,V(1,0,0),V(0,0,1),(.6,1.0,.6))
def verriere(m,co,p,l,g):
    x,z=axes(l);FO.bloc(m,p+UP*.12,(x,UP,z),(.85,.12,.6),P2,PIERRE,.02)
    for s in(-1,1):m.add([p-x*.78+z*s*.55+UP*.24,p+x*.78+z*s*.55+UP*.24,p+x*.78+UP*.72,p-x*.78+UP*.72],z*s+UP,'#d08c40',LUEUR,[(0,1,2),(0,2,3)],None,None,False);m.add([p+x*s*.78+z*.55+UP*.24,p+x*s*.78-z*.55+UP*.24,p+x*s*.78+UP*.72],x*s,P2,PIERRE,[(0,1,2)],None,None,False);[FO.tube(m,[p+x*a*.78+z*s*.57+UP*.24,p+x*a*.78+UP*.74],.03,B3,MAT,3,False) for a in(-1,-.33,.33,1)]
    cube(co,p+UP*.36,x,z,(.85,.36,.4))
def potager(m,co,p,l,g):
    x,z=axes(l);FO.bloc(m,p+UP*.18,(x,UP,z),(.95,.18,.42),B1,MAT,.01);FO.plaque(m,(p,x,z,UP),0,0,.88,.36,'#3a2c2a',MAT,.0,.37)
    for k in range(8):q=p+x*(-.75+.5*(k%4))+z*(.17 if k<4 else -.17)+UP*.36;a=g.uniform(0,6);[m.add([q,q+V(math.cos(a+j*2.1),1.4,math.sin(a+j*2.1))*.17,q+V(math.cos(a+j*2.1+.6),.5,math.sin(a+j*2.1+.6))*.2],UP,['#3f7d62','#4f8f6a','#2f6a62'][j],MAT,[(0,1,2),(2,1,0)],None,None,False) for j in range(3)]
    cube(co,p+UP*.18,x,z,(.95,.18,.42))
def coussins(m,co,p,l,g):
    """on dormait dehors, l'été"""
    x,z=axes(l);FO.tour(m,H(p),0,0,[(1.0,0),(1.0,.03),(0,.04)],ETO[int(g.integers(5))],MAT,16);FO.anneau(m,H(p+UP*.035),0,0,.70,.80,.01,ETO[5],MAT,16)
    for k in range(4):a=k*1.57+l;tour(m,p+V(math.cos(a)*.62,.03,math.sin(a)*.62),[(0,0),(.24,.02),(.28,.09),(.2,.17),(0,.19)],ETO[int(g.integers(6))],MAT,9)
    tour(m,p+UP*.04,[(.05,0),(.09,.10),(.06,.22),(.03,.26),(.05,.3)],'#5a86a8',MAT,7)
def lunette(m,co,p,l,g):
    x,z=axes(l)
    for k in range(3):a=k*2.09+l;FO.tube(m,[p+V(math.cos(a)*.38,0,math.sin(a)*.38),p+UP*1.05],.022,B2,MAT,4,False)
    FO.tube(m,[p+UP*1.1-z*.35-UP*.12,p+UP*1.1+z*.2+UP*.07,p+UP*1.1+z*.55+UP*.2],[.05,.07,.10],OR,NU,8)
def linge(m,a,b,g,y=0.):
    """une corde d'une façade à l'autre, et ce qui y sèche depuis mille ans"""
    P=FO.pend(a,b,.35,8);FO.tube(m,P,.012,'#8a8478',MAT,3,False);d=b-a;L=np.linalg.norm(d);u=d/L;n=FO.unit(np.cross(u,UP));t=.7
    while t<L-1.0:
        w=g.uniform(.35,.65);h=g.uniform(.5,.95);f=lambda s:a+d*(s/L)-UP*.35*4*(s/L)*(1-s/L);c=ETO[int(g.integers(6))];q=[f(t),f(t+w),f(t+w)-UP*h+n*g.normal()*.06,f(t)-UP*h+n*g.normal()*.06];m.add(q,n,c,MAT,[(0,1,2),(0,2,3)],None,None,False);m.add(q,-n,FO.ton(c,.85),MAT,[(0,1,2),(0,2,3)],None,None,False);t+=w+g.uniform(.12,.5)
def guirlande(m,a,b,g):
    P=FO.pend(a,b,.5,10);FO.tube(m,P,.012,'#5a4a3a',MAT,3,False)
    for p in P[1:-1]:tour(m,p-UP*.20,[(0,-.10),(.075,-.04),(.085,.05),(0,.13)],FEU,LUEUR,6)
    return P[len(P)//2]
def marque(m,R,n):
    """à la craie, près de chaque porte : un cercle, et le rang dans l'ordre du départ"""
    q=FO.dep(R,1.32,1.55,.055);FO.anneau(m,q,0,0,.13,.165,.004,'#c9ccd4',MAT,14)
    for k in range(n):a=PI/2-k*2*PI/9;FO.plaque(m,FO.dep(q,math.cos(a)*.215,math.sin(a)*.215,0,a),0,0,.035,.013,'#c9ccd4',MAT,.0,.004)
TOIT=[cheminee,citerne,verriere,potager,coussins,lunette]
