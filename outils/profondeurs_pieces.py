"""Fabrique les pièces des Profondeurs : les arbres de verre, les branches où l'on marche, le sceau, les vitres, les bouches, les colonnes du four, les jeunes pousses.
Usage : python3 outils/profondeurs_pieces.py   puis   godot --headless -s outils/portes_range.gd -- profondeurs_pieces profondeurs_pieces
Matière du verre : shaders/verre_souffle.gdshader. Les arbres et les branches sont déjà à leur place dans la scène."""
import sys,os,json,math,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from formes import M as Tas,pt,plaque,pave,bloc,tour,disque,anneau,tube,plat,pend,unit,eclat,hexa,PEINT,NU,MAT,LUEUR,PIERRE,VITRE
from profondeurs_plan import *
MA={};X,Y,Z=np.eye(3);T=math.tau;H=lambda p=(0,0,0):(np.array(p,float),X,-Z,Y)
SOMBRE,VERT,CLAIR,PALE=[np.array(hexa(c)) for c in('#0f3a34','#1f6a55','#4fa886','#a9e2c4')]
def garder(n,m,peindre=None):
    v,nr,c,u,w,f=m.fini()
    if peindre is not None:c=peindre(v,nr,c).astype('f4')
    MA[n]=dict(v=v,n=nr,c=c,u=u,w=w,f=f)
def lis(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def ond(P,e,g=0.):return .5+.5*np.sin(P[:,0]/e+g+1.3*np.sin(P[:,2]/e*.7+g))*np.sin(P[:,1]/e*.8+g*2+np.sin(P[:,0]/e*.6))
def verre(bas=0.,haut=14.,braise=1.8):
    """vert bouteille au pied, plus clair en montant ; des veines franches ; de la braise tout en bas"""
    def f(v,n,c):
        t=lis(bas,haut,v[:,1])[:,None];k=(ond(v,1.7)>.56)[:,None]*1.;q=(ond(v,.8,2.)>.74)[:,None]*1.;o=SOMBRE*(1-t)+VERT*t;o=o*(1-.42*k)+(VERT*(1-t)+CLAIR*t)*.42*k;o=o*(1-.35*q)+CLAIR*.35*q
        s=c[:,3:4]*5;o=np.where(s>4.5,PALE*.9,np.where(s>3.5,CLAIR,o));a=np.clip(1-(v[:,1]-bas)/braise,0,1)*.80 if braise>0 else np.zeros(len(v));return np.c_[o,a]
    return f
def tordre(P,e,q=1.7,g=0.):P=np.array(P,float);return P+np.stack([np.sin(P[:,1]/q+g)*e,P[:,1]*0,np.cos(P[:,1]/q*1.2+g*2)*e],1)
def goutte(m,p,e,s=5.,nb=8):tour(m,H(p-Y*e*1.5),0,0,[(0,0),(e*.62,e*.14),(e,e*.62),(e*.72,e*1.12),(e*.24,e*1.55),(e*.07,e*2.1),(0,e*2.3)],'#ffffff',s,nb)
def arbre(m,x,z,r,h,g,voute=False,dehors=True):
    b=np.array([x,.0,z]);ph=g.uniform(0,6.28);n=max(8,int(h/.75));t=np.linspace(0,1,n);P=np.stack([np.full(n,x),t*h-.4,np.full(n,z)],1);P=tordre(P,.10+.05*r,1.9,ph)
    k=1.+.17*np.sin(t*h*1.55+ph)*np.minimum(1,t*6);q=r*(1-.55*t**.8)*k+r*.95*np.exp(-(t*h)/(.55+.35*r));q=q+(r*.9*np.clip((t-.86)/.14,0,1)**2 if voute else 0)
    tube(m,P,q,'#1f6a55',0.,12 if r>1 else 9)
    for i in range(1,n-1):                                       # les bourrelets : là où elle a repris son souffle
        if k[i]>k[i-1] and k[i]>=k[i+1] and t[i]*h>1.4:tour(m,(P[i]-Y*.10,X,-Z,Y),0,0,[(q[i]*.9,-.10),(q[i]*1.13,-.03),(q[i]*1.15,.06),(q[i]*.9,.17)],'#4fa886',4.,12)
    nr=5 if r>.7 else 3
    for i in range(nr):                                         # les racines
        a=ph+i*T/nr+g.normal()*.22;l=r*g.uniform(2.0,3.1)+.7;d=np.array([math.cos(a),0,math.sin(a)]);u=np.array([-d[2],0,d[0]]);w=g.normal()*.5
        tube(m,[b+Y*(1.0+r*.35)+d*r*.55,b+Y*.62+d*(r*1.35)+u*w*.3,b+Y*.22+d*(r*1.35+l*.45)+u*w*.8,b-Y*.12+d*(r*1.35+l)+u*w*1.2],[r*.42,r*.36,r*.24,.05],'#1f6a55',0.,7)
    if not dehors:return
    top=P[-1];nb=6 if r>.7 else 4                                # la ramure : elle retombe, avec des gouttes au bout
    for i in range(nb):
        a=ph+i*T/nb+g.normal()*.3;d=np.array([math.cos(a),0,math.sin(a)]);y0=h*g.uniform(.72,.97);p=np.array([np.interp(y0,P[:,1],P[:,0]),y0,np.interp(y0,P[:,1],P[:,2])]);l=(1.6+2.1*r)*g.uniform(.8,1.25);up=l*g.uniform(.25,.55);C=[p,p+d*l*.35+Y*up*.8,p+d*l*.75+Y*up*.9,p+d*l*1.05+Y*up*.25,p+d*l*1.15-Y*l*.22]
        tube(m,C,[.20*r+.06,.15*r+.05,.10*r+.04,.07,.03],'#4fa886',4.,6);goutte(m,C[-1]-Y*.05,.17+.08*r*g.random(),5.)
        for j in(1,2,3):
            c=C[j];s=g.uniform(.10,.20)+.05*r;y=g.uniform(.4,1.3);tube(m,[c,c-Y*y],.015,'#4fa886',4.,3,False);goutte(m,c-Y*(y+s*.8),s,5.,7)
            if g.random()<.7:                                    # une feuille : une galette de verre, encore un peu tordue
                f=c+np.array([g.normal()*.3,.12,g.normal()*.3]);e=.32+.22*r*g.random();nn=unit(Y+g.normal(size=3)*.45);uu=unit(np.cross(nn,X+.1));tour(m,(f,uu,np.cross(nn,uu),nn),0,0,[(e,0),(e*.86,.05),(0,.03)],'#4fa886',5.,8)
def ruban(m,P,w,g,ep=.62):
    """une branche où l'on marche : plate dessus, ronde dessous"""
    P=np.array(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for i in range(1,len(Q)-2):
        n=max(2,int(np.linalg.norm(Q[i+1]-Q[i])/.85))
        for t in np.arange(n)/n:o.append(.5*(2*Q[i]+(Q[i+1]-Q[i-1])*t+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*t**2+(3*Q[i]-Q[i-1]-3*Q[i+1]+Q[i+2])*t**3))
    P=np.array(o+[P[-1]]);d=np.gradient(P,axis=0);d[:,1]=0;d/=np.linalg.norm(d,axis=1,keepdims=True);u=np.stack([-d[:,2],d[:,0]*0,d[:,0]],1);L=len(P)
    prof=[(-1.,0.),(-.55,.05),(0,.06),(.55,.05),(1.,0.),(1.06,-.20),(.72,-.62),(0,-.86),(-.72,-.62),(-1.06,-.20)];V=[];F=[];k=len(prof)
    for i in range(L):
        ww=w*(1+.12*math.sin(i*.9+P[0][0])+.07*g.normal());hh=ep*(1+.15*math.sin(i*1.3));V+=[P[i]+u[i]*a*ww+Y*b*(hh if b<0 else 1.) for a,b in prof]
    V=np.array(V)
    def quad(a,b,c,e,s):n=np.cross(V[b]-V[a],V[e]-V[a]);m_=(V[a]+V[b]+V[c]+V[e])/4;ce=P[min(L-1,a//k)]-Y*.3;n=n if n.dot(m_-ce)>0 else -n;m.add(V[[a,b,c,e]],n,'#1f6a55',s,[(0,1,2),(0,2,3)])
    for i in range(L-1):
        for j in range(k):quad(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j,4. if j in(1,2) else 0.)
    for i,s in((0,-1),(L-1,1)):m.add(V[i*k:(i+1)*k],d[i]*s,'#1f6a55',0.,[(0,j,j+1) for j in range(1,k-1)])
    for i in range(2,L-2,3):                                     # dessous, des gouttes figées
        s=g.uniform(.07,.15);y=g.uniform(.2,.9);p=P[i]+u[i]*g.uniform(-.5,.5)*w-Y*(ep*.8);tube(m,[p+Y*.1,p-Y*y],[.05,.015],'#4fa886',4.,4,False);goutte(m,p-Y*(y+s*.7),s,5.,7)
def plateau(m,x,y,z,r0,r,g):
    n=22;pr=[(r0*.8,-2.0),(r0*1.15,-1.2),(r*.62,-.62),(r*.94,-.34),(r,-.12),(r*.95,.0),(r*.5,.03),(r0*.6,.05)];a=np.arange(n)*T/n;ph=g.uniform(0,6.28);k=1+.07*np.sin(a*3+ph)+.05*np.sin(a*5+ph*2);V=[];F=[]
    for j,(q,h) in enumerate(pr):s=k if j>=3 and j<=6 else 1;V.append(np.stack([x+np.cos(a)*q*s,np.full(n,y+h),z+np.sin(a)*q*s],1))
    for j in range(len(pr)-1):
        for i in range(n):
            q=(i+1)%n;c=[V[j][i],V[j][q],V[j+1][q],V[j+1][i]];nn=np.cross(c[1]-c[0],c[3]-c[0]);o=(c[0]+c[2])/2-np.array([x,y-.4,z]);nn=nn if nn.dot(o)>0 or j>=5 and nn[1]>0 else -nn;nn=nn if j<5 or nn[1]>0 else -nn;m.add(c,nn,'#1f6a55',4. if j>=5 else 0.,[(0,1,2),(0,2,3)])
    tour(m,(np.array([x,y+.02,z]),X,-Z,Y),0,0,[(r0*1.25,-.02),(r0*1.18,.14),(r0*.8,.30)],'#4fa886',4.,14)
    for i in range(7):w=g.uniform(0,T);p=np.array([x+math.cos(w)*r*.9,y-.3,z+math.sin(w)*r*.9]);s=g.uniform(.08,.17);l=g.uniform(.2,.9);tube(m,[p+Y*.1,p-Y*l],[.05,.015],'#4fa886',4.,4,False);goutte(m,p-Y*(l+s*.7),s,5.,7)
# ------------------------------------------------------------------ les arbres, par paquets : on ne dessine que ceux qu'on peut voir
g=np.random.default_rng(17)
def coin_(x,z):return 0 if (x,z)==ARBRES[0][:2] else 1 if x<0 and z>-3.5 else 2 if x<0 else 3 if z>-3.5 else 4
tas=[Tas() for _ in range(5)]
for i,(x,z,r,h) in enumerate(ARBRES):arbre(tas[coin_(x,z)],x,z,r,h,g,voute=i==0,dehors=i>0)
for m,l in zip(tas,(0,1,2,3,4)):garder(f'arbres_{l}',m,verre())
m=Tas()                                                         # la ramure de l'arbre-mère, avec le plateau caché
cx,cy,cz,cr=COURONNE;plateau(m,cx,cy,cz,1.15,cr,g)
for i in range(9):
    a=i*T/9+.3;d=np.array([math.cos(a),0,math.sin(a)]);p=np.array([0,g.uniform(13.4,16.4),-2.])+d*.9;l=g.uniform(4.2,7.);C=[p,p+d*l*.35+Y*1.3,p+d*l*.75+Y*1.2,p+d*l*1.02-Y*.1,p+d*l*1.1-Y*1.6];tube(m,C,[.42,.32,.22,.13,.04],'#4fa886',4.,7);goutte(m,C[-1],.30,5.)
    for j in(1,2,3):
        for _ in range(2):c=C[j]+g.normal(size=3)*(.35,.05,.35);s=g.uniform(.14,.30);y=g.uniform(.4,1.8);tube(m,[c,c-Y*y],.015,'#4fa886',4.,3,False);goutte(m,c-Y*(y+s*.8),s,5.,8)
garder('couronne',m,verre(8.,18.,-1.))
m=Tas()
for n,P in BRANCHES.items():
    if n in('b1','b2','b3','b7','b9'):ruban(m,P,.95,g)
for k,y,r in PLATEAUX:
    if k in(1,3,5):a=ARBRES[k];plateau(m,a[0],y,a[1],a[2]*.72,r,g)
garder('branches_o',m,verre(2.,14.,-1.));m=Tas()
for n,P in BRANCHES.items():
    if n not in('b1','b2','b3','b7','b9'):ruban(m,P,.95,g)
for k,y,r in PLATEAUX:
    if k in(0,2,4,6):a=ARBRES[k];plateau(m,a[0],y,a[1],a[2]*.72,r,g)
garder('branches_e',m,verre(2.,14.,-1.))
# ------------------------------------------------------------------ le sceau : trois couronnes de grands pétales de verre, et trois filets qui s'allument
def petales(m,R0,R1,n,ep,ph,s):
    for i in range(n):
        a0,a1=ph+i*T/n+.03,ph+(i+1)*T/n-.03;P=[(math.cos(a)*q,math.sin(a)*q) for a,q in((a0,R0),(a1,R0),(a1,R1),((a0+a1)/2,R1*1.04),(a0,R1))];z=ep*(1+.25*math.sin(i*2.3+ph))
        A_=[np.array([x,y,z]) for x,y in P];B_=[np.array([x,y,-ep]) for x,y in P];m.add(A_,Z,'#1f6a55',s,[(0,1,2),(0,2,3),(0,3,4)]);m.add(B_,-Z,'#1f6a55',s,[(0,1,2),(0,2,3),(0,3,4)])
        for j in range(5):q=(j+1)%5;c=[A_[j],A_[q],B_[q],B_[j]];nn=np.cross(c[1]-c[0],c[2]-c[0]);o=(c[0]+c[1])/2-np.array([math.cos((a0+a1)/2)*(R0+R1)/2,math.sin((a0+a1)/2)*(R0+R1)/2,0]);m.add(c,nn if nn.dot(o)>0 else -nn,'#4fa886',4.,[(0,1,2),(0,2,3)])
def tons(v,n,c):
    k=(ond(v,.9)>.55)[:,None]*1.;s=c[:,3:4]*5;o=np.where(s>3.5,CLAIR,VERT*(1-.4*k)+SOMBRE*.4*k);return np.c_[o,np.zeros(len(v))]
m=Tas()
for i,(R0,R1,n) in enumerate(((.0,1.25,5),(1.38,2.65,9),(2.78,4.3,13))):petales(m,R0+.02,R1,n,.20-.03*i,.4*i,0.)
garder('sceau',m,tons)
for i,q in enumerate((1.31,2.71,4.2)):m=Tas();anneau(m,(np.array([0,0,.0]),X,Y,Z),0,0,q-.075,q+.075,.52,'#ff9a3c',LUEUR,44);garder(f'sceau_{i}',m)
m=Tas();n=5
for i in range(n):
    for j in range(4):
        x0,x1=-2.6+i*1.04,-2.6+(i+1)*1.04;y0,y1=j*1.15,(j+1)*1.15;o=.16*math.sin(i*2.1+j*1.7);P=[np.array([x0+.03,y0+.03,o]),np.array([x1-.03,y0+.03,o*.4]),np.array([x1-.03,y1-.03,-o]),np.array([x0+.03,y1-.03,o*.2])]
        for s in(-1,1):Q=[p+Z*.10*s for p in P];m.add(Q,Z*s,'#1f6a55',4. if (i+j)%3==0 else 0.,[(0,1,2),(0,2,3)])
        for a,b in((0,1),(1,2),(2,3),(3,0)):c=[P[a]+Z*.1,P[b]+Z*.1,P[b]-Z*.1,P[a]-Z*.1];nn=np.cross(c[1]-c[0],c[2]-c[0]);oo=(P[a]+P[b])/2-sum(P)/4;m.add(c,nn if nn.dot(oo)>0 else -nn,'#4fa886',5.,[(0,1,2),(0,2,3)])
garder('vitre',m,tons)
# ------------------------------------------------------------------ une bouche : du verre fondu autour d'un trou, la braise dedans
m=Tas();gg=np.random.default_rng(5)
for i in range(9):a=i*T/9+gg.normal()*.1;d=np.array([math.cos(a),0,math.sin(a)]);e=gg.uniform(.34,.6);tour(m,(d*1.35-Y*.1,unit(np.cross(Y,d)),d,unit(Y*1.-d*.25)),0,0,[(e,0),(e*1.05,.25),(e*.7,.55+.2*gg.random()),(0,.7+.2*gg.random())],'#1f6a55',[0.,4.][i%2],8)
garder('bouche',m,lambda v,n,c:np.c_[np.where(c[:,3:4]*5>3.5,VERT,SOMBRE),np.clip(1.25-np.hypot(v[:,0],v[:,2])*.62,0,1)]);m=Tas();disque(m,H((0,.10,0)),0,0,1.15,'#ff8a2c',LUEUR,16);disque(m,H((0,.14,0)),0,0,.62,'#ffd27a',LUEUR,12);garder('bouche_feu',m)
# la braise au milieu d'une bulle : une petite boule qui se fend
m=Tas();na,nb=10,7
for j in range(nb):
    for i in range(na):
        P=[np.array([math.sin(b)*math.cos(a),math.cos(b),math.sin(b)*math.sin(a)]) for a,b in((i*T/na,j*math.pi/nb),((i+1)*T/na,j*math.pi/nb),((i+1)*T/na,(j+1)*math.pi/nb),(i*T/na,(j+1)*math.pi/nb))]
        for t3 in((0,1,2),(0,2,3)):
            d=sum(P[k] for k in t3);d=d/(np.linalg.norm(d)+1e-9);q=math.sin(d[0]*3.1+1.)+math.sin(d[1]*3.7+d[2]*2.)+math.sin(d[2]*3.3-d[0]*1.7);c,k,e=('#5a2016',MAT,1.08) if q>.75 else ('#c4431c',LUEUR,1.) if q>.05 else ('#ff8a2c',LUEUR,.94) if q>-1.1 else ('#ffc266',LUEUR,.90)
            m.add([P[x]*e for x in t3],d,c,k,[(0,1,2)])
garder('braise',m)
# ------------------------------------------------------------------ les colonnes du four : entières, puis la souche qui reste
def colonne(h,casse=False):
    m=Tas();n=int(h/.7);t=np.linspace(0,1,n);y=t*h;q=.95+.22*np.sin(y*1.5)+.9*np.exp(-y/.6)+(0 if casse else .9*np.exp(-(h-y)/.9));tube(m,tordre(np.stack([y*0,y-.2,y*0],1),.12),q,'#1f6a55',0.,11)
    for i in range(1,n-1):
        if q[i]>q[i-1] and q[i]>=q[i+1] and y[i]>1:tour(m,(Y*(y[i]-.3),X,-Z,Y),0,0,[(q[i]*.95,-.1),(q[i]*1.12,0),(q[i]*.95,.16)],'#4fa886',4.,12)
    if casse:[eclat(m,(math.cos(k*1.26)*.6,h-.5,math.sin(k*1.26)*.6),(math.cos(k*1.26)*.3,1,math.sin(k*1.26)*.3),gg.uniform(.6,1.4),.34,'#4fa886',gg,5.) for k in range(5)]
    return m
garder('colonne',colonne(11.6),verre(0.,9.,1.6));garder('souche',colonne(1.5,True),verre(0.,4.,1.4))
# ------------------------------------------------------------------ les jeunes pousses : ses premiers essais, et ceux de son petit
for i,(r,h) in enumerate(((.10,.9),(.14,1.5),(.09,.6))):m=Tas();arbre(m,0,0,r,h,np.random.default_rng(40+i));garder(f'pousse_{i}',m,verre(0.,h,.35))
m=Tas();g=np.random.default_rng(77);n=11                         # le nid : des tiges de verre tressées
for i in range(46):
    a=g.uniform(0,T);l=g.uniform(.7,1.5);q=g.uniform(1.75,2.3);y=g.uniform(.05,.75);C=[np.array([math.cos(a+s*l/q*.5)*q*(1+.05*s),y+.10*s*g.normal(),math.sin(a+s*l/q*.5)*q*(1+.05*s)]) for s in(-1,-.3,.4,1.)];tube(m,C,[.05,.10,.09,.04],'#4fa886' if i%3 else '#1f6a55',4. if i%3 else 0.,5)
garder('nid',m,verre(0.,1.6,.5))
b=bytearray();d={}
for n,m in MA.items():
    e={'n':len(m['v']),'nf':len(m['f'])}
    for q,k,t in(('v','v','f4'),('nr','n','f4'),('c','c','f4'),('u','u','f4'),('w','w','f4'),('f','f','i4')):e[q]=len(b);b+=np.ascontiguousarray(m[k],t).tobytes()
    d[n]=e
json.dump(d,open('/tmp/profondeurs_pieces.json','w'));open('/tmp/profondeurs_pieces.bin','wb').write(b);print('pièces :',{n:len(m['f']) for n,m in MA.items()})
