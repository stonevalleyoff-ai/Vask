class_name Maj
extends Node
## Mise à jour de l'appli Android depuis les versions publiées sur le dépôt GitHub privé.
## La clé de lecture reste sur le téléphone : elle n'est jamais dans le code ni dans l'appli.

signal change

enum Etat { SANS_CLE, RECHERCHE, A_JOUR, DISPONIBLE, TELECHARGE, PRETE, ERREUR }

const DEPOT := "stonevalleyoff-ai/Vask"
const REGLAGES := "user://maj.cfg"
const DOSSIER := "user://maj"
const PAGE_CLE := "https://github.com/settings/personal-access-tokens/new?name=Vask+sur+mon+telephone&description=Mises+a+jour+de+Vask+%28lecture+seule%29&expires_in=365&contents=read"

var api := "https://api.github.com"
var etat := Etat.SANS_CLE
var erreur := ""
var nouvelle := ""       # numéro de la version trouvée
var notes := ""
var taille := 0
var _cle := ""
var _fichier := {}
var _transfert: HTTPRequest


func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(DOSSIER)
	var c := ConfigFile.new()
	if c.load(REGLAGES) == OK:
		_cle = c.get_value("github", "cle", "")
	if _cle != "":
		chercher()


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


func a_une_cle() -> bool:
	return _cle != ""


## Retient la clé collée. Renvoie faux si ça ne ressemble pas à une clé GitHub.
func retenir(cle: String) -> bool:
	cle = cle.strip_edges()
	if not (cle.begins_with("github_pat_") or cle.begins_with("ghp_")) or cle.contains(" ") or cle.contains("\n"):
		return false
	_cle = cle
	var c := ConfigFile.new()
	c.set_value("github", "cle", cle)
	c.save(REGLAGES)
	chercher()
	return true


func oublier() -> void:
	_cle = ""
	DirAccess.remove_absolute(REGLAGES)
	_passer(Etat.SANS_CLE)


func progres() -> float:
	if _transfert == null or taille <= 0:
		return 0.0
	return clampf(float(_transfert.get_downloaded_bytes()) / taille, 0.0, 1.0)


func _passer(e: Etat, texte := "") -> void:
	etat = e
	erreur = texte
	change.emit()


func _entetes(genre: String) -> PackedStringArray:
	return ["Authorization: Bearer " + _cle, "Accept: " + genre, "X-GitHub-Api-Version: 2022-11-28", "User-Agent: Vask"]


## Une requête, puis sa réponse : [résultat, code, en-têtes, corps].
func _demander(url: String, entetes: PackedStringArray, fichier := "") -> Array:
	var h := HTTPRequest.new()
	h.max_redirects = 0      # suivie à la main : la clé ne doit partir que vers GitHub
	h.use_threads = true
	h.timeout = 20.0 if fichier == "" else 0.0
	h.download_file = fichier
	add_child(h)
	if fichier != "":
		_transfert = h
	var r: Array = [HTTPRequest.RESULT_CANT_CONNECT, 0, PackedStringArray(), PackedByteArray()]
	if h.request(url, entetes) == OK:
		r = await h.request_completed
	_transfert = null
	h.queue_free()
	return r


func chercher() -> void:
	if etat == Etat.RECHERCHE or etat == Etat.TELECHARGE:
		return
	_passer(Etat.RECHERCHE)
	var r: Array = await _demander("%s/repos/%s/releases/latest" % [api, DEPOT], _entetes("application/vnd.github+json"))
	if etat != Etat.RECHERCHE:
		return
	match r[1]:
		200:
			pass
		0:
			_passer(Etat.ERREUR, "Pas de connexion. La version installée marche quand même.")
			return
		401:
			_passer(Etat.ERREUR, "La clé est refusée ou périmée. Il faut en créer une nouvelle.")
			return
		404:
			_passer(Etat.ERREUR, "Cette clé ne donne pas accès au dépôt Vask.")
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
	var url := str(_fichier.get("url", ""))
	# GitHub donne d'abord une adresse temporaire, qu'on ouvre ensuite sans la clé
	var r: Array = await _demander(url, _entetes("application/octet-stream"))
	var vers := ""
	for h in r[2]:
		if (h as String).to_lower().begins_with("location:"):
			vers = (h as String).substr(9).strip_edges()
	if vers == "":
		_passer(Etat.ERREUR, "Le téléchargement n'a pas pu démarrer (code %d)." % r[1])
		return
	r = await _demander(vers, ["User-Agent: Vask"], _chemin())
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
