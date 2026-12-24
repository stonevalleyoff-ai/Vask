class_name Region
extends Node3D
## Région des Dunes de verre : suit la salle où l'on se trouve, les reprises, les pirates et les objets.

const RODEUR := preload("res://scenes/rodeur.tscn")
const FERRAILLEUR := preload("res://scenes/ferrailleur.tscn")

@export var avec_pirates := true
var salle: Salle
var vues := 0
var temps := 0.0
var _dehors := 0.0
var _salles: Array[Salle] = []
@onready var joueur: Joueur = $Joueur
@onready var hud: CanvasLayer = $HUD


func _ready() -> void:
	joueur.message.connect(hud.dire)
	for s in $Salles.get_children():
		_salles.append(s)
	for o in $Objets.get_children():
		o.pris.connect(_pris)
	joueur.orienter($Salles.get_child(0).lacet)


func _physics_process(dt: float) -> void:
	temps += dt
	var p := joueur.global_position
	var pres := false
	var ici: Salle = null
	for s in _salles:
		if s.contient(p + Vector3(0, 0.5, 0)):
			ici = s
			break
		pres = pres or s.contient(p, 14.0)
	if ici and ici != salle:
		_entrer(ici)
	_dehors = 0.0 if ici or pres else _dehors + dt
	if salle and (p.y < salle.fond or _dehors > 0.6):
		_dehors = 0.0
		if p.y < salle.fond:
			joueur.energie = maxf(1.0, joueur.energie - 8.0)
		joueur.reapparaitre("" if p.y < salle.fond else "Rien par ici pour l'instant.")


func _entrer(s: Salle) -> void:
	salle = s
	joueur.reprise = s.depart
	joueur.reprise_lacet = s.lacet
	if not s.vue:
		s.vue = true
		vues += 1
		hud.dire(s.nom, 2.6)
		if avec_pirates:
			_reveiller(s.code)
	hud.objectif("%s\nSalles découvertes : %d sur %d" % [s.conseil if s.conseil != "" else s.nom, vues, _salles.size()])


func _reveiller(code: String) -> void:
	for a in $Pirates.get_children():
		if a is Apparition and a.salle == code:
			var e: Pirate = (FERRAILLEUR if a.ferrailleur else RODEUR).instantiate()
			e.position = a.global_position
			add_child(e)


func _pris(o: Objet) -> void:
	if o.genre == Objet.Genre.FREIN:
		var m := int(temps) / 60
		joueur.message.emit(o.texte + "\nTrajet jusqu'ici : %d min %02d." % [m, int(temps) % 60], 9.0)
