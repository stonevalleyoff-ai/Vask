class_name Pattes
extends RefCounted
## Démarche d'une bête. Chaque pied se pose quelque part dans le monde et n'en bouge plus tant qu'il porte :
## il ne patine jamais, et il épouse le terrain. Entre deux appuis, il vise l'endroit où le corps sera.
## L'allure change avec la vitesse : pas, trot (trois pattes à la fois), galop (vague de l'arrière vers l'avant).

signal pose(p: Vector3)

class Patte:
	var haut := ""
	var bas := ""
	var pied := ""
	var parent := ""
	var hanche := Vector3.ZERO
	var bout := Vector3.ZERO           # le coussinet, au repos
	var cote := 1.0
	var l1 := 0.0
	var l2 := 0.0
	var plante := Vector3.ZERO         # de la cheville au coussinet
	var pole := Vector3.BACK
	var r1: Basis
	var r2: Basis
	var temps: Array = [0.0, 0.0, 0.0] # départ de l'appui : pas, trot, galop
	var decal := 0.0
	var p := Vector3.ZERO
	var de := Vector3.ZERO
	var vers := Vector3.ZERO
	var u := -1.0                      # avancée du pas, négatif : le pied porte
	var duree := 0.0                   # pas isolé, à l'arrêt ou à la réception


var liste: Array[Patte] = []
var phase := 0.0
var galop := 0.0
var trot := 0.0
var ecart := 1.0                       # largeur d'appui
var glisse := 0.0                      # pour les tests : ce qu'un pied posé a glissé
var _anime: AnimeOs
var _chaine: Array
var _rayon: Callable
var _air := true


func _init(anime: AnimeOs, chaine_os: Array, rayon: Callable) -> void:
	_anime = anime
	_chaine = chaine_os
	_rayon = rayon


func ajouter(haut: String, bas: String, pied: String, parent: String, bout: Vector3, vers_avant: bool, temps: Array) -> void:
	var q := Patte.new()
	q.haut = haut
	q.bas = bas
	q.pied = pied
	q.parent = parent
	q.hanche = _anime.origine(haut)
	q.bout = bout
	q.cote = signf(bout.x)
	var g := _anime.origine(bas)
	var c := _anime.origine(pied)
	q.l1 = g.distance_to(q.hanche)
	q.l2 = c.distance_to(g)
	q.plante = bout - c
	q.pole = Vector3.BACK if vers_avant else Vector3.FORWARD
	q.r1 = _repere(g - q.hanche, q.pole).inverse()
	q.r2 = _repere(c - g, q.pole).inverse()
	q.temps = temps
	q.decal = temps[0]
	liste.append(q)
	for n in [haut, bas, pied]:
		_anime.exclus[n] = true


func _repere(d: Vector3, pole: Vector3) -> Basis:
	var y := -d.normalized()
	var x := y.cross(pole).normalized()
	return Basis(x, y, x.cross(y))


func _sol(p: Vector3, secours: float) -> Vector3:
	var r: Dictionary = _rayon.call(p + Vector3(0, 0.9, 0), p - Vector3(0, 1.1, 0))
	return r.position if not r.is_empty() else Vector3(p.x, secours, p.z)


## Pose tous les pieds d'un coup sous le corps.
func replacer(corps: Transform3D) -> void:
	for q in liste:
		q.p = _sol(corps * Vector3(q.bout.x, 0, q.bout.z), corps.origin.y)
		q.u = -1.0


## corps : repère de la bête au sol (sans les balancements). squelette : le même, avec.
## vol : position des pieds en l'air, dans le repère du modèle ; vide au sol.
func avancer(dt: float, corps: Transform3D, squelette: Transform3D, v: Vector3, omega: float, vol: Dictionary) -> void:
	var vit := v.length()
	trot = smoothstep(2.0, 3.2, vit)
	galop = smoothstep(5.4, 7.2, vit)
	var f := lerpf(lerpf(1.0 + 0.5 * vit, 1.55 + 0.2 * vit, trot), 2.15 + 0.09 * vit, galop)
	var appui := lerpf(lerpf(0.64, 0.46, trot), 0.27, galop)
	var bouge := vit > 0.35 or absf(omega) > 0.9
	if bouge:
		phase = fposmod(phase + f * dt, 1.0)
	var haut := lerpf(lerpf(0.09, 0.13, trot), 0.20, galop)
	var en_l_air := 0
	for q in liste:
		if q.u >= 0.0:
			en_l_air += 1
	for q in liste:
		var but: float = lerpf(q.temps[0], q.temps[0] + wrapf(q.temps[1] - q.temps[0], -0.5, 0.5), trot)
		but += wrapf(q.temps[2] - but, -0.5, 0.5) * galop
		q.decal += clampf(wrapf(but - q.decal, -0.5, 0.5), -1.6 * dt, 1.6 * dt)
		var maison := Vector3(q.bout.x * ecart, 0, q.bout.z)
		if not vol.is_empty():
			q.p = q.p.lerp(squelette * (vol[q.haut] as Vector3), 1.0 - exp(-16.0 * dt))
			q.u = -1.0
			_air = true
			continue
		if _air:
			# réception : le pied va chercher le sol
			q.de = q.p
			q.vers = _sol(corps * maison + v * 0.05, corps.origin.y)
			q.u = 0.0
			q.duree = 0.07
		if q.duree > 0.0:
			q.u += dt / q.duree
			if q.u >= 1.0:
				q.p = q.vers
				q.u = -1.0
				q.duree = 0.0
				pose.emit(q.p)
		elif not bouge:
			if q.u >= 0.0:
				q.duree = 0.12
				q.vers = _sol(corps * maison, corps.origin.y)
			elif q.p.distance_to(corps * maison) > 0.15 and en_l_air < 2:
				en_l_air += 1
				q.de = q.p
				q.u = 0.0
				q.duree = 0.24
				q.vers = _sol(corps * maison, corps.origin.y)
		else:
			var c := fposmod(phase - q.decal, 1.0)
			if c < appui:
				if q.u >= 0.0:
					q.p = q.vers
					q.u = -1.0
					pose.emit(q.p)
				# une patte ne s'étire pas au-delà de sa longueur : elle décolle plus tôt
				if q.p.distance_to(corps * maison) > 0.75:
					q.p = q.p.move_toward(corps * maison, vit * dt)
			else:
				var u := (c - appui) / (1.0 - appui)
				if q.u < 0.0:
					q.de = q.p
				if q.u < 0.72:
					var t := (1.0 - u) * (1.0 - appui) / f + 0.5 * appui / f
					var y := q.vers.y if q.u >= 0.0 else corps.origin.y
					q.vers = corps.origin + (corps.basis * maison).rotated(Vector3.UP, omega * t) + v.rotated(Vector3.UP, omega * t * 0.5) * t
					q.vers.y = y
					if q.u < 0.0 or u >= 0.72:
						q.vers = _sol(q.vers, corps.origin.y)
				q.u = u
		if q.u >= 0.0:
			var s := q.u * q.u * (3.0 - 2.0 * q.u)
			q.p = q.de.lerp(q.vers, s)
			q.p.y += sin(PI * pow(q.u, 0.8)) * (haut if q.duree <= 0.0 else 0.07 if q.duree > 0.1 else 0.0)
	_air = not vol.is_empty()
	_plier(squelette)


func _plier(squelette: Transform3D) -> void:
	var r := _anime.chaine(_chaine)
	var inv := squelette.affine_inverse()
	for q in liste:
		var dp: Quaternion = r[q.parent][0]
		var hanche: Vector3 = r[q.parent][1] + dp * (q.hanche - _anime.origine(q.parent))
		var bout := inv * q.p
		var dz := bout.z - (hanche.z + q.bout.z - q.hanche.z)
		var a := clampf(-dz * 1.5, -0.5, 0.85) + (sin(PI * q.u) * 1.0 if q.u >= 0.0 else 0.0)
		var d3 := Quaternion(Vector3.RIGHT, a)
		var cheville := bout - d3 * q.plante
		var v := cheville - hanche
		var l := clampf(v.length(), 0.08, q.l1 + q.l2 - 0.004)
		v = v.normalized()
		var k := (q.l1 * q.l1 - q.l2 * q.l2 + l * l) / (2.0 * l)
		var h := sqrt(maxf(0.0, q.l1 * q.l1 - k * k))
		var perp := (q.pole - v * q.pole.dot(v)).normalized()
		var genou := hanche + v * k + perp * h
		var d1 := (_repere(genou - hanche, q.pole) * q.r1).get_rotation_quaternion()
		var d2 := (_repere(hanche + v * l - genou, q.pole) * q.r2).get_rotation_quaternion()
		_anime.fixer(q.haut, dp.inverse() * d1)
		_anime.fixer(q.bas, d1.inverse() * d2)
		_anime.fixer(q.pied, d2.inverse() * d3)
