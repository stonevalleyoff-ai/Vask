# suite de prise.py : ce qui est construit, l'eau qui court, les roues, le camp des pompistes, puis la scène
import re,blocs as BL,habillage as ha,mises_en_scene as mi,formes as FO
O=BL.O;B=BL.B;tr=BL.tr;PALE,DORE,SOMBRE,COQUE,ROUILLE,FERME=BL.PALE,BL.DORE,BL.SOMBRE,BL.COQUE,BL.ROUILLE,BL.FERME
def sol_(x,z):return np.asarray(x,float)*0-50.
BL.sol=sol_
def terre(x,z):return -50.
P_=lambda p:tuple(round(float(v),3) for v in p)
def noeud(g,n,p,script,plus,genre='Node3D',lacet=0.,T=None):O.append(f'[node name="{n}" type="{genre}" parent="{g}"]\ntransform = {T or tr(*P_(p),lacet)}\nscript = ExtResource("{script}")\n{plus}\n')
def bloc_(g,n,c,d,m,lacet=0.):c=np.array(c,float);B(g,n,(c[0]-d[0]/2,c[0]+d[0]/2),(c[1]-d[1]/2,c[1]+d[1]/2),(c[2]-d[2]/2,c[2]+d[2]/2),m,lacet)
vers=lambda p,q:math.atan2(-(q[0]-p[0]),-(q[2]-p[2]))
def repere(x,y,o):x=np.array(x,float);x/=np.linalg.norm(x);y=np.array(y,float);y-=x*(x@y);y/=np.linalg.norm(y);return tr3((x,y,np.cross(x,y)),o)
def arrivee(n,p,q):O.append(f'[node name="Arrivee_{n}" type="Marker3D" parent="."]\ntransform = {tr(*P_(p))}\nmetadata/lacet = {vers(p,q):.3f}\n')
def porte_(g,c,cap,l=5.2,h=3.5,e=2.1,m=PALE):
    c=np.array(c,float);u=np.array([math.cos(cap),0,-math.sin(cap)])
    for s in(-1,1):bloc_(g,'Jambage',c+u*s*e+(0,h/2-.1,0),(.9,h+.2,1.2),m,cap)
    bloc_(g,'Linteau',c+(0,h+.5,0),(l,1.,1.4),m,cap);bloc_(g,'LisereDore',c+(0,.02,0)+np.array([math.sin(cap),0,math.cos(cap)])*1.2,(3.2,.04,.14),DORE,cap)
DEPART=(-57.4,.15,-3.8)
# --- l'entrée, au bout des bassins de la cité
g=BL.groupe('PE1_Entree');noeud(g,'VersLaCite',(-61.,1.8,-14.6),'passage','taille = Vector3(5, 5, 2.4)\nvers = "cite"\ncode = "ci11"\nentree = "prise"')
arrivee('cite',(-60.,.15,-8.4),(-57.,0,-3.));porte_(g,ARR[1]+(0,0,-1.4),0.)
BL.panneau(g,-50.,.7,-.4,'De l\'eau qui court. L\'aqueduc des Dunes l\'appelle encore, et elle obéit.',4.5)
# --- le collecteur : deux torrents contre soi
g=BL.groupe('PE2_Collecteur');L1=XI[0]-XP-.1;noeud(g,'Torrent1',(XP+L1/2,-.45,0),'cascade',f'taille = Vector3({L1:.2f}, 0.9, 8.1)\ncouche = true\ncourant = 13.0\nvolume = -1.0\nlumiere = Color(0.86, 0.95, 1, 1)','AnimatableBody3D',math.pi)
a_,b2_=np.array([XT,YB,0.]),np.array([XI[1],0.,0.]);u_=(b2_-a_)/np.linalg.norm(b2_-a_);n_u=np.array([-u_[1],u_[0],0.])*-1;L2=np.linalg.norm(b2_-a_)
noeud(g,'Torrent2',(0,0,0),'cascade',f'taille = Vector3({L2:.2f}, 0.9, 8.1)\ncouche = true\ncourant = 13.0\nvolume = -1.0\nlumiere = Color(0.9, 0.96, 1, 1)','AnimatableBody3D',T=repere(u_,n_u,(a_+b2_)/2-n_u*.45))
BL.panneau(g,-46.8,.7,1.8,'Trop de courant pour marcher contre. L\'Ancre en ferait un sol, le temps de courir.',4)
BL.panneau(g,-26.2,.9,0.,'Un îlot. Reprends ton souffle, le canon aussi.',3)
# --- le puits : la chute de la gorge, la grande roue, le manège
g=BL.groupe('PE3_Puits');AW,RW_=245.,8.2;CW=pol(AW,RW_,YB+6.);TW=np.array([-math.sin(AW*RAD),0,-math.cos(AW*RAD)]);lw=(AW+90.)*RAD
eau_=lambda n,p,t,lac,cour=15.,vol=-3.:noeud(g,n,p,'cascade',f'taille = Vector3{t}\ncourant = {cour}\nvolume = {vol}\nlumiere = Color(0.94, 0.97, 1, 1)','AnimatableBody3D',lac)
pg=cb(182.,YB,-1.7);eau_('Gorge',(pg[0],10.1,pg[2]),(.9,14.4,2.),182.*RAD,12.,-6.)
pc=CW+TW*8.0;eau_('ChuteRoue',(pc[0],8.,pc[2]),(1.,78.,2.2),lw)
AM=348.;pm_=pol(AM,8.05,8.);eau_('ChuteManege',pm_,(1.,78.,2.6),AM*RAD)
noeud(g,'Roue',CW,'roue','rayon = 7.0\nnombre = 8\nvitesse = -0.55\nphase = 0.3\nchute = NodePath("../ChuteRoue")',lacet=lw)
noeud(g,'Manege',(0,YD,0),'roue','rayon = 6.2\nnombre = 6\nvitesse = 0.42\ncouchee = true\nchute = NodePath("../ChuteManege")')
BL.panneau(g,*P_(cb(206.,YB+.6,-2.4)),'La roue tourne avec la chute. Fige la chute : la roue attend.',4)
BL.panneau(g,*P_(cb(42.,YD+.6,-2.4)),'Un manège de pierre. Il ne passe prendre personne : il faut sauter.',4)
AF=np.array([-.6,33.0,.6]);noeud(g,'AnneauPuits',AF,'anneau','')
# --- le camp des pompistes
g=BL.groupe('PE4_Pompistes');cp=lambda a,m,h=0.:cb(a,YC+h,m)
bloc_(g,'Caisse',cp(288.,1.6,.6),(1.2,1.2,1.2),SOMBRE,.4);bloc_(g,'Caisse',cp(291.5,2.,.6),(1.2,1.2,1.2),SOMBRE,.1);bloc_(g,'Muret',cp(309.,-2.6,.55),(2.4,1.1,.6),COQUE,(309.+90)*RAD);bloc_(g,'Muret',cp(324.,-1.,.55),(2.2,1.1,.6),COQUE,(324.+60)*RAD)
bloc_(g,'Pompe',cp(306.,2.,1.1),(2.6,2.2,1.6),ROUILLE,(306.+90)*RAD)
BL.panneau(g,*P_(cp(285.,-1.6,.6)),'Ils ont branché une pompe sur l\'eau des Oumé. Elle tousse.',4)
# --- le toboggan : trois torrents en travers, à figer en glissant
g=BL.groupe('PE5_Toboggan')
for i,(p,t,h,n,l_) in enumerate(TORR):
    long_=[8.,15.4,8.][i];mil=[-.6,3.1,-.6][i];up_=np.cross(t,n);up_*=np.sign(up_[1])
    noeud(g,f'Travers{i+1}',(0,0,0),'cascade',f'taille = Vector3({long_}, 0.9, {l_+.3:.2f})\ncouche = true\ncourant = 15.0\nglissante = true\nvolume = -4.0\nlumiere = Color(0.9, 0.96, 1, 1)','AnimatableBody3D',T=repere(n,up_,p+n*mil+up_*(.13-.45)))
noeud(g,'Puisard',PUISARD-(0,6.6,0),'gouffre','taille = Vector3(6, 4, 6)')
porte_(g,cb(147.,YD,2.2),(147.+90)*RAD,5.8,4.2,2.6)
BL.panneau(g,*P_(cb(147.,YD+.6,-1.4)),'Ça glisse, et ça ne s\'arrête plus. Fige l\'eau devant toi, ou saute.',4)
# --- la bouche de l'aqueduc, la noria
g=BL.groupe('PE6_Bouche');noeud(g,'Noria',CN,'noria',f'hauteur = {HN}\necart = 1.75\nnombre = 10\nvitesse = 2.3',lacet=math.atan2(-TN[2],TN[0]))
bloc_(g,'Marche',MONTE*(1,0,1)+(0,YE+.30,0)+pol(207.,2.3,0),(2.4,.6,1.2),PALE,(207.+90)*RAD)
capB=207.*RAD+math.pi/2;porte_(g,pol(208.,34.,YE),capB,6.8,4.4,2.7)
pb=pol(209.,42.,YE);noeud(g,'VersLAqueduc',pb+(0,1.8,0),'passage','taille = Vector3(6, 6, 6)\nvers = "aqueduc"\ncode = "q3"\nentree = "prise"')
arrivee('aqueduc',pol(207.6,34.6,YE+.1),HE)
BL.panneau(g,*P_(pol(207.,30.,YE+.6)),'De l\'autre côté : l\'aqueduc des Dunes. Il sent encore la poussière.',4.5)
BL.panneau(g,*P_(HE+(1.6,.6,-3.6)),'Des seaux qui montent sans fin, depuis mille ans. Personne ne leur a dit d\'arrêter.',4)
# --- salles, reprises, objets
O.append('[node name="Salles" type="Node3D" parent="."]\n')
def boite_salle(c,d,y0,y1):return (float(c[0]-d),float(c[0]+d)),(y0,y1),(float(c[2]-d),float(c[2]+d))
pbv=cb(330.,YS,-.6)
BL.salle('pe6','La loge du vannier',(-58.,XF+1.6),(YV-1.,YV+3.6),(-2.4,5.6),P_(SV+(0,.1,0)),-math.pi/2,-12.,secret=True)
BL.salle('pe7','Le belvédère du puits',(4.5,16.8),(YS-1.,YS+5.),(0.,13.),P_(pbv+(0,.1,0)),vers(pbv,(0,0,0)),-20.,secret=True)
BL.salle('pe8','La poche du courant',*boite_salle(POC,4.,float(POC[1])-1.,float(POC[1])+4.6),P_(POC+(0,.1,0)),0.,-27.,secret=True)
BL.salle('pe0','La vanne',(-65.,XF),(-2.4,8.),(-17.,5.),DEPART,vers(DEPART,(-50.,0,0.)),-9.,'On entend l\'eau. De l\'eau qui court')
BL.salle('pe1','Le collecteur',(XF,-13.),(-16.,11.),(-6.,6.),(-48.,.2,0.),-math.pi/2,-8.5,'À contre-courant, avec l\'Ancre')
BL.salle('pe5','La bouche de l\'aqueduc',(-42.,-13.),(-26.,-14.4),(3.,28.),P_(HE+(0,.1,0)),vers(HE,pol(207.,34.,0)),-30.,'Les Dunes sont au bout')
BL.salle('pe3','Le camp des pompistes',(1.6,17.),(YC-1.2,YC+5.2),(3.4,17.),P_(cp(286.,-1.,.1)),vers(cp(286.,0),cp(320.,0)),-20.,'Le manège est au-dessus')
BL.salle('pe2','Le puits des roues',(-13.,13.),(-9.,50.),(-13.,13.),P_(cb(196.,YB+.1,-2.)),vers(cb(196.,0,-2.),cb(230.,0,-3.)),-20.,'Monte avec les roues')
BL.salle('pe4','Le grand toboggan',(-30.,33.),(-35.,24.),(-31.,31.),P_(cb(147.,YD+.1,1.)),vers(cb(147.,0,1.),pol(147.,20.,0)),-26.5,'Laisse-toi glisser')
O.append('[node name="Reprises" type="Node3D" parent="."]\n')
def reprise(n,p,q,r=5.):O.append(f'[node name="{n}" type="Marker3D" parent="Reprises"]\ntransform = {tr(*P_(np.array(p,float)+(0,.1,0)))}\nmetadata/lacet = {vers(p,q):.3f}\nmetadata/rayon = {r}\n')
reprise('Vanne',(-49.6,.1,0),(-30.,0,0),5.);reprise('Ilot',(-26.4,.25,0),(-10.,0,0),2.6);reprise('Corniche',cb(196.,YB,-2.),cb(228.,YB,-4.),8.);reprise('Camp',cb(292.,YC,-1.6),cb(320.,YC,0.),6.);reprise('CampFond',cb(326.,YC,.6),cb(340.,YC,3.),6.)
reprise('Manege',cb(42.,YD,-1.8),(0,0,0),7.);reprise('Toboggan',cb(146.,YD,-1.6),pol(147.,20.,0),7.);reprise('Belvedere',pbv,(0,0,0),5.);reprise('Loge',SV,(-46.,0,0),4.);reprise('Poche',POC,p,4.5);reprise('Bouche',HE,pol(207.,34.,0),9.);reprise('HautNoria',cb(163.,YN,2.),(0,0,0),6.)
for i,(a,b) in enumerate(RUP):q=sur(a-11.)[0];reprise(f'Glisse{i+1}',q,sur(a)[0],4.)
O.append('[node name="Pirates" type="Node3D" parent="."]\n')
def poste(n,sa,p,k,**o):
    t=f'[node name="{n}" type="Marker3D" parent="Pirates"]\ntransform = {tr(*P_(p),o.get("yaw",0))}\nscript = ExtResource("apparition")\nsalle = "{sa}"\ngenre = "{k}"\n'
    if 'ronde' in o:t+='ronde = PackedVector3Array('+', '.join('%.2f, %.2f, %.2f'%P_(p) for p in o['ronde'])+')\n'
    if o.get('bouclier'):t+='bouclier = true\n'
    if 'qui' in o:t+=f'caractere = "{o["qui"]}"\n'
    if 'fait' in o:t+=f'activite = "{o["fait"]}"\n'
    if 'prev' in o:t+='prevenir = Vector3(%.2f, %.2f, %.2f)\n'%P_(o['prev'])
    O.append(t)
pv=cp(322.,1.,.05)
poste('Pompe1','pe3',cp(306.,-.2,.05),'rodeur',yaw=vers(cp(306.,0.),cp(306.,3.)),qui='bleu',fait='repare');poste('Pompe2','pe3',cp(298.,-1.4,.05),'rodeur',qui='gars',ronde=[cp(296.,-2.2,.05),cp(314.,-2.8,.05),cp(330.,-1.4,.05),cp(316.,.4,.05)],prev=pv);poste('Pompe3','pe3',cp(327.,.8,.05),'rodeur',yaw=vers(cp(327.,0.),cp(300.,0.)),qui='meneur',bouclier=1,fait='garde')
O.append('[node name="Objets" type="Node3D" parent="."]\n')
BL.objet('ReservePuits',*P_(cb(334.,YS+.05,1.4)),0,'Réserve d\'énergie : 20 points de plus, pour toujours. D\'ici, on voit les deux roues à la fois.')
BL.objet('EclatPoche',*P_(POC+(0,.05,0)),6,'Éclat de mémoire oumé. Il suffisait de ne pas résister.')
BL.objet('EclatVannier',*P_(SV+(-1.2,.05,-1.)),6,'Éclat de mémoire oumé. Le vannier l\'avait posé près de son lit.')
BL.objet('CarnetVannier',*P_(SV+(1.4,.05,1.6)),7,'Un registre de pierre, une ligne par jour : « ouvert », « fermé », « ouvert ». La dernière : « ouvert. Je ne redescendrai pas fermer. »')
BL.objet('CarnetPompe',*P_(cp(333.,2.4,.05)),7,'Carnet du pompiste, cahier trois : « On m\'a muté. Même eau, autre bout du tuyau. J\'ai demandé si c\'était une promotion. On m\'a donné un seau. »')
# --- habillage
HEX=['#3f4f96','#86395f','#58a082','#e6d6b2'];BOIS_=['#6b4a32','#8a6242','#5a3d2c','#7a5638']
def extra(ch):
    r=np.random.default_rng(6);import details as De;import vide_pieces_formes as VF;up=np.array([0,1.,0]);X1,Z1=np.array([1.,0,0]),np.array([0,0,1.]);CL,CL2,CL3,OR,NUI='#dccfb4','#c9bb9f','#b7a688','#e0a83c','#3a4a68';AC,NO,CR,ORA,BL_=ha.ACIER,ha.NOIR,ha.CREME,ha.ORANGE,ha.BLEUN
    H_=lambda p:(np.array(p,float),X1,-Z1,up);M_=lambda n:ha.MAILLES.setdefault('fixe_'+n,FO.M());MG=lambda n:ha.MAILLES.setdefault('grand_'+n,FO.M())
    def arceau(m,c,av,ray,y0=-.5,nb=15,ep=.55,l=.55,ton=(CL,CL2),dore=True,rac=.0):
        """un cintre de claveaux autour d'une conduite : c le centre, av la direction du passage"""
        av=FO.unit(np.array(av,float)*(1,0,1));u=np.cross(up,av)
        a0=-math.asin(min(.99,max(-.99,-y0/ray)))
        for k in range(nb):
            t=a0+(math.pi-2*a0)*(k+.5)/nb;d=u*math.cos(t)+up*math.sin(t);q=up*math.cos(t)-u*math.sin(t);FO.bloc(m,c+d*(ray+ep/2-.22),(d,q,av),(ep/2+.10*(k%2),ray*(math.pi-2*a0)/nb/2-.025,l/2),ton[k%2],FO.PIERRE,.06)
        if dore:
            L_=[c+(u*math.cos(t)+up*math.sin(t))*(ray-.26)-av*(l/2+.03) for t in np.linspace(a0,math.pi-a0,nb+4)];FO.tube(m,L_,.055,OR,FO.LUEUR,5,False)
    # --- la conduite : un cintre tous les quatre mètres, des grilles sous l'îlot et au puisard
    for k,x in enumerate(np.arange(-51.6,-14.,3.9)):
        if -47.2<x<-43.:x=-47.4 if x<-45 else -42.6
        arceau(M_('conduite'),np.array([x,float(haut_eau(x))+2.5,0.]),(1,0,0),RC+.10,-2.7,17,.7,.8,(CL,CL2) if k%2 else (CL2,CL3))
    m=M_('conduite')
    for x in(XI[0]-.05,XI[1]+.05):
        for k in range(13):FO.bloc(m,(x,-.35,(k-6)*.62),(X1,up,Z1),(.10,.60,.08),NUI,FO.PIERRE,.03)
        FO.bloc(m,(x,.28,0),(X1,up,Z1),(.20,.10,4.05),CL,FO.PIERRE,.04)
    for k in range(7):
        for j in range(3):FO.bloc(m,(-26.3+(j-1)*1.32,.255,(k-3)*1.12),(X1,up,Z1),(.62,.03,.52),[CL2,CL3,CL][(k+j)%3],FO.PIERRE,.015)
    FO.anneau(m,H_((-26.3,.30,0.)),0,0,1.0,1.1,.03,OR,FO.LUEUR,26)
    for x in(XF,XP):FO.bloc(m,(x,(.14 if x==XF else -.30),0),(X1,up,Z1),(.26,.09,3.9),CL,FO.PIERRE,.04)
    # la grande vanne de l'entrée : un disque de pierre roulé sur le côté, que plus personne ne referme
    q=np.array([-52.3,2.2,3.4]);Rv=(q,Z1*.22+X1*.975,up,np.cross(Z1*.22+X1*.975,up));m=MG('vanne');FO.tour(m,(q-Rv[3]*.35,Rv[1],Rv[2],Rv[3]),0,0,[(0,0),(2.3,0),(2.45,.15),(2.45,.55),(2.3,.7),(0,.7)],CL2,FO.PIERRE,30)
    for s in(-1,1):
        Rs=(q+Rv[3]*s*.37,Rv[1]*s,Rv[2],Rv[3]*s)
        for q0,q1,c,kk in((1.95,2.2,CL,FO.PIERRE),(1.72,1.80,OR,FO.LUEUR),(1.0,1.35,NUI,FO.PIERRE),(.40,.48,OR,FO.LUEUR)):FO.anneau(m,Rs,0,0,q0,q1,.08,c,kk,30)
        for k in range(6):a=k*math.pi/3;FO.bloc(m,FO.pt(Rs,math.cos(a)*1.52,math.sin(a)*1.52,.04),(Rs[1]*math.cos(a)+up*math.sin(a),up*math.cos(a)-Rs[1]*math.sin(a),Rs[3]),(.12,.06,.05),CL,FO.PIERRE,.02)
    # --- la loge du vannier
    m=ha.MAILLES.setdefault('menu_loge',FO.M());Q=SV
    FO.bloc(m,Q+(-1.6,.24,-1.9),(X1,up,Z1),(1.05,.24,.55),CL2,FO.PIERRE,.06);FO.bloc(m,Q+(-1.6,.54,-1.9),(X1,up,Z1),(1.0,.08,.5),HEX[0],FO.MAT,.06);FO.bloc(m,Q+(-2.3,.68,-1.9),(X1,up,Z1),(.24,.10,.36),HEX[3],FO.MAT,.07)
    FO.tour(m,H_(Q+(.6,0,2.2)),0,0,[(.18,0),(.14,.5),(.66,.56),(.70,.64),(0,.66)],BOIS_[1],FO.MAT,14)
    for k in range(3):a=k*2.1+.3;FO.tour(m,H_(Q+(.6+math.cos(a)*.38,.66,2.2+math.sin(a)*.38)),0,0,[(.06,0),(.13,.04),(.15,.10)],['#a4583c',HEX[2],'#c78a52'][k],FO.MAT,9)
    FO.tour(m,H_(Q+(-.5,0,2.1)),0,0,[(.20,0),(.24,.12),(.24,.36),(0,.40)],HEX[1],FO.MAT,10)
    for k in range(3):De.amphores(m,(Q+(2.4-k*.8,0,-2.1),X1,up,Z1),1.,r,{})
    FO.tour(m,H_(Q+(.4,.02,.2)),0,0,[(1.5,0),(1.5,.02),(0,.03)],HEX[1],FO.MAT,22)
    for q0,q1,c in((1.18,1.32,HEX[3]),(.62,.80,HEX[0])):FO.anneau(m,H_(Q+(.4,.045,.2)),0,0,q0,q1,.012,c,FO.MAT,22)
    for k in range(9):          # au mur, le registre : une encoche par jour
        a=math.radians(150+k*9);w=np.array([math.cos(a),0,math.sin(a)]);q=next((k_ for k_ in np.arange(2.,5.,.08) if dens((Q+up*1.5+w*k_)[None])[0]>0),None)
        if q:
            for j in range(3):FO.bloc(m,Q+up*(1.0+j*.42)+w*(q-.03),(np.cross(up,w),up,w),(.20,.15,.05),[CL,CL2,CL3][(j+k)%3],FO.PIERRE,.02);FO.bloc(m,Q+up*(1.0+j*.42)+w*(q-.09),(np.cross(up,w),up,w),(.02,.10,.02),OR if (k*3+j)%7==0 else NUI,FO.LUEUR if (k*3+j)%7==0 else FO.PIERRE,.0)
    import recoins;RE=recoins.Recoin(dens);paroi,panier,touffe=RE.paroi,RE.panier,RE.touffe
    # la loge, suite : ce qu'un homme seul accroche à ses murs en mille jours
    r2=np.random.default_rng(21);HERBE=['#5d7f4a','#8a9a52','#b0894a']
    for a_e in(20.,62.,118.,238.,322.):
        R=paroi(Q,a_e,1.2)
        if R is None:continue
        q,u,_,n=R
        for y in(.0,.55,1.1):
            FO.bloc(m,q+up*y+n*.12,(u,up,n),(.86,.035,.26),BOIS_[1],FO.MAT,.012)
            for s in(-1,1):FO.bloc(m,q+up*(y-.11)+u*s*.62+n*.06,(u,up,n),(.035,.09,.18),BOIS_[2],FO.MAT,.012)
            x=-.70
            while x<.66:
                t=q+up*(y+.035)+u*x+n*.20;g_=int(r2.integers(5))
                if g_==0:e=r2.uniform(.55,.8);FO.tour(m,H_(t),0,0,[(.09*e,0),(.19*e,.12*e),(.20*e,.28*e),(.11*e,.44*e),(.08*e,.48*e),(.12*e,.54*e)],['#a4583c',HEX[2],'#c78a52',HEX[0]][int(r2.integers(4))],FO.MAT,9);x+=.30
                elif g_==1:
                    for j in range(3):FO.tube(m,[t+u*(j%2)*.09+up*(.05+.08*(j//2))-n*.16,t+u*(j%2)*.09+up*(.05+.08*(j//2))+n*.14],.045,['#e6d6b2','#d2bd92'][j%2],FO.MAT,7)
                    x+=.28
                elif g_==2:
                    for j in range(4):FO.bloc(m,t+u*j*.06+up*.13,(u,up,n),(.024,.13-.02*(j%2),.11),[HEX[1],HEX[0],HEX[2],CL][(j+int(y*2))%4],FO.MAT,.01)
                    x+=.32
                elif g_==3:panier(m,t,.42,'#b98f55','#7d5a34');x+=.34
                else:x+=.20
    for a_e,c1,c2_,c3 in((41.,HEX[1],HEX[3],HEX[0]),(92.,HEX[0],HEX[3],OR),(284.,HEX[2],HEX[3],HEX[1])):        # les tentures
        R=paroi(Q,a_e,2.75)
        if R is None:continue
        q,u,_,n=R;q=q+n*.10;FO.tube(m,[q-u*.80,q+u*.80],.035,BOIS_[2],FO.MAT,6);T_=(q-up*.95,u,up,n);FO.plaque(m,T_,0,0,1.36,1.82,c1,FO.MAT,.04)
        for k in range(3):FO.plaque(m,T_,0,.60-k*.60,.92-.12*k,.10,c2_,FO.MAT,.01,.02)
        FO.anneau(m,T_,0,.30,.17,.25,.02,c3,FO.MAT,18,.02);FO.disque(m,T_,0,-.30,.16,c3,FO.MAT,14,.03)
        for k in range(8):FO.tube(m,[q-u*(.62-k*.177)-up*1.86,q-u*(.62-k*.177)-up*2.04],.022,c2_,FO.MAT,4,False)
    for k in range(13):          # au plafond : les herbes qui sèchent, les cordes, les racines
        a=k*2.4+.5;d_=.5+2.3*((k*.618)%1);q=Q+np.array([math.cos(a)*d_,0,math.sin(a)*d_]);y=next((y_ for y_ in np.arange(2.,5.,.05) if dens((q+up*y_)[None])[0]>0),None)
        if y is None:continue
        if k%3==0:FO.tube(m,[q+up*(y+.9)]+[q+up*(y+.1-j*.24)+X1*.05*j*math.sin(j*.9+k)+Z1*.04*j*math.cos(j*.7+k) for j in range(5)],[.15,.12,.09,.06,.035,.006],BOIS_[k%4],FO.MAT,6,False)
        else:l=.25+.35*((k*.37)%1);FO.tube(m,[q+up*(y+.1),q+up*(y-l)],.012,CL3,FO.MAT,3,False);touffe(m,q+up*(y-l),.42,r2,HERBE)
    for a_e,d_,e in((8.,2.5,1.15),(-8.,2.85,.85),(178.,2.7,1.),(262.,2.75,1.2),(274.,2.4,.8)):
        q=Q+np.array([math.cos(a_e*RAD),0,math.sin(a_e*RAD)])*d_
        if dens((q+up*.6)[None])[0]<-.25:panier(m,q,e,['#b98f55','#a4794a'][int(d_*10)%2],'#7d5a34')
    R=paroi(Q,150.,.2)
    if R is not None:            # les clés des vannes, plus hautes que lui
        q,u,_,n=R
        for k in range(3):
            b=q+n*(.52-.05*k)+u*(k-1)*.42-up*.2;h_=b+up*(1.75-.18*k)-n*.42;FO.tube(m,[b,h_],.045,['#8f7a55','#6c6a72',BOIS_[1]][k],FO.PIERRE,7);w_=FO.unit(h_-b);FO.anneau(m,(h_+w_*.18,u,w_,np.cross(u,w_)),0,0,.13,.22,.06,[OR,CL,OR][k],FO.PIERRE,14)
    q=Q+np.array([1.9,0,-.4])       # la maquette du réseau : la rivière, les roues, le fil d'or qui va jusqu'aux Dunes
    FO.tour(m,H_(q),0,0,[(.55,0),(.62,.08),(.50,.18),(.50,.46),(.70,.56),(.74,.66),(.0,.68)],CL2,FO.PIERRE,18);FO.anneau(m,H_(q+up*.68),0,0,.60,.66,.03,OR,FO.LUEUR,24)
    FO.tube(m,[q+up*.70+X1*x_+Z1*z_ for x_,z_ in((-.5,-.2),(-.25,-.05),(-.05,-.18),(.18,.02),(.30,.25),(.12,.42))],.028,'#7fd8e8',FO.LUEUR,5);FO.roue(m,(q+up*.86-X1*.12,X1,up,Z1),0,0,.15,8,.05,CL,FO.PIERRE);FO.roue(m,H_(q+up*.74+X1*.22+Z1*.05),0,0,.13,6,.05,OR,FO.PIERRE)
    for k in range(6):FO.bloc(m,q+up*(.72+.03*(k%3))+X1*(.36*math.cos(k*1.05+2.2))+Z1*(.36*math.sin(k*1.05+2.2)),(X1,up,Z1),(.05,.05+.03*(k%3),.05),[CL,CL3][k%2],FO.PIERRE,.01)
    # --- le puits : la margelle, l'axe des roues, la colonne du manège
    m=MG('puits')
    FO.tour(m,H_((0,-34.,0)),0,0,[(3.4,0),(3.0,2.),(1.9,6.),(1.65,20.),(1.65,48.),(2.2,49.),(2.2,49.8),(1.7,50.6),(1.7,51.4)],CL2,FO.PIERRE,22)
    for y in np.arange(-22.,16.,5.4):FO.tour(m,H_((0,y,0)),0,0,[(1.66,-.1),(2.0,.05),(2.0,.55),(1.66,.7)],CL,FO.PIERRE,22);FO.anneau(m,H_((0,y+.35,0)),0,0,1.98,2.06,.16,OR,FO.LUEUR,22)
    for k in range(40):
        y=-20.+k*.95
        if y>16.6:break
        a=k*.62;d=np.array([math.cos(a),0,math.sin(a)]);FO.bloc(m,d*1.68+up*y,(np.cross(up,d),up,d),(.20,.24,.05),NUI,FO.PIERRE,.03)
    dW=pol(AW,1.,0);FO.tour(m,(CW+dW*1.6,TW,up,dW),0,0,[(0,0),(.7,0),(.7,.2),(.5,.3),(.5,3.2),(.9,3.6),(1.2,4.4)],CL2,FO.PIERRE,16);FO.tour(m,(CW-dW*1.6,TW,up,-dW),0,0,[(.7,0),(.7,.25),(.4,.4),(0,.5)],OR,FO.LUEUR,14)
    for s in(-1,1):FO.tube(m,[CW+dW*4.+TW*s*.3,CW+dW*3.6+TW*s*2.0-up*1.6,CW+dW*5.4+TW*s*3.0-up*3.6],[.34,.30,.22],CL3,FO.PIERRE,8)
    # la gorge : un masque de pierre, l'eau lui sort de la bouche
    pgo=cb(182.,YG+.1,-.3);dg=-pol(182.,1.,0);tg=np.cross(up,dg);Rg=(pgo,tg,up,dg)
    for k in range(17):a=k*math.tau/17;d=tg*math.cos(a)+up*math.sin(a);FO.bloc(m,pgo+d*1.55,(d,up*math.cos(a)-tg*math.sin(a),dg),(.34+.12*(k%2),.27,.42),[CL,CL2][k%2],FO.PIERRE,.06)
    FO.anneau(m,(pgo+dg*.44,tg,up,dg),0,0,1.12,1.22,.10,OR,FO.LUEUR,24)
    for s in(-1,1):FO.tour(m,(pgo+tg*s*1.5+up*2.1+dg*.1,tg,up,dg),0,0,[(.62,0),(.60,.2),(.42,.34),(0,.40)],CL,FO.PIERRE,16);FO.tour(m,(pgo+tg*s*1.5+up*2.1+dg*.48,tg,up,dg),0,0,[(.24,0),(.20,.06),(0,.10)],OR,FO.LUEUR,12)
    FO.bloc(m,pgo+up*3.1+dg*.05,(tg,up,dg),(2.3,.20,.40),CL2,FO.PIERRE,.06)
    # la bouche de la conduite, sur le puits, et des arches au-dessus de chaque corniche
    arceau(m,np.array([-12.9,5.4,0.]),(1,0,0),RC+.35,-2.6,23,1.1,1.0)
    for a,y,ra in((300.,YC,2.2),(318.,YC,2.2),(34.,YD,1.9),(50.,YD,1.9),(135.,YD,1.9),(157.,YB,1.9),(330.,YS,1.8)):
        w=next((q for q in np.arange(0.,6.,.1) if dens(cb(a,y+1.6,q)[None])[0]>0),None)
        if w is None or w>5.:continue
        c=cb(a,y+1.7,w-.1);d=-pol(a,1.,0);u=np.cross(up,d);mm=M_('arches')
        for k in range(11):t=math.pi*(k+.5)/11;e=u*math.cos(t)+up*math.sin(t);FO.bloc(mm,c+e*ra*.72,(e,up*math.cos(t)-u*math.sin(t),d),(.22,ra*.095,.16),[CL,CL2][k%2],FO.PIERRE,.04)
        for s in(-1,1):FO.bloc(mm,c+u*s*ra*.72-up*.85,(u,up,d),(.20,.85,.16),CL2,FO.PIERRE,.04)
        Rm=(c+d*.06+up*.1,u,up,d)
        for q0,q1,cc,kk in((.62,.70,OR,FO.LUEUR),(.30,.48,CL3,FO.PIERRE),(.12,.18,OR,FO.LUEUR)):FO.anneau(mm,Rm,0,0,q0*ra*.8,q1*ra*.8,.10,cc,kk,22)
    # --- le toboggan : des cintres, serrés aux virages, et un bord de pierre à chaque cassure
    for i,d_ in enumerate(np.arange(3.,LT-8.,8.6)):
        if any(a-1.6<d_<b+1.6 for a,b in RUP):continue
        p,t,h,n=sur(d_);arceau(M_('tobo_%d'%(i//5)),p+(0,2.2,0),h,2.95,-2.0,15,.6,.6,(CL,CL2) if i%2 else (CL2,CL3))
    for i,(a,b) in enumerate(RUP):
        for d_ in(a-.1,b+.1):
            p,t,h,n=sur(d_);m=M_('tobo_%d'%(i+1))
            for k in range(7):FO.bloc(m,p+n*(k-3)*.74-up*.16,(n,up,h),(.34,.20,.20),[CL,CL2][k%2],FO.PIERRE,.04)
    # aux murs du toboggan : une frise de disques gravés, reliés par un filet d'or, et des racines qui percent la voûte
    for s in(-1,1):
        L_=[]
        for i,d_ in enumerate(np.arange(1.6,LT-9.,2.15)):
            p,t,h,n=sur(d_);w=n*s;q=next((k_ for k_ in np.arange(1.8,4.2,.08) if dens((p+up*1.9+w*k_)[None])[0]>0),None)
            if q is None or any(a-1.<d_<b+1. for a,b in RUP):
                if len(L_)>1:FO.tube(M_('tobo_%d'%min(3,int(d_//43))),L_,.045,OR,FO.LUEUR,5,False)
                L_=[];continue
            c=p+up*1.9+w*(q-.06);L_.append(c-w*.04);m=M_('tobo_%d'%int(d_//43));Rw=(c,h*s,up,-w);e=[.58,.34,.44,.30][i%4]
            FO.tour(m,Rw,0,0,[(e,-.08),(e,.06),(e*.86,.10),(e*.80,.05),(e*.40,.05),(e*.34,.12),(0,.14)],[CL2,CL3,HEX[2],CL][i%4],FO.PIERRE,14)
            if i%2==0:FO.anneau(m,(c-w*.06,h*s,up,-w),0,0,e*.52,e*.62,.03,OR,FO.LUEUR,14)
        if len(L_)>1:FO.tube(M_('tobo_2'),L_,.045,OR,FO.LUEUR,5,False)
    for i in range(46):
        d_=r.uniform(3.,LT-9.);p,t,h,n=sur(d_);q=p+n*r.uniform(-2.2,2.2);y=next((k_ for k_ in np.arange(2.,8.,.1) if dens((q+up*k_)[None])[0]>0),None)
        if y is None:continue
        L=r.uniform(.8,2.0);P=[q+up*(y+.2)]+[q+up*(y-L*j/4)+n*math.sin(j*1.3+i)*.16*j+h*r.normal()*.10*j for j in range(1,5)]
        FO.tube(M_('tobo_%d'%int(d_//43)),P,[.13,.11,.08,.05,.01],BOIS_[i%4],FO.MAT,5,False)
    # --- la poche : tout ce que le courant a emporté depuis mille ans
    m=ha.MAILLES.setdefault('menu_poche',FO.M());Q=POC
    for k in range(34):
        a=r.uniform(0,6.28);q=Q+np.array([math.cos(a),0,math.sin(a)])*r.uniform(2.0,3.8)+up*.05
        if dens((q+up*.5)[None])[0]>-.2 or np.linalg.norm((q-SORT[1])*(1,0,1))<2.2:continue
        u=np.array([math.cos(a*3),.18*r.normal(),math.sin(a*3)]);u/=np.linalg.norm(u);v=FO.unit(np.cross(up,u));w_=np.cross(u,v)
        if k%5==0:FO.tour(m,(q+up*.25,v,w_,u),0,0,[(.14,-.5),(.30,-.3),(.34,0),(.20,.36),(.13,.46),(.19,.56)],['#a4583c',HEX[0],HEX[2],'#c78a52'][k//5%4],FO.MAT,10)
        elif k%5==1:FO.bloc(m,q+up*.10,(u,-w_ if w_[1]<0 else w_,v),(r.uniform(.6,1.1),.05,.12),BOIS_[k%4],FO.MAT,.02)
        elif k%5==2:FO.anneau(m,(q+up*.5,u,FO.unit(up+v*.4),FO.unit(np.cross(u,up+v*.4))),0,0,.40,.52,.09,BOIS_[1],FO.MAT,14)
        else:VF.caillou(m,q+up*.05,r.uniform(.18,.42),r,['#7f7f86','#6a7f86','#93857a'][k%3],9)
    # sur les murs et au plafond : ce qui a poussé là, et ce que le courant y a planté
    r3=np.random.default_rng(33)
    for k in range(22):
        R=paroi(Q,k*360./22+r3.uniform(-5,5),[.9,2.1,1.5,2.9][k%4],1.5,5.4)
        if R is None:continue
        q,u,_,n=R
        if k%4==0:RE.etageres(m,q,n,1.6)
        elif k%4==1:
            RE.cristaux(m,q,n,r3)
        elif k%4==2:RE.racines(m,q,n,r3)
        else:RE.etageres(m,q+up*.3,n,1.2,'#26784a');touffe(m,q-up*.15+n*.12,.8,r3,['#2f7a52','#4f9a5c','#3a6f58'],7)
    for k in range(26):
        a=k*2.4;d_=.4+3.5*((k*.618)%1);q=Q+np.array([math.cos(a)*d_,0,math.sin(a)*d_]);y=next((y_ for y_ in np.arange(2.2,7.,.05) if dens((q+up*y_)[None])[0]>0),None)
        if y is None or np.linalg.norm((q-SORT[1])*(1,0,1))<2.2 or np.linalg.norm((q-Q)*(1,0,1))<.9:continue
        if k%3==0:RE.stalactite(m,q,y,r3.uniform(.5,1.2),['#5d6f80','#6a7f86'][k%2])
        elif k%3==1:touffe(m,q+up*(y+.05),r3.uniform(.9,1.7),r3,['#2f7a52','#4f9a5c','#3a6f58'],6)
        else:RE.racine_plafond(m,q,y,k)
    for k in range(15):             # au sol : le limon, la mousse, des champignons, des cailloux ronds
        a=k*2.4+1.;d_=1.3+2.6*((k*.618)%1);q=Q+np.array([math.cos(a)*d_,0,math.sin(a)*d_])
        if dens((q+up*.5)[None])[0]>-.3 or np.linalg.norm((q-SORT[1])*(1,0,1))<1.8:continue
        FO.tache(m,H_(q+up*.012),0,0,[.75,.55,.95][k%3],['#6b5540','#3f8a5a','#5a4a3c'][k%3],r3,FO.MAT,14,.02+.004*k)
        if k%3==1:
            RE.champi(m,q,r3)
        elif k%3==2:
            for j in range(4):VF.caillou(m,q+np.array([r3.normal()*.4,.06,r3.normal()*.4]),r3.uniform(.12,.34),r3,['#7f7f86','#6a7f86','#93857a','#5d6f80'][j],9)
    for a_e in(35.,200.,300.):      # de vieux troncs échoués, une roue à aubes cassée en deux
        R=paroi(Q,a_e,2.0,1.5,5.4)
        if R is None:continue
        q,u,_,n=R;b_=q+n*1.7-up*1.95+u*.5;FO.tube(m,[b_,b_*.5+q*.5+up*.1+u*.15,q+up*.35-n*.1],[.24,.20,.13],BOIS_[int(a_e)%4],FO.MAT,9)
        for j in range(3):t=b_+(q-b_)*(.3+.22*j);FO.tube(m,[t,t+u*(.35-.7*(j%2))+up*.35,t+u*(.5-1.*(j%2))+up*.7],[.07,.05,.01],BOIS_[2],FO.MAT,5,False)
    R=paroi(Q,250.,1.3,1.5,5.4)
    if R is not None:
        q,u,_,n=R;Rr=(q+n*.35,FO.unit(u+up*.25),FO.unit(up-u*.25),n);FO.anneau(m,Rr,0,0,1.02,1.26,.16,CL2,FO.PIERRE,24);FO.anneau(m,Rr,0,0,.92,.99,.19,OR,FO.LUEUR,24);FO.anneau(m,Rr,0,0,.18,.34,.24,NUI,FO.PIERRE,14)
        for k in range(5):a=k*math.tau/6;d=Rr[1]*math.cos(a)+Rr[2]*math.sin(a);FO.bloc(m,Rr[0]+d*.66+n*.08,(d,np.cross(n,d),n),(.34,.06,.05),CL,FO.PIERRE,.02)
    # --- la salle du bas : une coupole, des colonnes, une mosaïque, le grand cercle de la bouche
    m=M_('bouche')
    for k in range(9):
        a=k*40.+12.;p=HE+np.array([math.cos(a*RAD)*6.4,0,-math.sin(a*RAD)*6.4])
        if dens((p+up*1.4)[None])[0]>-.5 or np.linalg.norm((p-MONTE)*(1,0,1))<3.6 or np.linalg.norm((p-pol(207.,32.,YE))*(1,0,1))<3.4 or np.linalg.norm((p-pol(217.,23.8,YE))*(1,0,1))<3.4:continue
        FO.tour(m,H_(p),0,0,[(.62,0),(.62,.25),(.44,.4),(.36,2.4),(.40,4.2),(.66,4.6),(.66,4.95)],CL2,FO.PIERRE,14);FO.anneau(m,H_(p+up*.62),0,0,.42,.50,.10,OR,FO.LUEUR,14);FO.anneau(m,H_(p+up*4.1),0,0,.40,.48,.10,OR,FO.LUEUR,14)
    for q0,q1,c,kk,e in((4.6,5.2,CL2,FO.PIERRE,.03),(4.2,4.32,OR,FO.LUEUR,.035),(2.6,3.3,NUI,FO.PIERRE,.03),(1.5,1.62,OR,FO.LUEUR,.035),(.0,.8,CL,FO.PIERRE,.03)):FO.anneau(m,H_(HE+up*.01),0,0,q0,q1,e,c,kk,40)
    for k in range(20):a=k*math.tau/20;d=np.array([math.cos(a),0,math.sin(a)]);FO.bloc(m,HE+d*3.75+up*.02,(d,up,np.cross(d,up)),(.34,.03,.40),[CL,HEX[2],CL2,HEX[0]][k%4],FO.PIERRE,.01)
    pb_=pol(207.6,31.9,YE);d=FO.unit(pol(207.6,1.,0));arceau(m,pb_+(0,2.35,0),d,3.05,-2.3,21,1.0,1.0);arceau(m,pol(209.,38.,YE)+(0,2.2,0),pol(209.,1.,0),2.7,-2.2,17,.7,.7,(CL2,CL3))
    # --- le camp des pompistes : la machine, ses tuyaux qui plongent dans le puits, les couvertures
    m=MG('pompe');c=cp(306.,2.,0.);d=-pol(306.,1.,0);u=np.cross(up,d);Rp=(c+up*1.1,u,up,d)
    FO.tour(m,(c+u*1.7+up*.1,u,d,up),0,0,[(.0,0),(.62,0),(.70,.2),(.70,1.7),(.52,2.1),(.0,2.25)],ORA,FO.PEINT,14);FO.tour(m,(c-u*1.7+up*.1,u,d,up),0,0,[(.0,0),(.50,0),(.55,.15),(.55,1.2),(.0,1.45)],BL_,FO.PEINT,12)
    FO.roue(m,FO.dep(Rp,0,.35,.84),0,0,.62,12,.14,AC,FO.NU);FO.tour(m,FO.dep(Rp,0,.35,.9),0,0,[(.18,0),(.18,.2),(0,.24)],NO,FO.NU,10)
    for s in(-1,1):
        q=cb(306.+s*5,YC,-4.5);FO.tube(m,[c+u*s*1.7+up*1.6,c+u*s*1.9+up*2.2+d*1.,c+u*s*2.+up*.5+d*2.6,q+up*.35,q+d*.7-up*.6,q+d*.6-up*7.,q+d*.5-up*15.],[.17]*6+[.15],[NO,'#5a4636'][s>0],FO.MAT,7,False)
    De.cadrans(m,(Rp[0]+d*.82+up*.2-u*.8,u,up,d),1.,r,{});FO.main_noire(m,FO.dep(Rp,.86,.1,.82),0,0,.6,CR)
    Q=cp(320.,3.,0.);du=pol(320.,1.,0);tu=np.cross(up,du);mi.bache(m,[Q-tu*2.2+up*2.5-du*2.6,Q+tu*2.2+up*2.4-du*2.6,Q+tu*2.3+up*3.3+du*.6,Q-tu*2.3+up*3.4+du*.6],ORA,r)
    for s in(-1,1):mi.mat(m,Q+tu*s*2.1-du*2.6,Q+tu*s*2.1-du*2.6+up*2.45)
    mi.feu(m,*P_(cp(316.,.6)),r);mi.ampoules(m,cp(286.,0.,3.4),cp(330.,0.,3.6),.8,r,9);mi.fanions(m,cp(289.,-3.4,3.3),cp(312.,-3.6,3.6),.6,r,9);mi.banniere(m,cp(296.,2.6,4.),(-math.sin(296*RAD),0,-math.cos(296*RAD)),1.7,2.9,BL_,r)
    md=ha.MAILLES.setdefault('detail_pompe',FO.M())
    for i,(a,mm) in enumerate(((284.,2.4),(294.5,2.7),(312.,2.9),(334.,2.6))):q=cp(a,mm);dd=-pol(a,1.,0);[De.bidons,De.caissettes,De.ferraille,De.caissettes][i](md,(q,np.cross(up,dd),up,dd),2.2,r,{})
    # --- partout au bord de l'eau : des galets, des dalles, des pots
    for a0,a1,y,b_ in((152.,208.,YB,-3.6),(24.,58.,YD,-3.6),(128.,162.,YD,-3.6),(314.,346.,YS,-2.6),(283.,336.,YC,-3.8)):
        for k in range(13):
            a=r.uniform(a0,a1);p=cb(a,y,(1.3 if k%3 else b_)+r.uniform(-.4,.4));m=M_('bords')
            if dens((p+up*.8)[None])[0]>-.3 or dens((p-up*.4)[None])[0]<0:continue
            if k%4==0:e=r.uniform(.6,1.1);FO.tour(m,H_(p),0,0,[(.18*e,0),(.34*e,.2*e),(.38*e,.5*e),(.24*e,.86*e),(.16*e,.95*e),(.22*e,1.05*e)],['#a4583c',HEX[2],'#c78a52',HEX[0]][k//4%4],FO.MAT,9)
            else:
                for j in range(3):VF.caillou(m,p+np.array([r.normal()*.45,.08,r.normal()*.45]),r.uniform(.14,.40),r,['#a98468','#8d6a60','#6f6a78'][j],9)
    for k in range(60):
        d_=r.uniform(4.,LT-4.);p,t,h,n=sur(d_);s=1 if k%2 else -1
        if any(a-2<d_<b+2 for a,b in RUP):continue
        q=p+n*s*r.uniform(2.0,2.35);VF.caillou(M_('bords_tobo_%d'%int(d_//32)),q+up*.05,r.uniform(.18,.46),r,['#7f7f86','#6a7f86','#93857a'][k%3],9)
    for k in range(26):x=r.uniform(-57.,-13.);s=1 if k%2 else -1;q=np.array([x,float(haut_eau(x))+.0,s*3.85]);VF.caillou(M_('bords_conduite'),q,r.uniform(.25,.6),r,['#93857a','#7f7f86'][k%2],9) if not XF-1.<x<XP+1. else None
    # --- les galeries : la pierre transpire, tout pousse
    r5=np.random.default_rng(52);RO=['#8d7a86','#7a6a78','#93857a'];cail=RE.cailloux(RO);noms=RE.m_gravure(OR,CL2,1.65);cha=RE.m_champi('#187a70',1.3);chb=RE.m_champi('#26784a',1.7)
    def filet_eau(m,R,r):          # un joint qui fuit : l'eau court le long du mur
        for k in range(3):x=(k-1)*.32;y1=r.uniform(1.9,2.7);FO.tube(m,[FO.pt(R,x,y1,.02),FO.pt(R,x+.05,y1*.6,.05),FO.pt(R,x-.04,.35,.05),FO.pt(R,x+.02,.0,.16)],[.03,.045,.05,.02],['#7fc4d8','#a8dce4','#5aa8c4'][k],FO.MAT,5,False)
        FO.tache(m,H_(FO.pt(R,0,.02,.45)),0,0,.62,'#3f7f96',r,FO.MAT,12,.006)
    def conduite(m,R,r):           # une conduite de pierre, à hauteur d'épaule
        FO.tube(m,[FO.pt(R,-1.,2.15,.16),FO.pt(R,1.,2.15,.16)],.15,CL2,FO.PIERRE,9);[FO.anneau(m,(FO.pt(R,x,2.15,.16),R[3],up,R[1]),0,0,.15,.20,.10,c,k,12) for x,c,k in((-.8,CL,FO.PIERRE),(0.,OR,FO.LUEUR),(.8,CL,FO.PIERRE))]
    m=ha.MAILLES.setdefault('detail_gal_entree',FO.M());RE.galerie(m,ARR,r5,[cha,conduite,filet_eau,conduite,noms,chb,conduite,RE.m_racines],[RE.p_touffe,RE.p_racine,RE.p_pierre('#7a6a78')],[RE.champi,cail,cail,lambda m,p,r:RE.pot(m,p,r,1.),RE.champi],1.7,1.)
    m=ha.MAILLES.setdefault('detail_gal_manege',FO.M());RE.galerie(m,GH[1:-1],r5,[cha,RE.m_fleche(),RE.m_racines,filet_eau,noms,chb],[RE.p_touffe,RE.p_racine],[cail,RE.champi,None,lambda m,p,r:RE.caisse(m,p,.3,.8)],2.0,1.)
    m=ha.MAILLES.setdefault('detail_gal_noria',FO.M());RE.galerie(m,GN,r5,[filet_eau,cha,noms,chb],[RE.p_touffe,RE.p_racine,RE.p_pierre('#5d6f80')],[RE.champi,cail,None],2.0,1.4)
    # les lampes
    for x,y_,z,f,q,v,k_ in LAMPES:
        m=M_('lampes');Rr=mi.SOL(x,y_-.16,z);FO.tour(m,Rr,0,0,[(.10,0),(.15,.06),(.15,.24),(.10,.30)],['#ffcf73','#8ff0df'][k_],FO.LUEUR,8);FO.tour(m,Rr,0,0,[(.0,.44),(.20,.30),(.17,.28)],CL2,FO.PIERRE,9);FO.tour(m,Rr,0,0,[(.17,.02),(.14,-.05),(.0,-.10)],CL2,FO.PIERRE,9)
        h=next((h_ for h_ in np.arange(.2,7.,.1) if dens(np.array([[x,y_+h_,z]]))[0]>0),1.);FO.tube(m,[(x,y_+.28,z),(x,y_+h,z)],.016,'#c9b791',FO.MAT,3,False)
    v,f,_,_=marching_cubes(D[::2,::2,::2],2.2,spacing=(PAS*2,)*3);v=v+LO;u_,inv=np.unique(f,return_inverse=True);v=v[u_];f=inv.reshape(-1,3)
    v,f=fs.simplify(v.astype('f4'),f.astype('i4'),target_reduction=max(0.,1-6000/len(f)));v=v.astype(float);ha.MAILLES['ombre_canyon']=mo=FO.M();mo.add(v,normale(v),'#000000',FO.MAT,f)
ha.habiller('prise',terre,{'PE4':dict(genre='pirate',propre=.6,dens=.6),'':dict(genre='oume',propre=1,dens=0.)},extra)
# ------------------------------------------------------------------ la scène
S_PLUS=[]
for i,(y,f,s_,c,k) in enumerate(((-10.,.5,.5,(.32,.60,.62),(.12,.34,.42)),(-14.,.8,.36,(.18,.42,.48),(.07,.20,.30)),(-18.,1.,.10,(.08,.22,.30),(.04,.12,.2)),(-22.,1.,.0,(.04,.12,.19),(.03,.09,.15)))):
    S_PLUS.append(f'[node name="Brume{i+1}" type="MeshInstance3D" parent="."]\ntransform = {tr(0,y,0)}\nscript = ExtResource("brume")\nrayon = 15.0\nforce = {f}\nseuil = {s_}\nclair = Vector3{c}\ncreux = Vector3{k}\n')
for i,(x,y_,z,f,q,v,k) in enumerate(LAMPES):
    if v:S_PLUS.append(f'[node name="Lampe{i+1}" type="OmniLight3D" parent="."]\ntransform = {tr(x,y_,z)}\nlight_color = {["Color(1, 0.8, 0.5, 1)","Color(0.5, 0.95, 0.88, 1)"][k]}\nlight_energy = {1.2*f:.2f}\nomni_range = {q*1.5:.1f}\nomni_attenuation = 1.4\n')
for i,(p,q,fo) in enumerate((((-1.,6.,3.),2.6,.10),((4.,10.,7.),2.0,.07),((-7.,3.,2.),1.8,.06))):
    p0=np.array(p,float);L=(50-p0[1])/SOLEIL[1];S_PLUS.append(f'[node name="Rai{i+1}" type="MeshInstance3D" parent="."]\ntransform = {tr3(base(SOLEIL),p0+SOLEIL*L/2)}\nscript = ExtResource("rai")\nrayon = {q}\nhauteur = {L:.1f}\nforce = {fo}\nteinte = Color(1, 0.94, 0.80, 1)\n')
EXT_PLUS=''.join(f'[ext_resource type="Script" path="res://scripts/{f}.gd" id="{i}"]\n' for i,f in(('cascade','cascade_vive'),('roue','roue_vive'),('noria','noria'),('gouffre','gouffre'),('brume','brume'),('anneau','anneau')))
RACINE='\nvent = -30.0\nmines_attente = 160.0'
v3_=lambda n,c:f'shader_parameter/{n} = Vector3({c[0]}, {c[1]}, {c[2]})\n'
PALETTE=''.join(v3_(n,c) for n,c in dict(strate_a=(.72,.50,.36),strate_b=(.58,.38,.32),strate_c=(.44,.32,.36),strate_d=(.86,.70,.50),terre_a=(.50,.42,.36),terre_b=(.62,.52,.42),neuf_a=(.86,.76,.62),neuf_b=(.74,.62,.50),mousse_a=(.13,.36,.25),mousse_b=(.27,.52,.30),ombre_froide=(.09,.16,.28),ombre_chaude=(.46,.36,.28)).items())+'shader_parameter/bascule = -3.0\n'+v3_('teinte_bas',(.62,1.08,1.18))
REMPLACE=[('shader_parameter/eau = -100.0\n','shader_parameter/eau = -100.0\n'+PALETTE),('path="res://scripts/canyon.gd"','path="res://scripts/prise.gd"'),('shader = ExtResource("sciel")\n','shader = ExtResource("sciel")\nshader_parameter/ETOILE = Vector3(%.4f, %.4f, %.4f)\n'%tuple(SOLEIL)),
 ('fog_light_color = Color(0.66, 0.76, 0.8, 1)','fog_light_color = Color(0.34, 0.54, 0.58, 1)'),('fog_density = 0.0032','fog_density = 0.0050'),('ambient_light_color = Color(0.56, 0.64, 0.86, 1)','ambient_light_color = Color(0.48, 0.62, 0.82, 1)')]
NOM='Prise'
exec(open('outils/canyon_scene.py').read())
# --- les parcours que le robot sait faire sans l'Ancre
X_=lambda p,s='s':[float(v) for v in p]+([s] if s else [])
ROUTES={'arrivee':[[-60.,.15,-8.4],[X_(ARR[2]),X_(ARR[3]),X_((-48.4,.1,0.))]],
 'loge':[[-48.4,.2,0.],[X_((-46.1,YV,.4)),X_(SV),X_(MV[1]),X_(MV[2]),X_(MV[3]),X_(MV[4])]],
 'corniche_ouest':[P_(cb(172.,YB+.1,-2.)),[X_(cb(206.,YB,-2.2))]],
 'vers_manege':[P_(cp(326.,-.6,.1)),[X_(GH[1]),X_(GH[2]),X_(GH[3]),X_(GH[4]),X_(GH[5]),X_(cb(42.,YD,-1.8))]],
 'bouche':[P_(HE+(0,.1,0)),[X_(pol(207.6,31.,YE)),X_(pol(209.,37.,YE))]],
 'haut_noria':[P_(GN[1]+(0,.1,0)),[X_(GN[2]),X_(GN[3])]],
 'poche_sortie':[P_(POC+(0,.1,0)),[X_(SORT[1]),X_(SORT[2]),X_(sur(94.)[0])]]}
json.dump(ROUTES,open('/tmp/prise_routes.json','w'))
json.dump(dict(CW=P_(CW),TW=P_(TW),SL=[P_(sur(d)[0]) for d in np.arange(0.,LT,2.)],RUP=RUP,LT=LT,HE=P_(HE),MONTE=P_(MONTE),CN=P_(CN),AF=P_(AF),bel=P_(pbv),L1=P_(cb(205.,YB+.1,-3.2)),L2=P_(cb(286.,YC,-1.8)),L3=P_(cb(50.,YD+.1,-3.)),L4=P_(cb(140.,YD,-2.)),L4b=P_(cb(146.,YD+.1,-2.6)),GN=[P_(q) for q in GN],POC=P_(POC),T=[P_(q[0]) for q in TORR]),open('/tmp/prise_reperes.json','w'))
