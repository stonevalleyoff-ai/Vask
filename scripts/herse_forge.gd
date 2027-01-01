class_name HerseForge
extends Node3D
## Une herse : elle se lève quand « cle » est arrivé. L'origine est au sol, au milieu ; elle ferme un passage le long de x. Le dessin est le nœud Dessin.
@export var cle := ""
@export_multiline var refus := ""
@export var levee := 5.0
## Dit quelques secondes après qu'elle s'est mise à monter, si Soren est encore là.
@export_multiline var annonce := ""
var _k := 0.0
var _dit := 0.0
var _region: Region
var _corps: StaticBody3D


func _ready() -> void:
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	_corps = StaticBody3D.new()
	var f := CollisionShape3D.new()
	f.shape = BoxShape3D.new()
	f.shape.size = Vector3(0.5, 5.6, 5.8)
	f.position.y = 2.7
	_corps.add_child(f)
	add_child(_corps)
	if _region.fait(cle):
		_k = 1.0
		_corps.queue_free()
		$Dessin.position.y = levee


func _physics_process(dt: float) -> void:
	if _k < 1.0 and _region.fait(cle):
		if _k == 0.0:
			Sons.jouer_ici("chaine", global_position, 6.0, 0.5)
			if annonce != "":
				var t := Timer.new()
				t.one_shot = true
				t.wait_time = 6.5
				t.autostart = true
				t.timeout.connect(func(): _region.hud.dire(annonce, 5.0))
				add_child(t)
		_k = minf(1.0, _k + dt * 0.45)
		$Dessin.position.y = smoothstep(0.0, 1.0, _k) * levee
		if _k >= 1.0:
			_corps.queue_free()
			Sons.jouer_ici("verrou", global_position, 4.0, 0.6)
	_dit -= dt
	if _k == 0.0 and refus != "" and _dit <= 0.0 and _region.joueur.global_position.distance_to(global_position) < 5.0:
		_dit = 16.0
		_region.hud.dire(refus, 4.0)
