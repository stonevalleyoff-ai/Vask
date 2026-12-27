# suite de grottes_scene.py : salles, recoins, objets, bêtes, énigmes
SCRIPTS=['bloc','panneau','salle','roche','parasol','rai','eau','apparition','illusion','barriere','harde','drefenain','lampions','cristaux','cristal_chanteur','rideau','montecharge','source','objet_libre','antre','carillon','porte_oumee','passage']
f_=lambda x,z,y:round(C.sol(x,z,y)+.12,2)
RESERVE,MOT,ECLAT,CARNET,AUDIO=0,4,6,7,14
def pose(p,n,m,x,y,z,yaw=0,e=1.,tan=0.,mat='mflore1',lum=None):O.append(f'[node name="{nom(n,p)}" type="MeshInstance3D" parent="{p}"]\ntransform = {tr(x,y,z,yaw,e,tan)}\nmesh = ExtResource("{res(m)}")\nmaterial_override = SubResource("{mat}")\n')
# --- lac de sable : la foreuse tombée avant Soren
groupe('G1_Lac');yf=C.sol(330,-150,-50)
for n_,sz,x,y,z,yaw,tan,mt in(('Foreuse',(8,6,8),332.5,yf+1.2,-149,.5,.42,ROUILLE),('Arbre',(1.6,15,1.6),326.8,yf+2.6,-151.4,.55,1.12,COQUE),('Bras',(7,1,2),337,yf+3.8,-153,1.2,.7,SOMBRE)):O.append(f'[node name="{n_}" type="StaticBody3D" parent="G1_Lac"]\ntransform = {tr(x,y,z,yaw,1,tan)}\nscript = ExtResource("bloc")\ntaille = {v3(sz)}\nmatiere = {mt}\n')
for i in range(5):O.append(f'[node name="Helice{i}" type="StaticBody3D" parent="G1_Lac"]\ntransform = {tr(326.8-(i-2)*1.25,yf+2.6-(i-2)*1.18*.0+(2-i)*.55,-151.4-(i-2)*2.05,.55,1,1.12)}\nscript = ExtResource("bloc")\ntaille = Vector3(2.6, 0.35, 2.6)\nmatiere = {SOMBRE}\n')
panneau('G1_Lac',318,f_(318,-152,-50),-152,'Trente mètres de chute, amortis par le sable. Impossible de remonter par là.',5)
# --- racines basses du passage vers les terriers
groupe('G3_Terriers')
for z,x in((-119,313.6),(-111,312.2)):
    y=C.sol(x,z,-58)+1.72;O.append(f'[node name="{nom("RacineBasse","G3_Terriers")}" type="StaticBody3D" parent="G3_Terriers"]\ntransform = {tr(x,y,z,.12)}\n');k=O[-1].split('"')[1];O.append(f'[node name="Dessin" type="MeshInstance3D" parent="G3_Terriers/{k}"]\nmesh = ExtResource("{res("racine_basse")}")\nmaterial_override = SubResource("mflore1")\n');O.append(f'[node name="Forme" type="CollisionShape3D" parent="G3_Terriers/{k}"]\ntransform = Transform3D(0, 1, 0, -1, 0, 0, 0, 0, 1, 0, 0, 0)\nshape = SubResource("racine")\n')
for i,(x,z,tm) in enumerate(((306,-70,1.),(312,-66,1.3),(319,-71,.9),(322,-79,1.2),(315,-80,.7),(304,-79,1.1),(310,-74,.8),(300.5,-73,1.5),(317.5,-87,1.2))):
    y=C.sol(x,z,-56);pose('G3_Terriers','Trou','terrier',x,y+.02,z,i*1.3,1.25);O.append(f'[node name="Drefenain{i+1}" type="Node3D" parent="G3_Terriers"]\ntransform = {tr(x,y,z,i)}\nscript = ExtResource("drefenain")\ntimide = {tm}\n')
panneau('G3_Terriers',311,f_(311,-88,-56),-88,'Des trous partout. Ça bouge, puis ça se tait dès que tu marches.',4)
# --- jardin
groupe('G2_Jardin');panneau('G2_Jardin',286,-53.6,-112,'Tout ça vit sous le désert, et personne là-haut ne s\'en doute.',5)
def lamp(n,p,x,y,z,nb,zo,t):noeud(p,n,'Node3D',x,y,z,'lampions',f'nombre = {nb}\nzone = {v3(zo)}\nteinte = Color({t[0]}, {t[1]}, {t[2]}, 1)')
lamp('LampionsJardin','G2_Jardin',246,-50,-104,11,(30,9,24),(.4,1.,.8));groupe('G6_Caverne');lamp('LampionsCaverne','G6_Caverne',100,-42,-86,7,(34,8,22),(.45,.8,1.))
# --- grande caverne : la harde
yc=[C.sol(x,z,-54) for x,z in CHEMIN];O.append(f'[node name="Harde" type="Node3D" parent="G6_Caverne"]\nscript = ExtResource("harde")\nchemin = PackedVector3Array('+', '.join(f'{x:.2f}, {y:.2f}, {z:.2f}' for (x,z),y in zip(CHEMIN,yc))+')\n')
panneau('G6_Caverne',148,-52.6,-98,'Ils ne t\'ont même pas regardé.',5)
# --- cascade de sable
groupe('G5_Cascade');noeud('G5_Cascade','Rideau','Node3D',196,-62,-60,'rideau');panneau('G5_Cascade',190,f_(190,-54,-76),-54,'Le sable s\'écoule encore plus bas, dans le noir. Il faudrait figer la cascade pour descendre.',5)
# --- cristaux chanteurs
groupe('G9_Cristaux');O.append(f'[node name="Cristaux" type="Node3D" parent="G9_Cristaux"]\nscript = ExtResource("cristaux")\nstele = Vector3(18, -61.4, -92)\n')
for i,(x,z,h,n_) in enumerate(((3,-86,6.4,0),(8,-105.5,5.6,1),(24,-107,4.8,2),(34,-100,4.,3),(27,-78.5,3.3,4))):noeud('G9_Cristaux/Cristaux',f'Chanteur{n_}','StaticBody3D',x,C.sol(x,z,-52)-.25,z,'cristal_chanteur',f'note = {n_}\nhaut = {h}',i)
p='G9_Cristaux';B(p,'Marche',(15.2,20.8),(-61.6,-61.2),(-94.8,-89.2),PALE);B(p,'Marche',(16.2,19.8),(-61.2,-60.9),(-93.8,-90.2),DORE);B(p,'Stele',(17.4,18.6),(-60.9,-58.6),(-92.3,-91.7),PALE);B(p,'Glyphe',(17.65,18.35),(-60.4,-59.),(-92.36,-91.64),DORE)
# --- l'antre de la Tympane : cinq grands cristaux, des pierres, et elle
groupe('G11_Antre');CX,CZ=20.,-150.;yA=C.sol(CX,CZ,-56)
O.append(f'[node name="Antre" type="Node3D" parent="G11_Antre"]\ntransform = {tr(CX,yA,CZ)}\nscript = ExtResource("antre")\nsortie = {v3((17.2,C.sol(17.2,-125,-58),-125))}\nentree = {v3((40,C.sol(40,-130,-58),-130))}\n')
for i,(a,r_,h) in enumerate(((102,13.,5.4),(168,11.5,4.8),(226,13.5,5.8),(284,12.,5.),(334,11.,4.6))):
    x,z=CX+r_*math.sin(math.radians(a)),CZ+r_*math.cos(math.radians(a));noeud('G11_Antre/Antre',f'Carillon{i}','StaticBody3D',x-CX,C.sol(x,z,-55)-.25-yA,z-CZ,'carillon',f'note = {(1,3,0,4,2)[i]}\nhaut = {h}',i)
panneau('G11_Antre',45.5,f_(45.5,-114,-58),-114,'La paroi est rayée, à deux mètres de haut. Et au-dessus aussi. Plus un bruit, ici.',4)
# --- monte-charge et porte de l'aqueduc
groupe('G10_MonteCharge');p='G10_MonteCharge';noeud(p,'MonteCharge','AnimatableBody3D',16.5,-64.72,8.5,'montecharge','course = 53.0')
for s in(-1,1):
    B(p,'Rail',(16.5+s*2.5-.18,16.5+s*2.5+.18),(-65,-10),(12.1,12.5),DORE)
    B(p,'Colonne',(16.5+s*3.6-.6,16.5+s*3.6+.6),(-65.4,-58),(3.4,4.6),PALE)
B(p,'Linteau',(12.3,20.7),(-58,-56.8),(3.3,4.7),PALE);B(p,'Lisere',(12.4,20.6),(-58.12,-58),(3.25,4.75),DORE)
for z in(1.7,8.3):B(p,'Montant',(-3.2,-1.6),(-65.2,-59.8),(z-.7,z+.7),PALE)
B(p,'Fronton',(-3.2,-1.6),(-59.8,-58.6),(1,9),PALE);noeud(p,'PorteAqueduc','Node3D',-2.5,-62.5,5,'porte_oumee','');noeud(p,'VersAqueduc','Node3D',-6.4,-62,5,'passage','taille = Vector3(3, 7, 8)\nvers = "aqueduc"\ncode = "q1"\nentree = "porte"')
# --- source chaude
groupe('G8_Source');noeud('G8_Source','Source','Node3D',80,-65.2,-31,'source')
# --- crâne, voix, faille
groupe('G7_Ossuaire');noeud('G7_Ossuaire','Cristaux','StaticBody3D',91.3,-58.1,-143.6,'barriere','taille = Vector3(2.8, 2.8, 0.7)\nbesoin = "eclats"\ntransparent = true')
groupe('Recoins');noeud('Recoins','Illusion','Node3D',42.9,-60,-82.7,'illusion','taille = Vector3(7.2, 5.4, 0.9)\nmatiere = 0');B('Recoins','Eboulis',(118,136),(-15.2,-12.4),(-46,-33),FERME)
panneau('Recoins',127,-19.6,-38,'Au-dessus, la coque d\'un cargo. Des débris y tombent sans arrêt : il faudrait les figer pour passer.',4)
# ---------------------------------------------------------------- salles
O.append('[node name="Salles" type="Node3D" parent="."]\n')
S=[('g1','Lac de sable',(292,352),(-64,-8),(-186,-131),(316,-150,-50),-2.2,'Quelque chose brille au fond, vers l\'ouest'),
('g2','Jardin lumineux',(210,296),(-72,-22),(-146,-64),(284,-112,-50),1.4,'Traverse le jardin. La sortie est à l\'ouest, en haut de la rampe'),
('g3','Terriers',(290,333),(-70,-46),(-131,-58),(311,-94,-58),3.14,'Reste immobile. Quelque chose t\'observe'),
('g4','Galerie des racines',(148,214),(-90,-30),(-114,-86),(206,-100,-55),1.57,'Le rose fait rebondir'),
('g5','Cascade de sable',(178,214),(-84,-42),(-86,-40),(204,-70,-60),3.14,'Le sable tombe trop fort pour marcher dessous'),
('g6','Grande caverne',(44,158),(-70,-14),(-128,-44),(147,-98,-49),1.57,'La harde fait toujours le même tour'),
('g7','Ossuaire',(74,138),(-64,-34),(-168,-120),(112,-136,-55),0,'Quelque chose de bien plus grand a vécu ici'),
('g8','Source chaude',(64,102),(-68,-50),(-50,-18),(88,-44,-60),3.14,'Repose-toi'),
('g9','Grotte aux cristaux',(-12,52),(-66,-34),(-116,-72),(17,-110,-57),3.14,'Scanne la stèle, au milieu'),
('g10','Monte-charge',(0,36),(-68,-5),(-76,20),(17,-12,-60),3.14,'Il remonte vers l\'épave'),
('g11','Antre de la Tympane',(-8,46),(-67,-36),(-177,-114),(42.6,-124.5,-58),.45,'Fais le moins de bruit possible')]
for c,n,x,y,z,d,l,t in S:salle(c,n,x,y,z,(d[0],f_(d[0],d[1],d[2]),d[1]),l,-69. if c=='g4' else -88.,t)
SE_=[('h1','Balcon du lac',(357,371),(-50.6,-42),(-165,-152),(362.5,-49.9,-158),-1.57),('h2','Derrière les fougères',(229,245),(-68.6,-62),(-61,-48),(237.7,-67.9,-57),3.14),('h3','La canopée',(228,249),(-37.4,-30),(-150,-134.6),(238,-36.9,-137),0),
('h4','Nid des racines',(170,184),(-41.5,-35),(-91,-78),(177,-40.9,-86),3.14),('h5','Derrière le sable',(189,204),(-66.6,-59),(-56,-41),(196,-65.9,-51),3.14),('h6','Au-dessus de la harde',(83,104),(-55,-48),(-134,-113),(94,-54.5,-119),0),
('h7','Dans le crâne',(82,95),(-60,-51),(-155,-144.4),(90,-59.2,-149),1.57),('h8','Sous la source',(54,68),(-65.6,-59),(-40,-26),(64,-64.9,-33),1.57),('h9','La voix derrière le mur',(38.6,47),(-62.6,-57),(-82.4,-72.4),(43,-61.9,-79),3.14),
('h10','Cage du monte-charge',(20.6,29),(-41.6,-35),(3,14),(23.5,-40.9,8.5),-1.57),('h11','La faille',(116,138),(-20.6,-12),(-49,-31),(119,-19.9,-40),-1.57)]
for a in SE_:salle(*a[:7],-88.,secret=True)
# ---------------------------------------------------------------- objets
O.append('[node name="Objets" type="Node3D" parent="."]\n')
for n,x,y,z,k,t in(('GEclat1',366.5,-50,-158,ECLAT,''),('GEclat2',238,-36.65,-143.5,ECLAT,''),('GEclat3',196.5,-66,-45,ECLAT,''),('GEclat4',94,-54.6,-129.5,ECLAT,''),
('GReserve',134,-20,-36,RESERVE,'Réserve d\'énergie : 20 points de plus, pour toujours.'),
('GCarnet1',240.5,-68,-52.5,CARNET,'Carnet d\'un foreur : « Tombé il y a neuf jours. J\'ai arrêté de compter les fleurs qui se ferment quand je passe. Le chef peut attendre. »'),
('GCarnet2',59.5,-65,-33,CARNET,'Même écriture : « La source est chaude. Les gros viennent boire le soir, ils me contournent. Je crois que je suis bien, ici. »'),
('GCarnet3',26,-41,8.5,CARNET,'Dernière page : « J\'ai fait repartir leur monte-charge une fois. Je suis monté à mi-hauteur. Puis je suis redescendu. »'),
('GMot1',178,-41,-81.5,MOT,'Un mot oumé, gravé très haut : « petit ». Barré, et remplacé par « suffisant ».'),('GMot2',42.8,-62,-75.4,MOT,'Un mot oumé, chuchoté par la pierre : « écoute ». Dit comme on parle à un élève lent.'),
('GMot3',86.5,-59.4,-150,MOT,'Un mot oumé, peint dans le crâne : « ancêtre ». Suivi de « probablement pas le nôtre ».')):objet(n,x,y,z,k,t)
O.append('[node name="Libres" type="Node3D" parent="."]\n')
for i,(k,x,z,yr,t_) in enumerate((('bidon',324,-143,-50,1),('caisse',329,-141,-50,1),('roche',318,-140,-50,1.1),('roche',309,-92,-56,1),('roche',282,-108,-54,.9),('roche',262,-96,-60,1.1),('roche',279,-104,-54,1),('roche',200.5,-66.5,-60,1),
 ('roche',114,-70,-61,1.1),('roche',119,-67,-61,.9),('roche',108,-68,-61,1.),('roche',84,-108,-61,1.),('roche',90,-40,-65,1.),('roche',38,-92,-57,1.),('roche',33,-96,-57,.9),('roche',36.4,-139,-57,1.),('roche',33.5,-136,-57,.9),('roche',38,-151,-57,1.),('roche',27,-168.5,-57,1.1),('roche',15,-169,-57,.9),('roche',1.5,-152,-57,1.),('roche',5,-140,-57,1.1),('roche',13,-134,-57,.9),('roche',26,-150,-57,1.),('roche',14.5,-154,-57,.9),('caisse',12,-6,-60,1),('bidon',20,-8,-60,1))):
    noeud('Libres',k.capitalize(),'RigidBody3D',x,C.sol(x,z,yr)+.6,z,'objet_libre',f'genre = "{k}"\ntaille = {float(t_)}',i*1.3)
O.append('[node name="Pirates" type="Node3D" parent="."]\n')
for i,(x,y,z) in enumerate(((112,-52,-78),(84,-50,-94))):O.append(f'[node name="Guetteur{i+1}" type="Marker3D" parent="Pirates"]\ntransform = {tr(x,y,z)}\nscript = ExtResource("apparition")\nsalle = "g6"\ngenre = "guetteur"\n')
