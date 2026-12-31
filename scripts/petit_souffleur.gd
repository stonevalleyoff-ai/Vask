class_name PetitSouffleur
extends Node3D
## Le petit, dans son nid de verre. Il dort, et il souffle déjà : des bulles minuscules, sans braise, qui se défont en montant.

const MODELE := preload("res://modeles/souffleuse.glb")
@export var echelle := 0.62
var _anime: AnimeOs
var _t := 0.0
var _bulle: MeshInstance3D
var _u := 0.0
var _eveil := 0.0


func _ready() -> void:
	add_to_group("scannables")
	var m: Node3D = MODELE.instantiate()
	m.scale = Vector3.ONE * echelle
	m.position.y = -0.38 * echelle
	add_child(m)
	_anime = AnimeOs.new(m)
	_anime.teinter("petite_souffleuse", Color(1.55, 1.42, 1.30), 0.7, Color(1.0, 0.72, 0.48), 0.42)
	_bulle = MeshInstance3D.new()
	_bulle.mesh = SphereMesh.new()
	_bulle.mesh.radius = 0.5
	_bulle.mesh.height = 1.0
	_bulle.mesh.radial_segments = 14
	_bulle.mesh.rings = 7
	_bulle.material_override = ShaderMaterial.new()
	_bulle.material_override.shader = load("res://shaders/bulle.gdshader")
	_bulle.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_bulle)
	_anime.poser(_pose(), 1.0)


func centre() -> Vector3:
	return global_position + Vector3(0, 0.5, 0)


func fiche() -> Array:
	return ["petit_souffleur", "Son petit", "Il n'a pas encore de verre sur le dos. Les pousses, autour du nid, sont de lui. Elles sont toutes de travers."]


func _pose() -> Dictionary:
	var r := sin(_t * 1.4) * 0.05
	var e := _eveil
	return {"buste": Vector3(0.20 + r, 0.2, 0), "cou": Vector3(0.42 - 0.75 * e, 0.35, 0), "tete": Vector3(0.12 - 0.3 * e, 0.35 + 0.12 * sin(_t * 0.9) * e, 0.1), "trompe": Vector3(-0.35 + 0.15 * sin(_t * 5.0) * e, 0.3, 0),
		"brasG": Vector3(-0.95, 0, 0.35), "avantG": Vector3(-0.55, 0, 0), "mainG": Vector3(1.2, 0, 0), "brasD": Vector3(-0.95, 0, -0.35), "avantD": Vector3(-0.55, 0, 0), "mainD": Vector3(1.2, 0, 0),
		"cuisseG": Vector3(-0.9, 0, 0.3), "tibiaG": Vector3(1.3, 0, 0), "piedG": Vector3(-0.5, 0, 0), "cuisseD": Vector3(-0.9, 0, -0.3), "tibiaD": Vector3(1.3, 0, 0), "piedD": Vector3(-0.5, 0, 0), "queue1": Vector3(0, 0.6, 0), "queue2": Vector3(0, 0.8, 0)}


func _process(dt: float) -> void:
	if not is_visible_in_tree():
		return
	_t += dt
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	# il lève la tête si l'on vient doucement ; si l'on court, il se cache
	var pres := j != null and j.global_position.distance_to(global_position) < 4.5 and j.velocity.length() < 4.0
	_eveil = move_toward(_eveil, 1.0 if pres else 0.0, dt * 0.8)
	_anime.poser(_pose(), 1.0 - exp(-4.0 * dt))
	_anime.sq.set_bone_pose_scale(_anime.os["gorge"], Vector3.ONE * (1.0 + 0.22 * sin(_t * 1.4)))
	_u += dt / 4.5
	if _u > 1.0:
		_u = 0.0
		if j and j.global_position.distance_to(global_position) < 12.0:
			Sons.jouer_ici("bulle", global_position, -10.0, 1.7)
	var b := Vector3(0.45, 0.68 + 0.48 * _eveil, 1.80) * echelle
	_bulle.position = b + Vector3(0.12 * sin(_u * 9.0), maxf(0.0, _u - 0.35) * 2.6, 0.1)
	_bulle.scale = Vector3.ONE * 0.34 * smoothstep(0.0, 0.35, _u) * (1.0 - smoothstep(0.94, 1.0, _u))
