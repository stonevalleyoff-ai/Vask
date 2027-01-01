extends SceneTree
## Range les deux cartes de lumière d'une zone de la Cité (outils/ville_zone.py) : -- <zone>


func _initialize() -> void:
	var z: String = OS.get_cmdline_user_args()[0]
	for n in ["lumiere", "ombre", "lumiere2", "ombre2"]:
		if not FileAccess.file_exists("/tmp/%s.png" % n):
			continue
		var i := Image.load_from_file("/tmp/%s.png" % n)
		ResourceSaver.save(ImageTexture.create_from_image(i), "res://scenes/region/%s/%s.res" % [z, n], ResourceSaver.FLAG_COMPRESS)
	print("cartes de ", z)
	quit()
