# suite de temple.py : écrit scenes/region/temple.tscn
RES_={}
def res(n,t='ArrayMesh',ext='res'):
    k='x_'+n
    if k not in RES_:RES_[k]=f'[ext_resource type="{t}" path="res://scenes/region/temple/{n}.{ext}" id="{k}"]\n'
    return k
def noeud(p,n,typ,x,y,z,script=None,plus='',yaw=0):O.append(f'[node name="{nom(n,p)}" type="{typ}" parent="{p}"]\ntransform = {tr(x,y,z,yaw)}\n'+(f'script = ExtResource("{script}")\n' if script else '')+(plus+'\n' if plus else ''))
v3l=lambda l:'PackedVector3Array('+', '.join('%.3f, %.3f, %.3f'%tuple(a) for a in l)+')'
groupe('Vues')
for n in cles:
    O.append(f'[node name="{n}" type="Node3D" parent="Vues"]\n');p='Vues/'+n
    for nn,mm,mt in(('Roche','roche_','mroche'),('Pierre','pierre_','mhall' if n=='t1' else 'mpierre')):
        if mm+n not in MA_:continue
        O.append(f'[node name="{nn}" type="StaticBody3D" parent="{p}"]\nscript = ExtResource("roche")\n');O.append(f'[node name="Dessin" type="MeshInstance3D" parent="{p}/{nn}"]\nmesh = ExtResource("{res(mm+n)}")\nmaterial_override = SubResource("{mt}")\n')
for n,(pl,T_) in SE.items():O.append(f'[node name="{n}" type="MultiMeshInstance3D" parent="Vues/{SALLE_DE[n]}"]\nmultimesh = ExtResource("{res(n,"MultiMesh")}")\nmaterial_override = SubResource("mflore")\nvisibility_range_end = {PORTEES.get(pl,60)}.0\n')
exec(open('outils/temple_jeu.py').read())
# --- ce que les pirates ont installé au cellier : même dessin que la surface (outils/habillage.py)
import habillage as ha, mises_en_scene as mi
from formes import *
def terre(x,z):
    h=next((h for h in(-71.,-68,-14.,2.,11.5) if Cl.v(np.array([[x,h,z]],float))[0]<0),None);return -1e3 if h is None else C.sol(x,z,h)
def decor_temple(ch):
    r=np.random.default_rng(4);m=ha.MAILLES.setdefault('grand_cellier',M());X,Y,Z=A([1.,0,0]),A([0,1.,0]),A([0,0,1.]);y=Y5
    mi.touret(m,-155.6,y,-98.4,.5,.8,.75,r);mi.touret(m,-143.6,y,-89.2,1.7,.75,.7,r,'#5b6d86')
    for a,b_,f in(((-156,y+2.4,-95),(-153.2,y+4.3,-98),.5),((-153.2,y+4.3,-98),(-144.2,y+4.4,-98),1.0),((-144.2,y+4.4,-98),(-135.2,y+4.3,-98),1.1),((-153.2,y+4.3,-98.2),(-153,y+4.3,-109.8),1.2)):tube(m,pend(a,b_,f,9),.06,'#1d1e24',MAT,5)
    for a,b_ in(((-153.9,y+4.0,-98),(-153.9,y+4.0,-109.6)),((-144.9,y+4.0,-98),(-136,y+4.0,-98)),((-144.9,y+4.,-110),(-136,y+4.,-110))):mi.ampoules(ha.MAILLES.setdefault('grand_ampoules',M()),a,b_,1.1,r,8)
    mi.banniere(m,(-153.,y+5.2,-96.95),X,1.7,3.0,'#2f3e58',r)
ha.habiller('temple',terre,{'T5_':dict(genre='camp',dens=1.,propre=1,galerie=1),'':dict(genre='oume',propre=1,galerie=1)},decor_temple)
mat=lambda i,s,**k:f'[sub_resource type="ShaderMaterial" id="{i}"]\nshader = ExtResource("{s}")\nshader_parameter/grain = ExtResource("grain")\n'+''.join(f'shader_parameter/{a} = {b}\n' for a,b in k.items())+'\n'
ENT='''[gd_scene format=3]

[ext_resource type="Script" path="res://scripts/temple.gd" id="region"]
'''+''.join(f'[ext_resource type="Script" path="res://scripts/{n}.gd" id="{n}"]\n' for n in SCRIPTS)+'''[ext_resource type="PackedScene" path="res://scenes/region/objet.tscn" id="objet"]
[ext_resource type="PackedScene" path="res://scenes/joueur.tscn" id="joueur"]
[ext_resource type="PackedScene" path="res://scenes/hud.tscn" id="hud"]
[ext_resource type="Shader" path="res://shaders/grotte_dessin.gdshader" id="sroche"]
[ext_resource type="Shader" path="res://shaders/pierre_dessin.gdshader" id="spierre"]
[ext_resource type="PackedScene" path="res://scenes/region/temple_habits.scn" id="habits"]
[ext_resource type="Shader" path="res://shaders/flore.gdshader" id="sflore"]
[ext_resource type="Texture2D" path="res://modeles/grain_grotte.png" id="grain"]
'''+''.join(f'[ext_resource type="Texture2D" path="res://modeles/fresques/fresque_{i+1}.jpg" id="fresque{i+1}"]\n' for i in range(6))+''.join(RES_.values())+'\n'+mat('mroche','sroche',neutre=.35,penombre=.92,plaques=.60)+mat('mpierre','spierre',neutre=.42,penombre=.95,plaques=.9,pale=.94,monte=.42,touffes=.5,module=1.55,fissures=.45)+mat('mhall','spierre',neutre=.42,penombre=1.05,plaques=.9,pale=.94,monte=.42,touffes=.5,module=1.9,fissures=.35)+'''[sub_resource type="ShaderMaterial" id="mflore"]
shader = ExtResource("sflore")

[sub_resource type="ShaderMaterial" id="mflore2"]
shader = ExtResource("sflore")
shader_parameter/seme = false
shader_parameter/souffle = 0.0
shader_parameter/lumiere = Vector3(1, 0.95, 0.85)

[sub_resource type="ShaderMaterial" id="mbann"]
shader = ExtResource("sflore")
shader_parameter/seme = false
shader_parameter/souffle = 1.0
shader_parameter/lumiere = Vector3(0.85, 0.78, 0.66)

[sub_resource type="Shader" id="cjour"]
code = "shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;
varying vec3 pm;
void vertex() { pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float d = clamp((-119.0 - pm.x) / 34.0, 0.0, 1.0);
	float r = 0.75 + 0.25 * sin(pm.z * 2.1 + pm.y * 1.3 + TIME * 0.12);
	ALBEDO = vec3(1.0, 0.86, 0.60) * 0.085 * (1.0 - d) * (1.0 - d) * r;
}
"

[sub_resource type="ShaderMaterial" id="mjour"]
shader = SubResource("cjour")

[sub_resource type="BoxMesh" id="faisceau"]
size = Vector3(34, 11, 11)

[sub_resource type="Shader" id="cdehors"]
code = "shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
void fragment() {
	// ce qu'on voit des dunes, ébloui : un ciel d'or, une ligne de dunes de verre
	float y = 1.0 - UV.y;
	float crete = 0.30 + 0.05 * sin(UV.x * 9.0) + 0.03 * sin(UV.x * 23.0 + 1.0);
	float loin = 0.38 + 0.04 * sin(UV.x * 6.0 + 2.0);
	vec3 ciel = mix(vec3(1.0, 0.90, 0.66), vec3(0.98, 0.72, 0.44), smoothstep(0.4, 1.0, y));
	vec3 c = mix(vec3(0.62, 0.40, 0.34), ciel, smoothstep(loin, loin + 0.01, y));
	c = mix(vec3(0.20, 0.21, 0.27), c, smoothstep(crete, crete + 0.012, y));
	ALBEDO = c;
}
"

[sub_resource type="ShaderMaterial" id="mdehors"]
shader = SubResource("cdehors")

[sub_resource type="QuadMesh" id="dehors"]
size = Vector2(12, 12)

[sub_resource type="Shader" id="cglace"]
code = "shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled;
varying vec3 pm;
void vertex() { pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float b = fract((pm.z + pm.y * 0.7) * 0.11);
	float r = smoothstep(0.10, 0.12, b) * (1.0 - smoothstep(0.26, 0.28, b)) + 0.6 * smoothstep(0.34, 0.35, b) * (1.0 - smoothstep(0.39, 0.40, b));
	float f = pow(1.0 - abs(dot(NORMAL, VIEW)), 2.0);
	float cadre = step(9.0, abs(pm.z + 157.0)) + step(pm.y, 10.45);
	ALBEDO = mix(vec3(0.42, 0.74, 0.92), vec3(0.92, 0.98, 1.0), r);
	ALPHA = clamp(0.13 + 0.20 * r + 0.35 * f + 0.6 * cadre, 0.0, 0.9);
}
"

[sub_resource type="ShaderMaterial" id="mglace"]
shader = SubResource("cglace")

[sub_resource type="BoxMesh" id="glace"]
size = Vector3(0.10, 8.6, 18.2)

[sub_resource type="Environment" id="env"]
background_mode = 1
background_color = Color(0.08, 0.08, 0.10, 1)
ambient_light_source = 2
ambient_light_color = Color(0.80, 0.74, 0.66, 1)
ambient_light_energy = 0.62
tonemap_mode = 3
tonemap_white = 5.0
glow_enabled = false
fog_enabled = true
fog_light_color = Color(0.14, 0.13, 0.13, 1)
fog_density = 0.010

[node name="Temple" type="Node3D"]
script = ExtResource("region")

[node name="Environnement" type="WorldEnvironment" parent="."]
environment = SubResource("env")

[node name="Jour" type="DirectionalLight3D" parent="."]
transform = Transform3D(0.9, 0.38, -0.21, 0, 0.48, 0.877, 0.436, -0.789, 0.432, 0, 0, 0)
light_color = Color(1, 0.92, 0.78, 1)
light_energy = 0.7

'''
noms=re.findall(r'\[node name="([^"]+)".*? parent="([^"]+)"','\n'.join(O));double={n for n in noms if noms.count(n)>1};assert not double,double
open('scenes/region/temple.tscn','w').write(ENT+'\n'.join(O)+f'''
[node name="Joueur" parent="." instance=ExtResource("joueur")]
transform = {tr(-120.4,-72.8,-104)}

[node name="HUD" parent="." instance=ExtResource("hud")]
''');print('scène',sum(l.count('[node ') for l in O),'noeuds',round(time.time()-t0))
