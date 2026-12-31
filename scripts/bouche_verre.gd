class_name BoucheVerre
extends Node3D
## Une bouche, au sol de la forêt : la chaleur du four y souffle des bulles, l'une après l'autre. Elles montent droit ; l'Ancre les arrête où l'on veut.

@export var haut := 10.0              # où elles se défont, au-dessus de la bouche
@export var vitesse := 2.1
@export var toutes := 3.4             # secondes entre deux bulles
@export var grosseur := 1.1
var _t := 0.0
var _feu: MeshInstance3D
var _lum: OmniLight3D


func _ready() -> void:
	add_child(ArbreVerre.dessin("bouche"))
	_feu = MeshInstance3D.new()
	_feu.mesh = load(ArbreVerre.DOSSIER % "bouche_feu")
	_feu.material_override = Bloc.peint()
	_feu.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_feu)
	_t = toutes * 0.6
	# quelques-unes sont déjà en route
	var n := int(haut / (vitesse * toutes))
	for i in n:
		_souffler.call_deferred((i + 0.6) * vitesse * toutes)


func _physics_process(dt: float) -> void:
	if not is_visible_in_tree():
		return
	_t += dt
	_feu.scale = Vector3.ONE * (0.82 + 0.30 * smoothstep(0.55, 1.0, _t / toutes))
	if _t >= toutes:
		_t = 0.0
		_souffler(0.0)
		Sons.jouer_ici("bulle", global_position + Vector3.UP, -7.0, 0.55)


func _souffler(h: float) -> void:
	var b := BulleVerre.new()
	b.fixe = false
	b.grosseur = grosseur
	b.vive = Vector3(0, vitesse, 0)
	b.part = 1.0 if h > 0.5 else 0.05
	b.position = position + Vector3(0, 0.7 + h, 0)
	b.plafond = position.y + haut
	get_parent().add_child(b)
	b.reset_physics_interpolation()
