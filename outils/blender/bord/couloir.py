# ---------------- le couloir : modules de 2 m (z de -1 à 1), largeur 2.2, hauteur 2.4. Chacun est posé à part, le jeu les répète
W,H=1.1,2.4;R=random.Random(8)
def mod(nom,ox,gauche='plein',droite='plein',sol=True,plafond=True):
    global GR
    GR=nom;x0=ox
    B=lambda p,s,m,**k:b((p[0]+x0,p[1],p[2]),s,m,**k)
    # arceau
    pr=[(W-.02,0),(W-.02,1.75),(W-.30,H-.06),(-W+.30,H-.06),(-W+.02,1.75),(-W+.02,0)]
    for z in(-1.0,):
        for k in range(5):
            (xa,ya),(xb,yb)=pr[k],pr[k+1];L_=math.hypot(xb-xa,yb-ya);a=math.degrees(math.atan2(yb-ya,xb-xa));B(((xa+xb)/2,(ya+yb)/2,z),(L_+.10,.13,.20),'graph',r=(0,a,0),bev=.02)
        for s in(-1,1):
            B((s*(W-.10),1.0,z),(.03,.7,.10),'or',bev=.006)
            for y in(.25,.55,1.45):v_((x0+s*(W-.085),y,z),(-s,0,0),.015)
    if sol:
        for k in range(12):B((0,-.02,-.92+k*.167),(1.50,.03,.05),'steel',bev=0)
        for x in(-.76,0,.76):B((x,-.035,0),(.05,.05,2.0),'graph',bev=0)
        B((0,-.42,0),(2.2,.04,2.0),'black',bev=0)
        for x,m_ in((-.4,'rust'),(.35,'or')):c((x0+x,-.25,-1),(x0+x,-.25,1),.06,m_,n=10)
        for s in(-1,1):B((s*.94,.02,0),(.34,.10,1.98),'graph',bev=.012);B((s*.775,.055,0),(.03,.05,1.98),'or',bev=.004)
    if plafond:
        B((0,H+.0,0),(1.5,.06,1.96),'hull',bev=.01)
        for s in(-1,1):B((s*.93,2.10,0),(.46,.06,1.96),'graph',r=(0,-s*48,0),bev=.01)
        for x,r_,m_ in((-.45,.07,'hull'),(-.27,.045,'or')):c((x0+x,2.27,-1),(x0+x,2.27,1),r_,m_,n=12);l([(r_,-.03),(r_+.018,-.028),(r_+.018,.028),(r_,.03)],'black',(x0+x,2.27,.3),(0,0,1),n=12)
        h([(x0+.2,2.32,-1),(x0+.26,2.22,-.3),(x0+.16,2.24,.4),(x0+.2,2.32,1)],.016,'scarf')
        B((.36,2.35,0),(.22,.05,.9),'graph',bev=.01);B((.36,2.322,0),(.14,.012,.76),'lampef',bev=0)
    B((0,2.52,0),(2.6,.05,2.02),'black',bev=0)
    for s,typ in((-1,gauche),(1,droite)):
        x=s*W
        if typ=='plein':B((x+s*.12,1.2,0),(.04,2.7,2.02),'black',bev=0)
        if typ=='plein':
            for q in(-1,1):
                B((x+s*.03,.45,q*.49),(.08,.74,.95),'navy' if q*s>0 else 'graph',bev=.012);B((x+s*.03,1.30,q*.49),(.08,.90,.95),'hull',bev=.016)
                for y in(.90,1.70):
                    for w_ in(-.4,.4):v_((x0+x-s*.012,y,q*.49+w_),(-s,0,0),.012)
            B((x-s*.0,.845,0),(.04,.05,1.98),'or',bev=.005)
            if s<0:
                for y,r_,m_ in((1.02,.035,'rust'),(1.13,.025,'steel'),(1.215,.018,'or')):
                    c((x0+x+.06,y,-1),(x0+x+.06,y,1),r_,m_,n=8)
                B((x+.05,1.12,.45),(.07,.32,.06),'black',bev=.006)
            else:
                B((x-.03,1.42,-.35),(.06,.44,.38),'graph',bev=.012);B((x-.065,1.42,-.35),(.01,.34,.28),'black',bev=0)
                for k in range(4):l([(0,0),(.012,0),(0,.01)],('ambre','cy','eye','cy')[k],(x0+x-.07,1.52,-.46+k*.07),(-1,0,0),n=8,bev=0)
                h([(x0+x-.02,1.2,-.35),(x0+x-.10,1.02,-.25),(x0+x-.03,.88,.2),(x0+x-.02,.6,.5)],.016)
        elif typ=='vitre':
            B((x+s*.03,.36,0),(.08,.62,1.96),'navy',bev=.012);B((x+s*.03,1.98,0),(.08,.30,1.96),'hull',bev=.012)
            B((x-s*.01,.70,0),(.18,.07,1.96),'or',bev=.01);B((x-s*.01,1.83,0),(.14,.06,1.96),'graph',bev=.01)
            for q in(-.94,.94):B((x,1.26,q),(.12,1.10,.08),'graph',bev=.01)
            for q in(-.31,.31):c((x0+x,.72,q),(x0+x,1.82,q),.016,'steel',n=8)
        elif typ=='breche':
            n=22;v=[];f=[]                                                            # tôles déchirées, retournées vers le dehors
            for k in range(n):
                a=2*pi*k/n;ca,sa=cos(a),sin(a);m=max(abs(ca)/.98,abs(sa)/1.02);hx,hy=ca/m,sa/m;j=R.uniform(.78,1.0)*(.80 if k%2 else .92);yq=1.02
                v+=[(x0+x,max(.0,yq+hy),hx),(x0+x+s*.02,yq+hy*j,hx*j),(x0+x+s*R.uniform(.16,.5),yq+hy*j*R.uniform(.74,.95),hx*j*R.uniform(.74,.95))]
            for k in range(n):q=(k+1)%n;f+=[(3*k,3*q,3*q+1,3*k+1),(3*k+1,3*q+1,3*q+2,3*k+2)]
            poly(v,f,'hull',solid=.03)
            for k in range(6):a=R.uniform(0,6.28);h([(x0+x,1.02+sin(a)*.95,cos(a)*.9),(x0+x+s*.12,1.02+sin(a)*.6,cos(a)*.62),(x0+x+s*.45,1.02+sin(a+.3)*.5,cos(a+.3)*.6)],.014,('scarf','rubber')[k%2])
mod('plein',0);mod('vitre',4,gauche='vitre');mod('breche',8,droite='breche')
mod('trou',12,sol=False)
B=lambda p,s,m,**k:b((p[0]+12,p[1],p[2]),s,m,**k)
B((0,-2.4,0),(2.3,.08,2.0),'black',bev=0)
for s in(-1,1):
    B((s*1.16,-1.2,0),(.08,2.4,2.0),'graph',bev=0);c((12+s*1.02,-.7,-1),(12+s*1.02,-.7,1),.07,('rust','or')[s>0],n=10);c((12+s*1.02,-1.3,-1),(12+s*1.02,-1.3,1),.05,'steel',n=10)
for k in range(5):h([(12+R.uniform(-1,1),-.1,R.uniform(-.8,.8)),(12+R.uniform(-.9,.9),-.7,R.uniform(-.9,.9)),(12+R.uniform(-.7,.7),-1.3-.2*k,R.uniform(-.9,.9))],.018,('scarf','rubber')[k%2])
# bord arraché du plancher, posé aux deux bouts du trou
GR='bord'
B=lambda p,s,m,**k:b((p[0]+16,p[1],p[2]),s,m,**k)
for k in range(9):
    x=-.72+k*.18;L_=R.uniform(.15,.6);B((x,-.06-L_*.22,-L_/2),(.05,.035,L_),'steel',r=(-R.uniform(8,34),0,R.uniform(-9,9)),bev=0)
for s in(-1,1):B((s*.94,-.06,-.12),(.34,.10,.42),'graph',r=(-18,s*6,0),bev=.01)
for k in range(5):B((-.6+k*.3,-.12,-.1-.05*(k%2)),(.26,.02,.34),'sol',r=(-R.uniform(20,60),0,R.uniform(-20,20)),bev=0)
# porte coupe-feu : cadre et vantail ; ouverture 1.6 x 2.1
GR='cadre'
B=lambda p,s,m,**k:b((p[0]+20,p[1],p[2]),s,m,**k)
for s in(-1,1):
    B((s*.98,1.2,0),(.36,2.5,.44),'graph',bev=.03);B((s*.785,1.05,0),(.05,2.1,.40),'or',bev=.01)
    for k in range(6):B((s*.784,.2+k*.36,0),(.054,.11,.41),'black',r=(s*0,0,0),bev=0)
B((0,2.28,0),(2.3,.36,.44),'graph',bev=.03);B((0,2.10,0),(1.6,.05,.40),'or',bev=.01)
for s in(-1,1):l([(0,0),(.05,0),(.045,.05),(0,.06)],'secours',(20+s*.45,2.28,.22),(0,0,1));l([(0,0),(.05,0),(.045,.05),(0,.06)],'secours',(20+s*.45,2.28,-.22),(0,0,-1))
GR='vantail'
B=lambda p,s,m,**k:b((p[0]+24,p[1],p[2]),s,m,**k)
B((0,1.05,0),(1.60,2.10,.14),'hull',bev=.02);B((0,.10,0),(1.56,.20,.20),'black',bev=.02)
for k in range(8):B((-.70+k*.2,.10,.0),(.09,.205,.206),'or',r=(0,26,0),bev=0)
for z in(-1,1):
    B((0,1.25,z*.085),(1.2,.9,.03),'navy',bev=.02);l([(.12,0),(.17,0),(.17,.03),(.12,.03)],'steel',(24,1.25,z*.10),(0,0,z),n=28)
    for k in range(3):a=k*pi/3+.3;c((24-.15*cos(a),1.25-.15*sin(a),z*.125),(24+.15*cos(a),1.25+.15*sin(a),z*.125),.012,'steel',n=8)
    for s in(-1,1):B((s*.7,1.0,z*.08),(.07,1.7,.05),'graph',bev=.01)
# volet de secours de la brèche, et panneau qui s'arrache
GR='volet'
B=lambda p,s,m,**k:b((p[0]+28,p[1],p[2]),s,m,**k)
B((0,1.06,0),(.07,2.16,1.98),'steel',bev=.01)
for k in range(6):B((-.045,.18+k*.35,0),(.04,.08,1.94),'or' if k%2 else 'black',bev=.006)
GR='panneau'
B=lambda p,s,m,**k:b((p[0]+32,p[1],p[2]),s,m,**k)
for q in(-1,1):B((.03,.45,q*.49),(.08,.74,.95),'navy' if q>0 else 'graph',bev=.012);B((.03,1.30,q*.49),(.08,.90,.95),'hull',bev=.016)
B((0,.845,0),(.04,.05,1.98),'or',bev=.005)
for ox in(0,4,8,12):
    lampe((ox+.36,2.30,0),40,(.72,.91,1),.5);lampe((ox-.6,.12,.0),6,(1,.55,.22),.3,vers=(-1,.6,0))
    lampe((ox,2.15,.9),16,(1,.09,.035),.06,'POINT',grp='secours')
lampe((4-2.2,1.6,0),30,(1,.86,.66),.9,vers=(1,-.35,0));lampe((4-2.2,1.6,0),24,(1,.80,.60),.9,vers=(1,-.35,0),grp='secours');lampe((8+2.0,1.4,0),16,(.6,.8,1),.9,vers=(-1,-.2,0),grp='secours')
lampe((12,-2.0,0),14,(1,.38,.08),.3,'POINT',grp='secours');lampe((12,-2.0,0),3,(1,.38,.08),.3,'POINT')
for ox in(20,24,28,32):lampe((ox-1.2,1.9,2.0),60,(.80,.92,1),.7,vers=(.5,-.35,-1));lampe((ox-1.6,1.6,-1.8),40,(.80,.92,1),.7,vers=(1,-.3,1));lampe((ox-.6,2.0,1.4),22,(1,.09,.035),.1,'POINT',grp='secours');lampe((ox-1.2,2.0,-1.4),14,(1,.09,.035),.1,'POINT',grp='secours')
lampe((16,1.6,.6),40,(.8,.92,1),.6);lampe((16,1.8,.6),18,(1,.09,.035),.1,'POINT',grp='secours');lampe((16,-1.6,-.6),7,(1,.38,.08),.3,'POINT',grp='secours')
