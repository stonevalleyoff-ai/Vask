class_name GrandDepart
extends Node3D
## Le Grand départ, rejoué par la Mémoire : toute une ville fait la queue devant la petite porte, et discute pour savoir qui passe en premier.
## À la fin, on sait où ils sont. L'origine est au pied de la porte ; « chemin » va du fond de la place jusqu'en bas de l'escalier.

signal fini

@export var chemin := PackedVector3Array()
## À quelle distance, le long du chemin, se trouve le seuil où ils s'arrêtent.
@export var seuil := 20.0
@export var nombre := 34
@export var duree := 31.0
## La petite porte : dans le souvenir, elle est ouverte.
@export var porte: NodePath
const PAROLES := [
	[1.8, "« Après vous. »", 1.0],
	[4.3, "« Je n'en ferai rien. Après vous. »", 0.86],
	[7.3, "« Pardon, nous étions là avant. »", 1.1],
	[10.0, "« Avant qui ? »", 0.9],
	[12.4, "« Les plus vieux d'abord. Donc moi. »", 0.78],
	[15.6, "« Et on dort combien de temps ? »", 1.25],
	[18.6, "« Le Cœur s'en occupe. Une nuit. Deux, s'il fait froid. »", 0.95],
	[22.6, "« Quelqu'un a éteint les lanternes ? »", 1.1],
	[25.6, "« Laisse allumé. C'est pour quand on rentrera. »", 0.84],
]
const APRES := [
	[2.0, "Ils ne sont pas morts. Ils sont là-dessous. Ils dorment, et le temps, en bas, va presque à l'arrêt.", 6.0],
	[8.6, "C'est le Cœur qui les garde en vie. Celui que tu es venu prendre.", 5.6],
	[15.4, "Maar : « Ah. Tu es tombé dessus. »", 3.4],
	[19.4, "Maar : « Ils dorment depuis mille ans, Soren. Ils ne sentiront rien. »", 5.4],
	[26.0, "Trois serrures, sur la petite porte. Trois clés.", 4.0],
]
var _region: Region
var _foule: MultiMeshInstance3D
var _s := PackedFloat32Array()
var _x := PackedFloat32Array()
var _v := PackedFloat32Array()
var _pas := PackedFloat32Array()
var _long := PackedFloat32Array()
var _dernier := -9.0
var _t := -1.0
var _dit := 0
var _apres := -1.0
static var _maille: ArrayMesh


func _ready() -> void:
	add_to_group("souvenirs")
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	_long.append(0.0)
	for i in range(1, chemin.size()):
		_long.append(_long[i - 1] + chemin[i].distance_to(chemin[i - 1]))
	_foule = MultiMeshInstance3D.new()
	_foule.top_level = true
	_foule.multimesh = MultiMesh.new()
	_foule.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	_foule.multimesh.mesh = _modele()
	_foule.multimesh.instance_count = nombre
	# en plein soir, sur de la pierre claire : un or plus plein que les fantômes des rues
	var m: ShaderMaterial = PetitOume.voile().duplicate()
	m.set_shader_parameter("plein", 0.66)
	m.set_shader_parameter("teinte", Vector3(1.0, 0.76, 0.34))
	_foule.material_override = m
	_foule.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_foule.custom_aabb = AABB(global_position - Vector3(60, 30, 60), Vector3(120, 60, 120))
	_foule.visible = false
	add_child(_foule)
	_foule.global_transform = Transform3D.IDENTITY


## Un Oumé d'un seul morceau : ils sont nombreux, et le téléphone est petit.
static func _modele() -> ArrayMesh:
	if _maille:
		return _maille
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := PetitOume._modele(true)
	_ramasser(n, Transform3D.IDENTITY, s)
	n.free()
	_maille = s.commit()
	return _maille


static func _ramasser(n: Node, t: Transform3D, s: SurfaceTool) -> void:
	for e in n.get_children():
		var u: Transform3D = t * e.transform if e is Node3D else t
		if e is MeshInstance3D and e.mesh:
			for k in e.mesh.get_surface_count():
				s.append_from(e.mesh, k, u)
		_ramasser(e, u, s)


func _sur(s: float) -> Array:
	var i := 1
	while i < _long.size() - 1 and _long[i] < s:
		i += 1
	var d := chemin[i] - chemin[i - 1]
	return [chemin[i - 1] + d * clampf((s - _long[i - 1]) / maxf(0.01, _long[i] - _long[i - 1]), 0.0, 1.0), d.normalized()]


func epoque(passe: bool) -> void:
	_foule.visible = false
	_t = -1.0
	var d := get_node_or_null(porte) as PortePont
	if d:
		d.hier = passe
	if not passe or _region == null or _region.joueur == null or _region.joueur.global_position.distance_to(global_position) > 34.0:
		return
	_t = 0.0
	_dit = 0
	_dernier = -1.5
	_foule.visible = true
	_s.resize(nombre)
	_x.resize(nombre)
	_v.resize(nombre)
	_pas.resize(nombre)
	for i in nombre:
		_s[i] = seuil - 0.5 - i * 0.62
		_x[i] = 1.5 * sin(i * 2.4) + 0.5 * sin(i * 5.1)
		_v[i] = 1.9 + 0.5 * sin(i * 1.7)
		_pas[i] = i * 1.3


func _physics_process(dt: float) -> void:
	if _apres >= 0.0:
		_apres += dt
		for l in APRES:
			if _apres > l[0] and _apres - dt <= l[0]:
				if l[1].begins_with("Maar"):
					Sons.jouer("scan", -14.0, 0.6)
				_region.hud.dire(l[1], l[2])
		if _apres > 30.0:
			_apres = -1.0
	if _t < 0.0:
		return
	_t += dt
	if _dit < PAROLES.size() and _t > PAROLES[_dit][0]:
		_region.hud.dire(PAROLES[_dit][1] if _region.langue else "« Sou-la ti né… »", 2.9)
		Repetiteur.syllabes(self, ["a-té-sou", "né-ma-li-ti", "sou-la-né-ti", "a-mi", "ti-sou-né-la", "lo-né-ti-ma", "ou-ma-né-lo", "ta-li-né-ou", "la-ti-sou-ma"][_dit], PAROLES[_dit][2], 0.0)
		_dit += 1
	# la queue : chacun avance jusqu'au dos du précédent ; au seuil, un seul à la fois, et toujours après une petite révérence
	for i in nombre:
		var libre := 999.0
		if _s[i] < seuil:
			libre = seuil - 0.02
			if i > 0 and _s[i - 1] < seuil:
				libre = _s[i - 1] - 0.55
			elif _t - _dernier > 0.86:
				libre = 999.0
				if _s[i] + _v[i] * dt >= seuil:
					_dernier = _t
		var avant := _s[i]
		_s[i] = minf(_s[i] + _v[i] * dt * (1.25 if _s[i] > seuil else 1.0), maxf(libre, _s[i]))
		var marche := _s[i] - avant > 0.004
		if marche:
			_pas[i] += dt * 11.0
		var q := _sur(_s[i])
		var d: Vector3 = q[1]
		var cote := d.cross(Vector3.UP).normalized()
		var serre := clampf((seuil - _s[i]) / 4.5, 0.0, 1.0)
		var p: Vector3 = q[0] + cote * _x[i] * (serre if _s[i] < seuil else 0.0) + cote * (0.45 * sin(i * 3.1) if _s[i] >= seuil else 0.0)
		p.y += 0.05 * absf(sin(_pas[i]))
		var salut := 0.35 * smoothstep(0.35, 0.0, absf(_t - _dernier - 0.45)) if _s[i] < seuil and seuil - _s[i] < 0.9 else 0.0
		var b := Basis(Vector3.UP, atan2(-d.x, -d.z) + (0.35 * sin(_t * 1.7 + i) if not marche else 0.0)) * Basis(Vector3.RIGHT, -salut) * Basis(Vector3.BACK, 0.06 * sin(_pas[i]))
		if _s[i] > _long[_long.size() - 1] - 0.3:
			b = b.scaled(Vector3.ONE * 0.001)
		_foule.multimesh.set_instance_transform(i, Transform3D(b.scaled(Vector3.ONE * (0.94 + 0.12 * sin(i * 4.7))), p))
	if _t > duree and _dit >= PAROLES.size():
		_t = -1.0
		if not _region.fait("revelation"):
			_region.faire("revelation")
			_apres = 0.0
			fini.emit()
