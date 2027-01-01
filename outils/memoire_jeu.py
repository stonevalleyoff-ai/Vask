# suite de memoire.py : la lumière, les bocaux, ce qui n'existe qu'à une heure, la Doyenne, puis tout ce qui se joue, et la scène.
haut=unary_union([NA,Point(0,0).buffer(10.5),CW,CE,ST,CR,R_,RE_,PB,SA,CD,SD,box(-23.6,-2.4,-18,2.4),box(-4,-34.5,2,-30)]);S.ombres(haut.buffer(.02),0.,[(unary_union([ST,CR,R_,RE_,PB,SA,CD,SD]),HB),(box(-4,-34.5,2,-30.),HF)])
u_,v_=C2.X-O_[0],C2.Z-O_[2];C2.H=np.where(np.hypot(u_,v_)<15.,O_[1]+HA,O_[1]+60.);C2.sol=np.full_like(C2.H,O_[1]+HA);gm=np.random.default_rng(5)
# ------------------------------------------------------------------ deux recoins : derrière le plâtre, et au fond de la fosse
S.piece(box(-23.6,-2.4,-18.,2.4),0.,3.4,g,portes=((box(-18.1,-1.2,-17.9,1.2),0.,2.9),),**opts)
S.piece(box(-4,-34.5,2,-30.),HF,3.,g,portes=((box(-1.9,-30.1,.1,-29.9),0.,2.5),),**opts)
# ------------------------------------------------------------------ la rotonde : le sol, la coupole, la lentille
m=T('rotonde')
for r0,r1,c,k in((9.7,9.95,OR,NU),(7.1,7.25,OR,NU),(4.62,5.05,C2_,PIERRE)):FO.tour(m,H(L(0,.012,0)),0,0,[(r1,0),(r0,.006)],c,k,48)
for k in range(24):FO.plaque(m,(pol(8.4,k*15,.014),dr(k*15),np.cross(UP,dr(k*15)),UP),0,0,.95,.05 if k%2 else .12,[OR,'#58a8a8'][k%2],MAT,.0)
pd=[(10.5,8.),(10.1,10.4),(8.6,12.6),(6.2,14.2),(2.4,15.2)]
for i in range(24):
    a,e=i*15,(i+1)*15;w=(a+e)/2
    for j in range(4):(r0,y0),(r1,y1)=pd[j],pd[j+1];VB.quad(m,pol(r0,a,y0),pol(r0,e,y0),pol(r1,e,y1),pol(r1,a,y1),-dr(w)*(y1-y0)-UP*(r0-r1),['#2c4a60','#26405a'][(i+j)%2],MAT)
    if i%2==0:FO.tube(m,[pol(r-.08,a,y-.04) for r,y in pd],[.20,.17,.14,.11,.09],OR if i%4==0 else C2_,NU if i%4==0 else PIERRE,5,False)
    if i%2:R=(pol(10.46,w,6.3),-np.cross(UP,dr(w)),UP,-dr(w));FO.anneau(m,R,0,0,.80,.98,.14,C2_,PIERRE,18);FO.disque(m,R,0,0,.80,['#2f8f8c','#63d6c8'][(i//2)%2],LUEUR,18,.03);FO.anneau(m,R,0,0,.34,.40,.05,OR,NU,14,.05)
FO.tour(m,H(L(0,15.15,0)),0,0,[(2.5,0),(2.5,.3),(2.2,.3)],C2_,PIERRE,24);FO.disque(m,(L(0,15.35,0),X1,Z1,-UP),0,0,2.3,'#63d6c8',LUEUR,24,.0);co.append(np.array([pol(10.,t,12.) for t in range(0,360,20)]))
m=T('grille_cadre');FO.tube(m,[pol(4.66,a,.02) for a in range(0,361,8)],.11,OR,NU,6,False)
# ------------------------------------------------------------------ les bocaux : des murs entiers
RE=RC.Recoin(lambda P:np.asarray(P,float)[:,1]*0-1.);JC=['#63d6c8','#8fe6d8','#ffc97a','#7ab8e0']
def etagere(m,R,r,l=.78,ys=(.5,1.05,1.6,2.15),prof=.26):
    for y in ys:
        FO.bloc(m,FO.pt(R,0,y-.03,prof/2),(R[1],UP,R[3]),(l,.03,prof/2),'#5b6f88',PIERRE,.01);x=-l+.2
        while x<l-.12:
            e=r.uniform(.62,.95)
            if r.random()<.84:jarre_memoire(m,FO.pt(R,x,y,prof*.52),e,JC[int(r.choice(4,p=[.5,.2,.18,.12]))],r.random()<.8)
            x+=r.uniform(.34,.46)
    for s in(-1,1):FO.bloc(m,FO.pt(R,s*l,(ys[0]+ys[-1])/2+.1,prof/2),(R[1],UP,R[3]),(.035,(ys[-1]-ys[0])/2+.35,prof/2),'#4c6078',PIERRE,.01)
def fresque(m,R,l,y=1.75,h=.82,n=3,geste='porte',cs=('#9fb0c8','#e0d0b4','#c9bda8')):
    R=(R[0]+R[3]*.10,R[1],R[2],R[3]);FO.pave(m,R,0,y,l,h,.05,'#24405a',MAT,.02);[FO.pave(m,R,0,y+q*(h+.02),l+.05,.045,.08,OR,NU,.01) for q in(-1,1)];[FO.pave(m,R,q*(l+.03),y,.045,h+.04,.08,OR,NU,.01) for q in(-1,1)]
    for k in range(n):x=-l+(k+.5)*2*l/n-.15;perso(m,R,x,y-.55,geste if (k+n)%4!=3 else 'immobile',1.0+.08*(k%2),cs[k%3])
for i,(p,u,v,n,lg,nom) in enumerate(S.pans):
    q=p-S.O;mm=S.m(q[0],q[2],'objets');prof_=q[1]
    if prof_<-10:f=None if q[2]>-30.3 else etagere                                                      # le fond des fosses reste nu, sauf la petite réserve
    elif abs(q[0])<5 and q[2]>10:f=None
    elif math.hypot(q[0],q[2])<11:f=etagere if i%2 else None
    elif q[0]<-18.3:f=etagere if i%3 else None
    elif math.hypot(q[0]-cR[0],q[2]-cR[1])<6.5:f=etagere if i%3!=1 else (lambda m,R,r:VD.niche(m,R,r,0.,1.6))
    elif -12.6<q[2]<-1.6 and q[0]<-14 or q[0]>19 and q[2]>-16.5 and prof_<-1:f=None
    else:f=[etagere,None,lambda m,R,r:VD.niche(m,R,r,0.,1.6),None][i%4] if lg>1.25 else None
    f and f(mm,(p,u,v,n),gm)
for s in(-1,1):R=(L(s*3.97,0,13.4),np.cross(UP,V(-s,0,0)),UP,V(-s,0,0));fresque(T('objets_narthex'),R,2.5,1.9,.9,4)
for s,v in((-1,-7.2),(1,-7.2)):u=-18+.02 if s<0 else -14.42;R=(L(u,-3.4,v),np.cross(UP,V(-s,0,0)),UP,V(-s,0,0));fresque(T('objets_escalier'),R,2.1,2.6,.8,3)
for s in(-1,1):R=(L(19.63 if s<0 else 25.97,HB,-14.),np.cross(UP,V(-s,0,0)),UP,V(-s,0,0));fresque(T('objets_deux'),R,1.9,5.9,.9,3,'immobile')
# la salle où dort la Mémoire
m=T('objets_relique');pR=L(cR[0],HB,cR[1]);FO.tour(m,H(pR),0,0,[(1.5,0),(1.5,.18),(1.2,.24),(1.2,.42),(.62,.5),(.42,.9),(.56,1.05),(.62,1.10),(0,1.12)],'#8a97a6',PIERRE,18);FO.tour(m,H(pR),0,0,[(1.52,.06),(1.54,.12)],OR,NU,18);VM.cube(co,pR+UP*.25,X1,Z1,(1.1,.25,1.1));VM.cube(co,pR+UP*.55,X1,Z1,(.45,.55,.45))
for k in range(6):a=k*60+30;p=pol(3.5,a,HB,cR);FO.tour(m,H(p),0,0,[(.5,0),(.5,.2),(.34,.34),(.30,2.9),(.46,3.1),(.46,3.3)],'#6f8296',PIERRE,11);VM.cube(co,p+UP*1.6,X1,Z1,(.3,1.6,.3));jarre_memoire(m,p+UP*3.3,1.9,JC[k%4])
for r0,r1 in((2.6,2.72),(4.9,5.02)):FO.tour(m,H(pR+UP*.012),0,0,[(r1,0),(r0,.006)],OR,NU,36)
# ------------------------------------------------------------------ les lampes
for v in(13.,17.4):[S.lanterne(L(s*3.2,3.3,v),.8,8.,None,.9,col=FT) for s in(-1,1)]
for a in range(0,360,45):S.lanterne(pol(9.2,a+22.5,4.1),.75,9.,None,1.,col=FT)
for q,f,r in(((-12.5,3.2,0),.7,7.),((-16.2,2.6,-3.4),.8,8.),((-16.2,-1.4,-10.),.8,8.),((-16.2,HB+2.9,-15.4),.7,6.5),((-9.,HB+2.7,-23.5),.7,6.),((13.,3.2,0),.7,7.),((18.,3.2,0),.7,7.),((23.,3.2,-.1),.8,7.),((22.8,HB+2.9,-16.6),.6,6.),((21.,HB+6.6,-10.),.8,9.),((24.6,HB+6.6,-13.6),.8,9.),((-21.,2.7,0),.8,6.),((-1.,HF+2.5,-32.2),.8,6.)):S.lanterne(L(*q),f,r,None,.85,col=FT)
for a in range(0,360,60):S.lanterne(pol(4.9,a,HB+4.6,cR),.62,7.,None,.9,col=FT)
for u,v in((-6.4,-29.),(-6.4,-18.2),(7.8,-29.),(7.8,-18.2),(.5,-29.2),(.5,-17.8)):S.lanterne(L(u,HB+3.,v),.95,10.,None,1.,col=FT)
for u,v in((9.9,-28.8),(9.9,-18.4),(23.6,-29.),(16.6,-29.2),(16.6,-17.8)):S.lanterne(L(u,HB+3.,v),.95,10.,None,1.,col=FT)
C.finir(f'scenes/region/{ZONE}')
from PIL import Image
Image.fromarray(np.full(C.H.shape,255,'u1'),'L').save('/tmp/ombre.png')
import shutil;shutil.copy('/tmp/lumiere.png','/tmp/l1.png');shutil.copy('/tmp/ombre.png','/tmp/o1.png')
for a in range(0,360,30):S2.lanterne(pol(14.0,a+15,HA+4.2),.85,10.,None,1.2,nom='arene_lanternes',col=FT)
C2.lampe(*L(0,HA+9.,0),.35,16.,True);C2.finir(f'scenes/region/{ZONE}');shutil.copy('/tmp/lumiere.png','/tmp/lumiere2.png');Image.fromarray(np.full(C2.H.shape,255,'u1'),'L').save('/tmp/ombre2.png');shutil.copy('/tmp/l1.png','/tmp/lumiere.png');shutil.copy('/tmp/o1.png','/tmp/ombre.png')
# ------------------------------------------------------------------ l'arène : un cadran sans aiguilles, des colonnes qui ne tiennent plus que dans le souvenir
m=T('arene_decor')
for r0,r1,c,k in((14.1,14.3,OR,NU),(9.9,10.05,OR,NU),(5.6,5.72,OR,NU),(2.3,2.45,OR,NU)):FO.tour(m,H(L(0,HA+.012,0)),0,0,[(r1,0),(r0,.006)],c,k,56)
for k in range(12):FO.plaque(m,(pol(12.,k*30,HA+.014),dr(k*30),np.cross(UP,dr(k*30)),UP),0,0,1.5,.10 if k%3 else .2,[OR,'#58a8a8','#58a8a8'][k%3],MAT,.0)
COLP=[30+60*k for k in range(6)];RC_=8.0
for k in range(16):a=k*22.5;p=pol(14.55,a,HA);FO.tour(m,H(p),0,0,[(.95,0),(.95,.5),(.62,.75),(.55,9.),(.9,9.6),(.95,10.4),(.7,12.5)],'#56688a',PIERRE,10);VM.cube(co,p+UP*5,X1,Z1,(.6,5,.6))
mc=T('passe_colonnes');cc_=[]
for a in COLP:
    p=pol(RC_,a,HA);FO.tour(m,H(p),0,0,[(1.15,0),(1.15,.25),(.92,.4),(.86,.62),(.5,.74),(.2,.6),(0,.62)],'#7d8aa0',PIERRE,12);VM.cube(co,p+UP*.33,X1,Z1,(.8,.33,.8))
    FO.tour(mc,H(p),0,0,[(1.16,0),(1.16,.26),(.95,.45),(.88,.9),(.80,6.2),(1.1,6.8),(1.2,7.2),(0,7.2)],'#ffffff',MAT,14);cc_.append(('m',VO.rond(.95,12,(p[0],p[2])),p[1],7.,((1,0),(1,.99),(0,1))))
    for j in range(3):b=a+g.uniform(-14,14);q=pol(RC_+g.uniform(1.2,2.6),b,HA);e=g.uniform(.2,.42);FO.bloc(m,q+UP*e*.4,(FO.unit(V(1,g.normal()*.2,g.normal())),UP,FO.unit(V(g.normal(),0,1))),(e,e*.5,e*.8),'#6f7c92',PIERRE,.06)
Q=VB.triangles(cc_);T('passe_colonnes_solide').add(Q,UP,'#ffffff',0,np.arange(len(Q)).reshape(-1,3),None,None,False)
R=(pol(14.6,270,HA+6.3),X1,UP,Z1);FO.anneau(m,R,0,0,3.5,4.0,.35,C2_,PIERRE,34);FO.disque(m,R,0,0,3.5,'#22384e',MAT,34,.05);FO.anneau(m,R,0,0,2.9,3.05,.10,OR,NU,34,.06);[FO.plaque(m,FO.dep(R,math.cos(t)*3.25,math.sin(t)*3.25,.07,t),0,0,.16,.05,OR,NU,.0) for t in np.arange(16)*PI/8]          # sa place, au mur
# ------------------------------------------------------------------ ce qui n'existe qu'à une heure
def rangee(nom,quads):Q=VB.triangles(quads);T(nom+'_solide').add(Q,UP,'#ffffff',0,np.arange(len(Q)).reshape(-1,3),None,None,False)
def gravats(nom,u0,u1,v0,v1,y0,hs,graine):
    """un éboulis : hs donne sa hauteur de v0 à v1"""
    r=np.random.default_rng(graine);m=T(nom);n=len(hs);cs=[]
    for i,h in enumerate(hs):a,b=v0+(v1-v0)*i/n,v0+(v1-v0)*(i+1)/n;VM.cube(cs,L((u0+u1)/2,y0+h/2,(a+b)/2),X1,Z1,((u1-u0)/2,h/2,abs(b-a)/2))
    for k in range(int((u1-u0)*abs(v1-v0)*5.5)):
        t=r.random();h=hs[min(n-1,int(t*n))];u=r.uniform(u0,u1);e=r.uniform(.28,.72);y=y0+h-e*r.uniform(.25,.7) if r.random()<.62 else y0+r.uniform(0,h);FO.bloc(m,L(u,max(y,y0+.1),v0+(v1-v0)*t),(FO.unit(V(1,r.normal()*.3,r.normal()*.6)),FO.unit(V(r.normal()*.3,1,r.normal()*.3)),FO.unit(V(r.normal()*.6,0,1))),(e,e*r.uniform(.4,.7),e*r.uniform(.6,.95)),['#7d8aa0','#6f7c92','#5f6c84','#8f9ab0'][k%4],PIERRE,.07)
    rangee(nom,cs)
gravats('present_eboulis1',-10.0,-8.4,-24.8,-22.2,HB,[3.3],3)
m=T('present_eboulis1');[FO.bloc(m,L(-10.1+.1*math.sin(k*3),HB+.35+.55*(k//4),-24.5+.75*(k%4)),(FO.unit(V(1,.2*math.sin(k),.3)),UP,Z1),(.5,.3,.42),['#7d8aa0','#8f9ab0'][k%2],PIERRE,.07) for k in range(22)]
gravats('present_eboulis2',19.7,25.9,-15.6,-11.4,HB,[.75,1.5,2.25],9)
mg=T('present_grille');[FO.tube(mg,[L(-math.sqrt(max(.01,21-v*v)),-.04,v),L(math.sqrt(max(.01,21-v*v)),-.04,v)],.05,'#8a7348',NU,5,False) for v in np.arange(-4.2,4.3,.6)];[FO.tube(mg,[L(u,-.10,-math.sqrt(max(.01,21-u*u))),L(u,-.10,math.sqrt(max(.01,21-u*u)))],.07,OR,NU,5,False) for u in(-3.,-1.5,0,1.5,3.)];[FO.tube(mg,[pol(r,a,-.02) for a in range(0,361,10)],.06,OR,NU,5,False) for r in(1.6,3.2)]
rangee('present_grille',[np.array([pol(4.62,a,0.) for a in range(0,360,15)])])
mp=T('passe_pont');cp=[];n=14;f=lambda t:(-5.8+12.6*t,HB+.55*math.sin(PI*t))
for k in range(n):
    (a,ya),(b,yb)=f(k/n),f((k+1)/n);q=[L(a,ya,-24.9),L(b,yb,-24.9),L(b,yb,-22.1),L(a,ya,-22.1)];VB.quad(mp,*q,UP,'#ffffff',MAT);cp.append(q);e=lambda t:.3+1.9*abs(2*t-1)**2.
    for v,s in((-24.9,-1),(-22.1,1)):w=[L(a,ya-e(k/n),v),L(b,yb-e((k+1)/n),v),L(b,yb,v),L(a,ya,v)];VB.quad(mp,*w,Z1*s,'#ffffff',MAT);FO.tube(mp,[L(a,ya+.95,v+s*-.1),L(b,yb+.95,v+s*-.1)],.06,'#ffffff',MAT,5,False);FO.tour(mp,H(L(a,ya,v-s*.1)),0,0,[(.09,0),(.13,.3),(.06,.65),(.09,.93)],'#ffffff',MAT,6);cp.append([L(a,ya,v),L(b,yb,v),L(b,yb+1.,v),L(a,ya+1.,v)])
rangee('passe_pont',cp)
mp=T('passe_palier');cp=[];FO.bloc(mp,L(22.8,-1.02,-5.1),(X1,UP,Z1),(2.2,.2,3.55),'#ffffff',MAT,.05);VM.cube(cp,L(22.8,-1.02,-5.1),X1,Z1,(2.2,.2,3.55))
for s in(-1,1):FO.tube(mp,[L(22.8+s*2.1,.1,-8.4),L(22.8+s*2.1,.1,-1.9)],.06,'#ffffff',MAT,5);[FO.tour(mp,H(L(22.8+s*2.1,-.82,v)),0,0,[(.09,0),(.13,.3),(.06,.65),(.09,.93)],'#ffffff',MAT,6) for v in np.linspace(-8.4,-1.9,6)]
rangee('passe_palier',cp)
mp=T('passe_grille');cp=[];[FO.tube(mp,[L(17.,0,v),L(17.,3.9,v)],.07,'#ffffff',MAT,6) for v in np.arange(-1.5,1.6,.375)];[FO.tube(mp,[L(17.,y,-1.65),L(17.,y,1.65)],.08,'#ffffff',MAT,6) for y in(.3,1.9,3.5)];VM.cube(cp,L(17.,2.,0),X1,Z1,(.15,2.,1.7));rangee('passe_grille',cp)
mg=T('present_platre');[FO.bloc(mg,L(-17.95+.02*(k%3),.33+.62*(k//4)+.0,-.95+.63*(k%4)),(Z1,UP,X1),(.33,.32,.10),['#6f8296','#5f7288','#6a7c90'][(k*5)%3],PIERRE,.03) for k in range(20)];cs=[];VM.cube(cs,L(-17.95,1.5,0),X1,Z1,(.15,1.5,1.3));rangee('present_platre',cs)
exec(open('outils/memoire_doyenne.py').read());exec(open('outils/memoire_scene.py').read())
