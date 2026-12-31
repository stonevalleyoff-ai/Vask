# suite de trone.py : ce qui est construit, ce qui tombe, le Géant, puis la scène
import re,blocs as BL,habillage as ha,mises_en_scene as mi,formes as FO
O=BL.O;B=BL.B;tr=BL.tr;PALE,DORE,SOMBRE,COQUE,ROUILLE,FERME=BL.PALE,BL.DORE,BL.SOMBRE,BL.COQUE,BL.ROUILLE,BL.FERME
def sol_(x,z):return np.asarray(x,float)*0-60.
BL.sol=sol_
def terre(x,z):return -60.
P_=lambda p:tuple(round(float(v),3) for v in p)
def noeud(g,n,p,script,plus,genre='Node3D',lacet=0.,T=None):O.append(f'[node name="{n}" type="{genre}" parent="{g}"]\ntransform = {T or tr(*P_(p),lacet)}\nscript = ExtResource("{script}")\n{plus}\n')
def bloc_(g,n,c,d,m,lacet=0.):c=np.array(c,float);B(g,n,(c[0]-d[0]/2,c[0]+d[0]/2),(c[1]-d[1]/2,c[1]+d[1]/2),(c[2]-d[2]/2,c[2]+d[2]/2),m,lacet)
vers=lambda p,q:math.atan2(-(q[0]-p[0]),-(q[2]-p[2]))
def piece(g,n,p,forme,lacet=0.,T=None):noeud(g,n,p,'piece',f'forme = "{forme}"','StaticBody3D',lacet,T)
DEPART=(2.7,-25.9,69.4);Y=YS_
# --- l'arrivée
g=BL.groupe('TR1_Seuil');noeud(g,'VersLeVide',(3.4,-24.2,75.2),'passage','taille = Vector3(6, 6, 3)\nvers = "vide"\ncode = "gv5"\nentree = "trone"')
O.append(f'[node name="Arrivee_vide" type="Marker3D" parent="."]\ntransform = {tr(*DEPART)}\nmetadata/lacet = 0.300\n')
for s in(-1,1):bloc_(g,'Jambage',(.4+s*2.6,-23.6,62.8),(1.1,5.2,1.4),PALE)
bloc_(g,'Linteau',(.4,-20.4,62.8),(7.2,1.2,1.7),PALE);bloc_(g,'LisereDore',(.4,-25.98,61.7),(4.,.04,.14),DORE)
BL.panneau(g,.2,-25.3,58.4,'Un escalier. Chaque marche est plus haute qu\'une maison. Il n\'a pas été fait pour toi.',5)
# --- l'escalier : chaque marche a sa façon d'être montée
g=BL.groupe('TR2_Escalier')
for j in range(4):noeud(g,f'PierreA{j+1}',(-10.2,0.,45.4),'chute',f'taille = Vector3(3.4, 0.9, 3.4)\nhaut = 8.0\nbas = -38.0\nvitesse = 4.2\ndecalage = {(j/4+.1)%1:.3f}','AnimatableBody3D')
BL.panneau(g,-5.4,Y[1]+.6,47.,'Dans la faille, des pierres tombent sans fin. L\'Ancre en fait une marche.',4)
for x in(3.6,7.7):piece(g,f'Pilier{1 if x<5 else 2}',(x,Y[2],38.0),'trone_pieces/pilier')
BL.panneau(g,5.6,Y[2]+.6,41.,'Deux piliers, à trois mètres l\'un de l\'autre. De mur en mur, on monte.',3.4)
CUA=np.array([9.6,Y[3]+.30,34.6]);CUB=np.array([-2.9,Y[4]+.16,28.0]);d_=(CUB-CUA)/np.linalg.norm(CUB-CUA)          # la cuillère : de la marche du milieu à celle d'au-dessus
zc_=np.cross(d_,[0,1.,0]);zc_/=np.linalg.norm(zc_);yc_=np.cross(zc_,d_);Lc=np.linalg.norm(CUB-CUA);piece(g,'Cuillere',(0,0,0),'trone_pieces/cuillere',T=tr3((d_,yc_,zc_),CUA+d_*(Lc-13.9)))
TAS=np.array([-3.4,Y[3],33.0]);piece(g,'Tasse',TAS,'trone_pieces/tasse',2.2)
BL.panneau(g,3.4,Y[3]+.6,34.6,'Une cuillère. Quatorze mètres. Quelqu\'un l\'a posée là, et n\'est pas revenu la prendre.',4.5)
for j in range(3):noeud(g,f'Porteuse{j+1}',(-9.4,0.,16.4),'porteuse',f'taille = Vector3(2.6, 1.2, 2.6)\nhaut = 27.0\nbas = -16.0\nvitesse = 3.4\ndecalage = {j/3:.3f}','AnimatableBody3D')
BL.panneau(g,-4.6,Y[4]+.6,26.4,'Un anneau d\'or tombe avec sa pierre. L\'Ancre, puis le fil. Et après, il faudra lever la tête.',4.5)
# --- l'arène et son maître
g=BL.groupe('TR3_Arene');piece(g,'Disque',(0,0,0),'trone_pieces/disque')
for k in range(10):piece(g,f'Bord{k+1}',(0,0,0),'trone_pieces/bord',(k+.5)*math.pi/5)
noeud(g,'Geant',(0,0,0),'geant','')
piece('TR3_Arene','Ville',(-34.,-4.,-250.),'trone_pieces/ville');O[-1]=O[-1].replace('forme = ','solide = false\nforme = ')
# --- salles, reprises, objets
O.append('[node name="Salles" type="Node3D" parent="."]\n')
FD=-31.
BL.salle('tr3','Le fond de la tasse',(-6.1,-.7),(Y[3]-.4,Y[3]+2.9),(30.3,35.7),P_(TAS+(0,.6,0)),math.pi,FD,secret=True)
BL.salle('tr4','Derrière sa tête',(3.,12.6),(YN-1.,YN+3.6),(-41.,-33.),P_(NI+(0,.1,0)),0.,FD,secret=True)
BL.salle('tr0','Le seuil du Trône',(-9.,12.),(-31.,-20.4),(50.,80.),DEPART,.3,FD,'Tout ici est à une autre échelle')
BL.salle('tr2','Le Trône du Géant',(-32.,32.),(-31.,46.),(-46.,14.2),(0.,.1,8.4),0.,-7.,'')
BL.salle('tr1','L\'escalier du Géant',(-17.,20.),(-31.,30.),(14.2,64.),(2.,Y[1]+.1,47.6),0.,FD,'Une marche, une idée')
O.append('[node name="Reprises" type="Node3D" parent="."]\n')
def reprise(n,p,q,r=5.):O.append(f'[node name="{n}" type="Marker3D" parent="Reprises"]\ntransform = {tr(*P_(np.array(p,float)+(0,.1,0)))}\nmetadata/lacet = {vers(p,q):.3f}\nmetadata/rayon = {r}\n')
reprise('Seuil',(0.,Y[0],57.),(4.,0,50.),9.)
for i,(x,z) in enumerate(((0.,46.8),(1.,40.2),(3.4,34.4),(-3.6,25.8),(2.,19.6))):reprise(f'Marche{i+1}',(x,Y[i+1],z),(x-1.5,0,z-8.),9.)
reprise('Arene',(0,0,7.4),(0,0,-10.),13.);reprise('Niche',NI,(9.3,0,-20.),4.)
O.append('[node name="Pirates" type="Node3D" parent="."]\n')
O.append('[node name="Objets" type="Node3D" parent="."]\n')
BL.objet('EclatTasse',*P_(TAS+(.6,.5,-.6)),6,'Éclat de mémoire oumé, au fond de la tasse. Il reste un peu de sucre.')
BL.objet('ReserveTrone',*P_(NI+(0,.05,-.6)),0,'Réserve d\'énergie : 20 points de plus, pour toujours. D\'ici, on voit la ville. Elle a l\'air intacte.')
BL.objet('CarnetVingt',6.4,Y[1]+.05,46.4,7,'Un carnet de la Main Noire, trempé : « On est montés à vingt et un. La lieutenante a dit d\'attendre en bas. On a attendu. On a entendu une seule claque. »')
BL.objet('MotTrone',10.6,Y[5]+.05,17.,4,'Un mot oumé, gravé dans la dernière marche : « veiller ». Le même mot sert pour « attendre ».')
# --- habillage
HEX=['#3f4f96','#86395f','#58a082','#e6d6b2']
def extra(ch):
    r=np.random.default_rng(6);import details as De;import vide_pieces_formes as VF;up=np.array([0,1.,0]);X1,Z1=np.array([1.,0,0]),np.array([0,0,1.]);CL,CL2,CL3,OR,NUI='#dccfb4','#c9bb9f','#b7a688','#e0a83c','#3a4a68'
    H_=lambda p:(np.array(p,float),X1,-Z1,up);M_=lambda n:ha.MAILLES.setdefault('fixe_'+n,FO.M());MG=lambda n:ha.MAILLES.setdefault('grand_'+n,FO.M())
    # --- chaque marche : un nez de pierre claire, une frise de cercles sur sa face, des dalles usées
    for i in range(1,6):
        z=ZS_[i];y=Y[i];m=MG('marches_%d'%(i//2))
        for k in range(13):x=XG+.95+k*1.80;FO.bloc(m,(x,y-.17,z+.05),(X1,up,Z1),(.86,.20+.03*(k%2),.42),[CL,CL2,CL3][k%3],FO.PIERRE,.06) if x<15.6 and dens(np.array([[x,y+.7,z-.6]]))[0]<0 else None
        FO.tube(m,[(XG+.2,y-.55,z+.22),(13.6,y-.55,z+.22)],.06,OR,FO.LUEUR,5,False)
        for k in range(5):
            x=-4.6+k*4.1;q=(np.array([x,y-2.75,z+.16]),X1,up,Z1)
            if dens(np.array([[x,y-2.75,z+1.1]]))[0]>0:continue
            for q0,q1,c,kk in((1.15,1.45,CL2,FO.PIERRE),(.86,.95,OR,FO.LUEUR),(.40,.62,NUI,FO.PIERRE),(.0,.18,OR,FO.LUEUR)):FO.anneau(m,q,0,0,q0,q1,.16,c,kk,26)
            for j in range(8):a=j*math.pi/4;FO.bloc(m,FO.pt(q,math.cos(a)*1.02,math.sin(a)*1.02,.05),(X1*math.cos(a)+up*math.sin(a),up*math.cos(a)-X1*math.sin(a),Z1),(.07,.04,.05),NUI,FO.PIERRE,.01)
        for k in range(16):
            x=r.uniform(-6.,11.);zz=r.uniform(z-6.2,z-.9);p=np.array([x,y+.01,zz])
            if dens((p+up*.6)[None])[0]>-.2:continue
            u=np.array([1.,r.normal()*.05,r.normal()*.12]);u/=np.linalg.norm(u);n_=FO.unit(up+r.normal(size=3)*.04);v=np.cross(u,n_);FO.bloc(M_('dalles_%d'%(i//2)),p,(u,n_,v),(r.uniform(.6,1.1),.06,r.uniform(.5,.9)),[CL,CL2,CL3][k%3],FO.PIERRE,.03)
    # --- la vie d'un géant, à son échelle : un bol, des miettes, un bouton tombé, un peigne
    m=MG('vaisselle');q=np.array([9.2,Y[1]+.02,45.6]);FO.tour(m,(q+(0,.35,0),X1,FO.unit((0,.35,-1.)),FO.unit((0,1.,.35))),0,0,[(0,-.1),(1.5,-.05),(1.8,.10),(1.8,.24),(1.6,.18),(0,.10)],HEX[1],FO.PIERRE,24)
    for a in range(4):t=a*math.pi/2+.7;FO.tour(m,(q+(math.cos(t)*.55,.52+.18*math.sin(t),math.sin(t)*.5),X1,FO.unit((0,.35,-1.)),FO.unit((0,1.,.35))),0,0,[(.24,0),(.24,.06),(.12,.02),(0,.02)],NUI,FO.PIERRE,10)
    q=np.array([10.6,Y[4]+.02,25.4]);FO.bloc(m,q+(0,.45,0),(X1,FO.unit((0,1,.2)),FO.unit((0,-.2,1))),(.35,.42,2.9),'#8a6242',FO.MAT,.10)          # le peigne
    for k in range(13):FO.bloc(m,q+(-1.0,.38,-2.7+k*.45),(X1,up,Z1),(.85,.12,.10),'#8a6242',FO.MAT,.04)
    for k in range(9):VF.caillou(m,(r.uniform(4.,11.),Y[3]+.25,r.uniform(30.,35.)),r.uniform(.3,.75),r,['#d9b77e','#c79a5c'][k%2],10)          # des miettes
    # la tasse a débordé il y a mille ans : la tache est restée
    FO.disque(M_('tache'),(TAS+(1.4,.015,.8),X1,-Z1,up),0,0,3.9,'#8d6a55',FO.MAT,26,.0)
    # --- le Trône : le tour du grand rond, les accoudoirs, un drap sur le siège
    m=MG('trone');co=np.array([0,YH,-34.5])
    for k in range(34):
        a=(k+.5)*math.tau/34;d=X1*math.cos(a)+up*math.sin(a);FO.bloc(m,co+d*(RH+.72)+Z1*(.10+.08*(k%2)),(d,np.cross(Z1,d),Z1),(.72+.10*(k%2),(RH+.72)*math.pi/34-.03,.42),[CL,CL2,CL,CL3][k%4],FO.PIERRE,.08)
    for q0,q1,e in((RH-.06,RH+.08,.62),(RH+1.72,RH+1.88,.42),(RH+3.1,RH+3.2,.36)):FO.anneau(m,(co,X1,up,Z1),0,0,q0,q1,e,OR,FO.LUEUR,64)
    for k in range(20):
        a=(k+.5)*math.tau/20;d=X1*math.cos(a)+up*math.sin(a);c=co+d*(RH+2.5)
        if abs(c[0]-9.3)<2.4 and abs(c[1]-YN-1.4)<2.4 or dens((c-Z1*1.)[None])[0]<0:continue
        FO.tour(m,(c+Z1*.16,X1,up,Z1),0,0,[(.44,0),(.44,.20),(.32,.30),(0,.32)],NUI,FO.PIERRE,14);FO.anneau(m,(c+Z1*.50,X1,up,Z1),0,0,.14,.20,.04,OR,FO.LUEUR,12)
    for s in(-1,1):
        for z in np.arange(-32.,-14.,2.6):FO.bloc(m,(s*13.8,-1.52,z),(X1,up,Z1),(3.0,.16,1.22),[CL,CL2][int(z*2)%2],FO.PIERRE,.06)
        for q0,q1,c,kk in((1.7,2.15,CL2,FO.PIERRE),(1.35,1.46,OR,FO.LUEUR),(.65,1.0,NUI,FO.PIERRE),(0,.28,OR,FO.LUEUR)):FO.anneau(m,(np.array([s*13.8,-4.8,-13.5]),X1,up,Z1),0,0,q0,q1,.30,c,kk,30)
        for k in range(4):FO.tube(m,[(s*(6.2+k*2.2),-11.2,-17.3),(s*(6.0+k*2.2),-16.+k*.7,-17.2),(s*(6.3+k*2.1),-21.+k*1.6,-17.4)],[.16,.12,.04],'#5c7a4a',FO.MAT,5,False)
    # des fils d'or, du dossier au vide : ce qui l'attache
    for k in range(9):
        x=-11.+k*2.75
        if abs(x)<6.:continue
        FO.tube(m,FO.pend((x,24.-abs(x)*.5,-34.4),(x*.72,1.5,-27.),2.2,9),.05,OR,FO.LUEUR,4,False)
    # la niche derrière sa tête : un banc, un vase, une fenêtre sur la ville
    m=M_('niche');Q=NI;FO.bloc(m,Q+(1.4,.30,-1.2),(X1,up,Z1),(.8,.30,.55),CL2,FO.PIERRE,.06);FO.tour(m,H_(Q+(-1.6,0,-1.6)),0,0,[(.18,0),(.34,.2),(.38,.5),(.24,.86),(.16,.95),(.22,1.05)],HEX[0],FO.MAT,12)
    for q0,q1,c in((1.0,1.2,HEX[1]),(.5,.7,HEX[2])):FO.anneau(m,H_(Q+(0,.02,.2)),0,0,q0,q1,.015,c,FO.MAT,24)
    # --- les éboulis de la première marche, des galets partout au bord du vide
    for k in range(46):
        i=int(r.integers(0,6));z=r.uniform(ZF+.6 if i==5 else ZS_[i+1]+.5,min(ZS_[i],60.)-.5);x=[-6.2,11.][k%2]+r.uniform(-.8,.8);p=np.array([x,Y[i]+.08,z])
        if dens((p+up*.6)[None])[0]>-.2 or dens((p-up*.5)[None])[0]<0:continue
        for j in range(2):VF.caillou(M_('galets_%d'%(i//2)),p+np.array([r.normal()*.5,0,r.normal()*.5]),r.uniform(.2,.6),r,['#a98468','#8d6a60','#8a7a80'][(j+k)%3],9)
    # des bannières oumées, le long de la gorge
    for k,(x,z,y) in enumerate(((11.4,53.,-12.),(11.6,39.5,-6.),(11.2,25.4,3.6),(-13.,52.,-13.),(-13.2,38.,-5.),(-13.,24.,2.))):
        w=next((q for q in np.arange(-3.,5.,.1) if dens(np.array([[x+math.copysign(q,x),y,z]]))[0]>0),None)
        if w is None:continue
        xx=x+math.copysign(w-.12,x);n_=np.array([-math.copysign(1.,x),0,0]);m=M_('bannieres')
        FO.tube(m,[(xx,y,z-1.3),(xx,y,z+1.3)],.09,'#8a6242',FO.MAT,6)
        P=[(xx+n_[0]*(.10+.10*math.sin(j*1.1)),y-j*.8,0) for j in range(7)]
        for j in range(6):
            a,b=P[j],P[j+1];w0,w1=1.15-.02*j,1.15-.02*(j+1);m.add([(a[0],a[1],z-w0),(a[0],a[1],z+w0),(b[0],b[1],z+w1),(b[0],b[1],z-w1)],n_,HEX[k%3] if j not in(1,4) else HEX[3],FO.MAT,[(0,1,2),(0,2,3),(0,2,1),(0,3,2)])
        FO.anneau(m,(np.array([xx+n_[0]*.26,y-2.4,z]),Z1*-n_[0],up,n_),0,0,.45,.60,.03,OR,FO.LUEUR,20)
    for x,y_,z,f,q,v in LAMPES:
        m=M_('lampes');Rr=mi.SOL(x,y_-.16,z);FO.tour(m,Rr,0,0,[(.10,0),(.15,.06),(.15,.24),(.10,.30)],ha.AMBRE,FO.LUEUR,8);FO.tour(m,Rr,0,0,[(.0,.44),(.20,.30),(.17,.28)],CL2,FO.PIERRE,9)
        h=next((h_ for h_ in np.arange(.2,6.,.1) if dens(np.array([[x,y_+h_,z]]))[0]>0),None)
        if h:FO.tube(m,[(x,y_+.28,z),(x,y_+h,z)],.016,'#c9b791',FO.MAT,3,False)
        else:
            b_=next((h_ for h_ in np.arange(.2,6.,.1) if dens(np.array([[x,y_-h_,z]]))[0]>0),2.6);FO.tour(m,H_((x,y_-b_,z)),0,0,[(.34,0),(.34,.2),(.20,.3),(.16,b_-.34),(.28,b_-.24),(.28,b_-.16),(0,b_-.14)],CL2,FO.PIERRE,10)
    # --- le fond de la tasse : le thé du Géant, jamais fini (outils/recoins.py)
    import recoins as RC;RE=RC.Recoin(dens);MR=lambda n:ha.MAILLES.setdefault('menu_'+n,FO.M());rr=np.random.default_rng(43);TEINT=[HEX[0],HEX[1],HEX[2],HEX[3],'#c78a52']
    m=MR('the');Q=TAS;rin=lambda y:float(np.interp(y,[.62,1.4,2.6,3.42],[2.40,2.66,2.80,2.88]))-.03;bande=lambda y0,y1,c,k:FO.tour(m,H_(Q),0,0,[(rin(y1),y1),(rin(y0),y0)],c,k,34)
    FO.disque(m,H_(Q),0,0,1.75,'#a85a22',FO.MAT,30,.575);FO.anneau(m,H_(Q),0,0,1.70,1.86,.01,'#c98a4a',FO.MAT,30,.58)
    for y0,y1,c,k in((.86,.93,'#a9805a',FO.MAT),(1.16,1.20,'#b8936a',FO.MAT),(1.52,1.55,'#c4a47c',FO.MAT),(1.98,2.03,OR,FO.LUEUR),(2.05,2.42,HEX[0],FO.PIERRE),(2.44,2.49,OR,FO.LUEUR)):bande(y0,y1,c,k)
    for k in range(18):a=k*math.tau/18;d=RC.rond(a,1.);FO.anneau(m,(Q+d*(rin(2.235)-.02)+up*2.235,np.cross(up,-d),up,-d),0,0,.08,.13,.02,[CL,OR][k%2],FO.PIERRE,10)
    def feuille_the(p,a,l,inc,c,c2):          # une feuille de thé, plus grande que Soren, qui se déplie depuis des siècles
        d=FO.unit(RC.rond(a,1.)+up*inc);w=np.cross(up,d);w/=np.linalg.norm(w);n=np.cross(d,w);n=n if n[1]>0 else -n;P=[];F=[]
        for i in range(9):
            t=i/8;b=l*.24*math.sin(math.pi*min(1.,t*.96+.03))**.8;z=l*(.18*math.sin(t*3.0)-.10*t);o=p+d*l*t+n*z;P+=[o-w*b+n*b*.45,o-w*b*.5+n*b*.10,o,o+w*b*.5+n*b*.10,o+w*b+n*b*.45]
        for i in range(8):
            for j in range(4):q=i*5+j;F+=[(q,q+1,q+6),(q,q+6,q+5)]
        m.add(P,n,c,FO.MAT,F);m.add([v-n*.012 for v in P],-n,c2,FO.MAT,F);FO.tube(m,[P[i*5+2]+n*.012 for i in range(9)],[.05]+[.035-.003*i for i in range(8)],c2,FO.MAT,5,False)
        for i in range(2,8):[FO.tube(m,[P[i*5+2]+n*.015,P[min(8,i+1)*5+2+s]+n*.02],.012,c2,FO.MAT,3,False) for s in(-1,1)]
    for k,(a,q,l,inc) in enumerate(((.4,1.2,1.7,.30),(1.7,1.4,1.4,.55),(2.9,1.1,1.9,.22),(4.1,1.5,1.3,.62),(5.3,1.2,1.6,.40),(3.5,.5,1.1,.12))):feuille_the(Q+RC.rond(a+.8,q)+up*.60,a,l,inc,['#5f6b34','#7a5a30','#4f5f36','#8a6a38','#6b5a2c','#5a6a3a'][k],['#3f4a26','#5a4022'][k%2])
    for k,(x,z,e,a) in enumerate(((-1.25,.7,.36,.3),(-.75,1.25,.24,.9),(-1.65,.1,.17,.5),(-.45,.95,.12,.2))):         # le sucre, à demi fondu
        FO.bloc(m,Q+(x,.58+e*.8,z),(FO.unit(RC.rond(a,1.)+up*.12*k),FO.unit(up-RC.rond(a,1.)*.12*k),np.cross(RC.rond(a,1.),up)),(e,e*.86,e),['#f0e8d8','#e6dcc8'][k%2],FO.PIERRE,e*.22)
    for k in range(26):q=Q+RC.rond(k*2.4,.3+1.9*((k*.618)%1));FO.bloc(m,q+up*(.60+.02*(k%2)),(FO.unit(RC.rond(k*1.7,1.)),up,np.cross(RC.rond(k*1.7,1.),up)),(.05+.03*(k%3),.02,.03),['#5a4022','#f0e8d8','#6b5a2c'][k%3],FO.MAT,.008)
    q=Q+RC.rond(5.0,1.75)+up*.60;RE.nid(m,q,.42,rr);[RE.oeuf(m,q+up*.05+RC.rond(k*2.1,.12),.55,'#b8d8d0') for k in range(3)];[RE.plume(m,Q+RC.rond(4.2+k*.4,1.5)+up*.62,k*1.9,.34,['#22303f','#c98a68','#e6d6b2'][k]) for k in range(3)]
    # --- derrière sa tête : ce que ceux de la ville montaient lui porter
    def statue(m,t,r):e=.8;c=['#b9875a','#c9bb9f','#a07a6a'][int(r.integers(3))];FO.bloc(m,t+up*.12*e,(X1,up,Z1),(.11*e,.12*e,.08*e),c,FO.PIERRE,.03);FO.bloc(m,t+up*.31*e,(X1,up,Z1),(.065*e,.075*e,.06*e),c,FO.PIERRE,.025);[FO.tube(m,[t+X1*s*.13*e+up*.20*e,t+X1*s*.17*e+up*.05*e+Z1*.03,t+X1*s*.12*e+Z1*.13*e+up*.03],[.045*e,.04*e,.035*e],c,FO.PIERRE,6) for s in(-1,1)];FO.disque(m,(t+up*.13*e+Z1*.082*e,X1,up,Z1),0,0,.035*e,OR,FO.LUEUR,9)
    pot=lambda m,t,r:RE.pot(m,t,r,.6);tas=lambda m,t,r:RE.tasse(m,t,1.2,TEINT[int(r.integers(5))]);bou=lambda m,t,r:RE.bougie(m,t)
    def fleur(m,p,r):
        RE.pot(m,p,r,1.)
        for k in range(6):q=p+up*.5;t=q+RC.rond(k*1.05,.10+.12*(k%2))+up*r.uniform(.3,.6);FO.tube(m,[q,q*.5+t*.5+up*.06,t],[.014,.012,.008],'#3f7a4a',FO.MAT,4,False);FO.tour(m,H_(t),0,0,[(0,0),(.09,.03),(.07,.07),(0,.05)],['#c86a8a','#e6b84a','#e6d6b2'][k%3],FO.MAT,7)
    guir=lambda m,q,r:[FO.tube(m,[q+up*.1,q-up*.55],.010,'#c9b791',FO.MAT,3,False)]+[FO.tour(m,H_(q-up*(.12+.13*k)),0,0,[(0,0),(.07,.03),(.05,.07),(0,.05)],['#c86a8a','#e6b84a','#5a78b8','#e6d6b2'][k%4],FO.MAT,7) for k in range(4)]
    m=MR('tete');Q=NI;RE.garnir(m,Q,rr,[RE.rayons([statue,tas,statue,bou],1.5,(.5,1.05,1.6),.32,CL2,FO.PIERRE),RE.tenture(HEX[0],HEX[3],OR,.5,1.4,2.2),RE.m_echelle(2.3),RE.rayons([pot,statue,tas],1.4,(.6,1.2),.32,CL2,FO.PIERRE),RE.tenture(HEX[1],HEX[3],OR,.5,1.4,2.2)],[fleur,lambda m,p,r:[bou(m,p+RC.rond(k*1.3,.10+.08*(k%2)),r) for k in range(5)],fleur,lambda m,p,r:RE.coussin(m,p,1.,HEX[1]),lambda m,p,r:RE.panier(m,p,1.1),fleur],[guir]*9,n=11,k1=5.4,ray=.66);RE.nature(m,Q,rr,3.,n_sol=5,n_haut=4,lum=False)
    # --- la galerie d'arrivée : le chemin des offrandes
    r5=np.random.default_rng(53);RO=['#8d6a60','#a98468','#8a7a80'];cail=RE.cailloux(RO);noms=RE.m_gravure(OR,CL2,2.0);tn=lambda c:RE.tenture(c,HEX[3],OR,.62,2.0,3.1)
    bgs=lambda m,p,r:[RE.bougie(m,p+RC.rond(k*1.3,.12+.10*(k%2)),1.2) for k in range(6)];stt=lambda m,p,r:[statue(m,p+RC.rond(k*2.1,.20),r) for k in range(3)]
    m=ha.MAILLES.setdefault('detail_gal_offrandes',FO.M());RE.galerie(m,[ARR[0]+(ARR[1]-ARR[0])*.35]+list(ARR[1:]),r5,[tn(HEX[0]),noms,RE.m_champi('#187a70',1.5),tn(HEX[1]),noms,RE.m_racines],[guir,RE.p_racine,RE.p_touffe,guir],[bgs,fleur,cail,stt,bgs,lambda m,p,r:[RE.tasse(m,p+RC.rond(k*2.1,.17),1.3,TEINT[k]) for k in range(3)],fleur],2.0,.6,1.3,5.)
    v,f,_,_=marching_cubes(D[::2,::2,::2],2.2,spacing=(PAS*2,)*3);v=v+LO;u_,inv=np.unique(f,return_inverse=True);v=v[u_];f=inv.reshape(-1,3)
    v,f=fs.simplify(v.astype('f4'),f.astype('i4'),target_reduction=max(0.,1-6000/len(f)));v=v.astype(float);ha.MAILLES['ombre_canyon']=mo=FO.M();mo.add(v,normale(v),'#000000',FO.MAT,f)
ha.habiller('trone',terre,{'':dict(genre='oume',propre=1,dens=0.)},extra)
# ------------------------------------------------------------------ la scène
S_PLUS=[f'[node name="Nuages" type="MeshInstance3D" parent="."]\ntransform = {tr(0,-29.,0)}\nscript = ExtResource("nuages")\netoile = Vector3({SOLEIL[0]:.3f}, {SOLEIL[1]:.3f}, {SOLEIL[2]:.3f})\n']
for i,(x,y_,z,f,q,v) in enumerate(LAMPES):
    if v:S_PLUS.append(f'[node name="Lampe{i+1}" type="OmniLight3D" parent="."]\ntransform = {tr(x,y_,z)}\nlight_color = Color(1, 0.8, 0.5, 1)\nlight_energy = {1.1*f:.2f}\nomni_range = {q*1.5:.1f}\nomni_attenuation = 1.4\n')
for i,(p,q,fo) in enumerate((((-4.,-16.,40.),2.6,.05),((3.,-8.,30.),2.2,.05),((-6.,-22.,52.),2.8,.05))):
    p0=np.array(p,float);L=(24-p0[1])/SOLEIL[1];S_PLUS.append(f'[node name="Rai{i+1}" type="MeshInstance3D" parent="."]\ntransform = {tr3(base(SOLEIL),p0+SOLEIL*L/2)}\nscript = ExtResource("rai")\nrayon = {q}\nhauteur = {L:.1f}\nforce = {fo}\nteinte = Color(1, 0.90, 0.72, 1)\n')
EXT_PLUS=''.join(f'[ext_resource type="Script" path="res://scripts/{f}.gd" id="{i}"]\n' for i,f in(('chute','bloc_chute'),('porteuse','pierre_anneau'),('piece','piece'),('geant','geant'),('nuages','nuages')))
RACINE='\nvent = -13.0\nmines_attente = 140.0'
v3_=lambda n,c:f'shader_parameter/{n} = Vector3({c[0]}, {c[1]}, {c[2]})\n'
PALETTE=''.join(v3_(n,c) for n,c in dict(strate_a=(.80,.58,.42),strate_b=(.66,.42,.34),strate_c=(.48,.34,.38),strate_d=(.92,.76,.56),terre_a=(.60,.48,.36),terre_b=(.74,.60,.44),neuf_a=(.90,.78,.60),neuf_b=(.80,.64,.48),mousse_a=(.22,.42,.24),mousse_b=(.38,.56,.28),ombre_froide=(.10,.14,.30),ombre_chaude=(.56,.38,.26)).items())
REMPLACE=[('shader_parameter/eau = -100.0\n','shader_parameter/eau = -100.0\n'+PALETTE),('path="res://scripts/canyon.gd"','path="res://scripts/trone.gd"'),('shader = ExtResource("sciel")\n','shader = ExtResource("sciel")\nshader_parameter/ETOILE = Vector3(%.4f, %.4f, %.4f)\n'%tuple(SOLEIL)),
 ('fog_light_color = Color(0.66, 0.76, 0.8, 1)','fog_light_color = Color(0.80, 0.78, 0.76, 1)'),('fog_density = 0.0032','fog_density = 0.0030'),('ambient_light_color = Color(0.56, 0.64, 0.86, 1)','ambient_light_color = Color(0.60, 0.62, 0.86, 1)')]
NOM='Trone'
exec(open('outils/canyon_scene.py').read())
X_=lambda p,s='s':[float(v) for v in p]+([s] if s else [])
ROUTES={'arrivee':[list(DEPART),[X_((.4,Y[0],63.)),X_((0.,Y[0],56.))]],
 'marche1':[(8.6,Y[0]+.1,57.),[X_((8.6,-24.3,52.8)),X_((8.6,-22.6,51.)),X_((8.,Y[1],48.))]],
 'cuillere':[P_((9.9,Y[3]+.1,33.)),[X_(CUA+(0,.3,.0)),X_(CUA+d_*4.+(0,.3,0)),X_(CUA+d_*9.+(0,.3,0)),X_(CUB+(0,.3,0)),X_((-4.,Y[4],26.))]]}
json.dump({k:[list(v[0]),v[1]] for k,v in ROUTES.items()},open('/tmp/trone_routes.json','w'))
json.dump(dict(Y=Y,CUA=P_(CUA),CUB=P_(CUB),TAS=P_(TAS),NI=P_(NI)),open('/tmp/trone_reperes.json','w'))
