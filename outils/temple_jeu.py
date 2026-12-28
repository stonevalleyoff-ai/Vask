# suite de temple_scene.py : les machines, les portes, les salles, les objets, les pirates
SCRIPTS=['bloc','panneau','salle','roche','rai','porte','apparition','objet_libre','terminal','plaque_oume','serrure','pilon','plateau_oume','battants','astre','fresque','gardien','reflet','lampions']
RESERVE,MOT,CLE,ECLAT,CARNET,ESQ=0,4,5,6,7,8
def rai(p,x,y,z,h,r,f,t=(1.,.92,.74)):noeud('Vues/'+p,'Rai','MeshInstance3D',x,y-h/2,z,'rai',f'rayon = {r}\nhauteur = {h}\nforce = {f}\nteinte = Color({t[0]}, {t[1]}, {t[2]}, 1)')
rai('t4',X4,-50,Z4,20,1.9,.24);rai('t11',XG,1.4,ZG_,17.4,2.6,.18);rai('t6',X1,24,-174,30,4.,.14,(.62,.80,1.));rai('t3',-136.7,-3.6,Z3,22,1.6,.12,(1.,.66,.40))
# ---------------------------------------------------------------- portes
groupe('Portes');p='Portes'
B(p,'HerseSeuil',(-126.7,-126.1),(Y5,-66),(-107,-101),FERME);B(p,'HerseSanctuaire',(-141.8,-137.2),(Y5+1.2,-66.4),(-126.8,-126.2),FERME)
B(p,'HerseGardien',(-110.2,-109.6),(Y3,-10),(-145.4,-140.6),FERME);B(p,'PorteEscalier',(-119.7,-115.3),(Y3,-10.4),(-150.9,-150.3),FERME)
B(p,'PorteReserve',(-126.7,-126.1),(Y4,-64.8),(Z4-1.95,Z4+1.95),FERME);B(p,'PorteBiblio',(X1-2.6,X1+2.6),(Y6,17.),(-184.6,-184.),FERME)
# ---------------------------------------------------------------- le cellier
groupe('T5_Cellier');p='T5_Cellier';noeud(p,'PorteAqueduc','Node3D',-117.2,-73,-104,'porte','genre = "pirate"\ncle = "cellier"\nvers = "aqueduc"\ncode = "q10"\nentree = "temple"\ncote = -1.0\nlumiere = Vector3(0.84, 0.74, 0.62)')
for x,z,l,t in((-139.4,-104.6,2.6,True),(-148.6,-101.2,2.6,True),(-148.4,-107.4,2.4,True),(-139.6,-93.4,2.4,False),(-139.8,-114.6,2.4,True),(-156.4,-104.2,2.6,True)):barricade(p,x,z,l,t,Y5+.02)
for a in((-157.2,-155.8,1.5,-100.4,-99.),(-157.4,-156.3,1.1,-101.9,-100.8),(-146.2,-144.8,1.3,-90.2,-88.8),(-150.2,-149.,1.1,-114.6,-113.4),(-133.4,-132.2,1.2,-90.4,-89.2)):B(p,'Caisse',a[:2],(Y5+.02,Y5+.02+a[2]),a[3:],COQUE)
B(p,'Groupe',(-156.8,-154.4),(Y5+.02,Y5+1.5),(-94.9,-93.7),ROUILLE);B(p,'Table',(-143.4,-141.2),(Y5+.02,Y5+.9),(-90.4,-89.),SOMBRE)
panneau(p,-130.4,Y5+.5,-116.6,'Un cellier oumé. Rangé par quelqu\'un de très fier de son rangement.',4.2);panneau(p,-161.4,Y5+.5,-92.6,'Les pirates ont percé le mur par-derrière. À la perceuse, à voir le dégât.',4.)
panneau(p,-139.5,Y5+.8,-121.6,'De la lumière, au bout. Pas la leur.',3.)
# ---------------------------------------------------------------- le sanctuaire
groupe('T4_Sanctuaire');p='T4_Sanctuaire';noeud(p,'Frein','Node3D',X4,Y4+.76,Z4,'terminal','texte = "Un terminal oumé. Il ne parle pas : il fait essayer. Reste devant."\nbalise = true\ndelai = 1.6')
for s in(-1,1):noeud(p,'Plaque','Node3D',-130.8,Y4+.02,Z4+s*3.4,'plaque_oume','rayon = 0.95')
panneau(p,-128.6,Y4+.5,Z4,'Une porte et deux plaques. Il faudrait être deux au même moment.',2.6);panneau(p,X4,Y4+.5,-153.2,'La statue parlait. On entend encore l\'écho de la salle d\'à côté.',3.2)
groupe('T0_Ascenseur');noeud('T0_Ascenseur','Plateau','AnimatableBody3D',XA,Y4+.02,ZA,'plateau_oume',f'course = {Y3-Y4:.2f}\nbesoin = "a_frein"\nrefus = "Un ascenseur oumé. Il attend quelqu\'un qui ait passé l\'épreuve."')
# ---------------------------------------------------------------- les presses
groupe('T3_Presses');p='T3_Presses'
for i,x in enumerate([x for x in PRES if x!=REPOS]):noeud(p,f'Pilon{i+1}','AnimatableBody3D',x,Y3,Z3,'pilon',f'decalage = {(.0,.42,.2,.62)[i]}\nperiode = {(.72,.64,.68,.60)[i]}')
panneau(p,-153.4,Y3+.5,Z3,'Quatre presses, un vide, et un pilier pour souffler au milieu.',3.6)
noeud(p,'Socle','Node3D',-113.9,Y3+.02,-148.6,'terminal','texte = "Un socle, avec un creux rond."\ndelai = 0.8')
O.append(f'[node name="Coeur" type="MeshInstance3D" parent="{p}"]\nvisible = false\ntransform = {tr(-113.9,Y3+1.62,-148.6,0,.42)}\nmesh = ExtResource("{res("g_coeur")}")\nmaterial_override = SubResource("mflore2")\n')
# ---------------------------------------------------------------- le gardien
groupe('T11_Gardien');noeud('T11_Gardien','Gardien','Node3D',XG,Y3,ZG_,'gardien')
# ---------------------------------------------------------------- le grand hall
groupe('T1_Hall');p='T1_Hall';noeud(p,'Battants','Node3D',-120.8,0,-112,'battants');noeud(p,'Astre','Node3D',X1,16.2,-120.,'astre')
noeud(p,'Levier','Node3D',-127.2,.02,-112,'terminal','texte = "La grande porte. Reste devant : elle réfléchit."\nbalise = true\ndelai = 1.8')
noeud(p,'VersDunes','Node3D',-114.,3.4,-112,'passage','taille = Vector3(1.6, 8, 13)\nvers = "dunes"\ncode = "d1"\nentree = "temple"');noeud(p,'VersArene','Node3D',-163.6,2.4,-112,'passage','taille = Vector3(1.6, 6, 6)\nvers = "arene"\ncode = "t2"\nentree = "temple"')
O.append(f'[node name="Rai" type="MeshInstance3D" parent="{p}"]\ntransform = Transform3D(1, 0, 0, 0.16, 1, 0, 0, 0, 1, -136.5, 4.0, -112)\nmaterial_override = SubResource("mjour")\ncast_shadow = 0\nmesh = SubResource("faisceau")\nvisible = false\n')
O.append(f'[node name="Dehors" type="MeshInstance3D" parent="{p}"]\ntransform = {tr(-110.2,6,-112,-math.pi/2)}\nmaterial_override = SubResource("mdehors")\ncast_shadow = 0\nmesh = SubResource("dehors")\n')
for i,(x,z,k) in enumerate(((-148.2,-146.4,1),(-131.8,-146.4,2),(-156.6,-118.2,2),(-123.4,-102.,1))[:3]):O.append(f'[node name="Banniere{i+1}" type="MeshInstance3D" parent="Vues/t1"]\ntransform = {tr(x,14.6 if i<2 else 14.2,z,0 if i<2 else math.pi/2,1.)}\nmesh = ExtResource("{res("banniere_%d"%k)}")\nmaterial_override = SubResource("mbann")\n')
for i,(x,z) in enumerate(((-149.6,-126.8),(-130.4,-126.8),(-149.6,-136.2),(-130.4,-136.2))):s=1 if x<X1 else -1;O.append(f'[node name="BanniereC{i+1}" type="MeshInstance3D" parent="Vues/t1"]\ntransform = {tr(x+s*1.2,9.3,z,s*math.pi/2,1.)}\nmesh = ExtResource("{res("banniere_%d"%(1+i%2))}")\nmaterial_override = SubResource("mbann")\n')
panneau(p,X1,.5,-132.6,'« Le plus grand des Oumé. » Il y en a cinq autres dans la salle avec la même plaque.',4.5);panneau(p,-150.6,7.8,-105.,'L\'escalier d\'honneur. Le reste de l\'honneur est tombé.',3.4)
panneau(p,-124.4,.5,-114.,'De l\'autre côté, les dunes.',2.6)
# ---------------------------------------------------------------- les fresques, la bibliothèque hors d'atteinte
groupe('T6_Fresques');p='T6_Fresques'
FR=[('Le commencement','Au centre, un Oumé. Autour, l\'univers, qui l\'écoute. L\'univers a l\'air ravi.'),
('L\'invention de l\'eau','Un Oumé montre la pluie du doigt. Une inscription, dessous : « De rien. »'),
('Les bêtes','Les grandes bêtes s\'inclinent devant un Oumé assis. Quelqu\'un a gratté un détail : l\'une d\'elles lui mordait le pied.'),
('Le temps','Un Oumé tient le temps en laisse. Quatre outils autour de lui : ralentir, figer, revoir, dédoubler. Le premier ressemble au Frein.'),
('L\'étoile','Une fête. L\'étoile est plus grosse que sur les autres fresques, et personne ne la regarde. Un seul Oumé la montre du doigt. Il est peint en tout petit.'),
('Le grand départ','Une foule passe une porte qui descend. En haut : « Une seconde, nous arrivons. » La peinture s\'arrête là. Le peintre a dû descendre aussi.')]
for i,(a,b) in enumerate(FR):O.append(f'[node name="F{i+1}" type="MeshInstance3D" parent="{p}"]\nscript = ExtResource("fresque")\nmesh = ExtResource("{res("fresque_%d"%(i+1))}")\ntitre = "{a}"\ntexte = "{b}"\nimage = ExtResource("fresque{i+1}")\ncast_shadow = 0\n')
panneau(p,X1,Y6+.5,Z6,'L\'histoire des Oumé, peinte par eux. Passe en mode scan pour la lire.',5.);panneau(p,X1,Y6+.5,-165.4,'De l\'autre côté, une bibliothèque. Le pont n\'existe plus. Il faudrait se souvenir de lui.',3.4)
# ---------------------------------------------------------------- la salle des miroirs
groupe('T7_Miroirs');p='T7_Miroirs';noeud(p,'PlaqueA','Node3D',-116.,Y6+.02,-154.2,'plaque_oume','rayon = 1.0');noeud(p,'PlaqueB','Node3D',-106.4,Y6+.02,-161.4,'plaque_oume','rayon = 1.3')
O.append(f'[node name="Vitre" type="StaticBody3D" parent="{p}" groups=["lisse"]]\ntransform = {tr(X7,Y6+4.2,Z7)}\nscript = ExtResource("bloc")\ntaille = Vector3(0.16, 8.6, 18.2)\nmatiere = 6\nnu = true\n');O.append(f'[node name="Glace" type="MeshInstance3D" parent="{p}/Vitre"]\nmaterial_override = SubResource("mglace")\ncast_shadow = 0\nmesh = SubResource("glace")\n')
O.append(f'[node name="Serrure" type="Node" parent="{p}"]\nscript = ExtResource("serrure")\nsources = Array[NodePath]([NodePath("../PlaqueA"), NodePath("../PlaqueB")])\nporte = NodePath("../Vitre")\nverrou = true\n')
O.append(f'[node name="Reflet" type="CharacterBody3D" parent="{p}"]\ntransform = {tr(-104,Y6+.02,Z7)}\nscript = ExtResource("reflet")\nplan_x = {X7}\nlimites = AABB(-110.4, {Y6+.02:.2f}, -165.4, 7.9, 6, 16.8)\nentree = AABB(-120.2, {Y6-1:.2f}, -166.5, 9.1, 9, 19)\n')
panneau(p,-118.6,Y6+.5,Z7,'Un double de verre refait tous tes pas. Mais il n\'a pas les mêmes meubles que toi.',3.4)
# ---------------------------------------------------------------- salles
O.append('[node name="Salles" type="Node3D" parent="."]\n')
W=1.57;S_=[('t5','Le cellier',(-184,-115.6),(-75,-60),(-130.4,-80),(-120.6,Y5+.05,-104),W,-80,'Traverse le cellier. Il fait trop calme'),
('t4','Le sanctuaire',(-157.2,-124),(-73,-40),(-166,-130.4),(-139.5,Y4+.05,-133.6),0,-80,'Un terminal oumé attend au milieu'),
('t0','L\'ascenseur',(-167,-157.2),(-73,-6.5),(-148.4,-137.8),(-158.8,Y4+.05,Z4),W,-80,'Monte'),
('t3','La salle des presses',(-157.8,-110.6),(-30,-2),(-154.2,-134),(-155.6,Y3+.05,Z3),-W,-25.5,'Ralentis les presses avec le Frein, et saute de pilier en pilier'),
('t11','La salle du gardien',(-110.6,-77),(-19,4),(-160,-126),(-107.6,Y3+.05,ZG_),-W,-30,'Une statue en panne, au milieu'),
('t12','L\'escalier',(-134.6,-109.6),(-17.5,9.2),(-165.6,-150.2),(-117.5,Y3+.05,-153.6),0,-30,'Monte jusqu\'au grand hall'),
('t1','Le grand hall',(-165.6,-117.4),(-2.4,29),(-150.4,-100),(-130.8,.05,-145.4),3.14,-12,'La grande porte est au bout de l\'allée. Lève aussi les yeux'),
('t6','La galerie des fresques',(-159,-121.4),(-1.,26),(-186,-149.6),(X1,Y6+.05,-152.4),0,4.5,'Lis les fresques en mode scan'),
('t7','La salle des miroirs',(-121.4,-98),(8,20),(-167,-147),(-119.2,Y6+.05,Z7),-W,0,'Les deux plaques en même temps')]
for c,n,x,y,z,d,l,f,t in S_:salle(c,n,x,y,z,(d[0],d[1],d[2]),l,float(f),t)
for a in(('v1','La cave des pirates',(-177.4,-168.6),(-74,-69),(-103,-95.4),(-172.6,Y5+.1,-97),0,-80.),('v2','Sur la tête du plus grand',(X1-1.6,X1+1.6),(8.,12.),(-138.,-134.8),(X1,YT+.05,-143),3.14,-12.),('v3','Sous les presses',(-138.6,-134.8),(-21,-17.4),(-153.6,-148.4),(-136.7,-20.3,-151),3.14,-25.5),('v4','La voix du dieu',(-142.8,-136.8),(-70.6,-66),(-164.4,-158.8),(-137.8,Y4+.05,-161.),1.57,-80.)):salle(*a,secret=True)
# ---------------------------------------------------------------- objets
O.append('[node name="Objets" type="Node3D" parent="."]\n')
for a in(('TEclat1',-173.4,Y5+.1,-100.4,ECLAT,''),('TCarnet1',-142.2,Y5+.92,-89.7,CARNET,'Carnet de la bande du trou : « Jour 6. On a percé le mur du fond. Derrière, quatre mille pots. On en a ouvert un. On ne recommencera pas. »'),('TMot1',-160.4,Y5,-111.4,MOT,'Un mot oumé, peint sur un foudre : « excellent ». Il est sur tous les foudres.'),
('TMot2',-140.6,Y4,-163.2,MOT,'Un mot oumé, gravé près du cornet : « gravité ». C\'est une consigne pour la voix.'),('TEclat2',-138.,Y4,-160.6,ECLAT,''),('TEclat3',-136.7,-20.36,-152.2,ECLAT,''),('TEclat4',X1,1.5+6.6*1.42,-136.6,ECLAT,''),
('TMot3',-153.8,YT,-122.4,MOT,'Un mot oumé, au dos d\'une rambarde : « spectateurs ». Il y a une seule place assise.'),('TMot4',-129.8,Y6,-161.6,MOT,'Un mot oumé, au pied d\'une fresque : « fin ». Il a été barré, puis réécrit, plus petit.'),
('TEsquive',-100.4,Y6,Z7,ESQ,'Module d\'esquive : deux esquives à la suite.')):objet(*a)
O.append('[node name="Libres" type="Node3D" parent="."]\n')
for i,(k,x,y,z) in enumerate((('caisse',-141.4,Y5+1,-97.),('bidon',-150.6,Y5+1,-95.6),('bidon',-134.6,Y5+1,-105.4),('caisse',-157.8,Y5+1,-110.),('roche',-160.,Y3+1.,-139),('roche',-119.6,Y3+1.,-138.6),('caisse',-146,Y5+1,-117.),('bidon',-154.4,Y5+1,-113.6))):noeud('Libres',k.capitalize(),'RigidBody3D',x if k!='roche' or x>-158 else -154.,y,z,'objet_libre',f'genre = "{k}"\ntaille = 1.0',i*1.3)
# ---------------------------------------------------------------- pirates : d'abord dans le noir, puis par le trou
O.append('[node name="Pirates" type="Node3D" parent="."]\n')
def pirate(n,x,z,sa,genre,car='gars',act='garde',yaw=0.,y=Y5+.05):O.append(f'[node name="{n}" type="Marker3D" parent="Pirates"]\ntransform = {tr(x,y,z,yaw)}\nscript = ExtResource("apparition")\nsalle = "{sa}"\ngenre = "{genre}"\ncaractere = "{car}"\nactivite = "{act}"\n')
pirate('Noir1',-150.4,-104.6,'noir','rodeur','gars',yaw=-W);pirate('Noir2',-147.,-115.2,'noir','rodeur','fou',yaw=-W);pirate('Noir3',-146.4,-92.2,'noir','rodeur','bleu',yaw=-W)
pirate('Chef',-159.4,-92.8,'breche','ferrailleur','meneur',yaw=-W);pirate('Trou1',-162.2,-93.4,'breche','rodeur','dur',yaw=-W);pirate('Trou2',-162.4,-91.4,'breche','rodeur','gars',yaw=-W)
