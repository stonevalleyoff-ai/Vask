"""Les décors composés à la main pour la surface : réglages de chaque lieu, et pièces uniques."""
import math, numpy as np
from formes import *
from habillage import CREME,ORANGE,BLEUN,CUIR,ACIER,NOIR,CUIVRE,OR_,AMBRE,TURQ,VERT_,coque_,detail
import details as D
BLANC={5:(['#cfc5b2','#c3b8a4','#d8cfbd','#bdb29d'],['#d9a52e','#3b4350','#d9a52e','#8d8f94'],'#2c2f36'),3:(['#4a4f5a','#525864','#424752'],['#cfc5b2','#d9a52e','#33373f'],'#1c1e23')}
STYLES={
 'E1_':dict(genre='epave',dens=1.2,pal=BLANC),'S01':dict(genre='epave',pal=BLANC),'E2_':dict(genre='epave',dens=1.3),'S03':dict(genre='epave'),
 'D1_':dict(genre='oume'),'S09':dict(genre='oume'),'D6_':dict(genre='oume',dens=1.3,propre=1),'S17':dict(genre='oume',propre=1,galerie=1),'S07':dict(genre='epave',galerie=1),'S27':dict(genre='camp',galerie=1),'S23':dict(genre='epave',galerie=1),'S22':dict(genre='epave',galerie=1),
 'C1_':dict(genre='epave'),'C2_':dict(genre='epave',dens=1.1),'C3_':dict(genre='epave',dens=1.3),'C4_':dict(genre='epave',dens=1.2),'C5_':dict(genre='epave',dens=1.),'C7_':dict(genre='epave',dens=1.2),'S05':dict(genre='epave',dens=1.2),
 'HautesEpaves':dict(loin=True),'Lointain':dict(loin=True),
 'K2_':dict(genre='camp',dens=1.3),'K3_':dict(genre='camp',dens=1.4),'K4_':dict(genre='camp',dens=1.4,murs=[(D.ecran,3),(D.cadrans,2),(D.coffret,2),(D.cables,2),(D.affiche,1),(D.etagere,1)]),
 'K5_':dict(genre='camp',dens=1.2,murs=[(D.outils,3),(D.etagere,2),(D.cables,2),(D.coffret,2),(D.affiche,1.6),(D.tuyaux_v,1.5),(D.ventilo,1),(D.toile,1)]),
 'K6_':dict(genre='camp',dens=1.4,murs=[(D.armes,4),(D.etagere,2),(D.affiche,1),(D.lanterne,1)]),'K7_':dict(genre='camp',dens=1.1),'K8_':dict(genre='camp',dens=1.),'PontDuCamp':dict(genre='camp',dens=1.),
 'S2':dict(genre='camp',dens=1.1),'S':dict(genre='epave',dens=1.1),'CourDuGuet':dict(genre='epave',dens=1.2),'Grande':dict(genre='epave'),'':dict(genre='epave')}
OS_,OSS='#cdbfa4','#a8977b'
SOL=lambda x,y,z:(A([x,y,z],float),A([1.,0,0]),A([0,0,-1.]),A([0,1.,0]))
def tourne(x,y,z,a):c,s=math.cos(a),math.sin(a);u=A([c,0,-s]);return A([x,y,z],float),u,A([-s,0,-c]),A([0,1.,0])
def vague(m,p,cap,L,H,r):
    """une vague de sable figée en verre au moment où elle déferle"""
    d=A([math.cos(cap),0,-math.sin(cap)]);t=A([-d[2],0,d[0]])                 # d : le long de la crête ; t : le sens où elle déferle
    prof=[(-1.5,-.35),(-.95,.12),(-.52,.52),(-.12,.86),(.22,1.),(.55,.96),(.76,.80),(.84,.62),(.78,.50),(.60,.60),(.40,.68),(.16,.60),(-.04,.36),(-.10,.05),(-.05,-.35)];n=max(6,int(L/2.2));R_=[]
    for i in range(n+1):
        a=i/n;e=math.sin(math.pi*min(1,.10+.80*a+.10*a))**.55 if 0<i<n else .22;e*=1+.13*math.sin(i*1.7+p[0]);b=p+d*(L*(a-.5))+t*(math.sin(a*3.+p[2])*H*.18)
        R_.append([b+t*(x*H*e*(.9+.1*r.random()))+A([0,1.,0])*(y*H*e*(1+.05*r.normal())) for x,y in prof])
    cols=[ton('#33424c',f) for f in(.85,1.,1.2)];fin=(float(np.clip(13./H,.7,1.7)),0)
    for i in range(n):
        for j in range(len(prof)-1):
            a,b,c,e=R_[i][j],R_[i+1][j],R_[i+1][j+1],R_[i][j+1];co=(a+b+c+e)/4;ce=(R_[i][2]+R_[i][12]+R_[i+1][2]+R_[i+1][12])/4 if j<4 or j>10 else (R_[i][5]+R_[i][10]+R_[i+1][5]+R_[i+1][10])/4
            for T in((a,b,c),(a,c,e)):
                no=np.cross(T[1]-T[0],T[2]-T[0])
                if np.linalg.norm(no)<1e-6:continue
                m.add(T,no if no.dot(co-ce)>0 else -no,'#7fa0a4' if j in(6,7) else cols[r.integers(3)],VITRE,[(0,1,2)],None,fin)
        if 0<i<n:                                                             # la lèvre goutte en éclats
            for _ in range(2):q=R_[i][7]*.5+R_[i][8]*.5+d*r.uniform(-1,1);eclat(m,q,A([0,-1.,0])+t*.25,H*r.uniform(.08,.22),H*r.uniform(.018,.035),'#6f8f95',r,VITRE,4)
def fulgurite(m,p,H,r):
    """la foudre a fondu le sable : un arbre de verre pâle, creux et tordu"""
    def branche(a,d,l,q,n):
        P=[a];k=max(3,int(l/.55))
        for i in range(k):d=unit(d+r.normal(0,.30,3)+A([0,.10,0]));P.append(P[-1]+d*l/k)
        tube(m,P,np.linspace(q,q*.45,len(P)),['#a9a08e','#93988f','#b5a78f'][int(r.integers(3))],PIERRE,6)
        if n>0:
            for _ in range(int(r.integers(2,4))):j=int(r.integers(1,len(P)-1));branche(P[j],unit(d+r.normal(0,.75,3)),l*r.uniform(.35,.6),q*.55,n-1)
    branche(A(p,float)-A([0,.4,0]),A([r.normal(0,.15),1.,r.normal(0,.15)]),H,H*.045,2)
    for _ in range(5):a=r.uniform(0,6.28);eclat(m,p+A([math.cos(a),-.03,math.sin(a)])*H*.12,A([math.cos(a)*.7,1,math.sin(a)*.7]),H*r.uniform(.08,.18),H*.03,'#4d626b',r)
def cotes(m,p,cap,n,r,rayon,pas,haut=0.):
    """cage thoracique d'une bête immense : colonne et côtes"""
    d=A([math.cos(cap),0,-math.sin(cap)]);t=A([-d[2],0,d[0]]);up=A([0,1.,0]);p=A(p,float);ep=[]
    for i in range(n*2+3):
        a=i/(n*2+2);q=p+d*((a-.5)*pas*(n+1))+up*(rayon*(1.02+.10*math.sin(a*math.pi)))+t*math.sin(a*4)*.4;ep.append(q);s=rayon*.075*(1-.45*abs(a-.4));bloc(m,q,(d+up*.1,up,t),(pas*.19,s,s*1.1),ton(OS_,r.uniform(.92,1.05)),PIERRE,.12);tube(m,[q,q+up*rayon*.17+d*.25],[s*.55,s*.2],OSS,PIERRE,5)
    for i in range(n):
        a=(i+1)/(n+1);q=p+d*((a-.5)*pas*(n+1))+up*(rayon*(1.0+.10*math.sin(a*math.pi)));k=rayon*(.72+.32*math.sin(math.pi*(a*.85+.1)))
        for s in(-1,1):
            fin=r.uniform(.35,.62) if r.random()<.28 else 1.;an=np.linspace(.08,2.05*fin,9 if fin==1 else 6);P=[q+t*(s*math.sin(z)*k)+up*((math.cos(z)-1)*rayon*.98)+d*(.12*z*pas) for z in an];tube(m,P,np.linspace(rayon*.055,rayon*(.026 if fin==1 else .045),len(P)),ton(OS_,r.uniform(.9,1.05)),PIERRE,7)
def crane(m,p,cap,e,r):
    """un crâne long, à bec, orbites profondes"""
    d=A([math.cos(cap),0,-math.sin(cap)]);up=A([0,1.,0]);t=np.cross(up,d);p=A(p,float);tube(m,[p-d*e*.9+up*e*.35,p-d*e*.5+up*e*.62,p+up*e*.60,p+d*e*.55+up*e*.42,p+d*e*1.25+up*e*.22,p+d*e*1.9-up*e*.02],[e*.30,e*.52,e*.56,e*.40,e*.24,e*.05],OS_,PIERRE,9);tube(m,[p-d*e*.5-up*e*.02,p+d*e*.5-up*e*.05,p+d*e*1.5-up*e*.12],[e*.2,e*.17,e*.05],OSS,PIERRE,7)
    for s in(-1,1):
        q=p+t*(s*e*.50)+d*e*.12+up*e*.70;n=unit(t*s+up*.25+d*.2);R=(q,unit(np.cross(up,n)),unit(np.cross(n,np.cross(up,n))),n);disque(m,R,0,0,e*.21,'#1b1a20',MAT,10,.03);anneau(m,R,0,0,e*.18,e*.28,e*.09,OSS,PIERRE,10);tube(m,[p+t*s*e*.42-d*e*.35+up*e*.9,p+t*s*e*.75-d*e*.9+up*e*1.35,p+t*s*e*.8-d*e*1.5+up*e*1.4],[e*.15,e*.1,e*.02],OSS,PIERRE,6)
    for i in range(7):
        for s in(-1,1):q=p+d*e*(.35+i*.18)+t*s*e*(.34-i*.035)+up*e*(.18-i*.03);tube(m,[q,q-up*e*.16],[e*.04,e*.006],'#e3d8bf',PIERRE,4,False)
def anneau_geant(m,p,cap,ray,r,casse=(.12,.36)):
    """grand anneau oumé à demi enseveli, brisé"""
    n=unit(A([math.sin(cap),.10,math.cos(cap)]));u=unit(np.cross([0,1.,0],n));v=np.cross(n,u);p=A(p,float);N=22
    for i in range(N):
        a=i/N
        if casse[0]<a<casse[1]:continue
        z=(i+.5)*2*math.pi/N;ra=u*math.cos(z)+v*math.sin(z);ta=v*math.cos(z)-u*math.sin(z);q=p+ra*ray
        if q[1]<p[1]-ray*.62:continue
        k=ray*math.pi/N*.97;bloc(m,q,(ta,ra,n),(k,ray*.13,ray*.10),['#d2b799','#c8ab8b','#dac2a6'][i%3],PIERRE,ray*.02);bloc(m,q+ra*ray*.03,(ta,ra,n),(k*.98,ray*.025,ray*.112),OR_,PIERRE,.02)
        if i%3==0:
            for s in(-1,1):tour(m,(q+n*s*ray*.10,ta,ra,n*s),0,0,[(ray*.075,0),(ray*.06,ray*.035),(0,ray*.04)],OR_,PIERRE,10)
def ampoules(m,a,b,fl,r,n=7,c=None):
    """guirlande de lampes entre deux points"""
    P=pend(a,b,fl,n+1);tube(m,P,.02,NOIR,MAT,3,False)
    for i in range(1,n+1):
        q=P[i];T=(q-A([0,.03,0]),A([1.,0,0]),A([0,0,1.]),A([0,-1.,0]));tour(m,T,0,0,[(.05,0),(.05,.06)],'#3b414c',PEINT,6);tour(m,T,0,0,[(.05,.06),(.085,.14),(.05,.21),(0,.23)],c or(AMBRE if r.random()<.85 else ORANGE),LUEUR,7)
def fanions(m,a,b,fl,r,n=9):
    P=pend(a,b,fl,n+1);tube(m,P,.018,NOIR,MAT,3,False);d=unit(A(b,float)-A(a,float));no=unit(np.cross(d,[0,1.,0]))
    for i in range(1,n+1):
        q=P[i];c=[ORANGE,CREME,'#4f6078','#7d3f34'][int(r.integers(4))];w,h=r.uniform(.16,.26),r.uniform(.3,.55)
        for s in(1,-1):m.add([q-d*w,q+d*w,q-A([0,h,0])+no*r.uniform(-.1,.1)],no*s,c,MAT,[(0,1,2)])
def banniere(m,o,u,w,h,c,r,marque=True):
    """étendard de la Main Noire, bas déchiré, visible des deux côtés"""
    u=unit(u);v=A([0,1.,0]);n=np.cross(u,v);o=A(o,float);k=9;bas=[-h*(1-.12*r.random()-(.16 if i%3==1 else 0)) for i in range(k)];tube(m,[o-u*(w/2+.15),o+u*(w/2+.15)],.045,CUIR,MAT,6)
    for s in(1,-1):
        for i in range(k-1):
            x0,x1=(-.5+i/(k-1))*w,(-.5+(i+1)/(k-1))*w;z=lambda j:n*(.09*math.sin(j*1.5+o[0]));m.add([o+u*x0+z(i)*.3,o+u*x1+z(i+1)*.3,o+u*x1+v*bas[i+1]+z(i+1)*1.6,o+u*x0+v*bas[i]+z(i)*1.6],n*s,ton(c,1.04 if i%2 else .92),MAT,[(0,1,2),(0,2,3)])
        if marque:main_noire(m,(o+n*s*.20,u*s,v,n*s),0,-h*.48,w*.62,NOIR if c!=BLEUN else CREME,0.)
def bache(m,P,c,r,fl=.7,n=5):
    """toile tendue entre quatre points, à grands plis"""
    P=[A(q,float) for q in P];G=[[(P[0]*(1-a)+P[1]*a)*(1-b)+(P[3]*(1-a)+P[2]*a)*b-A([0,1.,0])*fl*(math.sin(math.pi*a)*math.sin(math.pi*b)+.12*math.sin(a*9)*math.sin(math.pi*b)) for a in np.linspace(0,1,n+1)] for b in np.linspace(0,1,n+1)]
    for i in range(n):
        for j in range(n):
            q=[G[i][j],G[i][j+1],G[i+1][j+1],G[i+1][j]];no=unit(np.cross(q[1]-q[0],q[3]-q[0]));no=no if no[1]>0 else -no
            for s in(1,-1):m.add(q,no*s,ton(c,(1.05 if (j)%2 else .93)*(1 if s>0 else .72)),MAT,[(0,1,2),(0,2,3)])
def mat(m,a,b,q=.07,c=CUIR):tube(m,[a,b],q,c,MAT,6)
def feu(m,x,y,z,r):
    for i in range(9):a=i*.698;eclat(m,A([x+math.cos(a)*.62,y-.05,z+math.sin(a)*.62]),A([math.cos(a)*.3,1,math.sin(a)*.3]),r.uniform(.2,.34),.13,'#33424c',r)
    for i in range(5):a=i*1.257;tube(m,[A([x+math.cos(a)*.45,y+.05,z+math.sin(a)*.45]),A([x-math.cos(a)*.05,y+.42,z-math.sin(a)*.05])],.055,'#3a2a22',MAT,5)
    for i in range(6):a=r.uniform(0,6.3);q=r.uniform(0,.22);eclat(m,A([x+math.cos(a)*q,y+.05,z+math.sin(a)*q]),A([0,1.,0]),r.uniform(.3,.75),.12,[ORANGE,AMBRE,'#ffd68a'][i%3],r,LUEUR,4)
def touret(m,x,y,z,a,q,l,r,c=ORANGE):
    """gros touret de câble, couché sur la tranche"""
    d=A([math.cos(a),0,-math.sin(a)]);u=np.cross([0,1.,0],d);R=(A([x,y+q,z])-d*l/2,u,A([0,1.,0]),d);tour(m,R,0,0,[(q*.62,0),(q*.62,l)],NOIR,MAT,10)
    for i in range(4):tour(m,R,0,0,[(q*.62,l*(.15+i*.2)),(q*.66,l*(.2+i*.2)),(q*.62,l*(.25+i*.2))],ORANGE if i==2 else '#26272e',MAT,10)
    for k,s in((0,-1),(l,1)):R2=(R[0]+d*k,u*s,R[2],d*s);tour(m,R2,0,0,[(q,-.08),(q,.0),(0,0)],'#7a5a3a',MAT,12,0,True);anneau(m,R2,0,0,q*.12,q*.26,.05,ACIER,NU,8)
def tas_eclats(m,x,y,z,q,r,n=16,c='#33424c'):
    for i in range(n):a=r.uniform(0,6.3);l=q*r.random()**.7;eclat(m,A([x+math.cos(a)*l,y-.08,z+math.sin(a)*l]),A([math.cos(a)*.8*r.random(),1,math.sin(a)*.8*r.random()]),r.uniform(.25,1.)*(1.25-l/q)*q*.6,r.uniform(.12,.3)*q*.5,c if r.random()<.8 else '#6f8f95',r)
def decor(terre,h1,de):
    """pièces uniques. grand(n) : maillage qui porte ombre, visible de loin ; pr(x,y,z) : objet de près"""
    from habillage import MAILLES
    def extra(ch):
        r=np.random.default_rng(77);grand=lambda n:MAILLES.setdefault('grand_'+n,M());pr=lambda x,y,z:detail(A([x,y,z],float));pi=math.pi;X,Z_=A([1.,0,0]),A([0,0,1.])
        # ---- les dunes : de grandes formes, et du vide entre elles
        for x,z,cap,L,H in((15,-24,0,30,11),(24,31,pi,22,9),(-97,8,pi/2,38,14),(-9,-39,-.708,34,13),(101,29,pi,26,10),(60,-19,0,28,12),(-62,-94,0,26,10),(-70,96,pi,30,12),(-128,-28,pi/2+.4,24,11),(92,52,-pi/2,24,11)):vague(grand('vague_%d_%d'%(x,z)),A([x,h1(x,z)-1.2,z]),cap,L,H,r)
        cotes(grand('cotes'),(-18,h1(-18,0)+.6,.6),.08,5,r,14.6,3.5)
        anneau_geant(grand('anneau'),(6,17,-100),.35,34,r)
        # ---- le vaisseau de Soren : siège arraché, pupitre encore allumé, arceaux de la verrière
        m=pr(4.5,1,8);C1_,C2_='#cfc5b2','#3b4350'
        for z,h in((3.6,2.9),(5.1,3.3)):tube(m,[(1.,2.7,z),(1.8,h+.35,z-.1),(4.5,h+.75,z-.25),(6.6,h+.45,z-.1)]+([(8.1,2.1,z)] if z>4 else [(7.1,h+.1,z)]),.085,C1_,PEINT,7)
        tube(m,[(4.5,3.65,3.35),(4.5,4.05,4.85),(4.5,3.2,6.6)],.06,C1_,PEINT,6)
        R=tourne(4.5,.12,10.55,pi);W=(R[0],R[1],A([0,1.,0]),R[1]*0+A([0,0,-1.]));pave(m,W,0,.5,2.6,.5,.55,C2_,PEINT,.06);pave(m,W,0,1.12,2.7,.1,.75,C1_,PEINT,.05)
        for x,w,c in((-1.7,.55,'#2d6a66'),(0,.85,'#59d8c8'),(1.6,.5,'#b8452f')):pave(m,W,x,1.62,w+.1,.42,.16,C2_,PEINT,.05,.2);plat(m,W,[(x-w,1.28),(x+w,1.28),(x+w,1.95),(x-w,1.95)],c,LUEUR if c!='#b8452f' else MAT,.365)
        for i in range(9):pave(m,W,-2.2+i*.55,1.12,.06,.05,.04,[AMBRE,TURQ,ORANGE][i%3],LUEUR,.012,.75)
        S_=tourne(4.6,.12,8.4,pi+.35);pave(m,S_,0,0,.36,.34,.42,'#33373f',PEINT,.05);pave(m,S_,0,.02,.42,.42,.16,'#8c4a34',MAT,.06,.42);q=pt(S_,0,-.38,.95);bloc(m,q,(S_[1],S_[2]*.25+S_[3],np.cross(S_[1],S_[2]*.25+S_[3])),(.42,.55,.1),'#8c4a34',MAT,.07);bloc(m,q+A([0,.62,0]),(S_[1],A([0,1.,0]),S_[2]),(.22,.14,.1),'#7a3d2c',MAT,.05)
        for x,l in((2.2,1.5),(3.4,.9),(5.6,1.3),(7.,.8)):tube(m,[(x,2.9,8.+x*.2),(x+.1,2.9-l*.5,8.1+x*.2),(x-.05+.2*(x>4),2.9-l,8.+x*.2)],.028,[NOIR,ORANGE][int(x)%2],MAT,5)
        # ---- grande coque : câbles et gaines d'un flanc à l'autre
        for x in(141,147,154,161,170,178,183):y=r.uniform(12,18.5);g=grand('coque_cables');tube(g,pend((x,y,-14.4),(x+r.uniform(-4,4),y+r.uniform(-3,2),14.4),r.uniform(1.5,4),10),.07,[NOIR,'#33506e','#8c4a34'][x%3],MAT,4,False)
        g=grand('coque_cables');tube(g,coude([(136,15.4,-13.6),(158,15.4,-13.6),(160,17.6,-13.6),(184,17.6,-13.6)],1.2,4),.42,CREME,PEINT,8)
        for x in(139,146,153,164,171,178):y=15.4 if x<158 else 17.6;tube(g,[(x-.12,y,-13.6),(x+.12,y,-13.6)],.5,'#8c4a34',PEINT,8)
        tube(g,[(136,11.8,13.7),(184,11.8,13.7)],.3,'#a95c39',PEINT,7)
        # ---- puits de l'ascenseur : colonnes montantes dans les coins
        g=grand('puits')
        for x,z,q,c in((189.4,-34.5,.26,CREME),(189.9,-34.6,.14,CUIVRE),(200.6,-34.5,.22,'#4f6078'),(201.5,-28.3,.16,ORANGE),(201.5,-27.8,.12,NOIR)):
            tube(g,[(x,0,z),(x,51,z)],q,c,PEINT,7)
            for y in np.arange(2.,50,6.2):tube(g,[(x,y-.15,z),(x,y+.15,z)],q*1.3,ton(c,.7) if c!=NOIR else ACIER,NU,7)
        # ---- la cour du guet : l'emblème au sol, les étendards
        m=grand('cour_guet');main_noire(m,(A([205.,41.352,-115.4]),X,A([0,0,-1.]),A([0,1.,0])),0,0,7.4,CREME,.0);anneau(m,(A([205.,41.342,-116.]),X,A([0,0,-1.]),A([0,1.,0])),0,0,8.9,9.3,.012,ORANGE,PEINT,28)
        for x,u in((187.25,Z_),(222.75,-Z_)):
            for z,c in((-107,BLEUN),(-125.5,ORANGE)):banniere(m,(x,49.6,z),u,2.6,5.2,c,r)
        for x,c in((199,ORANGE),(211,BLEUN)):banniere(m,(x,49.2,-97.15),X,2.3,4.6,c,r)
        for a,b in(((187,49.8,-104),(195,47.4,-108.5)),((223,49.8,-104),(215,47.4,-108.5)),((187,49.8,-129),(195,47.4,-124.5)),((223,49.8,-129),(215,47.4,-124.5)),((195,47.4,-108.5),(215,47.4,-108.5)),((195,47.4,-124.5),(215,47.4,-124.5))):ampoules(m,a,b,.9 if abs(a[0]-b[0])<10 else 1.7,r,5 if abs(a[0]-b[0])<10 else 9)
        # ---- la cour du camp : étendards de l'entrée, guirlandes, bâches, feu de camp
        m=grand('camp');banniere(m,(221.15,5.7,-159.2),Z_,2.2,3.9,BLEUN,r);banniere(m,(221.15,5.7,-140.8),Z_,2.2,3.9,ORANGE,r);banniere(m,(256.75,5.6,-165.8),Z_,2.,3.4,ORANGE,r);banniere(m,(256.75,5.6,-147.2),Z_,2.,3.4,BLEUN,r);banniere(m,(227.,5.7,-132.75),X,2.,3.2,CREME,r)
        for a,b,f,n in(((222.4,5.6,-157),(236.2,5.0,-151),1.1,8),((236.2,5.0,-151),(250.6,6.3,-139),1.2,8),((236.2,5.0,-151),(244.4,5.0,-157),.7,5),((244.4,5.0,-157),(257,5.6,-151),.9,7),((244.4,5.0,-157),(241.6,3.4,-172),1.,7),((222.6,5.4,-167),(234.,3.4,-172),.9,6),((229,2.7,-141),(236.2,5.,-151),.8,6)):ampoules(m,a,b,f,r,n)
        for a,b,f in(((222.4,5.8,-144.6),(236.2,5.1,-150),.8),((250.6,6.2,-138.6),(257,5.9,-133),.4),((251.6,2.7,-164.6),(257,5.7,-168),.4)):fanions(m,a,b,f,r)
        for x,z,t in((236.2,-151,5.1),(244.4,-157,5.1)):mat(m,(x,2.4 if x<240 else 4.6,z),(x,t,z),.07)
        for P,c in((((223.2,3.9,-146.2),(229.4,3.2,-146.6),(229.2,3.4,-152.2),(223.2,4.2,-152.6)),'#7d3f34'),(((246.6,3.6,-166.6),(253,3.9,-166.8),(253,4.3,-171.8),(246.4,4.1,-171.8)),'#3d4f68'),(((230.4,3.4,-133),(224.,3.8,-133),(224.,3.2,-137.6),(230.4,3.,-137.8)),'#c8b48a')):
            bache(m,P,c,r)
            for q in P:
                if ch.sol(A(q))<.3 and not ch.dedans([A(q)-A([0,1.,0])]).any():mat(m,(q[0],0,q[2]),(q[0],q[1]+.25,q[2]),.06)
        feu(pr(229.2,.2,-168.2),229.2,.02,-168.2,r)
        # ---- le hangar : marquage au sol, grand étendard, carcasses pendues
        m=grand('hangar');S0=(A([282.,.046,-157.]),X,A([0,0,-1.]),A([0,1.,0]))
        anneau(m,S0,0,0,8.2,8.7,.010,CREME,PEINT,28);anneau(m,S0,0,0,4.9,5.1,.010,ORANGE,PEINT,24)
        for i in range(12):a=i*pi/6;p=dep(S0,math.cos(a)*9.6,math.sin(a)*9.6,0,a);plat(m,p,[(-.5,-.16),(.5,-.16),(.5,.16),(-.5,.16)],ORANGE if i%2 else CREME,MAT,.010)
        banniere(m,(288.5,12.6,-174.95),X,4.4,7.4,BLEUN,r);banniere(m,(271,12.6,-174.95),X,3.,5.6,ORANGE,r)
        for x,z,l in((277,-162,4.2),(287.4,-151.4,3.4),(276.6,-150.6,5.)):D.chaine(m,(A([x,14.,z]),X,Z_,A([0,-1.,0])),l+2.6,r,{})
        # ---- le forage : tuyaux du trépan, éclats extraits, guirlandes
        m=grand('forage')
        for a,b,c in(((317,20,-168.4),(306.5,.4,-179),ORANGE),((328,20,-168.4),(337.6,.4,-176),NOIR),((328,20,-151.6),(337.8,.4,-145),CREME),((317,20,-151.6),(303.,.4,-146),NOIR)):P=[A(a,float),A(a)+A([0,-3.,0]),(A(a)+A(b))/2-A([0,3.5,0]),A(b)+A([0,.2,0]),A(b,float)];tube(m,coude(P,3.,4),.16,c,PEINT,6)
        for x,z,q in((303.4,-183,2.6),(337.2,-180.4,2.4),(337.4,-139.4,2.6),(314,-135.6,2.2),(303,-137,1.9)):tas_eclats(m,x,terre(x,z),z,q,r,20)
        for a,b in(((312.6,9,-168.4),(312.6,9,-151.6)),((332.4,9,-168.4),(332.4,9,-151.6)),((312.6,9,-151.6),(332.4,9,-151.6)),((301.6,7.6,-150),(312.6,9,-151.6)),((301.6,7.6,-172),(312.6,9,-168.4)),((332.4,9,-168.4),(339,8.6,-176)),((332.4,9,-151.6),(339,8.6,-142))):ampoules(m,a,b,1.1,r,8,VERT_ if r.random()<.0 else None)
        for x,z,u,c in((301.6,-181,Z_,ORANGE),(338.8,-166,Z_,BLEUN),(322,-134.2,X,BLEUN)):banniere(m,(x,7.7,z),u,2.2,4.2,c,r)
        for x,z,a in((302.,-143.4,0),(338.2,-150,0),(309.4,-134.6,pi/2)):touret(m,x,terre(x,z),z,a,.72,.7,r)
        # ---- pied de la falaise : la porte oumée, ses anneaux, ses gardiens
        m=grand('falaise');F=(A([322.5,7.2,-186.4]),X,A([0,1.,0]),Z_)
        for q,w,c in((6.2,.5,'#c8ab8b'),(5.2,.28,OR_),(3.6,.4,'#d2b799'),(2.3,.22,OR_)):anneau(m,F,0,0,q-w,q,.22,c,PIERRE,26)
        for i in range(12):a=i*pi/6;p=dep(F,math.cos(a)*4.4,math.sin(a)*4.4,0,a);pave(m,p,0,0,.5,.07 if i%3 else .16,.2,OR_ if i%3 else '#d2b799',PIERRE,.03)
        class B_:pass
        for x,s in((310.6,1),(334.4,1)):b=B_();b.rng=r;b.o=A([x,3.2,-185.]);b.B=np.eye(3);b.t=A([2.4,6.8,2.4]);from habillage import statue;statue(b,m,{})
        for x,z,h,a in((306.6,-183.6,3.4,.2),(338,-183.,2.6,-.25),(304.4,-180.6,1.8,.35)):y=terre(x,z);bloc(m,(x,y+h/2-.3,z),(X+A([0,a,0]),A([-a,1.,.1]),Z_),(.55,h/2,.35),'#c8ab8b',PIERRE,.12);bloc(m,(x-a*h*.2,y+h*.62,z+.04),(X+A([0,a,0]),A([-a,1.,.1]),Z_),(.57,.06,.36),OR_,PIERRE,.02)
        # ---- la région au loin : sable et éclats au bord du grand vide
        m=grand('bord')
        for x,z,q in((128.6,-9.6,2.),(128.4,11.5,1.8),(222,-94.5,1.6)):tas_eclats(m,x,terre(x,z),z,q,r,14)
    return extra

STYLES_ARENE={'TempleOuest':dict(genre='oume'),'T2_':dict(genre='epave',dens=1.2),'AR3':dict(genre='epave',dens=1.3,galerie=1),'AR1':dict(genre='oume',propre=1,galerie=1),'AR4':dict(genre='epave',galerie=1),'':dict(genre='epave')}
def decor_arene(h1,CX,FOND):
    """autour de la cuvette : des vagues figées qui déferlent vers la machine, et ce qu'elle a arraché aux épaves"""
    from habillage import MAILLES
    def extra(ch):
        r=np.random.default_rng(31);grand=lambda n:MAILLES.setdefault('grand_'+n,M())
        for i,(a,L,H) in enumerate(((.55,26,10),(1.15,20,8),(2.05,24,11),(2.62,20,9),(3.7,24,10),(4.35,26,12),(5.35,28,11))):
            x,z=CX+math.cos(a)*43,math.sin(a)*43;vague(grand('vague%d'%i),A([x,h1(x,z)-1.4,z]),math.atan2(-math.cos(a),-math.sin(a)),L,H,r)
        m=grand('restes')
        for a in(.35,1.2,1.95,2.45,3.45,4.0,4.4,5.0,5.5,5.95):
            if abs(math.sin(a))*22<5.5 or abs(math.cos(a))*22<4.5:continue
            q=22.3;x,z=CX+math.cos(a)*q,math.sin(a)*q;y=h1(x,z);n=A([-math.cos(a),0,-math.sin(a)]);u=np.cross([0,1.,0],n);R=(A([x,y-.1,z]),u,A([0,1.,0]),n)
            for k in range(5):
                c=['#5b6d86','#a95c39',CREME,'#8c4a34','#4f6078'][int(r.integers(5))];w,h=r.uniform(.5,1.3),r.uniform(.8,2.4);p=pt(R,r.uniform(-2.2,2.2),h*.45,r.uniform(-.4,.5));t=r.uniform(-.7,.7);v=unit(A([0,1.,0])*math.cos(t)+u*math.sin(t)-n*r.uniform(0,.5));bloc(m,p,(np.cross(v,n),v,np.cross(np.cross(v,n),v)),(w,h,.05),c,PEINT,.03)
            for k in range(3):p=pt(R,r.uniform(-2,2),0,r.uniform(-.2,.5));tube(m,[p,p+unit(A([0,1.,0])+u*r.uniform(-.8,.8)+n*r.uniform(-.5,.3))*r.uniform(1.4,3.4)],r.uniform(.06,.13),[ACIER,ORANGE,CUIVRE][k],NU,6)
            roue(m,(pt(R,r.uniform(-1.6,1.6),.7,.5),u,unit(A([0,1.,0])-n*.4),unit(n+A([0,.4,0]))),0,0,r.uniform(.7,1.1),9,.16,['#8c4a34',ACIER][int(r.integers(2))],PEINT)
        for x,z in((-120,-6),(-120,6)):pass
    return extra
