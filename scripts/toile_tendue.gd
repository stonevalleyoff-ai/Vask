class_name ToileTendue
extends StaticBody3D
## Une toile rose tendue au-dessus du vide : on y rebondit. Plus haut si on garde Saut appuyé, comme sur les champignons roses.
## L'origine est au centre de la toile.

@export var rayon := 2.4
## Hauteur gagnée au rebond, en mètres.
@export var rebond := 9.0
## Vrai : elle ramène vers son milieu, pour passer par un trou étroit au-dessus.
@export var guide := false
const ROSE := Color(1.0, 0.45, 0.78)
var _toile: MeshInstance3D
var _creux := 0.0
var _elan := 0.0
var _repos := 0.0


func _ready() -> void:
	var f := CollisionShape3D.new()
	f.shape = CylinderShape3D.new()
	f.shape.radius = rayon
	f.shape.height = 0.2
	f.position.y = -0.12
	add_child(f)
	_toile = MeshInstance3D.new()
	_toile.mesh = _coudre()
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.roughness = 1.0
	m.emission_enabled = true
	m.emission = ROSE
	m.emission_energy_multiplier = 0.22
	_toile.material_override = m
	add_child(_toile)


## Un octogone creusé au milieu, avec un ourlet clair et des bandes : la couleur du rebond, reconnue de loin.
func _coudre() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var anneaux := [[0.0, -0.30], [0.45, -0.20], [0.86, -0.04], [0.90, 0.0], [1.06, 0.06]]
	var teintes := [ROSE, ROSE.darkened(0.16), ROSE, Color("fff1f6")]
	for k in 4:
		for i in 16:
			var q: Array[Vector3] = []
			for e in [[k, i], [k, i + 1], [k + 1, i], [k + 1, i + 1]]:
				var a := TAU * float(e[1]) / 16.0
				var r: float = anneaux[e[0]][0] * rayon * (1.0 if e[1] % 2 == 0 or e[0] < 4 else 0.94)
				q.append(Vector3(cos(a) * r, anneaux[e[0]][1], sin(a) * r))
			st.set_color(teintes[k])
			for v in [q[0], q[1], q[2], q[1], q[3], q[2]]:
				st.set_normal(Vector3.UP)
				st.add_vertex(v)
	return st.commit()


func _physics_process(dt: float) -> void:
	_repos -= dt
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j == null or not j.actif:
		return
	var d := j.global_position - global_position
	var l := Vector2(d.x, d.z).length()
	# en retombant tout près, on est un peu attiré vers la toile
	if j.velocity.y < 0.0 and d.y > -0.3 and d.y < 5.0 and l < rayon + 1.8 and l > rayon * 0.4 and not j.au_sol():
		var v := Vector2(-d.x, -d.z) / l * 15.0 * dt
		j.velocity.x += v.x
		j.velocity.z += v.y
	if _repos <= 0.0 and l < rayon + 0.1 and d.y > -0.5 and d.y < 0.35 and j.velocity.y <= 0.5:
		_repos = 0.25
		_elan = -8.0
		j.rebondir(rebond)
		if guide:
			j.velocity.x = -d.x / 1.1
			j.velocity.z = -d.z / 1.1
			j.elan = 0.0
		Sons.jouer("boing", -4.0, clampf(1.35 - rebond * 0.035, 0.65, 1.3))
		Etincelles.creer(get_parent(), global_position + Vector3(d.x, 0.1, d.z), ROSE, 14, 4.0, 0.09)


func _process(dt: float) -> void:
	if absf(_creux) < 0.001 and absf(_elan) < 0.01:
		return
	_elan += (-170.0 * _creux - 6.0 * _elan) * dt
	_creux += _elan * dt
	_toile.scale.y = 1.0 - _creux * 4.0
	_toile.position.y = _creux * 0.6
