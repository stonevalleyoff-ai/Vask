class_name CascadeVive
extends BlocChute
## Une eau qui court encore : un rideau qui tombe, ou un torrent. Elle emporte Soren. L'Ancre la fige : elle devient un mur, ou un sol de verre.
## Repère local. Rideau : épais en x, large en z, haut en y. Torrent (couche) : il court vers +x, large en z, peu épais.

@export var couche := false
## La force du courant, en mètres par seconde.
@export var courant := 13.0
## Vrai : une fois prise, on y glisse avec les Semelles de verre.
@export var glissante := false
@export var lumiere := Color(1, 1, 1)
@export var volume := -6.0
var _eau: ShaderMaterial
var _t := randf() * 50.0
var _prise := 0.0
var _bruit: AudioStreamPlayer3D
var _dit := false


func _ready() -> void:
	add_to_group("ancrables")
	add_to_group("remise")
	rayon = clampf(taille.z * 0.5, 1.5, 4.0)
	var f := CollisionShape3D.new()
	f.shape = BoxShape3D.new()
	f.shape.size = taille
	add_child(f)
	_eau = ShaderMaterial.new()
	_eau.shader = load("res://shaders/cascade_vive.gdshader")
	_eau.set_shader_parameter("larg", taille.z)
	_eau.set_shader_parameter("houle", 0.16 if couche else 0.34)
	var m := MeshInstance3D.new()
	m.name = "Nappe"
	m.mesh = _nappe()
	m.material_override = _eau
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)
	if glissante:
		add_to_group("verre")
	collision_layer = 0
	collision_mask = 0
	sync_to_physics = false
	_bruit = AudioStreamPlayer3D.new()
	_bruit.stream = Sons.boucle("torrent")
	_bruit.volume_db = volume
	_bruit.unit_size = 9.0
	_bruit.max_distance = 60.0
	add_child(_bruit)
	_bruit.play.call_deferred()


## Deux nappes pour un rideau (devant, derrière), une seule pour un torrent.
func _nappe() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var long := taille.x if couche else taille.y
	var nl := maxi(2, int(long / 2.0))
	var nw := maxi(4, int(taille.z / 1.1))
	var o := 0
	for s: float in ([1.0] if couche else [1.0, -1.0]):
		for i in nl + 1:
			for k in nw + 1:
				var u := long * i / nl
				var w := float(k) / nw
				var z := (w - 0.5) * taille.z
				# le rideau est un peu bombé
				var bombe := 0.30 * taille.x * cos((w - 0.5) * PI)
				st.set_normal(Vector3.UP if couche else Vector3(s, 0, 0))
				st.set_uv(Vector2(u, w))
				st.set_color(lumiere)
				st.add_vertex(Vector3(u - long * 0.5, taille.y * 0.5 - 0.03, z) if couche else Vector3(s * (taille.x * 0.36 + bombe), long * 0.5 - u, z))
		for i in nl:
			for k in nw:
				var a := o + i * (nw + 1) + k
				for q in [a, a + 1, a + nw + 1, a + 1, a + nw + 2, a + nw + 1]:
					st.add_index(q)
		o += (nl + 1) * (nw + 1)
	return st.commit()


## Le point de l'eau le plus proche du regard : on peut la viser n'importe où.
func centre() -> Vector3:
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j == null:
		return global_position
	var o := to_local(j.camera.global_position)
	var f := (global_basis.inverse() * -j.camera.global_basis.z).normalized()
	var h := taille * 0.5 - Vector3.ONE * 0.2
	var p := o + f * clampf(o.length(), 2.0, 44.0)
	if couche and absf(f.y) > 0.02:
		p = o + f * clampf((taille.y * 0.5 - o.y) / f.y, 1.0, 44.0)
	elif not couche and absf(f.x) > 0.05:
		p = o + f * clampf(-o.x / f.x, 1.0, 44.0)
	return to_global(p.clamp(-h, h))


func ancrer(t: float) -> void:
	ancre = true
	reste = t
	Sons.jouer("fige", -6.0, 0.7)


func lacher() -> void:
	ancre = false
	collision_layer = 0
	Sons.jouer_ici("plouf", centre(), 2.0, 0.6)


## Soren est-il dans l'eau ?
func dedans(j: Joueur, marge := 0.0) -> bool:
	var p := to_local(j.global_position)
	var h := taille * 0.5
	return absf(p.x) < h.x + 0.3 + marge and absf(p.z) < h.z + 0.2 and p.y < h.y - 0.02 and p.y + 1.7 > -h.y


func _physics_process(dt: float) -> void:
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if ancre:
		reste -= dt
		if reste <= 0.0:
			lacher()
		elif collision_layer == 0 and j:
			if dedans(j):
				# pris dedans : un torrent le porte, un rideau le rejette du côté où il allait
				if couche:
					j.global_position.y = to_global(Vector3(0, taille.y * 0.5, 0)).y + 0.03
				else:
					var s := signf(to_local(j.global_position).x)
					j.global_position += global_basis.x * s * (taille.x * 0.5 + 0.45 - absf(to_local(j.global_position).x))
				j._libre = j.global_position
			collision_layer = 1
		return
	if j == null or not j.actif or not dedans(j):
		return
	var c := j.move_and_collide((global_basis.x * courant if couche else Vector3(0, -courant, 0)) * dt)
	if c:
		# contre une pierre, l'eau le fait glisser le long
		j.move_and_collide(c.get_remainder().slide(c.get_normal()))
	if not couche:
		j.velocity.y = minf(j.velocity.y, -4.0)
	if not _dit:
		_dit = true
		j.message.emit("L'eau l'emporte. L'Ancre saurait l'arrêter.", 2.6)


func _process(dt: float) -> void:
	_prise = move_toward(_prise, 1.0 if ancre else 0.0, dt * 4.0)
	_t += dt * (1.0 - _prise) * courant * (0.7 if couche else 1.25)
	_eau.set_shader_parameter("t", _t)
	_eau.set_shader_parameter("fige", _prise)
	_eau.set_shader_parameter("alerte", 1.0 if ancre and reste < 2.5 and fmod(reste, 0.4) > 0.2 else 0.0)
	_bruit.volume_db = lerpf(volume, -60.0, _prise)
