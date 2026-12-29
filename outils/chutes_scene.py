# suite de chutes.py : ce qui est construit (blocs habillés par outils/habillage.py), puis la scène
import re,blocs as BL,habillage as ha,mises_en_scene as mi,formes as FO
O=BL.O;B=BL.B;tr=BL.tr;PALE,DORE,SOMBRE,COQUE,ROUILLE,FERME=BL.PALE,BL.DORE,BL.SOMBRE,BL.COQUE,BL.ROUILLE,BL.FERME
BL.sol=sol_
def terre(x,z):return 14. if abs(x+84)<12 and z>ZF-.6 else float(sol_(np.array(float(x)),np.array(float(z))))
DEPART=(12.,terre(12.,ZC(12.))+.2,float(ZC(12.)))
# --- la porte de l'est : on vient de l'arène
g=BL.groupe('CH1_PorteDeLArene');zc=float(ZC(20.5));y0=terre(20.5,zc)
for s in(-1,1):B(g,'Jambage',(19.5,21.7),(y0-2,y0+6),(min(zc+s*2.2,zc+s*5.6),max(zc+s*2.2,zc+s*5.6)),PALE)
B(g,'Linteau',(19.5,21.7),(y0+4.6,y0+7.6),(zc-5.6,zc+5.6),PALE)
for i in range(8):B(g,'Marche',(21.6+i*1.15,22.75+i*1.15),(y0-1.2,y0+.5*(i+1)),(zc-2.3,zc+2.3),PALE)
B(g,'LisereDore',(21.6,21.75),(y0+.5,y0+.54),(zc-2.3,zc+2.3),DORE)
O.append(f'[node name="VersLArene" type="Node3D" parent="{g}"]\ntransform = {tr(27.2,y0+4.2,zc)}\nscript = ExtResource("passage")\ntaille = Vector3(2.4, 9, 6)\nvers = "arene"\ncode = "ar1"\nentree = "chutes"\n')
O.append(f'[node name="Arrivee" type="Marker3D" parent="."]\ntransform = {tr(16.5,terre(16.5,float(ZC(16.5)))+.15,float(ZC(16.5)))}\n')
# --- la corniche des séchoirs
g=BL.groupe('CH3_Sechoirs');B(g,'Dalle',(-95.2,-72.8),(13.6,14.06),(ZF+.3,max(ZD-.3,ZF+3.4)),PALE);B(g,'LisereDore',(-78.4,-74.6),(14.06,14.1),(ZF+.5,ZF+.78),DORE)
for x in(-89.6,-79.):B(g,'Banc',(x-1.3,x+1.3),(14.06,14.52),(ZD-1.5,ZD-.75),PALE)
B(g,'Stele',(-85.,-84.),(14.06,16.3),(ZD-1.2,ZD-.7),PALE)
BL.panneau(g,-84.5,14.6,ZD-2.2,'Les Oumé faisaient sécher ici ce qu\'ils tissaient. Ils sont partis sans rien décrocher.',4)
# --- le chantier des pirates, au pied de la paroi sud
g=BL.groupe('CH4_Chantier');zw=min(paroi(x,4.) for x in(-117,-111,-105));y0=CHANTIER[4];ZW=zw;YC=y0
for k,(a,b,h) in enumerate(((-117.2,-104.8,2.1),(-114.4,-105.6,4.7),(-112.,-106.8,7.3))):B(g,'Plancher',(a,b),(y0+h-.22,y0+h),(zw-3.7,zw-.5),ROUILLE)
for x,h in((-117.,2.1),(-111.,7.3),(-105.,7.3),(-114.2,4.7)):
    for z in(zw-3.45,zw-.75):B(g,'Pylone',(x-.25,x+.25),(y0-2.5,y0+h-.22),(z-.25,z+.25),SOMBRE)
yc=terre(-103.3,zw-2.4);B(g,'Caisse',(-103.9,-102.7),(yc-.3,yc+1.1),(zw-3.,zw-1.8),COQUE);B(g,'Caisse',(-116.6,-115.4),(y0+2.1,y0+3.4),(zw-2.,zw-.8),COQUE);B(g,'Caisse',(-107.4,-106.2),(y0+4.7,y0+6.),(zw-2.,zw-.8),COQUE)
yc=terre(-98.5,zw-4.6);B(g,'Conteneur',(-101.,-96.),(yc-.4,yc+2.2),(zw-5.8,zw-3.4),COQUE);BL.barricade(g,-110.5,zw-7.5,2.6,False,terre(-110.5,zw-7.5)-.1)
BL.panneau(g,-110,y0+1.,zw-6,'Un chantier de la Main Noire. Ils minent la paroi pour atteindre quelque chose.',5)
# --- la porte de l'ouest, vers les terrasses
g=BL.groupe('CH5_PorteDesTerrasses');zc=float(ZG(-146.))
for s in(-1,1):B(g,'Jambage',(-147.3,-145.1),(-5,7.2),(min(zc+s*2.6,zc+s*7.),max(zc+s*2.6,zc+s*7.)),PALE)
B(g,'Linteau',(-147.3,-145.1),(5.2,8.6),(zc-7.,zc+7.),PALE);B(g,'PorteDesTerrasses',(-146.6,-145.8),(-4,5.2),(zc-2.6,zc+2.6),FERME)
BL.panneau(g,-141,-1.,zc,'La porte des Terrasses est fermée. La suite des Chutes reste à construire.',5)
# --- l'ancien chemin des Oumé : des dalles claires dans le sable, puis des pas dans la rivière, jusqu'à la porte de l'ouest
g=BL.groupe('CH2_CheminOume');rr=np.random.default_rng(12)
def le_long(pts,pas):
    pts=np.array(pts,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    for d in np.arange(0,L[-1],pas):
        i=min(np.searchsorted(L,d,'right')-1,len(pts)-2);t=(d-L[i])/(L[i+1]-L[i]);p=pts[i]*(1-t)+pts[i+1]*t;u=pts[i+1]-pts[i];yield p[0],p[1],math.atan2(-u[1],u[0])
for k,(x,z,a) in enumerate(le_long([(-58.,4.),(-68,3.),(-80,7.5),(-92,9.),(-103,5.)],2.7)):
    if rr.random()<.22:continue
    x+=rr.uniform(-.3,.3);z+=rr.uniform(-.3,.3);y=terre(x,z);B(g,'Dalle',(x-1.05,x+1.05),(y-.3,y+.07),(z-.75,z+.75),PALE,a+rr.uniform(-.15,.15))
    if k%3==0:B(g,'LisereDore',(x-.8,x+.8),(y+.07,y+.11),(z-.07,z+.07),DORE,a)
for k,(x,z,a) in enumerate(le_long([(-106.,6.5)]+RIVIERE[2:6],3.1)):
    if x<-143:break
    B(g,'Pas',(x-.75,x+.75),(EAU-1.2,EAU+.28),(z-.65,z+.65),PALE,a+rr.uniform(-.3,.3))
for x,z,h in((-62.,-1.5,5.2),(-78,12.5,3.1),(-96,13.,5.6),(-74,2.,1.6)):y=terre(x,z);B(g,'Colonne',(x-.45,x+.45),(y-.4,y+h),(z-.45,z+.45),PALE)
# dans le défilé, un filet d'or incrusté dans le sol : il luit encore, et il montre la route
for k,x in enumerate(np.arange(15.,-56.,-2.2)):
    if k%7==5:continue
    z=float(ZC(max(x,-47.)));z2_=float(ZC(max(x-1.,-47.)));y=terre(x,z);B(g,'Voyant',(x-1.16,x+1.16),(y-.2,y+.04),(z-.045,z+.045),DORE,math.atan2(-(z2_-z),-1.))
    if k%7==2:B(g,'Voyant',(x-.2,x+.2),(y-.2,y+.045),(z-.2,z+.2),DORE,.785)
# --- salles, objets
O.append('[node name="Salles" type="Node3D" parent="."]\n')
BL.salle('ch1b','Derrière la chute',(-109,-97.5),(-4,3),(CHZ-13.5,CHZ-4.5),(CACHE[0],CACHE[1],CACHE[2]),0.,-9.,secret=True)
BL.salle('ch1c','Corniche des séchoirs',(-96.5,-71.5),(13.5,21),(ZF-.5,ZD+1.5),(-84.,14.1,ZF+2.),0.,-9.,secret=True)
BL.salle('ch1','Défilé de l\'ouest',(-162,32),(-9,72),(-66,64),DEPART,1.57,-9.,'Traverse le canyon vers l\'ouest')
O.append('[node name="Objets" type="Node3D" parent="."]\n');BL.objet('ReserveChute',CACHE[0],CACHE[1],CACHE[2],0,'Réserve d\'énergie : 20 points de plus, pour toujours.')
O.append('[node name="Pirates" type="Node3D" parent="."]\n')
# les dynamiteurs : un qui fait sa ronde, un au pied de la paroi, deux près du conteneur, et un drone au-dessus de l'échafaudage
YP=CHANTIER[4]+.1
def poste(n,x,y,z,k,**o):
    t=f'[node name="{n}" type="Marker3D" parent="Pirates"]\ntransform = {tr(x,y,z,o.get("yaw",0))}\nscript = ExtResource("apparition")\nsalle = "ch1"\ngenre = "{k}"\n'
    if 'ronde' in o:t+='ronde = PackedVector3Array('+', '.join(f'{a}, {YP}, {b}' for a,b in o['ronde'])+')\n'
    if 'fixe' in o:t+='fixe = true\n'
    if 'qui' in o:t+=f'caractere = "{o["qui"]}"\n'
    if 'fait' in o:t+=f'activite = "{o["fait"]}"\n'
    t+=f'prevenir = Vector3(-109, {YP}, 21)\n';O.append(t)
poste('Rodeur1',-100.,YP,18.,'rodeur',qui='gars',ronde=[(-100,18),(-118,17.5),(-119,25.5),(-101,25)])
poste('Rodeur2',-113.2,YP,ZW-4.6,'rodeur',yaw=3.14,qui='dur',fait='repare')
poste('Rodeur3',-99.2,YP,ZW-8.4,'rodeur',yaw=1.1,qui='meneur',fait='bras_croises')
poste('Rodeur4',-101.,YP,ZW-9.6,'rodeur',yaw=-2.,qui='bleu',fait='assis')
poste('Guetteur1',-109.5,YC+10.5,ZW-5.5,'guetteur')
# --- habillage
def extra(ch):
    r=np.random.default_rng(4);m=ha.MAILLES.setdefault('grand_chantier',FO.M());y0=YC;zw=ZW
    mi.banniere(m,(-109.4,y0+10.4,zw-3.75),(1.,0,0),1.7,2.5,ha.BLEUN,r);mi.mat(m,(-110.4,y0+7.3,zw-3.6),(-110.4,y0+10.6,zw-3.6));mi.mat(m,(-108.4,y0+7.3,zw-3.6),(-108.4,y0+10.6,zw-3.6))
    mi.touret(m,-109.,y0+7.3,zw-1.6,.4,.6,.7,r)
    # le câble du treuil monte jusqu'au plateau ; le fil des mines court le long de la paroi, jusqu'à la plaie
    FO.tube(m,FO.pend((-109.,y0+7.9,zw-1.6),(-108.,float(bord_(np.array(-108.),np.array(zw+12.)))+1.,zw+12.),1.2,10),.06,ha.NOIR,FO.MAT,5)
    fil=[(-104.8,y0+2.3,zw-.6)]+[(x,paroi_y(x),paroi(x,paroi_y(x))-.25) for x in np.arange(-98,-61,6.)]+[tuple(MINE+(0,-3,-3.5))]
    for a,b in zip(fil,fil[1:]):FO.tube(m,FO.pend(a,b,.5,5),.04,ha.NOIR,FO.MAT,4)
    for x,y_,z in fil[1:-1]:FO.bloc(m,(x,y_,z+.1),((1.,0,0),(0,1.,0),(0,0,1.)),(.09,.16,.12),ha.ORANGE,FO.PEINT,.02)
    # des jarres oumées sur la corniche, le long du chemin et dans la cache ; des bidons et des caissettes au chantier
    import details as De
    R_=lambda x,y_,z,a=0.:(np.array([x,y_,z],float),np.array([math.cos(a),0,-math.sin(a)]),np.array([0,1.,0]),np.array([math.sin(a),0,math.cos(a)]))
    for x in(-93.6,-87.5,-81.8,-75.2):De.amphores(m,R_(x,14.06,ZD-.75,math.pi),None,r,{})
    for x,z,a in((-62.9,-1.2,1.),(-96.8,13.6,2.),(-78.6,13.2,4.)):De.amphores(m,R_(x,terre(x,z)+.02,z,a),None,r,{})
    De.amphores(m,R_(CACHE[0]-1.6,CACHE[1],CACHE[2]-1.4,.6),None,r,{});De.amphores(m,R_(CACHE[0]+1.2,CACHE[1],CACHE[2]+1.6,3.6),None,r,{})
    for x,h,f in((-113.,2.1,De.bidons),(-108.5,2.1,De.caissettes),(-110.,4.7,De.caissettes),(-109.,4.7,De.bidons),(-108.2,7.3,De.caissettes)):f(m,R_(x,y0+h,zw-1.,math.pi),None,r,{})
    for x,z,f in((-100.5,zw-7.,De.bidons),(-97.,zw-6.6,De.caissettes),(-112.,zw-6.2,De.caissettes)):f(m,R_(x,terre(x,z)+.02,z,r.uniform(0,6)),None,r,{})
    # dans le défilé, de grands cercles oumés gravés dans la roche, à filet d'or
    mc=ha.MAILLES.setdefault('grand_cercles',FO.M())
    for x,h,q,cote in((6.,3.,1.2,1),(-6.,4.2,1.5,-1),(-16.,2.8,1.,1),(-27.,4.8,1.6,-1),(-36.,3.2,1.2,1),(-41.,5.6,1.4,-1)):
        yb=terre(x,float(ZC(x)))+h;zp=paroi(x,yb,cote);zh=paroi(x,yb+q*.8,cote);zb=paroi(x,yb-q*.8,cote);n=FO.unit((0,(zh-zb)*cote,-cote*q*1.6));u=np.array([1.,0,0]);v=np.cross(n,u);Rr=(np.array([x,yb,zp])+n*.38,u,v,n)
        FO.anneau(mc,Rr,0,0,q*.86,q,.10,'#cfc5b2',FO.PIERRE,22);FO.anneau(mc,Rr,0,0,q*.80,q*.84,.12,'#e0a83c',FO.LUEUR,22);FO.anneau(mc,Rr,0,0,q*.30,q*.42,.10,'#cfc5b2',FO.PIERRE,14);FO.disque(mc,Rr,0,0,q*.12,'#e0a83c',FO.LUEUR,10,.1)
        for a in np.arange(0,6.2,6.283/6):FO.bloc(mc,FO.pt(Rr,math.cos(a)*q*.62,math.sin(a)*q*.62,.05),(u,v,n),(q*.05,q*.05,.05),'#cfc5b2',FO.PIERRE,.02)
    # une grande bête est venue mourir près de l'eau, il y a longtemps
    m2=ha.MAILLES.setdefault('grand_os',FO.M());p=(-73.,terre(-73.,-13.)-.5,-13.);mi.cotes(m2,p,.5,6,r,1.5,1.05);mi.crane(m2,(p[0]+5.6,terre(p[0]+5.6,p[2]-3.2)+.1,p[2]-3.2),.35,1.25,r)
    # l'ombre du canyon : une peau simplifiée, rentrée dans la roche, qui ne sert qu'à porter ombre sur ce qui bouge
    v,f,_,_=marching_cubes(D[::3,::3,::3],2.2,spacing=(PAS*3,)*3);v=v+LO;loin=lit(mur0,v)>14;f=f[~loin[f].all(1)];u,inv=np.unique(f,return_inverse=True);v=v[u];f=inv.reshape(-1,3)
    v,f=fs.simplify(v.astype('f4'),f.astype('i4'),target_reduction=max(0.,1-3200/len(f)));v=v.astype(float);ha.MAILLES['ombre_canyon']=mo=FO.M();mo.add(v,normale(v),'#000000',FO.MAT,f)
def paroi_y(x):return YC+3.4+1.2*math.sin(x*.4)+(MINE[1]-6-YC-3.4)*lis(-80,-61,x)
STY={'CH1':dict(genre='oume',propre=1),'CH2':dict(genre='oume',propre=1,dens=.4),'CH3':dict(genre='oume',propre=1,dens=1.3),'CH4':dict(genre='camp',dens=1.4),'CH5':dict(genre='oume',propre=1),'':dict(genre='oume',propre=1)}
ha.habiller('chutes',terre,STY,extra)
# ------------------------------------------------------------------ la scène
def base(axe_y):
    """repère dont l'axe y suit une direction donnée"""
    y=np.array(axe_y,float);y/=np.linalg.norm(y);x=np.cross(y,[0,0,1.]);x/=np.linalg.norm(x);z=np.cross(x,y);return x,y,z
def tr3(b,o):x,y,z=b;return 'Transform3D(%s, %.3f, %.3f, %.3f)'%(', '.join('%.4f'%v for v in(x[0],y[0],z[0],x[1],y[1],z[1],x[2],y[2],z[2])),*o)
RES_=''.join(f'[ext_resource type="{"MultiMesh" if n in SE else "ArrayMesh"}" path="res://scenes/region/chutes/{n}.res" id="x_{n}"]\n' for n in list(MA)+list(SE) if n not in MODELES and n!='perle')
S=[]
S.append('[node name="Roche" type="StaticBody3D" parent="."]\nscript = ExtResource("roche")\n\n[node name="Dessin" type="MeshInstance3D" parent="Roche"]\ncast_shadow = 0\nmesh = ExtResource("x_roche_chutes")\nmaterial_override = SubResource("mcanyon")\n')
S.append('[node name="Lointain" type="MeshInstance3D" parent="."]\ncast_shadow = 0\nmesh = ExtResource("x_roche_loin")\nmaterial_override = SubResource("mloin")\n')
S.append('[node name="Chute" type="StaticBody3D" parent="."]\nscript = ExtResource("roche")\n\n[node name="Dessin" type="MeshInstance3D" parent="Chute"]\ncast_shadow = 0\nmesh = ExtResource("x_fige_chute")\nmaterial_override = SubResource("mfige")\n')
S.append('[node name="Embruns" type="MeshInstance3D" parent="."]\ncast_shadow = 0\nmesh = ExtResource("x_fige_embruns")\nmaterial_override = SubResource("mfige")\n')
S.append('[node name="Perles" type="MultiMeshInstance3D" parent="."]\ncast_shadow = 0\nmultimesh = ExtResource("x_perles")\nmaterial_override = SubResource("mfige")\n')
S.append('[node name="Sechoirs" type="MeshInstance3D" parent="."]\nmesh = ExtResource("x_sechoirs")\nmaterial_override = SubResource("mtoiles")\n')
S.append('[node name="Flore" type="Node3D" parent="."]\n')
for n,(plante,nb) in SEMES.items():
    c=np.frombuffer(bytes(BIN[SE[n]['d']:SE[n]['d']+nb*64]),'f4').reshape(-1,16)[:,9:12];demi=float(np.linalg.norm(c.max(0)-c.min(0))/2)
    S.append(f'[node name="{n}" type="MultiMeshInstance3D" parent="Flore"]\ncast_shadow = 0\nmultimesh = ExtResource("x_{n}")\nmaterial_override = SubResource("mflore")\nvisibility_range_end = {PORTEE[plante]+demi:.0f}\n')
for n in VOLEE:S.append(f'[node name="{n}" type="MultiMeshInstance3D" parent="Flore"]\ncast_shadow = 0\nmultimesh = ExtResource("x_{n}")\nmaterial_override = SubResource("mflore")\n')
S.append(f'[node name="Voliers" type="Node3D" parent="."]\ntransform = {tr(-96,31,4)}\nscript = ExtResource("voliers")\n')
S.append(f'[node name="Eau" type="MeshInstance3D" parent="."]\ntransform = {tr(-116,EAU,-15)}\nscript = ExtResource("eau")\ntaille = Vector2(100, 70)\nfond = Vector3(0.03, 0.36, 0.44)\nreflet = Vector3(0.30, 0.78, 0.76)\ndessin = true\n')
# les rais : ils passent par-dessus le bord nord et traversent le cirque, devant la paroi à l'ombre
for i,(x,z,q,fo) in enumerate(((-66,6,4.2,.075),(-84,12,5.5,.07),(-100,3,3.6,.08),(-112,14,4.6,.065),(-56,16,3.,.07),(-124,6,3.4,.06),(-76,-2,2.6,.065))):
    L=(64-terre(x,z))/SOLEIL[1];p=np.array([x,terre(x,z),z])+SOLEIL*L/2
    S.append(f'[node name="Rai{i+1}" type="MeshInstance3D" parent="."]\ntransform = {tr3(base(SOLEIL),p)}\nscript = ExtResource("rai")\nrayon = {q}\nhauteur = {L:.1f}\nforce = {fo}\nteinte = Color(1, 0.9, 0.66, 1)\n')
# la lumière part le long de -z : son axe z regarde l'étoile
lx=np.cross([0,1.,0],SOLEIL);lx/=np.linalg.norm(lx);ly=np.cross(SOLEIL,lx)
ENT=f'''[gd_scene format=3]

[ext_resource type="Script" path="res://scripts/chutes.gd" id="region"]
[ext_resource type="Script" path="res://scripts/bloc.gd" id="bloc"]
[ext_resource type="Script" path="res://scripts/panneau.gd" id="panneau"]
[ext_resource type="Script" path="res://scripts/salle.gd" id="salle"]
[ext_resource type="Script" path="res://scripts/roche.gd" id="roche"]
[ext_resource type="Script" path="res://scripts/eau.gd" id="eau"]
[ext_resource type="Script" path="res://scripts/rai.gd" id="rai"]
[ext_resource type="Script" path="res://scripts/apparition.gd" id="apparition"]
[ext_resource type="Script" path="res://scripts/passage.gd" id="passage"]
[ext_resource type="Script" path="res://scripts/voliers.gd" id="voliers"]
[ext_resource type="PackedScene" path="res://scenes/region/objet.tscn" id="objet"]
[ext_resource type="PackedScene" path="res://scenes/region/chutes_habits.scn" id="habits"]
[ext_resource type="PackedScene" path="res://scenes/joueur.tscn" id="joueur"]
[ext_resource type="PackedScene" path="res://scenes/hud.tscn" id="hud"]
[ext_resource type="Shader" path="res://shaders/canyon.gdshader" id="scanyon"]
[ext_resource type="Shader" path="res://shaders/eau_figee.gdshader" id="sfige"]
[ext_resource type="Shader" path="res://shaders/flore.gdshader" id="sflore"]
[ext_resource type="Shader" path="res://shaders/ciel_chutes.gdshader" id="sciel"]
[ext_resource type="Texture2D" path="res://modeles/grain_grotte.png" id="grain"]
[ext_resource type="Texture2D" path="res://modeles/facettes.png" id="facettes"]
{RES_}
[sub_resource type="ShaderMaterial" id="mcanyon"]
shader = ExtResource("scanyon")
shader_parameter/grain = ExtResource("grain")
shader_parameter/facettes = ExtResource("facettes")
shader_parameter/eau = {EAU}

[sub_resource type="ShaderMaterial" id="mloin"]
shader = ExtResource("scanyon")
shader_parameter/grain = ExtResource("grain")
shader_parameter/facettes = ExtResource("facettes")
shader_parameter/loin = 1.0

[sub_resource type="ShaderMaterial" id="mfige"]
shader = ExtResource("sfige")

[sub_resource type="ShaderMaterial" id="mflore"]
shader = ExtResource("sflore")

[sub_resource type="ShaderMaterial" id="mtoiles"]
shader = ExtResource("sflore")
shader_parameter/seme = false
shader_parameter/lumiere = Vector3(1.0, 0.93, 0.8)

[sub_resource type="ShaderMaterial" id="mciel"]
shader = ExtResource("sciel")
shader_parameter/grain = ExtResource("grain")

[sub_resource type="Sky" id="sky"]
sky_material = SubResource("mciel")
radiance_size = 2

[sub_resource type="Environment" id="env"]
background_mode = 2
sky = SubResource("sky")
ambient_light_source = 2
ambient_light_color = Color(0.56, 0.64, 0.86, 1)
ambient_light_energy = 0.56
tonemap_mode = 0
fog_enabled = true
fog_light_color = Color(0.66, 0.76, 0.8, 1)
fog_density = 0.0032
fog_sky_affect = 0.0

[node name="Chutes" type="Node3D"]
script = ExtResource("region")

[node name="Environnement" type="WorldEnvironment" parent="."]
environment = SubResource("env")

[node name="Etoile" type="DirectionalLight3D" parent="."]
transform = {tr3((lx,ly,SOLEIL),(0,80,0))}
light_color = Color(1, 0.93, 0.8, 1)
light_energy = 0.7
shadow_enabled = true
shadow_bias = 0.06
directional_shadow_mode = 1
directional_shadow_pancake_size = 60.0
directional_shadow_max_distance = 80.0

'''
noms=re.findall(r'\[node name="([^"]+)".*? parent="([^"]+)"','\n'.join(S+O));double={n for n in noms if noms.count(n)>1};assert not double,double
open('scenes/region/chutes.tscn','w').write(ENT+'\n'.join(S)+'\n'+'\n'.join(O)+f'''
[node name="Joueur" parent="." instance=ExtResource("joueur")]
transform = {tr(*DEPART)}

[node name="HUD" parent="." instance=ExtResource("hud")]
''');json.dump(dict(ZF=ZF,ZD=ZD,ZW=ZW,YC=YC,CHZ=CHZ,LEVRE=LEVRE,depart=DEPART,cache=CACHE,pas=PAS_),open('/tmp/chutes_reperes.json','w'));print('reperes ZF %.1f ZD %.1f ZW %.1f YC %.1f CHZ %.1f LEVRE %.1f'%(ZF,ZD,ZW,YC,CHZ,LEVRE),'depart',DEPART,'cache',CACHE);print('scène',sum(l.count('[node ') for l in S+O),'noeuds',round(time.time()-t0,1))
