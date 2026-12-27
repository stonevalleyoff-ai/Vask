class_name BlocChute
extends AnimatableBody3D
## Pierre qui tombe sans fin, ou qu'une machine lance en cloche. L'Ancre la fige en l'air : elle devient une plateforme.
## Tant qu'elle tombe, Soren passe au travers : seul un bloc ancré le porte.

@export var taille := Vector3(3, 0.9, 3)
@export var haut := 10.0              # hauteurs de départ et d'arrivée de la chute
@export var bas := -14.0
@export var vitesse := 5.0
@export var decalage := 0.0           # part du trajet déjà faite au départ
@export var vers := Vector3.ZERO      # non nul : lancée en cloche jusque-là, depuis sa place
@export var fleche := 6.0
var rayon := 1.5
var ancre := false
var reste := 0.0
var _u := 0.0
var _base := Vector3.ZERO
var _duree := 1.0
var _mat: StandardMaterial3D
var _halo: MeshInstance3D


func _ready() -> void:
	add_to_group("ancrables")
	add_to_group("remise")
	_base = position
	_u = decalage
	_duree = (haut - bas) / vitesse if vers == Vector3.ZERO else vers.length() / vitesse
	rayon = maxf(taille.x, taille.z) * 0.5
	var f := CollisionShape3D.new()
	f.shape = BoxShape3D.new()
	f.shape.size = taille
	add_child(f)
	_mat = Lisere.habiller(self, taille)
	_halo = MeshInstance3D.new()
	_halo.mesh = TorusMesh.new()
	_halo.mesh.inner_radius = rayon * 1.32
	_halo.mesh.outer_radius = rayon * 1.38
	_halo.mesh.rings = 40
	_halo.mesh.ring_segments = 6
	_halo.material_override = Portail._lueur(Lisere.FIGE)
	_halo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_halo.visible = false
	add_child(_halo)
	collision_layer = 0
	collision_mask = 0
	sync_to_physics = false
	position = _place(_u)


func centre() -> Vector3:
	return global_position


func _place(u: float) -> Vector3:
	if vers == Vector3.ZERO:
		return Vector3(_base.x, lerpf(haut, bas, u), _base.z)
	return _base + vers * u + Vector3(0, 4.0 * fleche * u * (1.0 - u), 0)


func ancrer(t: float) -> void:
	ancre = true
	reste = t
	_halo.visible = true
	_halo.scale = Vector3.ONE * 1.6
	Sons.jouer("fige", -13.0, 1.4)


func lacher() -> void:
	ancre = false
	_halo.visible = false
	collision_layer = 0
	Sons.jouer("pince", -12.0, 0.6)


func remise() -> void:
	if ancre:
		lacher()


func _physics_process(dt: float) -> void:
	if ancre:
		reste -= dt
		if reste <= 0.0:
			lacher()
			return
		if collision_layer == 0:
			# Soren est dedans : on le pose dessus, ou on attend qu'il soit sorti
			var j: Joueur = get_tree().get_first_node_in_group("joueur")
			if j and Lisere.touche(j, global_position, taille):
				if j.global_position.y > global_position.y - 0.6:
					j.global_position.y = global_position.y + taille.y * 0.5 + 0.03
					j._libre = j.global_position
				else:
					return
			collision_layer = 1
		return
	var avant := _u
	_u = fposmod(_u + dt / _duree, 1.0)
	position = _place(_u)
	if _u < avant:
		reset_physics_interpolation()


func _process(dt: float) -> void:
	_halo.scale = _halo.scale.lerp(Vector3.ONE, 1.0 - exp(-9.0 * dt))
	var c := Lisere.VIF
	if ancre:
		c = Lisere.FIGE if reste > 2.0 or fmod(reste, 0.3) > 0.15 else Lisere.DANGER
	_mat.albedo_color = c
	(_halo.material_override as StandardMaterial3D).albedo_color = c
	# elle naît et s'efface aux deux bouts de sa course
	var g := 1.0 if ancre else clampf(minf(_u, 1.0 - _u) * _duree * 2.5, 0.01, 1.0)
	$Dessin.scale = Vector3.ONE * g
	$Filets.scale = Vector3.ONE * g
