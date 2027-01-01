# suite de forges.py : les nappes de feu, la bête, la lumière du puits, et la scène de la Descente.
import forges_bete,blocs as BL                            # BL n'est plus la couleur, à partir d'ici
PR,tn=couleur_roche();Lv=np.array([(-70,LAVE,-75),(70,LAVE,-75),(70,LAVE,70),(-70,LAVE,70)],float);dans(Lv,np.array([(0,1,2),(0,2,3)]),EL)
FEU['four']=joindre([disque_(c-FO.unit(n)*.35,n,r+.5) for c,n,r in FOURS])
co=FO.unit(COTE);c0=CH+V(-3.,-3.4,-5.);L=[c0-co*3,c0,c0+co*3.5+UP*-.1,c0+co*6.+UP*-.8]+[c0+co*(6.+1.9*math.sqrt(t))-UP*(.8+t*26.5) for t in np.linspace(.06,1.1,12)];w=[2.9,2.8,2.5,2.1]+[2.0+.5*math.sin(t*3)*t+.9*t for t in np.linspace(.06,1.1,12)]
l2=CAN[-1];FEU['coulee']=joindre([ruban(L,w,4),ruban([p+UP*.02 for p in CAN],[1.25]*len(CAN),2),ruban([l2+V(0,.02,0),l2+V(-.2,-.3,-1.),l2+V(-.35,-1.8,-2.),l2+V(-.5,-6,-2.6),l2+V(-.6,-17.5,-3.)],[1.25,1.2,1.05,.95,1.1],2)])
dans(FEU['four'][0],FEU['four'][3],V(5.2,2.1,.50));dans(FEU['coulee'][0],FEU['coulee'][3],V(4.6,1.55,.32));FEU['lac']=nappe(-66,66,-72,66,LAVE)
# la masse de la bête fait de l'ombre, et la roue aussi : on les y met sans les éclairer
B_=forges_bete.faire(FO,prisme,MAT);LACB=math.atan2(.36,.93);ECH=1.25;Rb=np.array([[math.cos(LACB),0,math.sin(LACB)],[0,1,0],[-math.sin(LACB),0,math.cos(LACB)]]);BP=bete+V(0,-1.1,0);dans(B_[0]@Rb.T*ECH+BP,B_[5]);rw=endroit(ROUE.fini());dans(rw[0]+RO,rw[5])
def jour(P,N):
    """ce qui tombe du puits : un jour froid, tout droit"""
    o=np.zeros((len(P),3),'f4');d=np.hypot(P[:,0]-FOR[0],P[:,2]-FOR[2]);k=np.nonzero((d<8.5)&(N[:,1]>-.2))[0];up=np.repeat(V(0,1,0)[None],len(k),0).astype('f4');t=sc.run((P[k]+N[k]*.08+up*.05).astype('f4'),up,query='INTERSECT',output=1);lib=(t['primID']<0)|(P[k,1]+t['tfar']>20)
    o[k]+=(V(1.05,1.55,2.15)*((1-lis(3.6,8.2,d[k]))*lib*np.clip(N[k,1]*.85+.15,0,1))[:,None]);return o
cuire(jour);libre('roue',rw);P,N,C,U,W,F=B_;maille('couveuse',P,N,C,U,np.c_[forges_bete.POIDS,W],F);libre('battant',endroit(BATTANT.fini()));libre('creuset',endroit(CREU.fini()));libre('cloche',endroit(CLOC.fini()));libre('herse',endroit(HER.fini()));ranger('forges')
# ------------------------------------------------------------------ la scène
SC_.append(f'[node name="Roue" type="Node3D" parent="Decor"]\ntransform = {tr(*RO)}\nscript = ExtResource("roue")\n');mi('roue','mmobile','Decor/Roue')
SC_.append(f'[node name="Couveuse" type="Node3D" parent="Decor"]\ntransform = Transform3D({", ".join("%.5f"%v for v in (Rb*ECH).ravel())}, {BP[0]:.3f}, {BP[1]:.3f}, {BP[2]:.3f})\nscript = ExtResource("couveuse")\n');mi('couveuse','mbete','Decor/Couveuse')
SC_.append(f'[node name="Flammeches" type="MultiMeshInstance3D" parent="Decor"]\ntransform = {tr(0,LAVE,-4)}\nscript = ExtResource("flammeches")\nmaterial_override = SubResource("mflam")\n')
SC_.append(f'[node name="RaiDuPuits" type="MeshInstance3D" parent="Decor"]\ntransform = {tr(FOR[0],8.,FOR[2])}\ncast_shadow = 0\nmesh = SubResource("cone")\nmaterial_override = SubResource("mrai")\n')
def dessin(par,mesh):O.append(f'[node name="Dessin" type="MeshInstance3D" parent="{par}"]\ncast_shadow = 0\nmesh = ExtResource("x_{mesh}")\nmaterial_override = SubResource("mmobile")\n')
BL.groupe('Portes');noeud('Portes','PorteRonde',PW,'porte_forge','cles = PackedStringArray("cloche_1", "cloche_2", "cloche_3")\nfait = "fd_porte"\nrefus = "Trois lampes éteintes. Sous chacune, une cloche gravée."',lacet=PI/2);dessin('Portes/PorteRonde','battant')
noeud('Portes','VersLesHalles',(-51.5,-19.2,8.4),'passage','taille = Vector3(1.6, 5, 5)\nvers = "marteaux"\ncode = "fm1"\nentree = "forges"');noeud('Portes','VersLaCite',(0,HE+2.,49.5),'passage','taille = Vector3(5, 5, 1.6)\nvers = "grande_porte"\ncode = "gp3"\nentree = "forges"')
repere('Arrivee_grande_porte',(0,HE+.1,45.8),0.);repere('Arrivee_marteaux',(-46.9,-21.3,8.4),-PI/2)
noeud('Portes','VersLeFleuve',(-41.,-19.2,23.5),'passage','taille = Vector3(4.4, 5, 1.6)\nvers = "fleuve"\ncode = "fl5"\nentree = "forges"');repere('Arrivee_fleuve',(-40.9,-21.3,20.4),0.)
noeud('Portes','GrilleDuRetour',(-40.6,-21.4,15.2),'herse_forge','cle = "fl_retour"\nrefus = "Une grille, et de l\'air chaud derrière. Elle s\'ouvre de l\'autre côté."\nlevee = 4.3',lacet=PI/2);dessin('Portes/GrilleDuRetour','herse')
BL.groupe('Cloches')
for i,(c,h) in enumerate(zip(CLO,(1.,.84,1.19))):noeud('Cloches',f'Cloche{i+1}',c,'cloche_forge',f'cle = "cloche_{i+1}"\nnote = {h}','StaticBody3D',lacet=(.9,0.,.6)[i]);dessin(f'Cloches/Cloche{i+1}','cloche')
noeud('.','Creuset',RC0,'creuset_mobile',f'vers = Vector3({", ".join("%.3f"%v for v in RC1-RC0)})','AnimatableBody3D');dessin('Creuset','creuset')
noeud('.','RideauDeBraise',(-46.,-17.3,-21.),'coulee_vive','taille = Vector3(4.6, 6.4, 1.3)','AnimatableBody3D')
BL.groupe('Braisins');noeud('Braisins','B1',(36.2,-14.95,-19.),'braisin','','CharacterBody3D',lacet=2.4);noeud('Braisins','B2',(12.6,-23.05,-26.2),'braisin','','CharacterBody3D',lacet=.4)
BL.groupe('Indices');BL.panneau('Indices',*(SC+V(-3.,.1,4.)),'Un sceau oumé, en or, avec une phrase tout autour : « Plus bas, on ne creuse pas. » Le foret est passé au travers. Les pierres sont soulevées vers le haut.',5.)
BL.panneau('Indices',*(ENC+V(2.,.1,-3.)),'Ils sont partis en courant. Il y a un casque, une seule chaussure, et une tasse encore pleine.',4.)
BL.panneau('Indices',*(NID+V(2.5,.1,2.)),'Le puits remonte tout droit, jusqu\'au camp des Dunes. Le treuil est resté en haut. Quelqu\'un l\'a remonté derrière lui, et n\'a attendu personne.',3.2)
BL.panneau('Indices',*(CF+V(3.,.1,.6)),'Une table mise pour un. L\'assiette est propre, la chaise est tirée. Le chauffeur avait éteint sa lampe avant de descendre, mais pas ses fours.',2.6)
O.append('[node name="Salles" type="Node3D" parent="."]\n')
BL.salle('fds1','La chambre du chauffeur',(2.6,16.6),(-25.5,-16.),(-65.5,-53.6),(9.6,-23.7,-55.),0.,-31.,secret=True);BL.salle('fds2','Derrière la coulée',(-48.5,-35.),(-21.5,-10.),(-54.5,-41.),(-41.,-18.9,-44.5),0.,-31.,secret=True);BL.salle('fds3','Le bivouac sous le balcon',(-15.5,-6.2),(-9.,-1.2),(21.,31.),(-10.5,-7.9,26.),0.,-31.,secret=True)
BL.salle('fd1','La Descente',(-62,62),(LAVE-10,34),(-68,60),(0,HE+.2,44.),0.,LAVE+1.4,'Trois cloches, une porte ronde')
O.append('[node name="Reprises" type="Node3D" parent="."]\n')
for n,p,l,r in(('Entree',(0,HE+.1,43.),0.,3.),('Balcon',(0,.2,32),0.,5.),('Corniche',(33,-7.9,18),0.,5.),('Encorbellement',(34,-14.8,-13),1.5,7.),('Ile',(7.5,-17.8,-7.),1.,6.),('Ouest',tuple(OUE+UP*.2),1.5,6.),('Trottoir',(17.9,-21.9,-13.),0.,3.),('Conduite',(11.2,-23.3,-30.),0.,3.5),('Chambre',(9.6,-23.7,-55.),0.,5.),('Quai',(33.4,4.1,-2.4),1.2,3.),('Nid',tuple(NID+V(3.4,.1,.6)),1.2,3.),('Cachee',(-42.,-20.8,-5.5),0.,3.),('Coulee',(-41.,-18.8,-44.),0.,4.),('Bivouac',tuple(CAMP+UP*.1),-2.,4.)):repere(n,p,l,'Reprises',r)
O.append('[node name="Pirates" type="Node3D" parent="."]\n');O.append('[node name="Objets" type="Node3D" parent="."]\n')
BL.objet('CarnetForges',*(ILE+V(6.2,.1,5.8)),7,'Le carnet du chef de forage : « Jour 41. On a dépassé le sceau. Le chef dit que c\'est une décoration. Jour 42. Le trou respire. Jour 43. Ce n\'est pas le trou. »')
BL.objet('CarnetBivouac',*(CAMP+V(-1.2,.1,1.)),7,'Un carnet taché de café : « Première nuit en bas. Il fait bon, on a enlevé les manteaux. Le vieux dit que c\'est ça qui l\'inquiète. »')
BL.objet('ReserveCoulee',-41.5,-18.95,-49.5,0,'Réserve d\'énergie : 20 points de plus, pour toujours. Derrière la coulée, les Oumé avaient installé un banc. Pour regarder.')
BL.objet('EclatBalcon',*(CAMP+V(2.4,.1,-2.2)),6,'Éclat de mémoire oumé : un plan des Forges. Le bas de la feuille est laissé blanc, avec un mot : « non ».')
BL.objet('MotChauffeur',*(CF+V(-2.4,.1,-2.6)),4,'Un mot oumé, brodé sur l\'oreiller : « doucement ».')
BL.objet('EclatLac',28.4,LAVE+2.2,-34.,6,'Éclat de mémoire oumé : une partition. Sur une ligne, les marteaux. Sur l\'autre, des respirations.')
mats='[ext_resource type="Shader" path="res://shaders/couveuse.gdshader" id="sbete"]\n@@[sub_resource type="ShaderMaterial" id="mbete"]\nshader = ExtResource("sbete")\nshader_parameter/grain = ExtResource("grain")\nshader_parameter/braise_y = %s\n\n[sub_resource type="ShaderMaterial" id="mrai"]\nshader = ExtResource("srai")\nshader_parameter/grain = ExtResource("grain")\nshader_parameter/teinte = Vector3(0.45, 0.66, 0.95)\nshader_parameter/force = 0.34\nshader_parameter/hauteur = 52.0\n\n[sub_resource type="CylinderMesh" id="cone"]\ntop_radius = 3.6\nbottom_radius = 6.2\nheight = 52.0\nradial_segments = 32\nrings = 1\ncap_top = false\ncap_bottom = false\n'%LAVE
ecrire_scene('forges','Forges','forges',(0,HE+.1,43.),0.,dict(roue='roue_braise',couveuse='couveuse',porte_forge='porte_forge',cloche_forge='cloche_forge',creuset_mobile='creuset_mobile',coulee_vive='coulee_vive',braisin='braisin',herse_forge='herse_forge'),dict(lac='mlac',coulee='mcoulee',four='mfour'),(bete[0],bete[2],21.),mats)

s=open('scenes/region/forges.tscn').read().replace('mines_attente = 9999.0',f'mines_attente = 9999.0\ncroutes = PackedFloat32Array(-66, 66, -72, 66, {LAVE})',1);open('scenes/region/forges.tscn','w').write(s)
