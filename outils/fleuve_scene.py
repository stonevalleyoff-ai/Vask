# suite de fleuve.py : la scène du Fleuve de braise.
import blocs as BL                                          # BL n'est plus la couleur, à partir d'ici
def dessin(par,mesh,nom='Dessin',mat='mmobile',plus=''):O.append(f'[node name="{nom}" type="MeshInstance3D" parent="{par}"]\ncast_shadow = 0\nmesh = ExtResource("x_{mesh}")\nmaterial_override = SubResource("{mat}")\n{plus}')
SC_.append(f'[node name="Flammeches" type="MultiMeshInstance3D" parent="Decor"]\ntransform = {tr(-246,LAVE,4)}\nscript = ExtResource("flammeches")\nnombre = 620\nmaterial_override = SubResource("mflam")\n')
# la bête : elle dort entre la rive et la première île, la tête vers l'ouest
LIT=(-241.5,LAVE-1.1,-37.);octets=', '.join(str(int(v)) for v in NAGE.T.ravel())
O.append(f'[node name="Traqueuse" type="AnimatableBody3D" parent="."]\ntransform = {tr(*LIT,-PI/2)}\nscript = ExtResource("traqueuse")\nniveau = {LAVE}\norigine = Vector2({LO[0]}, {LO[2]})\ngrille = Vector2i({nx}, {nz})\npas = {CEL}\ncases = PackedByteArray({octets})\nilot = Vector3({I1[0]-2}, {I1[1]}, {I1[2]})\ndebut_fuite = Vector3({FILT[14][0]:.2f}, {LAVE}, {FILT[14][2]:.2f})\nporte = Vector3({PE[0]}, {PE[1]}, {PE[2]})\nabri = Vector3({FI[0]}, {FI[1]}, {FI[2]})\n')
O.append(f'[node name="couveuse" type="MeshInstance3D" parent="Traqueuse"]\ntransform = Transform3D(1.25, 0, 0, 0, 1.25, 0, 0, 0, 1.25, 0, 0, 0)\ncast_shadow = 0\nextra_cull_margin = 30.0\nmesh = ExtResource("x_couveuse")\nmaterial_override = SubResource("mbete")\n')
BL.groupe('Dalles');DS=[(-271.,-26.6),(-269.5,-20.4),(-267.,-14.2),(-256.7,.45),(-250.8,4.3),(-245.,8.1),(-240.2,23.3),(-242.9,29.3),(-245.6,35.3)]
for i,(x,z) in enumerate(DS):noeud('Dalles',f'D{i+1}',(x,-32.8,z),'dalle_braise','rayon = 2.35\nhaut = 1.5','AnimatableBody3D',lacet=i*.7);dessin(f'Dalles/D{i+1}','dalle')
# dans le canyon, des orgues basses : elles s'enfoncent quand la bête passe
s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(FILT,axis=0),axis=1))];g=np.random.default_rng(93);k=0
for s0 in np.arange(20.,s_[-1]-10,13.5):
    i=int(np.searchsorted(s_,s0));t=FO.unit(FILT[i+1]-FILT[i-1]);q=V(-t[2],0,t[0])*(4.2 if k%2 else -4.2)*g.uniform(.8,1.15);p=FILT[i]+q;k+=1;noeud('Dalles',f'C{k}',(p[0],LAVE+1.55,p[2]),'dalle_braise','rayon = 1.95\nhaut = 2.4\ncasse = true','AnimatableBody3D',lacet=g.uniform(0,6));dessin(f'Dalles/C{k}','orgue_bas')
print('canyon',round(s_[-1]),'m,',k,'appuis')
BL.groupe('Gongs')
for i,(c,n) in enumerate(GO):noeud('Gongs',f'Gong{i+1}',c+UP*1.9,'gong_lac',f'note = {(.62,.55,.70)[i]}','StaticBody3D',lacet=math.atan2(n[0],n[2]));dessin(f'Gongs/Gong{i+1}','gong')
BL.groupe('Portes');noeud('Portes','VersLesHalles',(-173.6,-11.4,8.4),'passage','taille = Vector3(1.6, 5, 5)\nvers = "marteaux"\ncode = "fm3"\nentree = "fleuve"');repere('Arrivee_marteaux',(-178.,-13.5,8.4),PI/2)
noeud('Portes','VersLaDescente',(-197.,-32.,-62.2),'passage','taille = Vector3(1.6, 5, 5)\nvers = "forges"\ncode = "fd1"\nentree = "fleuve"');repere('Arrivee_forges',(-202.,-34.,-63.2),PI/2)
noeud('Portes','PorteDeLaBase',PW,'porte_forge','refus = "La base de la Main Noire est derrière. Cette partie du voyage n\'est pas encore construite : à très bientôt."',lacet=0.);dessin('Portes/PorteDeLaBase','battant')
BL.groupe('Indices')
BL.panneau('Indices',*(BAL+V(-2.6,.1,-1.)),'Un lac, et personne. Trois gongs au bord de l\'eau de feu, chacun avec son banc. On venait s\'asseoir ici.',3.)
BL.panneau('Indices',*(PL1+V(1.,.1,.5)),'Des rochers affleurent jusqu\'à l\'île d\'en face. Ils sont tièdes, et ils montent et descendent, très lentement. Marche. Ne cours pas, ne saute pas.',4.)
BL.panneau('Indices',*(I2+V(-1.2,.1,1.)),'Le banc est usé au milieu. Une phrase est gravée devant, pour les mains froides : « Elle vient toujours au gong. Elle n\'y voit presque rien. Elle attend la suite. »',3.)
BL.panneau('Indices',*(AT+V(2.2,.1,1.6)),'Une fresque. Un marteau, une bête roulée en boule, et des traits d\'or de l\'un à l\'autre. Dessous : « Tant que les marteaux battent, elle dort. » Tu en as fait taire deux.',2.6)
BL.panneau('Indices',*(RS+V(-.5,.1,.5)),'Sur la pierre du seuil : « Ôte tes bottes. Mets les nôtres. »',3.)
O.append('[node name="Salles" type="Node3D" parent="."]\n')
BL.salle('fls1','La loge du guetteur',(-206.5,-196.4),(-11.5,-4.),(20.4,31.5),(-200.,-10.3,25.),0.,-60.,secret=True);BL.salle('fls2','L\'alcôve du canyon',(-348.,-337.4),(-35.,-25.),(-12.,0.),(-341.,-33.3,-6.),-PI/2,-60.,secret=True);BL.salle('fls3','L\'île du bout du lac',(-303.5,-292.5),(-33.6,-24.),(4.4,15.6),(-298.,-31.9,10.),0.,-60.,secret=True)
BL.salle('fl3','L\'atelier des bottes',(-267.,-248.5),(-35.,-22.),(52.,78.),(-256.,-32.5,62.),PI,LAVE+1.,'Une forge éteinte, et des bottes de pierre')
BL.salle('fl5','La porte étroite',(-242.5,-170.),(-38.,-20.),(-100.,-60.),(-232.,-34.3,-78.),0.,LAVE+.8,'Deux chemins : la base, ou le retour')
BL.salle('fl4','Le canyon',(-352.,-267.),(-50.,14.),(44.,90.),(-275.,-33.3,62.5),PI/2,LAVE+1.,'Cours');BL.salle('fl4b','Le canyon',(-352.,-303.5),(-50.,14.),(-100.,44.),(-275.,-33.3,62.5),PI/2,LAVE+1.,'Cours');BL.salle('fl4c','Le canyon',(-303.5,-242.5),(-50.,14.),(-100.,-52.),(-275.,-33.3,62.5),PI/2,LAVE+1.,'Cours')
BL.salle('fl1','Le lac qui écoute',(-303.5,-170.),(-50.,14.),(-60.,90.),(-181.,-13.5,8.4),PI/2,LAVE+1.,'Elle entend tout')
O.append('[node name="Reprises" type="Node3D" parent="."]\n')
for n,p,l,r in(('Entree',(-181.,-13.5,8.4),PI/2,4.),('Balcon',tuple(BAL+UP*.1),PI/2,5.),('Rive',tuple(PL1+V(2.,.1,1.)),PI/2,4.),('Ile1',tuple(I1+V(-1.,.1,0)),PI,5.),('Ile2',tuple(I2+UP*.1),-2.2,4.5),('Ile3',tuple(I3+UP*.1),2.6,5.),('RiveSud',tuple(RS+UP*.1),PI,5.5),('Atelier',tuple(AT+V(1.,.1,-2.)),PI,5.),('Canyon',(-275.,-33.3,62.5),PI/2,3.2),('Alcove',(-341.,-33.3,-6.),-PI/2,3.),('Bout',tuple(FI+UP*.1),-PI/2,7.),('Guetteur',(-200.,-10.3,25.),0.,3.),('IleOuest',tuple(IO+UP*.1),-PI/2,4.)):repere(n,p,l,'Reprises',r)
O.append('[node name="Pirates" type="Node3D" parent="."]\n');O.append('[node name="Objets" type="Node3D" parent="."]\n')
BL.objet('Blindage',*(AE+UP*1.15),24,'Le Blindage : des bottes de pierre et d\'or. La croûte de la braise te porte. Pas longtemps : surveille tes pieds, et remonte avant que ça rougisse.')
BL.objet('CarnetFilin',*(PL1+V(3.,.1,2.6)),7,'Un carnet de la Main Noire : « On tend un filin jusqu\'à l\'île. Ennor est passé le premier, sur les rochers. Il a couru, il était content. »')
BL.objet('CarnetPorte',*(FI+V(-3.4,.1,2.6)),7,'Un carnet de la Main Noire : « Le capitaine dit que tout se tue. Il n\'est pas venu voir. »')
BL.objet('EclatGuetteur',-199.2,-10.35,28.,6,'Éclat de mémoire oumé : un registre de veille. Vingt-trois traits, un par nuit. Sous le dernier : « elle a souri. Je crois. »')
BL.objet('ReserveAlcove',-342.6,-33.35,-6.,0,'Réserve d\'énergie : 20 points de plus, pour toujours. Quelqu\'un l\'avait cachée là en courant.')
BL.objet('MotIle',*(IO+V(.6,.1,-1.2)),4,'Un mot oumé, gravé sous le banc : « chut ».')
mats='[ext_resource type="Shader" path="res://shaders/couveuse.gdshader" id="sbete"]\n@@[sub_resource type="ShaderMaterial" id="mbete"]\nshader = ExtResource("sbete")\nshader_parameter/grain = ExtResource("grain")\nshader_parameter/braise_y = %s\n'%LAVE
ecrire_scene('fleuve','Fleuve','forges',(-181.,-13.5,8.4),PI/2,dict(traqueuse='traqueuse',dalle_braise='dalle_braise',gong_lac='gong_lac',porte_forge='porte_forge'),dict(lac='mlac',coulee='mcoulee'),(LIT[0],LIT[2],18.),mats,dens=.0034)
s=open('scenes/region/fleuve.tscn').read().replace('mines_attente = 9999.0',f'mines_attente = 9999.0\nmarteau = 7.5\ncroutes = PackedFloat32Array({LO[0]}, {HI[0]}, {LO[2]}, {HI[2]}, {LAVE})',1);open('scenes/region/fleuve.tscn','w').write(s)
