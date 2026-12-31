# suite de canyon_flore.py : écrit la scène d'une zone du canyon. La zone a déjà posé ses blocs (blocs.O), son habillage, ZONE, NOM (le nom du nœud racine),
# DEPART, et S_PLUS : ses nœuds à elle (eau, rais, bêtes).
RES_=''.join(f'[ext_resource type="{"MultiMesh" if n in SE else "ArrayMesh"}" path="res://scenes/region/{ZONE}/{n}.res" id="x_{n}"]\n' for n in list(MA)+list(SE) if n not in MODELES and n!='perle')
# les pierres des pièces (outils/canyon_dedans.py)
PIERRES_X='[ext_resource type="Texture2D" path="res://scenes/region/pierres.res" id="pierres"]\n' if 'DEDANS' in globals() else ''
PIERRES_='\nshader_parameter/pierres = ExtResource("pierres")\nshader_parameter/taille = Vector3(%g, %g, %g)'%tuple(DEDANS['taille']) if 'DEDANS' in globals() else ''
S=[]
for n_ in [n for n in MA if n.startswith('roche_'+ZONE)]:
    S.append('[node name="Roche'+n_[len('roche_'+ZONE):]+'" type="StaticBody3D" parent="."]\nscript = ExtResource("roche")\n'+(f'choc = ExtResource("x_choc_{n_[6:]}")\n' if 'choc_'+n_[6:] in MA else '')+'\n[node name="Dessin" type="MeshInstance3D" parent="Roche'+n_[len('roche_'+ZONE):]+'"]\ncast_shadow = 0\nmesh = ExtResource("x_'+n_+'")\nmaterial_override = SubResource("mcanyon")\n')
if 'glisse' in MA:S.append('[node name="Glisse" type="StaticBody3D" parent="." groups=["verre"]]\nscript = ExtResource("roche")\n\n[node name="Dessin" type="MeshInstance3D" parent="Glisse"]\ncast_shadow = 0\nmesh = ExtResource("x_glisse")\nmaterial_override = SubResource("mfige")\n')
if 'roche_loin' in MA:S.append('[node name="Lointain" type="MeshInstance3D" parent="."]\ncast_shadow = 0\nmesh = ExtResource("x_roche_loin")\nmaterial_override = SubResource("mloin")\n')
for n_ in [n for n in MA if n.startswith('fige_chute')]:S.append('[node name="Chute'+n_[10:]+'" type="StaticBody3D" parent="."]\nscript = ExtResource("roche")\n\n[node name="Dessin" type="MeshInstance3D" parent="Chute'+n_[10:]+'"]\ncast_shadow = 0\nmesh = ExtResource("x_'+n_+'")\nmaterial_override = SubResource("mfige")\n')
if 'fige_embruns' in MA:S.append('[node name="Embruns" type="MeshInstance3D" parent="."]\ncast_shadow = 0\nmesh = ExtResource("x_fige_embruns")\nmaterial_override = SubResource("mfige")\n')
if 'perles' in SE:S.append('[node name="Perles" type="MultiMeshInstance3D" parent="."]\ncast_shadow = 0\nmultimesh = ExtResource("x_perles")\nmaterial_override = SubResource("mfige")\n')
if 'sechoirs' in MA:S.append('[node name="Sechoirs" type="MeshInstance3D" parent="."]\nmesh = ExtResource("x_sechoirs")\nmaterial_override = SubResource("mtoiles")\n')
S.append('[node name="Flore" type="Node3D" parent="."]\n')
for n,(plante,nb) in SEMES.items():
    c=np.frombuffer(bytes(BIN[SE[n]['d']:SE[n]['d']+nb*64]),'f4').reshape(-1,16)[:,9:12];demi=float(np.linalg.norm(c.max(0)-c.min(0))/2)
    S.append(f'[node name="{n}" type="MultiMeshInstance3D" parent="Flore"]\ncast_shadow = 0\nmultimesh = ExtResource("x_{n}")\nmaterial_override = SubResource("mflore")\nvisibility_range_end = {PORTEE[plante]+demi:.0f}\n')
for n in VOLEE:S.append(f'[node name="{n}" type="MultiMeshInstance3D" parent="Flore"]\ncast_shadow = 0\nmultimesh = ExtResource("x_{n}")\nmaterial_override = SubResource("mflore")\n')
S+=S_PLUS
# la lumière part le long de -z : son axe z regarde l'étoile
lx=np.cross([0,1.,0],SOLEIL);lx/=np.linalg.norm(lx);ly=np.cross(SOLEIL,lx)
ENT=f'''[gd_scene format=3]

[ext_resource type="Script" path="res://scripts/canyon.gd" id="region"]
[ext_resource type="Script" path="res://scripts/bloc.gd" id="bloc"]
[ext_resource type="Script" path="res://scripts/panneau.gd" id="panneau"]
[ext_resource type="Script" path="res://scripts/salle.gd" id="salle"]
[ext_resource type="Script" path="res://scripts/roche.gd" id="roche"]
[ext_resource type="Script" path="res://scripts/eau.gd" id="eau"]
[ext_resource type="Script" path="res://scripts/rai.gd" id="rai"]
[ext_resource type="Script" path="res://scripts/apparition.gd" id="apparition"]
[ext_resource type="Script" path="res://scripts/passage.gd" id="passage"]
[ext_resource type="Script" path="res://scripts/voliers.gd" id="voliers"]
{globals().get("EXT_PLUS","")}[ext_resource type="PackedScene" path="res://scenes/region/objet.tscn" id="objet"]
[ext_resource type="PackedScene" path="res://scenes/region/{ZONE}_habits.scn" id="habits"]
[ext_resource type="PackedScene" path="res://scenes/joueur.tscn" id="joueur"]
[ext_resource type="PackedScene" path="res://scenes/hud.tscn" id="hud"]
[ext_resource type="Shader" path="res://shaders/canyon.gdshader" id="scanyon"]
[ext_resource type="Shader" path="res://shaders/eau_figee.gdshader" id="sfige"]
[ext_resource type="Shader" path="res://shaders/flore.gdshader" id="sflore"]
[ext_resource type="Shader" path="res://shaders/ciel_chutes.gdshader" id="sciel"]
[ext_resource type="Texture2D" path="res://modeles/grain_grotte.png" id="grain"]
[ext_resource type="Texture2D" path="res://modeles/facettes.png" id="facettes"]
{PIERRES_X}{RES_}
[sub_resource type="ShaderMaterial" id="mcanyon"]
shader = ExtResource("scanyon")
shader_parameter/grain = ExtResource("grain")
shader_parameter/facettes = ExtResource("facettes")
shader_parameter/eau = {EAU}{PIERRES_}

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

[node name="{NOM}" type="Node3D"]
script = ExtResource("region")
nom_zone = "{ZONE}"
niveau_eau = {EAU}{globals().get("RACINE","")}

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
for a_,b_ in globals().get('REMPLACE',[]):assert ENT.count(a_)==1,a_;ENT=ENT.replace(a_,b_)          # une zone peut changer une ligne de l'en-tête : palette, air, script
open(f'scenes/region/{ZONE}.tscn','w').write(ENT+'\n'.join(S)+'\n'+'\n'.join(O)+f'''
[node name="Joueur" parent="." instance=ExtResource("joueur")]
transform = {tr(*DEPART)}

[node name="HUD" parent="." instance=ExtResource("hud")]
''');print('scène',sum(l.count('[node ') for l in S+O),'noeuds',round(time.time()-t0,1))
