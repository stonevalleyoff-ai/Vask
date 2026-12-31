# de quoi habiller un recoin creusé dans la roche : on cherche la paroi, le plafond, et on y accroche des choses.
# RE=Recoin(dens) dans extra() d'une zone, puis RE.paroi(Q,angle,hauteur), RE.lueurs(...), RE.racines(...), etc.
import math,numpy as np,formes as FO,vide_pieces_formes as VF
up=np.array([0,1.,0]);X1,Z1=np.array([1.,0,0]),np.array([0,0,1.]);RAD=math.pi/180
BOIS=['#6b4a32','#8a6242','#5a3d2c','#7a5638'];FEUILLES=['#2f7a52','#4f9a5c','#3a6f58'];HERBES=['#5d7f4a','#8a9a52','#b0894a'];ROCHES=['#6a7f86','#7f7f86','#5d6f80','#93857a']
H=lambda p:(np.array(p,float),X1,-Z1,up)
rond=lambda a,d:np.array([math.cos(a)*d,0,math.sin(a)*d])
class Recoin:
    def __init__(s,dens):s.dens=dens
    def libre(s,p):return s.dens(np.array(p,float)[None])[0]<-.25
    def paroi(s,Q,deg,h,k0=1.5,k1=5.4):
        """la roche dans cette direction : un repère posé dessus, tourné vers la salle"""
        w=np.array([math.cos(deg*RAD),0,math.sin(deg*RAD)]);k=next((k_ for k_ in np.arange(k0,k1,.05) if s.dens((Q+up*h+w*k_)[None])[0]>0),None)
        if k is None:return None
        q=Q+up*h+w*k;n=-np.array([s.dens((q+e*.25)[None])[0]-s.dens((q-e*.25)[None])[0] for e in(X1,Z1)]);n=np.array([n[0],0,n[1]]);n=n/np.linalg.norm(n) if np.linalg.norm(n)>1e-3 else -w
        return q,np.cross(up,n),up,n
    def plafond(s,q,h0=1.8,h1=7.):return next((y for y in np.arange(h0,h1,.05) if s.dens((q+up*y)[None])[0]>0),None)
    def sol(s,q):y=next((y for y in np.arange(.6,-1.2,-.03) if s.dens((q+up*y)[None])[0]>0),0.);return q+up*(y+.02)
    def panier(s,m,p,e=1.,c='#b98f55',c2='#7d5a34'):
        FO.tour(m,H(p),0,0,[(.0,.02),(.20*e,0),(.30*e,.16*e),(.33*e,.34*e),(.29*e,.46*e),(.25*e,.44*e),(.20*e,.12*e)],c,FO.MAT,12)
        for y,q in((.10,.262),(.24,.322),(.44,.298)):FO.anneau(m,H(p+up*(y*e-.02)),0,0,q*e-.02,q*e+.025,.05*e,c2,FO.MAT,12)
    def touffe(s,m,q,l,r,tons=FEUILLES,n=5):
        for k in range(n):a=k*math.tau/n+r.uniform(-.3,.3);d=rond(a,1.);L=l*r.uniform(.6,1.);FO.tube(m,[q,q+d*.07-up*L*.4,q+d*.10-up*L*.8,q+d*.05-up*L],[.028,.045,.035,.004],tons[k%len(tons)],FO.MAT,4,False)
    def etageres(s,m,q,n,e=1.,c='#187a70',tons=('#c86a4a','#d98a52','#b65a52','#e0a468')):
        """des champignons en assiettes, lumineux dessous"""
        u=np.cross(up,n)
        for k,(x,y,g) in enumerate(((0,0,1.),(.34,.20,.72),(-.30,.26,.62),(.10,.44,.5))):
            t=q+u*x*e+up*y*e+n*.02;G=.30*g*e;FO.tour(m,(t,u,-n,up),0,0,[(.0,-.34*G),(.35*G,-.26*G),(.98*G,.02*G),(1.04*G,.16*G)],c,FO.LUEUR,12);FO.tour(m,(t,u,-n,up),0,0,[(1.04*G,.16*G),(.98*G,.34*G),(.55*G,.52*G),(.0,.58*G)],tons[k],FO.MAT,12)
    def cristaux(s,m,q,n,r,tons=('#4fa8d8','#247a9e','#5fc4e6','#1a8496','#4f9ad0'),roc=ROCHES):
        u=np.cross(up,n)
        for j in range(3):VF.caillou(m,q+u*(j-1)*.34-up*.12-n*.10,r.uniform(.30,.50),r,roc[j%len(roc)],9)
        for j in range(5):FO.eclat(m,q+u*(j-2)*.17-n*.05,FO.unit(up*.8+n*.7+u*(j-2)*.42),[.45,.8,1.15,.7,.4][j]*r.uniform(.85,1.1),[.08,.12,.16,.11,.08][j],tons[j],r,FO.LUEUR if j in(1,3) else FO.MAT)
    def racines(s,m,q,n,r,nb=5,bois=BOIS):
        u=np.cross(up,n)
        for j in range(nb):p=q+u*(j-(nb-1)/2)*.36+up*r.uniform(.5,1.4);x=.12*math.sin(j*2.+q[0]);FO.tube(m,[p-n*.5+up*1.3,p-n*.06+up*.5,p+n*.10-up*.4+u*x,p+n*.10-up*1.1-u*x,p+n*.16-up*1.7+u*x*.5,p+n*.22-up*r.uniform(2.,2.7)],[.15,.13,.10,.075,.045,.006],bois[j%len(bois)],FO.MAT,7,False)
    def racine_plafond(s,m,q,y,k,bois=BOIS,e=1.):FO.tube(m,[q+up*(y+.9)]+[q+up*(y+.1-j*.36*e)+X1*.07*e*j*math.sin(j*.8+k)+Z1*.06*e*j*math.cos(j*.7+k) for j in range(6)],[e**.5*w for w in(.20,.17,.13,.09,.06,.035,.006)],bois[k%len(bois)],FO.MAT,6,False)
    def stalactite(s,m,q,y,l,c='#5d6f80'):FO.tour(m,(q+up*(y+.25),X1,Z1,-up),0,0,[(.42,0),(.30,.25*l),(.16,.6*l),(.05,.95*l),(0,l+.25)],c,FO.PIERRE,8)
    def champi(s,m,q,r,tons=('#187a70','#26784a')):
        for j in range(4):t=q+rond(j*1.7+q[0],.32);e=r.uniform(.5,1.);FO.tour(m,H(t),0,0,[(.05*e,0),(.04*e,.20*e)],'#d8e6d0',FO.MAT,7);FO.tour(m,H(t+up*.18*e),0,0,[(.0,-.02),(.15*e,.0),(.17*e,.05*e),(.10*e,.13*e),(0,.16*e)],tons[j%2],FO.LUEUR,9)
    def tapis(s,m,q,ray,tons,k=FO.MAT):
        """un tapis tissé : des ronds, et rien d'autre"""
        FO.tour(m,H(q+up*.02),0,0,[(ray,0),(ray,.02),(0,.03)],tons[0],k,22)
        for q0,q1,c in((.78,.88,tons[1]),(.42,.54,tons[2])):FO.anneau(m,H(q+up*.045),0,0,q0*ray,q1*ray,.012,c,k,22)
    def tasse(s,m,q,e,c,eau=None):
        FO.tour(m,H(q),0,0,[(.05*e,0),(.10*e,.04*e),(.12*e,.14*e),(.105*e,.14*e),(.085*e,.06*e)],c,FO.MAT,9)
        if eau:FO.disque(m,H(q),0,0,.10*e,eau,FO.LUEUR,9,.10*e)
    # ------------------------------------------------------------------ ce qu'on y pose : chaque chose prend (m, endroit, r)
    def murs(s,Q,n=10,h=1.0,k0=.8,k1=5.,a0=0.):
        """les pans de mur libres autour de Q, repères au pied du mur"""
        L=[]
        for i in range(n):
            R=s.paroi(Q,a0+i*360./n,h,k0,k1)
            if R is None or not s.libre(R[0]+R[3]*.6):continue
            q=s.sol(np.array([R[0][0],Q[1],R[0][2]])+R[3]*.35)-R[3]*.35;L.append((q,R[1],up,R[3]))
        return L
    def plein(s,R,y,l):
        """le mur est-il bien plein à cette hauteur ? (pas de décor accroché devant une fenêtre)"""
        return all(s.dens((FO.pt(R,x,y+h,-.45))[None])[0]>0 for x in(-l,0,l) for h in(-.4,.4))
    def garnir(s,m,Q,r,murs=(),sol=(),plafond=(),n=10,k1=5.,a0=0.,ray=.62,h=1.0,k0=.8):
        W=s.murs(Q,n,h,k0,k1,a0)
        for i,R in enumerate(W):
            if murs:f=murs[i%len(murs)];f and f(m,R,r)
        for i,f in enumerate(sol):
            if not W:break
            R=W[(i*3+1)%len(W)];d=(R[0]-Q)*(1,0,1);l=np.linalg.norm(d);u=np.cross(up,d/(l+1e-6));p=s.sol(Q+d*(ray if i%2 else ray*.9)+u*[.35,-.35,.15][i%3])
            if s.libre(p+up*.5):f(m,p,r)
        j=0
        for i,f in enumerate(plafond):
            q=Q+rond(i*2.4+a0*RAD,.5+(k1*.62)*((i*.618)%1));y=s.plafond(q,1.5,7.)
            if y is not None and s.libre(q+up*(y-.4)):f(m,q+up*y,r)
        return W
    # --- les petites choses
    def pot(s,m,t,r,e=.7,c=None):c=c or ['#a4583c','#58a082','#c78a52','#3f4f96','#e6d6b2'][int(r.integers(5))];FO.tour(m,H(t),0,0,[(.09*e,0),(.19*e,.12*e),(.20*e,.28*e),(.11*e,.44*e),(.08*e,.48*e),(.12*e,.54*e)],c,FO.MAT,9)
    def bobine(s,m,t,e,c):FO.tour(m,H(t),0,0,[(0,0),(.13*e,0),(.13*e,.03*e),(.05*e,.04*e),(.05*e,.30*e),(.13*e,.31*e),(.13*e,.34*e),(0,.34*e)],'#8a6242',FO.MAT,9);FO.tour(m,H(t),0,0,[(.05*e,.045*e),(.11*e,.07*e),(.12*e,.17*e),(.11*e,.27*e),(.05*e,.30*e)],c,FO.MAT,9)
    def echeveau(s,m,q,l,c):P=[q+X1*.09*math.cos(a)-up*l*(.5-.5*math.sin(a)) for a in np.linspace(math.pi/2,math.pi*2.5,11)];FO.tube(m,P,.05,c,FO.MAT,5,False)
    def corde(s,m,t,e=1.,c='#c9b791'):[FO.anneau(m,H(t+up*.055*j*e),0,0,(.16+.02*(j%2))*e,(.27+.02*(j%2))*e,.055*e,c,FO.MAT,14) for j in range(4)]
    def tabouret(s,m,p,e=1.,c='#8a6242'):
        FO.tour(m,H(p+up*.40*e),0,0,[(0,0),(.22*e,0),(.24*e,.03*e),(.22*e,.08*e),(0,.09*e)],c,FO.MAT,12);[FO.tube(m,[p+rond(j*2.1,.24*e),p+rond(j*2.1,.12*e)+up*.42*e],[.03,.035],c,FO.MAT,5,False) for j in range(3)]
    def table(s,m,p,ray=.6,h=.7,c='#8a6242',k=FO.MAT):FO.tour(m,H(p),0,0,[(ray*.42,0),(ray*.30,.06),(ray*.14,h*.35),(ray*.2,h*.8),(ray*.96,h*.88),(ray,h),(0,h+.01)],c,k,16)
    def tonneau(s,m,p,e=1.,c='#8a6242',c2='#5b6470'):
        FO.tour(m,H(p),0,0,[(0,0),(.26*e,0),(.33*e,.22*e),(.35*e,.45*e),(.33*e,.68*e),(.26*e,.90*e),(.23*e,.86*e),(0,.85*e)],c,FO.MAT,12);[FO.anneau(m,H(p+up*(y-.03)*e),0,0,.28*e,q*e,.06*e,c2,FO.NU,12) for y,q in((.14,.325),(.76,.325))]
    def caisse(s,m,p,a,e=1.,c='#8a6242',c2='#5a3d2c'):
        x=np.array([math.cos(a),0,math.sin(a)]);z=np.cross(x,up);t=p+up*.30*e;FO.bloc(m,t,(x,up,z),(.36*e,.28*e,.28*e),c,FO.MAT,.02)
        for i in(-1,1):
            for j in(-1,1):FO.bloc(m,t+up*i*.26*e+z*j*.27*e,(x,up,z),(.38*e,.045*e,.03*e),c2,FO.MAT,.01);FO.bloc(m,t+x*i*.34*e+z*j*.275*e,(x,up,z),(.045*e,.30*e,.03*e),c2,FO.MAT,.01)
    def coussin(s,m,p,e,c):FO.tour(m,H(p),0,0,[(0,0),(.28*e,.02),(.34*e,.10*e),(.26*e,.20*e),(0,.23*e)],c,FO.MAT,10)
    def os(s,m,p,a,l,c='#e8dcc4'):d=rond(a,1.);FO.tube(m,[p-d*l/2,p+up*.03,p+d*l/2],[.045,.03,.045],c,FO.MAT,6);[FO.tour(m,H(p+d*l/2*i+np.cross(up,d)*.035*j-up*.04),0,0,[(0,0),(.05,.03),(.05,.07),(0,.10)],c,FO.MAT,7) for i in(-1,1) for j in(-1,1)]
    def oeuf(s,m,p,e,c):FO.tour(m,H(p),0,0,[(0,0),(.13*e,.05*e),(.17*e,.16*e),(.14*e,.29*e),(.07*e,.38*e),(0,.41*e)],c,FO.MAT,11)
    def plume(s,m,p,a,l,c,c2='#e8dcc4'):
        d=FO.unit(rond(a,1.)+up*.22);v=np.cross(up,d);n=np.cross(d,v);FO.feuille(m,(p,d,v,n if n[1]>0 else -n),[(0,0),(l*.3,l*.10),(l*.8,l*.11),(l,0),(l*.8,-l*.09),(l*.3,-l*.08)],c,FO.MAT,.012);FO.tube(m,[p-d*l*.12+up*.01,p+d*l*.95+up*.015],[.012,.004],c2,FO.MAT,4,False)
    def coquille(s,m,p,e,c,c2):[FO.tour(m,(p+up*.10*e,rond(j*.9,1.),up,np.cross(rond(j*.9,1.),up)),0,0,[(0,-.12*e+.05*j*e),(.13*e-.03*j*e,-.02*e+.05*j*e),(0,.06*e+.06*j*e)],[c,c2][j%2],FO.MAT,9) for j in range(3)]
    def bougie(s,m,t,e=1.):FO.tour(m,H(t),0,0,[(.05*e,0),(.045*e,.16*e),(.0,.17*e)],'#e6d6b2',FO.MAT,7);FO.tour(m,H(t+up*.17*e),0,0,[(.0,0),(.022*e,.03*e),(.0,.09*e)],'#d88a2c',FO.LUEUR,5)
    # --- contre les murs
    def rayons(s,poser,larg=1.6,ys=(.55,1.1,1.65),pas=.30,bois=BOIS[1],k=FO.MAT,prof=.24):
        def f(m,R,r):
            for y in ys:
                FO.bloc(m,FO.pt(R,0,y,prof*.5),(R[1],up,R[3]),(larg/2,.035,prof),bois,k,.012);[FO.bloc(m,FO.pt(R,i*larg*.36,y-.10,prof*.3),(R[1],up,R[3]),(.035,.08,prof*.7),BOIS[2],FO.MAT,.012) for i in(-1,1)]
                nb=int(larg/pas);[r.random()<.88 and poser[(j+int(y*7))%len(poser)](m,FO.pt(R,(j-(nb-1)/2)*pas+r.uniform(-.03,.03),y+.035,prof*.75),r) for j in range(nb)]
        return f
    def tenture(s,c1,c2,c3,l=.62,h=1.75,y=2.35):
        def f(m,R,r):
            if not s.plein(R,y-h/2,l):return
            q=FO.pt(R,0,y,.10+l*l*.22);u,n=R[1],R[3];FO.tube(m,[q-u*(l+.12),q+u*(l+.12)],.032,BOIS[2],FO.MAT,6);T=(q-up*h/2,u,up,n);FO.plaque(m,T,0,0,l,h/2,c1,FO.MAT,.03)
            for k in range(3):FO.plaque(m,T,0,h*(.32-k*.32),l*(.86-.12*k),h*.028,c2,FO.MAT,.01,.02)
            FO.anneau(m,T,0,h*.16,l*.24,l*.36,.02,c3,FO.MAT,16,.02);FO.disque(m,T,0,-h*.16,l*.22,c3,FO.MAT,12,.03)
            for k in range(7):FO.tube(m,[q-u*l*(.9-k*.3)-up*h,q-u*l*(.9-k*.3)-up*(h+.16)],.018,c2,FO.MAT,4,False)
        return f
    def m_racines(s,m,R,r):s.racines(m,R[0]+up*1.5,R[3],r,4)
    def m_champi(s,c='#187a70',y=1.5):
        def f(m,R,r):s.etageres(m,R[0]+up*(y+r.uniform(-.3,.5)),R[3],1.2,c);s.touffe(m,R[0]+up*(y-.4)+R[3]*.12,.8,r,n=6)
        return f
    def m_cristaux(s,tons=('#4fa8d8','#247a9e','#5fc4e6','#1a8496','#4f9ad0'),roc=ROCHES,y=.4):return lambda m,R,r:s.cristaux(m,R[0]+up*(y+r.uniform(0,1.4)),R[3],r,tons,roc)
    def m_gravure(s,c='#e0a83c',c2='#c9bb9f',y=1.6):
        def f(m,R,r):
            if not s.plein(R,y,.6):return
            for q0,q1,cc,k in((.52,.62,c2,FO.PIERRE),(.38,.43,c,FO.LUEUR),(.10,.20,c2,FO.PIERRE)):FO.anneau(m,R,0,y,q0,q1,.05,cc,k,22)
            for j in range(8):a=j*math.pi/4;FO.bloc(m,FO.pt(R,math.cos(a)*.76,y+math.sin(a)*.76,.03),(R[1]*math.cos(a)+up*math.sin(a),up*math.cos(a)-R[1]*math.sin(a),R[3]),(.09,.025,.03),[c2,c][j%2],FO.PIERRE,.008)
        return f
    def m_rouleaux(s,tons):
        """des rouleaux d'étoffe debout contre le mur"""
        def f(m,R,r):
            for j in range(7):
                a=FO.pt(R,(j-3)*.23,0,.46+.05*(j%2));h=r.uniform(1.2,1.9);b=FO.pt(R,(j-3)*.21,h,.12);c=tons[j%len(tons)];FO.tube(m,[a,b],r.uniform(.09,.13),c,FO.MAT,9);d=FO.unit(b-a);FO.tube(m,[a-d*.05,b+d*.10],.04,BOIS[1],FO.MAT,6);FO.tube(m,[a+d*h*.5-d*.05,a+d*h*.5+d*.05],.135,tons[(j+2)%len(tons)],FO.MAT,9,False)
        return f
    def m_metier(s,c1,c2,c3):
        """un métier à tisser, l'ouvrage resté dessus"""
        def f(m,R,r):
            z=.55
            for i in(-1,1):FO.tube(m,[FO.pt(R,i*.85,0,z+.25),FO.pt(R,i*.85,2.1,z)],.055,BOIS[1],FO.MAT,7);FO.tube(m,[FO.pt(R,i*.85,.02,z-.35),FO.pt(R,i*.85,1.3,z+.05)],.04,BOIS[2],FO.MAT,6)
            for y in(2.0,.55):FO.tube(m,[FO.pt(R,-1.0,y,z+.02+.15*(y<1)),FO.pt(R,1.0,y,z+.02+.15*(y<1))],.06,BOIS[3],FO.MAT,8)
            for j in range(19):x=-.72+j*.08;FO.tube(m,[FO.pt(R,x,.58,z+.20),FO.pt(R,x,1.98,z+.05)],.009,'#e6d6b2',FO.MAT,3,False)
            T=FO.dep(R,0,.93,z+.205);FO.plaque(m,T,0,0,.76,.36,c1,FO.MAT,.01);[FO.plaque(m,T,0,-.26+.17*k,.76,.03,[c2,c3][k%2],FO.MAT,.008,.012) for k in range(4)];[FO.disque(m,T,-.54+.36*k,.02,.07,c3,FO.MAT,8,.016) for k in range(4)]
            for j in range(3):s.bobine(m,FO.pt(R,-.5+.45*j,.0,z+.62+.1*(j%2)),1.,[c1,c2,c3][j])
        return f
    def m_carte(s,w=.8,h=.55,y=1.5):
        def f(m,R,r):
            T=FO.dep(R,0,y,.05);FO.plaque(m,T,0,0,w,h,'#d8c69c',FO.MAT,.03);P=[FO.pt(T,-w*.8+k*w*.26,h*.5*math.sin(k*1.4+R[0][0]),.02) for k in range(7)];FO.tube(m,P,.014,'#3a4a68',FO.MAT,4,False)
            for k in range(6):FO.anneau(m,T,w*(-.7+.28*k),h*.55*math.cos(k*2.),.035,.06,.01,['#c4382c','#3a4a68'][k%2],FO.MAT,10,.015)
            for i in(-1,1):
                for j in(-1,1):FO.disque(m,T,i*w*.92,j*h*.88,.03,'#e0a83c',FO.PIERRE,7,.02)
        return f
    def m_filet(s,c='#c9b791',flot=('#c86a4a','#e6d6b2','#3f4f96')):
        def f(m,R,r):
            A_,B_=FO.pt(R,-1.05,2.3,.12),FO.pt(R,1.05,2.15,.12);n=9
            haut=FO.pend(A_,B_,.25,n);bas=FO.pend(FO.pt(R,-.9,.75,.30),FO.pt(R,.95,.55,.34),.25,n);FO.tube(m,haut,.025,c,FO.MAT,4,False)
            for i in range(n+1):FO.tube(m,[haut[i],haut[i]*.5+bas[i]*.5+R[3]*.05,bas[i]],.009,c,FO.MAT,3,False)
            for k in range(1,7):FO.tube(m,[haut[i]*(1-k/6)+bas[i]*k/6+R[3]*.05*math.sin(k*math.pi/6) for i in range(n+1)],.009,c,FO.MAT,3,False)
            for i in range(0,n+1,2):FO.tour(m,H(bas[i]-up*.10),0,0,[(0,0),(.09,.04),(.11,.11),(.09,.18),(0,.22)],flot[i//2%3],FO.MAT,9)
        return f
    def m_echelle(s,h=2.4,c=BOIS[1]):
        def f(m,R,r):
            for i in(-1,1):FO.tube(m,[FO.pt(R,i*.26,0,.7),FO.pt(R,i*.22,h,.10)],.035,c,FO.MAT,6)
            for k in range(6):t=(k+.6)/6.5;FO.tube(m,[FO.pt(R,-.28+.04*t,h*t,.7-.6*t),FO.pt(R,.28-.04*t,h*t,.7-.6*t)],.025,BOIS[2],FO.MAT,5)
        return f
    def m_patere(s,quoi):
        """une rangée de chevilles, et ce qui y pend"""
        def f(m,R,r):
            FO.bloc(m,FO.pt(R,0,1.95,.05),(R[1],up,R[3]),(.85,.06,.04),BOIS[1],FO.MAT,.012)
            for k in range(5):q=FO.pt(R,-.68+.34*k,1.93,.18);FO.tube(m,[FO.pt(R,-.68+.34*k,1.95,.05),q+up*.03],.018,BOIS[2],FO.MAT,5);quoi[k%len(quoi)](m,q,r)
        return f
    # --- la nature, partout où il reste de la place
    def nature(s,m,Q,r,ray=3.,roc=ROCHES,sols=('#4a3a34','#3f7a5a','#56453f'),n_sol=9,n_haut=12,lum=True,tons=('#187a70','#26784a')):
        for k in range(n_sol):
            a=k*2.4+1.1;q=s.sol(Q+rond(a,ray*(.45+.5*((k*.618)%1))))
            if not s.libre(q+up*.45):continue
            FO.tache(m,H(q),0,0,ray*[.22,.16,.27][k%3],sols[k%3],r,FO.MAT,13,.008+.003*k)
            if k%3==1 and lum:s.champi(m,q,r,tons)
            elif k%3==2:[VF.caillou(m,q+np.array([r.normal()*.28,.05,r.normal()*.28]),r.uniform(.10,.26),r,roc[j%len(roc)],9) for j in range(3)]
        for k in range(n_haut):
            q=Q+rond(k*2.4+.3,ray*(.2+.75*((k*.618)%1)));y=s.plafond(q,1.4,7.)
            if y is None or not s.libre(q+up*(y-.35)):continue
            if k%3==0:s.stalactite(m,q,y,r.uniform(.3,.8),roc[k%len(roc)])
            elif k%3==1:s.touffe(m,q+up*(y+.05),min(.9,y-1.7) if y>2.1 else .3,r,n=5)
            elif y>2.3:s.racine_plafond(m,q,y,k,e=min(1.,(y-1.85)/1.9))
    # ------------------------------------------------------------------ les pièces rares
    def hamac(s,m,A,B,c,c2):
        A,B=np.array(A,float),np.array(B,float);d=FO.unit(B-A);w=np.cross(up,d);P=[];F=[]
        for i in range(11):
            t=.08+.84*i/10;q=A*(1-t)+B*t-up*4*.55*t*(1-t);l=.42*math.sin(math.pi*t)**.5
            P+=[q-w*l+up*.10,q-w*l*.5,q-up*.05,q+w*l*.5,q+w*l+up*.10]
        for i in range(10):
            for j in range(4):a=i*5+j;F+=[(a,a+1,a+6),(a,a+6,a+5)]
        m.add(P,up,c,FO.MAT,F);m.add([p-up*.012 for p in P],-up,c2,FO.MAT,F)
        for E,i in((A,0),(B,50)):[FO.tube(m,[E,P[i+j]],.012,'#c9b791',FO.MAT,3,False) for j in(0,2,4)]
    def barque(s,m,p,a,l,c,c2):
        x=rond(a,1.);z=np.cross(x,up);n=13;k=7;P=[];N=[];F=[]
        for i in range(n):
            t=i/(n-1)*2-1;w=.27*l*(1-abs(t)**2.6);h=.24*l*(.75+.55*abs(t)**2.2)
            for j in range(k):b=math.pi*j/(k-1);P.append(p+x*t*l/2*(1+.06*abs(t))+z*math.cos(b)*w+up*(h-math.sin(b)*h*(1-.55*abs(t)**3)));N.append(z*math.cos(b)-up*math.sin(b)+x*t*.4)
        for i in range(n-1):
            for j in range(k-1):q=i*k+j;F+=[(q,q+1,q+k+1),(q,q+k+1,q+k)]
        m.add(P,N,c,FO.MAT,F);m.add([q+(p+up*.3-q)*.03 for q in P],[-v for v in N],c2,FO.MAT,F)
        for j in(0,k-1):FO.tube(m,[P[i*k+j] for i in range(n)],.045,c2,FO.MAT,6)
        for t in(-.35,.25):FO.bloc(m,p+x*t*l/2+up*.19*l,(z,up,x),(.25*l*(1-abs(t)**2.6),.03,.13),BOIS[1],FO.MAT,.012)
    def casque(s,m,t,n,e=1.,c='#b9824a'):
        """un casque de plongeur : une boule de cuivre, un hublot, un filet d'or"""
        u=np.cross(up,n);FO.tour(m,H(t),0,0,[(.20*e,0),(.22*e,.05*e),(.17*e,.08*e),(.21*e,.16*e),(.23*e,.26*e),(.20*e,.38*e),(.11*e,.46*e),(0,.48*e)],c,FO.NU,13);T=(t+up*.26*e+n*.17*e,u,up,n)
        FO.anneau(m,T,0,0,.10*e,.145*e,.08*e,'#e0a83c',FO.PIERRE,14);FO.disque(m,T,0,0,.105*e,'#2c5f78',FO.MAT,12,.05*e);FO.tour(m,H(t+up*.47*e),0,0,[(.03*e,0),(.03*e,.05*e),(.05*e,.07*e),(0,.09*e)],'#e0a83c',FO.PIERRE,7)
    def cerf_volant(s,m,R,y,l,c,c2,c3):
        T=FO.dep(R,0,y,.10);P=[(0,l),(l*.62,l*.15),(0,-l*1.1),(-l*.62,l*.15)];FO.feuille(m,T,P,c,FO.MAT,.02);FO.plat(m,T,[(0,l*.8),(l*.40,l*.14),(0,-l*.2),(-l*.40,l*.14)],c2,FO.MAT,.012);FO.anneau(m,T,0,l*.14,l*.10,l*.17,.02,c3,FO.MAT,14,.014)
        FO.tube(m,[FO.pt(T,0,l*1.02,.02),FO.pt(T,0,-l*1.12,.02)],.018,BOIS[1],FO.MAT,5);Q=[FO.pt(T,.12*math.sin(k*1.3),-l*1.1-k*.13,.03) for k in range(7)];FO.tube(m,Q,.010,'#c9b791',FO.MAT,3,False);[FO.plaque(m,(q,R[1],up,R[3]),0,0,.09,.035,[c,c2,c3][k%3],FO.MAT,.01,.01) for k,q in enumerate(Q[1:])]
    def longue_vue(s,m,p,d,e=1.):
        d=FO.unit(np.array(d,float)+up*.10);c=p+up*1.18*e;[FO.tube(m,[p+rond(j*2.1+.4,.42*e),c-up*.08*e],[.035,.03],BOIS[1],FO.MAT,6) for j in range(3)];FO.tour(m,H(c-up*.12*e),0,0,[(.09*e,0),(.11*e,.06*e),(.07*e,.12*e)],'#e0a83c',FO.PIERRE,9)
        v=FO.unit(np.cross(np.cross(up,d),d))*-1;u=np.cross(v,d);R=(c-d*.55*e,u,v,d);FO.tour(m,R,0,0,[(0,0),(.075*e,0),(.085*e,.05*e),(.055*e,.09*e),(.06*e,.42*e),(.085*e,.44*e),(.085*e,.52*e),(.075*e,.54*e),(.09*e,1.0*e),(.13*e,1.04*e),(.14*e,1.16*e),(.10*e,1.16*e),(.09*e,1.10*e)],'#c9bb9f',FO.PIERRE,12)
        for z in(.44,1.04):FO.anneau(m,FO.dep(R,0,0,z*e),0,0,.08*e,(.10 if z<.5 else .15)*e,.05*e,'#e0a83c',FO.PIERRE,12)
    def cuve(s,m,p,e,c,c2='#c9bb9f'):FO.tour(m,H(p),0,0,[(0,0),(.40*e,0),(.52*e,.12*e),(.56*e,.55*e),(.62*e,.60*e),(.60*e,.68*e),(.48*e,.66*e),(.46*e,.54*e)],c2,FO.PIERRE,16);FO.disque(m,H(p),0,0,.48*e,c,FO.MAT,16,.56*e);FO.tube(m,[p+up*.5*e+X1*.1,p+up*1.15*e+X1*.42*e+Z1*.2*e],.03,BOIS[1],FO.MAT,6)
    def dynamite(s,m,t,r,e=1.):
        a=r.uniform(0,3.);d=rond(a,1.);w=np.cross(up,d);[FO.tube(m,[t+w*x*e+up*y*e-d*.13*e,t+w*x*e+up*y*e+d*.13*e],.038*e,'#b8402e',FO.MAT,7) for x,y in((-.04,.04),(.04,.04),(0,.11))];FO.tube(m,[t+up*.10*e+d*.13*e,t+up*.17*e+d*.20*e,t+up*.12*e+d*.28*e],.010,'#e6d6b2',FO.MAT,4,False);FO.bloc(m,t+up*.07*e,(d,up,w),(.02*e,.085*e,.09*e),'#3a3432',FO.MAT,.008)
    def nid(s,m,p,ray,r,c='#c9a85e'):
        for k in range(46):a=r.uniform(0,6.283);q=p+rond(a,ray*r.uniform(.70,1.02))+up*r.uniform(.02,.30);d=FO.unit(rond(a+math.pi/2+r.normal()*.35,1.)+up*r.normal()*.22);l=ray*r.uniform(.25,.5);FO.tube(m,[q-d*l,q+up*.03,q+d*l],[.02,.03,.012],[c,'#8a6242','#a98a4e','#6b4a32'][k%4],FO.MAT,4,False)
        FO.tour(m,H(p),0,0,[(ray*.82,.10),(ray*.5,.04),(0,.03)],c,FO.MAT,16)
    # ------------------------------------------------------------------ les galeries : on y passe, donc rien au milieu
    def galerie(s,m,P,r,murs=(),haut=(),pied=(),pas=1.7,debut=.6,h=1.1,kmax=4.4):
        """le long d'un chemin : des choses aux murs, au plafond, au pied des murs ; le passage reste libre"""
        P=[np.array(p,float) for p in P];L=np.r_[0,np.cumsum([np.linalg.norm(b-a) for a,b in zip(P[:-1],P[1:])])]
        for i,d in enumerate(np.arange(debut,L[-1]-.3,pas)):
            k=int(np.searchsorted(L,d,'right')-1);k=min(k,len(P)-2);t=(d-L[k])/(L[k+1]-L[k]+1e-9);q=s.sol(P[k]*(1-t)+P[k+1]*t);v=(P[k+1]-P[k])*(1,0,1);v/=np.linalg.norm(v)+1e-9;cote=np.cross(up,v)
            for j,c in enumerate((1,-1)):
                w=cote*c;R=s.paroi(q,math.degrees(math.atan2(w[2],w[0])),h,.7,kmax)
                if R is None:continue
                b=s.sol(np.array([R[0][0],q[1],R[0][2]])+R[3]*.35)-R[3]*.35;R=(b,R[1],up,R[3]);n_=2*i+j
                if murs and murs[n_%len(murs)]:murs[n_%len(murs)](m,R,r)
                if pied and pied[n_%len(pied)]:
                    z=b+R[3]*.42+R[1]*[.7,-.7][n_%2];z=s.sol(z)
                    if s.libre(z+up*.4):pied[n_%len(pied)](m,z,r)
            if haut:
                f=haut[i%len(haut)];z=q+cote*[.55,-.5,.1][i%3];y=s.plafond(z,1.6,7.)
                if f and y is not None and y>2.4:f(m,z+up*y,r)
    def p_racine(s,m,q,r):y=r.uniform(.45,.75);s.racine_plafond(m,q,0.,int(r.integers(9)),e=y)
    def p_touffe(s,m,q,r):s.touffe(m,q+up*.05,r.uniform(.5,.9),r,n=6)
    def p_pierre(s,c='#6a5a68'):return lambda m,q,r:s.stalactite(m,q,0.,r.uniform(.3,.7),c)
    def cailloux(s,roc=ROCHES):return lambda m,p,r:[VF.caillou(m,p+np.array([r.normal()*.24,.05,r.normal()*.24]),r.uniform(.14,.36),r,roc[j%len(roc)],9) for j in range(4)]
    def m_fleche(s,c='#c4382c',y=1.5):
        """une flèche à la peinture, faite à la va-vite par la Main Noire"""
        def f(m,R,r):
            if not s.plein(R,y,.5):return
            FO.plat(m,R,[(-.55,y-.07),(.20,y-.05),(.18,y-.22),(.62,y+.02),(.20,y+.25),(.22,y+.08),(-.52,y+.06)],c,FO.MAT,.03);[FO.plat(m,R,[(x-.02,y-.06),(x+.03,y-.06),(x+.01,y-.06-l)],c,FO.MAT,.03) for x,l in((-.3,.3),(-.05,.18),(.12,.4))]
        return f
