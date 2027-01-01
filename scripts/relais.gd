class_name Relais
extends Node3D
## Le Relais de la Main Noire : Soren s'assoit devant, et il entend le chef. Puis quelqu'un d'autre, sur la même fréquence. Puis toutes les cornes.
const DIT := [
	[0.6, "Le poste grésille. Une voix, très loin.", 2.6],
	[3.6, "« … Livrez le Cœur. Sans délai. »", 3.0],
	[7.2, "« Si Delk échoue, remplacez-la. »", 3.4],
	[12.4, "Un silence. Puis une autre voix, tout près du micro.", 2.6],
	[15.4, "« Reçu. »", 2.2],
	[18.2, "C'était Maar. Elle écoutait, elle aussi.", 3.4],
	[22.0, "Une lampe s'allume sur le poste. On sait que quelqu'un d'autre était là.", 3.4],
]
var _t := -1.0
var _i := 0
var _region: Region


func _ready() -> void:
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	add_to_group("scannables")


func centre() -> Vector3:
	return global_position + Vector3(0, 1.4, -1.2)


func _physics_process(dt: float) -> void:
	if _t < 0.0:
		if not _region.fait("fb_relais") and _region.joueur.actif and _region.joueur.global_position.distance_to(global_position) < 2.4:
			_t = 0.0
			Sons.jouer_ici("parasites", centre(), -2.0, 1.0)
		return
	_t += dt
	if _i < DIT.size() and _t >= DIT[_i][0]:
		_region.hud.dire(DIT[_i][1], DIT[_i][2])
		if _i in [1, 2, 4]:
			Sons.jouer_ici("radio%d" % randi_range(1, 3), centre(), 0.0, 0.7 if _i < 4 else 1.15)
		_i += 1
		if _i == DIT.size():
			_region.faire("fb_relais")
	if _i >= DIT.size() and _t > 25.0:
		_t = -1.0
		_i = 0
		_region.faire("fb_alerte")
		var l := []
		for c: CorneBrume in get_tree().get_nodes_in_group("cornes"):
			if not c.cassee:
				l.append(c.global_position - Vector3(0, 1.0, 0))
				c.sonner(40.0)
		Sons.jouer("couveuse_cri", 2.0, 0.85)
		_region.joueur.secouer(0.5)
		_region.hud.dire("Toutes les cornes hurlent en même temps. Elle arrive. Sors de là.", 5.0)
		get_tree().call_group("traqueuse", "rager", l)
		set_physics_process(false)


func fiche() -> Array:
	return ["relais", "Le Relais", "Le poste par où le chef parle. Personne, ici, ne l'a jamais vu. Ils baissent la voix même pour dire « lui »."]
