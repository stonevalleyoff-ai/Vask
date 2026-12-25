class_name Maj
extends Node
## Mise à jour de l'appli Android depuis les versions publiées sur le dépôt GitHub public.

signal change

enum Etat { REPOS, RECHERCHE, A_JOUR, DISPONIBLE, TELECHARGE, PRETE, ERREUR }

const DEPOT := "stonevalleyoff-ai/Vask"
const ANCIENNE_CLE := "user://maj.cfg"
const DOSSIER := "user://maj"

var api := "https://api.github.com"
var etat := Etat.REPOS
var erreur := ""
var nouvelle := ""       # numéro de la version trouvée
var notes := ""
var taille := 0
var _fichier := {}
var _transfert: HTTPRequest


func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(DOSSIER)
	# la version 0.1.3 gardait une clé GitHub : elle ne sert plus
	if FileAccess.file_exists(ANCIENNE_CLE):
		DirAccess.remove_absolute(ANCIENNE_CLE)


static func version() -> String:
	return ProjectSettings.get_setting("application/config/version", "0.0.0")


static func plus_recente(a: String, b: String) -> bool:
	var x := a.trim_prefix("v").split(".")
	var y := b.trim_prefix("v").split(".")
	for i in maxi(x.size(), y.size()):
		var u := x[i].to_int() if i < x.size() else 0
		var v := y[i].to_int() if i < y.size() else 0
		if u != v:
			return u > v
	return false


func progres() -> float:
	if _transfert == null or taille <= 0:
		return 0.0
	return clampf(float(_transfert.get_downloaded_bytes()) / taille, 0.0, 1.0)


func _passer(e: Etat, texte := "") -> void:
	etat = e
	erreur = texte
	change.emit()


## Une requête, puis sa réponse : [résultat, code, en-têtes, corps].
func _demander(url: String, fichier := "") -> Array:
	var h := HTTPRequest.new()
	h.use_threads = true
	h.timeout = 20.0 if fichier == "" else 0.0
	h.download_file = fichier
	add_child(h)
	if fichier != "":
		_transfert = h
	var r: Array = [HTTPRequest.RESULT_CANT_CONNECT, 0, PackedStringArray(), PackedByteArray()]
	if h.request(url, ["User-Agent: Vask", "Accept: */*"]) == OK:
		r = await h.request_completed
	_transfert = null
	h.queue_free()
	return r


func chercher() -> void:
	if etat == Etat.RECHERCHE or etat == Etat.TELECHARGE:
		return
	_passer(Etat.RECHERCHE)
	var r: Array = await _demander("%s/repos/%s/releases/latest" % [api, DEPOT])
	if etat != Etat.RECHERCHE:
		return
	match r[1]:
		200:
			pass
		0:
			_passer(Etat.ERREUR, "Pas de connexion. La version installée marche quand même.")
			return
		404:
			_passer(Etat.ERREUR, "Mises à jour introuvables : le dépôt Vask n'est pas public.")
			return
		403, 429:
			_passer(Etat.ERREUR, "Trop de recherches d'affilée. Réessaie dans une heure.")
			return
		_:
			_passer(Etat.ERREUR, "GitHub répond mal (code %d). Réessaie plus tard." % r[1])
			return
	var d = JSON.parse_string((r[3] as PackedByteArray).get_string_from_utf8())
	_fichier = {}
	if d is Dictionary:
		for a in d.get("assets", []):
			if str(a.get("name", "")).ends_with(".apk"):
				_fichier = a
	if _fichier.is_empty():
		_passer(Etat.ERREUR, "La dernière version ne contient pas d'appli.")
		return
	nouvelle = str(d.get("tag_name", "")).trim_prefix("v")
	notes = str(d.get("body", "")).strip_edges().get_slice("\n", 0).left(150)
	taille = int(_fichier.get("size", 0))
	if not plus_recente(nouvelle, version()):
		_vider()
		_passer(Etat.A_JOUR)
	elif _valide(_chemin()):
		_passer(Etat.PRETE)
	else:
		_passer(Etat.DISPONIBLE)


func _chemin() -> String:
	return "%s/vask-%s.apk" % [DOSSIER, nouvelle.validate_filename()]


func _vider() -> void:
	for f in DirAccess.get_files_at(DOSSIER):
		DirAccess.remove_absolute(DOSSIER + "/" + f)


## Le fichier doit avoir la taille et l'empreinte annoncées par GitHub.
func _valide(f: String) -> bool:
	if not FileAccess.file_exists(f):
		return false
	var o := FileAccess.open(f, FileAccess.READ)
	if o == null or o.get_length() != taille:
		return false
	o.close()
	var e = _fichier.get("digest")
	return e == null or str(e) == "sha256:" + FileAccess.get_sha256(f)


func telecharger() -> void:
	if etat != Etat.DISPONIBLE:
		return
	_vider()
	_passer(Etat.TELECHARGE)
	var r: Array = await _demander(str(_fichier.get("browser_download_url", "")), _chemin())
	if r[0] != HTTPRequest.RESULT_SUCCESS or r[1] != 200 or not _valide(_chemin()):
		_vider()
		_passer(Etat.ERREUR, "Téléchargement coupé ou abîmé. Touche le bouton pour réessayer.")
		return
	_passer(Etat.PRETE)
	installer()


func installer() -> void:
	if etat != Etat.PRETE:
		return
	if OS.get_name() == "Android" and OS.shell_open(ProjectSettings.globalize_path(_chemin())) != OK:
		_passer(Etat.ERREUR, "Android n'a pas pu ouvrir l'installation.")
