# suite de observatoire.py : ce qui est construit, ce qui saute, les lentilles, le planétarium, le Seuil, puis la scène
import re,blocs as BL,habillage as ha,mises_en_scene as mi,formes as FO
O=BL.O;B=BL.B;tr=BL.tr;PALE,DORE,SOMBRE,COQUE,ROUILLE,FERME,VERRE=BL.PALE,BL.DORE,BL.SOMBRE,BL.COQUE,BL.ROUILLE,BL.FERME,BL.VERRE
BL.sol=lambda x,z:np.asarray(x,float)*0-60.
def terre(x,z):return -60.
P_=lambda p:tuple(round(float(v),3) for v in p)
def noeud(g,n,p,script,plus,genre='Node3D',lacet=0.,T=None):O.append(f'[node name="{n}" type="{genre}" parent="{g}"]\ntransform = {T or tr(*P_(p),lacet)}\nscript = ExtResource("{script}")\n{plus}\n')
def bloc_(g,n,c,d,m,lacet=0.):c=np.array(c,float);B(g,n,(c[0]-d[0]/2,c[0]+d[0]/2),(c[1]-d[1]/2,c[1]+d[1]/2),(c[2]-d[2]/2,c[2]+d[2]/2),m,lacet)
vers=lambda p,q:math.atan2(-(q[0]-p[0]),-(q[2]-p[2]))
V3=lambda p:'Vector3(%g, %g, %g)'%P_(p)
def piece(g,n,p,forme,lacet=0.,solide=True,T=None):noeud(g,n,p,'piece',('' if solide else 'solide = false\n')+f'forme = "observatoire_pieces/{forme}"','StaticBody3D',lacet,T)
DEPART=(-15.9,.1,2.8);PI=math.pi
# ------------------------------------------------------------------ la falaise : cinq étages, et tout ce qui lâche
g=BL.groupe('OB1_Falaise')
noeud(g,'VersLeCamp',(-21.2,1.8,2.6),'passage','taille = Vector3(2, 4, 4)\nvers = "dunes"\ncode = "k8"\nentree = "observatoire"')
def arrivee(n,p,l):O.append(f'[node name="Arrivee_{n}" type="Marker3D" parent="."]\ntransform = {tr(*P_(p))}\nmetadata/lacet = {l:.3f}\n')
arrivee('falaise',DEPART,-PI/2)
# les corniches de verre : (nom, forme, x, y, z, lacet)
CORN=[('Corniche1','corniche_a',-12.2,0.,3.3,0.),('Corniche2','corniche_b',2.9,0.,2.9,.1),('Corniche3','corniche_d',9.0,2.2,2.7,0.),('Corniche4','corniche_c',5.8,22.4,3.7,.05)]
for n,f_,x,y,z,l in CORN:piece(g,n,(x,y,z),f_,l)
DAL=[(-7.4,34.5,3.0),(-11.0,35.7,3.4),(-14.4,36.9,3.7),(-13.8,38.2,7.5)]
for i,p in enumerate(DAL):piece(g,f'Dalle{i+1}',p,['corniche_d','corniche_d','corniche_b','corniche_d'][i],.12*(i-1))
B(g,'MurDore',(-10.6,2.4),(-1.2,5.4),(-.4,.5),DORE)
B(g,'Lame',(-5.9,-.9),(10.0,19.6),(3.2,3.9),VERRE);B(g,'Fond',(-5.9,-.9),(10.0,19.8),(-.8,.35),VERRE)
for j in range(4):noeud(g,f'PierreA{j+1}',(9.4,0.,7.3),'chute',f'taille = Vector3(3, 0.9, 3)\nhaut = 27.0\nbas = -9.0\nvitesse = 4.2\ndecalage = {(j/4+.1)%1:.3f}','AnimatableBody3D')
R1,R2,R3=(-1.2,27.0,7.0),(13.2,33.8,7.4),(-6.0,48.0,7.4)
for n,p in(('Anneau1',R1),('Anneau2',R2),('Anneau3',R3)):noeud(g,n,p,'anneau','')
for j in range(3):noeud(g,f'Porteuse{j+1}',(5.4,0.,7.8),'porteuse',f'taille = Vector3(2.6, 1.2, 2.6)\nhaut = 52.0\nbas = 18.0\nvitesse = 3.4\ndecalage = {j/3:.3f}','AnimatableBody3D')
g=BL.groupe('OB9_Barrage');B(g,'Barrage',(-10.6,-9.8),(18.62,21.6),(.2,6.),ROUILLE);B(g,'Montant',(-10.8,-9.6),(17.6,21.8),(5.8,6.2),SOMBRE)
g='OB1_Falaise'
BL.panneau(g,-13.,.6,3.2,'Le mur doré, encore. En courant, en haut du talon : on y tient une seconde de plus qu\'on ne croit.',3)
BL.panneau(g,14.6,5.2,3.4,'Des pierres se détachent sans arrêt. L\'Ancre en fait une marche.',3)
BL.panneau(g,-12.4,18.2,3.,'Un étai barre la corniche. En courant, glisse dessous.',2.6)
# les échafaudages et les charges
ECH=[('Echafaud1','echafaud_a',7.6,5.2,1.6,0.),('Echafaud2','echafaud_b',12.2,14.6,1.5,0.),('Echafaud3','echafaud_a',-3.2,24.,1.5,0.),('Echafaud4','echafaud_b',-13.6,26.2,1.5,0.),('Echafaud5','echafaud_a',8.8,35.4,1.5,0.)]
for n,f_,x,y,z,l in ECH:piece(g,n,(x,y,z),f_,l,False)
# par étage : où sont les charges, et le fil qui y mène
CHARGES=[[(-9.9,.04,5.0),(-14.6,.04,1.4),(4.4,.04,1.3)],[(9.8,2.24,1.5),(16.9,4.62,1.2),(7.0,5.3,2.2)],[(5.0,10.42,1.0),(-5.6,10.42,2.2),(-15.8,17.62,4.8),(12.0,14.7,2.2)],[(-7.4,17.62,1.0),(7.4,22.44,1.4),(-3.6,24.1,2.2),(16.9,25.62,1.2)],[(.4,33.42,1.0),(-14.0,26.3,2.2),(-14.6,36.94,3.4),(8.6,35.5,2.2)]]
for i,l in enumerate(CHARGES):
    for j,p in enumerate(l):piece(g,f'Charge{i+1}_{j+1}',p,'charge',.6*j-.5,False)
# ------------------------------------------------------------------ le parvis
g=BL.groupe('OB2_Parvis')
noeud(g,'EscalierHaut',(-11.9,YP-.12,-11.9),'bloc','taille = Vector3(7.6, 0.34, 4.4)\nmatiere = 7','StaticBody3D')
noeud(g,'Raccourci',(-9.6,40.4,-11.4),'raccourci','bloc = "OB2_Parvis/EscalierHaut"\nrayon = 2.2\ntexte = "La dalle bascule. L\'escalier des veilleurs reste ouvert."','Marker3D')
for i,(x,z) in enumerate(((-17.,-4.),(-9.2,-6.6),(9.2,-6.6),(17.,-10.4))):bloc_(g,'Socle',(x,YP+.35,z),(1.5,.7,1.5),PALE)
BL.panneau(g,17.6,YP+.6,-5.2,'Une vis de verre descend dans la falaise, jusqu\'au camp. On y glisse d\'une traite.',3.4)
# ------------------------------------------------------------------ la grande salle : trois lentilles, un cristal
g=BL.groupe('OB3_Lentilles')
LEN=[(pol(46.,11.7,50.7),(28.,64.,48.4)),(pol(193.,12.1,57.3),(164.,208.,55.)),(pol(320.,11.7,53.3),(300.,342.,51.))];CRI=np.array([0.,YL+1.55,-30.])
bloc_(g,'Marche',pol(26.,9.0,YL+.6),(2.,1.2,2.),PALE,-.4);bloc_(g,'Marche',pol(23.,11.2,YL+.95),(1.9,1.9,1.9),PALE,.3)
for j in range(3):noeud(g,f'Voute{j+1}',pol(76.,8.7,0.),'chute',f'taille = Vector3(2.8, 0.9, 2.8)\nhaut = 63.0\nbas = 46.6\nvitesse = 2.8\ndecalage = {j/3:.3f}','AnimatableBody3D')
noeud(g,'AnneauHaut',pol(152.,8.4,61.0),'anneau','')
for i,(a,q,y,l) in enumerate(((272.,11.6,52.6,2.6),(286.,10.8,51.8,2.4))):piece(g,f'Suspendu{i+1}',pol(a,q,y),['voute_a','voute_b'][i],(a+90)*RAD)
# dehors, les morceaux de la brèche n'ont pas fini de tomber : ils font un escalier jusqu'au toit de la tourelle, et de là, le fil mène sur la coupole
for i,(a,q,y) in enumerate(((213.,17.9,54.2),(202.,19.8,56.6),(192.,20.6,59.0),(182.,21.4,61.3))):piece(g,f'Dehors{i+1}',pol(a,q,y),['voute_a','voute_b','voute_c','voute_a'][i],(a+90)*RAD)
noeud(g,'AnneauDos',pol(174.,10.8,74.6),'anneau','')
for i,(p,b) in enumerate(LEN):
    n=f'Lentille{i+1}';noeud(g,n,p,'lentille',f'rang = {i+1}\nsol = {b[2]}\ncible = {V3(LEN[i+1][0] if i<2 else CRI)}\n'+(f'soleil = {V3(SOLEIL)}' if i==0 else ''),'Node3D',0.)
noeud(g,'Cristal',CRI,'cristal_puits',f'sol = {YL}\nfond = {YB}')
BL.panneau(g,0.,YL+.6,-20.6,'Trois lentilles, un cristal. La lumière entre par la coupole crevée. Elle ne va plus nulle part.',5)
BL.panneau(g,*P_(pol(46.,10.8,49.)),'Tiens-toi près de la lentille : elle suit ton regard. Montre-lui la suivante.',2.8)
# ------------------------------------------------------------------ le planétarium
g=BL.groupe('OB4_Planetarium')
piece(g,'Pied',(0.,YB,-30.),'globe_pied');noeud(g,'Globe',(0.,YB+5.0,-30.),'globe_oumara','')
noeud(g,'Terminal',(0.,YB,-23.4),'terminal','epreuve = "portail"\netiquette = "Le Passage"\ntexte = "Un terminal oumé. Il montre deux cercles, et un trait entre les deux."')
piece(g,'Contrepoids',CTP+(.4,2.9,.6),'armille_c',.5,False)
for i,(a,q,h) in enumerate(((92.,7.0,1.25),(108.,8.6,2.5),(122.,10.0,3.75))):bloc_(g,f'Gradin{i+1}',pol(a,q,20.4+h/2),(1.5,h,1.5),PALE,a*RAD)
BL.panneau(g,*P_(pol(128.,8.,YB+.6)),'Un trou au pied du mur. En bas, quelque chose de lourd tourne encore.',2.4)
BL.panneau(g,0.,YB+.6,-38.6,'Une fenêtre, et de la pierre claire de l\'autre côté. Il n\'y a pas de porte.',2.6)
def dalle(g,n,p,t,lacet,au_sol=True):noeud(g,n,p,'dalle',f'taille = Vector2({t[0]}, {t[1]})\nau_sol = {"true" if au_sol else "false"}','StaticBody3D',lacet)
DALLES=[('DallePlanetarium',pol(300.,9.55,YB+1.75),(3.6,3.5),(300.-90.+0.)*RAD+PI),('DalleReserve',(0.,YB+1.75,-48.45),(4.6,3.5),0.),('DalleProche',(14.32,YB+1.75,-35.1),(4.6,3.5),PI/2),('DalleLoin',(38.88,YF_+1.75,-26.4),(5.4,3.5),-PI/2),('DalleBiais',(38.88,YF_+2.3,-32.),(0.01,0.01),-PI/2)][:4]
DALLES[0]=('DallePlanetarium',pol(300.,9.55,YB+1.75),(3.6,3.5),math.atan2(-math.cos(300*RAD),math.sin(300*RAD)))
for n,p,t,l in DALLES:dalle('OB4_Planetarium' if n in('DallePlanetarium','DalleReserve') else 'OB4_Planetarium',n,p,t,l)
noeud('OB4_Planetarium','BlocsReserve',(2.8,YB,-45.6),'eclats_portail','');noeud('OB4_Planetarium','BlocsGlobe',(*P_(pol(318.,8.,YB)),),'eclats_portail','')
# ------------------------------------------------------------------ la crevasse, le Seuil
g=BL.groupe('OB5_Seuil');noeud(g,'BlocsProches',(15.2,YB,-24.4),'eclats_portail','');noeud(g,'BlocsLoin',(35.,YF_,-22.9),'eclats_portail','')
SEU=np.array([38.7,YF_+3.5,-34.4]);noeud(g,'GrandSeuil',SEU,'grand_seuil','vers = "gare"\ncode = "ga1"\nentree = "observatoire"','Node3D',-PI/2)
BL.panneau(g,15.4,YB+.6,-29.4,'Seize mètres de vide, et de la pierre claire des deux côtés.',3.4)
piece('OB5_Seuil','Lointain',(0,0,0),'lointain',0.,False)
arrivee('epreuve',(0.,YB+.1,-21.6),0.);arrivee('seuil',(35.4,YF_+.1,-34.4),PI/2)
noeud('OB2_Parvis','VisVersLeCamp',(31.,-8.6,19.6),'passage','taille = Vector3(6, 6, 3)\nvers = "dunes"\ncode = "k8"\nentree = "observatoire"')
# ------------------------------------------------------------------ salles, reprises, objets
y_=lambda x,z:float(next(y for y in np.arange(71.,50.,-.02) if dens(np.array([[x,y,z]]))[0]>0));O.append('[node name="Salles" type="Node3D" parent="."]\n');FD=-30.
BL.salle('obs1','L\'abri du guetteur',(-26.8,-18.2),(17.,21.6),(-1.6,6.6),P_((-19.6,17.7,2.4)),PI/2,FD,secret=True)
BL.salle('obs2','Le dos de la coupole',(-7.,16.),(64.6,72.),(-46.,-24.),P_((3.,y_(3.,-34.)+.1,-34.)),0.,FD,secret=True)
BL.salle('obs3','La chambre de l\'astronome',(TOU[0]-4.,TOU[0]+3.4),(55.,62.),(TOU[2]-4.,TOU[2]+4.),P_(TOU+(2.0,.1,.2)),PI/2,FD,secret=True)
BL.salle('obs4','Le contrepoids',(CTP[0]-4.6,CTP[0]+4.6),(19.6,25.6),(CTP[2]-4.6,CTP[2]+4.6),P_(CTP+(0,.1,1.4)),0.,FD,secret=True)
BL.salle('obs5','La réserve aux lentilles',(-4.6,4.6),(27.4,32.2),(-49.4,-43.2),(0.,YB+.1,-46.4),PI,FD,secret=True)
BL.salle('ob5','Le Seuil',(12.8,42.),(6.,42.),(-39.,-21.),(15.4,YB+.1,-30.),-PI/2,17.,'Du vide, et de la pierre claire des deux côtés')
BL.salle('ob4','Le planétarium',(-13.,12.8),(17.,45.2),(-43.,-19.),(0.,YB+.1,-21.6),0.,15.,'Quatre régions. Et un cinquième lieu, tout au fond')
BL.salle('ob3','La salle des lentilles',(-13.6,13.6),(45.2,66.),(-44.,-16.8),(0.,YL+.1,-18.6),0.,20.,'La lumière entre, et ne va nulle part. Trois lentilles attendent')
BL.salle('ob2','L\'Observatoire brisé',(-26.,26.),(39.5,72.),(-50.,1.2),(4.,YP+.1,-3.),0.,15.,'Personne. Le vent, et les Dunes tout en bas')
BL.salle('ob6','La vis de verre',(19.4,43.),(-15.,46.),(-9.,26.),(20.4,YP+.1,-5.4),-PI/2,-30.,'Laisse-toi glisser')
BL.salle('ob1','La falaise minée',(-24.,19.),(-13.,52.),(-2.,26.),DEPART,-PI/2,-7.,'Monte. Vite')
O.append('[node name="Reprises" type="Node3D" parent="."]\n')
def reprise(n,p,q,r=4.,plus=''):O.append(f'[node name="{n}" type="Marker3D" parent="Reprises"]\ntransform = {tr(*P_(np.array(p,float)+(0,.1,0)))}\nmetadata/lacet = {vers(p,q):.3f}\nmetadata/rayon = {r}\n{plus}')
for n,p,q,r_ in(('Etage0',DEPART,(0,0,2.8),3.6),('Etage1',(14.8,4.6,3.2),(9.4,0,7.3),3.2),('Etage2',(3.2,10.4,3.),(-6.,0,1.8),3.6),('Etage3',(-8.0,17.6,3.4),(-3.4,0,8.8),2.6),('Etage3b',(15.2,25.6,3.4),(5.4,0,8.8),3.),('Etage4',(-1.4,33.4,3.2),(-7.4,0,3.),3.),('Etage5',(3.,41.6,2.),(3.,0,-4.),3.),
 ('Parvis',(4.,YP,-3.),(0,0,-16.),7.),('Perron',(0,YL,-15.6),(0,0,-30),4.),('Salle',(0,YL,-19.),(0,0,-30),5.),('Balcon1',pol(40.,11.2,48.4),pol(186.,11.7),3.4),('Balcon0',pol(104.,11.4,54.2),pol(146.,6.4),3.6),('Balcon2',pol(180.,11.0,55.),pol(46.,11.),3.4),('Tourelle',(TOU[0],63.6,TOU[2]),pol(174.,10.8),3.),('Coupole',(3.,y_(3.,-34.),-34.),(-10,0,-20),6.),('Balcon3',pol(326.,11.2,51.),pol(186.,8.),3.4),
 ('Planetarium',(0,YB,-22.),(0,0,-30),5.),('PlanetariumEst',pol(0.,8.4,YB),(20,0,-30),4.),('Crevasse',(15.2,YB,-30.),(30,0,-30),4.),('Loin',(35.4,YF_,-29.),(38,0,-34),6.),('Escalier',ESC[len(ESC)//2],ESC[len(ESC)//2+3],3.)):reprise(n,p,q,r_)
O.append('[node name="Pirates" type="Node3D" parent="."]\n[node name="Objets" type="Node3D" parent="."]\n')
BL.objet('EclatGuetteur',*P_(BIV+(-1.8,.05,-.6)),6,'Éclat de mémoire oumé, rangé dans une boîte à munitions. Avec du chocolat.')
BL.objet('CarnetGuetteur',*P_(BIV+(.4,.05,1.6)),7,'Le carnet du guetteur : « Le Boutefeu est mort. La lieutenante a dit de continuer quand même. On fera tomber la tour, et on fouillera les gravats. Moi, je garde la vue. »')
BL.objet('ReserveCoupole',4.6,y_(4.6,-34.6)+.03,-34.6,0,'Réserve d\'énergie : 20 points de plus, pour toujours. D\'ici, on voit l\'épave. Elle est toute petite.')
BL.objet('EclatAstronome',*P_(TOU+(-1.7,.05,1.1)),6,'Éclat de mémoire oumé, sous l\'oreiller.')
BL.objet('CarnetAstronome',*P_(TOU+(-.6,.05,-1.9)),7,'Des tablettes, traduites mot à mot par la visière : « Nuit 4 011. Le cinquième lieu n\'a toujours pas de nom. J\'ai proposé le mien. Refusé. Ils ont tort. »')
BL.objet('MotContrepoids',*P_(CTP+(-2.4,.05,1.6)),4,'Un mot oumé, sur le grand poids : « attendre ». Le même que sur l\'escalier du Géant.')
BL.objet('ChargeReserve',-2.8,YB+.05,-46.6,2,'Module de charge oumé : tes tirs chargés se préparent plus vite. Il servait à chauffer le verre des lentilles.')
BL.objet('MotSeuil',*P_((35.2,YF_+.05,-37.4)),4,'Un mot oumé, au pied du Seuil : « ensemble ». Il est gravé en très gros, comme une consigne.')
# ------------------------------------------------------------------ habillage
HEX=['#3f4f96','#86395f','#58a082','#e6d6b2'];CL,CL2,CL3,OR,NUI='#dccfb4','#c9bb9f','#b7a688','#e0a83c','#3a4a68'
def extra(ch):
    r=np.random.default_rng(6);import details as De,vide_pieces_formes as VF,recoins as RC;up=np.array([0,1.,0]);X1,Z1=np.array([1.,0,0]),np.array([0,0,1.])
    H_=lambda p:(np.array(p,float),X1,-Z1,up);M_=lambda n:ha.MAILLES.setdefault('fixe_'+n,FO.M());MG=lambda n:ha.MAILLES.setdefault('grand_'+n,FO.M());MD=lambda n:ha.MAILLES.setdefault('detail_'+n,FO.M());MR=lambda n:ha.MAILLES.setdefault('menu_'+n,FO.M())
    RE=RC.Recoin(dens);D1=lambda p:float(dens(np.array(p,float)[None])[0]);dr=lambda a:np.array([math.cos(a*RAD),0,-math.sin(a*RAD)])
    ORA,CR,BN,ROU='#c4652f','#d8cba6','#434f68','#8a4a33'
    # =========================================================== la grande salle : des piliers, des nervures, des fresques d'étoiles
    m=MG('salle_murs')
    for k in range(20):
        a=9.+k*18.
        if abs((a-270+180)%360-180)<14:continue
        d=dr(a);u=np.cross(up,d);c=AX+d*(RI-.10);bal=next((b for b in BALCONS if b[0]-2<a%360<b[1]+2),None)
        for j,(y0,y1) in enumerate(((YL,YL+1.1),(YL+1.1,YL+3.2),(YL+3.2,YL+5.3))):FO.bloc(m,c+up*((y0+y1)/2),(u,up,d),(.52-.10*(j>0),(y1-y0)/2-.03,.34),[CL2,CL,CL2][j],FO.PIERRE,.06)
        FO.bloc(m,c+up*(YL+5.62),(u,up,d),(.66,.24,.46),CL,FO.PIERRE,.08);FO.bloc(m,c+up*(YL+5.62)-d*.47,(u,up,d),(.50,.05,.03),OR,FO.LUEUR,.0)
        FO.disque(m,(c+up*(YL+4.3)-d*.35,-u,up,-d),0,0,.20,NUI,FO.PIERRE,12,.02);FO.anneau(m,(c+up*(YL+4.3)-d*.35,-u,up,-d),0,0,.24,.30,.04,OR,FO.LUEUR,14)
        Pn=[]
        for i in range(15):                                       # la nervure, tant que la coupole tient
            f=(3+i*5.6)*RAD;n=d*math.cos(f)+up*math.sin(f);t=-d*math.sin(f)+up*math.cos(f);q=AX+up*YD+n*(RI-.12)
            if D1(AX+up*YD+n*(RI+.7))<.2:break
            FO.bloc(m,q,(u,t,n),(.30-.012*i,RI*5.6*RAD/2-.03,.30),[CL,CL2][i%2],FO.PIERRE,.05);Pn.append(q-n*.33)
        if len(Pn)>1:FO.tube(m,Pn,.035,OR,FO.LUEUR,4,False)
    for y,q in((YL+.35,.10),(YL+5.95,.14)):                        # deux bandeaux font le tour
        for k in range(72):
            a=k*5.
            if abs((a-270+180)%360-180)<12:continue
            d=dr(a);FO.bloc(m,AX+d*(RI-q*.6)+up*y,(np.cross(up,d),up,d),(RI*2.5*RAD+.02,.20,q),[CL3,CL2][k%2],FO.PIERRE,.04)
    # les fresques : entre deux piliers, un panneau de nuit, des étoiles, une constellation
    def panneau_nuit(m,R,w,h,g,c='#26305c',c2='#e6d6b2'):
        FO.plaque(m,R,0,0,w,h,c,FO.MAT,.04,.05);[FO.plaque(m,FO.dep(R,0,s*(h+.07),.0),0,0,w+.12,.06,OR,FO.LUEUR,.01,.08) for s in(-1,1)];[FO.plaque(m,FO.dep(R,s*(w+.07),0,.0),0,0,.06,h,OR,FO.LUEUR,.01,.08) for s in(-1,1)]
        for k in range(int(w*h*7)):FO.disque(m,R,g.uniform(-w*.92,w*.92),g.uniform(-h*.92,h*.92),g.uniform(.018,.045),c2,FO.MAT,5,.062)
        P=[(g.uniform(-w*.8,w*.8),h*(.8-1.6*(i+.5)/6)+g.uniform(-.1,.1)*h) for i in range(6)];Q=[FO.pt(R,x,y,.07) for x,y in P];FO.tube(m,Q,.014,OR,FO.LUEUR,3,False);b=Q[int(g.integers(1,5))];FO.tube(m,[b,b+R[1]*w*g.uniform(-.5,.5)+R[2]*h*.25],.014,OR,FO.LUEUR,3,False)
        for i,(x,y) in enumerate(P):FO.anneau(m,R,x,y,.06,.095,.02,'#ffe9b0',FO.LUEUR,10,.065);FO.disque(m,R,x,y,.035,'#fff6df',FO.LUEUR,7,.075)
        FO.anneau(m,R,0,h*.05,min(w,h)*.52,min(w,h)*.55,.02,'#5a78b8',FO.MAT,30,.06);FO.anneau(m,R,0,h*.05,min(w,h)*.78,min(w,h)*.80,.02,'#5a78b8',FO.MAT,34,.06)
    gf=np.random.default_rng(14);m=MD('salle_fresques')
    for k in range(20):
        a=18.*k
        if abs((a-270+180)%360-180)<20:continue
        d=dr(a);b=next((b for b in BALCONS if b[0]-6<a%360<b[1]+6),None);y=YL+2.9
        if b and b[2]-.9<YL+4.9 and b[2]>YL+1:
            if b[2]<YL+3.5:y=b[2]+1.9 if b[2]+3.2<YL+5.4 else None
            else:y=YL+2.2
        if y is None:continue
        h=1.75 if not b else 1.15;R=(AX+d*(RI-.02)+up*y,np.cross(-d,up)*-1,up,-d);panneau_nuit(m,R,1.28,h,gf,['#26305c','#2f3f74','#3a2a56','#24485c'][k%4])
    for k,a in enumerate((178.,190.,199.,300.,312.,332.,98.,112.)):        # au-dessus des balcons, sur la voûte : des disques d'étoiles
        f=24*RAD;d=dr(a);n=d*math.cos(f)+up*math.sin(f)
        if D1(AX+up*YD+n*(RI+.6))<.2:continue
        t=-d*math.sin(f)+up*math.cos(f);R=(AX+up*YD+n*(RI-.08),np.cross(up,d),t,-n);FO.disque(m,R,0,0,.95,['#26305c','#3a2a56'][k%2],FO.MAT,26,.03);FO.anneau(m,R,0,0,.93,1.05,.07,OR,FO.LUEUR,30)
        for j in range(16):q=gf.uniform(.1,.85);w=gf.uniform(0,6.28);FO.disque(m,R,q*math.cos(w),q*math.sin(w),gf.uniform(.02,.05),'#fff0c8',FO.LUEUR,6,.045)
    # le sol : une grande carte du ciel en mosaïque
    m=M_('salle_sol');C0=(AX+up*(YL+.012),X1,-Z1,up)
    for q0,q1,c,k in((2.35,2.55,OR,FO.LUEUR),(2.6,3.3,'#2f3f74',FO.PIERRE),(3.36,3.46,OR,FO.LUEUR),(5.6,5.72,'#86395f',FO.PIERRE),(6.6,7.3,'#26305c',FO.PIERRE),(7.36,7.44,OR,FO.LUEUR),(9.6,9.9,'#58a082',FO.PIERRE)):FO.anneau(m,C0,0,0,q0,q1,.012,c,k,64)
    for k in range(24):
        a=k*15.;d=dr(a);u=np.cross(up,d);p=AX+up*(YL+.02)
        FO.bloc(m,p+d*2.95,(d,up,u),(.10,.012,.10),'#fff0c8',FO.LUEUR,.0);FO.bloc(m,p+d*6.95,(d,up,u),(.22 if k%3 else .30,.012,.05),[CL,OR][k%3==0],FO.PIERRE,.0)
        if k%2==0:FO.feuille(m,(p+d*3.6,d,u,up),[(0,0),(.9,.22),(1.9,0),(.9,-.22)],[HEX[0],HEX[1],HEX[2]][k//2%3],FO.PIERRE,.015)
    for i,(p,b) in enumerate(LEN):                                   # trois rayons d'or partent du cristal vers les lentilles
        d=(p-AX)*(1,0,1);d/=np.linalg.norm(d);FO.tube(m,[AX+d*3.5+up*(YL+.03),AX+d*10.2+up*(YL+.03)],.045,OR,FO.LUEUR,4,False)
    # les balcons : un nez de pierre, un filet d'or, des consoles
    m=MG('salle_balcons')
    for b in BALCONS:
        for a in np.arange(b[0]+1.5,b[1]-1.,3.4):d=dr(a);q0=9.8 if b is B2 else 10.5;FO.bloc(m,AX+d*q0+up*(b[2]-.17),(np.cross(up,d),up,d),(.30,.21,.20),[CL,CL2][int(a)%2],FO.PIERRE,.05)
        FO.tube(m,[AX+dr(a)*(q0-.2)+up*(b[2]-.04) for a in np.linspace(b[0]+.6,b[1]-.6,12)],.04,OR,FO.LUEUR,4,False)
        for a in np.arange(b[0]+4,b[1]-2,9.):d=dr(a);u=np.cross(up,d);FO.tube(m,[AX+d*12.7+up*(b[2]-2.3),AX+d*12.1+up*(b[2]-1.5),AX+d*11.0+up*(b[2]-.75)],[.16,.22,.18],CL2,FO.PIERRE,7);FO.disque(m,(AX+d*12.6+up*(b[2]-2.3),-u,up,-d),0,0,.24,NUI,FO.PIERRE,10,.12)
    # les cercles du ciel, pendus sous la coupole : la grande machine (les cercles eux-mêmes tournent, voir scripts/observatoire.gd)
    m=MG('salle_haut')
    for a in(30.,100.,150.,330.):
        f=62*RAD;q=AX+up*YD+(dr(a)*math.cos(f)+up*math.sin(f))*(RI-.1)
        if D1(q+(q-AX-up*YD)*.05)>.0:FO.tube(m,FO.pend(q,AX+up*60.4+dr(a)*1.0,.5,8),.045,'#c9b791',FO.MAT,5,False)
    # ce qu'ils ont laissé : des tables, des cartes, des lunettes, des tasses froides
    TEINT=[HEX[0],HEX[1],HEX[2],HEX[3],'#c78a52'];pot=lambda m,t,r:RE.pot(m,t,r,.6);tas=lambda m,t,r:RE.tasse(m,t,1.2,TEINT[int(r.integers(5))]);bou=lambda m,t,r:RE.bougie(m,t)
    def globe_(m,t,r,e=.5):FO.tour(m,H_(t),0,0,[(.16*e,0),(.18*e,.04*e),(.05*e,.10*e),(.05*e,.22*e)],CL2,FO.PIERRE,9);c=t+up*.46*e;FO.tour(m,H_(c-up*.26*e),0,0,[(0,0),(.17*e,.07*e),(.26*e,.26*e),(.17*e,.45*e),(0,.52*e)],[HEX[0],HEX[2],'#c78a52'][int(r.integers(3))],FO.MAT,11);FO.anneau(m,(c-Z1*.02*e,X1,up,Z1),0,0,.28*e,.32*e,.04*e,OR,FO.LUEUR,16)
    def rouleau(m,t,r):
        for j in range(3):FO.tube(m,[t+X1*(-.10+.10*j)+up*.045+Z1*.13,t+X1*(-.10+.10*j)+up*.045-Z1*.13],.042,['#d8c69c','#c9b088','#e6d6b2'][j],FO.MAT,7)
        FO.tube(m,[t+up*.12+Z1*.13,t+up*.12-Z1*.13],.042,'#d8c69c',FO.MAT,7)
    def livres(m,t,r):
        for j in range(int(r.integers(3,6))):h=r.uniform(.16,.26);FO.bloc(m,t+X1*(-.12+.055*j)+up*h/2,(unit_((1,.12*(j%2),0)),up,Z1),(.024,h/2,.09),TEINT[int(r.integers(5))],FO.MAT,.006)
    unit_=FO.unit;lentil=lambda m,t,r:(FO.anneau(m,(t+up*.16,X1,up,Z1),0,0,.10,.14,.05,OR,FO.LUEUR,14),FO.disque(m,(t+up*.16+Z1*.02,X1,up,Z1),0,0,.10,'#9fdfe4',FO.LUEUR,12,.01))
    def bureau(m,p,a,g,l=1.0):
        x=RC.rond(a,1.);z=np.cross(x,up);FO.bloc(m,p+up*.76,(x,up,z),(l,.045,.48),'#8a6242',FO.MAT,.02)
        for i in(-1,1):FO.bloc(m,p+x*i*l*.82+up*.38,(x,up,z),(.06,.37,.40),'#5a3d2c',FO.MAT,.02)
        FO.bloc(m,p+up*.815-x*.1,(unit_(x+z*.08),up,unit_(z-x*.08)),(l*.52,.008,.30),'#d8c69c',FO.MAT,.0)
        for k in range(5):FO.disque(m,(p+up*.826+x*g.uniform(-.5,.4)*l+z*g.uniform(-.22,.22),x,-z,up),0,0,.022,['#3a4a68','#86395f'][k%2],FO.MAT,6,.001)
        globe_(m,p+up*.80+x*l*.72,g,.62);RE.tasse(m,p+up*.80-x*l*.70+z*.2,1.2,TEINT[int(g.integers(5))]);RE.bougie(m,p+up*.80-x*l*.80-z*.22,1.);RE.tabouret(m,p+z*.95+x*g.uniform(-.3,.3))
    g3=np.random.default_rng(23);m=MD('salle_vie')
    for k,(a,q) in enumerate(((160.,8.6),(118.,10.6),(200.,10.2),(330.,9.0),(296.,9.4))):p=pol(a,q,YL+.01);bureau(m,p,(a+90)*RAD*-1+.2*k,g3)
    for a,q in((138.,9.2),(348.,10.8),(248.,9.6)):p=pol(a,q,YL+.01);RE.longue_vue(m,p,dr(234.)+up*.9,1.5)
    shelv=[RE.rayons([livres,rouleau,livres,globe_],2.0,(.55,1.15,1.75),.34,'#8a6242',FO.MAT),RE.rayons([rouleau,lentil,pot,livres],2.0,(.55,1.15,1.75),.34,'#7a5638',FO.MAT)]
    for k,a in enumerate((0.,126.,144.,162.,216.,342.,324.,234.)):
        R=RE.paroi(AX+up*YL,-a,1.2,9.,14.)
        if R:shelv[k%2](m,(np.array([R[0][0],YL,R[0][2]]),R[1],up,R[3]),g3)
    m=MR('salle_menu')
    for b,l in((B1,((33.,0),(60.,1))),(B0,((92.,2),(114.,0),(119.,1))),(B2,((167.,1),(204.,2))),(B3,((304.,0),(338.,2),(310.,1)))):
        for a,k in l:p=pol(a,11.9,b[2]+.01);[lambda:RE.panier(m,p,1.1),lambda:RE.pot(m,p,g3,1.1),lambda:[RE.bougie(m,p+RC.rond(j*1.6,.14),1.2) for j in range(4)]][k]()
        a=(b[0]+b[1])/2+9;p=pol(a,12.3,b[2]+.01);RE.coussin(m,p,1.1,TEINT[k%5]);RE.tasse(m,p+dr(a+4)*.0+np.cross(up,dr(a))*.5,1.2,TEINT[(k+2)%5])
    for k in range(16):a=g3.uniform(0,360);q=g3.uniform(5.,11.);p=pol(a,q,YL+.01);(rouleau if k%3 else lambda m,t,r:RE.tasse(m,t,1.2,TEINT[k%5]))(m,p,g3) if abs((a-270+180)%360-180)>20 else None
    # la voûte tombée, le sable entré par la brèche
    m=MG('salle_ruine');g4=np.random.default_rng(33)
    for k in range(30):
        a=234.+g4.normal()*24;q=g4.uniform(5.5,12.2);p=pol(a,q,YL)
        if abs((a-270+180)%360-180)<16 and q>6:continue
        e=g4.uniform(.35,1.15)*(1.2 if q>9 else .8);x=RC.rond(g4.uniform(0,6.28),1.);n_=unit_(up+g4.normal(size=3)*.35);z=unit_(np.cross(x,n_));FO.bloc(m,p+up*e*.28,(np.cross(n_,z),n_,z),(e*.62,e*.36,e*.48),[CL,CL2,CL3,CL2][k%4],FO.PIERRE,.07)
        if k%6==0:FO.tube(m,[p+up*e*.9-x*.5*e,p+up*e*.9+x*.6*e],.05,OR,FO.LUEUR,5,False)
    m=M_('salle_sable')
    for a,q,e in((228.,11.,2.4),(244.,9.4,1.8),(212.,9.8,1.6),(236.,6.6,1.3)):p=pol(a,q,YL);FO.tour(m,(p,X1,-Z1,up),0,0,[(e*1.5,.0),(e*1.2,.10),(e*.7,.30),(e*.25,.42),(0,.44)],'#7a5c44',FO.MAT,18)
    # =========================================================== le planétarium : une nuit pleine d'étoiles pendues à des fils
    m=MG('plan_murs')
    for k in range(16):
        a=11.25+k*22.5;d=dr(a);u=np.cross(up,d)
        if min(abs((a-q+180)%360-180) for q in(0.,214.,300.,90.))<9.5:continue
        c=AX+d*(RB-.05);[FO.bloc(m,c+up*(YB+(y0+y1)/2),(u,up,d),(w,(y1-y0)/2-.03,.26),cc,FO.PIERRE,.05) for y0,y1,w,cc in((0,.9,.50,CL2),(.9,3.6,.36,CL),(3.6,4.9,.36,CL2),(4.9,5.3,.56,CL))]
        FO.tube(m,[AX+up*(YB+5.)+(d*math.cos(f)*RB+up*math.sin(f)*6.6)*.985 for f in np.linspace(.05,1.30,10)],[.24-.014*i for i in range(10)],CL2,FO.PIERRE,6);FO.tube(m,[AX+up*(YB+5.)+(d*math.cos(f)*RB+up*math.sin(f)*6.6)*.955 for f in np.linspace(.05,1.30,10)],.035,OR,FO.LUEUR,4,False)
    m=MD('plan_fresques')
    for k in range(16):
        a=k*22.5
        if min(abs((a-q+180)%360-180) for q in(0.,214.,300.,90.))<13.:continue
        d=dr(a);R=(AX+d*(RB-.10)+up*(YB+2.7),np.cross(up,-d),up,-d);panneau_nuit(m,R,1.15,1.6,gf,['#1f2850','#2a2350','#1f3a52'][k%3])
    m=M_('plan_sol');C1=(AX+up*(YB+.012),X1,-Z1,up)
    for q0,q1,c,k in((3.7,3.82,OR,FO.LUEUR),(3.9,4.9,'#1f2850',FO.PIERRE),(5.0,5.08,OR,FO.LUEUR),(6.4,6.9,'#3a2a56',FO.PIERRE),(8.1,8.18,OR,FO.LUEUR),(8.3,8.9,'#24485c',FO.PIERRE)):FO.anneau(m,C1,0,0,q0,q1,.012,c,k,60)
    for k in range(40):a=k*9.;d=dr(a);FO.disque(m,(AX+up*(YB+.026)+d*(4.4+.25*math.sin(k*2.2)),X1,-Z1,up),0,0,.05+.05*(k%5==0),'#fff0c8',FO.LUEUR,7,.004)
    for k in range(4):a=20.+k*90.;d=dr(a);FO.tube(m,[AX+d*5.1+up*(YB+.03),AX+d*8.1+up*(YB+.03)],.04,OR,FO.LUEUR,4,False)
    m=MD('plan_etoiles');g5=np.random.default_rng(44)
    for k in range(120):
        a=g5.uniform(0,360);q=g5.uniform(2.6,9.4);h=YB+5.+6.6*math.sqrt(max(0.,1-(q/RB)**2));l=g5.uniform(.4,3.6)*(1. if k%3 else 1.4);p=pol(a,q,h);y=max(YB+4.0,h-l);t=np.array([p[0],y,p[2]]);FO.tube(m,[p,t],.008,'#8f8a7a',FO.MAT,3,False);e=[.045,.06,.10,.16][int(g5.integers(4))]
        FO.tour(m,H_(t-up*e),0,0,[(0,0),(e,e),(0,2*e)],['#ffe9b0','#fff6df','#9fdfe4','#ffcf7a'][k%4],FO.LUEUR,5)
    m=MD('plan_vie');g6=np.random.default_rng(45);banc=lambda m,p,r:(FO.bloc(m,p+up*.24,(X1,up,Z1),(.5,.24,.5),CL2,FO.PIERRE,.06),RE.coussin(m,p+up*.48,1.,TEINT[int(r.integers(5))]))
    for k,a in enumerate((25.,50.,72.,112.,140.,162.,184.,236.,254.,282.,322.,342.)):
        p=pol(a,7.5,YB+.01);d=dr(a);u=np.cross(up,d);FO.bloc(m,p+up*.22,(u,up,d),(.62,.22,.26),CL2,FO.PIERRE,.06)
        if k%3!=1:RE.coussin(m,p+up*.44,1.0,TEINT[k%5])
        else:RE.tasse(m,p+up*.44+u*.3,1.2,TEINT[k%5]);livres(m,p+up*.44-u*.2,g6)
    for k,a in enumerate((45.,168.,192.,262.,278.,338.)):
        R=RE.paroi(AX+up*YB,-a,1.2,7.,11.5)
        if R:shelv[k%2](m,(np.array([R[0][0],YB,R[0][2]]),R[1],up,R[3]),g6) if k in(1,3,5) else RE.longue_vue(m,pol(a,9.2,YB+.01),-d+up*.8,1.2)
    # les dalles claires : lisses, un cadre d'or, un petit cercle dans chaque coin. C'est là que le Passage s'accroche
    m=MG('dalles')
    for n,p,t,l in DALLES:
        z=np.array([math.sin(l),0,math.cos(l)]);x=np.array([math.cos(l),0,-math.sin(l)]);p=np.array(p,float);R=(p-z*.30,x,up,z);FO.pave(m,R,0,0,t[0]/2,t[1]/2,.29,'#efe6d2',FO.PIERRE,.04)
        for s in(-1,1):FO.plaque(m,(p,x,up,z),s*(t[0]/2+.09),0,.09,t[1]/2+.18,OR,FO.LUEUR,.01,.03);FO.plaque(m,(p,x,up,z),0,s*(t[1]/2+.09),t[0]/2,.09,OR,FO.LUEUR,.01,.03);FO.pave(m,R,s*(t[0]/2+.38),0,.20,t[1]/2+.4,.42,CL2,FO.PIERRE,.05)
        FO.pave(m,R,0,t[1]/2+.40,t[0]/2+.58,.20,.46,CL,FO.PIERRE,.05)
        for s in(-1,1):FO.anneau(m,(p+z*.012,x,up,z),s*(t[0]/2-.4),t[1]/2-.4,.14,.17,.01,'#c9b48a',FO.PIERRE,16)
    # =========================================================== le contrepoids, la réserve, la chambre, l'abri
    m=MR('contrepoids');Q=CTP;FO.tour(m,H_(Q+(0,.0,0)),0,0,[(1.3,0),(1.35,.2),(1.0,.35),(.95,1.0),(1.1,1.1),(0,1.12)],CL2,FO.PIERRE,20);FO.anneau(m,H_(Q+(0,.35,0)),0,0,1.05,1.14,.10,OR,FO.LUEUR,24)
    for k in range(3):FO.tube(m,[Q+up*4.9+RC.rond(k*2.1,.5),Q+up*1.15+RC.rond(k*2.1,.55)],.05,'#c9b791',FO.MAT,5,False)
    for k,(a,rr_) in enumerate(((.6,1.1),(2.4,.8),(4.0,1.3))):w=RC.rond(a,1.);R=RE.paroi(Q,math.degrees(a),2.0,1.5,5.);R and FO.roue(m,(R[0]+R[3]*.25,R[1],up,R[3]),0,0,rr_,16,.20,[CL2,'#c78a52',CL3][k],FO.PIERRE)
    RE.garnir(m,Q,np.random.default_rng(71),[None,RE.m_gravure(OR,CL2),RE.m_echelle(2.6),None,RE.m_cristaux(('#2a3a5c','#3a5a7a','#4f7f9a','#223050','#2f4a6c'),['#1c2334','#2a3046']),RE.m_racines],[lambda m,p,r:RE.corde(m,p),lambda m,p,r:RE.tonneau(m,p,.9),lambda m,p,r:RE.caisse(m,p,.4,1.),RE.cailloux(['#1c2334','#2a3046','#3a3a50'])],[RE.p_racine]*5,n=9,k1=5.)
    m=MR('reserve');Q=RES;verres=lambda m,t,r:(lentil(m,t,r))
    def grande_lentille(m,p,r):e=r.uniform(.5,.8);n_=unit_((r.normal()*.3,.25,1.));u=unit_(np.cross(up,n_));v=np.cross(n_,u);T=(p+up*e*.95,u,v,n_);FO.anneau(m,T,0,0,e*.80,e,.12,CL,FO.PIERRE,22);FO.anneau(m,T,0,0,e*.86,e*.92,.15,OR,FO.LUEUR,22);k=int(r.integers(3));(FO.disque(m,T,0,0,e*.80,'#8fd0d8',FO.LUEUR,20,.05) if k else [FO.plat(m,T,[(0,0),(e*.8*math.cos(b),e*.8*math.sin(b)),(e*.8*math.cos(b+.8),e*.8*math.sin(b+.8))],'#8fd0d8',FO.LUEUR,.05) for b in(.3,1.6,3.9)])
    g7=np.random.default_rng(72)
    for x,z in((-3.6,-44.6),(3.7,-44.4),(-3.7,-47.6),(3.5,-47.8),(-2.4,-44.0),(2.2,-44.2)):grande_lentille(m,np.array([x,YB+.01,z]),g7)
    RE.garnir(m,Q,g7,[RE.rayons([verres,verres,pot,verres],2.2,(.6,1.15,1.7),.34,CL2,FO.PIERRE),RE.m_echelle(2.6),RE.rayons([verres,livres,verres],1.8,(.6,1.15,1.7),.34,'#8a6242',FO.MAT),RE.m_carte(.9,.6)],[lambda m,p,r:RE.panier(m,p,1.1),lambda m,p,r:RE.caisse(m,p,.3,.9),lambda m,p,r:RE.pot(m,p,r,1.2)],[],n=7,k1=5.)
    for k in range(9):FO.tube(m,[(-1.6+.4*k,YB+1.12,-41.6),(-1.6+.4*k,YB+2.92,-41.6)],.04,OR,FO.LUEUR,5,False)          # les barreaux de la fenêtre
    m=MR('astronome');Q=TOU;g8=np.random.default_rng(73);FO.tour(m,H_(Q),0,0,[(2.9,.0),(2.9,.012)],'#2f3f74',FO.MAT,28);FO.disque(m,H_(Q),0,0,2.85,'#2f3f74',FO.MAT,28,.014)
    for q0,q1,c in((2.5,2.7,OR),(1.6,1.75,HEX[1]),(.6,.8,OR)):FO.anneau(m,H_(Q+up*.016),0,0,q0,q1,.01,c,FO.MAT,28)
    FO.bloc(m,Q+(-1.6,.26,1.2),(X1,up,Z1),(1.0,.20,.55),'#8a6242',FO.MAT,.05);FO.bloc(m,Q+(-1.6,.52,1.2),(X1,up,Z1),(.98,.10,.52),HEX[3],FO.MAT,.08);FO.bloc(m,Q+(-1.3,.63,1.2),(X1,up,Z1),(.68,.05,.54),HEX[1],FO.MAT,.04);RE.coussin(m,Q+(-2.3,.60,1.2),1.2,HEX[2])
    bureau(m,Q+(-1.0,0,-1.75),.12,g8,.85);RE.longue_vue(m,Q+(.9,0,1.9),dr(250.)+up*.4,1.25);RE.garnir(m,Q,g8,[RE.rayons([livres,globe_,livres],1.3,(.6,1.2,1.75),.28,'#8a6242',FO.MAT),RE.m_patere(lambda *a:None) if False else RE.m_carte(.7,.5),RE.tenture(HEX[0],HEX[3],OR,.5,1.4,2.2)],[lambda m,p,r:RE.panier(m,p,1.),lambda m,p,r:RE.pot(m,p,r,1.1),lambda m,p,r:RE.tasse(m,p,1.3,HEX[1])],[],n=7,k1=4.)
    for k in range(14):a=g8.uniform(0,6.28);q=g8.uniform(.4,2.6);t=Q+RC.rond(a,q)+up*g8.uniform(2.6,4.4);FO.tube(m,[t,(t[0],Q[1]+6.0-.2*q*q,t[2])],.007,'#8f8a7a',FO.MAT,3,False);FO.tour(m,H_(t-up*.07),0,0,[(0,0),(.07,.07),(0,.14)],['#ffe9b0','#9fdfe4'][k%2],FO.LUEUR,5)
    m=MR('guetteur');Q=BIV;g9=np.random.default_rng(74);RE.hamac(m,Q+(-2.9,1.9,.8),Q+(-.2,1.9,2.6),ORA,CR);dyn=lambda m,t,r:RE.dynamite(m,t,r)
    RE.garnir(m,Q,g9,[RE.rayons([dyn,tas,pot,dyn],1.5,(.6,1.2),.32,'#8a6242',FO.MAT),RE.m_fleche(),RE.m_carte(.9,.6),RE.rayons([dyn,dyn,bou],1.4,(.6,1.2),.32,'#7a5638',FO.MAT),None],[lambda m,p,r:RE.caisse(m,p,.4,1.1,BN,ORA),lambda m,p,r:RE.tonneau(m,p,1.,ROU,BN),lambda m,p,r:RE.corde(m,p,1.2),lambda m,p,r:RE.caisse(m,p,1.4,1.,ORA,BN),lambda m,p,r:RE.tabouret(m,p),RE.cailloux(['#1c2334','#2a3046'])],[RE.p_racine]*4,n=9,k1=4.6)
    # =========================================================== la crevasse : des aiguilles de verre, et le vide
    m=MG('crevasse');g10=np.random.default_rng(81)
    def aiguille(m,p,ax,h,q,c):
        ax=unit_(ax);u=unit_(np.cross(ax,(0.3,1,.2)));v=np.cross(ax,u);n=5;w=g10.uniform(.8,1.2,n);A=[p+(u*math.cos(i*6.283/n)+v*math.sin(i*6.283/n))*q*w[i] for i in range(n)];B_=[a+ax*h*.72+(p-a)*.25 for a in A];t=p+ax*h
        for i in range(n):
            j=(i+1)%n;nn=np.cross(A[j]-A[i],B_[i]-A[i]);nn=nn if nn.dot((A[i]+A[j])/2-p)>0 else -nn;m.add([A[i],A[j],B_[j],B_[i]],nn,c,FO.VITRE,[(0,1,2),(0,2,3)],None,(1.6,1.6));nn=np.cross(B_[j]-B_[i],t-B_[i]);nn=nn if nn.dot((B_[i]+B_[j])/2-p)>0 else -nn;m.add([B_[i],B_[j],t],nn,c,FO.VITRE,[(0,1,2)],None,(1.6,1.6))
    for k in range(34):
        x=g10.uniform(18.5,31.5);cz=[-1,1][k%2];z=-30.+cz*g10.uniform(5.2,8.);y=g10.uniform(9.,38.);p=np.array([x,y,z])
        w=next((q for q in np.arange(0,4.,.1) if D1(p+Z1*cz*q)>0),None)
        if w is None:continue
        p=p+Z1*cz*(w+.4);ax=np.array([g10.normal()*.5,g10.uniform(-.2,.9),-cz*1.]);h=g10.uniform(1.4,4.2);[aiguille(m,p+g10.normal(size=3)*.35,ax+g10.normal(size=3)*.35,h*s,h*s*.16,['#1c2a44','#243a58','#2a2f54'][k%3]) for s in(1.,.66,.45)]
    m=MD('crevasse_bord');g11=np.random.default_rng(82)
    for x0,x1,y,zz in((13.4,XN,YB,(-37.,-23.)),(XF+.3,38.6,YF_,(-38.,-22.))):
        for z in np.arange(zz[0],zz[1],1.5):FO.bloc(m,((x1 if y==YB else x0)+(-.05 if y==YB else .05),y-.10,z+.75),(X1,up,Z1),(.42,.16,.70),[CL,CL2,CL3][int(z*2)%3],FO.PIERRE,.06)
        FO.tube(m,[((x1 if y==YB else x0)+(-.5 if y==YB else .5),y+.03,zz[0]+.2),((x1 if y==YB else x0)+(-.5 if y==YB else .5),y+.03,zz[1]-.2)],.045,OR,FO.LUEUR,4,False)
    for p,e in(((13.6,YB,-23.6),1.),((16.,YB,-37.),.9),((34.4,YF_,-38.),1.1),((38.,YF_,-22.4),1.),((38.,YF_,-30.),.9)):p=np.array(p);RE.pot(m,p,g11,1.4*e);[RE.bougie(m,p+RC.rond(k*1.3,.55),1.3) for k in range(4)]
    for k,z in enumerate((-30.2,-38.2)):                               # deux gardiens de part et d'autre du Seuil
        p=np.array([37.6,YF_,z]);q=.9;FO.bloc(m,p+up*.3,(X1,up,Z1),(.62,.30,.62),CL3,FO.PIERRE,.08);FO.tour(m,H_(p+up*.6),0,0,[(.50,0),(.58,.3),(.46,.9),(.52,1.3),(.34,1.55),(.20,1.62)],CL2,FO.PIERRE,14);FO.tour(m,H_(p+up*2.15),0,0,[(0,0),(.36,.12),(.44,.38),(.34,.66),(0,.78)],CL,FO.PIERRE,14);FO.anneau(m,(p+up*2.55+X1*.30,Z1,up,-X1),0,0,.62,.74,.06,OR,FO.LUEUR,24)
    # =========================================================== l'escalier des veilleurs
    m=MD('escalier');RE.galerie(m,list(ESC[1:-3]),np.random.default_rng(91),[RE.m_gravure(OR,CL2,1.7),RE.tenture(HEX[0],HEX[3],OR,.5,1.5,2.4),RE.m_cristaux(('#2a3a5c','#3a5a7a','#4f7f9a','#223050','#2f4a6c'),['#1c2334','#2a3046']),RE.tenture(HEX[1],HEX[3],OR,.5,1.5,2.4)],[RE.p_racine,None,lambda m,q,r:RE.stalactite(m,q,0.,.5,'#2a3046')],[lambda m,p,r:[RE.bougie(m,p+RC.rond(k*1.3,.14),1.2) for k in range(4)],RE.cailloux(['#1c2334','#2a3046','#3a3a50']),lambda m,p,r:RE.pot(m,p,r,1.)],1.8,.6,1.2,4.)
    # =========================================================== le parvis : des colonnes cassées, des veilleurs sans tête, du sable
    m=MG('parvis');g12=np.random.default_rng(95)
    for k in range(150):
        x=g12.uniform(-19.5,19.5);z=g12.uniform(-14.,-.6);p=np.array([x,YP+.0,z]);w=g12.uniform(.5,1.15);u=unit_((1,g12.normal()*.03,g12.normal()*.05));n_=unit_(up+g12.normal(size=3)*.03);v=np.cross(u,n_)
        if abs(x)<4.8 and z<-12.2:continue
        FO.bloc(m,p,(np.cross(n_,v),n_,v),(w,.05+.03*g12.random(),g12.uniform(.4,.8)),[CL,CL2,CL3,'#8f8a9a'][k%4],FO.PIERRE,.03)
    for i,(x,z,h) in enumerate(((-17.,-4.,3.4),(-9.2,-6.6,5.2),(9.2,-6.6,2.0),(17.,-10.4,4.4))):
        p=np.array([x,YP+.7,z]);FO.tour(m,H_(p),0,0,[(.70,0),(.72,.16),(.56,.26)],CL,FO.PIERRE,16)
        for j in range(int(h/.9)):FO.tour(m,H_(p+up*(.26+j*.9)+RC.rond(j*2.,.03)),0,0,[(.52,0),(.54,.04),(.54,.84),(.52,.88)],[CL,CL2][j%2],FO.PIERRE,16)
        y=.26+int(h/.9)*.9;FO.tour(m,H_(p+up*y),0,0,[(.50,0),(.42,.18),(.20,.30),(0,.22)],CL2,FO.PIERRE,16)
        if i in(1,3):FO.anneau(m,H_(p+up*1.6),0,0,.53,.60,.12,OR,FO.LUEUR,20)
    for x,z,a in((11.6,-4.2,.5),(-5.6,-3.2,2.4),(13.,-11.6,1.2)):                    # des tambours tombés
        for j in range(3):d=RC.rond(a+.1*j,1.);c=np.array([x,YP+.55,z])+d*j*1.02;FO.tour(m,(c-d*.45,np.cross(up,d),up,d),0,0,[(0,0),(.52,.0),(.54,.05),(.54,.85),(.52,.9),(0,.9)],[CL,CL2,CL3][j],FO.PIERRE,14)
    for s in(-1,1):                                                      # de part et d'autre du perron, deux veilleurs assis
        p=np.array([s*6.6,YP,-12.4]);FO.bloc(m,p+up*.35,(X1,up,Z1),(1.2,.35,1.1),CL2,FO.PIERRE,.1);FO.bloc(m,p+(0,1.3,-.35),(X1,up,Z1),(.8,.62,.55),CL,FO.PIERRE,.16);FO.tour(m,H_(p+(0,1.7,-.3)),0,0,[(.80,0),(.86,.5),(.66,1.2),(.40,1.45)],CL,FO.PIERRE,16)
        for q in(-1,1):FO.tube(m,[p+(q*.45,1.3,.0),p+(q*.48,1.32,.75),p+(q*.48,.72,.85)],[.30,.28,.22],CL2,FO.PIERRE,9);FO.tube(m,[p+(q*.78,2.7,-.2),p+(q*.92,1.95,.1),p+(q*.5,1.7,.6)],[.22,.20,.16],CL2,FO.PIERRE,8)
        if s<0:FO.tour(m,H_(p+(0,3.1,-.25)),0,0,[(0,0),(.40,.10),(.52,.42),(.40,.78),(0,.92)],CL,FO.PIERRE,14);FO.anneau(m,(p+(0,3.55,-.62),X1,up,Z1),0,0,.78,.92,.08,OR,FO.LUEUR,28)
        else:FO.tour(m,(p+(1.4,.42,1.6),unit_((1,.4,0)),Z1,unit_((-.4,1,0))),0,0,[(0,-.4),(.40,-.3),(.52,0),(.40,.36),(0,.46)],CL,FO.PIERRE,14)
        FO.anneau(m,(p+(0,2.3,.42),X1,up,Z1),0,0,.20,.28,.05,OR,FO.LUEUR,16)
    # la façade : l'encadrement de la porte, un bandeau de lunes, des contreforts
    m=MG('facade')
    for k in range(13):
        a=k*math.pi/12;d=X1*math.cos(a)+up*math.sin(a);c=np.array([0,YL+4.2,-14.5])+d*2.42;FO.bloc(m,c,(d,np.cross(Z1,d),Z1),(.34,.33,.50),[CL,CL2][k%2],FO.PIERRE,.06)
        if k%3==0:FO.anneau(m,(c+Z1*.52,X1,up,Z1),0,0,.10,.15,.03,OR,FO.LUEUR,12)
    for s in(-1,1):[FO.bloc(m,(s*2.46,YL+.55+j*1.05,-14.5),(X1,up,Z1),(.36,.50,.52),[CL,CL2][j%2],FO.PIERRE,.06) for j in range(4)]
    FO.anneau(m,(np.array([0,YL+6.9,-14.35]),X1,up,Z1),0,0,.85,1.05,.16,CL,FO.PIERRE,28);FO.disque(m,(np.array([0,YL+6.9,-14.35]),X1,up,Z1),0,0,.85,'#26305c',FO.MAT,28,.10);FO.anneau(m,(np.array([0,YL+6.9,-14.3]),X1,up,Z1),0,0,.50,.56,.09,OR,FO.LUEUR,24)
    for k in range(40):
        a=k*9.;d=dr(a);u=np.cross(up,d)
        if D1(AX+d*14.6+up*(YD-.4))<0 or abs((a-270+180)%360-180)<13:continue
        FO.bloc(m,AX+d*15.42+up*(YD-.1),(u,up,d),(1.18,.22,.16),[CL2,CL][k%2],FO.PIERRE,.05);FO.disque(m,(AX+d*15.43+up*(YD-1.1),-u,up,d),0,0,.34,NUI,FO.PIERRE,16,.05);w=.22*math.cos(k*math.pi/10);FO.disque(m,(AX+d*15.43+up*(YD-1.1)+u*w*.0,-u,up,d),w,0,.26,OR,FO.LUEUR,16,.065)
        if k%4==2:[FO.bloc(m,AX+d*(15.5+.25*(2-j))+up*(YP+1.+2.2*j),(u,up,d),(.55-.06*j,1.12,.50),[CL,CL2,CL3][j],FO.PIERRE,.08) for j in range(3)]
        n=d*math.cos(.5)+up*math.sin(.5)
        if D1(AX+up*YD+n*14.2)>.2 and k%2:Pn=[AX+up*YD+(d*math.cos(f)+up*math.sin(f))*14.95 for f in np.linspace(.05,1.35,11) if D1(AX+up*YD+(d*math.cos(f)+up*math.sin(f))*14.3)>.1];len(Pn)>1 and FO.tube(m,Pn,.13,CL,FO.PIERRE,6)
    m=MD('parvis_menu')
    for k in range(26):x=g12.uniform(-19,19);z=[g12.uniform(-13,-9),g12.uniform(-3,-.8)][k%2];VF.caillou(m,(x,YP+.1,z),g12.uniform(.2,.6),g12,[CL3,'#1c2334','#2a3046'][k%3],9)
    for x,z in((-3.6,-11.4),(3.6,-11.4),(-15.,-12.6),(15.6,-13.),(-19.,-9.),(19.,-13.)):p=np.array([x,YP+.02,z]);RE.pot(m,p,g12,1.5);RE.touffe(m,p+up*.95,.6,g12,['#b0894a','#8a7a4a','#6b5a34'],6)
    # =========================================================== la falaise : le chantier des dynamiteurs
    m=MD('falaise_fils');mm=MD('falaise_menu');g13=np.random.default_rng(97)
    for i,l in enumerate(CHARGES):
        Q=[np.array(p,float)+(-.75,.5,.4) for p in l]
        for a,b in zip(Q[:-1],Q[1:]):FO.tube(m,FO.pend(a,b,.7,9),.028,['#e6b84a','#c4652f'][i%2],FO.MAT,4,False)
        if i<4:FO.tube(m,FO.pend(Q[-1],np.array(CHARGES[i+1][0])+(-.75,.5,.4),1.0,12),.028,'#e6b84a',FO.MAT,4,False)
    for k in range(36):                                                 # aux parois : des plaques, des flèches, des lampes, des trous de mine
        x=g13.uniform(-16.,16.5);y=g13.uniform(-1.,42.);w=next((z for z in np.arange(2.4,-4.,-.05) if D1((x,y,z))>0),None)
        if w is None or -10.8<x<2.6 and y<6 or -6.4<x<-.4 and 9.5<y<20:continue
        n_=-np.array([D1((x+.3,y,w))-D1((x-.3,y,w)),D1((x,y+.3,w))-D1((x,y-.3,w)),D1((x,y,w+.3))-D1((x,y,w-.3))]);n_=unit_(n_*(1,.3,1));R=(np.array([x,y,w])+n_*.03,unit_(np.cross(up,n_)),unit_(np.cross(n_,np.cross(up,n_))),n_)
        k%=6
        if k==0:FO.plaque(mm,R,0,0,.55,.35,ORA,FO.PEINT,.03,.05);FO.main_noire(mm,R,0,0,.32,'#1a1a20',.07)
        elif k==1:FO.plat(mm,R,[(-.5,-.1),(.15,-.1),(.15,-.28),(.6,0),(.15,.28),(.15,.1),(-.5,.1)],'#d8cba6',FO.MAT,.03)
        elif k==2:[FO.disque(mm,R,.45*(j%3)-.45,.4*(j//3)-.2,.10,'#0e0f18',FO.MAT,9,.02) for j in range(6)];[FO.anneau(mm,R,.45*(j%3)-.45,.4*(j//3)-.2,.10,.15,.03,'#c4652f',FO.MAT,10) for j in range(6)]
        elif k==3:FO.plaque(mm,R,0,0,.7,.45,BN,FO.PEINT,.04,.06);FO.plaque(mm,R,.2,.1,.25,.2,CR,FO.PEINT,.02,.08);[FO.rivet(mm,R,sx*.6,sy*.36,.035,'#8d8f94',FO.NU,.06) for sx in(-1,1) for sy in(-1,1)]
        elif k==4:FO.tube(mm,[FO.pt(R,0,.2,0),FO.pt(R,0,.3,.35)],.03,'#6a6f7a',FO.NU,5,False);FO.tour(mm,H_(FO.pt(R,0,0,.35)),0,0,[(.08,0),(.13,.05),(.13,.2),(.07,.27)],'#c48a3a',FO.LUEUR,8)
        else:FO.chiffre(mm,R,0,0,.5,str(int(g13.integers(1,9))),'#d8cba6',.03)
    for s in(-1,1):FO.tour(mm,H_((-18.2,0.,2.6+s*2.4)),0,0,[(.42,0),(.45,.12),(.34,.22),(.32,4.0),(.45,4.15),(.45,4.4),(0,4.42)],CL2,FO.PIERRE,14);FO.anneau(mm,H_((-18.2,3.6,2.6+s*2.4)),0,0,.32,.38,.12,OR,FO.LUEUR,18)
    FO.bloc(mm,(-18.2,4.65,2.6),(X1,up,Z1),(.5,.26,3.1),CL,FO.PIERRE,.08);FO.anneau(mm,(np.array([-17.66,5.4,2.6]),Z1,up,-X1),0,0,.7,.86,.10,OR,FO.LUEUR,24)
    # les lampes
    for x,y_,z,f,q,v in LAMPES:
        m=M_('lampes');Rr=mi.SOL(x,y_-.16,z);FO.tour(m,Rr,0,0,[(.10,0),(.15,.06),(.15,.24),(.10,.30)],ha.AMBRE,FO.LUEUR,8);FO.tour(m,Rr,0,0,[(.0,.44),(.20,.30),(.17,.28)],CL2,FO.PIERRE,9)
        h=next((h_ for h_ in np.arange(.2,5.,.1) if D1((x,y_+h_,z))>0),None)
        if h:FO.tube(m,[(x,y_+.28,z),(x,y_+h,z)],.016,'#c9b791',FO.MAT,3,False)
        else:b_=next((h_ for h_ in np.arange(.2,6.,.1) if D1((x,y_-h_,z))>0),2.4);FO.tour(m,H_((x,y_-b_,z)),0,0,[(.30,0),(.30,.14),(.10,.24),(.07,b_-.34),(.22,b_-.24),(.22,b_-.16),(0,b_-.14)],CL2,FO.PIERRE,10)
    for q in VIS_[6:-4:6]:                                             # au bord de la vis : de fines aiguilles qui défilent
        for s in(-1,1):p=np.array(q)+RC.rond(g13.uniform(0,6.28),2.2);D1(p+up*.6)<0 and aiguille(MD('vis'),p-up*.2,(g13.normal()*.3,1.,g13.normal()*.3),g13.uniform(.7,1.5),.13,'#2a3a5c')
    v,f,_,_=marching_cubes(D[::2,::2,::2],2.2,spacing=(PAS*2,)*3);v=v+LO;u_,inv=np.unique(f,return_inverse=True);v=v[u_];f=inv.reshape(-1,3)
    v,f=fs.simplify(v.astype('f4'),f.astype('i4'),target_reduction=max(0.,1-9000/len(f)));v=v.astype(float);ha.MAILLES['ombre_canyon']=mo=FO.M();mo.add(v,normale(v),'#000000',FO.MAT,f)
ha.habiller('observatoire',terre,{'OB9':dict(genre='camp',dens=.5),'':dict(genre='oume',propre=1,dens=0.)},extra)
# ------------------------------------------------------------------ la scène
S_PLUS=['[node name="Desert" type="MeshInstance3D" parent="."]\ntransform = '+tr(-60,-24.,60,0,2.4)+'\nmaterial_override = SubResource("mdune")\nscript = ExtResource("desert")\n']
for i,(x,y_,z,f,q,v) in enumerate(LAMPES):
    if v:S_PLUS.append(f'[node name="Lampe{i+1}" type="OmniLight3D" parent="."]\ntransform = {tr(x,y_,z)}\nlight_color = Color(1, 0.8, 0.5, 1)\nlight_energy = {1.05*f:.2f}\nomni_range = {q*1.45:.1f}\nomni_attenuation = 1.4\n')
EXT_PLUS=''.join(f'[ext_resource type="Script" path="res://scripts/{f}.gd" id="{i}"]\n' for i,f in(('chute','bloc_chute'),('porteuse','pierre_anneau'),('piece','piece'),('anneau','anneau'),('raccourci','raccourci'),('lentille','lentille'),('cristal_puits','cristal_puits'),('globe_oumara','globe_oumara'),('terminal','terminal'),('dalle','dalle_portail'),('eclats_portail','eclat_portail'),('grand_seuil','grand_seuil'),('desert','dunes_verre')))
EXT_PLUS+='[ext_resource type="Shader" path="res://shaders/dune.gdshader" id="sdune"]\n'
RACINE='\nvent = -15.0\nmines_attente = 9999.0'
REMPLACE=[('shader_parameter/grain = ExtResource("grain")\n\n[sub_resource type="Sky" id="sky"]','shader_parameter/grain = ExtResource("grain")\nshader_parameter/bas = -0.7\n\n[sub_resource type="Sky" id="sky"]'),('path="res://shaders/canyon.gdshader"','path="res://shaders/verre_noir.gdshader"'),('path="res://shaders/ciel_chutes.gdshader"','path="res://shaders/ciel.gdshader"'),('path="res://shaders/eau_figee.gdshader"','path="res://shaders/coulee_verre.gdshader"'),('path="res://scripts/canyon.gd"','path="res://scripts/observatoire.gd"'),
 ('[sub_resource type="ShaderMaterial" id="mloin"]','[sub_resource type="ShaderMaterial" id="mdune"]\nshader = ExtResource("sdune")\nshader_parameter/grain = ExtResource("grain")\nshader_parameter/facettes = ExtResource("facettes")\nshader_parameter/sable = 0.85\n\n[sub_resource type="ShaderMaterial" id="mloin"]'),
 ('fog_light_color = Color(0.66, 0.76, 0.8, 1)','fog_light_color = Color(0.56, 0.40, 0.40, 1)'),('fog_density = 0.0032','fog_density = 0.0015'),('ambient_light_color = Color(0.56, 0.64, 0.86, 1)','ambient_light_color = Color(0.56, 0.58, 0.74, 1)'),('ambient_light_energy = 0.56','ambient_light_energy = 0.60'),('light_color = Color(1, 0.93, 0.8, 1)','light_color = Color(1, 0.90, 0.74, 1)'),('light_energy = 0.7','light_energy = 0.95')]
NOM='Observatoire'
exec(open('outils/canyon_scene.py').read())
json.dump(dict(SOLEIL=P_(SOLEIL),LEN=[P_(p) for p,b in LEN],CRI=P_(CRI),TOU=P_(TOU),CTP=P_(CTP),BIV=P_(BIV),ESC=[P_(p) for p in ESC],VIS=[P_(p) for p in VIS_],CHARGES=CHARGES),open('/tmp/observatoire_reperes.json','w'))
