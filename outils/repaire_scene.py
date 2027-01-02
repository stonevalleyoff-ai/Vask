# suite de repaire.py : la scène de la base.
import blocs as BL                                          # BL n'est plus la couleur, à partir d'ici
def dessin(par,mesh,nom='Dessin',mat='mmobile',plus=''):O.append(f'[node name="{nom}" type="MeshInstance3D" parent="{par}"]\ncast_shadow = 0\nmesh = ExtResource("x_{mesh}")\nmaterial_override = SubResource("{mat}")\n{plus}')
SC_.append(f'[node name="Flammeches" type="MultiMeshInstance3D" parent="Decor"]\ntransform = {tr(-222,LAVE,-164)}\nscript = ExtResource("flammeches")\nnombre = 520\nmaterial_override = SubResource("mflam")\n')
LIT=(-246.,LAVE-10.4,-124.);octets=', '.join(str(int(v)) for v in NAGE.T.ravel())
O.append(f'[node name="Traqueuse" type="AnimatableBody3D" parent="."]\ntransform = {tr(*LIT,2.)}\nscript = ExtResource("traqueuse")\nreveillee = true\nniveau = {LAVE}\norigine = Vector2({LO[0]}, {LO[2]})\ngrille = Vector2i({nx}, {nz})\npas = {CEL}\ncases = PackedByteArray({octets})\n')
O.append(f'[node name="couveuse" type="MeshInstance3D" parent="Traqueuse"]\ntransform = Transform3D(1.25, 0, 0, 0, 1.25, 0, 0, 0, 1.25, 0, 0, 0)\ncast_shadow = 0\nextra_cull_margin = 30.0\nmesh = ExtResource("x_couveuse")\nmaterial_override = SubResource("mbete")\n')
# ------------------------------------------------------------------ les planches qui flottent entre les pontons
BL.groupe('Dalles');k=0
LIENS=dict(quai=((-214,-124.2),(-214,-130.0),1),garde_ouest=((-219.5,-134.6),(-231.5,-136.6),3),garde_est=((-208.5,-134.6),(-197.5,-137.4),3),garde_arme=((-214.4,-139.),(-218.4,-156.2),4),ouest=((-239.4,-141.5),(-250.6,-145.2),3),fonderie=((-256.4,-157.),(-262.,-164.),2),ouest_arme=((-249.5,-152.6),(-231.6,-161.6),4),est=((-190.6,-142.5),(-184.6,-148.5),2),est_arme=((-188.,-159.4),(-212.,-163.8),6),arme_nord=((-219.7,-175.5),(-215.8,-191.8),4),forage=((-262.8,-181.8),(-255.4,-196.4),4),nord_forage=((-222.2,-200.6),(-244.6,-201.6),5),grue=((-200.6,-151.4),(-188.2,-149.8),3))
for n_,(a,b,n) in LIENS.items():
    a,b=np.array(a,float),np.array(b,float);L=np.linalg.norm(b-a);d=(b-a)/L;jeu=(L-n*3.9)/(n+1);k=0
    for i in range(n):p=a+d*(jeu*(i+1)+3.9*(i+.5));noeud('Dalles',f'{n_}{i+1}',(p[0],YP-.05,p[1]),'dalle_braise','boite = Vector3(3.9, 1.0, 2.6)\nhaut = 1.0','AnimatableBody3D',lacet=math.atan2(-d[1],d[0]));dessin(f'Dalles/{n_}{i+1}','planche')
    print(n_,'jeu',round(jeu,2),end=' ; ')
# ------------------------------------------------------------------ les cornes de brume, bâillonnées
BL.groupe('Cornes');CO=[('Garde',(-218.5,YP+2.3,-131.6),.9),('Ouest',(-251.,YP+2.3,-147.8),.8),('Baraques',(-177.2,YP+2.3,-158.2),-1.2),('Arme',(-224.6,CE[1]+2.3,-156.8),.3),('Nord',(-207.8,NO[1]+2.3,-194.4),-.6)]
for n_,p,a in CO:noeud('Cornes',f'Corne{n_}',p,'corne_brume',f'garnison = "{dict(Baraques="fb2").get(n_,"")}"','StaticBody3D',lacet=a);dessin(f'Cornes/Corne{n_}','corne')
# ------------------------------------------------------------------ portes, leviers, anneaux
BL.groupe('Portes');noeud('Portes','VersLeFleuve',(-214.,-32.,-97.4),'passage','taille = Vector3(5, 5, 1.6)\nvers = "fleuve"\ncode = "fl5"\nentree = "repaire"');repere('Arrivee_fleuve',(-214.,-34.3,-101.4),0.)
noeud('Portes','PorteDuRelais',PW,'porte_forge','cles = PackedStringArray("fb_est", "fb_ouest")\nfait = "fb_porte"\nrefus = "Deux lampes éteintes. Deux câbles : l\'un part vers les baraques, l\'autre vers la fonderie."',lacet=0.);dessin('Portes/PorteDuRelais','battant')
noeud('Portes','PorteDuForage',(XO[0],XO[1],-206.8),'herse','cle = "fb_alerte"\nlevee = 3.9\nrefus = "La porte du forage. Fermée, et ça gronde derrière. Les pirates passent devant sans la regarder."\nannonce = "Au nord-ouest, une grande porte se lève. Les derniers pirates fuient par là."',lacet=PI/2);dessin('Portes/PorteDuForage','porte_forage')
noeud('Portes','VersLeForage',(XO[0],XO[1]+2.,-208.6),'passage','taille = Vector3(4.4, 5, 1.6)\nvers = "forage"\ncode = "fo0"\nentree = "repaire"\nbesoin = "fb_alerte"');noeud('Portes','VersLesPlafonds',(CHE[0],-3.,CHE[2]),'passage','taille = Vector3(2.8, 2.4, 2.8)\nvers = "plafonds"\ncode = "pl5"\nentree = "repaire"\nenvers = true');repere('Arrivee_plafonds',(CHE[0]-.2,YR+.15,CHE[2]),PI/2);repere('Arrivee_forage',(XO[0],XO[1]+.1,-203.6),PI)
BL.groupe('Machines')
for n_,p,a,c,t in(('LevierEst',(-172.9,YU+.7,-169.4),-PI/2,'fb_est','Un câble se tend, vers le nord. Et ça a claqué fort.'),('LevierOuest',(-263.,FON[1]+.7,-177.6),PI/2,'fb_ouest','Un câble se tend, vers le nord. Et ça a claqué fort.')):noeud('Machines',n_,p,'levier_forge',f'cle = "{c}"\nbruyant = true\ntexte = "{t}"',lacet=a);dessin(f'Machines/{n_}','levier')
noeud('Machines','Relais',(-214.2,YR+.1,-210.),'relais','')
noeud('Machines','AnneauGrue',(-212.,-13.,-150.),'anneau','');noeud('Machines','AnneauNord',(-221.,-15.,-186.),'anneau','')
noeud('Machines','Grille',(-203.,YP+1.2,-150.72),'barriere','taille = Vector3(1.6, 2.1, 0.3)\nbesoin = "fusion"','StaticBody3D')
# ------------------------------------------------------------------ ce qu'on lit
BL.groupe('Indices')
BL.panneau('Indices',-214.,QU[1]+.1,-114.,'Des bottes, toutes emballées de chiffon. À côté, une liste de noms. Sept sont rayés.',3.)
BL.panneau('Indices',-214.,YP+.1,-133.,'Personne ne parle. Ils marchent sur la pointe des pieds, et ils regardent par terre, entre les planches.',4.)
BL.panneau('Indices',-222.,CE[1]+.1,-158.6,'Une arme, longue comme une maison. Au milieu, une cage, vide. Tout est branché dessus. Il n\'y manque que ce qu\'on met dedans.',4.5)
BL.panneau('Indices',-180.,YP+.1,-152.4,'Des ardoises sur la table. Ils jouent aux cartes sans dire un mot.',3.)
BL.panneau('Indices',-214.,NO[1]+.1,-202.5,'Un seuil oumé. La Main Noire a fait passer une antenne par la cheminée.',3.)
O.append('[node name="Salles" type="Node3D" parent="."]\n')
BL.salle('fbs1','La cabine de la grue',(-206.,-200.),(-15.4,-11.),(-158.,-152.9),(-203.,-14.8,-155.4),0.,-60.,secret=True);BL.salle('fbs2','La baraque soudée',(-204.9,-201.1),(-33.5,-29.9),(-153.9,-150.8),(-203.,YP+.2,-152.),0.,-60.,secret=True);BL.salle('fbs3','Le guet des baraques',(-175.5,-171.7),(-29.8,-27.),(-155.7,-151.5),(-173.6,YU+.2,-153.6),0.,-60.,secret=True)
BL.salle('fb4','Le Relais',(-224.,-204.),(-33.5,-4.),(-228.,-206.8),(-214.,-32.,-210.),0.,LAVE+.5,'On parle, là-haut')
BL.salle('fb4b','Le Relais',(-224.,-204.),(-12.,-4.),(-206.8,-199.8),(-214.,YR+.1,-208.),0.,LAVE+.5,'On parle, là-haut')
BL.salle('fb0','L\'entrée de la base',(-222.,-206.),(-37.,-26.),(-112.6,-96.),(-214.,-34.3,-103.),0.,LAVE+.5,'Pas un bruit')
BL.salle('fb3','La fonderie',(-285.,-258.4),(-42.,8.),(-188.,-162.5),(-262.,FON[1]+.1,-170.),PI/2,LAVE+1.,'Ici on fond, ici on forge')
BL.salle('fb2','Les baraques',(-189.,-160.),(-42.,8.),(-180.,-147.5),(-180.,YP+.1,-151.),0.,LAVE+1.,'Ils dorment d\'un œil')
BL.salle('fb1','La darse',(-284.,-158.),(-42.,14.),(-214.,-112.6),(-214.,QU[1]+.1,-117.),0.,LAVE+1.,'Elle nage dessous')
O.append('[node name="Reprises" type="Node3D" parent="."]\n')
for n,p,l,r in(('Entree',(-214.,-34.3,-102.),0.,4.),('Quai',tuple(QU+UP*.1),0.,6.),('Garde',(-213.,YP+.1,-134.),0.,3.6),('Ouest1',(-236.,YP+.1,-137.),PI/2,3.6),('Ouest2',(-254.,YP+.1,-152.),0.,4.),('Fonderie',(-264.,FON[1]+.1,-173.),PI/2,7.),('Est1',(-193.,YP+.1,-138.),-PI/2,3.6),('Baraques',(-180.,YP+.1,-151.4),0.,4.),('Cour',(-179.6,YP+.1,-164.),PI,5.),('Arme',(-216.6,CE[1]+.1,-164.5),PI/2,6.),('Nord',(-214.,NO[1]+.1,-198.),0.,6.),('Forage',tuple(XO+UP*.1),0.,5.),('Cheminee',(-214.,-32.1,-210.5),0.,3.),('Relais',(-214.,YR+.1,-207.4),0.,5.),('Grue',(-203.,-14.8,-155.4),0.,1.4),('BaraqueGrue',(-203.,YP+.1,-149.4),0.,2.)):repere(n,p,l,'Reprises',r)
# ------------------------------------------------------------------ les pirates : ils ont plus peur d'elle que de Soren
O.append('[node name="Pirates" type="Node3D" parent="."]\n')
def pirate(n,sa,x,y,z,l,car='gars',act='garde',ronde=(),genre='rodeur',fixe=False):O.append(f'[node name="{n}" type="Marker3D" parent="Pirates"]\ntransform = {tr(x,y,z,l)}\nscript = ExtResource("apparition")\nsalle = "{sa}"\ngenre = "{genre}"\ncaractere = "{car}"\nactivite = "{act}"\n'+(f'ronde = {va([V(*p) for p in ronde])}\n' if len(ronde) else '')+('fixe = true\n' if fixe else ''))
pirate('Garde1','fb1',-211.,YP,-136.2,0.,'gars','garde',((-211.,YP,-136.2),(-211.6,YP,-132.4),(-216.2,YP,-132.)));pirate('Ouest1','fb1',-235.,YP,-137.6,1.2,'bleu','repare');pirate('Ouest2','fb1',-253.4,YP,-149.,2.,'gars','garde',((-253.4,YP,-149.),(-253.2,YP,-154.6)))
pirate('Est1','fb1',-193.6,YP,-137.,-2.,'bleu','appuye');pirate('Arme1','fb1',-216.,CE[1],-167.6,-1.6,'dur','repare');pirate('Arme2','fb1',-226.4,CE[1],-160.4,.6,'gars','garde',((-226.4,CE[1],-160.4),(-217.6,CE[1],-158.8),(-214.4,CE[1],-166.4)));pirate('Nord1','fb1',-216.6,NO[1],-198.,.3,'dur','garde',((-216.6,NO[1],-198.),(-210.8,NO[1],-197.6)),genre='ferrailleur')
pirate('Cour1','fb2',-180.4,YP,-157.1,0.,'gars','assis');pirate('Cour2','fb2',-178.4,YP,-154.1,PI,'bleu','assis');pirate('Cour3','fb2',-180.,YP,-166.,.2,'meneur','garde',((-180.,YP,-166.),(-179.8,YP,-162.4)));pirate('Dortoir','fb2',-173.2,YP,-163.2,1.6,'bleu','dort')
pirate('Fondeur','fb3',-268.2,FON[1],-179.1,PI,'gars','repare');pirate('Fonderie2','fb3',-262.6,FON[1],-172.,-PI/2,'dur','garde',((-262.6,FON[1],-172.),(-266.,FON[1],-168.4)))
O.append('[node name="Objets" type="Node3D" parent="."]\n')
BL.objet('Fusion',-273.9,FON[1]+1.3,-178.4,25,'La Fusion : un crachat de métal blanc. Ça coule, ça colle, ça perce les boucliers et ça ouvre ce qu\'on a soudé. Et ça ne fait presque pas de bruit.')
BL.objet('CarnetSilence',-186.6,YP+.75,-154.2,7,'Un carnet de la Main Noire : « Règle un : pas un bruit. Règle deux : si elle vient, pas un geste. Règle trois : ne pas courir vers les autres. »')
BL.objet('CarnetArme',-213.9,CE[1]+1.4,-163.6,7,'Un carnet de la Main Noire : « Montée, réglée, branchée. Le chef demande si ça marche. Ça marche à vide. On verra le jour où il y aura quelque chose dans la cage. »')
BL.objet('CarnetFonderie',-267.4,FON[1]+1.3,-180.4,7,'Un carnet de la Main Noire : « On ne tape plus. On coule, c\'est tout. Le dernier qui a pris un marteau, on a retrouvé le marteau. »')
BL.objet('ReserveGrue',-203.6,-14.6,-156.2,0,'Réserve d\'énergie : 20 points de plus, pour toujours. Le grutier la gardait pour lui.')
BL.objet('EclatSoude',-203.,YP+.95,-152.6,6,'Éclat de mémoire oumé, volé, puis enfermé : une leçon de chant. Le maître reprend l\'élève vingt fois. « Plus bas. Tu vas la réveiller. »')
BL.objet('MotGuet',-173.6,YU+.9,-154.4,4,'Un mot oumé gravé sur une douille : « dors ».')
mats='[ext_resource type="Shader" path="res://shaders/couveuse.gdshader" id="sbete"]\n@@[sub_resource type="ShaderMaterial" id="mbete"]\nshader = ExtResource("sbete")\nshader_parameter/grain = ExtResource("grain")\nshader_parameter/braise_y = %s\n'%LAVE
ecrire_scene('repaire','Repaire','forges',(-214.,-34.3,-102.),0.,dict(herse='herse_forge',traqueuse='traqueuse',dalle_braise='dalle_braise',corne_brume='corne_brume',porte_forge='porte_forge',levier_forge='levier_forge',relais='relais',anneau='anneau',barriere='barriere',apparition='apparition',plafond='plafond_aimant'),dict(lac='mlac',coulee='mcoulee',four='mfour'),(LIT[0],LIT[2],13.),mats,dens=.0036)
s=open('scenes/region/repaire.tscn').read();a_='[node name="Solide_aimant" type="StaticBody3D" parent="Decor"]\nscript = ExtResource("solide")';assert s.count(a_)==1;s=s.replace(a_,a_.replace('"solide"','"plafond"')).replace('mines_attente = 9999.0',f'mines_attente = 9999.0\nmarteau = 0.0\ncroutes = PackedFloat32Array({LO[0]}, {HI[0]}, {LO[2]}, {HI[2]}, {LAVE})',1);open('scenes/region/repaire.tscn','w').write(s)
json.dump([[float(v) for v in p] for p in SPI],open('/tmp/spirale.json','w'))
