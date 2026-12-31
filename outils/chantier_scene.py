# suite de chantier.py : ce qui est construit (blocs habillés par outils/habillage.py), puis la scène
import re,blocs as BL,habillage as ha,mises_en_scene as mi,formes as FO
O=BL.O;B=BL.B;tr=BL.tr;PALE,DORE,SOMBRE,COQUE,ROUILLE,FERME=BL.PALE,BL.DORE,BL.SOMBRE,BL.COQUE,BL.ROUILLE,BL.FERME
def sol_(x,z):return np.asarray(x,float)*0+YF
BL.sol=sol_;rr=np.random.default_rng(12)
def terre(x,z):return YF
def noeud(g,n,p,script,plus,genre='Node3D',lacet=0.):O.append(f'[node name="{n}" type="{genre}" parent="{g}"]\ntransform = {tr(*p,lacet)}\nscript = ExtResource("{script}")\n{plus}\n')
def T_(a):return np.array([-math.sin(a*RAD),0.,-math.cos(a*RAD)])
def Bp(g,n,a,r0,r1,y0,y1,l,m,t=0.,o=(0.,0.)):
    """un bloc tourné vers le centre (ou vers o) : de r0 à r1, large de l, décalé de t le long de la paroi"""
    c=pol(a,(r0+r1)/2)+T_(a)*t;c=c+(o[0],0,o[1]);B(g,n,(c[0]-(r1-r0)/2,c[0]+(r1-r0)/2),(y0,y1),(c[2]-l/2,c[2]+l/2),m,a*RAD)
def travee(g,n,p,q,y,l,m,ep=.26,trous=()):
    """une passerelle droite entre deux points. trous : (de, à), en mètres depuis p, là où les planches manquent"""
    p,q=np.array(p,float),np.array(q,float);d=q-p;L=math.hypot(d[0],d[2]);d=d/L;s=0.
    for a,b in list(trous)+[(L,L)]:
        if a-s>.3:c=p+d*(s+a)/2;B(g,n,(c[0]-(a-s)/2,c[0]+(a-s)/2),(y-ep,y),(c[2]-l/2,c[2]+l/2),m,math.atan2(-d[2],d[0]))
        s=b
P_=lambda p:tuple(round(float(v),2) for v in p)
v_=lambda a,q,y:[float(v) for v in pol(a,q,y)]
DEPART=(0.,YH+.1,-46.5)
# --- la brèche : un tunnel étayé, puis toute la carrière d'un coup
g=BL.groupe('CB1_Breche')
for z in(-48.6,-44.4,-40.2):
    for s in(-1,1):B(g,'Etai',(s*1.95-.16,s*1.95+.16),(YH-.2,YH+3.5),(z-.18,z+.18),SOMBRE)
    B(g,'Etai',(-2.25,2.25),(YH+3.5,YH+3.86),(z-.2,z+.2),SOMBRE)
noeud(g,'VersLaCite',(0.,YH+1.8,-50.),'passage','taille = Vector3(5, 5, 2.0)\nvers = "cite"\ncode = "ci2"\nentree = "chantier"')
O.append(f'[node name="Arrivee_cite" type="Marker3D" parent="."]\ntransform = {tr(*DEPART)}\nmetadata/lacet = 3.1416\n')
BL.panneau(g,0.,YH+.6,-33.2,'La carrière de la Main Noire. Ça sent la poudre et la pierre neuve.',4.5)
# --- la tour de forage, au milieu : on y monte et on en part sur trois hauteurs
g=BL.groupe('CB2_Tour');DZ=-4.;o_=(0.,DZ);AK=lambda k:(90.-75.*(k-18))%360;YK=lambda k:YF+k*7./6
for x in(-3.9,3.9):
    for z in(-3.9,3.9):B(g,'Pylone',(x-.42,x+.42),(YF-.4,16.),(DZ+z-.42,DZ+z+.42),SOMBRE)
for y in(YB-.75,YC_-.75,YH-.75,15.6):
    for s in(-1,1):B(g,'Poutre',(-3.6,3.6),(y,y+.42),(DZ+s*3.9-.2,DZ+s*3.9+.2),ROUILLE);B(g,'Poutre',(s*3.9-.2,s*3.9+.2),(y,y+.42),(DZ-3.6,DZ+3.6),ROUILLE)
for k in range(1,18):
    if k%6:Bp(g,'Plancher',AK(k),1.75,3.75,YK(k)-.24,YK(k),2.05,ROUILLE,o=o_)
for k in(6,12,18):Bp(g,'Palier',AK(k),1.7,7.,YK(k)-.26,YK(k),3.2,ROUILLE,o=o_)
B(g,'Arbre',(-.55,.55),(YF-.4,15.6),(DZ-.55,DZ+.55),SOMBRE);B(g,'Moufle',(-1.5,1.5),(16.,17.6),(DZ-1.5,DZ+1.5),ROUILLE)
BL.panneau(g,3.,YF+.6,DZ+6.,'La tour de forage. Des planchers tournent jusqu\'en haut.',4)
# les passerelles : au nord vers la banquette, à l'ouest vers le camp, au sud vers les banquettes basses
g=BL.groupe('CB3_Passerelles')
travee(g,'Passerelle',(0,0,DZ-6.8),(0,0,-31.8),YH,2.,ROUILLE,trous=((6.2,10.1),))
travee(g,'Passerelle',(-6.8,0,DZ),v_(182.,25.4,0.),YC_,2.,ROUILLE,trous=((7.4,11.2),))
travee(g,'Passerelle',(0,0,DZ+6.8),v_(289.,18.4,0.),YB,1.9,ROUILLE);travee(g,'Passerelle',(-.6,0,DZ+6.6),v_(241.,18.6,0.),YB,1.9,ROUILLE,trous=((5.2,8.6),))
# --- la course du vide, au sud : deux grandes tôles où courir, une benne pendue entre les deux
def pan(g,a,face,y0,y1,l):
    Bp(g,'Tole',a,face,face+.5,y0,y1,l,COQUE);Bp(g,'Rail',a,face-.10,face+.02,y0+(y1-y0)*.42,y0+(y1-y0)*.42+.14,l-.4,ROUILLE)
FS=min(float(RW(a)) for a in(256.,262.,268.,287.,293.,299.))-1.1
g=BL.groupe('CB4_Vide')
for a in(262.5,292.):pan(g,a,FS,-2.4,5.6,9.4)
Bp(g,'Conteneur',277.3,FS-3.7,FS-.3,-2.2,0.,6.,COQUE)
BL.panneau(g,*v_(250.,28.,.6),'Le sol a sauté. Longe la tôle et saute : Soren court dessus. La benne tient bon.',4)
# --- la course des charges, à l'est : des bennes au bout de la grue
g=BL.groupe('CB5_Bennes');BENNES=[(41.2,33.8,6.1),(34.2,34.4,5.2),(27.6,34.8,4.3)]
for a,q,y in BENNES:Bp(g,'Conteneur',a,q-1.35,q+1.35,y-1.5,y,2.7,COQUE)
FE=min(float(RW(a)) for a in(15.,19.,23.))-.9;pan(g,19.3,FE,-.6,7.2,8.8)
BL.panneau(g,*v_(50.5,33.5,YH+.6),'La grue a laissé ses bennes en l\'air. De l\'une à l\'autre, on rejoint la mise à feu.',4)
# --- le camp des dynamiteurs, à l'ouest
g=BL.groupe('CB6_Camp');CA_,CR_=214.,34.4
Bp(g,'Mur',CA_,CR_+2.5,CR_+2.8,0.,2.9,5.2,ROUILLE);Bp(g,'Mur',CA_,CR_-2.5,CR_+2.5,0.,2.9,.3,COQUE,2.45);Bp(g,'Mur',CA_,CR_-2.5,CR_+2.5,0.,2.9,.3,ROUILLE,-2.45)
Bp(g,'Mur',CA_,CR_-2.8,CR_-2.5,0.,2.9,1.7,COQUE,1.75);Bp(g,'Mur',CA_,CR_-2.8,CR_-2.5,0.,2.9,1.7,ROUILLE,-1.75);Bp(g,'Toit',CA_,CR_-3.2,CR_+3.1,2.9,3.2,5.9,ROUILLE);Bp(g,'Dalle',CA_,CR_-2.6,CR_+2.6,-.3,.05,5.,SOMBRE)
Bp(g,'Table',CA_,CR_+.6,CR_+2.2,.72,.84,1.1,ROUILLE,1.3);Bp(g,'PiedTable',CA_,CR_+1.2,CR_+1.6,0.,.72,.4,SOMBRE,1.3);Bp(g,'Lit',CA_,CR_+.1,CR_+2.3,.35,.57,1.,SOMBRE,-1.7)
Bp(g,'Marche',CA_,CR_-1.2,CR_+.3,0.,1.5,1.3,ROUILLE,3.4)
def barricade(g,a,q,l,y,rad=False):c=pol(a,q);[Bp(g,'Barricade',a,q-(l/2 if rad else .21),q+(l/2 if rad else .21),y,y+1.08,.42 if rad else l,ROUILLE)]
for a,q,l in((189.,27.6,2.6),(203.,26.8,2.4),(229.,27.6,2.6),(242.,31.,2.4)):barricade(g,a,q,l,0.)
for a,q,e in((186.,35.6,1.3),(192.4,36.2,1.1),(226.4,35.8,1.4),(246.,33.6,1.2),(233.,36.2,1.2)):Bp(g,'Caisse',a,q-e/2,q+e/2,-.1,e,e,COQUE)
Bp(g,'Conteneur',238.5,33.6,36.2,-.2,2.3,5.2,COQUE)
BL.panneau(g,*v_(181.5,31.,.6),'Des caisses marquées d\'une flamme. Le camp des dynamiteurs.',4)
# des échafaudages relient les banquettes basses au reste
g=BL.groupe('CB7_Echafaudages')
def echafaudage(angles,r0,r1):
    for i,a in enumerate(angles):
        y=YB+1.4*(i+1);Bp(g,'Plancher',a,r0,r1,y-.22,y,3.1,ROUILLE)
        for q in(r0+.3,r1-.3):Bp(g,'Montant',a,q-.13,q+.13,YB-.2,y-.22,.26,SOMBRE,1.3);Bp(g,'Montant',a,q-.13,q+.13,YB-.2,y-.22,.26,SOMBRE,-1.3)
echafaudage((333.5,325.3,317.1,308.9),19.5,22.2);echafaudage((204.5,212.7,220.9,229.1),19.5,22.2)
for a,y1,q in((321.,-12.4,15.),(312.,-10.7,15.2),(303.,-9.,15.)):Bp(g,'Conteneur',a,q-1.25,q+1.25,YF-.2,y1,2.3,COQUE)
# --- la mise à feu, à l'est
g=BL.groupe('CB8_MiseAFeu');DET=pol(334.,28.2,YC_)
noeud(g,'Detonateur',P_(DET),'detonateur','',lacet=(334.+180.)*RAD+1.5708)
for a,q,l in((316.,28.,2.4),(323.5,31.6,2.6),(347.,28.,2.6),(359.,27.4,2.2)):barricade(g,a,q,l,0.)
Bp(g,'Conteneur',308.5,33.4,36.,-.2,2.3,5.4,COQUE);Bp(g,'Conteneur',317.5,35.,37.5,-.2,2.3,4.6,COQUE)
for a,q,e in((327.5,35.6,1.3),(331.6,36.,1.1),(344.,35.8,1.4),(3.,28.,1.2)):Bp(g,'Caisse',a,q-e/2,q+e/2,-.1,e,e,COQUE)
FOR=pol(353.,33.6);Bp(g,'Foreuse',353.,31.8,35.4,.55,2.3,2.2,ROUILLE);Bp(g,'Chenille',353.,31.6,35.6,0.,.75,.6,SOMBRE,1.15);Bp(g,'Chenille',353.,31.6,35.6,0.,.75,.6,SOMBRE,-1.15)
BL.panneau(g,*v_(336.5,29.6,.6),'Le fil descend jusqu\'à l\'éboulis du sud. Une seule poignée, et tout saute.',3.5)
# --- les galeries : des étais, des caisses, et un éboulis qu'il faut briser
g=BL.groupe('CB9_Galeries')
def etais(P,pas=4.2,l=3.2,h=3.0):
    Q=trace_(P,1.)
    for i in range(3,len(Q)-2,int(pas)):
        d=Q[i+1]-Q[i-1];a=math.degrees(math.atan2(-d[2],d[0]));y=Q[i][1];c=Q[i];n=np.array([-d[2],0,d[0]]);n/=np.linalg.norm(n)
        for s in(-1,1):p=c+n*s*(l/2-.12);B(g,'Etai',(p[0]-.15,p[0]+.15),(y-.4,y+h),(p[2]-.15,p[2]+.15),SOMBRE,a*RAD)
        B(g,'Etai',(c[0]-.17,c[0]+.17),(y+h,y+h+.3),(c[2]-l/2-.1,c[2]+l/2+.1),SOMBRE,a*RAD)
etais(G1);etais(G2);etais(GOUL[:2])
for dx,dz,e in((-3.4,-1.6,1.3),(-3.2,.2,1.1),(-1.2,3.7,1.3),(2.8,2.9,1.1)):B(g,'Caisse',(POUD[0]+dx-e/2,POUD[0]+dx+e/2),(POUD[1]-.1,POUD[1]+e),(POUD[2]+dz-e/2,POUD[2]+dz+e/2),COQUE,rr.uniform(-.3,.3))
c=pol(143.,48.9,6.);noeud(g,'Eboulis',(float(c[0]),7.1,float(c[2])),'barriere','taille = Vector3(0.7, 2.4, 2.8)\nbesoin = "charge"\nclaire = true','StaticBody3D',143.*RAD)
c=pol(118.,33.4,YF);noeud(g,'PorteBlindee',(float(c[0]),YF+1.55,float(c[2])),'barriere','taille = Vector3(0.5, 3.1, 3.2)\nbesoin = "percuteur"','StaticBody3D',118.*RAD)
BL.panneau(g,*v_(118.,31.,YF+.6),'Un blindage de la Main Noire, à fissures rouges. Ils y gardent quelque chose.',3)
BL.panneau(g,float(POUD[0]),POUD[1]+.6,float(POUD[2]),'La poudrière. Mieux vaut ne pas tirer n\'importe où.',3.5)
# --- le fond
g=BL.groupe('CB10_Fond')
for x,z,l,k in((13.,-17.,5.2,.4),(-16.,-15.,4.8,2.2),(24.5,-14.5,5.4,1.1)):
    B(g,'Conteneur',(x-l/2,x+l/2),(YF-.2,YF+2.3),(z-1.25,z+1.25),COQUE,k)
for a,q,l in((58.,18.,2.6),(122.,18.5,2.6),(20.,19.5,2.4),(160.,15.5,2.4),(262.,14.,2.6),(334.,10.5,2.4)):barricade(g,a,q,l,YF)
for a,q,e in((98.,27.6,1.4),(94.,28.2,1.1),(28.,24.,1.3),(140.,20.,1.2)):Bp(g,'Caisse',a,q-e/2,q+e/2,YF-.1,YF+e,e,COQUE)
p=pol(74.,27.4,YF+.75);noeud(g,'RoseVolee',P_(p),'toile','rayon = 2.4\nrebond = 22.8','StaticBody3D')
BL.panneau(g,*v_(76.,23.8,YF+.6),'Une toile rose, volée aux Oumé. Tendue comme ça, elle renvoie jusqu\'à l\'entrée.',4)
for x in(-3.1,3.1):B(g,'Pylone',(x-.35,x+.35),(YF-.3,YF+6.4),(28.4,29.1),SOMBRE)
B(g,'Poutre',(-3.6,3.6),(YF+6.,YF+6.6),(28.5,29.),ROUILLE)
# --- le cratère : la grande porte qu'ils n'arrivent pas à ouvrir
g=BL.groupe('CB11_Cratere')
for a in(38.,142.,222.,318.):barricade_=Bp(g,'Barricade',a,9.7,10.12,YF,YF+1.08,2.8,ROUILLE,o=(0.,CZ))
B(g,'PorteCratere',(-2.8,2.8),(YF-.1,YF+5.9),(42.,42.5),FERME)
PZ=CZ+RC-.3
for s in(-1,1):B(g,'Jambage',(s*3.6-.8,s*3.6+.8),(YF-1.,YF+8.6),(PZ-1.2,PZ+1.4),PALE)
B(g,'Linteau',(-5.2,5.2),(YF+8.4,YF+10.6),(PZ-1.4,PZ+1.4),PALE);B(g,'PorteScellee',(-3.,3.),(YF-.6,YF+8.5),(PZ-.4,PZ+.5),PALE)
BL.panneau(g,0.,YF+.6,PZ-2.6,'Une porte oumée. Trois semaines de dynamite, et pas une éraflure.',3.5)
noeud(g,'Boutefeu',(0.,YF+.05,CZ+6.),'boutefeu','','CharacterBody3D',math.pi)
O.append(f'[node name="Arrivee_cratere" type="Marker3D" parent="."]\ntransform = {tr(0.,YF+.1,CZ-RC+3.4)}\nmetadata/lacet = 3.1416\n')
# --- salles, objets
O.append('[node name="Salles" type="Node3D" parent="."]\n')
def boite_salle(c,d,y0,y1):return (float(c[0]-d),float(c[0]+d)),(y0,y1),(float(c[2]-d),float(c[2]+d))
BL.salle('cb7','La veine',*boite_salle(VEINE,3.6,5.4,10.),P_(VEINE+(0,.1,0)),0.,-22.,secret=True)
BL.salle('cb8','La réserve blindée',*boite_salle(BLIND,4.2,YF-.5,YF+4.2),P_(pol(118.,38.5,YF+.1)),0.,-22.,secret=True)
BL.salle('cb6','Le cratère',(-19.,19.),(YF-1.5,24.),(38.,77.),(0.,YF+.1,CZ-RC+3.4),3.14,-22.,'Le Boutefeu t\'attend')
BL.salle('cb0','La brèche',(-4.,4.),(YH-1.,YH+6.),(-52.,-36.4),DEPART,3.14,-22.,'La carrière est au bout')
BL.salle('cb4','Les galeries',(-58.,-34.),(-1.,11.),(-44.,18.),P_(pol(129.,41.,YH+.1)),2.,-22.,'Suis les lampes')
BL.salle('cb2','Le camp des dynamiteurs',(-42.,-6.),(-.6,6.),(-3.2,40.),P_(pol(183.,28.,.1)),-1.57,-22.,'Le fil part vers l\'est')
BL.salle('cb3','La mise à feu',(8.,46.),(-3.4,6.),(-8.6,40.),P_(pol(8.,30.,.1)),0.,-22.,'Trouve la poignée')
BL.salle('cb5','Le fond de la carrière',(-46.,46.),(YF-2.,-3.5),(-48.,42.),P_(pol(60.,22.,YF+.1)),0.,-22.,'L\'éboulis ferme le passage du sud')
BL.salle('cb1','La carrière',(-50.,54.),(-6.,30.),(-50.,42.),P_(pol(90.,34.,YH+.1)),3.14,-22.,'Tous les chemins descendent')
O.append('[node name="Objets" type="Node3D" parent="."]\n')
BL.objet('EclatVeine',*P_(VEINE+(0,.1,0)),6,'Éclat de mémoire oumé. Les Oumé avaient laissé la veine entière. Ils disaient qu\'elle dormait.')
BL.objet('ReserveBlindee',*P_(BLIND+(0,.05,0)),0,'Réserve d\'énergie : 20 points de plus, pour toujours.')
BL.objet('CarnetCabane',*P_(pol(CA_,CR_+.2)+T_(CA_)*-.2+(0,.1,0)),7,'Cahier du camp : « Le chef dit que la porte cédera à la prochaine charge. Il le dit depuis trois semaines. La porte, elle, ne dit rien. »')
BL.objet('CarnetPoudriere',*P_(POUD+(1.6,.05,-2.6)),7,'Écrit à la craie : « Règle numéro un : si le Boutefeu rit, cours. Règle numéro deux : il rit tout le temps. »')
O.append('[node name="Libres" type="Node3D" parent="."]\n')
def libre(n,k,p,t=1.):noeud('Libres',n,P_(p),'objet_libre',f'genre = "{k}"\ntaille = {t}','RigidBody3D',rr.uniform(0,6))
for i,(k,a,q,y) in enumerate((('bidon',196.,29.,.5),('bidon',231.,31.,.5),('bidon',311.,29.5,.5),('bidon',349.,30.4,.5),('caisse',221.,28.4,.5),('caisse',340.,33.,.5),('bidon',110.,21.,YF+.5),('bidon',40.,22.,YF+.5),('caisse',300.,15.,YF+.5),('roche',86.,20.,YF+.6))):libre(f'{k.capitalize()}{i+1}',k,pol(a,q,y),1.2 if k=='roche' else 1.)
# --- la Main Noire
O.append('[node name="Pirates" type="Node3D" parent="."]\n')
def poste(n,sa,p,k,**o):
    t=f'[node name="{n}" type="Marker3D" parent="Pirates"]\ntransform = {tr(*P_(p),o.get("yaw",0))}\nscript = ExtResource("apparition")\nsalle = "{sa}"\ngenre = "{k}"\n'
    if 'ronde' in o:t+='ronde = PackedVector3Array('+', '.join(', '.join('%.2f'%v for v in pol(a,q,o['y'])) for a,q in o['ronde'])+')\n'
    if o.get('bouclier'):t+='bouclier = true\n'
    if 'fixe' in o:t+='fixe = true\n'
    if 'qui' in o:t+=f'caractere = "{o["qui"]}"\n'
    if 'fait' in o:t+=f'activite = "{o["fait"]}"\n'
    if 'prev' in o:t+='prevenir = Vector3(%.2f, %.2f, %.2f)\n'%tuple(o['prev'])
    O.append(t)
Y0=.1;pv=pol(209.,30.,Y0)
poste('Camp1','cb2',pol(193.,29.5,Y0),'rodeur',qui='gars',y=Y0,ronde=[(188.,30.),(203.,30.),(203.,28.4),(188.,33.)],prev=pv)
poste('Camp2','cb2',pol(224.,31.4,Y0),'rodeur',yaw=1.2,qui='meneur',fait='bras_croises')
poste('Camp3','cb2',pol(226.5,32.,Y0),'rodeur',yaw=2.8,qui='bleu',fait='assis',prev=pv)
poste('Feu1','cb3',pol(327.,30.,Y0),'rodeur',yaw=-.6,qui='dur',bouclier=1,fait='garde')
poste('Feu2','cb3',pol(341.,31.4,Y0),'rodeur',qui='gars',y=Y0,ronde=[(341.,31.),(356.,29.6),(352.,28.6),(338.,30.)],prev=pol(330.,31.,Y0))
poste('Guet1','cb3',pol(346.,27.,6.),'guetteur')
poste('Poudre1','cb4',POUD+(1.,.1,1.),'rodeur',yaw=1.,qui='gars',fait='repare')
poste('Fond1','cb5',pol(79.,21.5,YF+.1),'rodeur',qui='dur',y=YF+.1,ronde=[(79.,21.5),(92.,24.),(106.,24.),(90.,18.5)])
poste('Fond2','cb5',pol(142.,16.5,YF+.1),'rodeur',yaw=2.,qui='gars',fait='appuye')
poste('Fond3','cb5',pol(120.,12.,YF+7.),'crecelle')
# --- habillage
def extra(ch):
    r=np.random.default_rng(4);import details as De;up=np.array([0,1.,0]);AC,NO,CU,CR,OR,BL_=ha.ACIER,ha.NOIR,ha.CUIR,ha.CREME,ha.ORANGE,ha.BLEUN
    def secteur_(p):
        """le coin de la carrière où l'on range un détail : le script ne montre que ceux qui sont proches"""
        p=np.asarray(p,float);return 'cratere' if p[2]>39 else 'fond' if p[1]<-8 else 'camp' if p[0]<-6 and p[1]<5.5 and p[2]>-6 else 'feu' if p[0]>6 and p[1]<5.5 and p[2]>-12 else 'mine' if p[0]<-34 else 'haut'
    M_=lambda n,p:ha.MAILLES.setdefault(f'grand_{n}_{secteur_(p)}',FO.M())
    R_=lambda p,a=0.:(np.array(p,float),np.array([math.cos(a),0,-math.sin(a)]),up,np.array([math.sin(a),0,math.cos(a)]))
    # les rails, de la banquette du nord au camp, et leurs traverses ; deux wagonnets pleins de gravats
    def hr(a):return YH*min(1.,max(0.,(178.-a)/28.)) if a>150 else YH
    A_=np.arange(97.,190.,1.1)
    for s in(-.55,.55):
        P=[pol(a,34.4+s,hr(a)+.09) for a in A_];FO.tube(M_('rails',P[0]),P,.055,AC,FO.NU,4)
    for a in np.arange(97.,190.,2.):c=pol(a,34.4,hr(a)+.03);t=a*RAD;FO.bloc(M_('rails',c),c,(np.array([math.cos(t),0,-math.sin(t)]),up,T_(a)),(.95,.05,.13),'#5a4030',FO.MAT,.01)
    def wagonnet(c,a,pente_=0.):
        m=M_('wagons',c);t=a*RAD;U=np.array([math.cos(t),0,-math.sin(t)]);V=T_(a)*math.cos(pente_)+up*math.sin(pente_);W=np.cross(V,U);W*=np.sign(W[1]);c=np.array(c,float)
        for s in(-1,1):
            FO.bloc(m,c+W*.95+U*s*.62,(U,W,V),(.06,.45,.95),OR,FO.PEINT,.02);FO.bloc(m,c+W*.95+V*s*.95,(U,W,V),(.62,.45,.06),BL_,FO.PEINT,.02)
            for q in(-.6,.6):FO.tour(m,(c+W*.26+U*s*.55+V*q,V,W,U*s),0,0,[(.0,.06),(.22,.06),(.26,.0),(.26,-.05),(0,-.05)],AC,FO.NU,10)
        FO.bloc(m,c+W*.52,(U,W,V),(.60,.06,.92),NO,FO.MAT,.01)
        for i in range(16):p=c+W*(1.28+r.uniform(-.1,.12))+U*r.uniform(-.45,.45)+V*r.uniform(-.8,.8);e=r.uniform(.14,.30);FO.bloc(m,p,(FO.unit(r.normal(size=3)),FO.unit(r.normal(size=3)),FO.unit(r.normal(size=3))),(e,e*.8,e*.9),['#d9c6a4','#c7b18c','#e6d6b6'][i%3],FO.PIERRE,.05)
    wagonnet(pol(112.,34.4,YH),112.);wagonnet(pol(184.,34.4,0.),184.)
    # la grue, plantée sur le plateau : le mât, la flèche, et ses câbles jusqu'aux bennes
    m=ha.MAILLES.setdefault('grand_grue_loin',FO.M());G0=pol(30.,47.5,19.);
    def poutre_(m,a,b,q,c):
        a,b=np.array(a,float),np.array(b,float);d=FO.unit(b-a);u=FO.unit(np.cross(d,up if abs(d[1])<.9 else [1.,0,0]));v=np.cross(d,u);L=np.linalg.norm(b-a);n=max(2,int(L/(q*2.2)))
        for x in(-1,1):
            for y in(-1,1):FO.tube(m,[a+(u*x+v*y)*q/2,b+(u*x+v*y)*q/2],q*.075,c,FO.PEINT,4,False)
        for i in range(n):
            p0,p1=a+d*L*i/n,a+d*L*(i+1)/n
            for x in(-1,1):s=1 if i%2 else -1;FO.tube(m,[p0+(u*x+v*s)*q/2,p1+(u*x-v*s)*q/2],q*.045,FO.ton(c,.8),FO.PEINT,3,False);FO.tube(m,[p0+(v*x+u*s)*q/2,p1+(v*x-u*s)*q/2],q*.045,FO.ton(c,.8),FO.PEINT,3,False)
    HM=G0+up*15.;BT=pol(36.,20.,HM[1]+1.5);poutre_(m,G0-up*2,HM,1.5,'#c8703a');poutre_(m,HM,BT,1.1,'#c8703a');poutre_(m,HM,HM+(HM-BT)*(1,0,1)*.28,1.1,'#c8703a');cp=HM+FO.unit((HM-BT)*(1,0,1))*7.;FO.bloc(m,cp,(FO.unit((HM-BT)*(1,0,1)),up,[0,0,1.]),(1.2,1.,1.),BL_,FO.PEINT,.08)
    FO.bloc(m,HM+up*1.4,(up,[1.,0,0],[0,0,1.]),(1.2,.9,.9),'#d8c49a',FO.PEINT,.08);FO.tube(m,[HM+up*4.,BT],.05,NO,FO.MAT,4,False);FO.tube(m,[HM+up*4.,HM+up*1.],.12,'#c8703a',FO.PEINT,4)
    for a,q,y in BENNES:
        c=pol(a,q,y);t=.18+.5*(np.linalg.norm((c-HM)*(1,0,1))/np.linalg.norm((BT-HM)*(1,0,1)));h=np.array([c[0],HM[1]+.4,c[2]]);hk=c+up*2.2;FO.tube(m,[hk,h],.045,NO,FO.MAT,4,False)
        for sx in(-1,1):
            for sz in(-1,1):FO.tube(m,[c+pol(a,1.)*sx*1.2+T_(a)*sz*1.2,hk],.03,NO,FO.MAT,3,False)
        FO.bloc(m,hk,(up,[1.,0,0],[0,0,1.]),(.22,.12,.12),OR,FO.PEINT,.02)
    # la benne du vide : ses chaînes montent jusqu'au bord
    c=pol(277.3,FS-1.7,0.)
    for sx in(-1,1):
        for sz in(-1,1):p=c+pol(277.3,1.)*sx*1.4+T_(277.3)*sz*2.3;FO.tube(M_('cables',c),[p,p+up*19.+pol(277.3,1.)*3.4],.05,NO,FO.MAT,4,False)
    # la tour : croisillons, échelle, tuyaux, guirlande de lampes
    m=ha.MAILLES.setdefault('grand_tour',FO.M())
    for y0 in np.arange(YF,14.,7.):
        for s in(-1,1):
            for a_,b_ in(((-3.9,s*3.9),(3.9,s*3.9)),((s*3.9,-3.9),(s*3.9,3.9))):
                for u,w in((0,1),(1,0)):FO.tube(m,[(a_[0],y0+.5+5.6*u,DZ+a_[1]),(b_[0],y0+.5+5.6*w,DZ+b_[1])],.055,'#565d69',FO.PEINT,4,False)
    for k in range(22):FO.anneau(m,(np.array([0,YF+1.+k*1.35,DZ]),np.array([1.,0,0]),np.array([0,0,-1.]),up),0,0,.56,.86,.16,OR if k%4 else CR,FO.PEINT,12)
    for s in(-1,1):FO.tube(m,[(s*.9,15.,DZ+1.2),(s*1.2,8.,DZ+1.5),(s*.95,1.,DZ+1.2),(s*1.3,-6.,DZ+1.4),(s*1.,YF+.3,DZ+1.6)],.09,NO,FO.MAT,6)
    mi.banniere(m,(0.,14.6,DZ-4.4),(1.,0,0),3.2,5.4,BL_,r);mi.banniere(m,(0.,14.6,DZ+4.4),(-1.,0,0),3.2,5.4,OR,r)
    # sous les passerelles, des câbles ; dessus, des garde-corps de corde, là où les planches tiennent
    def garde(p,q,y,l,trous=()):
        p,q=np.array(p,float),np.array(q,float);p[1]=q[1]=y;d=q-p;L=np.linalg.norm(d);d/=L;n=np.array([-d[2],0,d[0]]);s=0.;m=M_('cordes',(p+q)/2)
        for a,b in list(trous)+[(L,L)]:
            for c in(-1,1):
                K=max(1,int((a-s)/2.6));X_=[p+d*(s+(a-s)*i/K)+n*c*(l/2-.06) for i in range(K+1)]
                for x in X_:FO.tube(m,[x-up*.2,x+up*.95],.045,'#6b5a4a',FO.MAT,5)
                for x0,x1 in zip(X_,X_[1:]):FO.tube(m,FO.pend(x0+up*.9,x1+up*.9,.14,4),.022,'#c9b791',FO.MAT,3,False)
            s=b
    garde((0,0,DZ-6.8),(0,0,-31.2),YH,2.,((6.2,10.1),));garde((-6.8,0,DZ),v_(182.,25.4,0.),YC_,2.,((7.4,11.2),));garde((0,0,DZ+6.8),v_(289.,18.4,0.),YB,1.9);garde((-.6,0,DZ+6.6),v_(241.,18.6,0.),YB,1.9,((5.2,8.6),))
    # le fil des mines : du détonateur au bouchon, il court sur des piquets, saute le vide, et se sépare en trois
    m=ha.MAILLES.setdefault('grand_fil',FO.M());fil=[DET+(.0,.5,0)]+[pol(a,25.4,.75) for a in(327.,319.,311.,304.)]+[pol(296.,25.,-3.),pol(288.,26.5,-7.4),pol(280.,27.6,YF+5.4),np.array([1.,YF+5.2,30.2])]
    for a,b in zip(fil,fil[1:]):FO.tube(m,FO.pend(a,b,.35,6),.035,NO,FO.MAT,4)
    for p in fil[1:5]:FO.tube(m,[p-up*.8,p+up*.1],.05,'#6b5a4a',FO.MAT,5);FO.bloc(m,p+up*.06,(up,[1.,0,0],[0,0,1.]),(.10,.09,.09),OR,FO.PEINT,.02)
    global FIL_;FIL_=[P_(p) for p in fil]
    # les bannières, les guirlandes de fanions et d'ampoules
    for a,q,y,w,h,c in((106.,31.2,YH-.4,2.4,4.6,OR),(70.,31.2,YH-.4,2.4,4.6,BL_)):T=T_(a);mi.banniere(M_('etendards',pol(a,q,y)),pol(a,q-.35,y),T,w,h,c,r)
    m=M_('etendards',(0,0,0))
    for a0,q0,y0,a1,q1,y1,fl in((90.,30.8,YH+4.2,90.,8.,14.6,1.6),(180.,26.,6.,180.,4.,13.8,1.8),(330.,25.5,5.8,330.,4.,13.8,1.8),(236.,26.,5.6,236.,4.4,13.8,1.8)):mi.fanions(m,pol(a0,q0,y0),pol(a1,q1,y1)+(0,0,DZ),fl,r,13)
    for a,q,y in((236.,26.,5.6),(180.,26.,6.),(330.,25.5,5.8)):FO.tube(m,[pol(a,q,-.2),pol(a,q,y+.2)],.10,'#6b5a4a',FO.MAT,6)
    # le camp : une grande bâche, le feu, des tourets, des bidons, des caissettes, des affaires partout
    c=pol(222.,31.2);m=M_('camp',c);Q=[pol(a,q,y) for a,q,y in((213.,28.6,3.3),(231.,28.6,3.),(232.,34.4,3.6),(217.8,37.4,3.9))];mi.bache(m,Q,OR,r,.7)
    for q in Q:FO.tube(m,[q*(1,0,1),q+up*.1],.08,'#6b5a4a',FO.MAT,6)
    c=pol(222.6,29.8);mi.feu(m,c[0],0.,c[2],r)
    for a,q,y,e in((190.6,33.6,0.,.62),(247.4,30.4,0.,.72),(330.4,32.6,0.,.62),(312.6,31.,0.,.7),(64.,24.,YF,.72),(134.,24.,YF,.6),(172.,16.,YF,.62)):c=pol(a,q,y);mi.touret(M_('camp',c),c[0],y,c[2],r.uniform(0,6),e,e*1.3,r)
    D_=[(188.6,36.4,0.,De.bidons),(200.,35.6,0.,De.caissettes),(230.,33.4,0.,De.caissettes),(244.2,34.8,0.,De.bidons),(250.4,30.6,0.,De.ferraille),(206.,36.6,0.,De.bidons),(222.,36.4,0.,De.caissettes),(208.4,31.,0.,De.caissettes),
        (306.,30.6,0.,De.bidons),(321.,34.,0.,De.caissettes),(335.4,36.4,0.,De.bidons),(340.,35.,0.,De.caissettes),(348.6,36.6,0.,De.ferraille),(359.,35.8,0.,De.caissettes),(6.,33.8,0.,De.bidons),(325.,27.,0.,De.caissettes),
        (56.,36.6,YH,De.caissettes),(64.,36.2,YH,De.bidons),(76.,36.8,YH,De.ferraille),(102.,37.,YH,De.caissettes),(118.,37.2,YH,De.bidons),(134.,37.2,YH,De.ferraille),(144.,36.8,YH,De.caissettes),(83.,32.4,YH,De.caissettes),
        (45.,29.,YF,De.bidons),(84.,29.4,YF,De.caissettes),(108.,29.6,YF,De.ferraille),(132.,29.4,YF,De.bidons),(24.,33.6,YF,De.caissettes),(16.,36.,YF,De.ferraille),(210.,14.6,YF,De.bidons),(330.,14.8,YF,De.caissettes),(250.,22.6,YF,De.ferraille),(292.,24.6,YF,De.bidons),
        (200.,18.8,YB,De.caissettes),(238.,19.4,YB,De.bidons),(292.,19.4,YB,De.caissettes),(338.,19.,YB,De.ferraille)]
    for a,q,y,f in D_:
        p=pol(a,q,y+.02)
        if dens(p[None]+(0,.5,0))[0]<-.15:f(M_('affaires',p),R_(p,a*RAD-1.5708+r.uniform(-.5,.5)),None,r,{})
    for p,f in((POUD+(3.4,.02,.8),De.bidons),(POUD+(-.2,.02,-4.),De.caissettes),(POUD+(-3.6,.02,2.2),De.caissettes)):f(M_('affaires',p),R_(p,r.uniform(0,6)),None,r,{})
    for a,q in((38.,12.8),(100.,13.2),(158.,12.6),(196.,12.8),(250.,12.9),(300.,12.6),(345.,12.8)):p=np.array([0,YF+.02,CZ])+pol(a,q);[De.bidons,De.caissettes,De.ferraille][int(r.integers(3))](M_('affaires',p),R_(p,a*RAD-1.5708),None,r,{})
    # des tas de gravats au pied des parois, et de grosses dalles de pierre taillée
    for a,q,y,e in((40.,33.,YF,1.7),(56.,28.6,YF,1.3),(92.,29.4,YF,1.2),(112.,29.,YF,1.1),(146.,28.,YF,1.4),(262.,27.4,YF,1.3),(290.,27.,YF,1.2),(18.,33.,YF,1.6),(0.,24.,YF-7+7.,1.),(240.,20.,YB,1.),(300.,20.,YB,1.),(120.,36.6,YH,1.1),(60.,33.,YH,1.),(196.,37.,0.,1.),(322.,37.4,0.,1.1),(352.,37.2,0.,1.1),(252.,32.,0.,.9)):
        c=pol(a,q,y);m=M_('gravats',c)
        if dens(c[None]+(0,.6,0))[0]>-.1:continue
        for i in range(int(16*e)):
            d=r.normal(size=2)*e*.75;h=max(0.,e*.75-np.hypot(*d)*.55);k=r.uniform(.12,.42)*(1.3-.4*np.hypot(*d)/e if np.hypot(*d)<e*2 else .5);p=c+np.array([d[0],h*r.uniform(.3,1.),d[1]])
            if dens(p[None])[0]<-.05:FO.bloc(m,p,(FO.unit(r.normal(size=3)),FO.unit(r.normal(size=3)),FO.unit(r.normal(size=3))),(k,k*.7,k*.85),['#d9c6a4','#c7b18c','#e6d6b6','#b7a488'][int(r.integers(4))],FO.PIERRE,.06)
    # les charges posées dans les parois : des bâtons au fond de trous alignés, leurs fils qui pendent
    for a0,y,n in((58.,1.,5),(82.,-4.,6),(120.,-2.,6),(262.,8.6,4),(292.,8.4,4),(222.,8.,6),(330.,8.,6),(6.,6.8,4)):
        P=[]
        for i in range(n):
            a=a0+i*3.1;q=next((s_ for s_ in np.arange(16.,46.,.25) if dens(pol(a,s_,y)[None])[0]>0),None)
            if q is None or q<17:continue
            p=pol(a,q-.05,y+r.uniform(-.25,.25));U=pol(a,1.);m=M_('charges',p);P.append(p)
            for t in(-.09,.09,0.):FO.tube(m,[p+T_(a)*t+up*(.07 if t==0 else -.05)+U*.2,p+T_(a)*t+up*(.07 if t==0 else -.05)-U*.28],.055,'#b8431f',FO.PEINT,5)
            FO.anneau(m,(p-U*.05,T_(a),up,-U),0,0,.17,.20,.06,NO,FO.MAT,7)
        for b,c in zip(P,P[1:]):FO.tube(M_('charges',b),FO.pend(b-pol(a0,.3),c-pol(a0,.3),.5,5),.022,NO,FO.MAT,3,False)
    # la foreuse à chenilles : son bras pointe vers la paroi
    m=M_('foreuse',FOR);c=FOR+up*2.3;U=pol(353.,1.);poutre_(m,c-U*.6,c+U*1.5+up*1.6,.6,'#c8703a');b=c+U*1.5+up*1.6;poutre_(m,b-up*2.4+U*.2,b+up*2.8-U*1.2,.42,'#2f3e58');FO.tube(m,[b-up*2.3+U*.2,b-up*3.+U*1.1],.14,AC,FO.NU,8);FO.bloc(m,c+up*.5-U*.9+T_(353.)*.4,(U,up,T_(353.)),(.5,.6,.5),BL_,FO.PEINT,.05)
    for s in(-1,1):
        for i in range(5):FO.tour(m,(FOR+U*(-1.5+i*.75)+up*.38+T_(353.)*s*1.46,U,up,T_(353.)*s),0,0,[(.0,.05),(.24,.05),(.28,0),(.28,-.02)],OR if i%2 else AC,FO.PEINT,10)
    # les lanternes : une cage de fer, une flamme ambrée
    for x,y_,z,f,q,v in PROJ:
        m=M_('lampes',(x,y_,z));c=np.array([x,y_,z]);d=FO.unit(np.array([0,YF+1.5,CZ])-c);u=FO.unit(np.cross(d,up));w=np.cross(u,d)
        for t in(0.,2.09,4.19):FO.tube(m,[(x,y_-.7,z),(x+.8*math.cos(t),YF,z+.8*math.sin(t))],.05,NO,FO.MAT,5)
        FO.tube(m,[(x,y_-1.4,z),c-up*.3],.06,AC,FO.NU,6);FO.bloc(m,c,(u,w,d),(.52,.36,.16),OR,FO.PEINT,.04);FO.plaque(m,(c+d*.17,-u,w,d),0,0,.44,.28,'#ffe9b8',FO.LUEUR,.0)
        for s_ in(-1,0,1):FO.bloc(m,c+d*.19+u*s_*.24,(u,w,d),(.015,.30,.015),NO,FO.PEINT,.0)
    for x,y_,z,f,q,v in LAMPES[:-len(PROJ)]:
        m=M_('lampes',(x,y_,z));Rr=mi.SOL(x,y_-.16,z);FO.tour(m,Rr,0,0,[(.10,0),(.12,.04),(.12,.28),(.10,.32)],ha.AMBRE,FO.LUEUR,8);FO.tour(m,Rr,0,0,[(.17,-.06),(.17,.0),(.0,.0)],NO,FO.PEINT,8);FO.tour(m,Rr,0,0,[(.0,.46),(.20,.32),(.17,.30)],OR,FO.PEINT,8)
        for t in range(4):a_=t*1.5708;FO.tube(m,[(x+.15*math.cos(a_),y_-.18,z+.15*math.sin(a_)),(x+.15*math.cos(a_),y_+.18,z+.15*math.sin(a_))],.012,NO,FO.MAT,3,False)
        FO.tube(m,[(x,y_+.28,z),(x,y_+.95,z)],.018,NO,FO.MAT,3,False)
    # la porte oumée du cratère : des cercles gravés, l'or qui luit encore, pas une éraflure
    m=ha.MAILLES.setdefault('grand_porte_cratere',FO.M());Rr=(np.array([0.,YF+4.4,PZ-.44]),np.array([-1.,0,0]),up,np.array([0,0,-1.]))
    for q0,q1,c,k,e in((2.35,2.7,'#cfc5b2',FO.PIERRE,.12),(2.18,2.28,'#e0a83c',FO.LUEUR,.14),(1.3,1.62,'#3a4a68',FO.PIERRE,.12),(1.14,1.22,'#e0a83c',FO.LUEUR,.14),(.42,.62,'#cfc5b2',FO.PIERRE,.12)):FO.anneau(m,Rr,0,0,q0,q1,e,c,k,26)
    FO.disque(m,Rr,0,0,.20,'#e0a83c',FO.LUEUR,12,.14)
    for i in range(12):a_=i*math.pi/6;FO.bloc(m,FO.pt(Rr,math.cos(a_)*1.9,math.sin(a_)*1.9,.06),(Rr[1]*math.cos(a_)+Rr[2]*math.sin(a_),Rr[2]*math.cos(a_)-Rr[1]*math.sin(a_),Rr[3]),(.16,.05,.07),'#cfc5b2',FO.PIERRE,.02)
    for s in(-1,1):FO.bloc(m,FO.pt(Rr,s*2.8,-1.4,.04),(Rr[1],Rr[2],Rr[3]),(.05,2.6,.03),'#e0a83c',FO.LUEUR,.01)
    def mur_c(a,y,m_=.3):
        """la paroi du cratère, à cet angle et cette hauteur"""
        q=next((s_ for s_ in np.arange(10.,26.,.2) if dens((np.array([0,0,CZ])+pol(a,s_,y))[None])[0]>0),18.);return np.array([0,0,CZ])+pol(a,q-m_,y)
    for a,c in((238.,OR),(302.,BL_),(196.,BL_),(344.,OR)):p=min((mur_c(a,y_,.35) for y_ in(YF+8.6,YF+6.,YF+4.)),key=lambda p_:np.hypot(p_[0],p_[2]-CZ));mi.banniere(M_('etendards',(0,YF,CZ)),(p[0],YF+8.8,p[2]),T_(a),2.4,5.,c,r)
    # --- la densité : tout ce qu'un chantier laisse traîner
    def pmur(a,y,m_=.25,q0=16.):
        q=next((s_ for s_ in np.arange(q0,46.,.2) if dens(pol(a,s_,y)[None])[0]>0),None);return None if q is None else pol(a,q-m_,y)
    PAL_=['#d9c6a4','#c7b18c','#e6d6b6','#b7a488']
    def pile(p,a,n):
        """des blocs de pierre taillés, empilés de travers"""
        m=M_('pierres',p);t=a*RAD;h=0.
        for k in range(n):
            w,e,d=r.uniform(.55,.95),r.uniform(.24,.38),r.uniform(.45,.7);b=t+r.uniform(-.25,.25);U=np.array([math.cos(b),0,-math.sin(b)]);V=np.array([math.sin(b),0,math.cos(b)]);c=np.array(p,float)+up*(h+e)+U*r.uniform(-.12,.12)
            FO.bloc(m,c,(U,up,V),(w,e,d),PAL_[int(r.integers(4))],FO.PIERRE,.05);h+=2*e
            if k%3==1:h+=.1;[FO.bloc(m,c+up*(e+.05)+U*s*w*.6,(U,up,V),(.07,.05,d*1.05),'#6b4a35',FO.MAT,.01) for s in(-1,1)]
    for a,q,y,n in((63.,20.,YF,3),(66.5,20.6,YF,2),(98.,20.5,YF,4),(101.,22.5,YF,2),(148.,25.6,YF,3),(168.,14.8,YF,2),(240.,12.5,YF,3),(352.,24.,YF,3),(12.,30.,YF,4),(16.,31.5,YF,2),(34.,29.,YF,3),(48.,34.,YF,3),
        (198.,37.,0.,3),(236.,30.,0.,2),(246.6,36.,0.,3),(304.,29.5,0.,2),(329.,33.6,0.,3),(346.,36.8,0.,3),(9.,36.4,0.,3),(58.,37.,YH,3),(71.,33.,YH,2),(110.,37.4,YH,3),(139.,37.6,YH,3),(147.,33.4,YH,2),(207.,19.6,YB,2),(296.,21.5,YB,3),(329.,22.8,YB,2)):
        p=pol(a,q,y)
        if dens(p[None]+(0,.8,0))[0]<-.5:pile(p,a+r.uniform(-30,30),n)
    # des planches volantes, pendues au bord du plateau, avec les outils laissés dessus
    for a,y in((57.,12.5),(108.,13.),(133.,12.),(192.,8.6),(233.,9.),(253.,10.5),(286.,11.),(322.,9.),(343.,8.4),(9.,10.)):
        p=pmur(a,y,1.1,24.)
        if p is None:continue
        m=M_('volantes',p);T=T_(a);U=pol(a,1.);w=r.uniform(1.6,2.4)
        for s in(-.28,.0,.28):FO.bloc(m,p+U*s,(T,up,U),(w,.04,.13),['#8c5a3c','#7a5a3a','#9a6a44'][int(r.integers(3))],FO.MAT,.01)
        for s in(-1,1):
            for q in(-.4,.4):FO.tube(m,[p+T*s*(w-.15)+U*q,p+T*s*(w-.15)+U*(q*.4+1.6)+up*(20.-y)],.025,'#c9b791',FO.MAT,3,False)
        for k in range(3):FO.tour(m,(p+T*r.uniform(-w*.7,w*.7)+up*.05,T,-U,up),0,0,[(.13,0),(.15,.24),(.12,.26)],[OR,BL_,CR][k],FO.PEINT,8)
    # de gros tuyaux d'air, cerclés, qui soufflent la poussière hors des galeries
    def gaine_(P,q=.34):
        m=M_('gaines',P[0]);P=[np.array(p,float) for p in P if p is not None];FO.tube(m,P,q,OR,FO.MAT,9)
        L=trace_(P,1.5)
        for a,b in zip(L[:-1],L[1:]):d=FO.unit(b-a);u=FO.unit(np.cross(d,up));FO.anneau(m,(a,u,np.cross(d,u),d),0,0,q*.96,q*1.13,.09,'#8c4a34',FO.MAT,9)
    gaine_([pmur(a,YH+3.3+.25*math.sin(a),.5) for a in np.arange(131.,152.,3.)]);gaine_([pmur(a,3.6+.2*math.sin(a*1.3),.5,26.) for a in np.arange(202.,181.,-3.)]);gaine_([pmur(a,3.4+.2*math.sin(a),.5,26.) for a in np.arange(322.,349.,3.)]);gaine_([pmur(a,YF+3.4+.2*math.sin(a),.5,20.) for a in np.arange(122.,146.,3.)])
    # des échelles contre les parois, des numéros de front de taille peints en grand, des ampoules le long des banquettes
    for a,y0,h in((60.,YF,8.),(127.,YF,9.),(33.,YF,7.),(248.,YB,6.),(345.,YF,6.4),(205.,0.,6.),(357.,0.,6.6),(80.,YH,6.)):
        p,q=pmur(a,y0+.6,.5),pmur(a,y0+h,.25)
        if p is None or q is None:continue
        m=M_('echelles',p);p=p*(1,0,1)+up*y0;T=T_(a)
        for s in(-1,1):FO.tube(m,[p+T*s*.28,q+T*s*.28],.045,'#8c5a3c',FO.MAT,5)
        for k in np.arange(.06,.98,.36/h):c=p*(1-k)+q*k;FO.tube(m,[c-T*.28,c+T*.28],.03,'#a9764c',FO.MAT,4,False)
    for a,y,n in((66.,-1.5,'4'),(114.,-3.,'7'),(262.,-8.,'2'),(196.,6.6,'5'),(340.,6.4,'1'),(28.,-6.,'3')):
        p,q=pmur(a,y,.04),pmur(a,y+1.2,.04)
        if p is None or q is None:continue
        T=T_(a);v=FO.unit(q-p);n_=np.cross(T,v);n_*=-np.sign(n_@pol(a,1.));Rr=((p+q)/2+n_*.35,np.cross(v,n_),v,n_);m=M_('numeros',p);FO.pave(m,Rr,0,0,.95,1.15,.05,CR,FO.PEINT,.03);FO.chiffre(m,Rr,0,0,1.5,n,'#a3341c',.06)
    for (a0,q0,y0),(a1,q1,y1),n in(((186.,30.,2.9),(200.,29.6,3.1),9),((200.,29.6,3.1),(212.,30.6,3.2),8),((304.,31.4,3.),(318.,31.,3.1),9),((318.,31.,3.1),(334.,31.4,3.),10),((334.,31.4,3.),(350.,30.8,3.1),10),((58.,32.6,YH+3.),(76.,32.6,YH+3.),10),((104.,32.6,YH+3.),(122.,32.6,YH+3.),10),((122.,32.6,YH+3.),(140.,32.6,YH+3.),10),((60.,24.,YF+3.2),(84.,25.4,YF+3.2),10),((108.,24.,YF+3.2),(132.,23.4,YF+3.2),10)):
        A0,A1=pol(a0,q0,y0),pol(a1,q1,y1);m=M_('ampoules',A0);mi.ampoules(m,A0,A1,.7,r,n)
        for p in(A0,A1):FO.tube(m,[p*(1,0,1)+up*(y0-3.2),p+up*.1],.06,'#6b5a4a',FO.MAT,5)
    # des sacs de sable au pied des barricades, des fanions qui marquent les trous de mine
    for a,q,y in((189.,28.4,0.),(229.,28.4,0.),(323.5,32.4,0.),(347.,28.8,0.),(58.,18.8,YF),(122.,19.3,YF),(20.,20.3,YF)):
        T=T_(a);U=pol(a,1.);m=M_('sacs',pol(a,q,y))
        for k in range(2):
            for i in range(4-k):c=pol(a,q+.12*k,y+.14+.25*k)+T*((i-(3-k)/2)*.56+r.uniform(-.04,.04));FO.tour(m,(c-T*.30,U,up,T),0,0,[(.02,0),(.15,.06),(.17,.30),(.15,.54),(.02,.60)],['#b59a6c','#a88c60','#c2a878'][int(r.integers(3))],FO.MAT,7)
    for a,q,y in [(a,q,YF) for a,q in((44.,24.),(49.,27.),(55.,24.6),(118.,22.),(125.,25.4),(133.,27.),(268.,12.),(276.,10.),(6.,20.),(0.,17.))]+[(a,q,0.) for a,q in((190.,34.),(206.,31.4),(240.,27.6),(312.,33.2),(337.,34.),(1.,31.))]:
        p=pol(a,q,y);m=M_('fanions',p);FO.tube(m,[p,p+up*1.1],.02,CU,FO.MAT,4);t=r.uniform(0,6);d=np.array([math.cos(t),0,math.sin(t)]);n_=np.cross(d,up)
        for s in(1,-1):m.add([p+up*1.08,p+up*.78,p+up*.93+d*.42],n_*s,OR,FO.MAT,[(0,1,2)])
    # dans les galeries : des planches qui retiennent la roche, un câble et ses ampoules, des cristaux bleus qui affleurent, des outils contre le mur
    def cristal(m,p,d,h,q,c,k):
        """un cristal trapu, à cinq pans, planté en p et tourné vers d"""
        d=FO.unit(d);u=FO.unit(np.cross(d,up if abs(d[1])<.9 else [1.,0,0]));FO.tour(m,(np.array(p,float),u,np.cross(d,u),d),0,0,[(q*.8,0),(q,h*.45),(q*.78,h*.78),(0,h)],c,k,5,0,True,r.uniform(0,1))
    def garnir(P,l,k0):
        L=trace_(P,1.);m=M_('galerie%d'%k0,L[len(L)//2]);am=[]
        for i in range(2,len(L)-2):
            d=FO.unit((L[i+1]-L[i-1]));n_=FO.unit(np.array([-d[2],0,d[0]]));v_=np.cross(n_,d);v_*=np.sign(v_[1])
            for s in(-1,1):
                w=next((t for t in np.arange(.8,3.2,.1) if dens((L[i]+n_*s*t+up*1.4)[None])[0]>0),None)
                if w is None:continue
                if (i//4+(s>0))%3!=2 and r.random()<.9:
                    for h in np.arange(.30,2.6,.33):
                        if r.random()<.84:FO.bloc(m,L[i]+n_*s*(w-.05)+up*(h+r.uniform(-.08,.08)),(d,up,n_),(.52,.135,.05),['#5e4435','#6b4e3c','#543c30','#765742'][int(r.integers(4))],FO.MAT,.01)
                elif r.random()<.5:
                    o_e=L[i]+n_*s*(w+.22)+up*r.uniform(.6,2.);[cristal(m,o_e+d*r.normal()*.22+up*r.normal()*.22,-n_*s+d*r.normal()*.5+up*r.normal()*.5,r.uniform(.6,1.0),r.uniform(.07,.14),['#5fb4e0','#4fa9d8','#9ad6ee','#3f8fc4','#6fb6e8'][q],FO.PIERRE) for q in range(5)]
                if s>0 and i%3==0:am.append(L[i]+n_*(w-.35)+up*2.7)
            if i%6==3:
                p=L[i]-n_*(l/2-.35)+up*.02;[De.outils,De.caissettes,De.bidons,De.ferraille][int(r.integers(1,4))](m,R_(p,math.atan2(-d[2],d[0])),None,r,{})
        for p,q in zip(am,am[1:]):mi.ampoules(m,p,q,.22,r,3)
    garnir(G1,3.2,1);garnir(G2,3.2,2);garnir(GOUL[:3],3.1,3)
    m=M_('poudriere',POUD)
    for i in range(16):
        a_=i*.3927;q=next((t for t in np.arange(3.,7.,.1) if dens((POUD+np.array([math.cos(a_)*t,1.2,math.sin(a_)*t]))[None])[0]>0),5.2);p=POUD+np.array([math.cos(a_)*(q-.45),0,math.sin(a_)*(q-.45)])
        if q>6.4 or i in(3,4,11,12):continue
        T=np.array([-math.sin(a_),0,math.cos(a_)]);U=np.array([math.cos(a_),0,math.sin(a_)])
        for h in(.5,1.15,1.8):
            FO.bloc(m,p+up*h,(T,up,U),(.85,.03,.24),'#7a5238',FO.MAT,.01)
            for k in range(5):
                if r.random()<.8:c=p+up*(h+.05)+T*((k-2)*.32);[FO.tube(m,[c+T*t*.06+U*(-.14)+up*(.05+.08*(t==0)),c+T*t*.06+U*.14+up*(.05+.08*(t==0))],.045,'#b8431f' if k%2 else '#c9652f',FO.PEINT,6) for t in(-1,0,1)]
        for s in(-1,1):FO.tube(m,[p+T*s*.82,p+T*s*.82+up*2.2],.05,'#5a4030',FO.MAT,5)
    m=M_('veine',VEINE)
    for i in range(34):
        a_=r.uniform(0,6.28);h=r.uniform(0,2.4);q=next((t for t in np.arange(.4,4.,.1) if dens((VEINE+np.array([math.cos(a_)*t,h+.2,math.sin(a_)*t]))[None])[0]>0),None)
        if q is None:continue
        U=np.array([math.cos(a_),0,math.sin(a_)]);cristal(m,VEINE+U*(q+.3)+up*(h+.1),-U+up*r.uniform(-.2,.8)+r.normal(size=3)*.25,r.uniform(.9,2.1),r.uniform(.12,.26),['#4a94bc','#24708e','#7fb4cc','#357aa6'][i%4] if i%7!=1 else '#17506a',FO.LUEUR if i%7==1 else FO.PIERRE)
    # le bouchon : des paquets de dynamite coincés entre les pierres, et un panneau rayé. Ils partent avec lui
    m=ha.MAILLES.setdefault('grand_bouchon',FO.M())
    for x,y in((-1.7,1.),(.2,1.7),(1.8,.9),(-.8,3.1),(1.2,3.6),(-2.,4.2)):
        for k in range(3):FO.tube(m,[(x-.24,YF+y+.12*(k==2),30.75+.0*k+(k-1)*.0),(x+.24,YF+y+.12*(k==2),30.75)],.075,'#b8431f',FO.PEINT,7) if k!=1 else FO.tube(m,[(x-.24,YF+y,30.6),(x+.24,YF+y,30.6)],.075,'#c2552a',FO.PEINT,7)
        FO.anneau(m,(np.array([x,YF+y+.03,30.68]),np.array([0,0,1.]),up,np.array([1.,0,0])),0,0,.15,.18,.07,NO,FO.MAT,10)
    Rr2=(np.array([0,YF+1.1,29.4]),np.array([-1.,0,0]),up,np.array([0,0,-1.]));FO.pave(m,Rr2,0,0,1.5,.30,.05,CR,FO.PEINT,.02)
    for i in range(6):x=-1.4+i*.5;FO.plat(m,Rr2,[(x,-.28),(x+.22,-.28),(x+.44,.28),(x+.22,.28)],NO,FO.MAT,.056)
    for s in(-1,1):FO.tube(m,[(s*1.3,YF-.2,29.45),(s*1.3,YF+1.5,29.45)],.06,'#6b5a4a',FO.MAT,5)
    # au cratère : des échafaudages de chaque côté de la porte, des cibles à la craie, de la dynamite plein le seuil, des guirlandes
    m=M_('porte',(0,YF,CZ))
    for s in(-1,1):
        x0,x1=s*5.6,s*8.4;z0,z1=PZ-2.8,PZ-1.
        for h in(2.6,5.2,7.8):
            for z in np.linspace(z0,z1,4):FO.bloc(m,((x0+x1)/2,YF+h,z),([1.,0,0],up,[0,0,1.]),(1.5,.05,.22),'#8c5a3c',FO.MAT,.01)
        for x in(x0,x1):
            for z in(z0,z1):FO.tube(m,[(x,YF-.2,z),(x,YF+8.8,z)],.06,'#565d69',FO.PEINT,5)
            FO.tube(m,[(x,YF+.2,z0),(x,YF+5.2,z1)],.035,'#565d69',FO.PEINT,4,False)
        FO.tube(m,[(x0,YF+.2,z0),(x1,YF+5.2,z0)],.035,'#565d69',FO.PEINT,4,False);FO.tube(m,[(x1,YF+2.6,z0),(x0,YF+7.8,z0)],.035,'#565d69',FO.PEINT,4,False)
    for x,h,q in((-1.9,1.6,.42),(2.1,2.2,.36),(-2.2,6.9,.4),(2.3,7.,.34)):
        R2=(Rr[0]*(1,0,1)+up*(YF+h)+np.array([-x*-1.,0,0]),Rr[1],Rr[2],Rr[3]);FO.anneau(m,R2,0,0,q*.86,q,.03,'#f3efe2',FO.MAT,14)
        for t in(.785,-.785):FO.bloc(m,FO.pt(R2,0,0,.02),(Rr[1]*math.cos(t)+Rr[2]*math.sin(t),Rr[2]*math.cos(t)-Rr[1]*math.sin(t),Rr[3]),(q*.7,.03,.015),'#f3efe2',FO.MAT,.005)
    for i in range(26):
        p=np.array([r.uniform(-3.4,3.4),YF,PZ-.75-r.random()**2*1.5]);t=r.uniform(0,3.1);d=np.array([math.cos(t),.0,math.sin(t)])
        for k in range(3):FO.tube(m,[p+up*(.06+.05*(k==2))+np.cross(d,up)*(k-1)*.055*(k<2)-d*.17,p+up*(.06+.05*(k==2))+np.cross(d,up)*(k-1)*.055*(k<2)+d*.17],.048,['#b8431f','#c2552a','#a93a1a'][k],FO.PEINT,6)
    for a0,a1 in((150.,205.),(205.,246.),(294.,335.),(335.,25.)):mi.ampoules(M_('ampoules',(0,YF,CZ)),mur_c(a0,YF+5.4),mur_c(a1%360,YF+5.4),1.5,r,14)
    mi.fanions(M_('etendards',(0,YF,CZ)),mur_c(160.,YF+8.),mur_c(20.,YF+8.2),2.4,r,22)
    for a in np.arange(12.,360.,17.):
        if 74<a<106 or 252<a<288:continue
        p=mur_c(a,YF+.6,.5)*(1,0,1)+up*YF;m=M_('gravats',p)
        for i in range(12):
            d=r.normal(size=2)*.75;k=r.uniform(.14,.55);c=p-pol(a,.4)+np.array([d[0],max(0,.7-np.hypot(*d)*.45)*r.random(),d[1]])
            FO.bloc(m,c,(FO.unit(r.normal(size=3)),FO.unit(r.normal(size=3)),FO.unit(r.normal(size=3))),(k,k*.7,k*.85),PAL_[int(r.integers(4))],FO.PIERRE,.06)
    # --- la veine et la réserve blindée (outils/recoins.py)
    import recoins as RC;RE=RC.Recoin(dens);MR=lambda n:ha.MAILLES.setdefault('menu_'+n,FO.M());rr=np.random.default_rng(42);TC=('#4fa9d8','#24708e','#7fc4e0','#1f7f94','#3f8fc4');RO=['#7a5a48','#8d6a55','#6a4c42']
    pw=lambda f:lambda m,R,r:f(m,(R[0]+R[3]*.06,R[1],R[2],R[3]),2.4,r,{})
    def pioche(m,R,r):b,h=FO.pt(R,.15,0,.45),FO.pt(R,-.05,1.15,.10);FO.tube(m,[b,h],.035,RC.BOIS[1],FO.MAT,6);d=FO.unit(h-b);u=R[1];FO.tube(m,[h-u*.42-d*.14,h-u*.2-d*.02,h+d*.03,h+u*.2-d*.02,h+u*.42-d*.14],[.012,.035,.045,.035,.012],AC,FO.NU,6)
    def tas_(m,p,r):[RC.VF.caillou(m,p+np.array([r.normal()*.28,.08+.10*(j%2),r.normal()*.28]),r.uniform(.14,.34),r,RO[j%3],9) for j in range(6)];[FO.eclat(m,p+RC.rond(j*2.1,.16)+up*.16,FO.unit(up+RC.rond(j*2.1,.8)),r.uniform(.25,.5),.07,TC[j],r,FO.LUEUR if j==1 else FO.MAT) for j in range(3)]
    def etai(m,R,r):
        for s in(-1,1):FO.tube(m,[FO.pt(R,s*.75,0,.30),FO.pt(R,s*.70,2.35,.25)],.10,RC.BOIS[(s+1)//2],FO.MAT,7)
        FO.tube(m,[FO.pt(R,-1.05,2.40,.25),FO.pt(R,1.05,2.44,.25)],.11,RC.BOIS[1],FO.MAT,7);RE.cristaux(m,FO.pt(R,0,.75,0),R[3],r,TC,RO)
    m=MR('veine_plus');Q=VEINE;RE.garnir(m,Q,rr,[etai,RE.m_cristaux(TC,RO,.3),pioche,RE.m_cristaux(TC,RO,.9),pw(De.outils),RE.m_cristaux(TC,RO,.5)],[tas_,lambda m,p,r:RE.caisse(m,p,.5,1.),tas_,lambda m,p,r:RE.panier(m,p,1.1),tas_,lambda m,p,r:RE.corde(m,p)],[lambda m,q,r:[FO.eclat(m,q+up*.15+RC.rond(j*2.1,.14),FO.unit(-up+RC.rond(j*2.1,.45)),r.uniform(.4,.95),.10,TC[(j+int(q[0]*3))%5],r,FO.LUEUR if j==0 else FO.MAT) for j in range(3)]]*12,n=11,k1=5.4,ray=.6);RE.nature(m,Q,rr,3.2,roc=RO,sols=('#5a4038','#3f5a68','#6b4c40'),n_sol=8,n_haut=6,lum=False)
    c=RE.sol(Q+T_(143.)*1.1+pol(143.,.4));ax=pol(143.,1.);tr_=T_(143.)             # un wagonnet plein, resté sur ses rails
    for s in(-1,1):FO.tube(m,[c+tr_*s*.38-ax*2.2+up*.05,c+tr_*s*.38+ax*1.5+up*.05],.035,AC,FO.NU,5)
    for k in range(8):FO.bloc(m,c+ax*(-2.+.48*k)+up*.02,(tr_,up,ax),(.58,.03,.08),RC.BOIS[2],FO.MAT,.01)
    for s in(-1,1):
        FO.feuille(m,(c+tr_*s*.36+up*.30,ax*s,up,tr_*s),[(-.52,0),(.52,0),(.68,.55),(-.68,.55)],OR,FO.PEINT,.05);FO.feuille(m,(c+ax*s*.50+up*.30,-tr_*s,up,ax*s),[(-.36,0),(.36,0),(.46,.55),(-.46,.55)],BL_,FO.PEINT,.05)
        for t in(-1,1):FO.tour(m,(c+tr_*s*.30+ax*t*.34+up*.18,ax,up,tr_*s),0,0,[(0,0),(.16,0),(.16,.07),(.05,.09)],NO,FO.NU,11)
    FO.bloc(m,c+up*.36,(ax,up,tr_),(.52,.05,.34),NO,FO.NU,.02);[RC.VF.caillou(m,c+ax*rr.uniform(-.42,.42)+tr_*rr.uniform(-.26,.26)+up*rr.uniform(.58,.84),rr.uniform(.12,.24),rr,RO[k%3],8) for k in range(12)];[FO.eclat(m,c+ax*(-.35+.14*k)+tr_*.14*math.sin(k*2.)+up*.78,FO.unit(up+RC.rond(k*1.3,.7)),rr.uniform(.3,.55),.08,TC[k%5],rr,FO.LUEUR if k==2 else FO.MAT) for k in range(6)]
    dyn=lambda m,t,r:RE.dynamite(m,t,r,1.1);boi=lambda m,t,r:FO.tour(m,RC.H(t),0,0,[(0,0),(.11,0),(.12,.04),(.12,.22),(.10,.25),(0,.26)],[OR,BL_,CR][int(r.integers(3))],FO.PEINT,10)
    def baril(c_):
        def f(m,p,r):RE.tonneau(m,p,1.05,c_,'#3a3432');FO.main_noire(m,(p+up*.50+RC.X1*.375,-RC.Z1,up,RC.X1),0,0,.26,'#1a1a20')
        return f
    def pile(m,p,r):[RE.caisse(m,p+up*.58*j+RC.X1*.07*(j%2),.3+.25*j,1.,['#8c4a34','#8a6242','#4c5a70'][(j+int(p[0]))%3],'#4a3428') for j in range(1+int(r.integers(1,3)))];dyn(m,p+up*1.2,r) if 0 else None
    def meches(m,q,r):RE.echeveau(m,q,r.uniform(.4,.8),['#e6d6b2','#c8b48a'][int(r.integers(2))])
    m=MR('blindee');Q=BLIND;RE.garnir(m,Q,rr,[RE.rayons([dyn,dyn,boi,dyn],1.9,(.5,1.05,1.6),.34),pw(De.affiche),pw(De.caissettes),RE.rayons([boi,dyn,boi],1.6,(.6,1.2),.34),pw(De.outils),pw(De.bidons),RE.m_carte(.8,.5,1.5),pw(De.planches),pw(De.etagere),pw(De.tole_adossee),pw(De.engrenages)],[baril('#8c3a2c'),pile,baril('#8c3a2c'),pile,baril('#4c5a70'),pile,lambda m,p,r:RE.tabouret(m,p)],[meches]*10,n=16,k1=6.4,ray=.64);RE.nature(m,Q,rr,3.,roc=RO,sols=('#5a4038','#4a3a34','#6b4c40'),n_sol=5,n_haut=5,lum=False)
    # l'ombre de la carrière : une peau simplifiée, rentrée dans la roche, qui ne sert qu'à porter ombre sur ce qui bouge
    v,f,_,_=marching_cubes(D[::2,::2,::2],2.2,spacing=(PAS*2,)*3);v=v+LO;u_,inv=np.unique(f,return_inverse=True);v=v[u_];f=inv.reshape(-1,3)
    v,f=fs.simplify(v.astype('f4'),f.astype('i4'),target_reduction=max(0.,1-7000/len(f)));v=v.astype(float);ha.MAILLES['ombre_canyon']=mo=FO.M();mo.add(v,normale(v),'#000000',FO.MAT,f)
STY={'CB11':dict(genre='camp',dens=.5),'CB4':dict(genre='camp',dens=.4),'CB5':dict(genre='camp',dens=.4),'CB2':dict(genre='camp',dens=.35),'CB3':dict(genre='camp',dens=.2),'':dict(genre='camp',dens=.9)}
ha.habiller('chantier',terre,STY,extra)
# ------------------------------------------------------------------ la scène
S_PLUS=[]
for i,(a,q_,y,q,fo) in enumerate(((250.,14.,YF,4.,.075),(205.,20.,YF,3.2,.065),(300.,18.,YF,3.,.06),(230.,30.,0.,2.6,.06))):
    p0=pol(a,q_,y);L=(36-y)/SOLEIL[1];S_PLUS.append(f'[node name="Rai{i+1}" type="MeshInstance3D" parent="."]\ntransform = {tr3(base(SOLEIL),p0+SOLEIL*L/2)}\nscript = ExtResource("rai")\nrayon = {q}\nhauteur = {L:.1f}\nforce = {fo}\nteinte = Color(1, 0.88, 0.64, 1)\n')
for i,(x,y_,z,f,q,v) in enumerate(LAMPES):
    if v:S_PLUS.append(f'[node name="Lampe{i+1}" type="OmniLight3D" parent="."]\ntransform = {tr(x,y_,z)}\nlight_color = Color(1, {.86 if f==1.5 and y_<-9 else .74}, {.66 if f==1.5 and y_<-9 else .42}, 1)\nlight_energy = {1.1*f:.2f}\nomni_range = {q*1.5:.1f}\nomni_attenuation = 1.4\n')
EXT_PLUS=''.join(f'[ext_resource type="Script" path="res://scripts/{f}.gd" id="{i}"]\n' for i,f in(('toile','toile_tendue'),('barriere','barriere'),('objet_libre','objet_libre'),('detonateur','detonateur'),('boutefeu','boutefeu')))
RACINE='\nvent = -19.0\nmines_attente = 26.0\nmines_plus = 9.0\nfil = PackedVector3Array('+', '.join('%.2f'%v for p in FIL_ for v in p)+')'
v3_=lambda n,c:f'shader_parameter/{n} = Vector3({c[0]}, {c[1]}, {c[2]})\n'
PALETTE=''.join(v3_(n,c) for n,c in dict(lampe_chaude=(1.,.77,.50),strate_a=(.70,.55,.40),strate_b=(.46,.49,.56),strate_c=(.45,.38,.38),strate_d=(.84,.72,.55),terre_a=(.47,.35,.24),terre_b=(.58,.45,.31),neuf_a=(.93,.77,.55),neuf_b=(.83,.64,.44),
    mousse_a=(.10,.24,.12),mousse_b=(.20,.36,.16),ombre_froide=(.15,.17,.26),ombre_chaude=(.52,.38,.24)).items())
REMPLACE=[('shader_parameter/eau = -100.0\n','shader_parameter/eau = -100.0\n'+PALETTE),('path="res://scripts/canyon.gd"','path="res://scripts/chantier.gd"'),
 ('shader = ExtResource("sciel")\n','shader = ExtResource("sciel")\nshader_parameter/ETOILE = Vector3(%.4f, %.4f, %.4f)\n'%tuple(SOLEIL)),('fog_light_color = Color(0.66, 0.76, 0.8, 1)','fog_light_color = Color(0.80, 0.74, 0.64, 1)'),('fog_density = 0.0032','fog_density = 0.0030'),
 ('ambient_light_color = Color(0.56, 0.64, 0.86, 1)','ambient_light_color = Color(0.66, 0.62, 0.72, 1)')]
NOM='Chantier'
exec(open('outils/canyon_scene.py').read())
# --- les parcours que le robot doit savoir faire (outils d'essai). « s » : il doit arriver posé à cette hauteur
Pr=lambda a,q,y,f='s':[float(v) for v in pol(a,q,y)]+([f] if f else [])
Dk=lambda k:[float(v) for v in pol(AK(k),2.8)+(0,YK(k),DZ)]+['d']
def le_long(p,q,y,trou):p,q=np.array(p,float),np.array(q,float);d=(q-p)*(1,0,1);L=np.linalg.norm(d);d/=L;return [[float(v) for v in p+d*t+up_*0+np.array([0,y-p[1],0])]+['s'] for t in(trou[0]-.6,trou[1]+1.,L-.4)]
up_=np.array([0,1.,0])
def gl(P):Q=trace_(P,5.);return [[float(v) for v in q]+['x'] for q in Q[1:]]
ln=lambda a,d,t,y,f='s':[float(v) for v in pol(a,d,y)+T_(a)*t]+[f]
ROUTES={'arrivee':[list(DEPART),[[0.,YH,-38.,'s'],Pr(90.,33.,YH)]],
 'passerelle_nord':[Pr(90.,33.,YH+.1),le_long((0,0,-31.8),(0,0,DZ-6.8),YH,(20.6-5.7,20.6-1.4)) if 0 else [[0.,YH,-21.6,'s'],[0.,YH,-15.6,'s'],[0.,YH,DZ-5.5,'s']]],
 'monter_tour':[[4.,YF+.1,DZ+7.],[Dk(k) for k in range(1,18)]+[[0.,YH,DZ-5.,'s']]],
 'passerelle_ouest':[[-5.6,YC_+.1,DZ],[*[[float(v) for v in np.array([-6.8,0,DZ])+(np.array(v_(182.,25.4,0.))-np.array([-6.8,0,DZ]))*(t/np.linalg.norm(np.array(v_(182.,25.4,0.))-np.array([-6.8,0,DZ])))]+['s'] for t in(6.9,12.4)],Pr(182.,28.,0.)]],
 'passerelle_sud':[[0.,YB+.1,DZ+5.6],[Pr(289.,20.,YB)]],
 'passerelle_sud_ouest':[[-.4,YB+.1,DZ+5.6],[*[[float(v) for v in np.array([-.6,YB,DZ+6.6])+(np.array(v_(241.,18.6,YB))-np.array([-.6,YB,DZ+6.6]))*(t/np.linalg.norm(np.array(v_(241.,18.6,YB))-np.array([-.6,YB,DZ+6.6])))]+['s'] for t in(4.7,9.6)],Pr(241.,20.,YB)]],
 'rampe':[Pr(95.,34.,YH+.1),[Pr(a,34.,YH) for a in(108.,122.,136.,148.)]+[Pr(158.,35.6,5.),Pr(170.,35.6,2.),Pr(181.,33.,0.)]],
 'camp':[Pr(181.,33.,.1),[Pr(a,q,0.) for a,q in((194.,32.),(205.,29.6),(216.,28.),(226.,31.),(236.,29.4),(248.,28.))]],
 'cabane':[Pr(CA_,29.6,.1),[Pr(CA_,CR_,.05)]],
 'course_du_vide':[Pr(249.,28.6,.1),[ln(262.5,FS-.85,1.2,.9,'m'),Pr(277.3,FS-1.7,0.),ln(292.,FS-.85,3.4,.9,'m'),Pr(306.,28.4,0.)]],
 'course_retour':[Pr(307.,28.4,.1),[ln(292.,FS-.85,-2.6,.9,'m'),Pr(277.3,FS-1.7,0.),ln(262.5,FS-.85,-3.4,.9,'m'),Pr(246.,28.,0.)]],
 'mise_a_feu':[Pr(306.,28.4,.1),[Pr(313.,30.6,0.),Pr(320.,29.2,0.),Pr(333.,30.,0.),Pr(351.,30.,0.),Pr(6.,31.,0.)]],
 'bennes':[Pr(60.,34.,YH+.1),[Pr(50.,33.8,YH)]+[Pr(a,q,y,'d') for a,q,y in BENNES]+[ln(19.3,FE-.85,-3.2,3.2,'m'),Pr(7.,34.,0.)]],
 'goulotte':[Pr(6.,34.,.1),[Pr(4.,41.,-.1)]+gl(GOUL[2:])+[Pr(48.,31.,YF)]],
 'galeries':[Pr(126.,34.,YH+.1),[Pr(128.,38.,YH),Pr(129.,44.6,YH)]+[[float(v) for v in q]+['s'] for q in G1[2:]]+[Pr(180.,47.,3.2)]+[[float(v) for v in q]+['s'] for q in G2[1:]]+[Pr(200.,33.,0.)]],
 'echafaudage_est':[Pr(337.,20.,YB+.1),[Pr(a,20.8,YB+1.4*(i+1)) for i,a in enumerate((333.5,325.3,317.1,308.9))]+[Pr(307.,27.,0.)]],
 'echafaudage_ouest':[Pr(199.,20.,YB+.1),[Pr(a,20.8,YB+1.4*(i+1)) for i,a in enumerate((204.5,212.7,220.9,229.1))]+[Pr(231.,26.,0.)]],
 'fond_vers_banquette':[Pr(330.,14.,YF+.1),[Pr(321.,15.,-12.4),Pr(312.,15.2,-10.7),Pr(303.,15.,-9.),Pr(301.,20.,YB)]],
 'fond':[Pr(60.,24.,YF+.1),[Pr(84.,24.,YF),Pr(108.,24.6,YF),Pr(130.,22.,YF),Pr(146.,23.,YF)]],
 'fond_est':[Pr(60.,24.,YF+.1),[Pr(40.,26.,YF),Pr(22.,28.,YF),Pr(8.,14.,YF),Pr(335.,12.,YF),Pr(290.,11.,YF)]],
 'vers_le_sud':[Pr(290.,11.,YF+.1),[[0.,YF,20.,'s'],[0.,YF,27.6,'s']]],
 'cratere':[[0.,YF+.1,39.],[[0.,YF,46.,'s'],[0.,YF,52.,'s'],[9.,YF,CZ+2.,'s'],[2.,YF,CZ+10.,'s'],[-9.,YF,CZ,'s']]]}
ROUTES={k:[v[0][:3],v[1]] for k,v in ROUTES.items()}
json.dump(ROUTES,open('/tmp/chantier_routes.json','w'))
json.dump(dict(det=P_(DET),toile=P_(p) if 0 else P_(pol(74.,27.4,YF+.75)),veine=P_(VEINE),blind=P_(BLIND),FS=FS,FE=FE,CZ=CZ,RC=RC),open('/tmp/chantier_reperes.json','w'))
print('reperes chantier : FS %.1f FE %.1f'%(FS,FE),'RW',[round(float(RW(a)),1) for a in range(0,360,30)])
