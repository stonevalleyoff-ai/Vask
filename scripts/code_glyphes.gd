class_name CodeGlyphes
extends Node3D
## Quatre signes à toucher dans le bon ordre. L'ordre change à chaque visite : seul le fantôme d'un Oumé le montre.
## Les signes et le fantôme sont ses enfants ; le fantôme s'arrête devant chacun.

signal ouvert
@export var porte: NodePath
@export var recul := 1.5              # à quelle distance des signes le fantôme se tient
var ordre: Array[Glyphe] = []
var fini := false
var _n := 0
var _fantome: PetitOume


func _ready() -> void:
	for c in get_children():
		if c is Glyphe:
			ordre.append(c)
			c.touche.connect(_touche)
	ordre.shuffle()
	_fantome = PetitOume.new()
	_fantome.pause = 0.7
	_fantome.vitesse = 5.2
	_fantome.boucle = false
	var l := PackedVector3Array()
	for g in ordre:
		var p := g.transform * Vector3(0, 0, recul)
		l.append(Vector3(p.x, 0, p.z))
	_fantome.chemin = l
	_fantome.geste.connect(func(i): ordre[i].allumer(0.7))
	add_child(_fantome)


func _touche(g: Glyphe) -> void:
	if fini:
		return
	if g == ordre[_n]:
		g.reste = 60.0
		_n += 1
		if _n >= ordre.size():
			fini = true
			for q in ordre:
				q.reste = 9999.0
			get_node(porte).ouvrir()
			Sons.jouer("porte", -4.0)
			ouvert.emit()
	else:
		_n = 0
		for q in ordre:
			q.reste = 0.0
		Sons.jouer("coupure", -6.0, 0.8)
		get_tree().get_first_node_in_group("joueur").message.emit("Pas dans cet ordre. Regarde le passé.", 2.0)
