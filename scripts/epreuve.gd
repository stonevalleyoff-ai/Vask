class_name Epreuve
extends Node3D
## Salle d'épreuve oumée : un lieu à part, fait pour essayer un seul pouvoir. Ici, le portail.
## Quatre épreuves, puis une grande salle libre. Tomber ramène au début de l'épreuve en cours.

const SALLES := [
	[Vector3(0, 0.05, 4.5), 99.0, "Ouvre deux portails, puis traverse"],
	[Vector3(0, 0.05, -32.5), -31.0, "Monte sur la corniche"],
	[Vector3(4.5, 8.05, -59), -57.0, "Tombe de haut : l'élan te suit"],
	[Vector3(0, 6.05, -100), -98.0, "Ouvre la porte en tirant à travers les portails"],
	[Vector3(0, 6.05, -121), -119.0, "Salle libre : essaie ce que tu veux"]]
const CONSEILS := [
	"Vise la pierre claire et tire un portail. Un second, ailleurs, et le passage est ouvert.",
	"Un portail en bas, un portail en haut.",
	"Un portail tout au fond du puits, l'autre sur la dalle claire, en haut, au-dessus du balcon.",
	"Tes tirs passent aussi par les portails. Cherche la cible derrière la fenêtre.",
	"Sol, plafond, murs : tout est clair ici. Les pinces peuvent aussi lancer les caisses au travers."]
var _salle := -1
var _sort := false
var _fond := 0.0                      # temps passé au fond du puits
@onready var joueur: Joueur = $Joueur
@onready var hud: CanvasLayer = $HUD
@onready var portails: Portails = $Portails


func _ready() -> void:
	joueur.message.connect(hud.dire)
	joueur.reprise_lacet = 0.0
	for t in [$Sortie, $Debut]:
		t.active.connect(_sortir if t == $Sortie else _recommencer)
	_volants()
	# la pierre d'ici est neuve, et la lumière court le long des lignes
	for m in $Habits.find_children("*", "MeshInstance3D", true, false):
		if m.mesh and m.mesh.surface_get_material(0) is ShaderMaterial:
			m.mesh.surface_get_material(0).set_shader_parameter("pouls", 1.0)
			m.mesh.surface_get_material(0).set_shader_parameter("fissures", 0.25)
			break
	$HUD._voile = 1.0
	_entrer(0)


## De grands solides qui tournent lentement dans le vide.
func _volants() -> void:
	var r := RandomNumberGenerator.new()
	r.seed = 5
	for q in [[-24, 9, -14, 3.4], [26, 4, -26, 4.4], [-27, -6, -48, 5.2], [30, 16, -72, 3.8], [-26, 20, -86, 4.6], [34, -9, -100, 5.6], [-34, 6, -128, 4.2], [18, -14, -18, 2.6]]:
		var m := MeshInstance3D.new()
		m.mesh = Bloc.boite(Vector3.ONE * q[3], Bloc.Matiere.PALE if r.randf() < 0.5 else Bloc.Matiere.DORE)
		m.material_override = Bloc.peint()
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.position = Vector3(q[0], q[1], q[2])
		m.rotation = Vector3(r.randf() * TAU, r.randf() * TAU, 0.6)
		$Volants.add_child(m)


func _entrer(i: int) -> void:
	_salle = i
	joueur.reprise = SALLES[i][0]
	hud.objectif(SALLES[i][2])
	hud.dire(CONSEILS[i], 6.0)


func _physics_process(dt: float) -> void:
	var p := joueur.global_position
	for i in range(SALLES.size() - 1, maxi(_salle, 0), -1):
		if p.z < SALLES[i][1] and p.y > SALLES[i][0].y - 1.0 and joueur.au_sol():
			_entrer(i)
			break
	# au fond du puits sans portail : la salle le remonte
	_fond = _fond + dt if joueur.au_sol() and p.y < SALLES[maxi(_salle, 0)][0].y - 10.0 else 0.0
	if p.y < -34.0 or _fond > 1.6:
		_fond = 0.0
		joueur.reapparaitre()
		if portails.charges < 2:
			portails.recharger(2)


func _process(dt: float) -> void:
	for m in $Volants.get_children():
		m.rotate(Vector3(0.3, 1, 0.2).normalized(), dt * 0.12)


func _sortir() -> void:
	if _sort:
		return
	_sort = true
	hud.noir = true
	await get_tree().create_timer(0.7).timeout
	get_tree().change_scene_to_file("res://scenes/dunes.tscn")


func _recommencer() -> void:
	portails.fermer()
	portails.charges = 4
	joueur.reprise = SALLES[0][0]
	joueur.reapparaitre()
	_salle = -1
	_entrer(0)
