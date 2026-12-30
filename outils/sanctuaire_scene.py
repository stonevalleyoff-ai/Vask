# suite de sanctuaire.py : ce qui est construit (blocs habillés par outils/habillage.py), puis la scène
import re,blocs as BL,habillage as ha,mises_en_scene as mi,formes as FO
O=BL.O;B=BL.B;tr=BL.tr;PALE,DORE,SOMBRE,COQUE,ROUILLE,FERME=BL.PALE,BL.DORE,BL.SOMBRE,BL.COQUE,BL.ROUILLE,BL.FERME
def sol_(x,z):
    x=np.asarray(x,float);z=np.asarray(z,float);q=np.hypot(x-XC,z);return np.where((x<-53.5)&(q>15.6),YB,np.where((q>4.9)&(q<7.3),-.8,0.))
BL.sol=sol_;rr=np.random.default_rng(12)
def terre(x,z):return float(sol_(float(x),float(z)))
def noeud(g,n,x,y,z,script,plus,genre='Node3D'):O.append(f'[node name="{n}" type="{genre}" parent="{g}"]\ntransform = {tr(x,y,z)}\nscript = ExtResource("{script}")\n{plus}\n')
DEPART=(18.,.1,0.)
# --- le seuil : la porte par où l'on arrive des Bassins
g=BL.groupe('SA1_Seuil')
for s in(-1,1):B(g,'Jambage',(8.2,9.8),(-.3,4.6),(min(s*2.4,s*3.6),max(s*2.4,s*3.6)),PALE)
B(g,'Linteau',(8.2,9.8),(4.4,5.6),(-3.6,3.6),PALE);B(g,'LisereDore',(9.8,9.94),(0.,.04),(-2.4,2.4),DORE)
noeud(g,'VersLesBassins',22.2,2.,0.,'passage','taille = Vector3(2.4, 4.6, 5.2)\nvers = "bassins"\ncode = "ba1"\nentree = "sanctuaire"')
O.append(f'[node name="Arrivee_bassins" type="Marker3D" parent="."]\ntransform = {tr(*DEPART)}\nmetadata/lacet = 1.5708\n')
# --- la nef : deux rangs de colonnes, l'allée dallée au milieu, les rigoles de chaque côté
g=BL.groupe('SA2_Nef')
for x in np.arange(-22.,7.,6.):
    for s in(-1,1):B(g,'Colonne',(x-.55,x+.55),(-.3,7.9-.0),(s*5.6-.55,s*5.6+.55),PALE)
for k,x in enumerate(np.arange(6.6,-27.,-2.9)):
    if k in(5,9):continue
    B(g,'Dalle',(x-1.3,x+1.3),(-.3,.06),(-2.1,2.1),PALE,rr.uniform(-.03,.03))
    if k%3==0:B(g,'LisereDore',(x-.07,x+.07),(.06,.1),(-1.7,1.7),DORE)
for s in(-1,1):
    for q in(-1,1):B(g,'Bordure',(-27.4,8.4),(-.3,.16),(min(s*ZRIG+q*.26,s*ZRIG+q*.42),max(s*ZRIG+q*.26,s*ZRIG+q*.42)),PALE)
for x,s in((-4.,1),(-16.,1),(-4.,-1)):B(g,'Statue',(x-.8,x+.8),(0,3.3),(s*6.5-.8,s*6.5+.8),PALE)
for x in(-10.,2.):B(g,'Banc',(x-1.3,x+1.3),(0,.46),(2.5,3.2),PALE)
BL.panneau(g,4.,.6,-1.,'Le sanctuaire de l\'Ancre. Les pirates creusent quelque part dans la montagne : on les entend.',6)
BL.panneau(g,-9.,.6,3.,'Un puits de jour. Des gouttes y sont restées en l\'air.',4)
# --- la rotonde : l'estrade en étoile, le terminal, quatre ponts sur la douve, les gardiens de pierre
g=BL.groupe('SA3_Rotonde')
for a in(0.,.7854):B(g,'Estrade',(XC-4.1,XC+4.1),(-.4,.26),(-4.1,4.1),PALE,a)
B(g,'Estrade',(XC-2.5,XC+2.5),(.2,.5),(-2.5,2.5),PALE,.3927);B(g,'LisereDore',(XC-2.5,XC+2.5),(.5,.54),(-.06,.06),DORE,.3927);B(g,'LisereDore',(XC-.06,XC+.06),(.5,.54),(-2.5,2.5),DORE,.3927)
noeud(g,'TerminalAncre',XC,.5,0.,'terminal','texte = "Un terminal oumé. Il ne parle pas : il fait essayer. Reste devant."\nepreuve = "ancre"\nbalise = true\ndelai = 1.6')
O.append(f'[node name="Arrivee_epreuve" type="Marker3D" parent="."]\ntransform = {tr(XC-3.2,.6,0.)}\nmetadata/lacet = 1.5708\n')
for a in(0.,1.5708,3.1416,4.7124):c,s=math.cos(a),math.sin(a);B(g,'Pont',(XC+6.1*c-1.75,XC+6.1*c+1.75),(-.28,.04),(6.1*s-1.3,6.1*s+1.3),PALE,-a)
for a in np.arange(.7854,6.2,.7854):
    if abs(a-3.1416)<.5:continue
    c,s=math.cos(a),math.sin(a);B(g,'Statue',(XC+14.*c-.8,XC+14.*c+.8),(0,3.3),(14.*s-.8,14.*s+.8),PALE,-a)
for k,a in enumerate(np.arange(.26,6.2,.5236)):
    c,s=math.cos(a),math.sin(a);B(g,'Dalle',(XC+10.4*c-1.2,XC+10.4*c+1.2),(-.3,.06),(10.4*s-.9,10.4*s+.9),PALE,-a+1.5708)
BL.panneau(g,XC+8.,.6,2.,'Au-dessus de la porte du fond, des pierres tombent sans jamais s\'arrêter.',5)
# --- la paroi : le balcon avance en corniche, et deux colonnes de pierres tombent devant
g=BL.groupe('SA4_Paroi');XP=-56.
B(g,'Corniche',(-60.6,-58.6),(YB-.9,YB),(-7.,7.),PALE);B(g,'LisereDore',(-58.74,-58.6),(YB,YB+.04),(-7.,7.),DORE)
for i,z in enumerate((-2.8,2.8)):
    B(g,'Socle',(XP-1.7,XP+1.7),(-.3,.12),(z-1.7,z+1.7),SOMBRE)
    for j in(0,1):noeud(g,f'Pierre{2*i+j+1}',XP,0.,z,'chute',f'taille = Vector3(3, 0.9, 3)\nhaut = 17\nbas = 0.5\nvitesse = 3.4\ndecalage = {(j*.5+i*.25)%1}','AnimatableBody3D')
# --- le balcon : le Seuil endormi, la porte du gardien, la réserve
g=BL.groupe('SA5_Balcon')
for s in(-1,1):B(g,'Jambage',(min(-62.75+s*1.3,-62.75+s*1.9),max(-62.75+s*1.3,-62.75+s*1.9)),(YB-.2,YB+4.),(-13.6,-12.6),PALE)
B(g,'Linteau',(-64.65,-60.85),(YB+3.7,YB+4.5),(-13.6,-12.6),PALE);B(g,'PorteDuGardien',(-64.05,-61.45),(YB-.1,YB+3.7),(-13.3,-12.9),FERME)
BL.panneau(g,-62.75,YB+.6,-9.5,'Une porte close. Derrière, quelque chose garde le sanctuaire. Cette salle reste à construire.',5)
BL.panneau(g,-66.,YB+.6,0.,'Un Seuil. Il dort. Il lui manque quelque chose que Soren n\'a pas encore.',5)
for z in(-5.2,5.2):B(g,'Colonne',(-68.6,-67.6),(YB-.3,YB+5.6),(z-.5,z+.5),PALE)
for i,x in enumerate((-66.8,-63.6,-60.4)):
    for j,z in enumerate(np.arange(-9.6,9.7,3.2)):
        if (i,j) in((0,1),(2,5),(1,6)):continue
        B(g,'Dalle',(x-1.5,x+1.5),(YB-.3,YB+.05),(z-1.5,z+1.5),PALE,rr.uniform(-.02,.02))
B(g,'LisereDore',(-68.4,-58.8),(YB+.05,YB+.09),(-.07,.07),DORE)
# --- la chapelle du passeur
g=BL.groupe('SA6_Chapelle');B(g,'Statue',(CHAP[0]-.8,CHAP[0]+.8),(0,3.3),(CHAP[2]-3.4,CHAP[2]-1.8),PALE);B(g,'Banc',(CHAP[0]-3.2,CHAP[0]-2.5),(0,.46),(CHAP[2]-1.2,CHAP[2]+1.4),PALE)
# --- salles, objets
O.append('[node name="Salles" type="Node3D" parent="."]\n')
BL.salle('sa1b','La chapelle du passeur',(CHAP[0]-4.8,CHAP[0]+4.8),(-.5,6.),(CHAP[2]-4.8,-12.4),(CHAP[0],.1,CHAP[2]+1.),0.,-7.,secret=True)
BL.salle('sa3','Le balcon du Seuil',(-75,-53.6),(YB-.6,16.),(-20,18),(-62.,YB+.1,4.),1.57,-7.,'Le Seuil dort')
BL.salle('sa2','La rotonde de l\'Ancre',(-62,-27.5),(-2,24),(-18,18),(XC+9.,.1,0.),1.57,-7.,'Reste devant le terminal')
BL.salle('sa1','La nef',(-76,28),(-8,44),(-38,28),DEPART,1.57,-7.,'Avance vers la lumière')
O.append('[node name="Objets" type="Node3D" parent="."]\n')
BL.objet('ReserveSeuil',-62.75,YB+.1,14.2,0,'Réserve d\'énergie : 20 points de plus, pour toujours.')
BL.objet('EclatChapelle',CHAP[0]+1.6,.1,CHAP[2]-.6,6,'Éclat de mémoire oumé.')
O.append('[node name="Pirates" type="Node3D" parent="."]\n')
# --- habillage
def extra(ch):
    r=np.random.default_rng(4);m=ha.MAILLES.setdefault('grand_sanctuaire',FO.M());import details as De
    R_=lambda x,y_,z,a=0.:(np.array([x,y_,z],float),np.array([math.cos(a),0,-math.sin(a)]),np.array([0,1.,0]),np.array([math.sin(a),0,math.cos(a)]))
    mc=ha.MAILLES.setdefault('grand_cercles',FO.M())
    def cercle(Rr,q,k=22):
        FO.anneau(mc,Rr,0,0,q*.86,q,.10,'#cfc5b2',FO.PIERRE,k);FO.anneau(mc,Rr,0,0,q*.80,q*.84,.12,'#e0a83c',FO.LUEUR,k);FO.anneau(mc,Rr,0,0,q*.30,q*.42,.10,'#cfc5b2',FO.PIERRE,14);FO.disque(mc,Rr,0,0,q*.12,'#e0a83c',FO.LUEUR,10,.1)
    # les lampes oumées : un anneau de pierre et un disque d'or qui luit, là où la roche est peinte de lumière
    for x,y_,z,f,q in LAMPES[1:]:
        if abs(x-XC)<1 and abs(z)<1:continue
        d=np.array([XC-x,0,-z]) if x<-27.5 and y_<8 else np.array([0,0,-np.sign(z) if z else 1.]) if x>-27.5 else np.array([1.,0,0]);d=FO.unit(d);u=np.cross([0,1.,0],d)
        o=np.array([x,y_,z])-d*(.0 if x<-27.5 and y_<8 else .2);Rr=(o,u,np.array([0,1.,0]),d);FO.anneau(mc,Rr,0,0,.30,.42,.08,'#cfc5b2',FO.PIERRE,12);FO.disque(mc,Rr,0,0,.30,'#e0a83c',FO.LUEUR,12,.04)
    # dans le sol de la rotonde, de grands cercles d'or autour de la douve ; sur la coupole, un anneau autour du puits de jour
    Rr=mi.SOL(XC,.03,0.);FO.anneau(mc,Rr,0,0,8.,8.25,.04,'#e0a83c',FO.LUEUR,40);FO.anneau(mc,Rr,0,0,12.4,12.6,.04,'#e0a83c',FO.LUEUR,48);FO.anneau(mc,Rr,0,0,12.6,13.,.03,'#cfc5b2',FO.PIERRE,48)
    # le Seuil : un grand anneau de pierre debout dans sa niche, éteint
    n=np.array([1.,0,0]);u=np.array([0,0,-1.]);Rs=(np.array([-70.2,YB+3.3,0.]),u,np.cross(n,u),n)
    FO.anneau(m,Rs,0,0,2.3,2.95,.5,'#cfc5b2',FO.PIERRE,28);FO.anneau(m,Rs,0,0,2.05,2.3,.56,'#8a8f9c',FO.PIERRE,28);FO.disque(m,Rs,0,0,2.05,'#1b2230',FO.MAT,28,.05)
    for a_ in np.arange(0,6.2,.5236):FO.bloc(m,FO.pt(Rs,math.cos(a_)*2.62,math.sin(a_)*2.62,.52),(Rs[1],Rs[2],Rs[3]),(.16,.16,.05),'#8a8f9c',FO.PIERRE,.02)
    # des jarres : dans la nef, autour de la rotonde, sur le balcon, dans la chapelle
    for a_,x,z in((0.,5.,-6.),(2.,-13.,6.2),(4.,-25.,-6.),(1.,XC+11.,-10.),(3.,XC-2.,14.),(5.,XC+9.,11.)):De.amphores(m,R_(x,terre(x,z),z,a_),None,r,{})
    for a_,x,z in((0.,-66.5,-9.),(2.,-66.8,8.6),(4.,-61.,15.6)):De.amphores(m,R_(x,YB,z,a_),None,r,{})
    De.amphores(m,R_(CHAP[0]-2.6,0.,CHAP[2]-2.4,1.),None,r,{});De.amphores(m,R_(CHAP[0]+2.8,0.,CHAP[2]+1.6,4.),None,r,{})
    # de grands cercles gravés sur les murs de la nef, entre les colonnes
    for x,s in((-19.,1),(-7.,-1),(-13.,-1),(5.,1)):
        nn=np.array([0,0,-float(s)]);uu=np.array([1.,0,0]);cercle((np.array([x,5.2,s*6.35]),uu,np.cross(nn,uu),nn),1.1)
    # l'ombre de la montagne : une peau simplifiée, rentrée dans la roche. Elle garde les deux puits de jour ouverts
    v,f,_,_=marching_cubes(D,2.2,spacing=(PAS,)*3);v=v+LO;u_,inv=np.unique(f,return_inverse=True);v=v[u_];f=inv.reshape(-1,3)
    v,f=fs.simplify(v.astype('f4'),f.astype('i4'),target_reduction=max(0.,1-5000/len(f)));v=v.astype(float);ha.MAILLES['ombre_canyon']=mo=FO.M();mo.add(v,normale(v),'#000000',FO.MAT,f)
STY={'SA2':dict(genre='oume',propre=1,dens=.5),'SA4':dict(genre='oume',propre=1,dens=0.),'':dict(genre='oume',propre=1,dens=.7)}
ha.habiller('sanctuaire',terre,STY,extra)
# ------------------------------------------------------------------ la scène
S_PLUS=[f'[node name="Eau" type="MeshInstance3D" parent="."]\ntransform = {tr(XC,EAU,0)}\nscript = ExtResource("eau")\ntaille = Vector2(15.2, 15.2)\nfond = Vector3(0.03, 0.36, 0.44)\nreflet = Vector3(0.30, 0.78, 0.76)\ndessin = true\n']
for i,(P_,q,h0) in enumerate((((XC,0.,0.),3.2,0.),((-9.,0.,1.),2.2,0.))):
    L=(46-P_[1])/SOLEIL[1];p=np.array(P_)+SOLEIL*L/2
    S_PLUS.append(f'[node name="Rai{i+1}" type="MeshInstance3D" parent="."]\ntransform = {tr3(base(SOLEIL),p)}\nscript = ExtResource("rai")\nrayon = {q}\nhauteur = {L:.1f}\nforce = 0.11\nteinte = Color(1, 0.9, 0.66, 1)\n')
# de vraies lampes, pour ce qui est construit et pour le bras de Soren (la roche, elle, est peinte)
for i,(x,y_,z,f,q) in enumerate(LAMPES):
    S_PLUS.append(f'[node name="Lampe{i+1}" type="OmniLight3D" parent="."]\ntransform = {tr(x,y_,z)}\nlight_color = Color(1, 0.8, 0.5, 1)\nlight_energy = {1.1*f:.2f}\nomni_range = {q*1.5:.1f}\nomni_attenuation = 1.4\n')
EXT_PLUS='[ext_resource type="Script" path="res://scripts/terminal.gd" id="terminal"]\n[ext_resource type="Script" path="res://scripts/bloc_chute.gd" id="chute"]\n'
# sous la montagne : presque pas de vent, et les mines des pirates sont plus proches
RACINE='\nvent = -34.0\nmines_plus = 9.0\nmines_attente = 55.0'
NOM='Sanctuaire'
exec(open('outils/canyon_scene.py').read())
# --- les parcours que le robot doit savoir faire (outils d'essai)
json.dump({'nef':[list(DEPART),[[10.,0,0.],[-8.,0,0.],[-26.,0,0.],[XC+11.,0,0.],[XC+6.1,0,0.,'s'],[XC+3.4,.3,1.6,'s'],[XC+9.,0,4.],[XC+2.,0,12.],[XC-9.,0,9.],[XC-11.5,0,0.]]],
 'chapelle':[[-8.,.1,-2.],[[CHAP[0],0,-5.2],[CHAP[0],0,-11.5,'s'],[CHAP[0],0,CHAP[2],'s'],[CHAP[0]+1.6,0,CHAP[2]-.6,'s']]],
 'douve':[[XC+6.1,-.7,4.],[[XC+6.1,-.8,-4.5],[XC+9.5,0,-6.,'s']]],
 'sortie':[[-20.,.1,0.],[[0.,0,0.],[12.,0,0.],[19.,0,0.]]]},open('/tmp/sanctuaire_routes.json','w'))
print('reperes sanctuaire : rotonde',XC,'balcon',YB)
