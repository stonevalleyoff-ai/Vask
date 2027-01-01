class_name Couveuse
extends Node3D
## La bête qui couve sous les Forges. Tant que Soren est loin, c'est un rocher qui respire. Quand il passe au-dessus d'elle, elle ouvre un œil, et le feu lui monte sous la peau.
## Les cloches la réveillent pour de bon : à la troisième, elle appelle, et elle plonge. On ne la revoit plus ici.
## À partir de quelle distance (à plat) elle le sent.
@export var portee := 34.0
## Retenu quand elle est partie.
const PARTIE := "couveuse_partie"
var _mat: ShaderMaterial
var _lac: ShaderMaterial
var _t := 0.0
var _oeil := 0.0
var _veut := 0.0
var _avant := 0.0
var _sursaut := 0.0
var _plonge := -1.0
var _pos := Vector3.ZERO
var _base := Basis.IDENTITY
var _region: Region
var _bete := Vector3.ZERO


func _ready() -> void:
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	_mat = ($couveuse as MeshInstance3D).material_override
	_lac = (get_node("../feu_lac") as MeshInstance3D).material_override
	_bete = _lac.get_shader_parameter("bete")
	_pos = position
	_base = basis
	if _region.fait(PARTIE):
		_finir()


func _finir() -> void:
	visible = false
	set_process(false)
	_lac.set_shader_parameter("bete", Vector3(0, 0, 0.01))


## Une cloche a sonné : elle lève la tête, et gronde.
func sursauter(n: int) -> void:
	if _plonge >= 0.0 or not visible:
		return
	_sursaut = 1.0
	_veut = 1.0
	await get_tree().create_timer(0.9).timeout
	Sons.jouer_ici("couveuse_cri", to_global(Vector3(0, 3, 12)), 4.0 + n, 1.18 - 0.08 * n)
	_region.joueur.secouer(0.25)


func plonger() -> void:
	if _plonge >= 0.0 or not visible:
		return
	_sursaut = 1.0
	await get_tree().create_timer(1.2).timeout
	Sons.jouer("couveuse_cri", 2.0, 0.92)
	_region.joueur.secouer(0.6)
	_plonge = 0.0
	_region.faire(PARTIE)


func _process(dt: float) -> void:
	_t += dt * (0.55 + 0.5 * _oeil)
	_sursaut = move_toward(_sursaut, 0.0, dt * 0.22)
	# une longue inspiration, un temps d'arrêt, un souffle court
	var c := fmod(_t, TAU)
	if c < _avant and _plonge < 0.0:
		# de près, on l'entend prendre son air
		Sons.jouer_ici("couveuse", to_global(Vector3(0, 3, 14)), 2.0, 1.0)
	_avant = c
	var s := sin(c) if c < PI * 0.5 else (1.0 if c < PI * 0.8 else cos((c - PI * 0.8) / 1.2))
	var d := _region.joueur.global_position - global_position
	_veut = maxf(1.0 - smoothstep(portee * 0.72, portee, Vector2(d.x, d.z).length()), 1.0 if _sursaut > 0.05 or _plonge >= 0.0 else 0.0)
	_oeil = move_toward(_oeil, _veut, dt * ((1.4 if _sursaut > 0.0 else 0.35) if _veut > _oeil else 0.12))
	# surprise, elle soulève l'avant, et retombe
	var leve := smoothstep(0.0, 1.0, _sursaut) * sin(minf(1.0, (1.0 - _sursaut) * 2.5) * PI * 0.5)
	var p := _pos + Vector3(0, 1.6 * leve, 0)
	var b := _base * Basis(Vector3.RIGHT, -0.10 * leve)
	if _plonge >= 0.0:
		_plonge += dt
		# elle se dresse, puis le dos passe, et la braise se referme
		var h := sin(clampf(_plonge / 2.2, 0.0, 1.0) * PI * 0.5)
		var q := smoothstep(2.0, 6.2, _plonge)
		p += Vector3(0, 3.4 * h - 21.0 * q, 0) + _base.z.normalized() * (5.0 * q)
		b = b * Basis(Vector3.RIGHT, -0.24 * h + 0.62 * q)
		if _plonge > 2.6 and _plonge - dt <= 2.6:
			Sons.jouer("braise_plonge", 0.0, 0.8)
			_region.joueur.secouer(0.8)
			for i in 5:
				Etincelles.creer(_region, _pos + Vector3(randf_range(-9, 9), 1.5, randf_range(-12, 12)), Color("ff8a2c"), 30, 15.0, 0.35)
		_lac.set_shader_parameter("bete", Vector3(_bete.x, _bete.y, _bete.z * (1.0 + 0.9 * sin(q * PI)) * (1.0 - smoothstep(6.0, 11.0, _plonge)) + 0.01))
		if _plonge > 11.0:
			_finir()
			_region.hud.dire("Là où elle couvait, il n'y a plus que la braise.", 5.0)
			return
	position = p
	basis = b
	_mat.set_shader_parameter("souffle", s)
	_mat.set_shader_parameter("ouvert", _oeil * (0.0 if fmod(_t, 9.0) < 0.12 else 1.0))
	_mat.set_shader_parameter("colere", _oeil + _sursaut)
