extends SceneTree
## Range les écrans trouvés par outils/regard.py : scenes/region/<zone>_regard.res, lu par scripts/regard.gd.
## godot --headless -s outils/regard_range.gd -- dunes_region aqueduc temple


func _initialize() -> void:
	for zone in OS.get_cmdline_user_args():
		var l: Array = JSON.parse_string(FileAccess.get_file_as_string("/tmp/regard_%s_ecrans.json" % zone))
		var f := PackedFloat32Array()
		for b in l:
			f.append_array(PackedFloat32Array(b))
		var o := Resource.new()
		o.set_meta("ecrans", f)
		print(zone, " ", l.size(), " écrans ", ResourceSaver.save(o, "res://scenes/region/%s_regard.res" % zone))
	quit()
