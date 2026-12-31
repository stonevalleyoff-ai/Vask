extends SceneTree
## Range les nombres au hasard des pierres (/tmp/pierres.bin, écrit par canyon_dedans.py) : 32 x 1024, sans compression ni flou.
func _initialize() -> void:
	var i := Image.create_from_data(32, 1024, false, Image.FORMAT_RGBA8, FileAccess.get_file_as_bytes("/tmp/pierres.bin"))
	print("pierres ", ResourceSaver.save(ImageTexture.create_from_image(i), "res://scenes/region/pierres.res", ResourceSaver.FLAG_COMPRESS))
	quit()
