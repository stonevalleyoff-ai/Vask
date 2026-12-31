"""Les maisons où l'on entre : murs épais, un vrai trou à la porte, un étage, un escalier tournant qui sort sur le toit, sous un petit kiosque allumé.
Les murs du dedans vont dans l'habillage de la zone (shaders/decor.gdshader, éclairé par de vraies lampes) ; le dehors reste à ville_bati.py."""
import math,numpy as np,formes as FO,ville_bati as VB,ville_meubles as VM,habillage as ha,recoins as RC,shapely
from shapely.geometry import Polygon,Point,LineString
V=VB.V;UP=VB.UP;PI=math.pi;R1=1.45;R0=.16
MD=['#8f8a9c','#a3967f','#7f93a0','#9a8a94'];SOLS=['#6f5a4a','#5c5a70','#7a6248'];PLAF='#5a5870'
def ouvrable(b,escalier=True):
    p=b['p'];return p.area/p.convex_hull.area>.93 and p.area>44
def preparer(b,etages=2,escalier=True):
    """avant tout dessin : la maison devient une maison où l'on entre"""
    b['toit']='terrasse';b['tour']=False;b['n']=etages;b['H']=3.6 if etages==1 else 3.3*etages;b['ouverte']=True;b['P']=VB.ferme(b['p']);b['I']=I=VB.ferme(b['p'].buffer(-.42,join_style=2).simplify(.02));b['esc']=None
    if escalier:
        q=Polygon(I);c=np.array(b['c']);i=b.get('iporte')
        d=None if i is None else (b['P'][i]+b['ar'][0][i])/2;best=None
        x0,y0,x1,y1=q.bounds
        for x in np.arange(x0,x1,.25):
            for y in np.arange(y0,y1,.25):
                p=Point(x,y)
                if q.contains(p) and q.exterior.distance(p)>R1+.12:s=(np.hypot(x-d[0],y-d[1]) if d is not None else 0)-q.exterior.distance(p)*1.2;best=(s,x,y) if best is None or s>best[0] else best
        assert best,'pas de place pour un escalier';c0=np.array(best[1:]);v=c-c0;v=v if np.hypot(*v)>.3 else (d-c0);b['esc']=(c0,math.atan2(v[1],v[0]))
def trouee(I,cercle):
    """un plancher percé d'un rond : ses triangles, en x et z"""
    I=np.asarray(I,float)
    if cercle is None:return [np.array([I[i] for i in f]) for f in FO._oreilles([tuple(q) for q in I])]
    c=np.array(cercle);D=I-c;A=sorted({round(a%(2*PI),5) for a in list(np.arctan2(D[:,1],D[:,0]))+list(np.arange(20)*PI/10)});out=[]
    def bord(a):
        w=np.array([math.cos(a),math.sin(a)]);t=9e9
        for i in range(len(I)):
            p,e=D[i],D[(i+1)%len(I)]-D[i];de=w[0]*-e[1]+w[1]*e[0]
            if abs(de)<1e-9:continue
            u=(p[0]*-e[1]+p[1]*e[0])/de;v=(w[0]*p[1]-w[1]*p[0])/de
            if u>0 and -1e-6<v<1+1e-6:t=min(t,u)
        return c+w*t
    for a,e in zip(A,A[1:]+A[:1]):
        p,q=[c+R1*np.array([math.cos(t),math.sin(t)]) for t in(a,e)];u,v=bord(a),bord(e);out+=[np.array([p,u,v]),np.array([p,v,q])]
    return out
def plancher(m,I,y,col,k,haut,cercle,coll=None):
    for t in trouee(I,cercle):
        P=np.c_[t[:,0],np.full(3,y),t[:,1]];m.add(P,UP if haut else -UP,col,k,[(0,1,2)],None,None,False)
        if coll is not None:coll.append(np.concatenate([P,P[:1]]))
def dedans(b,coll,nom,g):
    """la coque : murs, planchers, plafonds, escalier. Rend les pans de mur libres de chaque étage, pour les meubles"""
    m=ha.MAILLES.setdefault('maison_'+nom,FO.M());P=b['P'];Q,d,l,n=b['ar'];I=b['I'];y0=b['sol'];nf=b['n'];hf=b['H']/nf;N=len(P);ip,tp=b['trou'];pc=P[ip]+d[ip]*tp;cm,cs=MD[b['g']%4],SOLS[b['g']//5%3];esc=b['esc'];cer=None if esc is None else esc[0];pans=[];_,dI,lI,nI=VB.aretes(I);jp=max(range(len(I)),key=lambda j:float(np.dot(nI[j],n[ip]))*4-abs(float(np.dot(pc-I[j],nI[j]))-.42)*3-max(0,-float(np.dot(pc-I[j],dI[j])),float(np.dot(pc-I[j],dI[j]))-lI[j]))
    for f in range(nf):
        y=y0+f*hf;yc=y+hf-.24;L=[]
        for i in range(len(I)):
            a,c=I[i],I[(i+1)%len(I)];w=c-a;lg=np.hypot(*w)
            if lg<.05:continue
            w=w/lg;nn=V(-nI[i][0],0,-nI[i][1]);wall=lambda s,t,h0,h1,k=FO.MAT,cc=cm:VB.quad(m,V(*(a+w*s)[:1],h0,(a+w*s)[1]),V((a+w*t)[0],h0,(a+w*t)[1]),V((a+w*t)[0],h1,(a+w*t)[1]),V((a+w*s)[0],h1,(a+w*s)[1]),nn,cc,k)
            if f==0 and i==jp:
                t0=float(np.dot(pc-a,w));wall(0,t0-.75,y,yc);wall(t0+.75,lg,y,yc);wall(t0-.75,t0+.75,y+2.2,yc)
                for s in(-1,1):p,q=pc+d[ip]*s*.75,a+w*(t0+s*.75);VB.quad(m,V(p[0],y,p[1]),V(q[0],y,q[1]),V(q[0],y+2.2,q[1]),V(p[0],y+2.2,p[1]),V(-d[ip][0]*s,0,-d[ip][1]*s),VB.BORDS[0],FO.PIERRE);coll.append([V(p[0],y,p[1]),V(q[0],y,q[1]),V(q[0],y+2.2,q[1]),V(p[0],y+2.2,p[1])])
                p0,p1,q0,q1=pc-d[ip]*.75,pc+d[ip]*.75,a+w*(t0-.75),a+w*(t0+.75)
                for h,nv in((y+2.2,-UP),(y+.01,UP)):VB.quad(m,V(p0[0],h,p0[1]),V(p1[0],h,p1[1]),V(q1[0],h,q1[1]),V(q0[0],h,q0[1]),nv,VB.BORDS[0],FO.PIERRE)
                coll.append([V(p0[0],y,p0[1]),V(p1[0],y,p1[1]),V(q1[0],y,q1[1]),V(q0[0],y,q0[1])]);[coll.append([V((a+w*s)[0],h0,(a+w*s)[1]),V((a+w*t)[0],h0,(a+w*t)[1]),V((a+w*t)[0],h1,(a+w*t)[1]),V((a+w*s)[0],h1,(a+w*s)[1])]) for s,t,h0,h1 in((0,t0-.75,y,yc),(t0+.75,lg,y,yc),(t0-.75,t0+.75,y+2.2,yc))]
            else:wall(0,lg,y,yc);coll.append([V(a[0],y,a[1]),V(c[0],y,c[1]),V(c[0],yc,c[1]),V(a[0],yc,a[1])])
            FO.bloc(m,V((a+c)[0]/2,y+.09,(a+c)[1]/2)+nn*.03,(V(w[0],0,w[1]),UP,nn),(lg/2,.09,.05),VB.BORDS[1],FO.PIERRE,.02);FO.bloc(m,V((a+c)[0]/2,yc-.10,(a+c)[1]/2)+nn*.05,(V(w[0],0,w[1]),UP,nn),(lg/2,.08,.08),'#6e4d3c',FO.MAT,.02)
            k=max(1,int(lg/1.5))
            for j in range(k):
                q=a+w*lg*(j+.5)/k
                if lg<1.1 or f==0 and np.hypot(*(q-pc))<1.55 or cer is not None and np.hypot(*(q-cer))<R1+.75:continue
                L.append((V(q[0],y,q[1]),V(w[0],0,w[1])*1. if np.dot(np.cross(V(w[0],0,w[1]),UP),nn)>0 else -V(w[0],0,w[1]),UP,nn,lg/k))
        plancher(m,I,y+.01 if f==0 else y,cs,FO.PIERRE if f==0 else FO.MAT,True,cer if f else None,coll);plancher(m,I,yc,PLAF,FO.MAT,False,cer,coll)
        for t in np.linspace(-.35,.35,3):                                        # les poutres
            c=np.array(b['c']);u=d[ip];v=n[ip];x=LineString([c+v*t*6-u*9,c+v*t*6+u*9]).intersection(Polygon(I))
            if x.length>1.5 and x.geom_type=='LineString':
                e=np.array(x.coords)
                if cer is None or LineString(e).distance(Point(*cer))>R1+.2:FO.bloc(m,V((e[0]+e[1])[0]/2,yc-.08,(e[0]+e[1])[1]/2),(V(u[0],0,u[1]),UP,V(v[0],0,v[1])),(x.length/2,.09,.08),'#5a4034',FO.MAT,.02)
        pans.append((y,yc,L))
    if esc is not None:escalier(b,coll,m,nf,hf)
    return pans
def escalier(b,coll,m,nf,hf):
    (cx,cz),a0=b['esc'];y0=b['sol'];n=16;H=b['H'];pt=lambda r,a,y:V(cx+r*math.cos(a),y,cz+r*math.sin(a));c1,c2='#9a93a4','#7d7488'
    FO.tour(m,(V(cx,y0,cz),V(1,0,0),V(0,0,-1),UP),0,0,[(R0+.05,0),(R0,.15),(R0,H+1.0),(R0+.07,H+1.08),(0,H+1.25)],'#c89a48',FO.NU,10)
    for k in range(nf*n):
        a,e=a0+k*2*PI/n,a0+(k+1)*2*PI/n;y=y0+k*hf/n;z=y0+(k+1)*hf/n;q=[pt(R0,a,z),pt(R1,a,z),pt(R1,e,z),pt(R0,e,z)];VB.quad(m,*q,UP,c1,FO.PIERRE);t=V(math.sin(a),0,-math.cos(a));VB.quad(m,pt(R0,a,y-.02),pt(R1,a,y-.02),q[1],q[0],t,c2,FO.PIERRE)
        VB.quad(m,pt(R0,a,y-.16),pt(R1,a,y-.16),pt(R1,e,z-.16),pt(R0,e,z-.16),-UP,c2,FO.PIERRE);w=(a+e)/2;VB.quad(m,pt(R1,a,y-.16),pt(R1,e,z-.16),q[2],q[1],V(math.cos(w),0,math.sin(w)),c2,FO.PIERRE)
        coll.append([pt(R0,a,y),pt(R1,a,y),pt(R1,e,z),pt(R0,e,z)])
        if k%n in range(2,15) and k<nf*n-1:
            p=pt(R1-.04,w,z);FO.tube(m,[p,p+UP*.85],.018,'#46507a',FO.NU,3,False);coll.append([pt(R1,a,y-.1),pt(R1,e,z-.1),pt(R1,e,z+.85),pt(R1,a,y+.85)])
    for f in range(nf):FO.tube(m,[pt(R1-.04,a0+(k+.5)*2*PI/n,y0+f*hf+(k+1)*hf/n+.85) for k in range(2,15)],.032,'#c89a48',FO.NU,5,False)
    for f in range(1,nf+1):                                                            # le tour du trou, à chaque étage
        y=y0+f*hf;K=20
        for k in range(K):
            a,e=k*2*PI/K,(k+1)*2*PI/K;w=(a+e)/2;VB.quad(m,pt(R1,a,y-.26),pt(R1,e,y-.26),pt(R1,e,y+.01),pt(R1,a,y+.01),V(-math.cos(w),0,-math.sin(w)),c2,FO.PIERRE)
            u=(w-a0+PI)%(2*PI)-PI
            if f<nf and -.65<u<.75:continue
            if f==nf and -.65<u<1.0:continue
            FO.tube(m,[pt(R1+.10,w,y),pt(R1+.10,w,y+.85)],.018,'#46507a',FO.NU,3,False);FO.tube(m,[pt(R1+.10,a,y+.85),pt(R1+.10,e,y+.85)],.03,'#c89a48',FO.NU,5,False);coll.append([pt(R1+.1,a,y-.05),pt(R1+.1,e,y-.05),pt(R1+.1,e,y+.87),pt(R1+.1,a,y+.87)])
    y=y0+H                                                                             # en haut, un palier : on sort sans retomber dans le trou
    for k in range(4):a,e=a0+k*.26,a0+(k+1)*.26;q=[pt(R0,a,y),pt(R1+.02,a,y),pt(R1+.02,e,y),pt(R0,e,y)];VB.quad(m,*q,UP,c1,FO.PIERRE);VB.quad(m,*[p-UP*.16 for p in q],-UP,c2,FO.PIERRE);coll.append(q)
    e=a0+1.04;VB.quad(m,pt(R0,e,y-.16),pt(R1,e,y-.16),pt(R1,e,y),pt(R0,e,y),V(-math.sin(e),0,math.cos(e)),c2,FO.PIERRE);coll.append([pt(R0,e,y),pt(R1,e,y),pt(R1,e,y+.87),pt(R0,e,y+.87)]);FO.tube(m,[pt(R0,e,y+.85),pt(R1,e,y+.85)],.03,'#c89a48',FO.NU,5,False)
def kiosque(b,m,lo,lam,coll):
    """sur le toit, au-dessus de l'escalier : quatre poteaux, un petit dôme, une lanterne. On le voit de loin : ici, on monte et on descend"""
    import ville_zone as VZ
    (cx,cz),a0=b['esc'];y=b['sol']+b['H'];c=V(cx,y,cz);H=lambda p:(p,V(1,0,0),V(0,0,-1),UP)
    for k in range(4):a=a0+PI/4+.3+k*PI/2;p=c+V(math.cos(a),0,math.sin(a))*1.72;FO.tour(m,H(p),0,0,[(.13,0),(.13,.1),(.07,.18),(.065,2.1),(.14,2.25)],VB.BORDS[1],PIERRE,7);coll and VM.cube(coll,p+UP*1.1,V(1,0,0),V(0,0,1),(.07,1.1,.07))
    for q in(m,lo):FO.tour(q,H(c+UP*2.2),0,0,[(1.5,-.02),(2.0,0),(2.02,.14),(1.75,.42),(1.1,.85),(.35,1.08),(0,1.1)],VB.TOITS[4],MAT,12 if q is m else 7)
    FO.tour(m,H(c+UP*3.25),0,0,[(.12,0),(.16,.1),(.05,.2),(.04,.55),(.1,.65),(0,.85)],VB.OR,NU,7);FO.anneau(m,(c+UP*2.21,V(1,0,0),V(0,0,-1),UP),0,0,1.9,2.06,.06,VB.OR,NU,20)
    VZ.lanterne(m,lo,c+UP*1.72,None,.9);lam.append(c+UP*1.7)
    if coll is not None:coll.append(('m',np.array([(cx+2.*math.cos(a),cz+2.*math.sin(a)) for a in np.linspace(0,2*PI,10,False)]),y+2.3,1.0,((1,0),(.55,.8),(0,1))))
MAT,FAC,NU,FEN,PIERRE,LUEUR=range(6)
# ------------------------------------------------------------------ les meubles
def densite(b,y,yc):
    q=Polygon(b['I']);shapely.prepare(q);e=b['esc']
    def dens(P):
        P=np.asarray(P,float);p=shapely.points(P[:,0],P[:,2]);d=np.where(shapely.contains(q,p),-1.,1.)*shapely.distance(q.exterior,p);d=np.maximum(d,np.maximum(y-P[:,1],P[:,1]-yc))
        return d if e is None else np.maximum(d,R1+.1-np.hypot(P[:,0]-e[0][0],P[:,2]-e[0][1]))
    return dens
OR='#c89a48';CL='#d9cfba';BL_,RG,VE,OC,VI='#3f5a96','#a04a4a','#3f7d74','#b8843a','#6a4d82'
H=RC.H;rond=RC.rond
def fenetre(b):
    """une fenêtre vue du dedans : la nuit derrière, un rideau tiré à moitié"""
    def f(m,R,r):
        c=[BL_,RG,VE,VI][int(r.integers(4))];FO.plaque(m,R,0,1.55,.50,.62,'#16264e',FO.LUEUR,.01,.02);FO.plaque(m,R,.14,1.75,.10,.20,'#3a5a9a',FO.LUEUR,.0,.035)
        for s in(-1,1):FO.bloc(m,FO.pt(R,s*.56,1.55,.05),(R[1],UP,R[3]),(.06,.72,.06),CL,FO.PIERRE,.02);FO.bloc(m,FO.pt(R,0,1.55+s*.68,.06),(R[1],UP,R[3]),(.66,.06,.08),CL,FO.PIERRE,.02)
        FO.bloc(m,FO.pt(R,0,1.55,.04),(R[1],UP,R[3]),(.025,.62,.025),'#6e4d3c',FO.MAT,.0);FO.tube(m,[FO.pt(R,-.75,2.36,.14),FO.pt(R,.75,2.36,.14)],.025,OR,FO.NU,5)
        for k in range(4):FO.tube(m,[FO.pt(R,-.68+k*.09,2.34,.13),FO.pt(R,-.70+k*.08,1.5,.16),FO.pt(R,-.66+k*.085,.72,.13)],.055,FO.ton(c,.85+.12*(k%2)),FO.MAT,5)
    return f
def vapeur(m,p,h=.7,c='#cfd6e2'):
    """une vapeur arrêtée au-dessus du plat"""
    for k in range(3):t=np.linspace(0,1,7);FO.tube(m,[p+V(.05*(k-1)+.05*math.sin(q*6+k*2),q*h*(1-.15*k),.05*math.cos(q*5+k*2)) for q in t],[.012,.024,.034,.030,.022,.012,.002],c,FO.MAT,5,False)
def tablee(RE,m,Q,r,ray=1.05,n=6):
    RE.tapis(m,Q,ray+.95,['#4a4468',CL,OR]);RE.table(m,Q,ray,.72,'#8a6448')
    for k in range(n):
        a=k*2*PI/n+.3;p=Q+rond(a,ray+.42)
        if RE.libre(p+UP*.3):RE.tabouret(m,p,1.05,['#8a6448','#6e4d3c'][k%2])
        t=Q+UP*.73+rond(a,ray*.70);FO.disque(m,H(t),0,0,.17,CL,FO.MAT,12,.02);FO.anneau(m,H(t),0,0,.13,.165,.018,[BL_,RG,VE][k%3],FO.MAT,12,.015);RE.tasse(m,t+rond(a+1.3,.24),.9,['#5a86a8',RG,OC][k%3],'#7a3a2c' if k%2 else None);FO.tour(m,H(t+UP*.02+rond(k,.03)),0,0,[(0,0),(.08,.01),(.09,.04),(.05,.08),(0,.09)],[OC,'#7a8f4a','#a8603c'][k%3],FO.MAT,7)
    FO.tour(m,H(Q+UP*.73),0,0,[(.12,0),(.22,.05),(.27,.16),(.25,.24),(.28,.26),(.24,.25),(.2,.18),(0,.18)],'#5a4a5a',FO.NU,14);FO.disque(m,H(Q+UP*.73),0,0,.21,'#b06a34',FO.MAT,12,.20);vapeur(m,Q+UP*.95)
    for k in range(3):RE.bougie(m,Q+UP*.73+rond(k*2.1+.8,.40),.9)
def lit(m,p,l,c,e=1.):
    x,z=VM.axes(l);FO.bloc(m,p+UP*.22,(x,UP,z),(.46*e,.10,.95*e),'#6e4d3c',FO.MAT,.03);FO.bloc(m,p+UP*.38,(x,UP,z),(.42*e,.09,.90*e),CL,FO.MAT,.05);FO.bloc(m,p+UP*.45+z*.18*e,(x,UP,z),(.45*e,.06,.70*e),c,FO.MAT,.05);FO.bloc(m,p+UP*.50-z*.70*e,(x,UP,z),(.28*e,.07,.16*e),'#c9bda8',FO.MAT,.06);FO.tour(m,(p+UP*.55-z*.98*e,x,UP,z),0,0,[(.50*e,-.04),(.50*e,.04),(0,.05)],'#6e4d3c',FO.MAT,14)
def horloge_mur(m,R,r):
    e=r.uniform(.24,.42);y=r.uniform(1.5,2.0);FO.tour(m,(FO.pt(R,0,y,.02),R[1],UP,R[3]),0,0,[(e,0),(e,.10),(e*.86,.12),(e*.84,.08),(0,.08)],['#6e4d3c',OR,'#5a6684'][int(r.integers(3))],FO.MAT,16);FO.disque(m,R,0,y,e*.82,CL,FO.MAT,16,.105)
    a=1.99;b=1.02
    for q,l,w in((a,.45,.035),(b,.68,.022)):FO.plaque(m,FO.dep(R,math.cos(q)*e*l*.5,y+math.sin(q)*e*l*.5,.125,q),0,0,e*l*.5,w*.7,'#2a2838',FO.MAT,.0)
def etoffe(c):return lambda m,t,r:FO.bloc(m,t+UP*.07,(V(1,0,0),UP,V(0,0,1)),(.12,.07,.12),c,FO.MAT,.03)
def livre(m,t,r):[FO.bloc(m,t+V(-.09+.06*k,.13,0),(V(1,0,0),UP,V(0,0,1)),(.025,.13-.02*(k%2),.09),[BL_,RG,OC,VE][int(r.integers(4))],FO.MAT,.006) for k in range(4)]
def fiole(m,t,r):FO.tour(m,H(t),0,0,[(.05,0),(.08,.06),(.07,.14),(.03,.2),(.035,.24)],['#4f9aa8','#8a5a9a','#a8803c'][int(r.integers(3))],FO.VITRE,8)
def pain(m,t,r):FO.tour(m,H(t),0,0,[(0,0),(.12,.01),(.14,.06),(.08,.12),(0,.13)],'#b07a3c',FO.MAT,8)
def assiettes(m,t,r):[FO.tour(m,H(t+UP*.03*k),0,0,[(.09,0),(.13,.03),(.12,.03),(0,.01)],[CL,'#8fa8c0'][k%2],FO.MAT,11) for k in range(4)]
def pot_(RE):return lambda m,t,r:RE.pot(m,t,r,.45)
def garnir(RE,m,L,fs,r,saute=0):
    for i,(q,u,v,n,lg) in enumerate(L):
        f=fs[(i+saute)%len(fs)]
        if f:f(m,(q,u,v,n),r)
def meubler(genre,b,pans,nom,g):
    """tout ce qu'il y a dans la maison, étage par étage"""
    out=[]
    for f,(y,yc,L) in enumerate(pans):
        m=ha.MAILLES.setdefault(f'detail_{nom}_{f}',FO.M());RE=RC.Recoin(densite(b,y,yc));q=Polygon(b['I'])
        if b['esc'] is not None:q=q.difference(Point(*b['esc'][0]).buffer(R1+.35))
        c=shapely.maximum_inscribed_circle(q);c0=np.array(c.coords[0]);ra=c.length;Q=V(c0[0],y+.02,c0[1]);out.append((Q,ra));ray=lambda *p,**k:RE.rayons(list(p),k.get('l',1.3),k.get('ys',(.6,1.15,1.7)),.27,'#7a5642',FO.MAT);F=fenetre(b);T=lambda a,b_,c_:RE.tenture(a,b_,c_,.5,1.5,2.35);lamp=Q+UP*(yc-y-.95)
        FO.tube(m,[Q+UP*(yc-y),lamp+UP*.25],.012,'#46507a',FO.NU,3,False);FO.tour(m,H(lamp),0,0,[(.0,-.18),(.14,-.10),(.18,.02),(.10,.14),(0,.16)],'#ffbe70',FO.LUEUR,10);FO.anneau(m,H(lamp),0,0,.17,.21,.04,OR,FO.NU,12)
        k=genre if f==0 else {'tablee':'chambre','horloger':'bureau','enfants':'enfants2','tisserande':'chambre','ecole':'bureau','boulanger':'chambre','lavandiere':'sechoir','musicien':'chambre','veilleur':'bureau','herboriste':'sechoir','passeur':'chambre'}.get(genre,'chambre')
        rt=min(1.05,max(.55,ra-1.35))
        if k=='tablee':tablee(RE,m,Q,g,rt,6 if rt>.8 else 4);garnir(RE,m,L,[F,ray(assiettes,pot_(RE),pain),T(RG,CL,OR),F,lambda m,R,r:RE.tonneau(m,FO.pt(R,0,0,.45),.9),ray(pot_(RE),fiole)],g)
        elif k=='horloger':
            garnir(RE,m,L,[lambda m,R,r:[horloge_mur(m,FO.dep(R,x,0),r) for x in(-.42,.38)],horloge_mur,lambda m,R,r:(horloge_mur(m,R,r),RE.caisse(m,FO.pt(R,0,0,.45),0,.8)),F,horloge_mur],g);RE.table(m,Q,max(.7,rt),.78,'#7a5642');RE.tabouret(m,Q+rond(1.,rt+.5),1.1)
            for k_ in range(5):a=k_*1.26;FO.roue(m,(Q+UP*.80+rond(a,.42*rt),V(1,0,0),V(0,0,-1),UP),0,0,.10+.03*(k_%3),9,.02,[OR,'#8a8fa0'][k_%2],FO.NU)
            RE.bougie(m,Q+UP*.79,1.);x,z=VM.axes(.6);FO.tour(m,(Q+UP*1.0+rond(4.,.2),x,UP,z),0,0,[(.20,-.05),(.20,.05),(.17,.06),(0,.05)],OR,FO.NU,14)
        elif k in('chambre','enfants','enfants2'):
            petit=k!='chambre';nb=0
            for q,u,v,n,lg in L:
                if nb<(3 if petit else 1) and RE.libre(q+n*1.9+UP*.5) and RE.libre(q+n*1.0+u*.6+UP*.5) and RE.libre(q+n*1.0-u*.6+UP*.5):e=.72 if petit else 1.05;lit(m,q+n*(1.02*e)+UP*.0,math.atan2(n[0],n[2]),[BL_,RG,VE,OC][nb%4],e);nb+=1
                else:[F,T([VI,VE,RG][int(abs(q[0]))%3],CL,OR),ray(livre,pot_(RE),etoffe(OC)),lambda m,R,r:(RE.caisse(m,FO.pt(R,0,0,.45),math.atan2(R[1][2],R[1][0]),1.15,'#7a5642'),horloge_mur(m,R,r))][(nb+int(abs(q[0]*3+q[2]*5)))%4](m,(q,u,v,n),g)
            RE.tapis(m,Q,min(1.3,ra-.5),[VI if petit else BL_,CL,OR])
            for s in(-1,1):
                p=Q+rond(s*1.3+.4,ra*.75)
                if ra>1.9 and RE.libre(p+UP*.4):RE.table(m,p,.42,.5,'#8a6448');RE.pot(m,p+UP*.5,g,.5);RE.coussin(m,p+rond(s*1.1,.75),.9,[OC,RG,VE][int(g.integers(3))])
            if petit:                                                               # des jouets : une toupie, des cubes, un petit char, une balle, et une ronde de bonshommes
                for j in range(9):a=j*2.4;p=Q+rond(a,.35+.09*j);RE.libre(p+UP*.2) and [lambda:FO.bloc(m,p+UP*.09,(rond(a,1),UP,rond(a+1.57,1)),(.09,.09,.09),[RG,BL_,OC][j%3],FO.MAT,.02),lambda:FO.tour(m,H(p),0,0,[(0,0),(.12,.10),(.12,.14),(.03,.18),(.03,.28)],[OC,VE][j%2],FO.MAT,9),lambda:FO.tour(m,H(p),0,0,[(0,0),(.09,.04),(.12,.12),(.09,.2),(0,.24)],[RG,CL][j%2],FO.MAT,10)][j%3]()
            else:RE.coussin(m,Q+rond(1.,.7),1.,OC);RE.coussin(m,Q+rond(1.8,.8),1.,RG);livre(m,Q+rond(3.,.5),g)
        elif k=='tisserande':
            garnir(RE,m,L,[lambda m,R,r:metier(m,R,r),T(RG,CL,OR),ray(etoffe(RG),etoffe(BL_),etoffe(OC),etoffe(VE)),F,T(BL_,CL,OR),ray(lambda m,t,r:RE.bobine(m,t,.8,[RG,BL_,OC,VE][int(r.integers(4))]))],g);RE.tapis(m,Q,min(1.4,ra-.4),[RG,CL,OR]);RE.panier(m,Q+rond(.4,.6));RE.panier(m,Q+rond(2.6,.7),.8);[RE.bobine(m,Q+rond(j*1.3,.95),.7,[RG,BL_,OC,VE][j%4]) for j in range(4)]
        elif k=='ecole':
            garnir(RE,m,L,[lambda m,R,r:tableau(m,R,r),F,ray(livre,livre,pot_(RE)),T(BL_,CL,OR),RE.m_carte(.7,.5)],g)
            for j in range(9):
                p=Q+rond(j*.7,.6+.75*(j%3));
                if RE.libre(p+UP*.3) and math.hypot(p[0]-Q[0],p[2]-Q[2])<ra-.3:RE.coussin(m,p,.75,[BL_,RG,OC,VE][j%4]);j%2 and FO.plaque(m,H(p+UP*.2+rond(j,.3)),0,0,.13,.10,'#39425e',FO.MAT,.01,.02)
        elif k=='boulanger':
            garnir(RE,m,L,[four,ray(pain,pain,pain),F,lambda m,R,r:RE.tonneau(m,FO.pt(R,0,0,.42),.95,'#8a6448'),ray(pain,pot_(RE),pain)],g);RE.table(m,Q,rt,.75,'#8a6448');[pain(m,Q+UP*.77+rond(j*1.05,.55*rt),g) for j in range(6)];FO.tour(m,H(Q+UP*.77),0,0,[(0,0),(.20,.01),(.16,.07),(0,.08)],CL,FO.MAT,10)
        elif k in('lavandiere','sechoir'):
            garnir(RE,m,L,[lambda m,R,r:cuve(m,FO.pt(R,0,0,.62),r),ray(etoffe(CL),etoffe(BL_)),F,lambda m,R,r:RE.panier(m,FO.pt(R,0,0,.5),1.2)] if k=='lavandiere' else [F,ray(etoffe(CL),etoffe(RG)),lambda m,R,r:RE.panier(m,FO.pt(R,0,0,.5),1.1),None],g)
            for j in(-1,0,1):
                u,v=VM.axes(.5);a=Q+v*j*.8;w=min(1.7,ra-.2)
                if RE.libre(a+u*w+UP) and RE.libre(a-u*w+UP):VM.linge(m,a-u*w+UP*2.15,a+u*w+UP*2.15,g)
        elif k=='musicien':
            garnir(RE,m,L,[lambda m,R,r:luth(m,FO.pt(R,-.2,.95,.12),R),T(VI,CL,OR),F,lambda m,R,r:tambour(m,FO.pt(R,0,0,.5),r),ray(livre,fiole)],g);RE.tapis(m,Q,min(1.5,ra-.4),[VI,CL,OR]);[RE.tabouret(m,Q+rond(j*2.1+.5,.9),1.) for j in range(3)];tambour(m,Q+rond(.2,.35),g)
        elif k=='veilleur':
            garnir(RE,m,L,[lambda m,R,r:[lampion(m,FO.pt(R,x,h,.22)) for x,h in((-.4,.5),(.1,.5),(.4,1.1),(-.2,1.1))] and [FO.bloc(m,FO.pt(R,0,h,.2),(R[1],UP,R[3]),(.62,.03,.2),'#6e4d3c',FO.MAT,.01) for h in(.28,.88)],F,lambda m,R,r:[FO.tube(m,[FO.pt(R,x,.0,.35),FO.pt(R,x*1.1,2.6,.08)],.025,'#8a6448',FO.MAT,5) for x in(-.3,0,.25)],T(OC,CL,BL_),lambda m,R,r:RE.tonneau(m,FO.pt(R,0,0,.42),.9)],g);RE.table(m,Q,rt,.74);lampion(m,Q+UP*.95);RE.tabouret(m,Q+rond(2.,rt+.45))
        elif k=='herboriste':
            garnir(RE,m,L,[ray(fiole,pot_(RE),fiole),F,ray(pot_(RE),pot_(RE)),lambda m,R,r:RE.touffe(m,FO.pt(R,0,2.4,.2),.9,r,n=7),ray(fiole,livre)],g);RE.table(m,Q,rt,.76,'#7a5642');FO.tour(m,H(Q+UP*.77),0,0,[(.10,0),(.15,.12),(.13,.12),(.05,.03)],'#8b8ea2',FO.PIERRE,10);[fiole(m,Q+UP*.77+rond(j*1.5,.45*rt),g) for j in range(4)];[RE.touffe(m,Q+rond(j*1.1,ra*.55)+UP*(yc-y-.1),.55,g,('#4f8f6a','#6a8f58','#8a8f58')) for j in range(6)]
        else:garnir(RE,m,L,[ray(livre,livre,livre),F,RE.m_carte(.7,.5),ray(livre,pot_(RE),fiole),T(BL_,CL,OR)],g);RE.table(m,Q,min(.8,rt),.74);livre(m,Q+UP*.75+rond(1,.3),g);RE.bougie(m,Q+UP*.75);RE.tabouret(m,Q+rond(1.4,min(.8,rt)+.45))
    return out
def metier(m,R,r):
    for s in(-1,1):FO.bloc(m,FO.pt(R,s*.62,1.0,.35),(R[1],UP,R[3]),(.05,1.0,.06),'#6e4d3c',FO.MAT,.01)
    for y in(.55,1.95):FO.tube(m,[FO.pt(R,-.72,y,.35),FO.pt(R,.72,y,.35)],.05,'#8a6448',FO.MAT,7)
    for k in range(6):FO.plaque(m,R,0,.68+k*.13,.52,.062,[RG,CL,BL_,OC,CL,VE][k],FO.MAT,.0,.40)
    for k in range(12):x=-.5+k/11;FO.tube(m,[FO.pt(R,x,1.40,.39),FO.pt(R,x,1.93,.37)],.007,CL,FO.MAT,3,False)
def tableau(m,R,r):
    FO.bloc(m,FO.pt(R,0,1.6,.05),(R[1],UP,R[3]),(.68,.55,.05),'#6e4d3c',FO.MAT,.02);FO.plaque(m,R,0,1.6,.60,.47,'#2c3a52',FO.MAT,.0,.105)
    for k in range(5):x=-.42+.21*k;FO.anneau(m,R,x,1.72,.05,.07,.005,CL,FO.MAT,10,.108);[FO.plaque(m,R,x,1.50-.08*j,.045,.010,CL,FO.MAT,.0,.112) for j in range(1+k%3)]
def four(m,R,r):
    p=FO.pt(R,0,0,.55);FO.tour(m,H(p),0,0,[(.72,0),(.74,.5),(.66,1.0),(.42,1.4),(.20,1.55),(.18,2.4)],'#8a7a74',FO.PIERRE,14);q=(FO.pt(R,0,.62,1.27),R[1],UP,R[3]);FO.disque(m,q,0,0,.28,'#ff9a48',FO.LUEUR,14);FO.anneau(m,q,0,0,.27,.40,.08,'#5a4a4a',FO.PIERRE,14)
def cuve(m,p,r):FO.tour(m,H(p),0,0,[(.50,0),(.58,.45),(.62,.5),(.55,.5),(.5,.42)],'#8a6448',FO.MAT,14);FO.disque(m,H(p),0,0,.53,'#3f6f9a',FO.MAT,14,.40);[FO.tour(m,H(p+UP*.38+rond(k*2.1,.2)),0,0,[(0,0),(.17,.03),(.12,.12),(0,.14)],[CL,'#b9c6d8',RG][k],FO.MAT,8) for k in range(3)]
def luth(m,p,R):FO.tour(m,(p,R[1],UP,R[3]),0,0,[(.24,0),(.25,.08),(.0,.10)],'#a8703c',FO.MAT,14);FO.disque(m,(p,R[1],UP,R[3]),0,0,.07,'#2a2028',FO.MAT,10,.11);FO.bloc(m,p+UP*.52+R[3]*.06,(R[1],UP,R[3]),(.035,.34,.02),'#5a3d2c',FO.MAT,.01);[FO.tube(m,[p+R[1]*x-UP*.12+R[3]*.12,p+R[1]*x*.6+UP*.84+R[3]*.09],.004,CL,FO.MAT,3,False) for x in(-.03,0,.03)]
def tambour(m,p,r):FO.tour(m,H(p),0,0,[(.18,0),(.26,.22),(.22,.46),(.24,.5),(0,.5)],[RG,BL_][int(r.integers(2))],FO.MAT,13);FO.disque(m,H(p),0,0,.215,CL,FO.MAT,13,.505)
def lampion(m,p):FO.tour(m,H(p),0,0,[(.05,-.15),(.12,-.06),(.13,.05),(.07,.15)],'#ffbe70',FO.LUEUR,8);[FO.tour(m,H(p+UP*s*.14),0,0,[(.09,-.02),(.10,.02),(0,.04)],OR,FO.NU,8) for s in(-1,1)]

def parement(m,R,l,h,g,cols=('#8f93a8','#7f849c','#a29cae'),fond='#5f6884',frise=True,bas=0.,rang=.62,plein=.62):
    """de la pierre taillée sur un mur nu : des blocs en relief, inégaux, certains absents ; une frise de vagues à hauteur d'œil. R : le pied du mur, au milieu"""
    y=bas+.30;k=0
    while y<bas+h-.25:
        x=-l+(.0 if k%2 else -.35)
        while x<l-.05:
            w=g.uniform(.55,1.15);x0,x1=max(x,-l),min(x+w,l)
            if x1-x0>.18 and g.random()<plein and not(frise and abs(y-(bas+1.62))<.34):e=g.uniform(.03,.10);FO.pave(m,R,(x0+x1)/2,y,(x1-x0)/2-.02,rang/2-.02,e,FO.ton(cols[int(g.integers(len(cols)))],g.uniform(.86,1.08)),FO.PIERRE,.025)
            x+=w
        y+=rang;k+=1
    if frise:
        FO.pave(m,R,0,bas+1.62,l,.25,.05,fond,FO.PIERRE,.01)
        for s in(-1,1):FO.pave(m,R,0,bas+1.62+s*.27,l,.03,.09,OR,FO.NU,.01)
        n=max(2,int(2*l/.55))
        for i in range(n):x=-l+(i+.5)*2*l/n;FO.anneau(m,R,x,bas+1.56,.09,.13,.03,'#6fc0c4',FO.MAT,12,.05);FO.plaque(m,FO.dep(R,x+.22,bas+1.70,.055,-.5),0,0,.12,.025,CL,FO.MAT,.0)
def niche(m,R,g,x=0.,y=1.5):
    """un creux dans le mur, une bougie, et ce qu'on y a posé"""
    q=FO.dep(R,x,y);FO.plaque(m,q,0,0,.24,.32,'#2a2f4a',FO.MAT,.0,.015);[FO.bloc(m,FO.pt(q,s*.27,0,.05),(R[1],UP,R[3]),(.05,.38,.08),CL,FO.PIERRE,.02) for s in(-1,1)];FO.bloc(m,FO.pt(q,0,-.36,.10),(R[1],UP,R[3]),(.36,.05,.14),CL,FO.PIERRE,.02);FO.bloc(m,FO.pt(q,0,.36,.06),(R[1],UP,R[3]),(.34,.05,.10),CL,FO.PIERRE,.02);t=FO.pt(q,0,-.31,.12);RC.Recoin(None).bougie(m,t,1.1);RC.Recoin(None).pot(m,FO.pt(q,.17,-.31,.12),g,.28)
