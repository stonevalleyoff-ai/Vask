class_name SceauVerre
extends StaticBody3D
## Le sceau de la forêt : trois couronnes de verre, bien trop épaisses pour une seule bulle. Il cède si toute la ligne éclate d'un coup.
## Chaque tiers de la ligne allume un cercle : on voit ce qu'il manque.

signal brise
@export var besoin := 22
var ouvert := false
var _feux: Array[MeshInstance3D] = []
var _allumes := 0
var _attente := false
var _t := 0.0


func _ready() -> void:
	add_to_group("souffles")
	add_child(ArbreVerre.dessin("sceau"))
	for i in 3:
		var m := MeshInstance3D.new()
		m.mesh = load(ArbreVerre.DOSSIER % ("sceau_%d" % i))
		m.material_override = AnimeOs.voile(Color(1.0, 0.55, 0.20, 0.16))
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(m)
		_feux.append(m)
	var f := CollisionShape3D.new()
	f.shape = BoxShape3D.new()
	f.shape.size = Vector3(8.8, 8.8, 0.7)
	add_child(f)


func toucher(_n: float, p: Vector3) -> void:
	Sons.jouer_ici("tesson2", p, -3.0, 0.5)


func recevoir_souffle(p: Vector3, _f: float, _b: Node) -> void:
	if p.distance_to(global_position) < 6.6:
		_attente = true


## Il compte pendant que ça saute, et décide quand ça se tait.
func _physics_process(dt: float) -> void:
	if ouvert:
		return
	if _attente:
		var n := clampi(int(BulleVerre.ligne * 3.0 / besoin), 0, 3)
		while _allumes < n:
			_feux[_allumes].material_override.albedo_color.a = 0.95
			Sons.jouer("fige", -2.0, 0.6 + 0.2 * _allumes)
			_allumes += 1
		_t = 0.0 if BulleVerre.maintenant() - BulleVerre.dernier < 0.55 else _t + dt
		if _t > 0.35:
			_attente = false
			if BulleVerre.ligne >= besoin:
				_ceder()
			else:
				get_tree().get_first_node_in_group("joueur").message.emit(["Le verre a vibré, à peine. Une bulle ne suffit pas : il faudrait toute la ligne, d'un seul coup.", "Un cercle s'est allumé, puis plus rien. La ligne est coupée, quelque part dans la forêt.", "Deux cercles sur trois. Il reste un trou dans la ligne.", ""][mini(_allumes, 3)], 5.0)
				_t = 0.0
	elif _allumes > 0:
		_t += dt
		if _t > 3.0:
			for m in _feux:
				m.material_override.albedo_color.a = move_toward(m.material_override.albedo_color.a, 0.16, dt * 0.8)
			if _t > 4.2:
				_allumes = 0
				_t = 0.0


func _ceder() -> void:
	ouvrir()
	var o := global_position
	Sons.jouer("explose", 3.0, 0.45)
	Sons.jouer_ici("casse_verre1", o, 7.0, 0.4)
	Sons.jouer_ici("eboule", o, 4.0, 0.7)
	ExplosionFigee.souffler(get_parent(), o + Vector3(0, 0, 1.5), 6.5)
	for k in 4:
		ExplosionFigee.souffler(get_parent(), o + Vector3(cos(k * 1.57 + 0.4) * 3.2, sin(k * 1.57 + 0.4) * 2.6, 1.0), 3.2)
	ExplosionFigee.projeter(get_parent(), o, 16, 3.4, 8.0)
	Etincelles.creer(get_parent(), o, Color(0.66, 0.95, 0.82), 70, 14.0, 0.25)
	Effets.ici(self).debris(o, Vector3.BACK, Color(0.30, 0.62, 0.50), 30, 10.0, 0.42)
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	j.secouer(1.0)
	brise.emit()


func ouvrir() -> void:
	ouvert = true
	visible = false
	collision_layer = 0
	remove_from_group("souffles")
