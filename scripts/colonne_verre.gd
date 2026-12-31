class_name ColonneVerre
extends StaticBody3D
## Une colonne du four. Elle arrête le feu un moment, puis elle éclate. La bête en souffle une autre, plus tard, sur la souche.

@export var chaleur_max := 1.5
@export var repousse := 26.0
var debout := true
var chaleur := 0.0
var _t := 0.0
var _corps: MeshInstance3D
var _souche: MeshInstance3D
var _rouge: StandardMaterial3D
var _haut: CollisionShape3D


func _ready() -> void:
	add_to_group("colonnes")
	_corps = ArbreVerre.dessin("colonne")
	add_child(_corps)
	_souche = ArbreVerre.dessin("souche")
	_souche.visible = false
	add_child(_souche)
	_rouge = AnimeOs.voile(Color(1.0, 0.42, 0.10, 0.0))
	for h in [[5.2, 1.15, 2.6], [1.0, 1.35, 0.4]]:
		var f := CollisionShape3D.new()
		f.shape = CylinderShape3D.new()
		f.shape.height = float(h[0]) * 2.0 if h[0] > 2.0 else 1.6
		f.shape.radius = h[1]
		f.position.y = float(h[2]) * 2.0 if h[0] > 2.0 else 0.8
		add_child(f)
		if h[0] > 2.0:
			_haut = f


func toucher(_n: float, p: Vector3) -> void:
	Sons.jouer_ici("tesson1", p, -4.0, 0.6)


## Le feu passe dessus.
func chauffer(dt: float) -> void:
	if not debout:
		return
	chaleur += dt
	_corps.material_overlay = _rouge
	if chaleur >= chaleur_max:
		casser(true)


func casser(blesse: bool) -> void:
	if not debout:
		return
	debout = false
	chaleur = 0.0
	_t = 0.0
	_corps.visible = false
	_souche.visible = true
	_haut.disabled = true
	var o := global_position + Vector3(0, 3.0, 0)
	Sons.jouer_ici("casse_verre1", o, 5.0, 0.5)
	Sons.jouer_ici("explose", o, 0.0, 1.0)
	for h in [1.5, 4.5, 7.5]:
		ExplosionFigee.souffler(get_parent(), global_position + Vector3(0, h, 0), 1.7)
		Etincelles.creer(get_parent(), global_position + Vector3(0, h, 0), Color(0.66, 0.95, 0.82), 16, 9.0, 0.18)
	Effets.ici(self).debris(o, Vector3.UP, Color(0.30, 0.62, 0.50), 20, 8.0, 0.36)
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	var d := j.global_position - global_position
	d.y = 0.0
	j.secouer(clampf(0.7 - d.length() * 0.03, 0.1, 0.6))
	if blesse and d.length() < 3.0 and j.invulnerable <= 0.0:
		j.blesser(9.0, o, o)
		j.pousser(d.normalized() * 7.0 + Vector3(0, 3.0, 0))


func relever() -> void:
	debout = true
	chaleur = 0.0
	_corps.visible = true
	_corps.scale = Vector3(1, 0.05, 1)
	_souche.visible = false
	_haut.disabled = false
	create_tween().tween_property(_corps, "scale", Vector3.ONE, 1.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	Sons.jouer_ici("fige", global_position, 0.0, 0.6)


func _physics_process(dt: float) -> void:
	if debout:
		if chaleur > 0.0:
			chaleur = maxf(0.0, chaleur - dt * 0.35)
			_rouge.albedo_color.a = 0.75 * clampf(chaleur / chaleur_max, 0.0, 1.0)
			if chaleur <= 0.0:
				_corps.material_overlay = null
		return
	_t += dt
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if _t > repousse and Vector2(j.global_position.x - global_position.x, j.global_position.z - global_position.z).length() > 3.0:
		relever()
