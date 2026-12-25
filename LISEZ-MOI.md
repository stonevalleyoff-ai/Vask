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

- `scenes/titre.tscn` : l'écran de départ, avec le choix de la zone.
- `scenes/region/dunes_region.tscn` : la vraie première région, en blocs simples. Un groupe par salle (`D2_MerDeVerre`, `C3_SalleDesMoteurs`...).
- `scenes/dunes.tscn` : la petite zone d'essai, pour le combat, les presses et la plateforme.
- `scenes/joueur.tscn` : Soren. Clique sur le nœud **Joueur** pour régler la vitesse, le saut et la course murale.
- `scenes/rodeur.tscn`, `scenes/ferrailleur.tscn` : les pirates, avec leur vie et leurs dégâts.
- `scripts/` : le code. `modeles/` : les personnages et machines faits sous Blender. `sons/` : les bruitages.
- `outils/region_dunes.py` : fabrique le relief et les blocs de la région. Le relancer remplace `dunes_region.tscn`.

## La région des Dunes

Le plan complet compte 75 salles en 10 zones. **Trois zones sont construites en blocs :** l'épave, les grandes dunes et le cimetière d'épaves, soit 16 salles ouvertes. Six autres se voient de loin ou sont fermées, car elles demandent un outil d'une autre région, une énigme ou un passage par l'aqueduc.

Les couleurs des blocs ont un sens : doré pour le chemin, rouge pour ce qui est fermé, vert pour le verre.

Le Frein est posé au bout de la passerelle **seulement pour l'essai**. Dans le jeu, il sera dans le temple.

## Appli Android

À chaque envoi sur la branche `main`, GitHub compile l'appli et la publie dans l'onglet **Releases**, avec un nouveau numéro (0.1.3, 0.1.4...). Un changement de texte dans un fichier `.md` ne déclenche rien.

L'appli se met ensuite à jour depuis l'écran de départ : elle cherche la dernière version au lancement, la télécharge et ouvre l'installation. Android demande toujours de confirmer.

Le dépôt étant privé, il faut donner une clé GitHub à l'appli, une seule fois. C'est une clé « fine-grained », limitée au dépôt Vask, avec **Contents** en lecture seule. Elle reste sur le téléphone. Il ne faut jamais l'écrire dans le code ni dans ce dépôt. Le code est dans `scripts/maj.gd`.

`android/essai.keystore` est une clé d'essai : elle permet d'installer une nouvelle version par-dessus l'ancienne. Une appli publiée sur le Play Store demandera une vraie clé, à garder hors du dépôt.

## État du projet

**En place :** déplacements, canon-bras, Frein, visière, Rôdeurs, Ferrailleur, presses, réserves d'énergie, module de charge, trois zones de la région.

**À porter depuis le prototype :** l'introduction, les trois drones, le scan, l'hologramme de Maar et la Fouisseuse.

**Ensuite :** les sept autres zones en blocs, les événements et les énigmes, les autres améliorations, puis l'habillage sous Blender et la faune.
