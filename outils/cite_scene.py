# suite de cite.py : ce qui est construit (blocs habillés par outils/habillage.py), puis la scène
import re,blocs as BL,habillage as ha,mises_en_scene as mi,formes as FO
O=BL.O;B=BL.B;tr=BL.tr;PALE,DORE,SOMBRE,COQUE,ROUILLE,FERME=BL.PALE,BL.DORE,BL.SOMBRE,BL.COQUE,BL.ROUILLE,BL.FERME
def sol_(x,z):return np.asarray(x,float)*0-20.
BL.sol=sol_;rr=np.random.default_rng(12)
def terre(x,z):return -20.
P0_=lambda p:tuple(round(float(v),3) for v in p)
def noeud(g,n,p,script,plus,genre='Node3D',lacet=0.):O.append(f'[node name="{n}" type="{genre}" parent="{g}"]\ntransform = {tr(*p,lacet)}\nscript = ExtResource("{script}")\n{plus}\n')
def Bp(g,n,a,r0,r1,y0,y1,l,m,t=0.):
    """un bloc tourné vers le centre : de r0 à r1, large de l, décalé de t le long de la paroi"""
    c=pol(a,(r0+r1)/2)+T_(a)*t;B(g,n,(c[0]-(r1-r0)/2,c[0]+(r1-r0)/2),(y0,y1),(c[2]-l/2,c[2]+l/2),m,a*RAD)
def bloc_c(g,n,c,d,m):B(g,n,(c[0]-d[0]/2,c[0]+d[0]/2),(c[1]-d[1]/2,c[1]+d[1]/2),(c[2]-d[2]/2,c[2]+d[2]/2),m)
def T_(a):return np.array([-math.sin(a*RAD),0.,-math.cos(a*RAD)])
def travee(g,n,p,q,y,l,m,ep=.4):
    """une passerelle droite entre deux points, à la hauteur y"""
    p,q=np.array(p,float),np.array(q,float);c=(p+q)/2;d=q-p;L=math.hypot(d[0],d[2]);B(g,n,(c[0]-L/2,c[0]+L/2),(y-ep,y),(c[2]-l/2,c[2]+l/2),m,math.atan2(-d[2],d[0]))
def marcher(a,m,y):p=au_mur(a,m,y);return [float(v) for v in p]
MAI={q['nom']:q for q in MAISONS}
DEPART=(63.4,YA_+.1,0.)
# --- l'arrivée : un court tunnel, et tout le gouffre d'un coup
g=BL.groupe('CI1_Arrivee');rp=RY(0.,YA_)+1.9
for s in(-1,1):Bp(g,'Jambage',0.,rp-.6,rp+.6,YA_-.3,YA_+3.4,.9,PALE,s*2.05)
Bp(g,'Linteau',0.,rp-.7,rp+.7,YA_+3.3,YA_+4.3,5.,PALE);Bp(g,'LisereDore',0.,rp-3.6,rp-3.46,YA_,YA_+.04,3.2,DORE)
BL.panneau(g,*[float(v) for v in pol(0.,RY(0.,YA_)-1.4,YA_+.6)],'La cité suspendue. Tout en bas, la brume cache le fond.',5)
# --- la cascade : trente-trois dalles en l'air, et les ponts qui y mènent
g=BL.groupe('CI2_Cascade')
for k in range(33):
    Bp(g,'Pas',K_A(k),1.75,4.05,K_Y(k)-.45,K_Y(k),2.1,PALE)
    if k%4==0:Bp(g,'LisereDore',K_A(k),2.1,3.7,K_Y(k),K_Y(k)+.04,.12,DORE)
def bord_rue(a,y,avance):return RY(a,y)-avance
for k,av in((16,4.6),(19,2.),(32,4.)):
    a,y=K_A(k),K_Y(k);Bp(g,'Tablier',a,3.9,bord_rue(a,y,av)+.7,y-.42,y,2.1,PALE)
    for q in np.arange(7.5,bord_rue(a,y,av)-.5,3.6):Bp(g,'LisereDore',a,q-.06,q+.06,y,y+.04,1.7,DORE)
a,y=K_A(30),K_Y(30);b_=bord_rue(a,y,3.5);Bp(g,'Tablier',a,3.9,12.6,y-.42,y,2.1,PALE);Bp(g,'Tablier',a,17.2,b_+.7,y-.42,y,2.1,PALE)     # celui-ci est cassé : il faut sauter
for a in(133.,313.):
    for q in(7.3,9.8,12.):Bp(g,'Pas',a,q-.75,q+.75,EAU-1.4,EAU+.34,1.5,PALE,rr.uniform(-.2,.2))
BL.panneau(g,*[float(v) for v in pol(133.,13.6,-19.4)],'La cascade est creuse. À l\'intérieur, des dalles montent jusqu\'aux toits.',6)
g=BL.groupe('CI3_Toits')
travee(g,'Planche',au_mur(247.,-1.7,YN),au_mur(253.6,-3.3,YN),YN,1.7,PALE,.3)      # de la rue haute, une planche mène au toit de la première maison du sud
# des marches hautes, à côté des maisons : de là on attrape le toit
def marchepied(g,q,cote,h,dm=0.,ep=None):s=1 if cote=='g' else -1;Bp(g,'Marchepied',q['a'],q['r']-q['p']/2+.15+dm,q['r']-q['p']/2+1.65+dm,q['y']+(h-ep if ep else -.3),q['y']+h,1.5,PALE,s*(q['l']/2+.85))
for n,c in(('Toit2','d'),('Toit4','g'),('Atelier1','g'),('Atelier2','d'),('Sechoir','g')):marchepied(g,MAI[n],c,1.95)
# --- la fente : on arrive du Défilé. Une dalle basse, puis un trou qu'on passe en courant sur le mur
def Bx(g,n,x,y,z,m):B(g,n,x,y,z,m)
def pan(g,a,face,y0,y1,l,t=0.):
    """un pan de mur lisse, bien droit, où courir ; un filet d'or montre le chemin des pieds"""
    Bp(g,'Pan',a,face,face+.8,y0,y1,l,PALE,t);Bp(g,'LisereDore',a,face-.05,face+.02,y0+(y1-y0)*.42,y0+(y1-y0)*.42+.10,l-.5,DORE,t)
def marches_(g,a,r_,ys,cote,l=2.3):
    """au fond d'un trou, de quoi remonter du côté du départ"""
    for i,(y0,y1) in enumerate(ys):c=pol(a+cote*i*1.6/r_*57.3,r_);Bp(g,'Marche',a+cote*i*1.6/r_*57.3,r_-l/2,r_+l/2,y0,y1,1.6,PALE)
g=BL.groupe('CI8_Fente');YF=YA_
noeud(g,'VersLeDefile',(66.6,YF+1.8,0.),'passage','taille = Vector3(2.0, 5, 5)\nvers = "chutes"\ncode = "ch1"\nentree = "terrasses"')
O.append(f'[node name="Arrivee_defile" type="Marker3D" parent="."]\ntransform = {tr(*DEPART)}\nmetadata/lacet = 1.5708\n')
Bx(g,'Linteau',(56.9,59.3),(YF+1.25,YF+4.3),(-2.9,2.9),PALE);Bx(g,'Pan',(42.2,52.8),(YF-.9,YF+5.2),(1.55,2.5),PALE);Bx(g,'LisereDore',(42.5,52.5),(YF+1.15,YF+1.25),(1.5,1.57),DORE)
for i,h in enumerate((-2.25,-1.1)):Bx(g,'Marche',(52.8-1.5*(2-i),52.8-1.5*(1-i)),(YF-3.6,YF+h),(-2.2,.9),PALE)
BL.panneau(g,54.6,YF+.6,0.,'Longe le mur et saute : Soren court dessus. Au bout, saute encore.',4)
BL.panneau(g,61.,YF+.6,0.,'La dalle est basse. En courant, glisse dessous.',3)
# --- la course du vent : des toits aux jardins, le long de la paroi nord
g=BL.groupe('CI9_Vent')
for a in(78.6,96.4):pan(g,a,RY(a,YA_)-.35,17.6,25.2,8.6)
# --- les jardins suspendus
g=BL.groupe('CI10_Jardins')
for k,q in enumerate(RJ):
    for a in((163.5,176.5,186.5,199.5) if k%2 else (166.,190.5)):Bp(g,'Marche',a,q-1.75,q-.2,18.5+HJ*k-.3,18.5+HJ*k+1.1,1.9,PALE)
for a,q in((160.5,41.),(201.,52.),(174.5,56.4)):Bp(g,'Colonne',a,q-.45,q+.45,sol_jardin(q)-.3,sol_jardin(q)+4.2,.9,PALE)
p=pol(187.5,56.6);B(g,'Statue',(p[0]-.8,p[0]+.8),(sol_jardin(56.6)-.1,sol_jardin(56.6)+3.2),(p[2]-.8,p[2]+.8),PALE,(187.5+180)*RAD)
BL.panneau(g,*[float(v) for v in pol(189.,46.8,23.6)],'La rigole a gelé jusqu\'aux séchoirs. Laisse-toi glisser.',4)
# --- la galerie du rideau : deux trous, un mur où courir, une poutre basse
g=BL.groupe('CI11_Rideau')
Bp(g,'Pan',126.,RW(126.)+5.15,RW(126.)+6.,.1,4.1,10.6,PALE);Bp(g,'LisereDore',126.,RW(126.)+5.1,RW(126.)+5.17,1.9,2.,10.,DORE)
Bp(g,'Linteau',146.,RW(146.)+2.2,RW(146.)+6.2,1.38,3.6,1.5,PALE)
marches_(g,104.4,RW(104.)+4.3,((-2.5,-1.2),(-2.5,-.15)),-1);marches_(g,121.4,RW(120.)+4.3,((-3.2,-1.9),(-3.2,-.6)),-1);marches_(g,131.,RW(133.)+4.3,((-3.2,-1.9),(-3.2,-.8)),1,1.6)
# --- le déversoir : une poutre, un mur, puis la glissade
g=BL.groupe('CI12_Deversoir')
Bp(g,'Linteau',36.,RW(36.)+3.4,RW(36.)+5.2,YE+1.25,YE+3.8,4.2,PALE)
Bx(g,'Pan',(38.4,48.9),(YE-1.,YE+5.),(-27.,-26.1),PALE);Bx(g,'LisereDore',(38.7,48.6),(YE+1.15,YE+1.25),(-26.12,-26.05),DORE)
for i,h in enumerate((-1.5,-.35)):Bx(g,'Marche',(38.1+1.5*(1-i),38.1+1.5*(2-i)),(-1.9,YE+h),(-25.4,-22.9),PALE)
BL.panneau(g,*[float(v) for v in pol(36.,RW(36.)+1.5,YE+.6)],'Vers les bassins. Le chemin descend, et il ne remonte pas.',3.5)
# --- les bassins
g=BL.groupe('CI13_Bassins')
for x,z,y in((55.2,-13.,-14.),(47.6,-10.5,-17.),(63.,-6.6,-11.)):Bx(g,'Colonne',(x-.45,x+.45),(y-.3,y+3.6),(z-.45,z+.45),PALE)
for x,z,y in((56.1,6.,-14.),(48.4,12.4,-17.),(41.,-3.,-20.)):Bx(g,'Marche',(x-.75,x+.75),(y-.3,y+1.6),(z-1.,z+1.),PALE)
for i,(x,z,y) in enumerate(((52.4,-6.2,-14.05),(53.9,-3.2,-14.05),(52.6,-.2,-14.05))):Bx(g,'Pas',(x-.8,x+.8),(y-1.3,y),(z-.8,z+.8),PALE)
for z,y in((8.9,-12.05),(7.5,-13.2),(6.1,-14.35)):Bx(g,'Marche',(60.,62.4),(y-2.4,y),(z-.75,z+.75),PALE)      # au fond de la grande cuve, de quoi ressortir
Bx(g,'Banc',(63.4,64.6),(-15.4,-14.6),(.6,3.),PALE)
BL.panneau(g,60.2,-10.3,12.6,'Le trop-plein longe les bassins jusqu\'aux berges.',4)
# --- la vis, et la porte qui bat
g=BL.groupe('CI14_Vis');q_=RW(212.)+8.3;c=pol(212.,q_)
O.append(f'[node name="PorteQuiBat" type="AnimatableBody3D" parent="{g}"]\ntransform = {tr(c[0],-17.95,c[2],212.*RAD)}\nscript = ExtResource("battante")\ntaille = Vector3(0.7, 4.1, 4.4)\nhauteur = 3.95\n')
for s in(-1,1):Bp(g,'Jambage',212.,q_-1.6,q_-.9,-20.3,-15.6,.8,PALE,s*2.2)
Bp(g,'Linteau',212.,q_-1.7,q_-.9,-16.1,-15.,5.4,PALE)
BL.panneau(g,*[float(v) for v in pol(212.,q_-3.2,-19.4)],'La porte bat trop vite. Le Frein la retiendrait.',4)
# --- le sanctuaire
g=BL.groupe('CI15_Sanctuaire')
def ps(a,q,y):return [float(v) for v in pol(a,q,y)]
for a in(6.5,304.5):pan(g,a,20.75,YS-3.4,YS+4.6,11.)
for a in(72.,27.,346.,325.,284.):Bp(g,'Colonne',a,16.8,17.7,YS-1.4,YS+3.4,.9,PALE)
for a in(48.,335.):p=pol(a,20.3);y=YS if a<100 else YS-.6;B(g,'Statue',(p[0]-.8,p[0]+.8),(y-.1,y+3.3),(p[2]-.8,p[2]+.8),PALE,(a+180)*RAD)
for a in(60.,52.,44.,36.):Bp(g,'Muret',a,16.6,17.1,YS-.2,YS+1.0,1.9,PALE)
Bp(g,'Linteau',268.,21.4,22.8,YS-1.2+1.25,YS+2.,5.,PALE)
noeud(g,'TerminalAncre',ps(315.,3.6,YI),'terminal','texte = "Un terminal oumé. Il ne parle pas : il fait essayer. Reste devant."\nepreuve = "ancre"\nbalise = true\ndelai = 1.6')
O.append(f'[node name="Arrivee_epreuve" type="Marker3D" parent="."]\ntransform = {tr(*ps(250.,3.6,YI+.1))}\nmetadata/lacet = {135*RAD-1.5708:.3f}\n')
PIERRES=[(120.,7.2),(30.,7.4)]
for i,(a,q) in enumerate(PIERRES):noeud(g,f'Pierre{i+1}',ps(a,q,0.),'chute',f'taille = Vector3(3, 0.9, 3)\nhaut = -29.0\nbas = -47.0\nvitesse = 3.4\ndecalage = {.5*i}','AnimatableBody3D')
g=BL.groupe('CI16_Puits');B(g,'Trappe',(-4.4,4.4),(-21.5,-20.9),(-4.4,4.4),FERME)
BL.panneau('CI15_Sanctuaire',*ps(120.,4.2,YI+.6),'Une pierre figée, et la toile rose est à portée. Le puits remonte dans la cascade.',4)
noeud('CI15_Sanctuaire','Agrippe',(0.,YI,0.),'agrippe','')
# --- la cité : les marchepieds, la tour à grimper
g=BL.groupe('CI4_Cite')
for n,c in(('Est1','g'),('Est3','d'),('Est4','d'),('Sud1','g'),('Sud3','g')):marchepied(g,MAI[n],c,1.95 if n[0]=='E' else 1.9)
for n,L_ in(('Tour2',(1.55,3.1)),('Tour3',(1.4,2.9)),('Est4h',(1.5,2.9))):
    for i,h in enumerate(L_):marchepied(g,MAI[n],'g',h,dm=(0. if i==0 else 1.9),ep=.45)
for a,y,av in((240.,YM,5.),):pass
# --- les toiles roses : on y rebondit
g=BL.groupe('CI5_ToilesRoses');TR=[]
for n,a,m_,y,h in(('Rose1',146.,-4.5,6.1,8.6),('Rose2',155.,-4.9,12.1,9.6),('Rose3',240.,-8.,-18.4,21.),('RosePuits',0.,0.,YI+2.6,25.8),('RoseAnneau',52.,0.,YP+.4,13.6)):
    p=pol(a,13.2 if n=='RoseAnneau' else 0.,y) if y<-30 else au_mur(a,m_,y) if y>-10 else pol(a,RW(240.)-8.,y);TR.append((a,p));noeud(g,n,[float(v) for v in p],'toile',f'rayon = 2.4\nrebond = {h}'+('\nguide = true' if n=='RosePuits' else ''),'StaticBody3D')
BL.panneau(g,*[float(v) for v in pol(240.,RW(240.)-4.,-19.4)],'Une toile rose, tendue. Assez pour remonter jusqu\'à la rue basse.',4)
# --- la terrasse du ciel : deux colonnes de pierres qui tombent
g=BL.groupe('CI6_Ciel')
for i,a in enumerate((81.,91.)):
    for j in(0,1):noeud(g,f'Pierre{2*i+j+1}',[float(v) for v in pol(a,RW(a)-4.2,0.)],'chute',f'taille = Vector3(3, 0.9, 3)\nhaut = 35.0\nbas = 15.0\nvitesse = 3.6\ndecalage = {(j*.5+i*.25)%1}','AnimatableBody3D')
BL.panneau(g,*[float(v) for v in au_mur(88.,-4.2,20.2)],'Des pierres tombent sans fin, entre l\'arche et le vide. Au-dessus, une terrasse où rien ne monte.',5)
# --- les berges : des bancs, des gardiens
g=BL.groupe('CI7_Berges')
for a in(24.,176.,284.):p=pol(a,17.5,-20.);B(g,'Statue',(p[0]-.8,p[0]+.8),(-20.1,-16.8),(p[2]-.8,p[2]+.8),PALE,(a+180)*RAD)
for a,q in((40.,15.),(118.,15.5),(214.,16.)):Bp(g,'Colonne',a,q-.45,q+.45,-20.4,-20.+rr.uniform(1.4,5.),.9,PALE)
q=MAI['Noyee'];Bp(g,'Marchepied',q['a'],q['r']-.7,q['r']+.7,-20.3,-18.05,1.4,PALE,q['l']/2+.75);Bp(g,'Banc',q['a'],q['r']+.2,q['r']+1.5,-20.2,-19.1,1.6,PALE,-1.)
BL.panneau(g,*[float(v) for v in pol(q['a']-14,q['r'],-19.4)],'Une maison sans porte. Il doit bien y avoir une entrée.',4)
# --- la brèche : du bois, des câbles et l'étendard de la Main Noire, au milieu de la terre claire
g=BL.groupe('CI17_Breche');qb=RY(BRE_,YC1)
for q in(.6,4.4,8.2):
    for s in(-1,1):Bp(g,'Etai',BRE_,qb+q-.18,qb+q+.18,YC1-.2,YC1+3.3,.32,SOMBRE,s*1.62)
    Bp(g,'Etai',BRE_,qb+q-.2,qb+q+.2,YC1+3.3,YC1+3.65,3.9,SOMBRE)
for a,q,e in((254.6,-.6,1.1),(266.2,-.4,1.2)):Bp(g,'Caisse',a,qb+q-e/2,qb+q+e/2,YC1-.1,YC1+e,e,COQUE)
c=pol(BRE_,qb+10.6,YC1+1.8);noeud(g,'VersLeChantier',P0_(c),'passage','taille = Vector3(4.5, 5, 2.2)\nvers = "chantier"\ncode = "cb0"\nentree = "cite"')
c=pol(BRE_,qb-.6,YC1+.1);O.append(f'[node name="Arrivee_chantier" type="Marker3D" parent="."]\ntransform = {tr(*P0_(c))}\nmetadata/lacet = {math.pi+(BRE_-270)*RAD-math.pi:.3f}\n')
BL.panneau(g,*P0_(pol(BRE_,qb-1.6,YC1+.6)),'La Main Noire a percé la paroi. Ça sent la poudre, et ça résonne.',4)
# --- la terrasse du ciel s'ouvre sur les Nids : une porte de pierre claire, et du vent
g=BL.groupe('CI19_Falaise');qn=RY(NID_,30.)
for s in(-1,1):Bp(g,'Jambage',NID_,qn+2.6,qn+3.8,29.7,33.5,.9,PALE,s*2.1)
Bp(g,'Linteau',NID_,qn+2.5,qn+3.9,33.4,34.4,5.2,PALE);Bp(g,'LisereDore',NID_,qn+2.1,qn+2.24,30.,30.04,3.2,DORE)
noeud(g,'VersLesNids',P0_(pol(NID_,qn+9.6,31.8)),'passage','taille = Vector3(5, 5, 2.0)\nvers = "nids"\ncode = "nd0"\nentree = "cite"')
c=pol(NID_,qn+1.2,30.1);O.append(f'[node name="Arrivee_nids" type="Marker3D" parent="."]\ntransform = {tr(*P0_(c))}\nmetadata/lacet = {math.pi+(NID_-90.)*RAD:.3f}\n')
BL.panneau(g,*P0_(pol(NID_,qn-1.,30.6)),'De l\'air froid sort de la roche. On entend battre des ailes, très haut.',4)
# un anneau d'or au-dessus des toits, et le perchoir où il mène
PER_=267.;a0,a1=pol(305.,RY(305.,21.)-2.4),pol(PER_,RY(PER_,24.5)-1.6);ANN_C=a0+(a1-a0)*.46+np.array([0,35.,0]);noeud(g,'AnneauToits',P0_(ANN_C),'anneau','')
BL.panneau(g,*P0_(pol(309.,RY(309.,21.)-1.6,YA_+.6)),'Un anneau d\'or, au-dessus du vide. Il attend un fil.',4)
# --- au bout de la rue haute, la galerie du Grand Vide : pas de porte, elle a été arrachée
g=BL.groupe('CI20_GrandVide');qv=RY(VID_,YN)
for s in(-1,1):Bp(g,'Jambage',VID_,qv+2.4,qv+3.5,YN-.3,YN+(3.3 if s>0 else 1.7),.8,PALE,s*2.)
Bp(g,'LisereDore',VID_,qv+1.6,qv+1.74,YN,YN+.04,3.,DORE);noeud(g,'VersLeGrandVide',P0_(pol(VID_+1.8,qv+10.2,YN+1.4)),'passage','taille = Vector3(4.6, 5, 4.6)\nvers = "vide"\ncode = "gv0"\nentree = "cite"')
c=pol(VID_,qv+.6,YN+.1);O.append(f'[node name="Arrivee_vide" type="Marker3D" parent="."]\ntransform = {tr(*P0_(c))}\nmetadata/lacet = {math.pi+(VID_-90.)*RAD:.3f}\n')
BL.panneau(g,*P0_(pol(VID_+3.,qv-.6,YN+.6)),'Un grondement monte de là. De l\'eau qui tombe. Ici, plus rien ne tombe depuis mille ans.',4)
# --- au bout des bassins : la prise d'eau de l'aqueduc
g=BL.groupe('CI21_PriseDEau')
for s in(-1,1):bloc_c(g,'Jambage',(56.2+s*2.05,-9.3,-31.4),(.8,3.6,1.1),PALE)
bloc_c(g,'Linteau',(56.2,-7.1,-31.4),(5.2,.9,1.3),PALE);bloc_c(g,'LisereDore',(56.2,-10.98,-30.4),(3.1,.04,.14),DORE)
noeud(g,'VersLaPrise',(55.2,-9.2,-39.4),'passage','taille = Vector3(5, 5, 2.4)\nvers = "prise"\ncode = "pe0"\nentree = "cite"')
O.append(f'[node name="Arrivee_prise" type="Marker3D" parent="."]\ntransform = {tr(56.,-10.9,-28.6)}\nmetadata/lacet = {math.pi:.3f}\n')
BL.panneau(g,56.,-10.3,-27.,'De l\'eau qui court, là-bas. Elle ne va pas vers la cité : elle s\'en va.',4)
g=BL.groupe('CI18_Blindages')
for i,(a,y) in enumerate((BLI1,BLI2)):
    q=RBL(a,y);c=pol(a,q+2.3,y+1.5);noeud(g,f'Blindage{i+1}',P0_(c),'barriere','taille = Vector3(0.5, 3.1, 2.8)\nbesoin = "percuteur"','StaticBody3D',a*RAD)
    BL.panneau(g,*P0_(pol(a,q-1.2,y+.6)),'Un blindage de la Main Noire, à fissures rouges. Il faudra une arme plus lourde.',3)
# --- salles, objets
O.append('[node name="Salles" type="Node3D" parent="."]\n')
def boite_salle(c,d,y0,y1):return (float(c[0]-d),float(c[0]+d)),(y0,y1),(float(c[2]-d),float(c[2]+d))
P_=lambda p:tuple(round(float(v),2) for v in p)
BL.salle('ci2b','La loge du guetteur',*boite_salle(LOGE,2.6,10.7,14.2),P_(LOGE+(0,.1,0)),0.,-60.,secret=True)
BL.salle('ci3b','La réserve des tisserands',*boite_salle(RESERVE_T,3.4,-.3,3.9),P_(RESERVE_T+(0,.1,0)),0.,-60.,secret=True)
nq=pol(MAI['Noyee']['a'],MAI['Noyee']['r']);BL.salle('ci8b','La maison sans porte',*boite_salle(nq,2.7,-20.6,-16.9),P_(nq+(0,-19.9,0)),0.,-60.,secret=True)
pc=au_mur(PER_,.2,24.5);BL.salle('ci20','Le perchoir des tisserands',*boite_salle(pc,4.6,23.9,29.4),P_(pc+(0,.1,0)),0.,-60.,secret=True)
tc=au_mur(85.5,.2,30.);BL.salle('ci9','La terrasse du ciel',(float(tc[0]-8),float(tc[0]+8)),(29.4,36.),(-46.,float(tc[2]+4.4)),P_(tc+(0,.1,0)),3.14,-60.,'Derrière la porte de pierre, la falaise')
nc=NICHE;BL.salle('ci12b','La niche du sanctuaire',*boite_salle(pol(268.,25.6),2.7,YS-1.7,YS+1.9),P_(nc+(0,.05,0)),0.,-60.,secret=True)
BL.salle('ci11b','La remise des plongeurs',*boite_salle(pol(329.,61.5),3.4,-11.5,-8.),P_(REMISE+(0,.1,0)),0.,-60.,secret=True)
for co_,nom_,q_ in(('ci17','La cache des toits',BLI1),('ci18','La cache des berges',BLI2)):BL.salle(co_,nom_,*boite_salle(dans_blinde(q_,5.3),2.9,q_[1]-.6,q_[1]+3.7),P_(dans_blinde(q_,4.6)+(0,.1,0)),0.,-60.,secret=True)
BL.salle('ci12','Le sanctuaire de l\'Ancre',(-46.,46.),(-52.,-22.),(-46.,46.),P_(pol(56.,19.,YS+.1)),1.2,-60.,'L\'anneau est tombé par endroits')
BL.salle('ci0','La fente',(36.,70.),(15.,58.),(-5.,5.),DEPART,1.5708,-60.,'La cité est au bout')
BL.salle('ci10','Les jardins suspendus',(-70.,-36.),(17.4,58.),(-46.,46.),P_(pol(181.,40.6,sol_jardin(40.6)+.1)),-1.57,-60.,'L\'eau descendait jusqu\'aux séchoirs')
BL.salle('ci16','Le déversoir',(27.,68.),(-3.6,9.),(-34.,-15.),P_((37.2,YE+.1,-24.)),-1.57,-60.,'Longe le mur')
BL.salle('ci11','Les bassins',(36.,70.),(-21.8,-3.),(-32.,32.),P_((59.,-10.9,-6.8)),1.5708,-60.,'Il fait trop froid pour plonger')
BL.salle('ci7','La cascade creuse',(-6.6,6.6),(-19.4,36.),(-6.6,6.6),P_(pol(K_A(0),2.9,K_Y(0)+.1)),0.,-60.,'Saute de dalle en dalle')
BL.salle('ci8','Les berges',(-46,46),(-30.,-8.),(-46,46),P_(pol(318.,15.,-19.8)),2.3,-60.,'L\'eau est glacée')
BL.salle('ci2','Les séchoirs',(-20.,11.),(15.2,29.),(13.,46.),P_(au_mur(250.,-1.,YC1+.1)),0.,-60.,'Au bout de la rue, une brèche sent la poudre')
BL.salle('ci3','Les ateliers',(-46.,-4.),(17.4,29.),(-46.,46.),P_(au_mur(140.,-1.,YB_+.1)),-1.57,-60.,'La passerelle est cassée')
BL.salle('ci1','Les toits',(-46,46),(14.7,58.),(-46,46),DEPART,1.5708,-60.,'Fais le tour du gouffre')
BL.salle('ci4','La rue haute',(-46.,-9.4),(4.1,14.7),(-46.,46.),P_(au_mur(190.,-.4,YN+.1)),-1.57,-60.,'Les toits aussi sont un chemin')
BL.salle('ci6','Le quartier de l\'est',(-8.,46.),(-8.,14.7),(-46.,12.6),P_(au_mur(14.5,-.2,YE+.1)),1.57,-60.,'Une galerie passe derrière l\'eau')
BL.salle('ci5','La rue basse',(-46,46),(-8.,14.7),(-46,46),P_(au_mur(248.,-1.,YM+.1)),0.,-60.,'Traverse les maisons')
O.append('[node name="Objets" type="Node3D" parent="."]\n')
BL.objet('EclatPerchoir',*P_(pc+(0,.05,0)),6,'Éclat de mémoire oumé. D\'ici, un tisserand surveillait tous les séchoirs à la fois.')
BL.objet('ReserveCiel',*P_(tc+(0,.1,0)),0,'Réserve d\'énergie : 20 points de plus, pour toujours.')
BL.objet('EclatLoge',*P_(LOGE+(0,.1,0)),6,'Éclat de mémoire oumé. La longue-vue vise toujours l\'autre rive. Plus personne n\'y agite de fanion.')
BL.objet('EclatReserve',*P_(RESERVE_T+(0,.1,0)),6,'Éclat de mémoire oumé. Le drap est encore sur le métier : il ne manquait que deux rangs.')
BL.objet('EclatMaison',*P_(nq+(0,-19.9,0)),6,'Éclat de mémoire oumé. La table est mise pour trois.')
BL.objet('EclatBlindage',*P_(dans_blinde(BLI1,5.8)+(0,.05,0)),6,'Éclat de mémoire oumé. Sur la caisse, à la craie : « jolis cailloux, à revendre ».');BL.objet('ReserveBerges',*P_(dans_blinde(BLI2,5.8)+(0,.05,0)),0,'Réserve d\'énergie : 20 points de plus, pour toujours.')
BL.objet('EclatNiche',*P_(nc+(0,.05,0)),6,'Éclat de mémoire oumé. Des bêtes d\'argile, avec un collier d\'or. On ne la craignait pas : on la remerciait.')
BL.objet('ReserveCuve',63.2,-15.24,5.4,0,'Réserve d\'énergie : 20 points de plus, pour toujours.')
BL.objet('DoublureEtanche',*P_(REMISE+(0,.1,0)),16,'Doublure étanche des plongeurs : l\'eau glacée ne te chasse plus. Tu peux rester au fond des bassins.')
q=MAI['Jard2'];BL.objet('EclatJardins',*P_(pol(q['a'],q['r'],q['y']+.1)),6,'Éclat de mémoire oumé. Il dormait sous la treille.')
O.append('[node name="Pirates" type="Node3D" parent="."]\n')
# --- habillage
CREME_,OR_,GRIS_='#efe6d2','#e0a83c','#8f9aa8'
def extra(ch):
    r=np.random.default_rng(4);import details as De
    def coin_(p):
        """le morceau de la cité où l'on range un détail : on ne dessine que ceux qu'on a devant soi"""
        return int(MORCEAUX(np.array(p,float)[None])[0])
    M_=lambda n,p:ha.MAILLES.setdefault(f'grand_{n}_{coin_(p)}',FO.M())
    m=ha.MAILLES.setdefault('grand_divers',FO.M());mk=ha.MAILLES.setdefault('grand_cordes',FO.M());mp=ha.MAILLES.setdefault('fixe_paves',FO.M())
    up=np.array([0,1.,0])
    def repere(o,n):n=np.array(n,float);n/=np.linalg.norm(n);u=np.cross(up,n);return np.array(o,float),u,np.cross(n,u),n
    def porte(m,o,n,larg,haut,ep=.16):
        """un encadrement de pierre crème, un filet d'or au milieu"""
        o,u,v,n=repere(o,n)
        for s in(-1,1):FO.bloc(m,o+u*s*(larg/2+.10)+v*haut/2,(u,v,n),(.14,haut/2,ep),CREME_,FO.PIERRE,.04)
        FO.bloc(m,o+v*(haut+.12),(u,v,n),(larg/2+.34,.17,ep+.04),CREME_,FO.PIERRE,.05);FO.bloc(m,o+v*(haut+.12)+n*(ep+.05),(u,v,n),(larg/2+.2,.035,.02),OR_,FO.PEINT,.01)
    # les maisons : portes, œil rond sur le vide, bandeau du toit, poutres dessous, coiffe d'or des coupoles
    for q in MAISONS:
        U,T=pol(q['a'],1.),T_(q['a']);c=pol(q['a'],q['r'],q['y']);m=M_('maisons',c)
        for d in q['portes']:
            if d in 'gd':s=1 if d=='g' else -1;porte(m,c+T*s*q['l']/2,T*s,1.6,2.42)
            else:s=1 if d=='i' else -1;porte(m,c+U*s*q['p']/2,U*s,1.7,2.42)
        if q['oeil']:
            Rr=repere(c-U*(q['p']/2+.02)+up*1.75,-U);FO.anneau(m,Rr,0,0,.86,1.12,.14,CREME_,FO.PIERRE,14);FO.anneau(m,Rr,0,0,.80,.87,.17,OR_,FO.PEINT,14)
        yh=q['haut']-.42
        for s in(-1,1):FO.bloc(m,c*(1,0,1)+up*yh+T*s*(q['l']/2-.03),(U,up,T),(q['p']/2-.75,.10,.08),OR_ if q['dome'] else GRIS_,FO.PEINT if q['dome'] else FO.PIERRE,.03)
        FO.bloc(m,c*(1,0,1)+up*yh-U*(q['p']/2-.03),(T,up,U),(q['l']/2-.75,.10,.08),OR_ if q['dome'] else GRIS_,FO.PEINT if q['dome'] else FO.PIERRE,.03)
        if q['base']>1 and q['nom']!='Noyee':
            for s in(-1,0,1):a_=c+T*s*(q['l']/2-1.1)-U*(q['p']/2-.5)-up*(q['base']-.5);FO.tube(m,[a_,a_+U*2.6-up*2.4],.17,'#6b5a4a',FO.MAT,6)
        if q['dome']:FO.tour(m,mi.SOL(c[0],q['haut']+1.18,c[2]),0,0,[(.62,0),(.5,.22),(.16,.34),(.10,.95),(0,1.05)],OR_,FO.PEINT,12)
        if q['trou']:FO.anneau(m,mi.SOL(c[0],q['haut']-.03,c[2]),0,0,1.32,1.6,.10,CREME_,FO.PIERRE,16)
        mi_=ha.MAILLES.setdefault('menu_maison_%s'%q['nom'],FO.M())                # à part : de loin, on ne dessine pas l'intérieur
        # dedans : un tapis rond de la couleur de l'étage, une étagère et ses pots, un rouleau de toile dans un coin
        co=dict(haut=['#5668c8','#e9dcc0'],cite=['#9a4fb0','#ecdcc4'],bas=['#3fae88','#dff0e6'])[etage(q['y'])];s=mi.SOL(c[0],q['y']+.02,c[2]);FO.disque(mi_,s,0,0,.95,co[0],FO.MAT,16,.02);FO.anneau(mi_,s,0,0,.62,.74,.03,co[1],FO.MAT,16)
        n_,tt,dm_=(T,U,q['l']/2) if 'g' not in q['portes'] else (-T,U,q['l']/2) if 'd' not in q['portes'] else (U,T,q['p']/2)
        w=c+n_*(dm_-.85-.17)
        if 'i' in q['portes'] and n_ is U:w=None
        if w is not None:
            for h_ in(1.05,1.65):
                FO.bloc(mi_,w+up*h_,(tt,up,n_),(.75,.035,.17),'#6b5a4a',FO.MAT,.01)
                for i_ in range(3):
                    if r.random()<.75:p_=w+up*(h_+.035)+tt*(i_-1)*.45;e_=r.uniform(.07,.12);FO.tour(mi_,mi.SOL(*p_),0,0,[(e_*.7,0),(e_,e_*.9),(e_*.55,e_*1.9),(e_*.7,e_*2.2)],[co[0],CREME_,'#b98a5a'][int(r.integers(3))],FO.PIERRE,8)
            for i_ in range(2):b_=w-n_*.05+tt*(.95+.2*i_)+up*.02;FO.tube(mi_,[b_,b_+up*r.uniform(.9,1.3)],.085,co[i_],FO.MAT,7)
    # les cordes des fanions, les haubans des ponts et des toiles roses
    for p0,p1,fl in CORDES:FO.tube(mk,FO.pend(p0,p1,fl,14),.035,'#d8c9a8',FO.MAT,4,False)
    for k,av in((16,4.6),(19,2.),(32,4.)):
        a,y=K_A(k),K_Y(k);b_=bord_rue(a,y,av)
        for s in(-1,1):
            for q in np.linspace(9.5,b_-3.,4):FO.tube(mk,[pol(a,q,y-.1)+T_(a)*s*1.05,au_mur(a+s*7.,-.1,y+7.+.35*(b_-q))],.03,'#c9b791',FO.MAT,4,False)
    for a,p in TR:
        for k in range(8):
            t=k*.7854+.39;e=p+np.array([math.cos(t),0,math.sin(t)])*2.5
            f=e+np.array([math.cos(t)*1.2,3.2,math.sin(t)*1.2]) if p[1]<-10 else None
            if p[1]<-10:
                if k%2==0:b_=p+np.array([math.cos(t),0,math.sin(t)])*3.5;FO.tube(mk,[b_*(1,0,1)-up*20.2,b_*(1,0,1)-up*16.6],.13,'#6b5a4a',FO.MAT,6);FO.tube(mk,[e,b_*(1,0,1)-up*16.9],.035,'#fff1f6',FO.MAT,4,False)
            else:
                w=au_mur(a+(math.degrees(math.atan2(e@T_(a)-p@T_(a),30.))),-.1,p[1]+(3.4 if (e-p)@pol(a,1.)>0 else 6.));FO.tube(mk,[e,w],.035,'#fff1f6',FO.MAT,4,False)
    # les lampes oumées : un disque d'or qui flotte, cerclé de pierre
    for x,y_,z,f,q,v in LAMPES:
        ml=M_('lampes',(x,y_,z))
        for a_ in(0.,1.5708):
            d=np.array([math.cos(a_),0,math.sin(a_)]);u=np.cross(up,d)
            for sg in(1,-1):FO.disque(ml,(np.array([x,y_,z]),u*sg,up,d*sg),0,0,.18,OR_,FO.LUEUR,6,.0)
        FO.anneau(ml,mi.SOL(x,y_-.02,z),0,0,.23,.31,.05,CREME_,FO.PIERRE,7)
    # les rues sont pavées : de grandes dalles posées de travers, un filet d'or de temps en temps
    for y,a0,a1,mm in((YA_,303.,421.,-1.1),(YB_,109.,205.,-.9),(YC1,233.,285.,-.7),(YN,121.,249.,-.2),(YM,151.,329.,.2),(YE,339.,459.,.2)):
        L_=np.arange(a0+1.5,a1-1,4.4)
        for k,a in enumerate(L_):
            if r.random()<.16:continue
            c=au_mur(a%360,mm+r.uniform(-.35,.35),y+.015)
            if dens(c[None]+(0,.8,0))[0]>-.2:continue
            mp=ha.MAILLES.setdefault(f'fixe_paves_{coin_(c)}',FO.M())          # au ras du sol : pas d'ombre à porter
            t=a*RAD+r.uniform(-.06,.06);U=np.array([math.cos(t),0,-math.sin(t)]);T=np.array([-math.sin(t),0,-math.cos(t)]);FO.bloc(mp,c,(U,up,T),(r.uniform(1.,1.3),.045,r.uniform(.85,1.02)),['#cdc4b0','#bdb6a6','#a3aab2'][int(r.integers(3))],FO.PIERRE,.03)
            if k%4==1:FO.bloc(mp,c+up*.05,(U,up,T),(.05,.012,.8),OR_,FO.LUEUR,.005)
    # la pierre des rigoles : une auge sous la coulée, là où elle passe au-dessus du vide
    ma=ha.MAILLES.setdefault('grand_auges',FO.M())
    for P0,larg,rup in COULEES:
        for q in morceaux_(P0,rup):
            for i in range(len(q)-1):
                a_,b_=q[i],q[i+1]
                if max(dens(np.array([(a_+b_)/2-(0,.9,0)])))>0:continue
                d=b_-a_;L=np.linalg.norm(d);d/=L;c_=np.array([-d[2],0,d[0]]);c_/=np.linalg.norm(c_);v_=np.cross(c_,d);v_*=np.sign(v_[1])
                FO.bloc(ma,(a_+b_)/2-v_*.22,(d,v_,c_),(L/2+.03,.26,larg/2+.2),'#cdc4b0',FO.PIERRE,.04)
                for s in(-1,1):FO.bloc(ma,(a_+b_)/2+v_*.30+c_*s*(larg/2+.16),(d,v_,c_),(L/2+.03,.46,.17),CREME_,FO.PIERRE,.05)
                if i%5==2 and a_[1]>10:
                    w=au_mur(math.degrees(math.atan2(-a_[2],a_[0]))%360,.3,a_[1]-2.6);FO.tube(ma,[a_-v_*.4,w],.16,'#6b5a4a',FO.MAT,6)
    # le sanctuaire : des dalles bleu nuit et or sur l'anneau, un cercle sur l'île ; et dans les jardins, des paniers
    mp=ha.MAILLES.setdefault('fixe_paves_7',FO.M())
    for a0,a1,y in((24.,74.,YS),(322.,350.,YS-.6),(252.,287.,YS-1.2)):
        for k,a in enumerate(np.arange(a0+3,a1-2,6.6)):
            t=a*RAD;U=np.array([math.cos(t),0,-math.sin(t)]);T=T_(a);c=pol(a,18.9,y+.015);FO.bloc(mp,c,(U,up,T),(1.35,.045,.95),['#3a4a68','#cdc4b0'][k%2],FO.PIERRE,.04);FO.bloc(mp,c+up*.05,(U,up,T),(1.05,.012,.05),OR_,FO.LUEUR,.005)
    s_=mi.SOL(0.,YI+.02,0.);FO.anneau(mp,s_,0,0,4.5,5.2,.05,CREME_,FO.PIERRE,22);FO.anneau(mp,s_,0,0,4.2,4.32,.06,OR_,FO.LUEUR,22);FO.anneau(mp,s_,0,0,1.5,2.3,.05,'#3a4a68',FO.PIERRE,16)
    # la brèche : l'étendard, les câbles, la dynamite oubliée
    m=M_('breche',pol(BRE_,30.,YC1));mi.banniere(m,pol(BRE_-9.5,RY(BRE_-9.5,YC1+4)-.5,YC1+6.4),T_(BRE_-9.5),1.9,3.4,ha.BLEUN,r);mi.banniere(m,pol(BRE_+8.6,RY(BRE_+8.6,YC1+4)-.5,YC1+6.4),T_(BRE_+8.6),1.9,3.4,ha.ORANGE,r)
    for s in(-1,1):FO.tube(m,[pol(BRE_,RY(BRE_,YC1)+q_,YC1+3.1+.12*math.sin(q_*2.))+T_(BRE_)*s*1.5 for q_ in np.arange(-.4,10.6,.8)],.045,ha.NOIR,FO.MAT,5)
    mi.touret(m,*[float(v) for v in pol(253.,RY(253.,YC1)-1.6,YC1)],1.1,.5,.7,r)
    # les séchoirs du sud
    m=ha.MAILLES.setdefault('grand_divers',FO.M())
    for a,m_ in SECHOIRS:
        c=au_mur(a,m_,YC1);T=T_(a)
        for s in(-1.6,1.6):FO.tube(m,[c+T*s,c+T*s+up*3.35],[.10,.08],CREME_,FO.PIERRE,6)
        FO.tube(m,[c-T*1.8+up*3.1,c+T*1.8+up*3.1],.04,'#6b5a4a',FO.MAT,4)
    # de grands cercles gravés, sur les parois nues : on les voit d'une rive à l'autre
    def cercle(a,y,q,e_=.3):
        pr=next((s_ for s_ in np.arange(18.,42.,.25) if dens(pol(a,s_,y)[None])[0]>0),RY(a,y));c=pol(a,pr-e_,y);Rr=repere(c,-pol(a,1.));mc=M_('cercles',c)
        FO.anneau(mc,Rr,0,0,q*.86,q,.12,CREME_,FO.PIERRE,18);FO.anneau(mc,Rr,0,0,q*.80,q*.84,.14,OR_,FO.LUEUR,18);FO.anneau(mc,Rr,0,0,q*.30,q*.42,.12,CREME_,FO.PIERRE,12);FO.disque(mc,Rr,0,0,q*.12,OR_,FO.LUEUR,10,.12)
        for t in np.arange(0,6.2,6.283/6):FO.bloc(mc,FO.pt(Rr,math.cos(t)*q*.62,math.sin(t)*q*.62,.06),(Rr[1],Rr[2],Rr[3]),(q*.05,q*.05,.06),CREME_,FO.PIERRE,.02)
    for a,y,q in((40.,31.,2.4),(140.,27.5,1.8),(200.,29.,2.2),(258.,28.,2.6),(318.,31.,2.),(272.,YS+5.6,2.4),(48.,YS+6.4,2.2),(90.,YS+3.4,2.),(200.,YS+4.6,2.6),(150.,YS+1.5,2.2),(172.,38.,2.6),(190.,38.5,2.2),(185.,-5.,2.2),(250.,-5.4,1.8),(345.,12.,1.7),(30.,13.,2.)):cercle(a,y,q)
    # des jarres devant les maisons, dans les passages et les recoins
    mj=ha.MAILLES.setdefault('grand_jarres',FO.M())
    R_=lambda p,a=0.:(np.array(p,float),np.array([math.cos(a),0,-math.sin(a)]),up,np.array([math.sin(a),0,math.cos(a)]))
    J=[pol(q['a'],q['r'],q['y'])+T_(q['a'])*(q['l']/2-1.6)*(1 if k%2 else -1)-pol(q['a'],1.)*(q['p']/2-1.5) for k,q in enumerate(MAISONS)]
    J+=[pol(a,q,sol_jardin(q)) for a,q in((165.,40.4),(178.,46.),(190.,57.2),(171.,57.4),(200.,46.4),(184.,51.6))]+[np.array(p) for p in((63.6,-11.,-4.),(57.8,-11.,11.),(50.4,-14.,8.),(43.2,-17.,-9.))]+[pol(a,20.8,YS-.02) for a in(57.,39.)]+[NICHE+(.4,0,1.2)]
    J+=[au_mur(a,1.,y) for a,y in((8.,YA_),(52.,YA_),(150.,YB_),(194.,YB_),(186.,YN),(226.,YN),(168.,YM),(246.,YM),(298.,YM),(36.,YE),(94.,YE))]+[RESERVE_T+(1.2,-.35,.8),RESERVE_T+(-1.1,-.35,-1.),LOGE+(.6,0,.5)]+[pol(a,q,-20.) for a,q in((165.,18.),(285.,21.),(80.,20.),(330.,20.))]
    for k,p in enumerate(J):
        mj=ha.MAILLES.setdefault(f'detail_jarres_{coin_(p)}',FO.M());De.amphores(mj,R_(p,k*1.7),None,r,{})
    # --- les recoins : chacun a son métier, et la vie de quelqu'un dedans (outils/recoins.py)
    import recoins as RC;RE=RC.Recoin(dens);BLEU,LIE,JADE,LIN_,OCRE='#3f4f96','#86395f','#58a082','#e6d6b2','#c78a52';OR2='#e0a83c';MR=lambda n:ha.MAILLES.setdefault('menu_'+n,FO.M());rr=np.random.default_rng(40);TEINT=[BLEU,LIE,JADE,LIN_,OCRE,'#5a78b8','#c86a5a']
    pot=lambda m,t,r:RE.pot(m,t,r,.6);bob=lambda m,t,r:RE.bobine(m,t,.85,TEINT[int(r.integers(7))]);tas=lambda m,t,r:RE.tasse(m,t,1.2,TEINT[int(r.integers(5))]);bou=lambda m,t,r:RE.bougie(m,t,1.);pan=lambda e:lambda m,p,r:RE.panier(m,p,e)
    rou=lambda m,t,r:[FO.tube(m,[t+rond_*.09+up*.06-Z_*.15,t+rond_*.09+up*.06+Z_*.15],.05,LIN_,FO.MAT,7) for rond_,Z_ in((RC.X1,RC.Z1),(-RC.X1,RC.Z1))]
    ech=lambda m,q,r:RE.echeveau(m,q,r.uniform(.55,.95),TEINT[int(r.integers(7))]);her=lambda m,q,r:RE.touffe(m,q,.42,r,RC.HERBES);cor=lambda m,q,r:[FO.tube(m,[q+RC.X1*.10*math.cos(a)-up*(.22-.22*math.sin(a)) for a in np.linspace(math.pi/2,math.pi*2.5,11)],.028,'#c9b791',FO.MAT,5,False),FO.tube(m,[q+RC.X1*.13*math.cos(a)-up*(.25-.25*math.sin(a)) for a in np.linspace(math.pi/2,math.pi*2.5,11)],.028,'#b8a470',FO.MAT,5,False)]
    tab=lambda m,p,r:RE.tabouret(m,p,1.);cou=lambda c:lambda m,p,r:RE.coussin(m,p,1.,c);cl=lambda m,p,r:RE.corde(m,p,1.1)
    pendu=lambda f,l=.5:lambda m,q,r:(FO.tube(m,[q+up*.1,q-up*l],.010,'#c9b791',FO.MAT,3,False),f(m,q-up*l,r))
    tapis=lambda m,Q,ray,t:RE.tapis(m,RE.sol(Q),ray,t)
    # la loge du guetteur : sa longue-vue, ses fanions, ses cartes
    m=MR('loge');Q=LOGE;dc=-pol(CHEM,1.);RE.garnir(m,Q,rr,[RE.m_carte(.7,.45,1.45),RE.rayons([rou,pot,bob],1.3,(.5,1.0,1.5)),RE.m_patere([cor,her,cor]),RE.m_carte(.5,.6,1.3),RE.m_gravure(y=1.3)],[tab,cl,pan(1.),cou(BLEU)],[pendu(her,.2)]*7,n=9,k1=3.4,ray=.6,h=.9)
    q=RE.sol(Q+dc*1.0+np.cross(up,dc)*.75);RE.longue_vue(m,q,dc+np.cross(up,dc)*.12,1.);RE.nature(m,Q,rr,2.2,n_sol=5,n_haut=6,lum=False)
    q=RE.sol(Q-dc*.9-np.cross(up,dc)*.8);RE.panier(m,q,1.3)
    for k in range(6):d=FO.unit(up*1.4+RC.rond(k*1.05,.35));FO.tube(m,[q+up*.1,q+d*1.35],.018,RC.BOIS[1],FO.MAT,4);FO.feuille(m,(q+d*1.34,RC.rond(k*1.05+1.,1.),up,np.cross(RC.rond(k*1.05+1.,1.),up)),[(0,0),(.34,-.12),(0,-.24)],TEINT[k],FO.MAT,.014)
    # la réserve des tisserands : les métiers, les cuves, les écheveaux qui sèchent
    m=MR('tisserands');Q=RESERVE_T;RE.garnir(m,Q,rr,[RE.m_metier(LIE,LIN_,OR2),RE.m_rouleaux([BLEU,LIN_,JADE,LIE,OCRE]),RE.rayons([bob,bob,rou,pot],1.8),RE.m_patere([ech]),RE.tenture(JADE,LIN_,LIE),RE.m_rouleaux([LIE,OCRE,BLEU,LIN_])],[lambda m,p,r:RE.cuve(m,p,1.1,LIE),lambda m,p,r:RE.cuve(m,p,.95,BLEU),lambda m,p,r:RE.cuve(m,p,1.,JADE),pan(1.3),pan(1.),tab],[ech]*16,n=9,k1=4.6,a0=15.,ray=.52)
    # la maison sans porte : la table est mise, les jouets sont sortis
    m=MR('sans_porte');Q=pol(MAI['Noyee']['a'],MAI['Noyee']['r'])+np.array([0,-20.,0]);RE.garnir(m,Q,rr,[RE.tenture(LIE,LIN_,OR2,.45,1.2,2.0),RE.m_gravure(y=1.35),RE.tenture(BLEU,LIN_,JADE,.45,1.2,2.0),RE.m_patere([her,ech,her]),RE.m_gravure(y=1.35)],[cou(LIE),cou(JADE),tab,pan(.9)],[pendu(her,.25)]*8,n=8,k1=3.2,a0=22.,ray=.66)
    q=RE.sol(Q+pol(MAI['Noyee']['a']+90.,1.15));RE.table(m,q,.55,.52);[RE.tasse(m,q+up*.53+RC.rond(k*2.1,.33),1.2,TEINT[k]) for k in range(3)];RE.pot(m,q+up*.53,rr,.5,JADE)
    q=RE.sol(Q-pol(MAI['Noyee']['a']+90.,1.2)+pol(MAI['Noyee']['a'],.9));RE.barque(m,q,.6,.55,BLEU,LIN_);FO.tube(m,[q+up*.08,q+up*.55],.012,RC.BOIS[1],FO.MAT,4);FO.feuille(m,(q+up*.52,RC.rond(.6,1.),up,np.cross(RC.rond(.6,1.),up)),[(0,0),(.24,-.30),(0,-.34)],LIN_,FO.MAT,.012)
    for k in range(5):e=.10+.03*(k%3);FO.bloc(m,RE.sol(q+RC.rond(k*1.3+.8,.42))+up*e/2,(RC.rond(k,1.),up,np.cross(RC.rond(k,1.),up)),(e/2,)*3,TEINT[k],FO.MAT,.01)
    # le perchoir : on y cousait les cerfs-volants qui portaient les fils d'une rive à l'autre
    m=MR('perchoir');Q=au_mur(PER_,.2,24.5);W=RE.garnir(m,Q,rr,[RE.m_rouleaux([JADE,LIN_,LIE,OCRE]),lambda m,R,r:RE.cerf_volant(m,R,1.9,.95,LIE,LIN_,OR2),RE.m_patere([ech,cor]),lambda m,R,r:RE.cerf_volant(m,R,1.7,.8,BLEU,OCRE,LIN_),RE.rayons([bob,rou,pot],1.4)],[pan(1.2),lambda m,p,r:RE.bobine(m,p,2.4,BLEU),tab,lambda m,p,r:RE.bobine(m,p,1.9,OCRE),pan(.9),cl],[ech]*5,n=12,k1=4.6,ray=.62)
    q=RE.sol(Q-pol(PER_,1.6)+T_(PER_)*1.7);FO.tour(m,RC.H(q),0,0,[(.30,0),(.24,.12),(.08,.2),(.07,1.9),(.0,1.95)],RC.BOIS[1],FO.MAT,9);RE.cerf_volant(m,(q+up*.2-pol(PER_,.05),T_(PER_),up,-pol(PER_,1.)),1.75,1.0,JADE,LIN_,LIE)
    # la niche du sanctuaire : des bêtes d'argile, et une bougie pour chacune
    def bete(m,t,r):
        a=r.uniform(-.6,.6)+math.pi;d=RC.rond(a,1.);w=np.cross(up,d);c=['#b9875a','#c9bb9f','#8f6a5a'][int(r.integers(3))];FO.bloc(m,t+up*.13,(d,up,w),(.13,.07,.075),c,FO.MAT,.03);FO.bloc(m,t+up*.20+d*.15,(d,up,w),(.065,.055,.05),c,FO.MAT,.02);[FO.tube(m,[t+up*.10+d*i*.08+w*j*.05,t+d*i*.10+w*j*.07],[.028,.022],c,FO.MAT,5) for i in(-1,1) for j in(-1,1)];FO.anneau(m,(t+up*.14,w,up,d),0,0,.075,.092,.02,OR2,FO.LUEUR,10)
    m=MR('votive');Q=NICHE;RE.garnir(m,Q,rr,[RE.m_gravure(y=1.35),RE.rayons([bete,bou,bete,tas],1.3,(.45,.95,1.45),.28,'#c9bb9f',FO.PIERRE),RE.m_champi(y=1.2)],[lambda m,p,r:[bete(m,p+RC.rond(k*2.1,.22),r) for k in range(3)],lambda m,p,r:[bou(m,p+RC.rond(k*1.3,.10+.08*(k%2)),r) for k in range(5)],cou(LIE)]*2,[pendu(lambda m,q,r:FO.anneau(m,(q-up*.10,RC.X1,up,RC.Z1),0,0,.07,.11,.02,OR2,FO.LUEUR,12),.3)]*7,n=10,k1=3.2,ray=.68,h=.8);RE.nature(m,Q,rr,2.3,n_sol=6,n_haut=6)
    # la remise des plongeurs : les casques, les filets, tout ce qu'ils remontaient
    cas=lambda m,t,r:RE.casque(m,t,FO.unit(RC.rond(r.uniform(0,6.28),1.)),.85);coq=lambda m,t,r:RE.coquille(m,t,1.1,'#d8a08a','#e6d6b2')
    def lances(m,R,r):[(FO.tube(m,[FO.pt(R,-.5+.2*k,.02,.45),FO.pt(R,-.45+.19*k,1.95,.10)],.022,RC.BOIS[k%3],FO.MAT,5),FO.tour(m,(FO.pt(R,-.45+.19*k,1.95,.10),R[1],R[3],FO.unit(up-R[3]*.18)),0,0,[(.0,0),(.05,.03),(.0,.22)],['#c9bb9f',OR2][k%2],FO.PIERRE,5)) for k in range(6)]
    def tenue(m,q,r):c=['#6b4a32','#3f5a6a'][int(r.integers(2))];FO.tour(m,(q+RC.X1*0,RC.X1,RC.Z1,-up),0,0,[(.05,0),(.17,.10),(.20,.34),(.17,.60),(.21,.95),(.0,.97)],c,FO.MAT,9);FO.anneau(m,(q-up*.58,RC.X1,RC.Z1,-up),0,0,.16,.20,.05,OR2,FO.PIERRE,10)
    m=MR('plongeurs');Q=REMISE;RE.garnir(m,Q,rr,[RE.m_filet(),RE.rayons([cas,coq,cas],1.5,(.45,1.15),.48),lances,RE.m_patere([tenue,cor,tenue]),RE.m_filet(),RE.rayons([coq,pot,coq,rou],1.4,(.5,1.0,1.5))],[lambda m,p,r:RE.tonneau(m,p,1.),cl,lambda m,p,r:[RE.coquille(m,p+RC.rond(k*2.1,.25),1.3,'#d8a08a','#8fb8c8') for k in range(3)],pan(1.2),tab,cas],[pendu(lambda m,q,r:RE.touffe(m,q,.5,r,['#2f6a5a','#3f8a70'],6),.1)]*9,n=11,k1=4.2,ray=.6,h=.8);RE.nature(m,Q,rr,2.8,n_sol=7,n_haut=5)
    # les deux caches blindées de la Main Noire : tout ce qu'elle a pris à la cité
    pw=lambda f:lambda m,R,r:f(m,(R[0]+R[3]*.06,R[1],R[2],R[3]),2.3,r,{})
    def butin(m,p,r):
        for k in range(9):q=p+RC.rond(k*2.4,.10+.05*k)+up*.012;FO.anneau(m,(q+up*.02*(k%3),RC.rond(k,1.),up*.96+RC.rond(k+1.,.28),np.cross(RC.rond(k,1.),up)),0,0,.05,.10,.025,OR2,FO.LUEUR if k%4==0 else FO.PIERRE,10) if k%2 else FO.tour(m,RC.H(q),0,0,[(.07,0),(.07,.02),(0,.025)],OR2,FO.PIERRE,9)
    for nom_,q_,mu,so in(('cache_toits',BLI1,[pw(De.caissettes),RE.m_carte(.8,.5,1.5),pw(De.armes),RE.m_rouleaux([LIE,LIN_,JADE,BLEU]),pw(De.affiche),pw(De.etagere),pw(De.bidons)],[butin,lambda m,p,r:RE.caisse(m,p,.4,1.1),butin,lambda m,p,r:RE.caisse(m,p,1.3,.9),lambda m,p,r:RE.tonneau(m,p,.95),bete]),
                         ('cache_berges',BLI2,[RE.m_filet(),pw(De.bidons),pw(De.ferraille),pw(De.caissettes),RE.m_carte(.6,.5,1.5),pw(De.outils)],[lambda m,p,r:RE.tonneau(m,p,1.1),butin,lambda m,p,r:RE.tonneau(m,p,1.),lambda m,p,r:RE.caisse(m,p,.7,1.1),cas,cl])):
        m=MR(nom_);Q=dans_blinde(q_,5.3);RE.garnir(m,Q,rr,mu,so,[pendu(cor,.1),pw_] if 0 else [pendu(cor,.1)]*5,n=9,k1=4.4,a0=8.,ray=.62);RE.nature(m,Q,rr,2.6,n_sol=5,n_haut=5,lum=False)
        c=dans_blinde(q_,6.2)+up*1.75;t=T_(q_[0]);A_=next((c+t*k for k in np.arange(.8,4.,.05) if dens((c+t*k)[None])[0]>0),None);B_=next((c-t*k for k in np.arange(.8,4.,.05) if dens((c-t*k)[None])[0]>0),None)
        if A_ is not None and B_ is not None:RE.hamac(m,A_,B_,['#c86a3a','#3f4f6a'][q_ is BLI2],'#5a3d2c')
    # --- les quatre galeries qui quittent la cité : chacune annonce où elle mène
    r5=np.random.default_rng(54);RO=['#93857a','#7f7f86','#a8967e'];cail=RE.cailloux(RO);noms=RE.m_gravure(OR2,'#c9bb9f',1.65);cha=RE.m_champi('#187a70',1.3);chb=RE.m_champi('#26784a',1.7);bal=lambda m,p,r:[FO.tour(m,RC.H(p+up*.18*j),0,0,[(0,0),(.26,.02),(.30,.10),(.24,.18),(0,.19)],TEINT[(j+int(abs(p[2])))%5],FO.MAT,10) for j in range(2)]
    pgr=lambda m,p,r:RE.pot(m,p,r,.95);plu=lambda m,p,r:[RE.plume(m,p+RC.rond(k*2.1,.18)+up*.02,k*2.,.36,['#22303f','#c98a68','#e6d6b2'][k]) for k in range(3)];GA=lambda n:ha.MAILLES.setdefault('detail_gal_'+n,FO.M())
    RE.galerie(GA('vide'),[pol(VID_,RY(VID_,YN)+.6,YN),pol(VID_,RY(VID_,YN)+5.,YN-.1),pol(VID_+2.,RY(VID_,YN)+10.6,YN-.4)],r5,[noms,cha,RE.m_racines,RE.tenture(LIE,LIN_,OR2,.5,1.5,2.4),noms,chb],[RE.p_racine,RE.p_touffe],[pan(1.1),cail,bal,pgr,RE.champi,pan(.9)],1.8,.8)
    RE.galerie(GA('prise'),PRI_,r5,[cha,noms,chb,RE.m_racines,RE.m_champi('#187a70',1.9)],[RE.p_touffe,RE.p_racine,RE.p_pierre('#7f7f86')],[RE.champi,cail,pgr,RE.champi],1.8,3.)
    RE.galerie(GA('nids'),[pol(NID_,RY(NID_,30.)+1.6,30.),pol(NID_,RY(NID_,30.)+10.,30.)],r5,[noms,lambda m,R,r:RE.cerf_volant(m,R,1.7,.7,BLEU,LIN_,OR2),RE.m_racines,chb],[RE.p_touffe,RE.p_racine],[plu,cail,lambda m,p,r:(RE.nid(m,p,.42,r),RE.oeuf(m,p+up*.06,.6,'#b8d8d0')),pgr],1.9,.8)
    RE.galerie(GA('chantier'),[pol(BRE_,RY(BRE_,YC1)+.8,YC1),pol(BRE_,RY(BRE_,YC1)+10.6,YC1)],r5,[RE.m_fleche(),pw(De.affiche),RE.m_racines,RE.m_fleche('#d8762c'),cha,pw(De.outils)],[RE.p_racine,RE.p_touffe],[lambda m,p,r:RE.caisse(m,p,.4,.9),cail,lambda m,p,r:RE.tonneau(m,p,.9),cail,cl],1.9,.8)
    # l'ombre du gouffre : une peau simplifiée, rentrée dans la roche, qui ne sert qu'à porter ombre sur ce qui bouge
    v,f,_,_=marching_cubes(D[::2,::2,::2],2.2,spacing=(PAS*2,)*3);v=v+LO;u_,inv=np.unique(f,return_inverse=True);v=v[u_];f=inv.reshape(-1,3)
    v,f=fs.simplify(v.astype('f4'),f.astype('i4'),target_reduction=max(0.,1-9000/len(f)));v=v.astype(float);ha.MAILLES['ombre_canyon']=mo=FO.M();mo.add(v,normale(v),'#000000',FO.MAT,f)
STY={'CI17':dict(genre='camp',dens=.6),'CI2':dict(genre='oume',propre=1,dens=0.),'':dict(genre='oume',propre=1,dens=0.)}
ha.habiller('cite',terre,STY,extra)
# ------------------------------------------------------------------ la scène
S_PLUS=[f'[node name="Eau" type="MeshInstance3D" parent="."]\ntransform = {tr(0,EAU,0)}\nscript = ExtResource("eau")\ntaille = Vector2(24.6, 24.6)\ntrou = 5.7\nfond = Vector3(0.02, 0.24, 0.33)\nreflet = Vector3(0.20, 0.72, 0.74)\ndessin = true\n',
 f'[node name="Voliers" type="Node3D" parent="."]\ntransform = {tr(0,31,0)}\nscript = ExtResource("voliers")\n']
for i,(y,f,s_,q,c1,c2) in enumerate(((-6.5,.62,.44,31.,'0.88, 0.94, 0.96','0.56, 0.70, 0.79'),(13.6,.34,.52,31.,'0.94, 0.97, 0.98','0.76, 0.85, 0.90'))):
    S_PLUS.append(f'[node name="Brume{i+1}" type="MeshInstance3D" parent="."]\ntransform = {tr(0,y,0)}\nscript = ExtResource("brume")\nrayon = {q}\nforce = {f}\nseuil = {s_}\nclair = Vector3({c1})\ncreux = Vector3({c2})\n')
for i,(a,q_,y,q,fo) in enumerate(((262.,20.,0.,4.2,.07),(290.,17.,2.,3.4,.06),(230.,19.,4.,3.4,.06),(180.,12.,6.,3.,.05),(330.,16.,8.,3.2,.05))):
    p0=pol(a,q_,y);L=(56-y)/SOLEIL[1];p=p0+SOLEIL*L/2
    S_PLUS.append(f'[node name="Rai{i+1}" type="MeshInstance3D" parent="."]\ntransform = {tr3(base(SOLEIL),p)}\nscript = ExtResource("rai")\nrayon = {q}\nhauteur = {L:.1f}\nforce = {fo}\nteinte = Color(1, 0.95, 0.82, 1)\n')
for i,(x,y_,z,f,q,v) in enumerate(LAMPES):
    if v:S_PLUS.append(f'[node name="Lampe{i+1}" type="OmniLight3D" parent="."]\ntransform = {tr(x,y_,z)}\nlight_color = Color(1, 0.8, 0.5, 1)\nlight_energy = {1.1*f:.2f}\nomni_range = {q*1.5:.1f}\nomni_attenuation = 1.4\n')
EXT_PLUS=''.join(f'[ext_resource type="Script" path="res://scripts/{f}.gd" id="{i}"]\n' for i,f in(('chute','bloc_chute'),('toile','toile_tendue'),('brume','brume'),('terminal','terminal'),('battante','porte_battante'),('agrippe','agrippe'),('barriere','barriere'),('anneau','anneau')))
def ovale(n,x,z,rx,rz,y):S_PLUS.append(f'[node name="{n}" type="MeshInstance3D" parent="."]\ntransform = {tr(x,y,z)}\nscript = ExtResource("eau")\ntaille = Vector2({2.06*rx:.2f}, {2.06*rz:.2f})\nfond = Vector3(0.02, 0.24, 0.33)\nreflet = Vector3(0.20, 0.72, 0.74)\ndessin = true\n')
BAS_=[(0.,0.,11.4,11.4,EAU)]
for i,(a,r_,q) in enumerate(MARES):c=pol(a,r_);BAS_.append((c[0],c[2],q,q,EAU));ovale(f'Mare{i+1}',c[0],c[2],q*1.08,q*1.08,EAU)
for i,(x,z,rx,rz,y,pr) in enumerate(CUVES):BAS_.append((x,z,rx,rz,y-.35));ovale(f'Cuve{i+1}',x,z,rx,rz,y-.35)
BAS_.append((0.,0.,22.,22.,YP));ovale('Gouffre',0.,0.,23.5,23.5,YP)
RACINE='\nbassins = PackedFloat32Array('+', '.join('%.2f'%v for q in BAS_ for v in q)+')\nbassins_fond = 6.0\nfroid = 5.0\nvent = -17.0\nmines_attente = 160.0'
v3_=lambda n,c:f'shader_parameter/{n} = Vector3({c[0]}, {c[1]}, {c[2]})\n'
PALETTE=''.join(v3_(n,c) for n,c in dict(lampe_chaude=(1.,.79,.54),strate_a=(.70,.63,.50),strate_b=(.50,.55,.60),strate_c=(.42,.46,.50),strate_d=(.88,.80,.63),terre_a=(.56,.50,.40),terre_b=(.69,.62,.49),neuf_a=(.97,.89,.73),neuf_b=(.88,.78,.61),
    mousse_a=(.07,.25,.13),mousse_b=(.13,.37,.17),ombre_froide=(.10,.15,.24),ombre_chaude=(.50,.40,.25)).items())
REMPLACE=[('shader_parameter/eau = -100.0\n','shader_parameter/eau = -100.0\n'+PALETTE),('path="res://scripts/canyon.gd"','path="res://scripts/cite.gd"'),
 ('shader = ExtResource("sciel")\n','shader = ExtResource("sciel")\nshader_parameter/ETOILE = Vector3(%.4f, %.4f, %.4f)\n'%tuple(SOLEIL)),('fog_light_color = Color(0.66, 0.76, 0.8, 1)','fog_light_color = Color(0.74, 0.86, 0.92, 1)')]
NOM='Cite';EAU_=EAU;EAU=-100.          # pas de nappe générale : chaque bassin a la sienne
exec(open('outils/canyon_scene.py').read())
EAU=EAU_
# --- les parcours que le robot doit savoir faire (outils d'essai). « s » : il doit arriver posé à cette hauteur
W=lambda a,m_,y,s='s':marcher(a,m_,y)+([s] if s else [])
arc=lambda a0,a1,m_,y,n=9.:[W(a%360,m_,y) for a in np.arange(a0,a1,n if a1>a0 else -n)]
Pk=lambda k:[float(v) for v in pol(K_A(k),2.9,K_Y(k))]+['d'];Pr=lambda a,q,y:[float(v) for v in pol(a,q,y)]+['s']
def dans(n):q=MAI[n];return [float(v) for v in pol(q['a'],q['r'],q['y'])]+['s']
def cote(n,s,d=1.5,y=None):q=MAI[n];p=pol(q['a'],q['r'],q['y'] if y is None else y)+T_(q['a'])*s*(q['l']/2+d);return [float(v) for v in p]+['s']
def toit(n):q=MAI[n];return [float(v) for v in pol(q['a'],q['r']+(1.75 if q['dome'] else 0),q['haut'])]+['s']
def pied_(n,c):q=MAI[n];p=pol(q['a'],q['r']-q['p']/2+.9,q['y']+1.95)+T_(q['a'])*(1 if c=='g' else -1)*(q['l']/2+.85);return [float(v) for v in p]+['s']
fl=lambda q:[float(q[0]),float(q[1]+q[3]*.5),float(q[2]),'s'];mu=lambda a,m_,y:marcher(a,m_,y)+['m'];rid=lambda a,m_=4.3:Pr(a,RW(a)+m_,YE-(a-96.)/61.)[:3];mu_=lambda a,m_,y:Pr(a,RW(a)+m_,y)[:3]+['m']
ln=lambda a,t,y,d=19.75:[float(v) for v in pol(a,d,y)+T_(a)*t]
def gl(P):Q=trace_(P,5.);return [[float(v) for v in q]+['x'] for q in Q[1:]]
ROUTES={'passage_prise':[(57.,-10.9,-20.),[(56.,-11.,-28.,'s'),(56.3,-11.,-34.,'s')]],'passage_vide':[P0_(au_mur(128.,-.4,YN+.1)),[P0_(pol(VID_,qv+1.,YN))+('s',),P0_(pol(VID_,qv+5.,YN-.1))+('s',)]],'perchoir_grappin':[W(309.,-1.8,YA_+.1),[P0_(pc)+('h',)+P0_(ANN_C)]],'passage_nids':[Pr(85.5,RY(85.5,30.)-1.,30.1)[:3],[Pr(85.5,RY(85.5,30.)+7.6,30.)]],'toits_est':[W(0.,-1.6,YA_+.1),[W(4.,-1.6,YA_),cote('Toit3',-1),dans('Toit3'),cote('Toit3',1),cote('Toit4',-1),dans('Toit4'),cote('Toit4',1,3.),W(54.,-1.4,YA_)]],
 'toits_sud':[W(0.,-1.6,YA_+.1),[cote('Toit2',1),dans('Toit2'),cote('Toit2',-1,1.6),cote('Toit1',1),dans('Toit1'),cote('Toit1',-1,1.6),W(306.,-1.4,YA_)]],
 'sur_toit':[cote('Toit2',-1,3.2),[pied_('Toit2','d'),toit('Toit2')]],
 'course_vent':[W(56.,-1.4,YA_+.1),[W(62.,-2.4,YA_)]+[fl(SUSPENDUS[0])[:3]+['d'],mu(83.,-1.2,20.4),fl(SUSPENDUS[1]),mu(100.5,-1.2,19.),fl(SUSPENDUS[2]),W(111.,-1.2,YB_)]],
 'ateliers':[W(112.,-1.2,YB_+.1),[cote('Atelier1',-1,1.2),dans('Atelier1'),cote('Atelier1',1)]+arc(134,156,-1.2,YB_)+[cote('Atelier2',-1,1.),dans('Atelier2'),cote('Atelier2',1,.8)]],
 'fente':[list(DEPART),[[61.,YA_,.4],[55.2,YA_,.3,'g'],[54.4,YA_,.75],[43.6,YA_+1.,.75,'m'],[40.,YA_,-.3,'s'],W(0.,-1.4,YA_)]],
 'fente_retour':[[37.,YA_+.1,0.],[[41.,YA_,.7],[52.,YA_+1.,.75,'m'],[55.4,YA_,0.,'s'],[60.6,YA_,0.,'g'],[62.5,YA_,0.]]],
 'jardins':[Pr(181.,36.,18.6)[:3],[Pr(166.,36.8,18.5+1.1),Pr(166.,40.6,20.7),Pr(163.5,42.4,20.7+1.1),Pr(163.5,46.4,22.9),Pr(166.,48.,22.9+1.1),Pr(166.,52.,25.1),Pr(176.5,53.6,25.1+1.1),Pr(176.5,56.2,27.3),Pr(181.,56.6,27.3),dans('Jard2')]],
 'grande_rigole':[Pr(187.,46.8,23.)[:3],gl(RIG_)+[W(236.,-1.4,YC1)]],
 'sud_est':[W(283.,-1.6,YC1+.1),[fl(SUSPENDUS[3]),fl(SUSPENDUS[4]),W(304.5,-2.2,YA_)]],
 'toboggan':[W(252.5,-1.2,YC1+.1),[W(250.5,1.4,YC1),Pr(249.5,RW(250.)+3.9,YC1)]+gl(TISS[1:])+[W(199.5,-.2,YN)]],
 'rue_haute':[W(246.,-.2,YN+.1),arc(238,122,-.2,YN)],
 'chemin_des_toits':[W(244.,-.6,YN+.1),[W(247.,-1.6,YN),W(252.6,-3.1,YN),toit('Sud1'),cote('Tour2',-1,.9,4.4),dans('Tour2'),cote('Tour2',1,1.1,4.4),cote('Sud2h',-1,.7,4.4),dans('Sud2h'),cote('Sud2h',1,.7,4.4),toit('Sud3')[:3]+['d'],toit('Sud4')[:3]+['d']]],
 'rue_basse':[W(152.,.4,YM+.1),arc(158,328,.5,YM)],
 'maisons_basses':[cote('Bas2',-1,1.3),[dans('Bas2'),cote('Bas2',1),cote('Bas3',-1),dans('Bas3'),cote('Bas3',1)]],
 'saut_est':[W(326.,.2,YM+.1),[W(329.,-.8,YM),W(340.,-.8,YE),W(343.5,.4,YE)]],
 'quartier_est':[W(341.,.6,YE+.1),arc(349,458,.7,YE)],
 'galerie_rideau':[W(94.,.6,YE+.1),[W(97.,1.2,YE),rid(99.),rid(101.8),rid(111.8)+['s'],rid(114.5,4.4),mu_(133.,4.4,2.),rid(138.5)+['s'],rid(142.8),rid(150.5)+['g'],rid(155.)+['s'],W(156.,.4,YM)]],
 'trou_rideau':[Pr(126.,RW(126.)+3.9,-3.),[Pr(122.8,RW(121.)+4.3,-1.9),Pr(120.,RW(119.)+4.3,-.6),rid(114.)+['s']]],
 'deversoir':[W(40.,.6,YE+.1),[W(36.,.2,YE),Pr(36.,RW(36.)+2.,YE)[:3],Pr(36.,RW(36.)+7.2,YE)[:3]+['g'],[36.8,YE,-24.9],[48.,YE+1.,-25.3,'m'],[52.4,YE-.3,-24.4,'x']]+gl(DEV_[1:])+[[58.6,-11.,-7.]]],
 'trou_deversoir':[[45.,-1.6,-24.],[[40.4,-.5,-24.],[38.9,.65,-24.],[37.,YE,-24.,'s']]],
 'coulee_bassins':[[62.,-10.9,12.6],gl(BASS_)+[[31.,-20.,9.]]],
 'remise':[[63.,-10.9,9.],[Pr(341.,61.8,-11.)[:3],[float(v) for v in REMISE]]],
 'reserve':[Pr(127.,RW(127.)+4.,-2.9)[:3],[[float(v) for v in RESERVE_T]+['s']]],
 'grande_coulee':[W(321.,.4,YM+.1),[W(325.,1.4,YM)]+gl(COUL_)+[Pr(234.,RW(234.)+2.,-20.)]],
 'vis':[Pr(208.,RW(208.)+11.2,-20.)[:3],gl(VIS[2:])+[Pr(62.,19.4,YS)]],
 'anneau':[Pr(40.,19.2,YS+.1)[:3],[ln(6.5,7.2,YS),ln(6.5,-4.6,YS+1.)+['m'],Pr(343.,19.,YS-.6),ln(304.5,7.2,YS-.6),ln(304.5,-4.4,YS+.4)+['m'],Pr(281.,18.6,YS-1.2),Pr(268.,19.3,YS-1.2)[:3],[*[float(v) for v in NICHE],'g']]],
 'ile':[Pr(258.,18.6,YS-1.1)[:3],[Pr(251.,17.6,YS-1.2),Pr(240.,14.3,YS-2.4)[:3]+['d'],Pr(221.,12.,YS-3.8)[:3]+['d'],Pr(199.,10.,YS-5.3)[:3]+['d'],Pr(170.,8.7,YS-7.)[:3]+['d'],Pr(180.,3.6,YI)]],
 'berges':[Pr(264.,24.,-19.8)[:3],[Pr(264.,RW(264.)+3.,-20.)]+[Pr(a,RW(a)-1.6,-20.) for a in(252.,238.)]+[Pr(a,RW(a)+3.2,-20.) for a in(228.,214.)]+[Pr(203.,21.5,-20.),Pr(180.,20.5,-20.)]],
 'galerie_berges':[Pr(66.,24.,-19.8)[:3],[Pr(70.,RW(70.)+3.,-20.),Pr(70.,RW(70.)+10.3,-20.)]+[Pr(a,RW(a)+10.3,-20.) for a in(82.,94.,108.)]+[Pr(108.,RW(108.)+3.,-20.)]],
 'maison_sans_porte':[cote('Noyee',1,3.),[[float(v) for v in pol(MAI['Noyee']['a'],MAI['Noyee']['r'],-18.05)+T_(MAI['Noyee']['a'])*(MAI['Noyee']['l']/2+.75)]+['s'],[float(v) for v in nq+(0,-16.1,0)+T_(MAI['Noyee']['a'])*(MAI['Noyee']['l']/2-1.)]+['s'],[float(v) for v in nq+(0,-19.4,0)]+['d']]],
 'sortie_maison':[[float(v) for v in nq+(0,-19.8,0)],[[float(v) for v in nq+(0,-16.1,0)+T_(MAI['Noyee']['a'])*(MAI['Noyee']['l']/2-1.)]+['s']]],
 'entree_cascade':[Pr(133.,14.,-19.8)[:3],[Pr(133.,12.,EAU+.34)[:3]+['d'],Pr(133.,9.8,EAU+.34)[:3]+['d'],Pr(133.,7.3,EAU+.34)[:3]+['d'],Pk(0),Pk(1),Pk(2)]],
 'spirale':[Pk(0)[:3],[Pk(k) for k in range(1,33)]],
 'pont_est':[Pk(16)[:3],[Pr(45.,8.,YE),Pr(45.,20.,YE),W(45.,-1.,YE)]],
 'pont_ouest':[W(231.,-.2,YN+.1),[Pr(231.,20.,YN),Pr(231.,8.,YN),Pk(19)]],
 'pont_haut':[W(317.,-1.4,YA_+.1),[Pr(317.,20.,YA_),Pr(317.,8.,YA_),Pk(32)]],
 'pont_casse':[W(193.,-1.2,YB_+.1),[Pr(193.,18.2,YB_),Pr(193.,11.8,YB_),Pk(30)]],
 'tour':[toit('Sud1'),[cote('Tour2',-1,.9,4.4),dans('Tour2'),cote('Tour2',1,1.1,4.4)]]}
ROUTES={k:[v[0][:3],v[1]] for k,v in ROUTES.items()}
json.dump(ROUTES,open('/tmp/cite_routes.json','w'))
json.dump(dict(cheminee=[float(v) for v in pol(CHEM,RC_,YE)],haut=YA_,roses=[[float(v) for v in p] for a,p in TR],hb=YB_,tour={n:MAI[n]['haut'] for n in('Tour2','Tour3')}),open('/tmp/cite_reperes.json','w'))
print('reperes cite : rues',YA_,YB_,YC1,YN,YM,YE,'arrivée',DEPART)
