class_name Outil
extends Node3D
## Un pouvoir oumé que la zone confie à Soren. À poser à côté de Joueur et HUD ; un seul par zone.
## Le bouton du Frein (ou G) l'emploie. Chaque pouvoir hérite de ce script.
## Le mettre en marche dépense la charge du canon (joueur.depenser_charge) ; l'arrêter ne coûte rien.

var nom := "Pouvoir"
var teinte := Color("2fd9c6")
var jauge := 1.0                      # de 0 à 1, la barre de la visière
var joueur: Joueur


func _ready() -> void:
	process_physics_priority = 5
	_lier.call_deferred()


func _lier() -> void:
	joueur = get_tree().get_first_node_in_group("joueur")
	joueur.outil = self
	pret()


func pret() -> void:
	pass


func utiliser() -> void:
	pass


## Un appui ferait quelque chose tout de suite.
func utilisable() -> bool:
	return joueur != null and joueur.armee and jauge >= 1.0


## Tout remettre comme au début de l'épreuve.
func remettre() -> void:
	pass


## Dessin dans la visière. bas : sous le viseur ; m : le viseur.
func peindre(v: Control, bas: Vector2, _m: Vector2) -> void:
	v.draw_rect(Rect2(bas.x - 50, bas.y, 100, 5), Color(0.02, 0.05, 0.07, 0.7))
	v.draw_rect(Rect2(bas.x - 50, bas.y, 100.0 * clampf(jauge, 0.0, 1.0), 5), teinte)


## Un trait de lumière, du canon à la cible.
func trait_vers(but: Vector3, c: Color) -> void:
	var de := joueur.noyau.global_position
	var m := MeshInstance3D.new()
	m.mesh = CylinderMesh.new()
	m.mesh.top_radius = 0.035
	m.mesh.bottom_radius = 0.035
	m.mesh.height = maxf(0.1, de.distance_to(but))
	m.mesh.radial_segments = 6
	m.mesh.rings = 1
	m.material_override = Portail._lueur(c.lightened(0.3))
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(m)
	var y := (but - de).normalized()
	var x := y.cross(Vector3.UP if absf(y.y) < 0.95 else Vector3.RIGHT).normalized()
	m.global_transform = Transform3D(Basis(x, y, x.cross(y)), (de + but) * 0.5)
	var t := create_tween()
	t.tween_property(m, "scale", Vector3(0.05, 1, 0.05), 0.22)
	t.tween_callback(m.queue_free)
