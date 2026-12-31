class_name RetourCamp
extends Node
## Le retour au camp, avec l'Ancre et le Grappin. Les dynamiteurs du Boutefeu ont continué sans lui : ils minent la falaise pour faire tomber l'Observatoire.
## Ça saute de loin en loin, de plus en plus près. Une fois la falaise passée, l'explosion reste accrochée au-dessus du camp, arrêtée en plein vol.

const PAROI := -186.5                 # le pied de la falaise, dans le repère des Dunes
const DECALAGE := Vector3(335.5, 12.0, -189.0)      # du repère de l'Observatoire à celui des Dunes
const LIEUX := ["k2", "k3", "k4", "k5", "k6", "k7", "k8"]
const CHARGES := [Vector3(315.2, 0.05, -183.4), Vector3(330.4, 0.05, -182.6), Vector3(311.0, 0.05, -178.6), Vector3(334.6, 0.05, -177.4), Vector3(306.4, 0.05, -184.0)]
var region: Region
var _attente := 1.2
var _dit := false
var _garde := false
var _voyants: Array[OmniLight3D] = []
var _bip := 0.0
var _coup := 0


func _ready() -> void:
	region = get_parent()
	if region.fait("falaise"):
		var e := ExplosionFigee.new()
		e.position = DECALAGE
		region.add_child(e)
		e.deja()
		set_physics_process(false)
		return
	for i in CHARGES.size():
		var c := PieceOumee.new()
		c.forme = "observatoire_pieces/charge"
		c.position = CHARGES[i]
		c.rotation.y = 0.9 * i
		region.add_child(c)
		var l := OmniLight3D.new()
		l.light_color = Color(1.0, 0.35, 0.15)
		l.omni_range = 5.0
		l.position = CHARGES[i] + Vector3(0, 1.3, 0)
		region.add_child(l)
		_voyants.append(l)


func _physics_process(dt: float) -> void:
	if region.en_route or region.salle == null or not region.salle.code in LIEUX:
		return
	var j := region.joueur
	_attente -= dt
	if _attente <= 0.0:
		_attente = randf_range(9.0, 17.0)
		_sauter(j)
	_bip -= dt
	if _bip <= 0.0:
		_bip = 1.1
		for l in _voyants:
			l.light_energy = 1.8
		if region.salle.code == "k8":
			Sons.jouer_ici("bip", CHARGES[_coup % CHARGES.size()], -9.0, 0.9)
	for l in _voyants:
		l.light_energy = move_toward(l.light_energy, 0.0, dt * 4.0)
	if region.salle.code == "k8" and not _garde and region.avec_pirates:
		_garde = true
		_equipe()


func _sauter(j: Joueur) -> void:
	_coup += 1
	var n := 4 if _coup == 1 else 1 + randi() % 2
	for i in n:
		# de la cour, on voit le flanc ouest et le haut de la falaise ; du forage, sa face
		var p := Vector3(randf_range(308, 338), randf_range(16, 46), PAROI)
		if region.salle.code in ["k2", "k3", "k4", "k5", "k6"]:
			p = Vector3(246.8, randf_range(30, 60), randf_range(-232, -194)) if randf() < 0.5 else Vector3(randf_range(256, 322), randf_range(52, 66), PAROI)
		var e := Effets.ici(region)
		ExplosionFigee.souffler(region, p, randf_range(4.0, 6.5))
		ExplosionFigee.projeter(region, p, 6, 3.0, 8.0)
		e.debris(p, Vector3(0, 0.3, 1), Color("2c3348"), 22, 14.0, 0.4)
		e.fumee(p, Vector3(0, 0.5, 1), 8, 3.2, 4.0, 2.6, Color(0.62, 0.50, 0.46))
		e.eclairer(p, Color(1.0, 0.6, 0.25), 6.0, 40.0)
		var d := j.global_position.distance_to(p)
		Sons.jouer("explose", clampf(2.0 - d * 0.09, -16.0, 0.0), randf_range(0.42, 0.6))
		j.secouer(clampf(0.7 - d * 0.006, 0.1, 0.6))
		if i < n - 1:
			await get_tree().create_timer(0.28).timeout
			if not is_inside_tree() or region.en_route:
				return
	Sons.jouer("eboule", -10.0, 0.6)
	if not _dit:
		_dit = true
		j.message.emit("« Encore une ! La tour des petits va finir par tomber ! »", 3.4)
		region.hud.objectif("Ils font sauter la falaise\nL'ascenseur, au pied, tourne encore")


## L'équipe de mise à feu, au pied de la falaise.
func _equipe() -> void:
	for q in [["dur", true, Vector3(319.0, 0.1, -181.6)], ["gars", true, Vector3(326.4, 0.1, -181.2)], ["meneur", false, Vector3(322.6, 0.1, -183.2)], ["bleu", false, Vector3(312.0, 0.1, -181.0)]]:
		var a := Apparition.new()
		a.salle = "k8"
		a.genre = "rodeur"
		a.caractere = q[0]
		a.bouclier = q[1]
		region.add_child(a)
		a.global_position = q[2]
		region._creer(a)
		a.queue_free()
	region.joueur.message.emit("« Pas de flamme près des caisses, j'ai dit ! »", 3.0)
