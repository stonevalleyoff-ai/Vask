# ======== le drefenain : fouisseur des terriers, dressé hors de son trou. Avant = -Y. Le bas du corps reste sous terre.
c_=Champ((0,-.42,-.02),(.40,.34,1.02),.0062)
c_.ell((0,.02,.17),(.165,.150,.20),.05);c_.ell((0,.00,.36),(.135,.125,.17),.06);c_.cap((0,.0,.46),(0,-.03,.60),.095,.080,.05)
c_.ell((0,-.045,.70),(.118,.120,.100),.04);c_.cap((0,-.10,.675),(0,-.215,.650),.066,.042,.035);c_.ell((0,-.232,.655),(.038,.030,.030),.015);c_.ell((.062,-.085,.655),(.055,.055,.045),.03)
c_.ell((.068,-.122,.735),(.040,.036,.040),.010,op='-');c_.cap((.030,-.125,.785),(.100,-.095,.780),.022,.020,.015);c_.cap((.0,-.215,.622),(.034,-.170,.622),.007,.005,.006,op='-')
# bras fouisseurs, posés sur le ventre ; petite paire du dessous
c_.cap((.105,-.01,.45),(.175,-.075,.33),.046,.040,.035);c_.cap((.175,-.075,.33),(.120,-.185,.30),.038,.036,.02);c_.ell((.112,-.205,.292),(.046,.036,.030),.015)
c_.cap((.095,-.06,.24),(.120,-.150,.19),.034,.028,.025);c_.ell((.115,-.165,.185),(.030,.026,.022),.012);c_.bruit(.0020,.028,4)
ROU,CRE,OMB=(.30,.135,.075),(.68,.56,.42),(.075,.05,.055)
def robe(P,N):
    x,y,z=np.abs(P[:,0]),P[:,1],P[:,2];b=bru(P,.06)*.6+bru(P,.02)*.4;c=mel(np.tile(ROU,(len(P),1)),(.42,.22,.12),pas_(.35,.7,b));ve=pas_(-.02,-.10,y)*pas_(.115,.06,x)*pas_(.60,.55,z);c=mel(c,CRE,ve*.95)
    fa=pas_(-.06,-.10,y)*pas_(.60,.64,z);c=mel(c,CRE,fa*pas_(.72,.67,z)*.9);oe=pas_(.066,.040,np.hypot(x-.068,(z-.733)));c=mel(c,OMB,oe*pas_(-.02,-.07,y)*.95);c=mel(c,(.78,.30,.32),pas_(-.225,-.240,y)*pas_(.05,.03,np.abs(z-.655)))
    do=pas_(.03,.09,y)*pas_(.045,.02,np.abs(x-.045));c=mel(c,(.16,.075,.05),do*.8);pat=pas_(-.13,-.18,y)*pas_(.40,.35,z);return mel(c,(.20,.12,.10),pat*.8)
corps=c_.maille('bras','peau',robe,1,.004);RG=random.Random(3);M['cy']=mat('cy',(.10,.85,1.),emit=1.4)
for s in(1,-1):
    ball((s*.066,-.122,.735),.0370,'noir');ball((s*.070,-.133,.737),.0300,'ambre');ball((s*.0735,-.148,.738),.0175,'noir',(1,1,1.1));ball((s*.062,-.160,.750),.0050,'verreclair')
def oreilles():
    # cornets immenses : il écoute plus qu'il ne regarde
    b=V((.070,-.015,.775));t=V((.150,.045,.200));z=t.normalized();f_=V((.45,-1,.15)).normalized();x=f_.cross(z).normalized();f_=z.cross(x);L_=t.length;v=[];fa=[]
    for i,(h,w) in enumerate(((0,.026),(.22,.050),(.5,.062),(.8,.042),(1.,.006))):
        for j in range(9):a=-1.35+2.7*j/8;v.append(b+z*L_*h+x*w*sin(a)-f_*w*(cos(a)-.4)*.95)
    for i in range(4):
        for j in range(8):q=i*9+j;fa.append((q,q+1,q+10,q+9))
    o=add(mesh(v,fa),'oreille','peau',solid=.006);o['bone']='oreilleG' if RG.random()<2 else '';peindre(o,lambda P,N:mel(np.tile((.62,.30,.28),(len(P),1)),ROU,pas_(-.2,.35,(N@np.array(f_))*-1)))
n0=len(ROOT);sym(oreilles);ROOT[n0]['bone']='oreilleG';ROOT[n0+1]['bone']='oreilleD'
def details():
    for i in range(4):eclat((.082+.020*i,-.232-.006*(i%3==1),.284),(.02*(i-1.5),-1,-.42),.078-.008*abs(i-1.5),.0105,'verreclair',4,'griffe',.3)
    for i in range(3):eclat((.100+.015*i,-.185,.180),(.0,-1,-.4),.034,.006,'verre',4,'griffe',.3)
    for i in range(4):
        a=-.25+.2*i;meche((.030,-.225,.655-.006*i),(1,-.6,0),(1,-.25,a),.13,.0022,(.85,.88,.84),leve=.05)
    q=random.Random(6)
    for _ in range(170):
        z=q.uniform(.10,.86);a=q.uniform(-.3,1.9);d=V((sin(a+.3),cos(a+.3),0));p,n=touche(c_,(d.x*.6,d.y*.6,z),(-d.x,-d.y,0))
        if p is not None and p.x>.005 and p.y>-.09:meche(p,n,(0,.15,-1) if z<.75 else (.1,1,.3),q.uniform(.035,.060),.0075,mel(np.array([[.32,.15,.08]]),(.52,.30,.17),np.array([q.random()]))[0],leve=q.uniform(.1,.35),racine=robe)
    for i in range(12):p,n=touche(c_,(.012+.013*(i%4),-.5,.54-.024*i),(0,1,0));p is not None and meche(p,n,(.1,0,-1),.055,.010,CRE,leve=.12,racine=robe)
sym(details)
for i in range(6):p,n=touche(c_,(0,.4,.80-.085*i),(0,-1,0));p is not None and eclat(p,(0,1,.9),.055-.005*i,.012,'verre' if i%2 else 'verreclair',4)
JJ=[('bassin',-1,(0,.02,.05)),('buste',0,(0,.0,.34)),('cou',1,(0,-.01,.54)),('tete',2,(0,-.03,.64)),('oreilleG',3,(.070,-.015,.775)),('oreilleD',3,(-.070,-.015,.775)),('brasG',1,(.105,-.01,.45)),('avantG',6,(.175,-.075,.33)),('brasD',1,(-.105,-.01,.45)),('avantD',8,(-.175,-.075,.33))]
