class_name Parasol
extends StaticBody3D
## Champignon géant des grottes. On se pose sur son chapeau. Le rose fait rebondir : plus haut si on garde Saut appuyé.
## L'origine est au centre du dessus du chapeau.

const TEINTES := {"cy": Color(0.45, 0.9, 1.0), "tu": Color(0.4, 1.0, 0.75), "ma": Color(1.0, 0.45, 0.78)}
@export var rayon := 3.0
@export var haut := 6.0                       # longueur du pied
@export var teinte := "cy"
## Hauteur gagnée au rebond, en mètres. 0 : chapeau ferme.
@export var rebond := 0.0
@export var lumiere := Vector3(0.4, 0.5, 0.45)
static var _mats := {}
var _chapeau: MeshInstance3D
var _choc := 0.0
var _elan := 0.0
var _repos := 0.0


static func matiere(l: Vector3) -> ShaderMaterial:
	var k := l.snapped(Vector3.ONE * 0.12)
	if not _mats.has(k):
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/flore.gdshader")
		m.set_shader_parameter("seme", false)
		m.set_shader_parameter("lumiere", k)
		_mats[k] = m
	return _mats[k]


func _ready() -> void:
	_chapeau = MeshInstance3D.new()
	_chapeau.mesh = load("res://scenes/region/grottes/chapeau_%s.res" % teinte)
	_chapeau.scale = Vector3(rayon, rayon * 0.9, rayon)
	_chapeau.rotation.y = hash(name) % 7
	_chapeau.material_override = matiere(lumiere)
	add_child(_chapeau)
	var p := MeshInstance3D.new()
	p.mesh = load("res://scenes/region/grottes/pied.res")
	var g := clampf(rayon * 0.13, 0.12, 0.62)
	p.scale = Vector3(g, haut, g)
	p.position.y = -haut - rayon * 0.24
	p.rotation.y = hash(name) % 5
	p.material_override = _chapeau.material_override
	add_child(p)
	# la collision suit la forme bombée : on glisse seulement tout au bord
	var profil := [[0.0, 0.0], [0.62, -0.063], [0.85, -0.171], [0.98, -0.324], [0.98, -0.42], [0.0, -0.36]]
	var faces := PackedVector3Array()
	for k in profil.size() - 1:
		for i in 12:
			var q: Array[Vector3] = []
			for e in [[k, i], [k, i + 1], [k + 1, i], [k + 1, i + 1]]:
				var a := TAU * float(e[1]) / 12.0
				q.append(Vector3(cos(a) * profil[e[0]][0], profil[e[0]][1], sin(a) * profil[e[0]][0]) * rayon)
			faces.append_array([q[0], q[1], q[2], q[1], q[3], q[2]])
	var c := CollisionShape3D.new()
	c.shape = ConcavePolygonShape3D.new()
	c.shape.backface_collision = true
	c.shape.set_faces(faces)
	add_child(c)
	if haut > 1.0:
		var f := CollisionShape3D.new()
		f.shape = CylinderShape3D.new()
		f.shape.radius = g * 0.8
		f.shape.height = haut
		f.position.y = -haut * 0.5 - 0.3
		add_child(f)
	set_physics_process(rebond > 0.0)


func _physics_process(dt: float) -> void:
	_repos -= dt
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j == null or not j.actif:
		return
	var d := j.global_position - global_position
	var l := Vector2(d.x, d.z).length()
	# en retombant tout près, on est un peu attiré vers le chapeau
	if j.velocity.y < 0.0 and d.y > -0.3 and d.y < 4.5 and l < rayon + 1.8 and l > rayon * 0.4 and not j.au_sol():
		var v := Vector2(-d.x, -d.z) / l * 15.0 * dt
		j.velocity.x += v.x
		j.velocity.z += v.y
	if _repos <= 0.0 and l < rayon + 0.1 and d.y > -0.38 * rayon - 0.1 and d.y < 0.35 and j.velocity.y <= 0.5:
		_repos = 0.25
		_elan = -7.0
		j.rebondir(rebond)
		Sons.jouer("boing", -4.0, clampf(1.35 - rebond * 0.035, 0.65, 1.3))
		Etincelles.creer(get_parent(), global_position + Vector3(d.x, 0.1, d.z), TEINTES[teinte], 14, 4.0, 0.09)


func _process(dt: float) -> void:
	# le chapeau s'écrase, puis revient en tremblant
	if rebond <= 0.0 or (absf(_choc) < 0.001 and absf(_elan) < 0.01):
		return
	_elan += (-190.0 * _choc - 7.0 * _elan) * dt
	_choc += _elan * dt
	_chapeau.scale = Vector3(rayon * (1.0 - _choc * 0.35), rayon * (0.9 + _choc * 1.2), rayon * (1.0 - _choc * 0.35))
	_chapeau.position.y = _choc * rayon * 0.35
