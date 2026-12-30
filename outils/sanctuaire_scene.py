# suite de sanctuaire.py : ce qui est construit (blocs habillés par outils/habillage.py), puis la scène
import re,blocs as BL,habillage as ha,mises_en_scene as mi,formes as FO
O=BL.O;B=BL.B;tr=BL.tr;PALE,DORE,SOMBRE,COQUE,ROUILLE,FERME=BL.PALE,BL.DORE,BL.SOMBRE,BL.COQUE,BL.ROUILLE,BL.FERME
def sol_(x,z):
    x=np.asarray(x,float);z=np.asarray(z,float);q=np.hypot(x-XC,z);return np.where((x<-53.5)&(q>15.6)&(q<18.8),YB,np.where((q>4.9)&(q<7.3),-.8,0.))
BL.sol=sol_;rr=np.random.default_rng(12)
def terre(x,z):return float(sol_(float(x),float(z)))
def noeud(g,n,x,y,z,script,plus,genre='Node3D'):O.append(f'[node name="{n}" type="{genre}" parent="{g}"]\ntransform = {tr(x,y,z)}\nscript = ExtResource("{script}")\n{plus}\n')
def marches(g,p0,p1,larg):
    """des marches d'un demi-mètre posées sur une rampe droite, le long de x"""
    n=int(round(abs(p1[1]-p0[1])/.5));dx=(p1[0]-p0[0])/n
    for i in range(n):
        xa,xb=p0[0]+dx*i,p0[0]+dx*(i+1);y=p0[1]+(p1[1]-p0[1])*(i+1)/n if p1[1]>p0[1] else p0[1]+(p1[1]-p0[1])*i/n
        B(g,'Marche',(min(xa,xb),max(xa,xb)),(y-1.2,y),(p0[2]-larg/2,p0[2]+larg/2),PALE)
DEPART=(18.,.1,0.)
# --- le seuil : la porte par où l'on arrive des Bassins
g=BL.groupe('SA1_Seuil')
for s in(-1,1):B(g,'Jambage',(8.2,9.8),(-.3,4.6),(min(s*2.4,s*3.6),max(s*2.4,s*3.6)),PALE)
B(g,'Linteau',(8.2,9.8),(4.4,5.6),(-3.6,3.6),PALE);B(g,'LisereDore',(9.8,9.94),(0.,.04),(-2.4,2.4),DORE)
noeud(g,'VersLesBassins',22.2,2.,0.,'passage','taille = Vector3(2.4, 4.6, 5.2)\nvers = "bassins"\ncode = "ba1"\nentree = "sanctuaire"')
O.append(f'[node name="Arrivee_bassins" type="Marker3D" parent="."]\ntransform = {tr(*DEPART)}\nmetadata/lacet = 1.5708\n')
# --- la nef : deux rangs de colonnes à chapiteau large (on saute de l'un à l'autre), l'allée dallée, les rigoles, le pont cassé entre les tribunes
g=BL.groupe('SA2_Nef');ZK=5.6
for x in COLONNES:
    for s in(-1,1):B(g,'Colonne',(x-.55,x+.55),(-.3,YT-.5),(s*ZK-.55,s*ZK+.55),PALE);B(g,'Chapiteau',(x-1.1,x+1.1),(YT-.5,YT),(min(s*4.5,s*7.1),max(s*4.5,s*7.1)),PALE)     # le chapiteau touche le mur : on y passe de plain-pied depuis la fenêtre
for k,x in enumerate(np.arange(6.6,-30.,-2.9)):
    if k in(5,9):continue
    B(g,'Dalle',(x-1.3,x+1.3),(-.3,.06),(-2.1,2.1),PALE,rr.uniform(-.03,.03))
    if k%3==0:B(g,'LisereDore',(x-.07,x+.07),(.06,.1),(-1.7,1.7),DORE)
for s in(-1,1):
    for q in(-1,1):B(g,'Bordure',(-25.3,8.4),(-.3,.16),(min(s*ZCO+q*.26,s*ZCO+q*.42),max(s*ZCO+q*.26,s*ZCO+q*.42)),PALE)
    B(g,'Tablier',(-15.1,-12.9),(YT-.36,YT),(min(s*1.9,s*(ZK-1.1)),max(s*1.9,s*(ZK-1.1))),PALE)       # le pont : il repose sur deux chapiteaux, et son milieu est tombé
for x,s in((-1.5,1),(-16.5,-1),(3.5,-1)):B(g,'Statue',(x-.8,x+.8),(0,3.3),(s*6.4-.7,s*6.4+.7),PALE)
for x in(-11.5,1.):B(g,'Banc',(x-1.3,x+1.3),(0,.46),(2.5,3.2),PALE)
B(g,'Debris',(-14.9,-13.3),(0,.4),(-.9,.5),PALE,.5);B(g,'Debris',(-13.2,-12.2),(0,.7),(.6,1.5),PALE,1.1)
BL.panneau(g,4.,.6,-1.,'Le sanctuaire de l\'Ancre. Les pirates creusent quelque part dans la montagne : on les entend.',6)
BL.panneau(g,-9.,.6,3.,'Un puits de jour. Des gouttes y sont restées en l\'air.',4)
BL.panneau(g,-20.,.6,0.,'Là-haut, derrière les colonnes, des fenêtres : il y a un étage. Et sous les rigoles, l\'eau descendait quelque part.',6)
# --- la rotonde : l'estrade en étoile, le terminal, quatre ponts sur la douve, les gardiens de pierre entre les arches
g=BL.groupe('SA3_Rotonde')
for a in(0.,.7854):B(g,'Estrade',(XC-4.1,XC+4.1),(-.4,.26),(-4.1,4.1),PALE,a)
B(g,'Estrade',(XC-2.5,XC+2.5),(.2,.5),(-2.5,2.5),PALE,.3927);B(g,'LisereDore',(XC-2.5,XC+2.5),(.5,.54),(-.06,.06),DORE,.3927);B(g,'LisereDore',(XC-.06,XC+.06),(.5,.54),(-2.5,2.5),DORE,.3927)
noeud(g,'TerminalAncre',XC,.5,0.,'terminal','texte = "Un terminal oumé. Il ne parle pas : il fait essayer. Reste devant."\nepreuve = "ancre"\nbalise = true\ndelai = 1.6')
O.append(f'[node name="Arrivee_epreuve" type="Marker3D" parent="."]\ntransform = {tr(XC-3.2,.6,0.)}\nmetadata/lacet = 1.5708\n')
for a in(0.,1.5708,3.1416,4.7124):c,s=math.cos(a),math.sin(a);B(g,'Pont',(XC+6.1*c-1.75,XC+6.1*c+1.75),(-.28,.04),(6.1*s-1.3,6.1*s+1.3),PALE,-a)
for a in(30.,90.,150.,210.,270.,330.):p=autour(a,14.1,0.);B(g,'Statue',(p[0]-.8,p[0]+.8),(0,3.3),(p[2]-.8,p[2]+.8),PALE,math.radians(a))
for k,a in enumerate(np.arange(15.,360.,30.)):
    if a in(15.,345.):continue                                           # là, les deux rampes des conduits sortent du sol
    p=autour(a,10.6,0.);B(g,'Dalle',(p[0]-1.2,p[0]+1.2),(-.3,.06),(p[2]-.9,p[2]+.9),PALE,math.radians(a)+1.5708)
for (p0,p1) in RAMPES:marches(g,(p1[0]+.3,p1[1],p0[2]),(p0[0]+.3,p0[1],p0[2]),2.)
BL.panneau(g,XC+8.,.6,8.,'Au-dessus de la porte du fond, des pierres tombent sans jamais s\'arrêter.',5)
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
# --- la chapelle du passeur, et l'escalier qui monte de là à la tribune du nord
g=BL.groupe('SA6_Chapelle');B(g,'Statue',(CHAP[0]-.8,CHAP[0]+.8),(0,3.3),(CHAP[2]-3.4,CHAP[2]-1.8),PALE);B(g,'Banc',(CHAP[0]-3.2,CHAP[0]-2.5),(0,.46),(CHAP[2]-1.2,CHAP[2]+1.4),PALE)
marches(g,(CHAP[0]+3.6,0.,CHAP[2]),(3.5,YT,CHAP[2]),2.2)
# --- les tribunes : des bancs, des jarres, et au bout de celle du nord, la marche haute du nid du veilleur
g=BL.groupe('SA7_Tribunes')
for s in(-1,1):
    for x in(-21.5,-6.5,3.5):B(g,'Banc',(x-1.2,x+1.2),(YT,YT+.46),(min(s*(ZT1-.75),s*(ZT1-.1)),max(s*(ZT1-.75),s*(ZT1-.1))),PALE)
B(g,'Statue',(11.,12.4),(NID[1],NID[1]+2.3),(1.3,2.7),PALE)
BL.panneau(g,11.7,NID[1]+.6,-3.,'Le nid du veilleur. D\'ici, on voyait entrer tout le monde.',4)
# le long des galeries : des pilastres clairs contre le mur, et des dalles bleu nuit au sol, à filet d'or
def cadre(g,a,y0,y1,ouv,r=15.62):
    """un encadrement de pierre claire autour d'un passage qui donne sur la rotonde, dans la direction a"""
    c,s=math.cos(math.radians(a)),-math.sin(math.radians(a));o=np.array([XC+r*c,0.,r*s]);t=np.array([-s,0.,c])
    for q in(-1,1):p=o+t*q*(ouv/2+.28);B(g,'Jambage',(p[0]-.45,p[0]+.45),(y0-.2,y1),(p[2]-.28,p[2]+.28),PALE,math.radians(a))
    B(g,'Linteau',(o[0]-.45,o[0]+.45),(y1,y1+.55),(o[2]-ouv/2-.56,o[2]+ouv/2+.56),PALE,math.radians(a))
g=BL.groupe('SA10_Deambulatoire')
for a in ARCHES:cadre(g,a,0.,3.,2.8)
for a in np.arange(24.,337.,12.):
    if any(abs(a-l)<8.5 for l in LOGES):continue
    p=autour(a,RD1-.12,0.);B(g,'Pilastre',(p[0]-.3,p[0]+.3),(-.2,3.35),(p[2]-.34,p[2]+.34),PALE,math.radians(a))
for k,a in enumerate(np.arange(22.,340.,9.)):
    if k%7==4:continue
    p=autour(a,(RD0+RD1)/2,0.);B(g,'Dalle',(p[0]-1.,p[0]+1.),(-.3,.05),(p[2]-1.3,p[2]+1.3),SOMBRE,math.radians(a))
    if k%3==0:B(g,'LisereDore',(p[0]-.05,p[0]+.05),(.05,.09),(p[2]-1.,p[2]+1.),DORE,math.radians(a))
for a in(16.,344.):                                                       # les deux entrées du déambulatoire, au fond de la nef
    for q in(RD0-.1,RD1+.1):p=autour(a,q,0.);B(g,'Jambage',(p[0]-.3,p[0]+.3),(-.2,3.3),(p[2]-.3,p[2]+.3),PALE,math.radians(a))
g=BL.groupe('SA11_Galeries')
for a in FENETRES:cadre(g,a,YT,8.2,2.4,15.7)
for a in list(np.arange(33.,99.,11.))+list(np.arange(262.,329.,11.)):
    p=autour(a,RD1-.12,YT);B(g,'Pilastre',(p[0]-.3,p[0]+.3),(YT-.2,8.65),(p[2]-.34,p[2]+.34),PALE,math.radians(a))
    p=autour(a+4.,(RD0+RD1)/2,YT);B(g,'Dalle',(p[0]-1.,p[0]+1.),(YT-.3,YT+.05),(p[2]-1.2,p[2]+1.2),SOMBRE,math.radians(a+4.))
for s in(-1,1):
    for k,x in enumerate(np.arange(-26.,7.,3.3)):
        if s==1 and FOSSE[0]-1.5<x<FOSSE[1]+1.5:continue
        if k%2==0:B(g,'Pilastre',(x+1.3,x+1.9),(YT-.2,8.85),(min(s*(ZT1-.5),s*(ZT1+.1)),max(s*(ZT1-.5),s*(ZT1+.1))),PALE)
        if k%5!=3:B(g,'Dalle',(x-1.3,x+1.3),(YT-.3,YT+.05),(min(s*10.,s*12.),max(s*10.,s*12.)),SOMBRE)
        if k%3==1:B(g,'LisereDore',(x-1.,x+1.),(YT+.05,YT+.09),(s*11.-.05,s*11.+.05),DORE)
for x,z0,z1 in((CHAP[0]-1.55,-7.1,-6.6),(CHAP[0]+1.55,-7.1,-6.6),(CEL[0]-1.55,6.6,7.1),(CEL[0]+1.55,6.6,7.1)):B(g,'Jambage',(x-.28,x+.28),(-.2,3.2),(z0,z1),PALE)
for x,z0,z1 in((CHAP[0],-7.1,-6.6),(CEL[0],6.6,7.1)):B(g,'Linteau',(x-1.85,x+1.85),(3.2,3.75),(z0,z1),PALE)
# --- les conduits, la citerne, la crypte, le cellier, les loges
g=BL.groupe('SA8_Conduits')
B(g,'Margelle',(13.,14.),(CIT[1],CIT[1]+.5),(2.,7.),PALE);B(g,'Statue',(XC-.8,XC+.8),(CRY[1],CRY[1]+2.4),(-3.6,-2.2),PALE)
BL.panneau(g,-12.,YC_+.6,-ZCO,'Les conduits. L\'eau des rigoles tombait ici, puis remontait à la douve. Elle n\'a pas fini son chemin.',5)
BL.panneau(g,CHEM[0],CIT[1]+.6,8.,'Une cheminée, étroite et haute. Deux murs face à face : de quoi rebondir.',4)
g=BL.groupe('SA9_Cellier')
for x,z in((-10.6,11.2),(-2.4,11.4),(-2.6,16.6)):B(g,'Etagere',(x-.5,x+.5),(0,1.5),(z-.9,z+.9),SOMBRE)
B(g,'Margelle',(-11.9,-9.1),(0,.35),(14.9,15.25),PALE);B(g,'Margelle',(-9.3,-8.95),(0,.35),(15.2,17.9),PALE)
BL.panneau(g,-8.4,.6,14.,'Un puits. On entend que c\'est creux, en dessous.',3)
# --- salles, objets
O.append('[node name="Salles" type="Node3D" parent="."]\n')
BL.salle('sa5b','La crypte de l\'Ancre',(XC-4.8,XC+4.8),(CRY[1]-.4,-2.),(-4.8,4.8),(XC+2.,CRY[1]+.1,0.),1.57,-13.,secret=True)
BL.salle('sa1b','La chapelle du passeur',(CHAP[0]-4.8,CHAP[0]+4.2),(-.5,4.2),(CHAP[2]-4.8,-13.6),(CHAP[0],.1,CHAP[2]+1.),0.,-13.,secret=True)
BL.salle('sa7b','Le nid du veilleur',(9.6,13.8),(NID[1]-.3,10.6),(-6.2,3.4),(NID[0],NID[1]+.1,-2.),3.14,-13.,secret=True)
BL.salle('sa4b','La loge du nord',(-70.,-62.),(2.4,5.8),(-16.5,-9.),(*autour(150.,24.,2.9),),0.,-13.,secret=True)
BL.salle('sa3','Le balcon du Seuil',(-75,-53.6),(YB-.6,16.),(-20,18),(-62.,YB+.1,4.),1.57,-13.,'Le Seuil dort')
BL.salle('sa6','La citerne',(11.5,21.6),(CIT[1]-.4,-2.),(1.,12.9),(CIT[0],CIT[1]+.1,5.),1.57,-13.,'La cheminée monte jusqu\'en haut')
BL.salle('sa5','Les conduits',(-41.,12.),(YC_-1.,-2.2),(-6.,18.6),(-6.,YC_+.1,-ZCO),1.57,-13.,'L\'eau remontait vers la douve')
BL.salle('sa7','La tribune du nord',(-52.,14.),(YT-.4,9.6),(-23.5,-9.),(0.,YT+.1,-11.),1.57,-13.,'Les fenêtres donnent sur la nef')
BL.salle('sa8','La tribune du sud',(-52.,21.6),(YT-.4,9.6),(9.,23.5),(0.,YT+.1,11.),1.57,-13.,'Les fenêtres donnent sur la nef')
BL.salle('sa9','Le cellier',(-12.6,-.4),(-.5,4.2),(9.6,18.6),(CEL[0],.1,12.),0.,-13.,'Il y a un puits')
BL.salle('sa4','Le déambulatoire',(-67.6,-60.4),(-.5,6.),(-23.,23.),(*autour(180.,20.6,.1),),1.57,-13.,'Il fait le tour de la rotonde')
BL.salle('sa2','La rotonde de l\'Ancre',(-67.6,-27.5),(-2,24),(-23.,23.),(XC+9.,.1,0.),1.57,-13.,'Reste devant le terminal')
BL.salle('sa1','La nef',(-80,28),(-14,44),(-40,36),DEPART,1.57,-13.,'Avance vers la lumière')
O.append('[node name="Objets" type="Node3D" parent="."]\n')
BL.objet('ReserveSeuil',-62.75,YB+.1,14.2,0,'Réserve d\'énergie : 20 points de plus, pour toujours.')
BL.objet('EclatChapelle',CHAP[0]-2.,.1,CHAP[2]-1.6,6,'Éclat de mémoire oumé.')
BL.objet('EclatCrypte',XC,CRY[1]+.1,0.,6,'Éclat de mémoire oumé.')
BL.objet('EclatNid',NID[0],NID[1]+.1,-.4,6,'Éclat de mémoire oumé.')
BL.objet('EclatLoge',*autour(150.,25.,2.9),6,'Éclat de mémoire oumé.')
O.append('[node name="Pirates" type="Node3D" parent="."]\n')
# --- habillage
def extra(ch):
    r=np.random.default_rng(4);m=ha.MAILLES.setdefault('grand_sanctuaire',FO.M());import details as De
    R_=lambda x,y_,z,a=0.:(np.array([x,y_,z],float),np.array([math.cos(a),0,-math.sin(a)]),np.array([0,1.,0]),np.array([math.sin(a),0,math.cos(a)]))
    mc=ha.MAILLES.setdefault('grand_cercles',FO.M())
    def cercle(Rr,q,k=22):
        FO.anneau(mc,Rr,0,0,q*.86,q,.10,'#cfc5b2',FO.PIERRE,k);FO.anneau(mc,Rr,0,0,q*.80,q*.84,.12,'#e0a83c',FO.LUEUR,k);FO.anneau(mc,Rr,0,0,q*.30,q*.42,.10,'#cfc5b2',FO.PIERRE,14);FO.disque(mc,Rr,0,0,q*.12,'#e0a83c',FO.LUEUR,10,.1)
    # les lampes oumées : un petit disque d'or qui luit et flotte, cerclé de pierre, là où la roche est peinte de lumière
    ml=ha.MAILLES.setdefault('grand_lampes',FO.M())
    for x,y_,z,f,q,v in LAMPES[1:]:
        if abs(x-XC)<1 and abs(z)<1 and y_>0:continue
        for a_ in(0.,1.5708):
            d=np.array([math.cos(a_),0,math.sin(a_)]);u=np.cross([0,1.,0],d);o=np.array([x,y_,z])
            for sg in(1,-1):Rr=(o,u*sg,np.array([0,1.,0]),d*sg);FO.disque(ml,Rr,0,0,.2,'#e0a83c',FO.LUEUR,8,.0)
        FO.anneau(ml,mi.SOL(x,y_-.02,z),0,0,.25,.33,.05,'#cfc5b2',FO.PIERRE,10)
    # dans le sol de la rotonde, de grands cercles d'or autour de la douve
    Rr=mi.SOL(XC,.03,0.);FO.anneau(mc,Rr,0,0,8.,8.25,.04,'#e0a83c',FO.LUEUR,40);FO.anneau(mc,Rr,0,0,12.4,12.6,.04,'#e0a83c',FO.LUEUR,48);FO.anneau(mc,Rr,0,0,12.6,13.,.03,'#cfc5b2',FO.PIERRE,48)
    Rr=mi.SOL(XC,CRY[1]+.03,0.);FO.anneau(mc,Rr,0,0,2.6,2.8,.04,'#e0a83c',FO.LUEUR,30)
    # le Seuil : un grand anneau de pierre debout dans sa niche, éteint
    n=np.array([1.,0,0]);u=np.array([0,0,-1.]);Rs=(np.array([-70.2,YB+3.3,0.]),u,np.cross(n,u),n)
    FO.anneau(m,Rs,0,0,2.3,2.95,.5,'#cfc5b2',FO.PIERRE,28);FO.anneau(m,Rs,0,0,2.05,2.3,.56,'#8a8f9c',FO.PIERRE,28);FO.disque(m,Rs,0,0,2.05,'#1b2230',FO.MAT,28,.05)
    for a_ in np.arange(0,6.2,.5236):FO.bloc(m,FO.pt(Rs,math.cos(a_)*2.62,math.sin(a_)*2.62,.52),(Rs[1],Rs[2],Rs[3]),(.16,.16,.05),'#8a8f9c',FO.PIERRE,.02)
    # des jarres, partout où l'on s'arrête : la nef, la rotonde, le balcon, la chapelle, le cellier surtout, les loges, la citerne, la crypte, les tribunes, le déambulatoire
    J=[(5.,0.,-6.),(-13.,0.,6.2),(-27.,0.,-6.),(XC+11.,0.,-10.),(XC-2.,0.,14.),(XC+9.,0.,11.),(-66.5,YB,-9.),(-66.8,YB,8.6),(-61.,YB,15.6),(CHAP[0]-2.6,0.,CHAP[2]-2.4),(CHAP[0]+2.8,0.,CHAP[2]+1.6)]
    J+=[(x,0.,z) for x in(-11.,-8.6,-4.4,-2.) for z in(12.,13.6,16.8)][:10]+[autour(a,RD1+3.2,2.8) for a in LOGES]+[autour(a,RD1+2.,2.8) for a in(145.,215.)]
    J+=[(14.,CIT[1],8.3),(20.,CIT[1],3.),(15.5,CIT[1],2.4),(XC+3.,CRY[1],2.2),(XC-2.6,CRY[1],2.6),(-25.,YT,-11.8),(5.,YT,11.8),(-12.,YT,-11.8),(16.,YT,11.4)]
    J+=[autour(a,RD1-.6,0.) for a in(45.,95.,135.,225.,265.,315.)]+[(2.,YC_,ZCO+.6),(-18.,YC_,-ZCO-.6),(-10.5,YC_,12.)]
    for k,(x,y_,z) in enumerate(J):De.amphores(m,R_(x,y_,z,k*1.7),None,r,{})
    # de grands cercles gravés sur les murs de la nef, sous les fenêtres, et un au fond de la citerne
    for x,s in((-21.5,1),(-6.5,-1),(-11.5,1),(3.5,1)):
        nn=np.array([0,0,-float(s)]);uu=np.array([1.,0,0]);cercle((np.array([x,3.4,s*6.75]),uu,np.cross(nn,uu),nn),1.)
    nn=np.array([-1.,0,0]);uu=np.array([0,0,1.]);cercle((np.array([20.75,CIT[1]+2.2,5.]),uu,np.cross(nn,uu),nn),1.3)
    # l'ombre de la montagne : une peau simplifiée, rentrée dans la roche. Elle garde les deux puits de jour ouverts
    v,f,_,_=marching_cubes(D[::2,::2,::2],2.2,spacing=(PAS*2,)*3);v=v+LO;u_,inv=np.unique(f,return_inverse=True);v=v[u_];f=inv.reshape(-1,3)
    v,f=fs.simplify(v.astype('f4'),f.astype('i4'),target_reduction=max(0.,1-5000/len(f)));v=v.astype(float);ha.MAILLES['ombre_canyon']=mo=FO.M();mo.add(v,normale(v),'#000000',FO.MAT,f)
STY={'SA2':dict(genre='oume',propre=1,dens=.5),'SA4':dict(genre='oume',propre=1,dens=0.),'SA7':dict(genre='oume',propre=1,dens=.4),'':dict(genre='oume',propre=1,dens=.7)}
ha.habiller('sanctuaire',terre,STY,extra)
# ------------------------------------------------------------------ la scène
S_PLUS=[f'[node name="Douve" type="MeshInstance3D" parent="."]\ntransform = {tr(XC,EAU,0)}\nscript = ExtResource("eau")\ntaille = Vector2(15.2, 15.2)\nfond = Vector3(0.03, 0.36, 0.44)\nreflet = Vector3(0.30, 0.78, 0.76)\ndessin = true\n']
for i,(P_,q) in enumerate((((XC,0.,0.),3.2),((-9.,0.,1.),2.2))):
    L=(46-P_[1])/SOLEIL[1];p=np.array(P_)+SOLEIL*L/2
    S_PLUS.append(f'[node name="Rai{i+1}" type="MeshInstance3D" parent="."]\ntransform = {tr3(base(SOLEIL),p)}\nscript = ExtResource("rai")\nrayon = {q}\nhauteur = {L:.1f}\nforce = 0.11\nteinte = Color(1, 0.9, 0.66, 1)\n')
# de vraies lampes dans les grandes salles, pour ce qui est construit et pour le bras de Soren (la roche, elle, est peinte)
for i,(x,y_,z,f,q,v) in enumerate(LAMPES):
    if v:S_PLUS.append(f'[node name="Lampe{i+1}" type="OmniLight3D" parent="."]\ntransform = {tr(x,y_,z)}\nlight_color = Color(1, 0.8, 0.5, 1)\nlight_energy = {1.1*f:.2f}\nomni_range = {q*1.5:.1f}\nomni_attenuation = 1.4\n')
EXT_PLUS='[ext_resource type="Script" path="res://scripts/terminal.gd" id="terminal"]\n[ext_resource type="Script" path="res://scripts/bloc_chute.gd" id="chute"]\n'
# sous la montagne : presque pas de vent, et les mines des pirates sont plus proches
# l'eau n'est que dans la douve : en dessous, les conduits, la citerne et la crypte sont au sec
RACINE=f'\nbassins = PackedFloat32Array({XC}, 0, 7.3, 7.3, {EAU})\nbassins_fond = 1.4\nvent = -34.0\nmines_plus = 9.0\nmines_attente = 55.0'
EAU=-100.
NOM='Sanctuaire'
exec(open('outils/canyon_scene.py').read())
# --- les parcours que le robot doit savoir faire (outils d'essai). « s » : il doit arriver posé à cette hauteur
A_=lambda a,r,y,s='':[autour(a,r,y)[0],y,autour(a,r,y)[2]]+([s] if s else [])
json.dump({'nef':[list(DEPART),[[10.,0,0.],[-8.,0,0.],[-26.,0,0.],[XC+11.,0,0.],[XC+6.1,0,0.,'s'],[XC+3.4,.3,1.6,'s'],[XC+9.,0,7.],[XC+2.,0,12.],[XC-9.,0,9.],[XC-11.5,0,5.5]]],
 'chapelle':[[-8.,.1,-2.],[[CHAP[0],0,-5.2],[CHAP[0],0,-12.5,'s'],[CHAP[0],0,CHAP[2],'s'],[CHAP[0]-2.,0,CHAP[2]-1.6,'s']]],
 'escalier':[[CHAP[0],.1,CHAP[2]],[[CHAP[0]+3.,0,CHAP[2],'s'],[3.,YT,CHAP[2],'s'],[3.5,YT,-11.,'s'],[-10.,YT,-11.,'s'],[-26.,YT,-11.,'s'],A_(45.,20.6,YT,'s'),A_(75.,20.6,YT,'s'),A_(97.,20.6,YT,'s')]],
 'pont':[[-9.,YT+.1,-11.],[[-14.,YT,-11.,'s'],[-14.,YT,-6.,'s'],[-14.,YT,-2.6,'s'],[-14.,YT,2.8,'s'],[-14.,YT,6.,'s'],[-14.,YT,11.,'s'],[0.,YT,11.,'s'],[16.,YT,11.,'s']]],
 'chapiteaux':[[-19.,YT+.1,-11.],[[-19.,YT,-8.,'s'],[-19.,YT,-ZK,'s'],[-14.,YT,-ZK,'s'],[-11.,0,-2.]]],
 'nid':[[4.,YT+.1,-11.],[[9.,YT,-11.,'s'],[11.7,YT,-11.,'s'],[11.7,YT,-7.2,'s'],[11.7,NID[1],-4.6,'s'],[NID[0],NID[1],-.4,'s']]],
 'deambulatoire':[[-20.,.1,2.],[A_(347.,20.6,0.,'s'),A_(335.,20.6,0.,'s'),A_(315.,20.6,0.,'s'),A_(270.,20.6,0.,'s'),A_(225.,20.6,0.,'s'),A_(180.,20.6,0.,'s'),A_(135.,20.6,0.,'s'),A_(90.,20.6,0.,'s'),A_(45.,20.6,0.,'s'),A_(25.,20.6,0.,'s'),A_(13.,20.6,0.,'s'),[-20.,0,0.,'s']]],
 'arches':[A_(180.,20.6,.1),[A_(180.,13.,0.,'s'),A_(120.,12.,0.,'s'),A_(120.,20.6,0.,'s'),A_(60.,20.6,0.,'s'),A_(60.,12.,0.,'s')]],
 'loge':[A_(165.,20.6,.1),[A_(150.,21.,0.,'s'),A_(150.,24.,2.8,'s'),A_(150.,25.4,2.8,'s')]],
 'conduits':[[XC+5.4,-.7,3.3],[[-37.2,-.8,3.3,'s'],[-29.5,YC_,3.3,'s'],[-27.6,YC_,ZCO,'s'],[-10.5,YC_,ZCO,'s'],[-10.5,YC_,16.5,'s'],[-10.5,YC_,ZCO,'s'],[-10.5,YC_,-ZCO,'s'],[-27.6,YC_,-ZCO,'s'],[-29.5,YC_,-3.3,'s'],[-37.2,-.8,-3.3,'s'],[XC+5.4,-.8,-3.3,'s']]],
 'citerne':[[-4.,YC_+.1,ZCO],[[10.,YC_,ZCO,'s'],[14.5,CIT[1],ZCO+.6,'s'],[CIT[0],CIT[1],9.,'s'],[14.5,CIT[1],ZCO,'s'],[11.,YC_,ZCO,'s'],[6.,YC_,ZCO,'s']]],
 'crypte':[[-22.,YC_+.1,ZCO],[[-27.6,YC_,ZCO,'s'],[-27.6,YC_,0.,'s'],[-34.,-5.3,0.,'s'],[XC+2.,CRY[1],0.,'s'],[XC,CRY[1],0.,'s']]],
 'cellier':[[-2.,.1,3.],[[CEL[0],0,5.4],[CEL[0],0,9.6,'s'],[CEL[0],0,13.,'s'],[-10.5,YC_,16.5,'s'],[-10.5,YC_,8.,'s']]],
 'avaloir':[[-22.,.1,ZCO],[[-27.2,0,ZCO],[-22.,YC_,ZCO,'s']]],
 'fosse':[[-6.,YT+.1,11.],[[-1.5,YT,11.,'s'],[2.8,3.3,11.,'s'],[7.2,YT,11.,'s'],[12.,YT,11.,'s']]],
 'sortie':[[-20.,.1,0.],[[0.,0,0.],[12.,0,0.],[19.,0,0.]]]},open('/tmp/sanctuaire_routes.json','w'))
json.dump(dict(cheminee=[CHEM[0],CIT[1],CHEM[1]],haut=YT),open('/tmp/sanctuaire_reperes.json','w'))
print('reperes sanctuaire : rotonde',XC,'balcon',YB)
