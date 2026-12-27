class_name Deluge
extends Node3D
## Le barrage lâche : l'eau noie la station, fait sauter la tôle du canal et court derrière Soren jusqu'à la citerne.
## Elle colle à lui sans jamais le tuer : elle le porte, et lui prend un peu d'énergie.

@export var chemin := PackedVector3Array()
## Mètres du chemin qui longent le lit du canal : le reste traverse le partiteur.
@export var long_canal := 77.0
@export var tole: NodePath
@export var fissures := PackedVector3Array()
const DEGATS := 5.0
var _region: Aqueduc
var _long := PackedFloat32Array()
var _etape := 0                            # 0 rien, 1 ça craque, 2 l'eau court, 3 fini
var _t := 0.0
var _s := -26.0
var _v := 0.0
var _vague: Node3D
var _mats: Array[ShaderMaterial] = []
var _gronde: AudioStreamPlayer
var _coup := 0.0
var _ecume := 0.0


func _ready() -> void:
	var p := get_parent()
	while p and not p is Aqueduc:
		p = p.get_parent()
	_region = p
	var l := 0.0
	for i in chemin.size():
		if i:
			l += chemin[i].distance_to(chemin[i - 1])
		_long.append(l)
	await get_tree().process_frame
	if _region.eau:
		_etape = 3
		get_node(tole).queue_free()
		return
	(_region.get_node("Q3_Station/Pompe") as Pompe).cedee.connect(lancer)


## La pompe a sauté.
func lancer() -> void:
	if _etape:
		return
	_etape = 1
	_t = 0.0
	_region.hud.objectif("Le barrage cède !\nCours, par le canal au nord")
	await get_tree().create_timer(0.7).timeout
	if not is_inside_tree():
		return
	Sons.jouer("eboule", 3.0, 0.7)
	Sons.jouer("grince", 0.0, 0.4)
	_region.hud.dire("Le barrage lâche ! Cours, par le canal !", 4.0)
	_region.joueur.secouer(0.9)
	var t: Node3D = get_node(tole)
	await get_tree().create_timer(0.8).timeout
	if not is_inside_tree():
		return
	var e := Effets.ici(self)
	for k in 6:
		var c := t.global_position + Vector3(randf_range(-2.4, 2.4), randf_range(-2.5, 2.5), 0)
		e.debris(c, Vector3(0, 0.3, -1), Color(0.40, 0.32, 0.28), 10, 9.0, 0.32)
		Etincelles.creer(self, c, Color("bfeee6"), 26, 11.0, 0.2)
	Sons.jouer("crash", 1.0, 0.9)
	t.queue_free()
	# les pirates encore debout sont fauchés par l'eau
	for n: Node3D in get_tree().get_nodes_in_group("pirates"):
		if n.global_position.x < -92.0 and n.global_position.y > -54.0:
			n.toucher(99.0, n.global_position + Vector3(-1, 1, 0))
	_region.couler("station", 9.0)
	_region.get_node("Q3_Station/Bief").viser(_region.get_node("Q3_Station/Bief").haut)
	_fabriquer()
	_etape = 2
	_gronde = AudioStreamPlayer.new()
	_gronde.bus = &"Effets"
	_gronde.stream = Sons.boucle("torrent")
	_gronde.volume_db = -30.0
	add_child(_gronde)
	_gronde.play()


## Le front de la vague : trois rouleaux d'écume qui remplissent le tunnel.
func _fabriquer() -> void:
	_vague = Node3D.new()
	add_child(_vague)
	for k in 3:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var n := 12
		var m := 9
		var pts := []
		for i in n + 1:
			for q in m + 1:
				var x := (float(i) / n * 2.0 - 1.0)
				var u := float(q) / m
				var bosse := 1.0 + 0.22 * sin(x * 7.0 + k * 2.1) + 0.12 * sin(x * 17.0 + u * 5.0 + k)
				var h := sin(minf(1.0, u * 1.25) * PI * 0.5) * (2.7 - k * 0.45) * bosse * (1.0 - 0.30 * x * x)
				# un creux devant, une bosse qui déferle
				pts.append([Vector3(x * 3.25, h - 0.3, 1.9 - k * 1.3 - u * 1.8 + sin(u * PI) * 1.5 * bosse), Vector2(u * 5.0 + k * 3.0, x * 0.5 + 0.5)])
		for i in n:
			for q in m:
				var a := i * (m + 1) + q
				for j in [a, a + 1, a + m + 2, a, a + m + 2, a + m + 1]:
					st.set_color(Color(0.30, 0.33, 0.32, 0.9 if k else 0.7))
					st.set_uv(pts[j][1])
					st.add_vertex(pts[j][0])
		var d := MeshInstance3D.new()
		d.mesh = st.commit()
		var mat := ShaderMaterial.new()
		mat.shader = load("res://shaders/flot.gdshader")
		mat.set_shader_parameter("grain", load("res://modeles/grain_grotte.png"))
		mat.set_shader_parameter("front", 900.0)
		d.material_override = mat
		d.extra_cull_margin = 8.0
		_vague.add_child(d)


func _ici(s: float) -> Vector3:
	if s <= 0.0:
		var d := (chemin[0] - chemin[1]).normalized()
		return chemin[0] + Vector3(d.x, 0, d.z) * -s
	for i in range(1, chemin.size()):
		if s <= _long[i]:
			return chemin[i - 1].lerp(chemin[i], (s - _long[i - 1]) / maxf(0.01, _long[i] - _long[i - 1]))
	return chemin[chemin.size() - 1]


## Où en est Soren le long du chemin.
func _suivre(p: Vector3) -> float:
	var mieux := -999.0
	var dmin := 9.0
	for i in range(1, chemin.size()):
		var a := chemin[i - 1]
		var b := chemin[i]
		var t := clampf((p - a).dot(b - a) / (b - a).length_squared(), 0.0, 1.0)
		var d := p.distance_to(a.lerp(b, t))
		if d < dmin:
			dmin = d
			mieux = lerpf(_long[i - 1], _long[i], t)
	return mieux


func _physics_process(dt: float) -> void:
	if _etape != 2 or _region.en_route:
		return
	_t += dt
	_coup -= dt
	var j := _region.joueur
	var sj := _suivre(j.global_position)
	var fin := _long[_long.size() - 1]
	if sj < -900.0 and _s < 2.0:
		# Soren traîne dans la station : l'eau pousse au portail, puis s'en va sans lui
		_s = minf(_s + 9.0 * dt, -1.0 if _t < 22.0 else 3.0)
	else:
		var devant := (sj if sj > -900.0 else _s + 14.0) - _s
		var but := clampf(5.5 + (devant - 3.0) * 0.85, 7.5, 25.0)
		_v = move_toward(_v, but, 16.0 * dt)
		_s += _v * dt
	var p := _ici(_s)
	var av := (_ici(_s + 1.2) - _ici(_s - 0.4)).normalized()
	_vague.global_transform = Transform3D(Basis.looking_at(-av, Vector3.UP), p + Vector3(0, 0.12 * sin(_t * 9.0), 0))
	_region.pousser_front("canal", clampf(_s, 0.0, long_canal + 3.0))
	if _s > long_canal - 4.0:
		_region.pousser_front("partiteur", _s - long_canal + 4.0)
	if _s > long_canal + 9.0:
		_region.pousser_front("citerne", _s - long_canal - 9.0)
	var d := j.global_position.distance_to(p)
	_gronde.volume_db = lerpf(-24.0, 0.0, clampf(1.0 - (d - 3.0) / 30.0, 0.0, 1.0))
	j.secouer(clampf(0.22 - d * 0.012, 0.0, 0.2))
	_ecume -= dt
	if _ecume <= 0.0:
		_ecume = 0.07
		Etincelles.creer(self, p + av * 1.5 + Vector3(randf_range(-2, 2), randf_range(0.5, 2.4), randf_range(-1, 1)), Color("d6f5ee"), 9, 8.0, 0.17)
	if sj > -900.0 and sj < _s + 1.9 and sj > _s - 6.0 and j.global_position.y < p.y + 3.6:
		# prise : elle le porte
		var v := av * maxf(17.0, _v)
		j.velocity.x = move_toward(j.velocity.x, v.x, 60.0 * dt)
		j.velocity.z = move_toward(j.velocity.z, v.z, 60.0 * dt)
		j.velocity.y = maxf(j.velocity.y, 0.4)
		if _coup <= 0.0:
			_coup = 0.9
			j.energie = maxf(12.0, j.energie - DEGATS)
			j.secouer(0.6)
			Sons.jouer("plouf", 0.0, 0.7)
	if _s >= fin:
		_finir(p)


func _finir(p: Vector3) -> void:
	_etape = 3
	for i in 4:
		Etincelles.creer(self, p + Vector3(randf_range(-2, 2), 1.0, randf_range(-2, 2)), Color("d6f5ee"), 46, 12.0, 0.24)
	Sons.jouer("plouf", 2.0, 0.55)
	_vague.queue_free()
	create_tween().tween_property(_gronde, "volume_db", -50.0, 3.0)
	_region.eau_revenue()
