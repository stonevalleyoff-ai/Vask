# Vask

Metroidvania en vue subjective, fait avec **Godot 4.8**.
Soren Vask, chasseur de primes, s'écrase sur la planète Oumara et doit devancer les pirates de la Main Noire.

## Ouvrir le projet

1. Télécharge Godot 4.8 (version standard) sur https://godotengine.org/download
2. Lance Godot, clique sur **Importer**, puis choisis le fichier `project.godot` de ce dossier.
3. Appuie sur **F5** pour jouer.

## Commandes

| Action | Clavier et souris | Manette |
|---|---|---|
| Courir | ZQSD | Stick gauche |
| Regarder | Souris ou flèches | Stick droit |
| Sauter, repartir d'un mur | Espace | A |
| Glisser | Maj ou C | B |
| Esquiver | A | LB |
| Tirer, maintenir pour charger | Clic gauche | RT |
| Frein | Clic droit ou F | LT |
| Scanner | E | Y |
| Libérer la souris | Échap | Start |

Sur un écran tactile, les commandes s'affichent toutes seules.

## Où trouver quoi

- `scenes/dunes.tscn` : la zone d'essai. Chaque bloc se déplace et se redimensionne dans l'éditeur.
- `scenes/joueur.tscn` : Soren. Clique sur le nœud **Joueur** pour régler la vitesse, le saut et la course murale.
- `scenes/rodeur.tscn`, `scenes/ferrailleur.tscn` : les pirates, avec leur vie et leurs dégâts.
- `scripts/` : le code. `modeles/` : les personnages et machines faits sous Blender. `sons/` : les bruitages.

## Appli Android

À chaque envoi sur la branche `main`, GitHub compile l'appli (onglet **Actions**, « Appli Android »). Le fichier `vask.apk` se télécharge en bas de la page de la compilation.

`android/essai.keystore` est une clé d'essai : elle permet d'installer une nouvelle version par-dessus l'ancienne. Une appli publiée sur le Play Store demandera une vraie clé, à garder hors du dépôt.

## État du portage

**En place :** déplacements, canon-bras, Frein, visière, Rôdeurs, Ferrailleur, presses, plateforme.

**À porter depuis le prototype :** l'introduction, les trois drones, le scan, l'hologramme de Maar et la Fouisseuse.

**Ensuite :** le mode radio, puis les vrais grands niveaux.
