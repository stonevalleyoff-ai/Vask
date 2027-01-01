# Les formes des Forges : basalte en orgues, pierre oumée noircie, récup de la Main Noire. Se lance par exec() après forges_base.py, une fois la roche sculptée.
# Chaque forme va dans un tas (tas('nom', choc, proche)) ; la lumière vient après, dans forges_cuire.py.
import itertools
NOIR,ENCRE,GRIS='#37313d','#29252f','#4e4650';PO,PO2,POC='#6a5a5c','#4f444c','#87726a';BL,BL2,CR,ORA,ROU,FER='#2c3b55','#3d4f6c','#cdbd9c','#bd5f2c','#5a3428','#6c6a70'
BR=V(1.,.36,.07)
TAS={}
H_=lambda x,z,y0=30.,y1=-40.:next((y for y in np.arange(y0,y1,-.25) if champ([(x,y,z)])[0]>0),y1)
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
FO.bloc=bloc2
def RY(o):return FO.rep(o,Z1,X1)
class T_(FO.M):
    def __init__(s,choc=False,proche=0.):super().__init__();s.choc=choc;s.proche=proche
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
def orgue(m,x,z,n,R,h0,h1,y=None,sens=1,pen=.05):
    """un bouquet de prismes serrés, plus hauts au milieu"""
    inc=FO.unit(V(g.normal()*pen,1,g.normal()*pen))*sens;rr=R/math.sqrt(n)*1.02;L=[(i,j) for i in range(-6,7) for j in range(-6,7)];L=sorted((math.hypot((i+j*.5)*1.732,j*1.5)+g.uniform(0,.5),i,j) for i,j in L)[:n];ph=g.uniform(0,6)
    for q,i,j in L:
        u,v=(i+j*.5)*1.732*rr,j*1.5*rr;c,s=math.cos(ph),math.sin(ph);px,pz=x+u*c-v*s,z+u*s+v*c;h=h0+(h1-h0)*max(0.,1-q/(1.9*math.sqrt(n)))+g.uniform(-.14,.14)*(h1-h0);col=FO.ton([NOIR,GRIS,ENCRE,'#403544'][int(g.integers(4))],g.uniform(.92,1.12));prisme(m,(px,LAVE-1.5 if y is None else y,pz),inc,rr*1.0,h,col,MAT,6,ph+PI/6+PI/2,4.5)
def four(c,n,r,i,cotes=(-1,1)):
    """la bouche d'un grand four : un arc de grosses pierres, des griffes de métal, et la braise derrière"""
    n=FO.unit(n);s=np.cross(UP,n);o=c+n*1.2;nb=18
    for j in range(nb):
        a=(j+.5)*2*PI/nb;d=s*math.cos(a)+UP*math.sin(a);t=-s*math.sin(a)+UP*math.cos(a);w=(r+1.4)*math.tan(PI/nb)*.97;e=.35*(j%2);FO.bloc(OU,o+d*(r+1.3+e*.3),(d,t,n),(1.55+e*.3,w,1.3+e*.5),FO.ton([PO,PO2][j%2],1.),PIERRE,.14);FO.bloc(OU,o+d*(r-.22)+n*.2,(d,t,n),(.13,w*.9,1.1),OR,NU,.03)
        if j%3==1:FO.bloc(OU,o+d*(r+1.4)+n*(1.35+e*.5),(d,t,n),(.5,.5,.12),OR,NU,.04)
    for j in range(7):
        x=(j-3)*r*.27;h=math.sqrt(max(.1,r*r-x*x))
        for sg,l in((1,.62+.1*(j%2)),(-1,.50-.12*(j%2))):prisme(OU,o+s*x+UP*h*sg*1.02+n*.1,-UP*sg,.34,h*l,FER,NU,6,0,3.,.1,bas=1.5)
    # le socle et ses deux bornes
    for sg in cotes:prisme(OU,o+s*sg*(r+4.)-UP*(r+5)+n*.5,UP,1.5,r*1.5+5,PO2,PIERRE,8,.39,3.5,.2);FO.tour(OU,RY(o+s*sg*(r+4.)+UP*(r*.5)+n*.5),0,0,[(1.7,0),(1.9,.3),(1.9,.7),(1.2,1.1),(1.2,1.5),(.5,2.2),(0,2.3)],OR if i%2 else PO,PIERRE if i%2==0 else NU,10)
def sol_rond(m,c,r,col,nb=14,rangs=4):
    for i in range(rangs):
        r0,r1=r*i/rangs,r*(i+1)/rangs;k=max(4,int(nb*(i+1)/rangs)*2)
        for j in range(k):
            a0,a1=(j+.5*(i%2))*2*PI/k,(j+1+.5*(i%2))*2*PI/k;e=.05;h=.05+.05*g.random();P=[c+V(math.cos(a)*q,h,math.sin(a)*q) for q,a in((r0+e,a0+e/(r0+1)),(r1-e,a0+e/r1),(r1-e,a1-e/r1),(r0+e,a1-e/(r0+1)))];face(m,P,UP,FO.ton(col,g.uniform(.82,1.12)),PIERRE,(r/rangs/2,r1*PI/k))
            for q in range(4):A_,B_=P[q],P[(q+1)%4];face(m,[A_-UP*.25,B_-UP*.25,B_,A_],np.cross(UP,B_-A_)*-1,FO.ton(col,.7),PIERRE)
def paroi_(a,y,r0=24.,r1=66.):
    d=V(math.cos(a),0,math.sin(a));return next((r for r in np.arange(r0,r1,.4) if champ([(d[0]*r,y,-4+d[2]*r)])[0]>.3),None),d
def niche_(a,y,w,h):
    r_,d=paroi_(a,y)
    if r_ is None or any(np.hypot(*(d*r_+V(0,0,-4)-c)[[0,2]])<r+4.5 and abs(y-c[1])<r+5 for c,n,r in FOURS) or abs(d[2]*r_-4-CH[2])<9 and d[0]<-.3 and y<2 or math.hypot(d[0]*r_+40.6,d[2]*r_-4-15)<6 and -26<y<-15:return
    n=-d;s=np.cross(UP,n);o=V(0,y,-4)+d*(r_-.2)
    for sg in(-1,1):FO.bloc(OU,o+s*sg*(w+.45)+n*.3,(s,UP,n),(.45,h+.3,1.3),PO,PIERRE,.12)
    for j in range(5):t=PI*(j+.5)/5;q=s*math.cos(t)+UP*math.sin(t);FO.bloc(OU,o+UP*h+q*(w+.45)+n*.35,(q,-s*math.sin(t)+UP*math.cos(t),n),(.45,(w+.45)*.33,1.4),[PO2,PO][j%2],PIERRE,.1)
    FO.bloc(OU,o-UP*(h+.5)+n*.6,(s,UP,n),(w+1.2,.35,1.7),PO2,PIERRE,.12);FO.bloc(OU,o+UP*(h+w+1.)+n*1.2,(s,UP,n),(w*.5,.16,.3),OR,NU,.04)
    nb=8;P=[o+n*.1]+[o+n*.1+s*math.cos(t)*w+UP*(h+math.sin(t)*w) for t in np.linspace(0,PI,nb)]+[o+n*.1-s*w-UP*h,o+n*.1+s*w-UP*h];OU.add(P,n,BR,LUEUR,[(0,i+1,i+2) for i in range(nb+1)]+[(0,nb+2,1)])
    for q in(-.33,.33):FO.bloc(OU,o+s*w*q*1.6+UP*.1+n*.35,(s,UP,n),(.13,h+w*.8,.13),FER,NU,.03)
def treillis(m,a,b,w0,w1,n,ep,col,col2):
    """un pied de tour : quatre montants et des croix"""
    a,b=V(*a),V(*b);t=FO.unit(b-a);s=FO.unit(np.cross(t,Z1 if abs(t[2])<.7 else X1));u=np.cross(s,t);C=[(1,1),(-1,1),(-1,-1),(1,-1)];P=[[a+(b-a)*i/n+(s*c0+u*c1)*(w0+(w1-w0)*i/n) for c0,c1 in C] for i in range(n+1)]
    for j in range(4):poutre(m,P[0][j],P[n][j],ep,col,PEINT,None,4.)
    for i in range(n):
        for j in range(4):poutre(m,P[i][j],P[i+1][(j+1)%4],ep*.55,col2,PEINT,None,9.);poutre(m,P[i+1][j],P[i+1][(j+1)%4],ep*.6,col2,PEINT,None,9.)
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
def caisse(m,c,d,a,col):ax=(V(math.cos(a),0,math.sin(a)),UP,V(-math.sin(a),0,math.cos(a)));c=V(*c);FO.bloc(m,c+UP*d[1],ax,d,col,PEINT,.06);[FO.bloc(m,c+UP*d[1]+ax[0]*q*d[0]*.62,ax,(.07,d[1]+.03,d[2]+.03),FER,NU,.02) for q in(-1,1)]
def bidon(m,c,col,couche=None):
    c=V(*c)
    if couche is None:R=RY(c)
    else:d=V(math.cos(couche),0,math.sin(couche));R=FO.rep(c+UP*.33-d*.45,UP,np.cross(d,UP))
    FO.tour(m,R,0,0,[(0,0),(.33,0),(.35,.04),(.33,.08),(.33,.30),(.35,.33),(.33,.36),(.33,.60),(.35,.63),(.33,.66),(.33,.86),(.35,.90),(.31,.90),(0,.88)],col,PEINT,12)
def casque(m,c,a,col):c=V(*c);d=V(math.cos(a),.35,math.sin(a));d=FO.unit(d);x=FO.unit(np.cross(d,UP));FO.tour(m,FO.rep(c,x,np.cross(d,x)),0,0,[(.19,-.02),(.21,.03),(.19,.16),(.12,.25),(0,.28)],col,PEINT,10);FO.tour(m,FO.rep(c,x,np.cross(d,x)),0,0,[(.27,0),(.27,.03),(.19,.05)],col,PEINT,10)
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
def creuset(p,plein=True):
    p=V(*p);FO.tour(OU,RY(p),0,0,[(0,0),(1.,.1),(1.7,.8),(1.95,1.8),(2.,2.6),(2.25,2.7),(2.25,3.),(1.8,3.),(1.7,2.5)],FER,NU,12);FO.anneau(OU,RY(p+UP*1.7),0,0,1.9,2.12,.25,OR,NU,14);FO.disque(OU,RY(p+UP*2.55),0,0,1.75,BR if plein else ENCRE,LUEUR if plein else MAT,12)
    for q in(-1,1):poutre(OU,p+X1*q*2.1+UP*2.4,p+UP*5.2+X1*q*.25,.2,FER,NU)
    bl(OU,p+UP*5.3,(.5,.25,.3),FER,NU)
def griffure(c,a,L,w=.30,e=.55):
    c=V(*c);d=V(math.cos(a),0,math.sin(a));s=V(-d[2],0,d[0]);R=(c,d,s,UP)
    for q in range(4):
        l=L*(1-.12*abs(q-1.4));o=(q-1.5)*e;b=[(t*l,o+.25*math.sin(t*2.2)+.06*math.sin(t*9+q)) for t in np.linspace(0,1,7)];k=[math.sin(PI*min(1,.12+t*.95))**.7 for t in np.linspace(0,1,7)]
        for m_,wd,col,ma,z in((PI_,w*1.0,'#1d1519',MAT,.125),(PI_,w*.45,BR,LUEUR,.14)):FO.plat(m_,R,[(x,y-wd*.5*k_) for (x,y),k_ in zip(b,k)]+[(x,y+wd*.5*k_) for (x,y),k_ in zip(b[::-1],k[::-1])],col,ma,z)
def wagon(c,a,pen=0.):
    c=V(*c);t=V(math.cos(a),0,math.sin(a));s=V(-t[2],0,t[0]);u=UP*math.cos(pen)+s*math.sin(pen);s=np.cross(t,u);b=c+u*.75
    FO.bloc(PIS,b-u*.28,(t,u,s),(.95,.07,.5),FER,NU,.03)
    for q in(-1,1):FO.bloc(PIS,b+s*q*.66+u*.18,(t,FO.unit(u+s*q*.28),np.cross(t,FO.unit(u+s*q*.28))),(1.1,.48,.05),[BL,BL2][q>0],PEINT,.03);FO.bloc(PIS,b+t*q*1.08+u*.18,(s,u,t),(.68,.46,.05),ORA,PEINT,.03)
    for q in(-1,1):
        for w in(-1,1):FO.tour(PI_,FO.rep(c+u*.3+t*q*.62+s*w*.55,t,u),0,0,[(.27,-.05),(.27,.05),(.1,.08),(0,.08)],FER,NU,10)
    prisme(PI_,b-u*.15,u,.55,.5,BR,LUEUR,5,.3,9.,.2);[prisme(PI_,b+t*q*.62+s*w-u*.1,FO.unit(u+t*q*.3),.3,.6,NOIR,MAT,5,q,9.,.08) for q,w in((-1,.2),(1,-.2),(.2,.3))]
def eclats(c,r,n,h=.5,cols=(NOIR,ENCRE,GRIS)):
    c=V(*c)
    for i in range(n):
        a=g.uniform(0,2*PI);q=r*math.sqrt(g.random());p=c+V(q*math.cos(a),0,q*math.sin(a));y=next((t for t in np.arange(1.2,-1.6,-.1) if champ([(p[0],c[1]+t,p[2])])[0]>0),None)
        if y is None or y>1.1:continue
        p=V(p[0],c[1]+y-.10,p[2]);s=g.uniform(.12,1.)**1.6*h;prisme(ME,p,FO.unit(V(g.normal()*.35,1,g.normal()*.35)),s*g.uniform(.35,.6),s*g.uniform(.7,1.7),FO.ton(cols[int(g.integers(len(cols)))],g.uniform(.9,1.2)),MAT,int(g.integers(4,7)),g.uniform(0,6),9.,s*.10)
def os_(c,a,l,r=.07):
    c=V(*c);d=V(math.cos(a),0,math.sin(a));FO.tube(ME,[c-d*l/2,c-d*l*.3,c,c+d*l*.3,c+d*l/2],[r*1.6,r*.9,r*.8,r*.9,r*1.6],'#b9a88f',MAT,6)
LAMPES=[]
def lanterne(c,r=8.,sol=None):
    """une lanterne de pirate, sur un piquet tordu ; elle éclaire jusqu'à r mètres"""
    c=V(*c);m=tas('pirate');y=sol if sol is not None else next(t for t in np.arange(c[1],c[1]-6,-.05) if champ([(c[0],t,c[2])])[0]>0 or t<c[1]-5.9);poutre(m,(c[0]+.22,y-.1,c[2]),(c[0]+.22,c[1]+.45,c[2]),.09,ROU);poutre(m,(c[0]+.26,c[1]+.42,c[2]),(c[0]-.08,c[1]+.42,c[2]),.07,ROU)
    R=RY(c-UP*.2);FO.tour(m,R,0,0,[(.17,0),(.17,.06),(.11,.08)],BL,PEINT,8);FO.tour(m,R,0,0,[(.11,.07),(.13,.2),(.11,.33)],BR,LUEUR,8);FO.tour(m,R,0,0,[(.19,.33),(.14,.42),(.04,.5),(0,.5)],ORA,PEINT,8);LAMPES.append((c,V(1.,.70,.36),r))
def cadre_rond(pw,n,r=3.3):
    """l'entourage d'une porte ronde : quatorze grosses pierres"""
    s=np.cross(UP,n)
    for j in range(14):t=(j+.5)*2*PI/14;d=s*math.cos(t)+UP*math.sin(t);FO.bloc(tas('oume_sol',True),pw+d*r+n*.35,(d,s*-math.sin(t)+UP*math.cos(t),n),(.55,r*.218,.6),[PO,PO2][j%2],PIERRE,.1)
def disque_rond(m,o,n):
    """le battant d'une porte ronde, à part : il roule"""
    Rw=FO.rep(o,np.cross(UP,n),UP);s=Rw[1];FO.tour(m,Rw,0,0,[(2.75,-.3),(2.75,.12),(2.5,.22),(1.5,.22),(1.4,.14),(0,.14)],PO2,PIERRE,24,net=True);FO.tour(m,(o-n*.3,s,-UP,-n),0,0,[(2.75,0),(0,0)],PO2,PIERRE,24);FO.anneau(m,Rw,0,0,1.95,2.2,.30,OR,NU,24);FO.disque(m,Rw,0,0,.34,OR,NU,12,.2)
    for j in range(8):t=j*PI/4+.39;FO.bloc(m,o+(s*math.cos(t)+UP*math.sin(t))*1.25+n*.2,(s*math.cos(t)+UP*math.sin(t),s*-math.sin(t)+UP*math.cos(t),n),(.42,.07,.05),OR,NU,.02)
def cloche_():
    """la cloche de quart : l'origine est à l'attache"""
    CLOC=T_();R=RY(V(0,-1.75,0));FO.tour(CLOC,R,0,0,[(.95,0),(.98,.10),(.80,.34),(.66,.85),(.56,1.25),(.34,1.5),(0,1.56)],'#a8743a',NU,16);FO.tour(CLOC,R,0,0,[(.86,0),(.72,.3),(.58,.85),(0,1.4)],ENCRE,MAT,12);FO.anneau(CLOC,R,0,0,.60,.70,.09,OR,NU,16,.80);FO.tube(CLOC,[(0,0,0),(0,-.3,0)],.09,FER,NU,6);FO.tour(CLOC,RY(V(0,-1.95,0)),0,0,[(0,0),(.17,.1),(.17,.24),(0,.36)],FER,NU,8);FO.tube(CLOC,[(0,-1.6,0),(0,-.4,0)],.04,FER,NU,5);return CLOC
