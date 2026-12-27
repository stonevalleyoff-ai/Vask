# ======== le coyote de verre : chasseur en meute, trapu, six pattes, 85 cm au garrot. Épaules de hyène, gueule large. Avant = -Y. POSE : guet ou traque
POSE=globals().get('POSE','guet');tr=POSE=='traque';B_=-.16 if tr else -.05
c_=Champ((0,-1.25,-.01),(.42,1.30,1.46),.0085);z_=lambda z:z+B_
c_.ell((0,-.28,z_(.69)),(.178,.275,.225),.08);c_.ell((0,.08,z_(.70)),(.138,.28,.150),.09);c_.ell((0,.39,z_(.69)),(.150,.215,.175),.08);c_.cap((0,-.30,z_(.86)),(0,.40,z_(.80)),.085,.065,.08)
c_.ell((.075,-.31,z_(.86)),(.085,.150,.115),.06);c_.ell((.115,-.33,z_(.68)),(.095,.130,.165),.05)            # garrot et épaules bombées
# encolure et tête : haute au guet, basse et tendue en traque
hx=V((0,-.76,.76)) if tr else V((0,-.62,1.00));pit=rad(4) if tr else rad(14);H=lambda x,y,z:(x,hx.y+y*cos(pit)+z*sin(pit),hx.z-y*-sin(pit)*1+z*cos(pit)) if 0 else (x,hx.y+y*cos(pit)+z*sin(pit),hx.z+y*sin(pit)+z*cos(pit))
c_.cap((0,-.38,z_(.78)),tuple(hx+V((0,.07,-.04))),.192,.140,.08);c_.cap((0,-.36,z_(.60)),tuple(hx+V((0,.06,-.09))),.150,.100,.07)
c_.ell(H(0,0,0),(.116,.124,.096),.04);c_.cap(H(0,-.07,-.005),H(0,-.275,-.026),.080,.056,.035);c_.cap(H(0,-.05,-.070),H(0,-.240,-.086),.064,.042,.018);c_.ell(H(.086,-.020,-.044),(.058,.078,.066),.030)
c_.cap(H(.020,-.118,.040),H(.100,-.068,.076),.028,.026,.012);c_.ell(H(.068,-.112,.028),(.034,.030,.016),.008,op='-');c_.ell(H(0,-.225,-.058),(.085,.130,.0062),.006,op='-')
# pattes : avant, milieu, arrière ; doigts vers l'avant
def patte(h,co,po,pd,r,cu):
    c_.cap(h,co,r[0],r[1],.05);c_.cap(co,po,r[1]*.86,r[2],.02);c_.cap(po,(pd[0],pd[1]+.02,pd[2]+.02),r[2]*.95,r[2]*1.05,.015);c_.ell((cu[0],cu[1],cu[2]),cu[3],.04)
    for i in range(3):x=pd[0]+.036*(i-1);c_.cap((x,pd[1]+.015,pd[2]+.020),(x*1.0,pd[1]-.056+.010*abs(i-1),pd[2]+.008),.034,.027,.012)
A_=[('A',(.085,-.34,z_(.66)),(.120,-.22,.40),(.122,-.30,.17),(.122,-.35,.022)),('M',(.085,.04,z_(.64)),(.128,.14,.38),(.130,.05,.17),(.130,.00,.022)),('R',(.080,.40,z_(.68)),(.125,.27,.40),(.122,.52,.23),(.122,.46,.022))]
if tr:A_=[('A',(.085,-.36,z_(.66)),(.130,-.24,.33),(.125,-.45,.16),(.125,-.52,.022)),('M',(.085,.04,z_(.64)),(.140,.16,.31),(.138,.08,.14),(.138,.03,.022)),('R',(.080,.40,z_(.68)),(.135,.28,.32),(.128,.56,.20),(.128,.52,.022))]
for n,h,co,po,pd in A_:
    m=(V(h)+V(co))/2;patte(h,co,po,pd,(.128 if n!='M' else .102,.076,.048),(m.x+.012,m.y+.01,m.z+.05,(.072,.112 if n!='M' else .085,.150)))
qe=[(0,.55,z_(.76)),(0,.72,z_(.70)),(0,.88,z_(.60)),(0,1.02,z_(.56))] if not tr else [(0,.55,z_(.74)),(0,.74,z_(.72)),(0,.92,z_(.72)),(0,1.08,z_(.75))]
c_.chaine(qe,[.066,.056,.044,.024],.03);c_.bruit(.0022,.030,4)
SAB,CRE,OMB=(.44,.255,.115),(.66,.52,.34),(.060,.042,.045)
hy=hx.y
def robe(P,N):
    x,y,z=np.abs(P[:,0]),P[:,1],P[:,2];b=bru(P,.07)*.6+bru(P,.025)*.4;c=mel(np.tile(SAB,(len(P),1)),(.27,.145,.070),pas_(.35,.7,b));cor=pas_(hy+.05,hy+.25,y)
    c=mel(c,CRE,pas_(.05,-.55,N[:,2])*.75*pas_(.35,.5,z));dosn=pas_(.35,.8,N[:,2])*cor*pas_(.55,.62,z);c=mel(c,OMB,dosn*.88);pat=pas_(.30,.14,z);c=mel(c,(.05,.085,.09),pat*.9)
    ray=pas_(0,.1,np.sin(y*27+z*7+bru(P,.13)*3.4)-.30-2.2*np.clip(.74+B_-z,0,1))*pas_(-.02,.06,y)*pas_(.30,.36,z)*pas_(.03,.05,x);c=mel(c,OMB,ray*.85)
    te=1-cor;Y=(y-hx.y)*cos(pit)+(z-hx.z)*sin(pit);Z=-(y-hx.y)*sin(pit)+(z-hx.z)*cos(pit);masque=te*pas_(.040,.018,np.abs(Z-.022-(x-.05)*.35-(Y+.09)*.3))*pas_(-.19,-.12,Y)*pas_(.012,.032,x);c=mel(c,OMB,np.clip(masque,0,1)*.95)
    c=mel(c,CRE,te*pas_(-.02,-.045,Z)*.85);c=mel(c,OMB,te*pas_(-.20,-.27,Y)*pas_(-.03,-.01,Z)*.7);return c
corps=c_.maille('bras','peau',robe,1)
W=lambda x,y,z:V(H(x,y,z));dirH=lambda x,y,z:V(H(x,y,z))-V(H(0,0,0))
ball(W(0,-.330,-.012),.031,'noir',(1.2,.75,.85))
for s in(1,-1):
    ball(W(s*.071,-.108,.026),.0235,'noir');ball(W(s*.0765,-.1165,.0265),.0180,'ambre');ball(W(s*.0820,-.1325,.0265),.0085,'noir',(.55,1,1.7))
def oreilles():
    # grandes oreilles en cornet : le pavillon s'ouvre vers l'avant
    b=W(.066,.034,.066);t=dirH(.085,.075 if not tr else .13,.165 if not tr else .13);z=t.normalized();f_=dirH(.35,-1,.1).normalized();x=f_.cross(z).normalized();f_=z.cross(x);L=t.length;v=[];fa=[]
    for i,(h,w) in enumerate(((0,.044),(.25,.062),(.55,.058),(.82,.034),(1.,.006))):
        for j in range(7):a=-1.25+2.5*j/6;v.append(b+z*L*h+x*w*sin(a)-f_*w*(cos(a)-.45)*.9)
    for i in range(4):
        for j in range(6):q=i*7+j;fa.append((q,q+1,q+8,q+7))
    o=add(mesh(v,fa),'oreille','peau',solid=.006);peindre(o,lambda P,N:mel(np.tile(SAB,(len(P),1)),OMB,pas_(.45,.95,((P-np.array(b))@np.array(z))/L)))
sym(oreilles)
def crocs():
    for x,y,l in((.036,-.262,.056),(.020,-.292,.026),(.047,-.215,.026),(.052,-.175,.022)):eclat(W(x,y,-.048),dirH(0,-.1,-1),l,.0068,'corne',4,'croc',.3)
    eclat(W(.032,-.243,-.066),dirH(.1,-.1,1),.046,.0068,'corne',4,'croc',.3)
    for n,h,co,po,pd in A_:
        for i in range(3):eclat((pd[0]+.036*(i-1),pd[1]-.076+.010*abs(i-1),pd[2]+.006),(0,-1,-.25),.040,.0095,'verre',4,'griffe',.3)
        p=V(co).lerp(V(po),.45)
        for k in(.25,.6):p=V(co).lerp(V(po),k);p2,n2=touche(c_,(p.x+.2,p.y,p.z),(-1,0,0));p2 is not None and k<.3 and eclat(V(co)+V((.012,.03,.0)),(.15,1,.55),.055,.010,'verre',4,'eperon',.3)
sym(crocs)
# crinière d'aiguilles de verre, dressée quand il gronde
def criniere():
    q=random.Random(3)
    for i in range(13):
        t=i/12;y=(hx.y+.02)*(1-t)+.42*t
        for x in((0,.052) if t<.6 else (.012,)):
            p,n=touche(c_,(x+q.uniform(-.006,.006),y+q.uniform(-.012,.012),1.6),(0,0,-1))
            if p is None:continue
            l=(.15*sin(min(1,t*1.9+.25)*pi*.62)**.7 if t<.6 else .10*(1.15-t)+.03)*q.choice((.7,1.,1.35,1.6))*(1.15 if tr else 1);eclat(p,(x*7+q.uniform(-.22,.22),.85+q.uniform(-.25,.35),1),l,.0165,'verre' if q.random()<.6 else 'verreclair',4,'aiguille',.12)
sym(criniere)
def poils():
    q=random.Random(9)
    for _ in range(120):
        t=q.random();y=q.uniform(hx.y+.11,-.08);z=q.uniform(z_(.50),hx.z+.0);p,n=touche(c_,(.6,y,z),(-1,0,0))
        if p is None or p.x<.03:continue
        meche(p,n,(0,.75,-.65),q.uniform(.10,.155),q.uniform(.010,.0155),mel(np.array([[.36,.20,.090]]),CRE,np.array([q.random()*(.9 if z<z_(.75) else .3)]))[0],leve=q.uniform(.04,.13),racine=robe)
    for _ in range(60):
        y=q.uniform(.22,.52);z=q.uniform(z_(.52),z_(.72));p,n=touche(c_,(.6,y,z),(-1,0,0))
        if p is not None:meche(p,n,(0,.7,-.7),q.uniform(.09,.13),.012,(.38,.21,.095),leve=.07,racine=robe)
    for i in range(20):p,n=touche(c_,(.010+.024*(i%4),-1.4,z_(.52)+.018*i),(0,1,0));p is not None and p.y>-.62 and meche(p,n,(.12,.2,-1),.125,.0145,CRE,leve=.07,racine=robe)
sym(poils)
# queue touffue, gainée de fils de verre
sq=spline(qe,8);q=random.Random(2)
for i,p in enumerate(sq):
    t=i/(len(sq)-1);ax=(sq[min(i+1,len(sq)-1)]-sq[max(i-1,0)]).normalized()
    for k in range(5):
        a=2*pi*(k+.5*(i%2))/5;m=frame(ax);n=(m.col[0]*cos(a)+m.col[1]*sin(a)).normalized()
        if i%6==5 and k%2==0:eclat(p+n*.03,ax+n*.35,.11,.0075,'verreclair',4,'aiguille')
        else:meche(p+n*.028*(1-t*.5),n,ax,.25*(.60+.75*sin(t*pi)),.021,mel(np.array([[.36,.20,.090]]),OMB,np.array([pas_(.5,.9,np.array([t]))[0]*.85]))[0],leve=.13*(1-t*.5),racine=robe)
for a in range(5):eclat(sq[-1],(.22*cos(a*1.26),1,.22*sin(a*1.26)+(.1 if tr else -.25)),.15,.0095,'verreclair' if a%2 else 'verre',4,'aiguille')
JJ=[('bassin',-1,(0,.38,z_(.70))),('ventre',0,(0,.08,z_(.72))),('buste',1,(0,-.24,z_(.74))),('cou',2,(0,-.42,z_(.78))),('tete',3,tuple(hx+V((0,.05,-.02)))),('machoire',4,H(0,-.04,-.05)),('queue1',0,qe[0]),('queue2',6,qe[1]),('queue3',7,qe[2])]
for s,q in(('G',1),('D',-1)):
    for (n,h,co,po,pd),par in zip(A_,(2,1,0)):b=len(JJ);JJ+=[('haut'+n+s,par,(q*h[0],h[1],h[2])),('bas'+n+s,b,(q*co[0],co[1],co[2])),('pied'+n+s,b+1,(q*po[0],po[1],po[2]))]
