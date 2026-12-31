class_name ExplosionFigee
extends Node3D
## La dernière explosion de la falaise : elle part, puis le temps l'arrête en plein vol. Les boules de feu, les traînées et les éclats restent là, suspendus.
## Rien n'y est solide : on passe au travers. Tout tient devant la falaise, hors du chemin de l'escalade.

const DOSSIER := "res://scenes/region/observatoire_pieces/%s.res"
## Le chemin de l'escalade : on n'y laisse aucun éclat.
@export var chemin := PackedVector3Array()
## Les boules de feu : le milieu, la taille, le modèle, le nombre de traînées.
const BOULES := [[Vector3(1.5, 47.5, 15.5), 7.4, 0, 11], [Vector3(-11.5, 40.0, 13.0), 4.2, 1, 4], [Vector3(11.0, 35.0, 14.5), 4.8, 0, 4], [Vector3(-9.0, 20.0, 14.5), 4.6, 1, 4], [Vector3(10.0, 9.0, 14.5), 4.2, 0, 4]]
const ECLATS := 46
var _boules: Array = []          # [nœud, taille]
var _tas: Array = []             # [multimesh, départs, arrivées, tailles, tours]
var _feux: Array[OmniLight3D] = []


func _ready() -> void:
	var r := RandomNumberGenerator.new()
	r.seed = 41
	var fils := [[], []]
	for b in BOULES:
		var m := _dessin("boule_%d" % b[2])
		m.position = b[0]
		m.rotation = Vector3(r.randf() * 0.5, r.randf() * TAU, 0)
		_boules.append([m, b[1]])
		for i in int(b[3]):
			# en éventail, surtout vers le haut et vers le vide
			var a := TAU * (i + r.randf() * 0.5) / float(b[3])
			var h := r.randf_range(-0.15, 1.0)
			var d := Vector3(cos(a), h, sin(a) * 0.8 + 0.25).normalized()
			fils[i % 2].append([b[0] + d * b[1] * 0.55, d, b[1] / 7.4 * r.randf_range(0.85, 1.35)])
		var l := OmniLight3D.new()
		l.position = b[0] - Vector3(0, 0, b[1] * 0.8)
		l.light_color = Color(1.0, 0.56, 0.22)
		l.omni_range = b[1] * 2.6
		l.light_energy = 0.0
		add_child(l)
		_feux.append(l)
	for v in 2:
		var de: Array[Vector3] = []
		var a: Array[Vector3] = []
		var t: Array[float] = []
		var q: Array[Basis] = []
		for f in fils[v]:
			a.append(f[0])
			de.append(f[0] - f[1] * 6.0)
			t.append(f[2])
			q.append(Basis(Quaternion(Vector3.UP, f[1])) * Basis(Vector3.UP, r.randf() * TAU))
		_semer("trainee_%d" % v, de, a, t, q)
	for v in 4:
		var de: Array[Vector3] = []
		var a: Array[Vector3] = []
		var t: Array[float] = []
		var q: Array[Basis] = []
		for i: int in ECLATS / 4:
			var b: Array = BOULES[0 if i % 5 < 2 else 1 + i % 4]
			var p := Vector3.ZERO
			for essai in 40:
				var d := Vector3(r.randfn(), r.randfn() * 0.9 + 0.3, r.randfn() * 0.8).normalized()
				p = b[0] + d * b[1] * r.randf_range(1.2, 2.3)
				if p.z > 3.0 and _libre(p, 2.8):
					break
			a.append(p)
			de.append(b[0])
			t.append(r.randf_range(0.35, 1.5))
			q.append(Basis(Vector3.UP, r.randf() * TAU) * Basis(Vector3.RIGHT, r.randf() * TAU))
		_semer("eclat_%d" % v, de, a, t, q)
	_placer(0.0)
	visible = false


func _dessin(n: String) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = load(DOSSIER % n)
	m.material_override = Bloc.peint()
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)
	return m


func _semer(n: String, de: Array[Vector3], a: Array[Vector3], t: Array[float], q: Array[Basis]) -> void:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = load(DOSSIER % n)
	mm.instance_count = a.size()
	var m := MultiMeshInstance3D.new()
	m.multimesh = mm
	m.material_override = Bloc.peint()
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.custom_aabb = AABB(Vector3(-26, -8, -6), Vector3(52, 84, 46))
	add_child(m)
	_tas.append([mm, de, a, t, q])


func _libre(p: Vector3, d: float) -> bool:
	for i in range(1, chemin.size()):
		if Geometry3D.get_closest_point_to_segment(p, chemin[i - 1], chemin[i]).distance_to(p) < d:
			return false
	return true


func _placer(u: float) -> void:
	for b in _boules:
		(b[0] as Node3D).scale = Vector3.ONE * float(b[1]) * lerpf(0.05, 1.0, u)
	for l in _tas:
		for i in l[1].size():
			var g: float = l[3][i] * lerpf(0.10, 1.0, u)
			l[0].set_instance_transform(i, Transform3D((l[4][i] as Basis) * Basis.from_scale(Vector3.ONE * g), (l[1][i] as Vector3).lerp(l[2][i], u)))
	for f in _feux:
		f.light_energy = 2.6 * u


## Déjà arrivée, dans la partie reprise.
func deja() -> void:
	visible = true
	_placer(1.0)


## Elle part très vite, et s'arrête net.
func partir() -> void:
	visible = true
	var t := create_tween()
	t.tween_method(func(u: float): _placer(1.0 - pow(1.0 - u, 2.4)), 0.0, 1.0, 0.8)


## Une explosion vivante, avec la même boule de feu : elle gonfle d'un coup, puis se défait.
static func souffler(p: Node3D, ou: Vector3, taille: float) -> void:
	var m := MeshInstance3D.new()
	m.mesh = load(DOSSIER % ("boule_%d" % (randi() % 2)))
	m.material_override = Bloc.peint()
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.rotation = Vector3(randf() * 0.6, randf() * TAU, 0)
	m.scale = Vector3.ONE * taille * 0.15
	p.add_child(m)
	m.global_position = ou
	var t := m.create_tween()
	t.tween_property(m, "scale", Vector3.ONE * taille, 0.16).set_trans(Tween.TRANS_QUART).set_ease(Tween.EASE_OUT)
	t.tween_property(m, "scale", Vector3.ONE * taille * 1.16, 0.34)
	t.parallel().tween_property(m, "position:y", m.position.y + taille * 0.45, 0.34)
	t.tween_property(m, "scale", Vector3.ONE * 0.01, 0.30).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	t.tween_callback(m.queue_free)


## Des éclats lancés en l'air : ils montent, tournent, et retombent.
static func projeter(p: Node3D, ou: Vector3, combien: int, large: float, force: float) -> void:
	for i in combien:
		var m := MeshInstance3D.new()
		m.mesh = load(DOSSIER % ("eclat_%d" % (i % 4)))
		m.material_override = Bloc.peint()
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.scale = Vector3.ONE * randf_range(0.25, 0.95)
		p.add_child(m)
		var a := ou + Vector3(randf_range(-large, large), randf_range(-1.0, 1.0), randf_range(-0.6, 1.2))
		var v := Vector3(randf_range(-4.0, 4.0), force * randf_range(0.7, 1.2), randf_range(0.5, 5.0))
		var axe := Vector3(randfn(0.0, 1.0), randfn(0.0, 1.0), randfn(0.0, 1.0)).normalized()
		var tour := randf_range(4.0, 11.0)
		m.global_position = a
		var t := m.create_tween()
		t.tween_method(func(s: float):
			m.global_position = a + v * s - Vector3(0, 9.0 * s * s, 0)
			m.rotation = axe * tour * s, 0.0, 2.8, 2.8)
		t.tween_callback(m.queue_free)
