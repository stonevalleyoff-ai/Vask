"""Les maisons de la Cité muette, à trois distances. Une maison est une parcelle du plan (outils/ville_plan.py) : des murs, des étages, un toit où l'on marche.
niveau 0 : de près, avec les encadrements, les volets, les balcons ; 1 : au bout de la rue ; 2 : la ville au loin, fenêtres peintes par la matière.
La matière est shaders/ville.gdshader : les sortes de formes.py y gardent leur sens, sauf PEINT (façade lointaine) et VITRE (fenêtre ou porte)."""
import math,numpy as np,formes as FO,ville_meubles as VM
from shapely.geometry import Polygon,Point,LineString
from shapely import STRtree
MAT,FAC,NU,FEN,PIERRE,LUEUR=range(6);UP=np.array([0,1.,0])
MURS=['#4f5b7c','#5c5a7c','#6b6a84','#476478','#66587a','#5a688a','#74707e'];BORDS=['#9c9cae','#8b9bb2','#a89c90'];TOITS=['#3b4870','#46436c','#335770','#554468','#2c5f6a'];VOLETS=['#2f7680','#8a4454','#46569a','#7a6632','#3f7a62'];BOIS='#7a5642';OR='#c89a48'
def V(x,y,z):return np.array([x,y,z],float)
def ferme(p):
    c=np.array(p.exterior.coords)[:-1]
    return c if p.exterior.is_ccw else c[::-1]
def aretes(P):Q=np.roll(P,-1,0);d=Q-P;l=np.hypot(*d.T);n=np.c_[d[:,1],-d[:,0]]/np.maximum(l,1e-9)[:,None];return Q,d/np.maximum(l,1e-9)[:,None],l,n
def offset(P,e):
    """le même tour, écarté de e"""
    Q,d,l,n=aretes(P);m=n+np.roll(n,1,0);k=np.einsum('ij,ij->i',m,m)/2;return P+m*(e/np.maximum(k,.45))[:,None]
def quad(m,a,b,c,d,n,col,k,uv=None,w=None):m.add([a,b,c,d],n,col,k,[(0,1,2),(0,2,3)],uv,w,False)
def bandeau(m,P,y0,y1,e0,e1,col,k=PIERRE,dessus=True,dessous=False,garde=None):
    """un tour de pierre, de y0 à y1, qui dépasse de e0 en bas et e1 en haut"""
    A,B=offset(P,e0),offset(P,e1);_,_,_,n=aretes(P);N=len(P)
    for i in range(N):
        if garde is not None and not garde[i]:continue
        j=(i+1)%N;nn=V(n[i][0],0,n[i][1]);a0,a1,b0,b1=V(A[i][0],y0,A[i][1]),V(A[j][0],y0,A[j][1]),V(B[i][0],y1,B[i][1]),V(B[j][0],y1,B[j][1]);quad(m,a0,a1,b1,b0,nn,col,k)
        if dessus:quad(m,b0,b1,V(P[j][0],y1,P[j][1]),V(P[i][0],y1,P[i][1]),UP,FO.ton(col,1.1),k)
        if dessous:quad(m,a0,a1,V(P[j][0],y0,P[j][1]),V(P[i][0],y0,P[i][1]),-UP,FO.ton(col,.7),k)
def dalle(m,P,y,col,k=PIERRE,haut=True):F=FO._oreilles([tuple(q) for q in P]);m.add(np.c_[P[:,0],np.full(len(P),y),P[:,1]],UP if haut else -UP,col,k,F,None,None,False)
def coupole(m,P,y,h,col,k,pr=((1,0),(.97,.22),(.84,.52),(.60,.80),(.30,.96),(0,1)),nb=None):
    c=Polygon(P).centroid;c=np.array([c.x,c.y]);D=P-c;N=len(P);R=[np.c_[c[0]+D[:,0]*q,np.full(N,y+h*t),c[1]+D[:,1]*q] for q,t in pr];r=np.hypot(*D.T).mean()
    pts=np.concatenate(R);no=[]
    for i,(q,t) in enumerate(pr):
        a,b=pr[max(i-1,0)],pr[min(i+1,len(pr)-1)];dr,dy=(b[0]-a[0])*r,(b[1]-a[1])*h;u=np.c_[D[:,0]/np.maximum(np.hypot(*D.T),.1)*dy,np.full(N,-dr),D[:,1]/np.maximum(np.hypot(*D.T),.1)*dy];no.append(u/np.maximum(np.linalg.norm(u,axis=1),1e-6)[:,None])
    F=[];K=len(pr)
    for i in range(K-1):
        for j in range(N):a0,a1,b0,b1=i*N+j,i*N+(j+1)%N,(i+1)*N+j,(i+1)*N+(j+1)%N;F+=[(a0,a1,b1),(a0,b1,b0)]
    m.add(pts,np.concatenate(no),col,k,F,None,None,False);return c
class Ville:
    def __init__(s,plan):
        s.B=plan['B'];s.t=STRtree([b['p'] for b in s.B])
        for b in s.B:
            P=ferme(b['p']);b['P']=P;Q,d,l,n=aretes(P);b['ar']=(Q,d,l,n)
    def porte_de(s,b):
        ca,ru=s.murs(b);l=b['ar'][2];f=[i for i in range(len(l)) if ru[i] and ca[i]<b['sol']+.5];return max(f,key=lambda i:l[i]) if f else -1
    def murs(s,b):
        """pour chaque côté : jusqu'où un voisin le cache (hauteur), et si la rue est devant"""
        if 'cache' in b:return b['cache'],b['rue']
        P=b['P'];Q,d,l,n=b['ar'];ca=[];ru=[]
        for i in range(len(P)):
            m=(P[i]+Q[i])/2;a=Point(*(m+n[i]*.35));r=Point(*(m+n[i]*1.25));y=-99.;libre=True
            for k in s.t.query(r.buffer(1.3)):
                o=s.B[k]
                if o is b or o is b.get('orig'):continue
                if o['p'].contains(a):y=max(y,o['sol']+o['H'])
                if o['p'].contains(r):libre=False
            ca.append(y);ru.append(libre and l[i]>1.5)
        b['cache'],b['rue']=ca,ru;return ca,ru
    # ------------------------------------------------------------------
    def maison(s,m,b,niv,coll=None,lam=None,base=None):
        """dessine une maison. coll : ce qui est solide (une liste de quadrilatères et de maillages) ; lam : les lanternes et fenêtres allumées, pour la carte de lumière"""
        P=b['P'];Q,d,l,n=b['ar'];N=len(P);ca,ru=s.murs(b);g=np.random.default_rng(b['g']);y0=b['sol'];H=b['H'];nf=b['n'];hf=H/nf;top=y0+H;bas=(base if base is not None else y0)-1.2
        mur=MURS[b['teinte']];bord=BORDS[b['teinte']%3];toit=TOITS[b['g']%5];vol=VOLETS[b['g']//7%5]
        if niv==2:
            w=[]
            for i in range(N):
                yb=max(bas,ca[i]-.1)
                if yb>top-.2 or b.get('fond') is not None and l[i]>1. and b['fond'].contains(Point(*((P[i]+Q[i])/2+n[i]*.6))):continue
                nt=max(1,round(l[i]/2.7));k=FAC if l[i]>1.9 else MAT;a,c=P[i],Q[i];g_=(b['g']%97)/97+i*.13
                quad(m,V(a[0],yb,a[1]),V(c[0],yb,c[1]),V(c[0],top,c[1]),V(a[0],top,a[1]),V(n[i][0],0,n[i][1]),mur,k,[(0,yb-y0),(nt,yb-y0),(nt,H),(0,H)],(l[i]/nt,g_))
            s.toit(m,b,niv,g,P,top,toit,bord,None);return
        front=[i for i in range(N) if ru[i] and ca[i]<y0+.5];porte=max(front,key=lambda i:l[i]) if front else -1;b['porte']=None
        for i in range(N):
            yb=max(bas,ca[i]-.1)
            if yb>top+.3:continue
            a,c=P[i],Q[i];nn=V(n[i][0],0,n[i][1]);nt=max(1,int((l[i]-.5)/2.25));pas=l[i]/nt;dd=V(d[i][0],0,d[i][1]);pj=int(nt//2) if i==porte else -1;perce=b.get('ouverte') and i==porte
            if perce:b['trou']=(i,(pj+.5)*pas)
            bouts=[(0,l[i],yb,top)] if not perce else [(0,(pj+.5)*pas-.75,yb,top),((pj+.5)*pas+.75,l[i],yb,top),((pj+.5)*pas-.75,(pj+.5)*pas+.75,y0+2.2,top),((pj+.5)*pas-.75,(pj+.5)*pas+.75,yb,y0)]
            for u0,u1,h0,h1 in(bouts if niv==0 or not perce else [(0,l[i],yb,top)]):e0,e1=a+d[i]*u0,a+d[i]*u1;quad(m,V(e0[0],h0,e0[1]),V(e1[0],h0,e1[1]),V(e1[0],h1,e1[1]),V(e0[0],h1,e0[1]),nn,mur,MAT if yb<=bas+.1 and l[i]>1.2 else PIERRE)
            if coll is not None:
                for u0,u1,h0,h1 in bouts:e0,e1=a+d[i]*u0,a+d[i]*u1;h1=h1+.45*(h1==top);coll.append([V(e0[0],h0,e0[1]),V(e1[0],h0,e1[1]),V(e1[0],h1,e1[1]),V(e0[0],h1,e0[1])])
            if not ru[i]:continue
            for f in range(nf):
                yf=y0+f*hf
                if yf<ca[i]+.2:continue
                for t in range(nt):
                    q=a+d[i]*(t+.5)*pas;R=(V(q[0],yf,q[1]),dd,UP,nn);h_=g.random();h2=g.random()
                    if f==0 and t==pj:
                        al=3. if h_<.5 else 2.
                        if not(b.get('ouverte') and niv==0):quad(m,*[FO.pt(R,x,y,.05) for x,y in((-.95,0),(.95,0),(.95,2.42),(-.95,2.42))],nn,bord,FEN,[(-.95,0),(.95,0),(.95,2.42),(-.95,2.42)],(al,h2));b['porte']=(R,al>2.5)
                        if niv==0:
                            s.entour(m,R,.72,2.15,bord);FO.pave(m,(R[0]+nn*.0,dd,nn,UP),0,.45,1.15,.45,.16,bord,PIERRE,.02,-.02)
                            VM.marque(m,R,1+b['g']%9)
                        if al>2.5 and lam is not None:lam.append((*(R[0]+nn*.9+UP*1.8),.34,4.2,n[i]))
                        continue
                    if h_<.14 or f==0 and h_<.42:continue
                    al=1. if h2<(.46 if b['fb'] else .3) else 0.;yw=.92 if hf>2.9 else .70;W=(FO.pt(R,0,yw),dd,UP,nn)
                    quad(m,*[FO.pt(W,x,y,.05) for x,y in((-.70,-.14),(.70,-.14),(.70,1.80),(-.70,1.80))],nn,bord,FEN,[(-.70,-.14),(.70,-.14),(.70,1.80),(-.70,1.80)],(al*(.70+.30*g.random()),h2*7.%1.))
                    if al and lam is not None and yf-y0<4.:lam.append((*(W[0]+nn*1.1+UP*.9),.26 if f==0 else .15,3.8,n[i]))
                    if niv:continue
                    s.entour(m,W,.50,1.62,bord);FO.pave(m,(W[0]-UP*.10,dd,nn,UP),0,.10,.74,.14,.11,bord,PIERRE,.01)
                    if h_>.72 and pas>2.15:                                                       # des volets, ouverts sur le mur
                        for sg in(-1,1):FO.pave(m,W,sg*.90,.78,.23,.80,.06,vol,MAT,.012,.02);[FO.plaque(m,W,sg*.90,.78+.40*u,.17,.13,FO.ton(vol,.75),MAT,.0,.085) for u in(-1,0,1)]
                    if f>0 and .30<h_<.42:                                                        # un balcon : une dalle ronde, un garde-corps
                        s.balcon(m,W,bord,g,coll)
                    elif .60<h_<.70:                                                              # un bac de fleurs de nuit
                        FO.pave(m,(W[0]-UP*.02,dd,UP,nn),0,-.02,.55,.13,.30,BOIS,MAT,.01,.06);[s.feuillage(m,FO.pt(W,g.uniform(-.45,.45),.20+.1*g.random(),.22),.17,g) for _ in range(4)]
        # le socle, les bandeaux, la corniche et le garde-corps du toit
        vis=[ca[i]<top-.4 for i in range(N)]
        if niv==0:
            bandeau(m,P,bas,y0+.42,.13,.09,FO.ton(mur,.80),garde=[ca[i]<y0 for i in range(N)])
            for f in range(1,nf):bandeau(m,P,y0+f*hf-.16,y0+f*hf+.04,.03,.12,bord,dessous=False,garde=[ca[i]<y0+f*hf-.3 for i in range(N)])
        s.toit(m,b,niv,g,P,top,toit,bord,coll,vis)
    def entour(s,m,R,d,h,col):
        """le relief d'un encadrement : une moulure qui suit l'arche"""
        an=np.linspace(0,math.pi,6);C=[(-d-.09,0.)]+[(-math.cos(a)*(d+.09),h-d+math.sin(a)*(d+.09)) for a in an]+[(d+.09,0.)];P=[];F=[];Nn=[]
        for x,y in C:
            r=np.array([x,max(y-(h-d),0)]);r=r/(np.linalg.norm(r)+1e-9)
            P+=[FO.pt(R,x-r[0]*.09,y-r[1]*.09,.055),FO.pt(R,x-r[0]*.03,y-r[1]*.03,.15),FO.pt(R,x+r[0]*.06,y+r[1]*.06,.15),FO.pt(R,x+r[0]*.09,y+r[1]*.09,.0)];o=R[1]*r[0]+R[2]*r[1];Nn+=[R[3]*.4-o,R[3]-o*.3,R[3]+o*.4,o+R[3]*.2]
        for i in range(len(C)-1):
            for j in range(3):a,b=i*4+j,(i+1)*4+j;F+=[(a,b,b+1),(a,b+1,a+1)]
        m.add(P,Nn,col,MAT,F,None,None,False)
    def balcon(s,m,W,col,g,coll):
        o,u,v,n=W;c=o-UP*.92;an=np.linspace(0,math.pi,7);C=[(-math.cos(a)*1.15,math.sin(a)*1.05) for a in an];ha=[c+u*x+n*y for x,y in C];F=[(0,i,i+1) for i in range(1,6)]
        m.add(ha,UP,col,PIERRE,F,None,None,False);m.add([p-UP*.22 for p in ha],-UP,FO.ton(col,.7),MAT,F,None,None,False)
        for i in range(6):q=(ha[i]+ha[i+1])/2-c;quad(m,ha[i]-UP*.22,ha[i+1]-UP*.22,ha[i+1],ha[i],q-UP*q[1],col,MAT)
        FO.tube(m,[p+UP*.80 for p in ha],.035,'#3a4668',NU,5,False)
        for i in range(0,7):FO.tube(m,[ha[i]+(c-ha[i])*.05,ha[i]+(c-ha[i])*.05+UP*.80],.018,'#3a4668',NU,3,False)
        if g.random()<.6:s.pot(m,c+u*.6+n*.35,g,.7)
        if coll is not None:coll.append(np.array(ha));[coll.append([ha[i],ha[i+1],ha[i+1]+UP*.82,ha[i]+UP*.82]) for i in range(6)];coll.append([ha[0]-UP*.22,ha[6]-UP*.22,ha[3]-UP*.22,ha[3]-UP*.22+u*.01])
    def pot(s,m,p,g,e=1.):
        r=.20*e;H=(np.array(p,float),V(1,0,0),V(0,0,-1),UP);c=['#a85f48','#4a6c8c','#b0a08c','#7a5a7a'][int(g.integers(4))];FO.tour(m,H,0,0,[(r*.6,0),(r*1.05,r*.9),(r*.9,r*1.7),(r*1.0,r*1.9),(r*.75,r*1.8)],c,MAT,8);[s.feuillage(m,np.array(p)+V(g.uniform(-.6,.6)*r,r*(2.2+k*.7),g.uniform(-.6,.6)*r),r*1.15,g) for k in range(3)]
    def feuillage(s,m,p,r,g):
        """une touffe : cinq facettes molles"""
        c=['#3f7d74','#4f8f6a','#356a72','#6a8f58'][int(g.integers(4))];w=g.uniform(0,6.28);a=w+np.arange(5)*1.2566;B=[p+V(math.cos(t)*r*g.uniform(.8,1.2),-r*.35,math.sin(t)*r*g.uniform(.8,1.2)) for t in a];T=p+UP*r*g.uniform(.8,1.2);D=p-UP*r*.7
        for i in range(5):
            x,y=B[i],B[(i+1)%5];q=(x+y)/2-p;m.add([x,y,T],q+UP*r,c,MAT,[(0,1,2)],None,None,False);m.add([x,y,D],q-UP*r,FO.ton(c,.7),MAT,[(0,1,2)],None,None,False)
    def toit(s,m,b,niv,g,P,top,toit,bord,coll,vis=None):
        N=len(P);po=Polygon(P);conv=po.area/po.convex_hull.area>.88;t=b['toit'] if conv else 'terrasse'
        if t in('dome','voute') and po.area<16:t='terrasse'
        if niv==2:
            if t=='dome':coupole(m,P,top,.42*math.sqrt(po.area),toit,MAT,((1,0),(.92,.5),(.62,.85),(0,1)))
            elif t=='voute':coupole(m,P,top,.2*math.sqrt(po.area),toit,MAT,((1,0),(.75,.75),(0,1)))
            else:
                dalle(m,P,top,toit)
                if t=='gradins' or b['tour']:p2=offset(P,-min(1.6,.22*math.sqrt(po.area)));h=2.6;bandeau(m,p2,top,top+h,0,0,MURS[b['teinte']],MAT,False);(coupole(m,p2,top+h,.4*math.sqrt(po.area)*.7,toit,MAT,((1,0),(.7,.7),(0,1))) if b['tour'] else dalle(m,p2,top+h,toit))
            return
        # la corniche, le petit mur du tour, et le sol du toit
        ga=[True]*N;bandeau(m,P,top-.30,top+.05,.04,.26,bord,garde=vis);I=offset(P,-.26);_,_,_,n=aretes(P)
        if t in('dome','voute'):
            h=(.40 if t=='dome' else .17)*math.sqrt(po.area);pr=((1,0),(.97,.22),(.84,.52),(.60,.80),(.30,.96),(0,1)) if t=='dome' else ((1,0),(.86,.42),(.60,.78),(.30,.95),(0,1));c=coupole(m,I,top+.02,h,toit,MAT,pr);dalle(m,P,top+.02,bord)
            if t=='dome' and niv==0:FO.tour(m,(V(c[0],top+h-.05,c[1]),V(1,0,0),V(0,0,-1),UP),0,0,[(.32,0),(.36,.12),(.14,.22),(.10,.55),(.20,.66),(.0,.95)],OR,NU,8)
            if niv==0:
                for k in range(6):                                                          # des côtes claires
                    a=k*math.pi/3+.3;q=[];D=I-c
                    for x,y in pr:
                        w=np.array([math.cos(a),math.sin(a)]);rr=max((np.dot(D[i],w) for i in range(N)));rr=min(rr,min([abs((D[i][0]*(D[(i+1)%N][1]-D[i][1])-D[i][1]*(D[(i+1)%N][0]-D[i][0]))/max(abs(w[0]*(D[(i+1)%N][1]-D[i][1])-w[1]*(D[(i+1)%N][0]-D[i][0])),1e-6)) for i in range(N) if np.dot((D[i]+D[(i+1)%N])/2,w)>0] or [rr]));q.append(V(c[0]+w[0]*rr*x,top+.05+h*y,c[1]+w[1]*rr*x))
                    FO.tube(m,q[:-1],.07,FO.ton(toit,1.35),MAT,4,False)
            if coll is not None:coll.append(('m',I,top+.02,h,pr))
            return
        for i in range(N):
            j=(i+1)%N;nn=V(n[i][0],0,n[i][1]);a0,a1,b0,b1=V(P[i][0],top+.05,P[i][1]),V(P[j][0],top+.05,P[j][1]),V(I[i][0],top,I[i][1]),V(I[j][0],top,I[j][1])
            quad(m,a0,a1,a1+UP*.40,a0+UP*.40,nn,MURS[b['teinte']],MAT);quad(m,b0,b1,b1+UP*.45,b0+UP*.45,-nn,MURS[b['teinte']],MAT);quad(m,a0+UP*.40,a1+UP*.40,b1+UP*.45,b0+UP*.45,UP,FO.ton(bord,1.05),MAT)
            if coll is not None:coll.append([b0,b1,b1+UP*.45,b0+UP*.45]);coll.append([a0+UP*.40,a1+UP*.40,b1+UP*.45,b0+UP*.45])
        if b.get('esc') is not None:
            import ville_dedans as VD;VD.plancher(m,I,top,toit,PIERRE,True,b['esc'][0],coll)
        else:
            dalle(m,I,top,toit,PIERRE)
            if coll is not None:coll.append(np.c_[I[:,0],np.full(N,top),I[:,1]])
        b['dessus']=I
        if t=='gradins' and po.area>34 or b['tour']:
            p2=offset(P,-min(1.9,.24*math.sqrt(po.area)));h=1.5 if t=='gradins' and not b['tour'] else 2.9;bandeau(m,p2,top,top+h,0,0,FO.ton(MURS[b['teinte']],1.06),MAT,False);b['etage']=(p2,top+h)
            if b['tour']:
                hh=.62*math.sqrt(Polygon(p2).area);c=coupole(m,p2,top+h,hh,toit,MAT);bandeau(m,p2,top+h-.2,top+h+.06,.03,.2,bord);niv==0 and FO.tour(m,(V(c[0],top+h+hh-.05,c[1]),V(1,0,0),V(0,0,-1),UP),0,0,[(.3,0),(.34,.12),(.12,.22),(.08,.9),(.2,1.05),(.0,1.5)],OR,NU,8)
                if coll is not None:coll.append(('m',p2,top+h,hh,((1,0),(.84,.52),(.30,.96),(0,1))))
            else:
                dalle(m,p2,top+h,toit,PIERRE);niv==0 and bandeau(m,p2,top+h-.16,top+h+.04,.02,.14,bord)
                if coll is not None:coll.append(np.c_[p2[:,0],np.full(len(p2),top+h),p2[:,1]])
            if coll is not None:
                for i in range(len(p2)):j=(i+1)%len(p2);coll.append([V(p2[i][0],top,p2[i][1]),V(p2[j][0],top,p2[j][1]),V(p2[j][0],top+h,p2[j][1]),V(p2[i][0],top+h,p2[i][1])])
def triangles(coll):
    """la liste des formes solides, en triangles"""
    T=[]
    for c in coll:
        if isinstance(c,tuple):
            m=FO.M();coupole(m,c[1],c[2],c[3],'#000000',0,c[4])
            for P,F in zip(m.P,m.F):T.append(P[F].reshape(-1,3))
        else:
            c=np.array(c,float)
            if len(c)==4:T.append(c[[0,1,2,0,2,3]])
            else:
                F=FO._oreilles([(p[0],p[2]) for p in c]);T.append(c[np.array(F)].reshape(-1,3))
    return np.concatenate(T).astype('f4') if T else np.zeros((0,3),'f4')
