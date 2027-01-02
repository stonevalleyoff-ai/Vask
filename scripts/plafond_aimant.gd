class_name PlafondAimant
extends Solide
## Les plaques de fer où les Semelles magnétiques collent : une grande forme solide, comme Solide, mais dans le groupe « aimant ».


func _ready() -> void:
	super()
	add_to_group("aimant")
