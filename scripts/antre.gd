class_name Antre
extends Node3D
## L'antre de la Tympane, entre la grande caverne et les cristaux chanteurs. Le nœud est au centre, au niveau du sol.
## Il tient la herse de cristal qui ferme la sortie, la lumière, et la bête.

@export var sortie := Vector3.ZERO
@export var entree := Vector3.ZERO
const RAYON := 21.0
const NUIT := 0.85
var bete: Tympane
var noir := 0.0
var _region: Grottes
var _dehors := 0.0
var _herse: StaticBody3D
var _carillons: Array[Carillon] = []


func _ready() -> void:
	for c in get_children():
		if c is Carillon:
			_carillons.append(c)
	var p := get_parent()
	while p and not p is Grottes:
		p = p.get_parent()
	_region = p
	# la partie se charge après nous
	await get_tree().process_frame
	if not is_inside_tree() or _region == null or _region.tympane_battue:
		return
	# une partie d'avant la Tympane peut reprendre du mauvais côté : on n'y enferme personne
	var p0 := _region.joueur.global_position
	if not _region.montecharge and not (p0.z > sortie.z and (p0.x < 30.0 or p0.z > -100.0) and p0.x < 47.0):
		_fermer()
	bete = Tympane.new()
	bete.antre = self
	add_child(bete)
	bete.vaincue.connect(_victoire)
	_region.joueur.mort.connect(_rendormir)


func carillons() -> Array[Carillon]:
	return _carillons


## Une rangée de cristaux barre le passage vers la grotte suivante, tant que la bête est là.
func _fermer() -> void:
	_herse = StaticBody3D.new()
	_herse.position = to_local(sortie)
	_herse.add_to_group("lisse")
	var f := CollisionShape3D.new()
	f.shape = BoxShape3D.new()
	f.shape.size = Vector3(9.0, 7.0, 1.3)
	f.position.y = 2.6
	_herse.add_child(f)
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/chanteur.gdshader")
	m.set_shader_parameter("teinte", Vector3(0.52, 0.34, 0.95))
	m.set_shader_parameter("lueur", 0.10)
	var r := RandomNumberGenerator.new()
	r.seed = 12
	for i in 11:
		var d := MeshInstance3D.new()
		d.mesh = load("res://scenes/region/grottes/cristal_chant.res")
		d.material_override = m
		var h := r.randf_range(3.6, 6.4)
		d.scale = Vector3(h * 0.95, h, h * 0.95)
		d.position = Vector3(-4.4 + i * 0.88, -0.5, r.randf_range(-0.5, 0.5))
		d.rotation = Vector3(r.randf_range(-0.16, 0.16), r.randf() * TAU, r.randf_range(-0.22, 0.22))
		_herse.add_child(d)
	add_child(_herse)


func _ouvrir() -> void:
	if _herse == null:
		return
	for i in 7:
		Etincelles.creer(self, sortie + Vector3(-3.6 + i * 1.2, 1.0 + randf() * 3.0, 0), Color("b48cff"), 16, 9.0, 0.24)
	Effets.ici(self).debris(sortie + Vector3(0, 2.0, 0), Vector3(0, 0.3, -1).normalized(), Color(0.52, 0.34, 0.95), 30, 7.0, 0.3)
	Sons.jouer("explose", -5.0, 1.5)
	Sons.jouer("chant", -6.0, 0.6)
	_herse.queue_free()
	_herse = null


func _physics_process(dt: float) -> void:
	if _region == null:
		return
	var j := _region.joueur
	var voulu := 0.0
	if is_instance_valid(bete):
		var d := j.global_position - global_position
		var plat := Vector2(d.x, d.z).length()
		if bete.etat == Tympane.Etat.DORT:
			if j.actif and j.au_sol() and plat < 15.5 and absf(d.y) < 4.0:
				bete.eveiller()
		elif bete.en_combat():
			_dehors = _dehors + dt if plat > 34.0 else 0.0
			if _dehors > 5.0:
				_rendormir()
		if bete.nuit and bete.en_combat():
			voulu = NUIT
	if noir != voulu:
		noir = move_toward(noir, voulu, dt * (1.6 if voulu > noir else 0.6))
	_region.assombrir(noir)


## Soren est tombé, ou il a fui : elle remonte au plafond et attend.
func _rendormir() -> void:
	_dehors = 0.0
	if is_instance_valid(bete) and bete.en_combat():
		bete.rendormir()


func _victoire(p: Vector3) -> void:
	_region.tympane_vaincue(p)
	await get_tree().create_timer(1.2).timeout
	if is_inside_tree():
		_ouvrir()
