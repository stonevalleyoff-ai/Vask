class_name Braisin
extends CharacterBody3D
## Un petit de la Couveuse. Endormi, c'est un bout de basalte qui dépasse du sol. Il se lève quand on approche, se roule en boule, et fonce tout droit.
## Sa carapace renvoie les tirs. Contre un mur il se retourne, le ventre à l'air : c'est là qu'il faut tirer. Le Frein le ralentit aussi.
## Les formes viennent de outils/braisin.py.

enum Etat { DORT, LEVE, GUETTE, SERRE, ROULE, SONNE, MORT }
const PIECES := "res://scenes/region/braisin/%s.res"
const N := 6                     # la tête, quatre anneaux, le croupion
const PAS := 0.27                # d'un anneau à l'autre
const ALLURE := 11.5
@export var vie := 5.0
@export var degats := 9.0
## À quelle distance il sent Soren.
@export var portee := 7.0
var etat := Etat.DORT
var _t := 0.0
var _k := 1.0                    # 1 : en boule, 0 : déplié
var _dos := 0.0                  # 1 : sur le dos
var _tour := 0.0                 # l'angle de la boule
var _dir := Vector3.FORWARD
var _frein := 0.0
var _flash := 0.0
var _marche := 0.0
var _enfoui := 0.55
var _bruit: AudioStreamPlayer3D
var _corps: Node3D
var _seg: Array[Node3D] = []
var _pattes: Array[Node3D] = []
var _mat: ShaderMaterial
var _region: Region
var _lacet := 0.0


func _ready() -> void:
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	add_to_group("cibles")
	add_to_group("freinable")
	add_to_group("scannables")
	collision_layer = 4
	collision_mask = 1
	floor_snap_length = 0.5
	var f := CollisionShape3D.new()
	f.shape = SphereShape3D.new()
	f.shape.radius = 0.5
	f.position.y = 0.5
	add_child(f)
	_mat = ShaderMaterial.new()
	_mat.shader = load("res://shaders/couveuse.gdshader")
	_mat.set_shader_parameter("grain", load("res://modeles/grain_grotte.png"))
	_mat.set_shader_parameter("braise_y", global_position.y - 11.0)
	_mat.set_shader_parameter("petit", 7.0)
	_lacet = rotation.y
	rotation = Vector3.ZERO
	_corps = Node3D.new()
	add_child(_corps)
	for i in N:
		var s := Node3D.new()
		_corps.add_child(s)
		s.add_child(_piece("tete" if i == 0 else ("croupion" if i == N - 1 else "anneau")))
		_seg.append(s)
		if i > 0 and i < N - 1:
			for c: float in [-1.0, 1.0]:
				var q := Node3D.new()
				q.position = Vector3(c * 0.30, -0.06, 0)
				q.scale.x = c
				q.add_child(_piece("patte"))
				s.add_child(q)
				_pattes.append(q)
	_bruit = AudioStreamPlayer3D.new()
	_bruit.stream = Sons.boucle("braisin_roule")
	_bruit.unit_size = 7.0
	_bruit.max_distance = 45.0
	_bruit.volume_db = -60.0
	add_child(_bruit)
	_pos()


func _piece(n: String) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = load(PIECES % n)
	m.material_override = _mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return m


func centre() -> Vector3:
	return global_position + Vector3(0, 0.5 - 0.3 * _enfoui, 0)


func fiche() -> Array:
	return ["braisin", "Braisin", "Petit de la Couveuse. Il dort debout dans le sol, comme un bout de basalte. En boule, rien ne l'entame. Il fonce tout droit : fais-le taper un mur, et tire dans le ventre."]


func freiner(t: float) -> void:
	_frein = t
	Etincelles.creer(get_parent(), centre(), Color("8fe9ff"), 10, 3.0)


func toucher(n: float, p: Vector3) -> void:
	if etat == Etat.MORT:
		return
	if etat == Etat.DORT:
		_reveiller()
	var dur := _k > 0.6 and _dos < 0.5
	_flash = 0.12
	if dur:
		n *= 0.15
		Sons.jouer_ici("ricoche", p, -4.0, 0.9)
		Etincelles.creer(get_parent(), p, Color("ffcf8a"), 6, 5.0, 0.05)
	else:
		if _dos > 0.5:
			n *= 2.5
		Sons.jouer_ici("impact", p, 0.0, 0.8)
		Etincelles.creer(get_parent(), p, Color("ff8a3c"), 10, 6.0, 0.08)
	vie -= n
	if vie <= 0.0:
		_eclater()


func _reveiller() -> void:
	if etat != Etat.DORT:
		return
	_passer(Etat.LEVE, 0.75)
	Sons.jouer_ici("braisin_cri", centre(), 2.0, randf_range(0.92, 1.1))
	Etincelles.creer(get_parent(), global_position + Vector3(0, 0.3, 0), Color("6a5a60"), 14, 4.0, 0.12)


func _passer(e: Etat, t: float) -> void:
	etat = e
	_t = t


func _eclater() -> void:
	etat = Etat.MORT
	_t = 1.2
	collision_layer = 0
	remove_from_group("cibles")
	remove_from_group("freinable")
	_corps.visible = false
	_bruit.stop()
	Sons.jouer_ici("braisin_eclate", centre(), 4.0, randf_range(0.95, 1.1))
	Etincelles.creer(get_parent(), centre(), Color("ff9a3c"), 26, 8.0, 0.11)
	Etincelles.creer(get_parent(), centre(), Color("4a3f4c"), 18, 5.0, 0.20)


func _physics_process(dt: float) -> void:
	_frein -= dt
	_flash -= dt
	if etat == Etat.MORT:
		_t -= dt
		if _t <= 0.0:
			queue_free()
		return
	var j := _region.joueur
	var vers := j.global_position - global_position
	var plat := Vector3(vers.x, 0, vers.z)
	if etat == Etat.DORT:
		if plat.length() < portee and absf(vers.y) < 2.6 and j.actif:
			_reveiller()
		return
	if plat.length() > 60.0:
		return
	var lent := 0.22 if _frein > 0.0 else 1.0
	var d := dt * lent
	_t -= d
	var v := Vector3.ZERO
	match etat:
		Etat.LEVE:
			_enfoui = move_toward(_enfoui, 0.0, d * 1.6)
			_k = move_toward(_k, 0.0, d * 1.9)
			_tourner(plat, d * 2.0)
			if _t <= 0.0:
				_enfoui = 0.0
				_passer(Etat.GUETTE, randf_range(0.5, 1.0))
		Etat.GUETTE:
			_k = move_toward(_k, 0.0, d * 3.0)
			_tourner(plat, d * 4.0)
			if plat.length() > 5.0 and _sol_devant(plat.normalized()):
				v = plat.normalized() * 2.4
			_marche += d * (9.0 if v != Vector3.ZERO else 3.0)
			if _t <= 0.0 and plat.length() < 20.0 and absf(vers.y) < 3.5:
				_passer(Etat.SERRE, 0.5)
				Sons.jouer_ici("braisin_cri", centre(), 0.0, 1.35)
		Etat.SERRE:
			_k = move_toward(_k, 1.0, d * 2.8)
			_tourner(plat, d * 6.0)
			_tour -= d * 26.0 * (1.0 - _t / 0.5)          # il patine sur place avant de partir
			if _t <= 0.0:
				# il vise où Soren va être
				_dir = (plat + Vector3(j.velocity.x, 0, j.velocity.z) * 0.22).normalized()
				_lacet = atan2(_dir.x, _dir.z)
				_passer(Etat.ROULE, 1.7)
				_bruit.play()
		Etat.ROULE:
			var a := ALLURE * clampf(_t * 2.2, 0.0, 1.0)
			v = _dir * a
			_tour -= a * d / 0.5
			_bruit.volume_db = -4.0
			_bruit.pitch_scale = 0.6 + 0.5 * a / ALLURE * lent
			if plat.length() < 1.15 and absf(vers.y) < 1.4:
				j.blesser(degats, global_position)
				_dir = -_dir
				_t = minf(_t, 0.5)
			if _t <= 0.0:
				_passer(Etat.GUETTE, randf_range(0.9, 1.6))
		Etat.SONNE:
			_dos = move_toward(_dos, 1.0 if _t > 0.45 else 0.0, d * 5.0)
			_k = move_toward(_k, 0.15 if _t > 0.45 else 0.5, d * 3.0)
			_marche += d * 22.0
			if _t <= 0.0:
				_dos = 0.0
				_passer(Etat.GUETTE, 0.6)
	if etat != Etat.ROULE:
		_bruit.volume_db = -60.0
	velocity = Vector3(v.x * lent, (-3.0 if is_on_floor() else velocity.y - 24.0 * dt * lent), v.z * lent)
	move_and_slide()
	if etat == Etat.ROULE:
		for i in get_slide_collision_count():
			var n := get_slide_collision(i).get_normal()
			if absf(n.y) < 0.5 and n.dot(_dir) < -0.45:
				_passer(Etat.SONNE, 2.6)
				Sons.jouer_ici("braisin_choc", centre(), 3.0, 1.0)
				Etincelles.creer(get_parent(), centre() + _dir * 0.5, Color("ffcf8a"), 16, 6.0, 0.08)
				velocity = n * 3.0
				break
	# la braise est sa maison : tombé dedans, il y reste
	if _region.salle and global_position.y < _region.salle.fond:
		queue_free()


func _tourner(vers: Vector3, k: float) -> void:
	if vers.length() > 0.3:
		_lacet = lerp_angle(_lacet, atan2(vers.x, vers.z), clampf(k, 0.0, 1.0))


## Il ne marche pas dans le vide ; en boule, il ne choisit plus.
func _sol_devant(d: Vector3) -> bool:
	var o := global_position + d * 1.0 + Vector3(0, 0.6, 0)
	return not get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(o, o - Vector3(0, 1.9, 0), 1)).is_empty()


func _process(_dt: float) -> void:
	if etat == Etat.MORT or etat == Etat.DORT and not _corps.visible:
		return
	_pos()


## Les anneaux le long d'un arc : plat, il marche ; fermé, c'est une boule qui tourne autour de son centre.
func _pos() -> void:
	var th := _k * TAU / N
	var r := PAS / maxf(th, 0.001)
	_corps.rotation = Vector3(0, _lacet, 0)
	var haut := 0.34 + 0.02 * sin(_marche * 2.0)
	# en boule, le centre de l'arc est à mi-hauteur
	var centre_y := lerpf(haut - r, 0.5, smoothstep(0.5, 1.0, _k)) if _k > 0.03 else 0.0
	var tourne := Basis(Vector3.RIGHT, -_tour) if _k > 0.5 else Basis.IDENTITY
	# en se fermant, les plaques s'écartent et se tendent, comme un éventail
	var large := Vector3(1, 1, lerpf(1.0, 2.5, _k))
	var tout := lerpf(1.0, 0.80, _k)
	var dos := Basis(Vector3.BACK, _dos * PI)
	for i in N:
		var s := (N - 1) * 0.5 - i
		var t: Transform3D
		if _k > 0.03:
			var a := s * th
			t = Transform3D(Basis(Vector3.RIGHT, a), Vector3(0, r * cos(a), r * sin(a)))
			t = Transform3D(tourne * t.basis * Basis.from_scale(large * tout), tourne * t.origin * tout)
			t.origin.y += centre_y
		else:
			t = Transform3D(Basis.IDENTITY, Vector3(0, haut, s * PAS))
		# sur le dos, il tourne autour de son long
		t.origin = dos * (t.origin - Vector3(0, 0.4, 0)) + Vector3(0, 0.4, 0)
		t.basis = dos * t.basis
		t.origin.y -= _enfoui
		_seg[i].transform = t
	for i in _pattes.size():
		var c := 1.0 if i % 2 == 0 else -1.0
		var p := _marche + (i / 2) * 1.7 + (PI if c > 0.0 else 0.0)
		_pattes[i].rotation = Vector3(0, sin(p) * 0.5, c * (maxf(0.0, cos(p)) * 0.35 - _k * 0.9 + _dos * 0.3))
	_mat.set_shader_parameter("colere", clampf((1.0 if etat in [Etat.SERRE, Etat.ROULE, Etat.SONNE] else 0.2) + maxf(0.0, _flash) * 9.0, 0.0, 2.0))
	_mat.set_shader_parameter("gel", 1.0 if _frein > 0.0 else 0.0)
