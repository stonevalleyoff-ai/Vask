# suite de aqueduc_scene.py : l'eau, les machines, les salles, les objets, les pirates
SCRIPTS=['bloc','panneau','salle','roche','rai','eau','bief','porte','pompe','deluge','partiteur','roue_eau','flotteur','radeau','jet','barriere','apparition','objet_libre','lampions','filambule','poissons','bouche_prise']
FLOTS=['station','canal','haut','pont','partiteur','citerne','roue','puits'];OU=dict(station='q3',canal='q4',haut='q2',pont='q2',partiteur='q6',citerne='q5',roue='q7',puits='q9')
RESERVE,MOT,ECLAT,CARNET,GOURDE=0,4,6,7,15
v3l=lambda l:'PackedVector3Array('+', '.join('%.3f, %.3f, %.3f'%tuple(a) for a in l)+')'
for n in FLOTS:
    p={'citerne':'q6','roue':'q6','puits':'q6'}.get(n,OU[n]);O.append(f'[node name="Flot_{n}" type="MeshInstance3D" parent="Vues/{p}"]\nmesh = ExtResource("{res("flot_"+n)}")\nmaterial_override = SubResource("m_{n}")\n')
def rai(p,x,y,z,h,r,f,t=(1.,.92,.72)):noeud('Vues/'+p,'Rai','MeshInstance3D',x,y-h/2,z,'rai',f'rayon = {r}\nhauteur = {h}\nforce = {f}\nteinte = Color({t[0]}, {t[1]}, {t[2]}, 1)')
for a in(('q2',-50,-30,14,52,5.,.17),('q2',-74,-31,2,50,4.,.15),('q2',-38,-31,-2,48,3.,.12),('q3',-104,-35,8,15,4.,.16),('q5',-68,-61,-96.7,25,3.6,.16),('q5',-90,-61,-105.2,25,4.2,.18),('q5',-74,-61,-114,25,2.6,.14),('q6',-60,-57,-62,13,3.2,.20),('q7',-34,-48,-86,26,3.6,.15),('q8',-15.5,-45,-46,14,3.4,.18),('q9',-35.5,-5,-55,62,2.2,.16)):rai(*a)
# ---------------------------------------------------------------- passages
groupe('Q1_Vestibule');noeud('Q1_Vestibule','PorteGrottes','Node3D',-2.5,-65,5,'porte','cle = "aqueduc"\nvers = "grottes"\ncode = "g10"\nentree = "aqueduc"\ncote = -1.0\nlumiere = Vector3(0.90, 0.80, 0.66)')
panneau('Q1_Vestibule',-15.2,-64.9,7.2,'Une porte haute d\'un mètre. Avec un paillasson.',2.6);panneau('Q1_Vestibule',-28.5,-64.9,6.5,'L\'aqueduc des Oumé. À sec. Quelque part au-dessus, un moteur tousse.',5)
groupe('Q2_Arche');panneau('Q2_Arche',-46.5,-63.9,8,'Le tablier s\'est effondré. Le mur, à droite, tient encore.',3.4)
# ---------------------------------------------------------------- la station
groupe('Q3_Station');p='Q3_Station';noeud(p,'BouchePrise','Node3D',-116,-47.95,-12.6,'bouche_prise','');noeud(p,'Bief','Node3D',-112,-50,7,'bief','taille = Vector2(43, 44)\nfond = -50.1\nbas = -99.0\nhaut = -49.62\nmontee = 0.12');noeud(p,'Reservoir','Node3D',-151,-44,7,'bief','rond = true\ntaille = Vector2(66, 66)\nfond = -52.0\nbas = -46.5\nhaut = -40.3\ndescente = 0.5')
noeud(p,'Pompe','Node3D',-106,-49.98,7,'pompe',f'raccords = {v3l([(-7.3,4.0,6.5),(-7.2,6.5,-5.5),(2.9,4.4,0.6)])}')
B(p,'Tole',(-107.9,-102.1),(-50,-43.4),(-13.75,-13.35),ROUILLE)
for x,z,l,t in((-98.6,3.2,2.6,True),(-98.8,12.6,2.6,True),(-101.2,-5.6,2.6,False),(-109.6,15.6,2.6,False),(-111.6,-1.2,2.4,True)):barricade(p,x,z,l,t,-49.98)
for a in((-96.6,-95.2,1.5,-2.4,-1.),(-96.2,-95.,1.1,-3.8,-2.6),(-101.4,-99.8,1.7,16.6,18.2),(-113.4,-112.,1.4,-4.6,-3.2),(-104.4,-103.,1.2,16.8,18.2)):B(p,'Caisse',a[:2],(-49.98,-49.98+a[2]),a[3:],COQUE)
panneau(p,-94.6,-49.9,8,'Les pirates pompent l\'eau de l\'aqueduc. Trois raccords, en orange. Sans eux, la pompe s\'étouffe.',4.2)
# ---------------------------------------------------------------- le déluge
groupe('Q4_Canal');CH=[tuple(a) for a in LIT]+[(-64.5,-69.5,-61.6),(-61.8,-69.9,-64.6),(-60.2,-70.1,-70),(-60,-73.3,-82),(-60,-79,-86),(-60,-84,-88)]
noeud('Q4_Canal','Deluge','Node3D',0,0,0,'deluge',f'chemin = {v3l(CH)}\nlong_canal = {LON[-1]:.2f}\ntole = NodePath("../../Q3_Station/Tole")')
# ---------------------------------------------------------------- le partiteur
groupe('Q6_Partiteur');dirs,dis=[],[]
for n in('citerne','roue','puits'):
    x,z=AP.OUV[n];d=np.array([x-AP.X6,z-AP.Z6]);d/=np.linalg.norm(d);dirs.append((d[0],0,d[1]));dis.append((d[0]*9.95,3.55 if n=='citerne' else 3.4,d[1]*9.95))
noeud('Q6_Partiteur','Partiteur','Node3D',AP.X6,-69.15,AP.Z6,'partiteur',f'sorties = {v3l(dirs)}\ndisques = {v3l(dis)}')
panneau('Q6_Partiteur',-57.5,-69.9,-56.5,'Une arrivée, trois sorties, une seule rigole. Les disques dorés la commandent.',5)
# ---------------------------------------------------------------- la citerne
groupe('Q5_Citerne');p='Q5_Citerne';noeud(p,'Bief','Node3D',-78,-80,-103,'bief',f'taille = Vector2(56, 56)\nfond = -86.0\nbas = {EAU_BASSE}\nhaut = {EAU_HAUTE}')
RAD=[(-93.4,-88.2),(-90.75,-96.75),(-99.4,-96.9),(-82.25,-88.6),(-82.25,-96.9),(-73.75,-96.6),(-65.25,-97.)]
for i,(x,z) in enumerate(RAD):noeud(p,f'Radeau{i+1}','AnimatableBody3D',x,-85.05,z,'radeau','bief = NodePath("../Bief")')
panneau(p,-76,-72.4,-79.6,'Une forêt de colonnes. Certaines n\'ont pas de chapiteau.',5)
for i,(x,z) in enumerate(((-82.25,-105.25),(-73.75,-96.75),(-90.75,-121.5))):noeud(p,f'Filambule{i+1}','Node3D',x,-86,z,'filambule',f'numero = {i}')
noeud(p,'Poissons','MultiMeshInstance3D',-76,-78,-101,'poissons','bief = NodePath("../Bief")')
noeud(p,'CristauxCulot','StaticBody3D',-81.9,-84.5,-126.6,'barriere','taille = Vector3(3.8, 3., 0.7)\nbesoin = "eclats"\ntransparent = true')
# ---------------------------------------------------------------- la roue, la galerie, le puits
groupe('Q7_Roue');noeud('Q7_Roue','Roue','Node3D',AP.XR,AP.YR,AP.ZR,'roue_eau',f'rayon = {AP.RR}');panneau('Q7_Roue',-39,-73.8,-80.4,'Une roue à aubes, faite pour monter des gens. Des petits gens.',4.5)
groupe('Q8_Galerie');p='Q8_Galerie'
for i,(z,c) in enumerate(((-57.2,0.),(-52.,1.4),(-37.4,.7),(-34.2,2.1))):
    s=-1 if i%2 else 1;x=-15.5+s*7.6;noeud(p,f'Jet{i+1}','Node3D',x,-52.9,z,'jet',f'long = 13.0\ndecalage = {c}',yaw=math.pi/2*s)
panneau(p,-15.6,-53.9,-61.5,'De l\'eau sous pression, et une poutre. Regarde le rythme avant d\'y aller.',3.5)
groupe('Q9_Puits');noeud('Q9_Puits','Flotteur','AnimatableBody3D',-35.5,-69.75,-55,'flotteur','course = 63.0')
groupe('Q10_Seuil');p='Q10_Seuil';noeud(p,'PorteTemple','Node3D',-117.2,-73,-104,'porte','genre = "pirate"\ncle = "cellier"\nvers = "temple"\ncode = "t5"\nentree = "seuil"\nlumiere = Vector3(0.86, 0.78, 0.66)');panneau(p,-113.4,-72.6,-104,'Le sous-sol du temple. Porte scellée, de l\'intérieur. Quelqu\'un tient à ce que ça reste fermé.',4.2)
# ---------------------------------------------------------------- salles
O.append('[node name="Salles" type="Node3D" parent="."]\n')
S_=[('q1','Vestibule',(-32.6,2),(-68,-56),(0,20),(-7,-64.88,5.1),1.57,-79,'L\'aqueduc est à sec. Remonte jusqu\'à ce qui le vide'),
('q2','La grande arche',(-93.4,-23),(-86,-28),(-20,36),(-30.4,-64.88,6.4),1.57,-79.5,'Traverse le pont, puis grimpe le long du dernier pilier'),
('q3','Station de pompage',(-135,-93.4),(-54,-28.6),(-14.4,37),(-91.6,-49.88,8),1.57,-58,'Casse les trois raccords de la pompe'),
('q4','Le grand canal',(-116,-70.4),(-74,-42),(-60,-14.4),(-105,-49.8,-11.4),0,-80,'Suis le canal'),
('q5','La citerne',(-104,-51),(-90,-60),(-131.5,-74.2),(-70,-72.38,-79.4),0,-93,'La porte du temple est de l\'autre côté, au ras des hautes eaux'),
('q6','Le partiteur',(-73,-46.5),(-73.5,-55),(-74.2,-49.6),(-56.4,-69.88,-56.6),.75,-80,'Tire sur un disque doré pour envoyer l\'eau ailleurs'),
('q7','La grande roue',(-52,-19.6),(-78,-46),(-101,-69.4),(-43.6,-73.88,-79.6),-.9,-84,'Il faut de l\'eau pour la faire tourner'),
('q8','La galerie haute',(-26,-6),(-63,-43),(-90,12),(-21.4,-58.05,-85.6),-1.57,-70,'Quelque chose brille au milieu de la salle des jets'),
('q9','Le puits',(-45.4,-27),(-74,0),(-60,-49.6),(-41.4,-69.9,-56.2),-1.8,-80,'Il monte jusqu\'à la surface, s\'il y a de l\'eau'),
('q10','Le seuil du temple',(-121,-101.4),(-75,-64),(-110,-98),(-104.4,-72.6,-104),1.57,-85,'Le temple est derrière')]
for c,n,x,y,z,d,l,f,t in S_:salle(c,n,x,y,z,d,l,float(f),t)
for a in(('r1','Le logement du gardien',(-19.6,-11.4),(-65.4,-62),(12.2,18.8),(-15.2,-64.88,13.2),3.14),('r2','Le pilier fendu',(-59.7,-56.3),(-76,-70),(8,11.4),(-58,-75.2,9.7),0),('r3','Derrière la grande roue',(-52.4,-45.),(-64.6,-60.4),(-88.8,-83.2),(-46.6,-63.9,-86),1.57),
 ('r4','Le culot de la citerne',(-84.6,-79.2),(-86.6,-82.4),(-131.8,-127),(-81.9,-85.7,-128),0),('r5','La niche du puits',(-32.6,-27.4),(-39.6,-35.6),(-57.2,-52.8),(-30.6,-38.9,-55),1.57),('r6','Au-dessus de la station',(-115.6,-105.6),(-34,-29),(27.6,36),(-110.5,-33.4,32.6),0),
 ('r7','À dos de filambule',(-76.4,-71.2),(-70,-66.2),(-130.8,-125.4),(-73.8,-69.5,-127.4),3.14)):salle(*a,-93. if a[0]!='r2' else -79.5,secret=True)
# ---------------------------------------------------------------- objets
O.append('[node name="Objets" type="Node3D" parent="."]\n')
for a in(('QMot1',-18.2,-64.9,15.2,MOT,'Un mot oumé, brodé sur l\'oreiller : « gardien ». En dessous, plus petit : « le meilleur ».'),('QEclat1',-58,-75.3,9.8,ECLAT,''),('QEclat2',-49.6,-64.0,-86,ECLAT,''),
 ('QCarnet2',-80.6,-85.9,-129.6,CARNET,'Carnet du pompiste, suite : « Il y a des piliers qui bougent, en bas. Je l\'ai dit au chef. Il m\'a répondu que c\'était mon problème. »'),('QMot2',-83,-85.9,-129.4,MOT,'Un mot oumé, au fond de la citerne : « propre ». Souligné trois fois.'),
 ('QEclat3',-29,-39,-55,ECLAT,''),('QReserve',-108,-33.5,33.4,RESERVE,'Réserve d\'énergie : 20 points de plus, pour toujours.'),('QEclat4',-73.8,-69.6,-128.6,ECLAT,''),
 ('QCarnet1',-100.6,-49.9,19,CARNET,'Carnet du pompiste : « La pompe vient d\'un lave-linge de croiseur. Elle essore, aussi. On ne sait pas pourquoi. »'),
 ('QGourde',-15.5,-52.9,-46,GOURDE,'Gourde oumée : ta réserve de secours, mais qui se remplit à chaque point d\'eau. Elle te relève quand ton armure tombe à zéro.'),
 ('QMot3',-112.2,-72.7,-101.4,MOT,'Un mot oumé, au-dessus de la porte du temple : « entrée ». Et, d\'une autre main : « sur invitation ».')):objet(*a)
O.append('[node name="Libres" type="Node3D" parent="."]\n')
for i,(k,x,y,z) in enumerate((('caisse',-96.6,-49,14.4),('bidon',-101.8,-49,1.),('bidon',-108.6,-49,12.2),('caisse',-112.6,-49,10.6),('roche',-28.4,-64,3.),('roche',-55,-69,-54.6),('roche',-41.6,-73,-91),('roche',-27,-73.2,-92.),('bidon',-98.4,-49,-7.8))):noeud('Libres',k.capitalize(),'RigidBody3D',x,y,z,'objet_libre',f'genre = "{k}"\ntaille = 1.0',i*1.3)
# ---------------------------------------------------------------- pirates
O.append('[node name="Pirates" type="Node3D" parent="."]\n')
def pirate(n,x,z,sa,genre,car='gars',act='garde',yaw=0.,y=-49.95,ronde=()):O.append(f'[node name="{n}" type="Marker3D" parent="Pirates"]\ntransform = {tr(x,y,z,yaw)}\nscript = ExtResource("apparition")\nsalle = "{sa}"\ngenre = "{genre}"\ncaractere = "{car}"\nactivite = "{act}"\n'+(f'ronde = {v3l(ronde)}\n' if ronde else ''))
pirate('Pompiste',-101.8,8.6,'q3','rodeur','bleu','repare',1.57);pirate('Garde1',-108.4,17.6,'q3','rodeur','gars','parle',-2.4);pirate('Garde2',-109.9,18.6,'q3','rodeur','fou','ecoute',.8);pirate('Chef',-110.4,-3.6,'q3','ferrailleur','meneur','garde',-1.2,ronde=((-110.4,-49.95,-3.6),(-99.5,-49.95,-9.)))
for n,x,y,z,sa,g in(('Vigie1',-52,-58.5,12,'q2','guetteur'),('Vigie2',-72,-46,3,'q2','guetteur'),('Cogneur',-23,-64,-92,'q7','cogneur')):pirate(n,x,z,sa,g,y=y)
