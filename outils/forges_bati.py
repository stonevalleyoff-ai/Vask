# suite de forges.py : ce qui est bâti. Des orgues de basalte, les machines des Oumé qui tournent encore, et le forage de la Main Noire.
NOIR,ENCRE,GRIS='#37313d','#29252f','#4e4650';PO,PO2,POC='#6a5a5c','#4f444c','#87726a';BL,BL2,CR,ORA,ROU,FER='#2c3b55','#3d4f6c','#cdbd9c','#bd5f2c','#5a3428','#6c6a70'
BR=V(1.,.36,.07)
def bloc2(m,c,ax,d,col,k=PEINT,ch=.03):
    """comme formes.bloc, mais chaque chanfrein n'est posé qu'une fois : ici la lumière est rangée dans les points, et deux faces l'une sur l'autre scintilleraient"""
    ax=np.array([FO.unit(a) for a in ax]);c=np.array(c,float);d=np.array(d,float);ch=min(ch,d.min()*.45) if ch>.0125 else 0.;co=ax.T
    for i in range(3):
        j,l=(i+1)%3,(i+2)%3
        for s in(-1,1):
            P=[c+ax[i]*d[i]*s+ax[j]*a*(d[j]-ch)+ax[l]*b*(d[l]-ch) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))];m.add(P,ax[i]*s,col,k,[(0,1,2),(0,2,3)],[(a*(d[j]-ch),b*(d[l]-ch)) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],(d[j],d[l]))
        if ch:
            for s in(-1,1):
                for t in(-1,1):o=lambda q,x,y:c+ax[i]*q*(d[i]-ch)+ax[j]*s*(d[j]-x)+ax[l]*t*(d[l]-y);m.add([o(-1,0,ch),o(1,0,ch),o(1,ch,0),o(-1,ch,0)],ax[j]*s+ax[l]*t,col,k,[(0,1,2),(0,2,3)],[(-d[i]*.5,d[l]),(d[i]*.5,d[l]),(d[i]*.5,d[l]),(-d[i]*.5,d[l])],(d[i],d[l]))
    if ch>.05:
        for s in itertools.product((-1,1),repeat=3):
            s=np.array(s);q=s*d;e=s*ch;m.add([c+co@(q-e*V(0,1,1)),c+co@(q-e*V(1,0,1)),c+co@(q-e*V(1,1,0))],co@s,col,k,[(0,1,2)],[(0,d[0])]*3,(d[0],d[0]))
import itertools
FO.bloc=bloc2
def RY(o):return FO.rep(o,Z1,X1)
class T_(FO.M):
    def __init__(s,choc=False,proche=0.):super().__init__();s.choc=choc;s.proche=proche
TAS={}
def tas(n,choc=False,proche=0.):return TAS.setdefault(n,T_(choc,proche))
def face(m,P,n,col,k,demi=None):
    """un quadrilatère à plat"""
    P=np.array(P,float);u=P[1]-P[0];v=P[3]-P[0];a,b=np.linalg.norm(u)/2,np.linalg.norm(v)/2;m.add(P,n,col,k,[(0,1,2),(0,2,3)],[(-a,-b),(a,-b),(a,b),(-a,b)],demi or (a,b))
def prisme(m,o,ax,r,h,col,k=MAT,nb=6,ph=0.,pas=4.,ep=.16,toit=None,bas=1.):
    """un prisme à pans : chaque pan est à plat, coupé tous les « pas » mètres pour prendre la lumière ; un chanfrein clair en haut"""
    ax=FO.unit(ax);x=np.cross(ax,Z1 if abs(ax[2])<.8 else X1);x=FO.unit(x);z=np.cross(x,ax);o=np.array(o,float);a=ph+np.arange(nb+1)*2*PI/nb;c=[x*math.cos(t)+z*math.sin(t) for t in a];n=max(1,int(round((h-ep)/pas)));hh=np.linspace(0,h-ep,n+1);R=lambda t:r*(bas+(1-bas)*t/h)
    for i in range(nb):
        no=FO.unit(c[i]+c[i+1])
        for p,q in zip(hh[:-1],hh[1:]):face(m,[o+c[i]*R(p)+ax*p,o+c[i+1]*R(p)+ax*p,o+c[i+1]*R(q)+ax*q,o+c[i]*R(q)+ax*q],no,col,k,(r*.5,99.))
        e=r-ep;m.add([o+c[i]*R(h)+ax*(h-ep),o+c[i+1]*R(h)+ax*(h-ep),o+c[i+1]*e+ax*h,o+c[i]*e+ax*h],FO.unit(no+ax),FO.ton(col,1.35),k,[(0,1,2),(0,2,3)])
    m.add([o+ax*h]+[o+c[i]*(r-ep)+ax*h for i in range(nb)],ax,toit if toit is not None else FO.ton(col,1.1),k,[(0,i+1,(i+1)%nb+1) for i in range(nb)],[(0,0)]+[(r-ep*.5,0)]*nb,(r,99.))
def bl(m,c,d,col,k=PEINT,ax=(X1,UP,Z1),ch=.05):FO.bloc(m,c,ax,d,col,k,ch)
def poutre(m,a,b,w,col,k=PEINT,h=None,pas=6.):
    a,b=V(*a),V(*b);l=np.linalg.norm(b-a);t=(b-a)/l;s=np.cross(t,UP);s=FO.unit(s) if np.linalg.norm(s)>.05 else X1;u=np.cross(s,t);n=max(1,int(round(l/pas)))
    for i in range(n):p=a+t*l*(i+.5)/n;FO.bloc(m,p,(t,u,s),(l/n/2,(h or w)/2,w/2),col,k,min(.05,w*.2))
def chaine_(m,a,b,r,col,fl=0.):
    """de gros maillons, un à plat, un debout"""
    a,b=V(*a),V(*b);l=np.linalg.norm(b-a);n=max(2,int(l/(r*2.6)));P=FO.pend(a,b,fl,n)
    for i in range(n):
        p=(P[i]+P[i+1])/2;t=FO.unit(P[i+1]-P[i]);s=np.cross(t,Z1);s=FO.unit(s);q=np.cross(s,t);w=s if i%2 else q;L=np.linalg.norm(P[i+1]-P[i])*.5+r*.42
        for sg in(-1,1):FO.bloc(m,p+w*r*.52*sg,(t,w,np.cross(t,w)),(L*.78,r*.19,r*.19),col,NU,.01)
        for sg in(-1,1):FO.bloc(m,p+t*L*.86*sg,(w,t,np.cross(w,t)),(r*.55,r*.19,r*.19),col,NU,.01)
H_=lambda x,z,y0=30.,y1=-40.:next((y for y in np.arange(y0,y1,-.25) if champ([(x,y,z)])[0]>0),y1)
# ------------------------------------------------------------------ les orgues : des colonnes à six pans, partout
OL,OP=tas('orgues_loin'),tas('orgues_pres',True);g=np.random.default_rng(5)
def orgue(m,x,z,n,R,h0,h1,y=None,sens=1,pen=.05):
    """un bouquet de prismes serrés, plus hauts au milieu"""
    inc=FO.unit(V(g.normal()*pen,1,g.normal()*pen))*sens;rr=R/math.sqrt(n)*1.02;L=[(i,j) for i in range(-6,7) for j in range(-6,7)];L=sorted((math.hypot((i+j*.5)*1.732,j*1.5)+g.uniform(0,.5),i,j) for i,j in L)[:n];ph=g.uniform(0,6)
    for q,i,j in L:
        u,v=(i+j*.5)*1.732*rr,j*1.5*rr;c,s=math.cos(ph),math.sin(ph);px,pz=x+u*c-v*s,z+u*s+v*c;h=h0+(h1-h0)*max(0.,1-q/(1.9*math.sqrt(n)))+g.uniform(-.14,.14)*(h1-h0);col=FO.ton([NOIR,GRIS,ENCRE,'#403544'][int(g.integers(4))],g.uniform(.92,1.12));prisme(m,(px,LAVE-1.5 if y is None else y,pz),inc,rr*1.0,h,col,MAT,6,ph+PI/6+PI/2,4.5)
bete=V(-25.,LAVE,-27.)
for k in range(90):
    a=g.uniform(0,2*PI);q=g.uniform(.80,.95);x,z=47*q*math.cos(a),-4+48*q*math.sin(a)
    if math.hypot(x-bete[0],z-bete[2])<18 or (abs(x-20)<14 and abs(z-4)<5) or any(math.hypot(x-c[0]-n[0]*8,z-c[2]-n[2]*8)<8 for c,n,_ in FOURS) or math.hypot(x-CH[0]+2,z-CH[2]-6)<7:continue
    hm=g.uniform(4,15) if z<22 else g.uniform(4,20);orgue(OL,x,z,int(g.integers(5,13)),g.uniform(2.2,4.6),hm*.35,hm)
for x,z,n,R,a,b in((-13,16,9,3.4,3,9),(9,10,7,2.6,2,6),(22,-33,12,4.2,5,13),(12,-30,7,2.8,2,7),(-4,8,5,2.,1.5,4),(-24,14,8,3.,4,10),(34,-38,10,3.6,6,14)):orgue(OL,x,z,n,R,a,b)
# celles du plafond pendent, la pointe en bas
for k in range(34):
    a=g.uniform(0,2*PI);q=math.sqrt(g.uniform(.05,.72));x,z=50*q*math.cos(a),-4+50*q*math.sin(a)
    if math.hypot(x-FOR[0],z-FOR[2])<9 or (z>14 and abs(x)<16):continue
    y=-14+38*(max(0.,1-q**2.4))**(1/2.4)+2.5;h=g.uniform(5,15)*(1.2-.6*q);orgue(OL,x,z,int(g.integers(4,10)),g.uniform(1.8,3.8),h*.35,h,y,-1)
# ------------------------------------------------------------------ les Oumé : pierre noircie, filets d'or
OU,OUS=tas('oume'),tas('oume_sol',True)
def four(c,n,r,i):
    """la bouche d'un grand four : un arc de grosses pierres, des griffes de métal, et la braise derrière"""
    n=FO.unit(n);s=np.cross(UP,n);o=c+n*1.2;nb=18
    for j in range(nb):
        a=(j+.5)*2*PI/nb;d=s*math.cos(a)+UP*math.sin(a);t=-s*math.sin(a)+UP*math.cos(a);w=(r+1.4)*math.tan(PI/nb)*.97;e=.35*(j%2);FO.bloc(OU,o+d*(r+1.3+e*.3),(d,t,n),(1.55+e*.3,w,1.3+e*.5),FO.ton([PO,PO2][j%2],1.),PIERRE,.14);FO.bloc(OU,o+d*(r-.22)+n*.2,(d,t,n),(.13,w*.9,1.1),OR,NU,.03)
        if j%3==1:FO.bloc(OU,o+d*(r+1.4)+n*(1.35+e*.5),(d,t,n),(.5,.5,.12),OR,NU,.04)
    for j in range(7):
        x=(j-3)*r*.27;h=math.sqrt(max(.1,r*r-x*x))
        for sg,l in((1,.62+.1*(j%2)),(-1,.50-.12*(j%2))):prisme(OU,o+s*x+UP*h*sg*1.02+n*.1,-UP*sg,.34,h*l,FER,NU,6,0,3.,.1,bas=1.5)
    # le socle et ses deux bornes
    for sg in(-1,1):prisme(OU,o+s*sg*(r+4.)-UP*(r+5)+n*.5,UP,1.5,r*1.5+5,PO2,PIERRE,8,.39,3.5,.2);FO.tour(OU,RY(o+s*sg*(r+4.)+UP*(r*.5)+n*.5),0,0,[(1.7,0),(1.9,.3),(1.9,.7),(1.2,1.1),(1.2,1.5),(.5,2.2),(0,2.3)],OR if i%2 else PO,PIERRE if i%2==0 else NU,10)
for i,(c,n,r) in enumerate(FOURS):four(c,n,r,i)
# la roue à braise : elle trempe dans le lac et monte le feu aux forges. Elle tourne toute seule depuis mille ans
RO=V(20.,-26.5,4.);RR=11.
ROUE=T_()
for sg in(-1,1):
    o=Z1*1.5*sg;R=FO.rep(o,X1*sg,UP);FO.anneau(ROUE,R,0,0,RR-1.5,RR-.3,.5,PO2,PIERRE,36);FO.anneau(ROUE,R,0,0,RR-1.05,RR-.8,.62,OR,NU,36);FO.anneau(ROUE,R,0,0,4.1,4.9,.45,PO2,PIERRE,24);FO.tour(ROUE,R,0,0,[(1.9,0),(1.9,.5),(1.2,.9),(1.2,1.2),(0,1.3)],FER,NU,12)
    for j in range(9):
        a=j*2*PI/9;d=V(math.cos(a),math.sin(a),0);t=V(-d[1],d[0],0);FO.bloc(ROUE,o+d*(RR*.5)+Z1*sg*.2,(d,t,Z1),(RR*.37,.42,.24),PO,PIERRE,.1);FO.bloc(ROUE,o+d*(RR*.5)+Z1*sg*.47,(d,t,Z1),(RR*.33,.09,.05),OR,NU,.02)
for j in range(18):
    a=j*2*PI/18;d=V(math.cos(a),math.sin(a),0);t=V(-d[1],d[0],0);q=d*(RR-.2)
    FO.bloc(ROUE,q-t*.9,(d,t,Z1),(1.05,.13,1.45),PO2,PIERRE,.04);FO.bloc(ROUE,q+d*.95-t*.45,(d,t,Z1),(.12,.5,1.35),FER,NU,.04)
    for sg in(-1,1):FO.bloc(ROUE,q+Z1*1.35*sg-t*.40,(d,t,Z1),(1.,.5,.1),FER,NU,.04)
    FO.bloc(ROUE,q+t*.35,(d,t,Z1),(.86,.74,1.20),BR,LUEUR,.45)
for sg in(-1,1):
    for dx in(-1,1):poutre(OU,RO+V(dx*6.5,-12.,sg*4.2),RO+V(dx*.7,.4,sg*3.1),1.5,PO2,PIERRE,1.7,4.)
    bl(OU,RO+V(0,.2,sg*3.2),(1.8,1.5,.9),PO,PIERRE,ch=.2);FO.tour(OU,FO.rep(RO+V(0,.2,sg*4.1),X1*sg,UP),0,0,[(1.1,0),(1.1,.25),(.7,.4),(0,.45)],OR,NU,12);poutre(OU,RO+V(-4.2,-6.5,sg*3.8),RO+V(4.2,-6.5,sg*3.8),.9,PO2,PIERRE,1.,3.)
# la conduite : un canal de pierre sur des piles, où la braise coule encore jusqu'au grand four
CAN=[V(19,-21.6,-1.2),V(14.8,-22.3,-13),V(8,-23.5,-30),V(1.5,-24.6,-46)]
CAN=trace_(CAN,3.)
for a,b in zip(CAN[:-1],CAN[1:]):
    t=FO.unit(b-a);s=FO.unit(np.cross(UP,t));u=np.cross(t,s);l=np.linalg.norm(b-a)/2+.05;FO.bloc(OU,(a+b)/2-u*.55,(t,u,s),(l,.45,1.7),PO2,PIERRE,.1)
    for sg in(-1,1):FO.bloc(OU,(a+b)/2+s*sg*1.5+u*.25,(t,u,s),(l,.55,.3),PO,PIERRE,.1);FO.bloc(OU,(a+b)/2+s*sg*1.82+u*.1,(t,u,s),(l,.08,.04),OR,NU,.02)
for k in range(1,len(CAN)-1,3):
    p=CAN[k];prisme(OU,(p[0],LAVE-1,p[2]),UP,1.2,p[1]-LAVE-.1,PO2,PIERRE,8,.39,4.,.15);FO.tour(OU,RY(p-UP*2.6),0,0,[(1.25,0),(1.6,.5),(1.6,.9),(2.2,1.6)],PO,PIERRE,8)
# le balcon de la sortie : un dallage en éventail, un garde-corps de bornes et de chaînes, et le grand sceau
def sol_rond(m,c,r,col,nb=14,rangs=4):
    for i in range(rangs):
        r0,r1=r*i/rangs,r*(i+1)/rangs;k=max(4,int(nb*(i+1)/rangs)*2)
        for j in range(k):
            a0,a1=(j+.5*(i%2))*2*PI/k,(j+1+.5*(i%2))*2*PI/k;e=.05;h=.05+.05*g.random();P=[c+V(math.cos(a)*q,h,math.sin(a)*q) for q,a in((r0+e,a0+e/(r0+1)),(r1-e,a0+e/r1),(r1-e,a1-e/r1),(r0+e,a1-e/(r0+1)))];face(m,P,UP,FO.ton(col,g.uniform(.82,1.12)),PIERRE,(r/rangs/2,r1*PI/k))
            for q in range(4):A_,B_=P[q],P[(q+1)%4];face(m,[A_-UP*.25,B_-UP*.25,B_,A_],np.cross(UP,B_-A_)*-1,FO.ton(col,.7),PIERRE)
sol_rond(OUS,ENT,5.9,PO)
# les marches, entre deux rampes de pierre
for i in range(12):h=.3*(i+1);bl(OUS,(0,h/2-.1,34.9+.33*i),(2.5-.04*(i%2),h/2+.1,.2),[PO,PO2][i%2],PIERRE,ch=.04)
for sg in(-1,1):
    for i in range(4):bl(OUS,(sg*2.95,.75+i*.9-.5,35.2+i*1.),(.42,1.+i*.45,.56),[PO2,PO][i%2],PIERRE,ch=.1);bl(OU,(sg*2.95,1.32+i*1.35,35.2+i*1.),(.2,.05,.3),OR,NU,ch=.02)
BOR=[]
for k in range(13):
    a=-PI/2+(k-6)*.36+.18;p=ENT+V(math.cos(a)*5.9,0,math.sin(a)*5.9)
    if p[0]>3.6 and p[2]>30. or p[2]>36:continue
    BOR.append(p);prisme(OUS,p-UP*.3,UP,.21,1.05,PO2,PIERRE,8,.39,2.,.05);FO.tour(OUS,RY(p+UP*.74),0,0,[(.16,0),(.22,.05),(.22,.12),(.15,.24),(.05,.32),(0,.33)],OR,NU,8)
for a,b in zip(BOR[:-1],BOR[1:]):
    chaine_(OU,a+UP*.62,b+UP*.62,.10,FER,.2)
arc=V(0,HE,40.)
for j in range(11):
    a=PI*(j+.5)/11;d=V(math.cos(a),math.sin(a),0);t=V(-d[1],d[0],0);FO.bloc(OUS,arc+UP*2.3+d*3.55,(d,t,Z1),(.75,.56,.9),[PO,PO2][j%2],PIERRE,.1);FO.bloc(OUS,arc+UP*2.3+d*2.82-Z1*.5,(d,t,Z1),(.06,.5,.12),OR,NU,.02)
for sg in(-1,1):
    for j in range(3):bl(OUS,arc+V(sg*3.32,.35+j*.78,0),(.72+.08*(j%2),.38,.95),[PO2,PO][j%2],PIERRE,ch=.08)
# le sceau d'or sur l'île : « plus bas, on ne creuse pas ». Le foret est passé au travers, et quelque chose l'a soulevé par en dessous
SC=V(FOR[0],ILE[1],FOR[2]);sol_rond(OUS,ILE+V(0,-.02,0),11.2,PO2,16,6)
for j in range(16):
    a=j*2*PI/16+.1;d=V(math.cos(a),0,math.sin(a));t=V(-d[2],0,d[0]);sou=(.25+.55*g.random())*(1. if j not in(2,3,4,9) else 1.5);ax=FO.unit(d*math.cos(sou)+UP*math.sin(sou));n_=np.cross(t,ax)*-1;n_=n_ if n_[1]>0 else -n_;w=3.9*math.tan(PI/16)*.93
    c=SC+d*3.25+ax*.95+UP*.1;FO.bloc(OUS,c,(ax,t,n_),(1.05,w,.17),PO,PIERRE,.06);FO.bloc(OU,c+n_*.18+ax*.55,(ax,t,n_),(.12,w*.92,.03),OR,NU,.01);FO.bloc(OU,c+n_*.18-ax*.35,(ax,t,n_),(.07,w*.85,.03),OR,NU,.01);FO.tour(OU,FO.rep(c+n_*.19+ax*.1,ax,t),0,0,[(.26,0),(.26,.03),(.14,.03),(.14,0)],OR,NU,10)
# les ateliers, au fond : des cheminées, et des rangées de niches où le feu couve. Ça donne l'échelle
def paroi_(a,y,r0=24.,r1=66.):
    d=V(math.cos(a),0,math.sin(a));return next((r for r in np.arange(r0,r1,.4) if champ([(d[0]*r,y,-4+d[2]*r)])[0]>.3),None),d
g=np.random.default_rng(21)
def niche_(a,y,w,h):
    r_,d=paroi_(a,y)
    if r_ is None or any(np.hypot(*(d*r_+V(0,0,-4)-c)[[0,2]])<r+4.5 and abs(y-c[1])<r+5 for c,n,r in FOURS) or abs(d[2]*r_-4-CH[2])<9 and d[0]<-.3 and y<2:return
    n=-d;s=np.cross(UP,n);o=V(0,y,-4)+d*(r_-.2)
    for sg in(-1,1):FO.bloc(OU,o+s*sg*(w+.45)+n*.3,(s,UP,n),(.45,h+.3,1.3),PO,PIERRE,.12)
    for j in range(5):t=PI*(j+.5)/5;q=s*math.cos(t)+UP*math.sin(t);FO.bloc(OU,o+UP*h+q*(w+.45)+n*.35,(q,-s*math.sin(t)+UP*math.cos(t),n),(.45,(w+.45)*.33,1.4),[PO2,PO][j%2],PIERRE,.1)
    FO.bloc(OU,o-UP*(h+.5)+n*.6,(s,UP,n),(w+1.2,.35,1.7),PO2,PIERRE,.12);FO.bloc(OU,o+UP*(h+w+1.)+n*1.2,(s,UP,n),(w*.5,.16,.3),OR,NU,.04)
    nb=8;P=[o+n*.1]+[o+n*.1+s*math.cos(t)*w+UP*(h+math.sin(t)*w) for t in np.linspace(0,PI,nb)]+[o+n*.1-s*w-UP*h,o+n*.1+s*w-UP*h];OU.add(P,n,BR,LUEUR,[(0,i+1,i+2) for i in range(nb+1)]+[(0,nb+2,1)])
    for q in(-.33,.33):FO.bloc(OU,o+s*w*q*1.6+UP*.1+n*.35,(s,UP,n),(.13,h+w*.8,.13),FER,NU,.03)
for y,n,w,h in((-22.,30,1.25,1.5),(-9.,24,1.0,1.3),(4.,18,.85,1.1)):
    for k in range(n):
        a=k*2*PI/n+y*.37
        if g.random()<.22 or (.9<a%(2*PI)<2.25 and y>-15):continue
        niche_(a,y+.8*math.sin(a*3),w,h)
for k in range(15):
    a=-2.9+k*.415+g.normal()*.05;q=g.uniform(36,41);x,z=q*math.cos(a),-4+q*math.sin(a)
    if math.hypot(x-bete[0],z-bete[2])<19 or z>22 or math.hypot(x-OUE[0],z-OUE[2])<15 or any(math.hypot(x-c[0]-n[0]*8,z-c[2]-n[2]*8)<7.5 for c,n,_ in FOURS) or math.hypot(x-CH[0],z-CH[2]-5)<7 or (x>26 and z>-8):continue
    r=g.uniform(1.7,2.7);H=g.uniform(16,38);y=LAVE-1
    prisme(OU,(x,y,z),UP,r*1.35,7.,PO2,PIERRE,8,.39,3.5,.3);prisme(OU,(x,y+6.9,z),UP,r,H,PO,PIERRE,8,.39,3.5,.25,bas=1.12);FO.tour(OU,RY(V(x,y+6.9+H-.2,z)),0,0,[(r*1.05,0),(r*1.35,.7),(r*1.35,1.5),(r*.95,1.5)],PO2,PIERRE,8,ph=.39);FO.disque(OU,RY(V(x,y+6.9+H+.9,z)),0,0,r*.98,BR,LUEUR,8)
    for t in np.arange(.18,.95,.19):FO.anneau(OU,RY(V(x,y+6.9+H*t,z)),0,0,r*1.0,r*1.14,.3,OR if int(t*10)%2 else FER,NU,8)
    for i in range(8):
        t=i*PI/4;d=V(math.cos(t),0,math.sin(t))
        for w in(.28,.66):
            if g.random()<.55:FO.bloc(OU,V(x,y+6.9+H*w,z)+d*r*.985,(np.cross(UP,d),UP,d),(.2,.95,.06),BR,LUEUR,.02)
# ------------------------------------------------------------------ la Main Noire
PI_,PIS=tas('pirate'),tas('pirate_sol',True)
def treillis(m,a,b,w0,w1,n,ep,col,col2):
    """un pied de tour : quatre montants et des croix"""
    a,b=V(*a),V(*b);t=FO.unit(b-a);s=FO.unit(np.cross(t,Z1 if abs(t[2])<.7 else X1));u=np.cross(s,t);C=[(1,1),(-1,1),(-1,-1),(1,-1)];P=[[a+(b-a)*i/n+(s*c0+u*c1)*(w0+(w1-w0)*i/n) for c0,c1 in C] for i in range(n+1)]
    for j in range(4):poutre(m,P[0][j],P[n][j],ep,col,PEINT,None,4.)
    for i in range(n):
        for j in range(4):poutre(m,P[i][j],P[i+1][(j+1)%4],ep*.55,col2,PEINT,None,9.);poutre(m,P[i+1][j],P[i+1][(j+1)%4],ep*.6,col2,PEINT,None,9.)
TOP=V(FOR[0],8.,FOR[2])
for j,(a,cas) in enumerate(((.5,0),(2.3,0),(3.95,1),(5.5,0))):
    d=V(math.cos(a),0,math.sin(a));pied=SC+d*8.6
    if cas:treillis(PI_,pied,pied+(TOP-pied)*.42+V(-1.3,-.6,1.),.75,.6,4,.26,BL,ORA);treillis(PI_,TOP+d*.9-UP*1.,TOP+d*2.9-UP*11,.45,.55,4,.24,BL,ORA)
    else:treillis(PI_,pied,TOP+d*.9-UP*1,.75,.42,9,.26,[BL,BL2][j%2],[ORA,CR,ORA,CR][j])
    bl(PIS,pied+UP*.25,(1.2,.35,1.2),FER,NU,(d,UP,np.cross(d,UP)),.08)
    for s1 in(-1,1):
        for s2 in(-1,1):FO.rivet(PI_,RY(pied+V(s1*.85,.6,s2*.85)),0,0,.14)
FO.tour(PI_,RY(TOP-UP*1.4),0,0,[(0,0),(1.9,0),(2.2,.3),(2.2,2.),(1.6,2.5),(1.6,3.3),(.9,3.8),(0,3.8)],BL,PEINT,12,net=True);FO.anneau(PI_,RY(TOP-UP*.6),0,0,2.1,2.5,.45,ORA,PEINT,14)
for a in(.3,1.9,3.4,4.9):d=V(math.cos(a),0,math.sin(a));FO.tube(PI_,[TOP+d*1.3+UP*2,TOP+d*1.9+UP*12,TOP+d*2.1+UP*31],.13,ENCRE,PEINT,5,False)
# la tige du foret : elle descend droit, puis elle est tordue et rejetée hors du trou
tg=[TOP-UP*1.4,TOP-UP*12,SC+V(.1,10,0),SC+V(.9,5.2,.6),SC+V(2.6,2.9,2.),SC+V(4.9,2.6,4.1),SC+V(6.6,1.,5.6)];tg=trace_(tg,1.2);FO.tube(PIS,tg,.42,FER,NU,8)
for i in range(2,len(tg)-1,3):t=FO.unit(tg[i+1]-tg[i]);x=FO.unit(np.cross(t,X1));FO.tour(PI_,FO.rep(tg[i]-t*.25,x,np.cross(t,x)),0,0,[(.44,0),(.58,.06),(.58,.44),(.44,.5)],[ORA,ROU][i%2],PEINT,8)
# la tête de forage, mordue : trois cônes à dents, l'un arraché
tf=SC+V(8.,.9,6.6);dr=FO.unit(V(1.2,-.35,.9));x=FO.unit(np.cross(dr,UP));y=np.cross(dr,x)
FO.tour(PIS,FO.rep(tf-dr*1.6,x,y),0,0,[(.5,0),(1.1,.5),(1.3,1.1),(1.3,1.7),(.9,1.9),(0,2.)],ORA,PEINT,10)
for j in range(2):
    a=j*2.1+.4;c=tf+dr*.5+(x*math.cos(a)+y*math.sin(a))*.62;ax=FO.unit(dr+(x*math.cos(a)+y*math.sin(a))*-.5);xx=FO.unit(np.cross(ax,UP));yy=np.cross(ax,xx);FO.tour(PI_,FO.rep(c,xx,yy),0,0,[(.66,0),(.66,.3),(.42,.72),(.15,1.)],FER,NU,10)
    for q in range(3):
        for w in range(9):b=w*2*PI/9+q*.3;rr=.62-.17*q;p=c+ax*(.25+q*.26)+(xx*math.cos(b)+yy*math.sin(b))*rr;FO.tour(PI_,FO.rep(p,np.cross(ax,xx*math.cos(b)+yy*math.sin(b)),ax),0,0,[(.10,0),(0,.2)],CR,NU,4)
# la passerelle, du chemin à l'île : des tôles et des câbles. Le milieu est tombé
def passerelle(a,b,w,trous=(),n=9):
    a,b=V(*a),V(*b);L=np.linalg.norm(b-a);t=(b-a)/L;s=FO.unit(np.cross(t,UP));l=L/n/2
    for i in range(n):
        p=a+t*L*(i+.5)/n-UP*.55*math.sin(PI*(i+.5)/n)
        if i in trous:continue
        FO.bloc(PIS,p+UP*-.08,(t,UP,s),(l*.97,.08,w),[BL2,FER,BL,ROU,FER][i%5],PEINT if i%5!=1 else NU,.03)
        for q in(-1,1):FO.bloc(PI_,p+s*q*w*.92-UP*.28,(t,UP,s),(l,.16,.09),ORA if i%3 else BL,PEINT,.02)
        for q in(-.5,0,.5):FO.bloc(PI_,p+t*q*l*1.3+UP*.015,(t,UP,s),(.05,.025,w*.8),FER,NU,.01)
    for q in(-1,1):
        for i in range(n+1):
            if i in trous and i-1 in trous:continue
            p=a+t*L*i/n-UP*.55*math.sin(PI*i/n)+s*q*w;poutre(PI_,p-UP*.3,p+UP*1.15,.09,BL if i%2 else ROU)
        Q=[a+t*L*i/n-UP*(.55*math.sin(PI*i/n)-1.1+(.9 if i in trous else 0))+s*q*w for i in range(n+1)];FO.tube(PI_,trace_(Q,.8),.05,ENCRE,PEINT,4,False)
PA,PB=V(26.2,-15.03,-13.3),V(11.,-17.95,-11.6);passerelle(PA,PB,1.35,(4,5),11)
for p in(PA+V(.6,0,0),PB-V(.9,0,0)):
    for q in(-1,1):poutre(PIS,p+Z1*q*1.75-UP*.5,p+Z1*q*1.75+UP*3.1,.26,BL);FO.disque(PI_,RY(p+Z1*q*1.75+UP*3.1),0,0,.2,ORA)
PC,PD=V(-10.6,-17.98,-6.4),V(-17.6,-18.55,-3.)
# le camp laissé en plan : caisses, bidons, lanternes, casques, étendard
def caisse(m,c,d,a,col):ax=(V(math.cos(a),0,math.sin(a)),UP,V(-math.sin(a),0,math.cos(a)));c=V(*c);FO.bloc(m,c+UP*d[1],ax,d,col,PEINT,.06);[FO.bloc(m,c+UP*d[1]+ax[0]*q*d[0]*.62,ax,(.07,d[1]+.03,d[2]+.03),FER,NU,.02) for q in(-1,1)]
def bidon(m,c,col,couche=None):
    c=V(*c)
    if couche is None:R=RY(c)
    else:d=V(math.cos(couche),0,math.sin(couche));R=FO.rep(c+UP*.33-d*.45,UP,np.cross(d,UP))
    FO.tour(m,R,0,0,[(0,0),(.33,0),(.35,.04),(.33,.08),(.33,.30),(.35,.33),(.33,.36),(.33,.60),(.35,.63),(.33,.66),(.33,.86),(.35,.90),(.31,.90),(0,.88)],col,PEINT,12)
def casque(m,c,a,col):c=V(*c);d=V(math.cos(a),.35,math.sin(a));d=FO.unit(d);x=FO.unit(np.cross(d,UP));FO.tour(m,FO.rep(c,x,np.cross(d,x)),0,0,[(.19,-.02),(.21,.03),(.19,.16),(.12,.25),(0,.28)],col,PEINT,10);FO.tour(m,FO.rep(c,x,np.cross(d,x)),0,0,[(.27,0),(.27,.03),(.19,.05)],col,PEINT,10)
g=np.random.default_rng(9)
for c,d,a,col in(((-6.5,-17.95,-15.5),(.8,.55,.6),.4,BL),((-7.9,-17.95,-14.2),(.6,.45,.6),1.2,CR),((-6.7,-16.85,-15.3),(.55,.4,.45),.7,ORA),((5.,-17.95,-20.),(.9,.6,.7),.2,ORA),((3.1,-17.95,-20.6),(.6,.5,.6),.9,BL2),((36.8,-15,-18.6),(.8,.55,.6),.5,BL),((38.4,-15,-17.4),(.6,.5,.55),1.3,ORA),((-4.4,0.02,33.4),(.7,.5,.55),.5,BL),((-4.9,.02,32.),(.5,.38,.5),1.1,CR),((-30,-21,-.9),(.8,.5,.6),.2,BL2)):caisse(PIS,c,d,a,col)
for c,col,cu in(((-8.4,-17.95,-16.4),ORA,None),((6.7,-17.95,-19.1),BL2,None),((7.5,-17.95,-18.),ORA,2.2),((35.2,-15,-19.4),CR,None),((-4.2,.05,34.8),ORA,None),((-3.6,.05,30.),ROU,1.),((9.2,-17.95,-3.2),ROU,.4),((-31.5,-21,.1),ORA,None)):bidon(PIS,c,col,cu)
for c,a,col in(((3.,-17.9,-5.),.3,ORA),((-3.4,-17.9,-6.4),2.,CR),((-9.2,-17.9,-9.7),4.,ORA),((33.,-14.95,-17.3),1.,ORA),((2.6,.1,28.),5.,CR)):casque(PI_,c,a,col)
# l'étendard à la main noire, planté de travers
def etendard(p,h,a,l=1.7,H=3.):
    p=V(*p);d=V(math.cos(a),0,math.sin(a));up=FO.unit(UP+d*.12);poutre(PIS,p,p+up*h,.14,ROU);n=np.cross(d,UP);o=p+up*(h-.3)+d*.1;poutre(PI_,o,o+d*l,.1,FER,NU);Q=[]
    for i in range(6):
        for j in range(4):Q.append(o+d*l*j/3-UP*H*i/5*(1-.10*(j%2)*(i==5))+n*.16*math.sin(i*1.1+j*1.3)*(i/5+.2))
    F=[(i*4+j,i*4+j+1,i*4+j+5) for i in range(5) for j in range(3)]+[(i*4+j,i*4+j+5,i*4+j+4) for i in range(5) for j in range(3)]
    for s_ in(1,-1):PI_.add(np.array(Q)+n*.02*s_,n*s_,CR,MAT,F)
    for s_ in(1,-1):
        R=(o+d*l*.5-UP*H*.5+n*.14*s_,d*s_,UP,n*s_);FO.plat(PI_,R,[(-.38,-.45),(.38,-.45),(.46,.1),(-.46,.1)],ENCRE)
        for q in range(4):x=-.37+q*.245;FO.plat(PI_,R,[(x-.09,.05),(x+.09,.05),(x+.08,.62-.1*abs(q-1.6)),(x-.08,.62-.1*abs(q-1.6))],ENCRE)
        FO.plat(PI_,R,[(.38,-.3),(.5,-.28),(.74,.1),(.62,.2),(.4,.02)],ENCRE)
etendard((-8.6,-18,-18.),6.4,.5);etendard((-5.3,0,30.2),4.0,-.5,1.3,2.2)
# la grue à cage, au bord de l'île, et sa cage ouverte d'un coup de griffe
gp=V(-3.,-18,-20.5);prisme(PIS,gp,UP,.75,1.1,BL,PEINT,8,0,2.);treillis(PI_,gp+UP*1.,gp+UP*9,.4,.4,5,.16,BL,CR);treillis(PI_,gp+UP*8.6,gp+V(-7.5,11.5,-6.),.35,.2,6,.13,ORA,BL);chaine_(PI_,gp+V(-7.5,11.4,-6.),gp+V(-7.5,-1.5,-6.),.16,FER)
cg=gp+V(-7.5,-4.3,-6.)
for j in range(10):
    a=j*2*PI/10;d=V(math.cos(a),0,math.sin(a));
    if j in(1,2):FO.tube(PI_,[cg+d*1.15+UP*2.5,cg+d*1.9+UP*1.5,cg+d*2.3+UP*.7],.07,ROU,PEINT,5)
    else:poutre(PI_,cg+d*1.15,cg+d*1.15+UP*2.6,.11,ROU)
for y in(0,2.6):FO.anneau(PI_,RY(cg+UP*y),0,0,1.0,1.35,.16,BL,PEINT,12)
FO.disque(PI_,RY(cg),0,0,1.2,FER,NU);poutre(PI_,cg+UP*2.7,cg+UP*3.,.3,FER,NU)
# ------------------------------------------------------------------ chaînes géantes, creusets, rail du plafond
CHN=tas('chaines')
for a,b,r,fl in(((-20,20,20),(-33,-4,-28),.55,7.),((26,16,26),(44,-2,-10),.5,6.),((8,23,-4),(41,8,-34),.5,7.),((-10,23,-26),(-36,6,-8),.55,8.),((-14,24,10),(-14,-14,10),.45,0),((38,14,-29),(38,-21,-29),.45,0),((-44,10,-10),(-44,-22,-10),.45,0),((21,20,20),(21,-10,20),.4,0)):chaine_(CHN,a,b,r,FER,fl)
def creuset(p,plein=True):
    p=V(*p);FO.tour(OU,RY(p),0,0,[(0,0),(1.,.1),(1.7,.8),(1.95,1.8),(2.,2.6),(2.25,2.7),(2.25,3.),(1.8,3.),(1.7,2.5)],FER,NU,12);FO.anneau(OU,RY(p+UP*1.7),0,0,1.9,2.12,.25,OR,NU,14);FO.disque(OU,RY(p+UP*2.55),0,0,1.75,BR if plein else ENCRE,LUEUR if plein else MAT,12)
    for q in(-1,1):poutre(OU,p+X1*q*2.1+UP*2.4,p+UP*5.2+X1*q*.25,.2,FER,NU)
    bl(OU,p+UP*5.3,(.5,.25,.3),FER,NU)
for p in((-14,-19.3,10),(38,-26.4,-29),(-44,-27.2,-10),(21,-15.3,20)):creuset(p)
# des lanternes oubliées, encore allumées
LAMPES=[(V(2.35,HE+1.5,39.0),9.),(V(-3.4,-15.9,-15.2),9.),(V(35.2,-12.4,-18.8),9.),(V(-3.7,2.0,34.2),9.),(V(3.7,2.0,35.),9.),(V(-34.5,-18.6,-.2),9.),(V(12.3,-15.1,-11.8+1.9),7.),(V(38.5,-9.3,8.6),8.),(V(27.,-2.4,24.5),8.)]
for c,_ in LAMPES:
    y=next(t for t in np.arange(c[1],c[1]-6,-.05) if champ([(c[0],t,c[2])])[0]>0 or t<c[1]-5.9);poutre(PI_,(c[0]+.22,y-.1,c[2]),(c[0]+.22,c[1]+.45,c[2]),.09,ROU);poutre(PI_,(c[0]+.26,c[1]+.42,c[2]),(c[0]-.08,c[1]+.42,c[2]),.07,ROU)
    R=RY(c-UP*.2);FO.tour(PI_,R,0,0,[(.17,0),(.17,.06),(.11,.08)],BL,PEINT,8);FO.tour(PI_,R,0,0,[(.11,.07),(.13,.2),(.11,.33)],BR,LUEUR,8);FO.tour(PI_,R,0,0,[(.19,.33),(.14,.42),(.04,.5),(0,.5)],ORA,PEINT,8)
# des griffures : quatre sillons d'un coup, le fond encore rouge
def griffure(c,a,L,w=.30,e=.55):
    c=V(*c);d=V(math.cos(a),0,math.sin(a));s=V(-d[2],0,d[0]);R=(c,d,s,UP)
    for q in range(4):
        l=L*(1-.12*abs(q-1.4));o=(q-1.5)*e;b=[(t*l,o+.25*math.sin(t*2.2)+.06*math.sin(t*9+q)) for t in np.linspace(0,1,7)];k=[math.sin(PI*min(1,.12+t*.95))**.7 for t in np.linspace(0,1,7)]
        for m_,wd,col,ma,z in((PI_,w*1.0,'#1d1519',MAT,.125),(PI_,w*.45,BR,LUEUR,.14)):FO.plat(m_,R,[(x,y-wd*.5*k_) for (x,y),k_ in zip(b,k)]+[(x,y+wd*.5*k_) for (x,y),k_ in zip(b[::-1],k[::-1])],col,ma,z)
for dx,dz,a,L in((4.6,2.2,.35,3.4),(2.6,5.,1.25,3.),(-4.2,2.8,2.5,3.2),(-4.6,-2.6,3.6,2.6)):griffure(SC+V(dx,0,dz),a,L)
griffure((29.5,-15.,-13.),.1,3.)
# des rails, de l'île jusqu'à la porte ronde, et deux wagonnets
RA=trace_([(-5.5,-17.9,-7.5),(-11,-17.95,-6),(-18,-18.55,-3),(-26,-19.95,1),(-33,-20.95,4),(-43,-21.35,8.2)],.9)
for a,b in zip(RA[:-1],RA[1:]):
    t=FO.unit(b-a);s=FO.unit(np.cross(UP,t));m=(a+b)/2
    for q in(-.55,.55):FO.bloc(PI_,m+s*q+UP*.13,(t,UP,s),(np.linalg.norm(b-a)/2+.02,.05,.045),FER,NU,.01)
    FO.bloc(PI_,m+UP*.05,(t,UP,s),(.12,.05,.95),ROU,MAT,.02)
# au-dessus du vide, les rails passent sur un pont de bois : des planches, et de longues pattes qui descendent dans la braise
g=np.random.default_rng(4)
for i,(a,b) in enumerate(zip(RA[:-1],RA[1:])):
    m=(a+b)/2;t=FO.unit(b-a);s=FO.unit(np.cross(UP,t));L=np.linalg.norm(b-a)
    if champ([m-UP*.35])[0]>.0:continue
    # ici les planches ont brûlé : il faut sauter, et c'est par ce trou qu'on voit ses yeux
    for q in(() if -19.2<m[0]<-16.3 else (-.27,.27)):w=1.45+g.uniform(-.15,.12);FO.bloc(PIS,m+t*q*L-UP*.05+s*g.uniform(-.06,.06),(FO.unit(t+s*g.normal()*.03),UP,s),(L*.235,.07,w),[ROU,'#6b4636','#4c3430'][int(g.integers(3))],MAT,.02)
    for q in(-1,1):FO.bloc(PI_,m+s*q*.95-UP*.28,(t,UP,s),(L/2+.03,.16,.11),'#4c3430',MAT,.02)
    if i%5==2:
        for q in(-1,1):poutre(PI_,m+s*q*.95-UP*.3,(*(m+s*q*3.1)[[0]],LAVE-.5,(m+s*q*3.1)[2]),.30,ROU,MAT,None,3.5)
        for h in(3.,7.,11.5):
            k_=h/(m[1]-LAVE);A0,B0=m+s*(.95+2.15*k_)-UP*h,m-s*(.95+2.15*k_)-UP*h;poutre(PI_,A0,B0,.18,ORA if h==3. else ROU,MAT);poutre(PI_,A0,m-s*(.95+2.15*(k_-.16))-UP*(h-2.7),.14,ROU,MAT)
        poutre(PI_,m+s*1.35-UP*.1,m+s*1.42+UP*1.1,.1,ROU,MAT);poutre(PI_,m-s*1.35-UP*.1,m-s*1.42+UP*1.1,.1,ROU,MAT)
def wagon(c,a,pen=0.):
    c=V(*c);t=V(math.cos(a),0,math.sin(a));s=V(-t[2],0,t[0]);u=UP*math.cos(pen)+s*math.sin(pen);s=np.cross(t,u);b=c+u*.75
    FO.bloc(PIS,b-u*.28,(t,u,s),(.95,.07,.5),FER,NU,.03)
    for q in(-1,1):FO.bloc(PIS,b+s*q*.66+u*.18,(t,FO.unit(u+s*q*.28),np.cross(t,FO.unit(u+s*q*.28))),(1.1,.48,.05),[BL,BL2][q>0],PEINT,.03);FO.bloc(PIS,b+t*q*1.08+u*.18,(s,u,t),(.68,.46,.05),ORA,PEINT,.03)
    for q in(-1,1):
        for w in(-1,1):FO.tour(PI_,FO.rep(c+u*.3+t*q*.62+s*w*.55,t,u),0,0,[(.27,-.05),(.27,.05),(.1,.08),(0,.08)],FER,NU,10)
    prisme(PI_,b-u*.15,u,.55,.5,BR,LUEUR,5,.3,9.,.2);[prisme(PI_,b+t*q*.62+s*w-u*.1,FO.unit(u+t*q*.3),.3,.6,NOIR,MAT,5,q,9.,.08) for q,w in((-1,.2),(1,-.2),(.2,.3))]
k=int(len(RA)*.64);wagon(RA[k]+UP*.14,math.atan2(*(RA[k+1]-RA[k])[[2,0]]));wagon((-35.2,-21.,8.6),1.2,1.25)
# la porte ronde, à l'ouest, fermée : la suite des Forges est derrière
pw=V(-44.6,-18.5,8.4);Rw=FO.rep(pw,Z1*-1,UP);FO.tour(OUS,Rw,0,0,[(2.75,-.3),(2.75,.12),(2.5,.22),(1.5,.22),(1.4,.14),(0,.14)],PO2,PIERRE,24,net=True);FO.anneau(OU,Rw,0,0,1.95,2.2,.30,OR,NU,24);FO.anneau(OU,Rw,0,0,.55,.72,.22,'#8e2b26',PEINT,16);FO.disque(OU,Rw,0,0,.34,OR,NU,12,.2)
for j in range(8):t=j*PI/4+.39;FO.bloc(OU,pw+(Rw[1]*math.cos(t)+UP*math.sin(t))*1.25+X1*.2,(Rw[1]*math.cos(t)+UP*math.sin(t),Rw[1]*-math.sin(t)+UP*math.cos(t),X1),(.42,.07,.05),OR,NU,.02)
for j in range(14):t=(j+.5)*2*PI/14;d=Rw[1]*math.cos(t)+UP*math.sin(t);FO.bloc(OUS,pw+d*3.3+X1*.35,(d,Rw[1]*-math.sin(t)+UP*math.cos(t),X1),(.55,.72,.6),[PO,PO2][j%2],PIERRE,.1)
# ------------------------------------------------------------------ le petit : éclats, os, outils, fumerolles
ME=tas('menu',False,46.);g=np.random.default_rng(31)
def eclats(c,r,n,h=.5,cols=(NOIR,ENCRE,GRIS)):
    c=V(*c)
    for i in range(n):
        a=g.uniform(0,2*PI);q=r*math.sqrt(g.random());p=c+V(q*math.cos(a),0,q*math.sin(a));y=next((t for t in np.arange(1.2,-1.6,-.1) if champ([(p[0],c[1]+t,p[2])])[0]>0),None)
        if y is None or y>1.1:continue
        p=V(p[0],c[1]+y-.10,p[2]);s=g.uniform(.12,1.)**1.6*h;prisme(ME,p,FO.unit(V(g.normal()*.35,1,g.normal()*.35)),s*g.uniform(.35,.6),s*g.uniform(.7,1.7),FO.ton(cols[int(g.integers(len(cols)))],g.uniform(.9,1.2)),MAT,int(g.integers(4,7)),g.uniform(0,6),9.,s*.10)
def os_(c,a,l,r=.07):
    c=V(*c);d=V(math.cos(a),0,math.sin(a));FO.tube(ME,[c-d*l/2,c-d*l*.3,c,c+d*l*.3,c+d*l/2],[r*1.6,r*.9,r*.8,r*.9,r*1.6],'#b9a88f',MAT,6)
ch1=trace_([(8,-.3,33),(14,-1.5,32.5),(24,-4.5,27),(33,-8,18),(38,-11.5,6),(37,-14,-5),(35,-15,-12)],3.);t1=np.gradient(ch1,axis=0)
for p,t in zip(ch1,t1):
    s=FO.unit(np.cross(t,UP))
    for q in(-1,1):eclats(p+s*q*g.uniform(2.1,2.9),.9,int(g.integers(4,10)),g.uniform(.35,.8))
for c,r,n in(((0,0,32),5.8,16),((-4.4,0,35.),1.4,12),((4.4,0,35.),1.4,14),((34,-15,-14),8.,70),((0,-18,-10),11.5,90),((-33,-21,4),6.6,60),((-22,-19.3,-1),2.,14),((0,HE,46),2.5,30)):eclats(c,r,n,.55)
for c,a,l in(((2.1,-17.88,-4.6),.7,.6),((-3.9,-17.88,-7.1),2.,.5),((-2.9,-17.88,-6.9),1.1,.42),((33.6,-14.9,-16.9),.3,.55),((-33.,-20.9,6.1),1.9,.9),((-31.6,-20.9,6.7),.4,.7),((-34.1,-20.9,6.4),2.7,.8)):os_(c,a,l)
# des gradins de basalte près du chemin, à portée de main
g=np.random.default_rng(77)
for x,z,y,n,R,a,b in((-6.9,34.5,-1.5,9,1.9,2.,6.),(6.7,37.5,-1.5,9,2.0,3.,8.),(-5.2,37.6,-.5,7,1.4,2.,6.),(28.2,31.,-5.5,9,2.2,1.5,5.),(38.,24.5,-8.5,9,2.4,2.,6.),(43.5,10.5,-12,9,2.6,2.,7.),(42.5,-3.,-15,9,2.4,2.,7.),(41.5,-19.5,-15.4,11,2.7,1.5,6.),(-7.6,-21.,-18.6,8,1.8,.7,3.),(9.,-19.4,-18.6,7,1.6,.6,2.6),(-38.6,9.,-21.5,9,2.,1.5,5.),(-36.5,-2.,-21.5,8,1.9,1.,4.)):orgue(OP,x,z,n,R,a,b,y)
