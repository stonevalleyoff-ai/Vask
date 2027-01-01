class_name DalleBraise
extends AnimatableBody3D
## Une pierre posée sur la braise. Elle s'enfonce un peu sous Soren. Quand la bête mord à côté ou passe dessus, elle coule ; elle remonte plus tard, ou pas du tout si « casse ».
## L'origine est au milieu du dessus.

@export var rayon := 1.95
@export var haut := 1.5
## Coulée, elle ne revient que quand Soren reprend au dernier repère.
@export var casse := false
## Une planche plutôt qu'une pierre : longueur, hauteur, largeur. L'origine reste au milieu du dessus.
@export var boite := Vector3.ZERO
const RETOUR := 9.0
var _y := 0.0
var _poids := 0.0
var _coule := 0.0
var _vers := 0.0
var _t := 0.0
var _region: Region


func _ready() -> void:
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	sync_to_physics = false
	add_to_group("dalles_braise")
	add_to_group("lisse")
	_y = position.y
	var f := CollisionShape3D.new()
	f.shape = CylinderShape3D.new()
	f.shape.radius = rayon
	f.shape.height = haut
	f.position.y = -haut * 0.5
	if boite != Vector3.ZERO:
		f.shape = BoxShape3D.new()
		f.shape.size = Vector3(boite.x, haut, boite.z)
	add_child(f)
	(_region.get_node("Joueur") as Joueur).mort.connect(_revenir)


func couler() -> void:
	if _vers > 0.0:
		return
	_vers = 1.0
	_t = RETOUR
	Etincelles.creer(_region, global_position, Color("ff8a2c"), 16, 7.0, 0.16)
	Sons.jouer_ici("braisin_choc", global_position, 2.0, 0.6)


func _revenir() -> void:
	_vers = 0.0
	if casse:
		_coule = 0.0


func _physics_process(dt: float) -> void:
	var j := _region.joueur
	var d := j.global_position - global_position
	var dessus := j.au_sol() and absf(d.y) < 0.3 and Vector2(d.x, d.z).length() < rayon + 0.3
	if boite != Vector3.ZERO:
		var l := to_local(j.global_position)
		dessus = j.au_sol() and absf(d.y) < 0.3 and absf(l.x) < boite.x * 0.5 + 0.2 and absf(l.z) < boite.z * 0.5 + 0.2
	_poids = move_toward(_poids, 1.0 if dessus else 0.0, dt * 3.0)
	if _vers > 0.0 and not casse:
		_t -= dt
		if _t <= 0.0:
			_vers = 0.0
	_coule = move_toward(_coule, _vers, dt * (0.9 if _vers > _coule else 0.45))
	var mou := 1.0 if boite == Vector3.ZERO else 0.22          # une planche reste au ras des autres, sinon on bute
	position.y = _y - 0.14 * mou * _poids + 0.05 * mou * sin(Time.get_ticks_msec() * 0.0011 + _y + position.x) - smoothstep(0.0, 1.0, _coule) * 6.5
