# suite de bassins.py : ce qui est construit (blocs habillés par outils/habillage.py), puis la scène
import re,blocs as BL,habillage as ha,mises_en_scene as mi,formes as FO
O=BL.O;B=BL.B;tr=BL.tr;PALE,DORE,SOMBRE,COQUE,ROUILLE,FERME=BL.PALE,BL.DORE,BL.SOMBRE,BL.COQUE,BL.ROUILLE,BL.FERME
BL.sol=sol_;rr=np.random.default_rng(12)
def terre(x,z):return float(sol_(float(x),float(z)))
def noeud(g,n,x,y,z,script,plus):O.append(f'[node name="{n}" type="Node3D" parent="{g}"]\ntransform = {tr(x,y,z)}\nscript = ExtResource("{script}")\n{plus}\n')
def le_long(pts,pas):
    pts=np.array(pts,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    for d in np.arange(0,L[-1],pas):
        i=min(np.searchsorted(L,d,'right')-1,len(pts)-2);t=(d-L[i])/(L[i+1]-L[i]);p=pts[i]*(1-t)+pts[i+1]*t;u=pts[i+1]-pts[i];yield p[0],p[1],math.atan2(-u[1],u[0])
zp=lambda x:float(ZP(x));ya=lambda x:float(rampe(x))+.6
DEPART=(15.6,YA+.15,ZB+LB/2);PIED=(xb-1.6,15.75,ZB+LB/2)
# --- l'escalier des Bassins : le tunnel, le palier, la volée
g=BL.groupe('BA1_Escalier')
for x0,x1,y in ESCALIER:B(g,'Marche',(min(x0,x1),max(x0,x1)),(y-1.8,y),(ZB,ZB+LB),PALE)
B(g,'Palier',(XH,XH+5.),(YA-1.6,YA+.02),(ZB,ZB+LB),PALE);B(g,'LisereDore',(XH-.12,XH+.02),(YA+.02,YA+.06),(ZB,ZB+LB),DORE)
for z0,z1 in((ZB-1.4,ZB-.6),(ZB+LB-.6,ZB+LB+.2)):B(g,'Jambage',(19.2,20.4),(YA-.3,YA+3.2),(z0,z1),PALE)
B(g,'Linteau',(19.2,20.4),(YA+2.9,YA+3.7),(ZB-1.4,ZB+LB+.2),PALE)
noeud(g,'VersLesTerrasses',25.5,YA+1.8,ZB+LB/2-.6,'passage','taille = Vector3(2.4, 4.4, 5.6)\nvers = "terrasses"\ncode = "te2"\nentree = "bassins"')
O.append(f'[node name="Arrivee_terrasses" type="Marker3D" parent="."]\ntransform = {tr(*DEPART)}\nmetadata/lacet = 1.5708\n')
BL.panneau(g,XH+2.,YA+.6,ZB+.6,'Le fond du gouffre. La rivière des Terrasses tombait ici. Elle s\'est arrêtée en l\'air.',6)
# --- le sanctuaire : le filet d'or part du pied de l'escalier, longe le premier bassin et passe derrière la chute
g=BL.groupe('BA2_Sanctuaire')
for k,(x,z,a) in enumerate(le_long([(PIED[0],PIED[2]),(xb-2.2,14.4),(0.,14.2),(10.,13.6),(15.6,9.6),(18.,4.),(25.4,0.)],2.2)):
    y=max(terre(x,z),15.6 if x>13.2 and abs(z)<10 else -99);B(g,'Voyant',(x-1.16,x+1.16),(y-.2,y+.04),(z-.045,z+.045),DORE,a)
    if k%5==2:B(g,'Voyant',(x-.2,x+.2),(y-.2,y+.045),(z-.2,z+.2),DORE,.785)
XS=28.
for s in(-1,1):B(g,'Jambage',(XS-.9,XS+.9),(15.3,21.2),(min(s*2.3,s*3.9),max(s*2.3,s*3.9)),PALE);B(g,'Statue',(23.2,24.8),(15.6,18.9),(s*5.6-.8,s*5.6+.8),PALE)
B(g,'Linteau',(XS-.9,XS+.9),(20.6,22.2),(-3.9,3.9),PALE)
# la porte bat trop vite : il faut le Frein pour la ralentir (scripts/porte_battante.gd). Derrière, le couloir du sanctuaire
O.append(f'[node name="PorteQuiBat" type="AnimatableBody3D" parent="{g}"]\ntransform = {tr(XS,15.55+2.55,0.)}\nscript = ExtResource("battante")\ntaille = Vector3(0.7, 5.1, 4.6)\nhauteur = 5.0\n')
noeud(g,'VersLeSanctuaire',33.6,18.,0.,'passage','taille = Vector3(2.4, 4.6, 4.8)\nvers = "sanctuaire"\ncode = "sa1"\nentree = "bassins"')
O.append(f'[node name="Arrivee_sanctuaire" type="Marker3D" parent="."]\ntransform = {tr(XS-4.5,15.7,0.)}\nmetadata/lacet = 1.5708\n')
for x,z,h in((18.6,7.4,4.6),(18.6,-7.4,3.),(22.6,7.,5.2),(22.6,-7.,5.2)):B(g,'Colonne',(x-.45,x+.45),(15.2,15.6+h),(z-.45,z+.45),PALE)
BL.panneau(g,XS-4.,16.2,0.,'La porte du sanctuaire. Les pirates creusent la montagne pour l\'atteindre : elle était là, derrière la chute. Elle bat si vite qu\'on ne voit qu\'un tremblement.',6)
# --- l'allée des Oumé, sur la berge nord : une volée de six marches à chaque étage, des dalles entre deux
g=BL.groupe('BA3_Allee')
for k,a in enumerate(RX):
    for i in range(6):x1=a+3.-i;B(g,'Marche',(x1-1,x1),(15.-3*k+.6-.5*i-1.7,15.-3*k+.6-.5*i),(zp(x1-.5)-1.7,zp(x1-.5)+1.7),PALE)
    B(g,'LisereDore',(a+2.9,a+3.04),(15.-3*k+.6,15.-3*k+.64),(zp(a+3.)-1.7,zp(a+3.)+1.7),DORE)
for k,(x,z,a) in enumerate(le_long([(x,zp(x)) for x in np.arange(10.,-141.,-3.)],2.7)):
    if rr.random()<.22 or any(abs(x-a_)<4.6 for a_ in RX):continue
    x+=rr.uniform(-.25,.25);z+=rr.uniform(-.3,.3);y=ya(x);B(g,'Dalle',(x-1.05,x+1.05),(y-.3,y+.07),(z-.75,z+.75),PALE,a+rr.uniform(-.15,.15))
    if k%3==0:B(g,'LisereDore',(x-.8,x+.8),(y+.07,y+.11),(z-.07,z+.07),DORE,a)
for x,h in((4.,4.8),(-20.,2.2),(-29.,5.4),(-49.,3.2),(-62.,5.),(-81.,1.8),(-101.,5.6),(-128.,3.4)):z=zp(x)-2.7;y=terre(x,z);B(g,'Colonne',(x-.45,x+.45),(y-.5,y+h),(z-.45,z+.45),PALE)
for x in(-24.,-66.,-120.):z=zp(x)-2.5;y=terre(x,z);B(g,'Banc',(x-1.3,x+1.3),(y-.2,y+.46),(z-.35,z+.35),PALE)
x=-139.;B(g,'Statue',(x-.8,x+.8),(ya(x),ya(x)+3.3),(zp(x)-.8,zp(x)+.8),PALE)
BL.panneau(g,-45.,ya(-45.)+.6,zp(-45.)+1.,'Le trop-plein de chaque bassin tombait dans le suivant. Il pend encore, figé.',5)
# --- le ponton des plongeurs de la Main Noire, sur le grand bassin
g=BL.groupe('BA4_Ponton');PX,PZ=-110.,-16.2;YPL=.58
B(g,'Passerelle',(PX-.8,PX+.8),(YPL-.16,YPL),(-30.2,-19.4),ROUILLE);B(g,'Plancher',(PX-4.,PX+4.),(YPL-.16,YPL),(-19.4,-13.),ROUILLE)
for x in(PX-3.7,PX+3.7):
    for z in(-19.1,-13.3):B(g,'Pylone',(x-.25,x+.25),(terre(x,z)-.6,YPL-.16),(z-.25,z+.25),SOMBRE)
B(g,'Caisse',(PX-3.6,PX-2.4),(YPL,YPL+1.2),(-18.9,-17.7),COQUE);B(g,'Caisse',(PX+2.3,PX+3.5),(YPL,YPL+1.),(-14.4,-13.2),COQUE);B(g,'Caisse',(PX-3.4,PX-2.4),(YPL+1.2,YPL+2.),(-18.8,-17.8),COQUE)
BL.panneau(g,PX,YPL+.7,-21.,'Le ponton des plongeurs de la Main Noire. Ils cherchaient un passage au fond. Leur cloche y est restée.',6)
# --- la prise d'eau, dans la paroi sud
g=BL.groupe('BA5_PriseDEau');zw=paroi(XE,3.,1);ye=terre(XE,zw-3.)
B(g,'Cadre',(XE-3.6,XE+3.6),(ye-.5,ye+6.4),(zw-1.,zw+.9),PALE);B(g,'VanneDeLaPrise',(XE-2.6,XE+2.6),(ye-.2,ye+5.2),(zw-1.3,zw-1.),FERME)
BL.panneau(g,XE,ye+.7,zw-5.,'La prise d\'eau. Derrière, le courant qui nourrit l\'aqueduc des Dunes : trop fort pour passer. Cette zone reste à construire.',6)
# --- le kiosque englouti, au fond du grand bassin
g=BL.groupe('BA6_Kiosque');KX,KZ=-121.,6.;yk=terre(KX,KZ)
for sx in(-1.7,1.7):
    for sz in(-1.7,1.7):B(g,'Colonne',(KX+sx-.35,KX+sx+.35),(yk-.3,yk+2.9),(KZ+sz-.35,KZ+sz+.35),PALE)
B(g,'Dalle',(KX-2.3,KX+2.3),(yk+2.9,yk+3.3),(KZ-2.3,KZ+2.3),PALE)
BL.panneau(g,-113.,yk+.6,-3.,'Le siphon. Il descend vers les Forges. Fermé pour l\'instant.',4)
# --- la remise des teinturiers
g=BL.groupe('BA7_Remise')
for s in(-1,1):B(g,'Jambage',(min(XR+s*1.1,XR+s*1.6),max(XR+s*1.1,XR+s*1.6)),(YR-.2,YR+2.5),(ZR-.35,ZR+.4),PALE)
B(g,'Linteau',(XR-1.6,XR+1.6),(YR+2.5,YR+3.),(ZR-.35,ZR+.4),PALE)
# --- salles, objets
O.append('[node name="Salles" type="Node3D" parent="."]\n')
BL.salle('ba3b','Le kiosque englouti',(KX-3.2,KX+3.2),(yk-.6,yk+3.4),(KZ-3.2,KZ+3.2),(KX,yk+.1,KZ),0.,-11.6,secret=True)
BL.salle('ba2b','La remise des teinturiers',(XR-3.6,XR+3.6),(YR-.4,YR+4.2),(ZR+.2,ZR+7.6),(XR,YR+.1,ZR+3.),0.,-11.6,secret=True)
BL.salle('ba3','Le grand bassin',(-162,-95),(-12,40),(-62,62),(-103.,ya(-103.)+.1,zp(-103.)),1.57,-11.6,'Les plongeurs ont laissé leur ponton')
BL.salle('ba2','Les bassins en étages',(-95,-13),(-12,44),(-62,62),(-20.,ya(-20.)+.1,zp(-20.)),1.57,-11.6,'Descends par l\'allée du nord')
BL.salle('ba1','Le bassin de la chute',(-162,42),(-12,86),(-62,62),PIED,-1.57,-11.6,'Suis le filet d\'or')
O.append('[node name="Objets" type="Node3D" parent="."]\n')
BL.objet('DoublureEtanche',PX+.6,YPL+.05,PZ,16,'Doublure étanche des plongeurs : l\'eau glacée ne te chasse plus. Tu peux rester au fond des bassins.')
BL.objet('ReserveKiosque',KX,yk+.1,KZ,0,'Réserve d\'énergie : 20 points de plus, pour toujours.')
BL.objet('EclatRemise',XR,YR+.1,ZR+4.8,6,'Éclat de mémoire oumé.')
O.append('[node name="Pirates" type="Node3D" parent="."]\n')
# --- habillage
def extra(ch):
    r=np.random.default_rng(4);m=ha.MAILLES.setdefault('grand_ponton',FO.M());import details as De
    R_=lambda x,y_,z,a=0.:(np.array([x,y_,z],float),np.array([math.cos(a),0,-math.sin(a)]),np.array([0,1.,0]),np.array([math.sin(a),0,math.cos(a)]))
    # le ponton : un mât et son étendard, le touret, le câble et le tuyau d'air qui plongent, et la cloche restée au fond
    mi.mat(m,(PX+3.6,YPL,-18.9),(PX+3.6,YPL+4.6,-18.9));mi.banniere(m,(PX+2.7,YPL+4.4,-18.9),(1.,0,0),1.5,2.2,ha.BLEUN,r)
    mi.touret(m,PX-1.2,YPL,PZ+1.6,.4,.6,.7,r);yb=terre(PX-1.,PZ+4.6)
    FO.tube(m,FO.pend((PX-1.2,YPL+.6,PZ+1.6),(PX-1.,yb+2.3,PZ+4.6),.3,8),.05,ha.NOIR,FO.MAT,5);FO.tube(m,FO.pend((PX+1.5,YPL+.3,PZ+2.),(PX-.4,yb+1.6,PZ+5.),1.,10),.07,ha.ORANGE,FO.MAT,5)
    FO.tour(m,mi.SOL(PX-1.,yb,PZ+4.6),0,0,[(1.15,.25),(1.25,1.5),(.95,2.1),(.35,2.35)],'#4f6078',FO.PEINT,12);FO.anneau(m,mi.SOL(PX-1.,yb+1.5,PZ+4.6),0,0,1.25,1.33,.12,ha.ORANGE,FO.PEINT,12)
    for x,z,f in((PX+1.4,PZ-1.6,De.bidons),(PX-2.6,PZ+2.,De.caissettes),(PX+2.6,PZ+.8,De.bidons)):f(m,R_(x,YPL,z,r.uniform(0,6)),None,r,{})
    for x,z,f in((PX+3.,-29.,De.bidons),(PX-3.4,-30.,De.caissettes),(PX+5.5,-31.,De.caissettes)):f(m,R_(x,terre(x,z)+.02,z,r.uniform(0,6)),None,r,{})
    # le siphon : un grand anneau de pierre au fond du grand bassin
    Rr=mi.SOL(-113.,terre(-113.,-6.)+.05,-6.);FO.anneau(m,Rr,0,0,1.6,2.1,.25,'#cfc5b2',FO.PIERRE,18);FO.anneau(m,Rr,0,0,1.45,1.6,.3,'#e0a83c',FO.PIERRE,18);FO.disque(m,Rr,0,0,1.45,'#232a36',FO.MAT,18,.1)
    # des jarres : dans la remise, sous le kiosque, le long de l'allée
    for a_,x,z in((0.,XR-1.6,ZR+2.),(2.,XR+1.4,ZR+5.2),(4.,XR-1.2,ZR+5.6)):De.amphores(m,R_(x,YR,z,a_),None,r,{})
    De.amphores(m,R_(KX+1.,yk,KZ-.9,1.),None,r,{})
    for x in(-6.,-40.,-70.,-88.,-132.):De.amphores(m,R_(x,terre(x,zp(x)-2.6)+.02,zp(x)-2.6,r.uniform(0,6)),None,r,{})
    # de grands cercles gravés : autour de la porte du sanctuaire, et sur la paroi nord le long de l'allée
    mc=ha.MAILLES.setdefault('grand_cercles',FO.M())
    Rr=mi.SOL(21.4,15.64,0.);FO.anneau(mc,Rr,0,0,2.3,2.6,.05,'#cfc5b2',FO.PIERRE,26);FO.anneau(mc,Rr,0,0,2.1,2.3,.06,'#e0a83c',FO.LUEUR,26);FO.anneau(mc,Rr,0,0,.8,1.,.05,'#e0a83c',FO.LUEUR,16)     # devant la porte, un grand cercle d'or dans le sol
    for a_,x,z in((1.,17.6,-6.),(3.,25.,6.6),(5.,25.4,-6.4)):De.amphores(m,R_(x,15.6,z,a_),None,r,{})
    def cercle(Rr,q):
        FO.anneau(mc,Rr,0,0,q*.86,q,.10,'#cfc5b2',FO.PIERRE,22);FO.anneau(mc,Rr,0,0,q*.80,q*.84,.12,'#e0a83c',FO.LUEUR,22);FO.anneau(mc,Rr,0,0,q*.30,q*.42,.10,'#cfc5b2',FO.PIERRE,14);FO.disque(mc,Rr,0,0,q*.12,'#e0a83c',FO.LUEUR,10,.1)
        for a_ in np.arange(0,6.2,6.283/6):FO.bloc(mc,FO.pt(Rr,math.cos(a_)*q*.62,math.sin(a_)*q*.62,.05),(Rr[1],Rr[2],Rr[3]),(q*.05,q*.05,.05),'#cfc5b2',FO.PIERRE,.02)
    for z,yq,q in((-3.1,18.6,.62),(3.1,18.6,.62),(0.,21.4,.7)):
        n=np.array([-1.,0,0]);u=np.array([0,0,1.]);cercle((np.array([XS-.96,yq,z]),u,np.cross(n,u),n),q)
    for x,dy,q in((-8.,5.,1.3),(-26.,6.4,1.6),(-47.,4.6,1.2),(-68.,6.,1.5),(-90.,5.2,1.3),(-112.,7.,1.8),(-134.,5.,1.3)):
        yq=ya(x)+dy;zq=paroi(x,yq,-1);zh=paroi(x,yq+q*.8,-1);zb_=paroi(x,yq-q*.8,-1);n=FO.unit((0,-(zh-zb_),q*1.6));u=np.array([1.,0,0]);cercle((np.array([x,yq,zq])+n*.38,u,np.cross(n,u),n),q)
    # une grande bête est venue mourir sur la berge sud
    m2=ha.MAILLES.setdefault('grand_os',FO.M());p=(-47.,terre(-47.,15.5)-.5,15.5);mi.cotes(m2,p,.4,6,r,1.5,1.05);mi.crane(m2,(p[0]+5.4,terre(p[0]+5.4,p[2]+1.6)+.1,p[2]+1.6),.3,1.2,r)
    # l'ombre du gouffre : une peau simplifiée, rentrée dans la roche, qui ne sert qu'à porter ombre sur ce qui bouge
    v,f,_,_=marching_cubes(D,2.2,spacing=(PAS,)*3);v=v+LO;loin=(lit(mur0,v)>14)&(v[:,1]>40);f=f[~loin[f].all(1)];u_,inv=np.unique(f,return_inverse=True);v=v[u_];f=inv.reshape(-1,3)
    v,f=fs.simplify(v.astype('f4'),f.astype('i4'),target_reduction=max(0.,1-6000/len(f)));v=v.astype(float);ha.MAILLES['ombre_canyon']=mo=FO.M();mo.add(v,normale(v),'#000000',FO.MAT,f)
STY={'BA1':dict(genre='oume',propre=1,dens=.3),'BA3':dict(genre='oume',propre=1,dens=.5),'BA4':dict(genre='camp',dens=1.3),'':dict(genre='oume',propre=1,dens=.8)}
ha.habiller('bassins',terre,STY,extra)
# ------------------------------------------------------------------ la scène
S_PLUS=[f'[node name="Voliers" type="Node3D" parent="."]\ntransform = {tr(-60,50,0)}\nscript = ExtResource("voliers")\n']
for k,(cx,cz,rx,rz,L,d) in enumerate(BASSINS):
    S_PLUS.append(f'[node name="Bassin{k+1}" type="MeshInstance3D" parent="."]\ntransform = {tr(cx,L,cz)}\nscript = ExtResource("eau")\ntaille = Vector2({2.06*rx:.2f}, {2.06*rz:.2f})\nfond = Vector3(0.03, 0.36, 0.44)\nreflet = Vector3(0.30, 0.78, 0.76)\ndessin = true\n')
for i,(x,z,q,fo) in enumerate(((1.5,-2.,5.,.07),(-24.,3.,3.6,.06),(-45.,-3.,3.6,.06),(-65.,4.,3.4,.06),(-85.,-2.,3.2,.06),(-118.,6.,6.,.07),(-106.,-14.,3.,.06))):
    L=(80-terre(x,z))/SOLEIL[1];p=np.array([x,terre(x,z),z])+SOLEIL*L/2
    S_PLUS.append(f'[node name="Rai{i+1}" type="MeshInstance3D" parent="."]\ntransform = {tr3(base(SOLEIL),p)}\nscript = ExtResource("rai")\nrayon = {q}\nhauteur = {L:.1f}\nforce = {fo}\nteinte = Color(1, 0.9, 0.66, 1)\n')
# les bassins du haut ont chacun leur niveau ; le grand bassin est au niveau de la zone. Et l'eau est froide : cinq secondes sans doublure
EXT_PLUS='[ext_resource type="Script" path="res://scripts/porte_battante.gd" id="battante"]\n'
RACINE='\nbassins = PackedFloat32Array('+', '.join(f'{v:.3f}' for cx,cz,rx,rz,L,d in BASSINS[:5] for v in(cx,cz,rx*.985,rz*.985,L))+')\nfroid = 5.0'
NOM='Bassins'
exec(open('outils/canyon_scene.py').read())
# --- les parcours que le robot doit savoir faire (outils d'essai)
al=lambda x,s='':[x,ya(x),zp(x)]+([s] if s else [])
json.dump({'descente':[list(DEPART),[[XH-.5,YA,ZB+LB/2,'s'],[xb+.6,16.,ZB+LB/2,'s'],list(PIED)]],
 'sanctuaire':[list(PIED),[[xb-2.2,0,14.4],[0.,0,14.2],[10.,0,13.6],[15.6,15.6,9.6,'s'],[18.,15.6,4.,'s'],[24.5,15.6,0.,'s']]],
 'allee':[[18.,15.7,-4.],[[15.5,15.6,-9.5,'s'],[9.,0,zp(9.)]]+[al(x) for x in np.arange(4.,-104.,-5.)]],
 'ponton':[al(-103.),[[PX,0,-30.5],[PX,YPL,-27.,'s'],[PX,YPL,-20.,'s'],[PX+.6,YPL,PZ,'s']]],
 'remontee':[al(-100.),[al(x) for x in np.arange(-96.,9.,4.)]],
 'rive_sud':[list(PIED),[[x,0,float(ZS(x))-6.5] for x in np.arange(-14.,-100.,-6.)]+[[-104.,0,30.],[XE,0,zw-5.]]],
 'remise':[[XR-4.,YR+.3,ZR-9.],[[XR,0,ZR-5.2],[XR,YR,ZR-1.,'s'],[XR,YR,ZR+3.,'s']]]},open('/tmp/bassins_routes.json','w'))
json.dump(dict(kiosque=[KX,yk,KZ],ponton=[PX,YPL,PZ],pied=list(PIED),bassins=[list(b_) for b_ in BASSINS]),open('/tmp/bassins_reperes.json','w'))
print('reperes ZR %.1f zw %.1f yk %.1f'%(ZR,zw,yk))
