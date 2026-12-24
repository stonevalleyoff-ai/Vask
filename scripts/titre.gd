extends Control
## Écran de départ : choix de la zone à essayer.

func _ready() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	Input.emulate_mouse_from_touch = true
	$Boite/Region.pressed.connect(_aller.bind("res://scenes/region/dunes_region.tscn"))
	$Boite/Essai.pressed.connect(_aller.bind("res://scenes/dunes.tscn"))
	$Boite/Region.grab_focus()


func _aller(scene: String) -> void:
	$Boite/Region.disabled = true
	$Boite/Essai.disabled = true
	$Boite/Etat.text = "Chargement..."
	await get_tree().process_frame
	await get_tree().process_frame
	Input.emulate_mouse_from_touch = false
	get_tree().change_scene_to_file(scene)
