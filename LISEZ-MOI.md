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
| Sauter, rebondir de mur en mur | Espace | A |
| Glisser ; à l'arrêt, se baisser et se relever | Maj ou C | B |
| Esquiver | A | LB |
| Tirer ; maintenir pour charger, puis un nouvel appui pour tirer la charge | Clic gauche | RT |
| Frein (canon chargé) | Clic droit ou F | LT |
| Pouvoir oumé des salles d'épreuve (portail, Ancre, Mémoire, Écho, Temps) | G, ou le bouton du Frein | Croix, gauche |
| Changer d'arme (une fois le Tir en éclats, le Percuteur ou le Ricochet trouvé) | R | Croix, haut |
| Grappin (une fois trouvé) : accrocher l'anneau d'or, puis lâcher ; Sauter lâche aussi | V | Croix, droite |
| Scanner | E | Y |
| Lampe du casque (sous terre) | L | Croix, bas |
| Cibler une créature, attraper un objet | Clic du milieu ou T | Clic du stick droit |
| Libérer la souris | Échap | Start |

Sur un écran tactile, les commandes s'affichent toutes seules. **Toucher une créature** la cible : la caméra reste sur elle. **Toucher un objet** proche l'attrape. **Toucher un anneau d'or** y lance le Grappin, comme son bouton, qui s'entoure d'or quand un anneau est à portée. Le bouton Retour du téléphone, touché deux fois, ramène au menu.

## Le canon-bras

Tout est calculé en jeu, rien n'est une animation enregistrée (`scripts/canon.gd`) : le bras a du poids et traîne derrière la visée, le fût recule, les bobines tournent, les volets s'ouvrent quand il chauffe et laissent sortir la vapeur.

- **Les tirs** (`scripts/projectile.gd`) : un corps de plasma qui part de la bouche du canon. Le tir en éclats retombe avec la pesanteur. À l'impact, une onde, une marque qui rougeoie, et des débris de la couleur de ce qui est touché, qui rebondissent et roulent (`scripts/effets.gd`). Les tirs éclairent les parois des grottes.
- **La charge** : tant qu'elle grossit ou qu'elle attend, les pinces s'écartent, des poussières sont aspirées en spirale, une boule grossit entre elles, reliée par des arcs. Au départ, la cellule vidée saute de la chambre et tombe par terre. L'explosion pousse les objets autour.
- **La chaleur** (`_chauffer` dans `scripts/joueur.gd`) : une seule jauge, à droite du viseur et autour du bouton Tir. Tirer en rafale la fait monter, rester appuyé la fait monter plus vite.
  - *Sous 75 %*, elle retombe toute seule. Une charge relâchée trop tôt se perd.
  - *À 75 %*, un bip : la charge est prête. Relâcher ne tire pas, elle reste dans le canon ; un nouvel appui la tire et emporte presque toute la chaleur. Un canon rougi par une rafale en garde une aussi, dès qu'on le laisse souffler un instant.
  - *Au-dessus*, elle monte toute seule, plus vite encore si on reste appuyé, et les bips se pressent. À 100 %, **surchauffe** : le canon s'ouvre, crache de la vapeur et ne tire plus pendant un peu plus de deux secondes.
  - *Le Frein* a besoin d'une charge prête, et la dépense. Sans elle, il ne part pas : son bouton reste éteint, et s'entoure de bleu quand il peut servir. Il lui faut aussi trois secondes entre deux tirs.
  - *Toutes les technologies oumées* suivent la même règle : il faut un canon chargé, et chaque usage dépense la charge entière (`depenser_charge`). Une charge par bloc de passage, par pierre figée, par souvenir, par écho, par départ du temps. Arrêter un pouvoir ne coûte rien : lâcher une pierre, revenir au présent, effacer l'écho, figer le temps. Un bloc de passage qui rebondit rapporte sa charge en revenant.
  - Tout se règle sur le nœud **Joueur**, groupe Armes, « Chaleur du canon ». Repères : environ 22 tirs d'affilée pour surchauffer, un peu moins de deux secondes pour charger (`TEMPS_CHARGE`), quatre pour une charge oubliée.
- **Les pinces** remplacent les anciens pics. Elles s'ouvrent devant ce qu'elles peuvent saisir (coins jaunes dans la visière). **Tir** lance l'objet, avec une aide sur l'ennemi visé ; toucher l'objet, ou le bouton Frein, le repose. Caisses, bidons et pierres (`scripts/objet_libre.gd`) sont posés par `libre(…)` dans `outils/region_dunes.py` et par le groupe `Libres` dans `outils/grottes_jeu.py`. Un lancer vaut quatre à cinq tirs ; sur un boss, un tir chargé. Une caisse ou un bidon cassé laisse un peu d'énergie.
- **Le ciblage** (`verrouiller`, `_suivre_verrou` dans `scripts/joueur.gd`) : anneau orange pour un ennemi, bleu pour une bête paisible. Le joystick fait alors tourner autour de la cible. Glisser le doigt décale la visée sans décrocher, pour chercher un point faible. On décroche en touchant de nouveau la cible ou d'un grand geste ; la cible se perd aussi si elle meurt, s'éloigne à plus de 70 mètres ou reste cachée deux secondes. Une bête se laisse cibler si elle est dans le groupe `cibles` ou `scannables` et possède `centre()` ; `rayon_cible` règle la taille de l'anneau, `visee_fine` coupe l'aide à la visée (chef, Colosse).

Le modèle : `outils/blender/canon_body.py` (sculpture) et `outils/blender/g_canon.py` (export). Le bidon : `bidon_body.py`, `g_bidon.py`.

## Où trouver quoi

- `scenes/titre.tscn` : l'écran de départ. Les accès directs y sont rangés par région, une à la fois (`REGIONS`, dans `scripts/titre.gd`).
- `scenes/region/dunes_region.tscn` : la vraie première région, en blocs simples. Un groupe par salle (`D2_MerDeVerre`, `C3_SalleDesMoteurs`...).
- `scenes/region/grottes.tscn` : les grottes sous le verre, chargées à part.
- `scenes/region/aqueduc.tscn` : l'aqueduc oumé, chargé à part lui aussi.
- `scenes/region/chutes.tscn` : le Défilé de l'ouest, première salle des Chutes suspendues (essai).
- `scenes/region/arene.tscn` : l'arène de la Fouisseuse. Clique sur le nœud **Fouisseuse** pour régler sa vie, sa vitesse, ses dégâts et la durée du Frein.
- `scenes/dunes.tscn` : la petite zone d'essai, pour le combat, les presses et la plateforme. Six terminaux oumés, au départ, mènent aux salles d'épreuve.
- `scenes/epreuve_….tscn` : les six salles d'épreuve, une par pouvoir oumé. Bouton **Épreuves** sur l'écran de départ.
- `scenes/joueur.tscn` : Soren. Clique sur le nœud **Joueur** pour régler la vitesse, le saut et la course murale.
- `scenes/rodeur.tscn`, `scenes/ferrailleur.tscn` : les pirates, avec leur vie et leurs dégâts.
- `scenes/bord.tscn` puis `scenes/intro.tscn` : l'introduction, décrite plus bas.
- `scripts/` : le code. `voix/` : les répliques. `modeles/` : les personnages et machines faits sous Blender. `sons/` : les bruitages.
- `outils/region_dunes.py` (avec `descente.py` et `camp.py`) et `outils/arene.py` : fabriquent le relief et les blocs de chaque zone. `outils/grottes.py` et `outils/aqueduc.py` font de même pour les grottes et l'aqueduc, voir plus bas. Les relancer remplace la scène. `outils/blocs.py` contient les briques communes, et l'habillage est décrit dans « L'allure de la surface ».

## L'introduction

Une nouvelle partie commence par l'introduction, jouable et parlée. Elle dure environ quatre minutes, en deux scènes :

1. **À bord du Créancier** (`scenes/bord.tscn`, `scripts/bord.gd`) : l'arrivée du vaisseau, le réveil dans la couchette, la routine (café, courrier, canon-bras, et si l'on veut la photo pliée et le cadre vide), la menace, l'impact sans gravité, puis la course dans le couloir jusqu'au cockpit.
2. **Aux commandes** (`scenes/intro.tscn`, `scripts/intro.gd`) : la poursuite, le cimetière d'épaves, la traversée du cargo « Convoi 7 », l'onde qui fige le temps, la chute, le crash. Puis le réveil sur Oumara (`scripts/reveil.gd`).

Le bouton **Passer** saute à la scène suivante. **L'introduction**, sur l'écran de départ, la rejoue sans toucher à la partie.

**L'allure.** Dans le vaisseau, les textures sont en aplats (`outils/peindre_textures.py` enlève poussière et mouchetures d'une texture) et la lumière est posée par paliers (`shaders/bord.gdshader`). La chute survole le même désert que le jeu, verre noir et sable brûlé (`shaders/chute.gdshader`), sous le même ciel.

La première scène apprend les gestes un par un : marcher, regarder, tirer (sur les conserves), glisser sous la porte, sauter le trou. Chaque bouton tactile n'apparaît que lorsqu'il sert.

Pendant la chute, chaque série de débris bien passée (deux chocs au plus) sauve un objet, qu'on retrouve ensuite près de l'épave : **réserve de secours** (relève Soren une fois à mi-énergie), **module de charge** (tir chargé plus rapide), **journal de bord** (une page d'histoire). Le crash, lui, est inévitable.

- `scripts/bord.gd` : le film est écrit dans l'ordre, une fonction par scène (`_ouverture`, `_reveil`, `_routine`, `_menace`, `_impact`, `_course`, `_asseoir`). Les répliques sont dans la liste `VOIX`, en haut.
- `scripts/intro.gd` : tout est minuté dans `REPLIQUES`, `SERIES` et `_ecrire_attaques`.
- `scripts/dialogue.gd` : fait parler un personnage. `dialogue.dire("soren", "in_non", "Non.")` joue `voix/in_non.ogg` avec son sous-titre et baisse les autres sons.
- `modeles/bord/` : la cabine, le couloir en modules, le vaisseau vu du dehors, la main et la tasse. Ils sortent de `outils/blender/bord/`. Leur lumière est calculée d'avance, une fois en normal et une fois en alerte rouge ; `shaders/bord.gdshader` passe de l'une à l'autre.
- `outils/images_bord.py` : la photo, les avis de recherche et les factures.

### Les voix

Les voix sont dans `voix/`. Elles sont fabriquées avec Qwen3-TTS (gratuit, licence Apache 2.0), à partir d'une description écrite de chaque personnage. Personne de réel n'a été imité. Les outils sont dans `outils/voix/` : `roles.py` décrit les personnages et leurs textes, `casting.py` génère plusieurs prises, `juge.py` les note, `prises.py` garde les meilleures, `repliques_bord.py` clone la voix retenue pour de nouvelles répliques, `effets.py` et `effets_bord.py` les mettent dans un casque, dans les haut-parleurs du vaisseau ou dans une radio.

La radio du camp parle aussi : plus on approche de la bonne fréquence, plus les voix sortent des parasites.

## La région des Dunes

Le plan complet compte 75 salles en 10 zones, plus la grande descente. **Les dix zones sont construites :** l'épave, les grandes dunes, le cimetière d'épaves, le camp de la Main Noire, les grottes, l'aqueduc, le temple, l'arène de la Fouisseuse, l'Observatoire brisé et les Profondeurs, soit 67 salles ouvertes. Elles se suivent dans une seule partie : la région se joue du crash jusqu'à la clé de la Fouisseuse. L'Observatoire et les Profondeurs se gagnent au retour des Chutes, avec l'Ancre et le Grappin. Six autres salles se voient de loin ou sont fermées, car elles demandent un outil d'une autre région, une énigme ou un passage par le temple.

Les couleurs ont un sens : doré pour le chemin, rouge pour ce qui est fermé.

### L'allure de la surface

La **zone d'essai** suit le même dessin. Pour le refaire : `python3 outils/zone_essai.py`, puis `godot --headless -s outils/habits.gd -- essai`. Ses blocs et son parcours ne bougent pas. L'image de l'écran de départ, `modeles/fond_titre.jpg`, est une vue du jeu.

Le style suit la direction artistique : dessiné à la main, couleurs simples, décors très denses, sauf dans les dunes qui restent dépouillées.

- **Les dunes** sont du verre noir, comme de l'obsidienne : de grands éclats, des arêtes vives, le reflet du ciel. Du sable brûlé reste par langues. Quelques éléments forts seulement : des vagues de verre figées au moment de déferler, une cage thoracique géante à la sortie du cockpit, un crâne, des arbres de verre laissés par la foudre, un grand anneau oumé brisé au loin.
- **Les épaves et le camp** sont en plaques de récup : tôles ondulées, trous, ventilateurs, câbles, tuyaux, affiches et étendards de la Main Noire, étagères, armes, guirlandes, ferraille. **L'usure est de la rouille** : elle coule sous les joints, par endroits seulement. Pas de taches sombres semées partout.
- **Les Oumé** : pierre claire aux bords arrondis, filets et disques dorés, niches, gardiens ronds.

Les blocs de la scène ne servent plus qu'aux collisions (`nu = true`). Leur dessin est fabriqué à part, d'un seul tenant :

1. `python3 outils/region_dunes.py` (ou `outils/arene.py`) écrit la scène et calcule l'habillage ;
2. `godot --headless -s outils/habits.gd -- dunes` (ou `arene`) le range dans `scenes/region/dunes_habits.scn`, avec la liste des objets qui se cassent.

Les deux étapes sont à refaire dès qu'un bloc bouge. Où régler quoi :

- `outils/habillage.py` : le dessin de chaque matière (`PAL` pour les couleurs) et la dispersion des objets.
- `outils/details.py` : les objets eux-mêmes, et les listes `MURS`, `PIEDS`, `HAUTS` qui disent lesquels vont où.
- `outils/mises_en_scene.py` : `STYLES` règle chaque salle (`dens` pour la densité), et `decor` contient les pièces uniques.
- `outils/formes.py` : les formes de base.
- `shaders/decor.gdshader` : peinture, rouille, métal, pierre. `shaders/dune.gdshader` : le sol. `shaders/ciel.gdshader` : le ciel. `shaders/surface.gdshaderinc` : l'obsidienne et la lumière par paliers.

Pour le téléphone, chaque morceau existe en trois finesses selon la distance, et les ombres viennent de volumes très simples. En moyenne, une salle demande deux fois moins d'objets à dessiner qu'avant, et un cinquième de triangles en moins.

Le Frein se gagne au sanctuaire du temple, sur un terminal oumé qui envoie dans sa salle d'épreuve. Les combats en accès direct le donnent pour l'essai.

## La carte

Bouton **Carte** en haut à gauche, touche M, ou bouton Select de la manette. C'est un hologramme en relief : une forme par salle, taillée d'après les vrais sols du jeu.

- **Une salle s'ajoute quand Soren y entre**, et se construit sous les yeux du joueur à l'ouverture suivante. Le bouton est cerclé d'or tant qu'il y a du nouveau. Un recoin caché n'apparaît qu'une fois trouvé, et rien ne le trahit avant.
- **En or** : la salle où l'on est, la flèche de Soren (elle montre où il regarde), et les losanges, là où un passage n'a pas encore été pris. Chaque zone a sa lumière.
- **Les portes coulissantes** : deux vantaux rouges tant qu'elles sont fermées, dorés et écartés une fois ouvertes à Soren.
- **Un doigt tourne, deux doigts déplacent et zooment, une touche donne le nom d'une salle.** « Région » montre toutes les zones d'un coup : les Dunes et leurs sous-sols à l'est, les Chutes à l'ouest, avec ce qui les relie. Le jeu est arrêté pendant ce temps, et rien d'autre n'est dessiné.

**Où régler quoi.** `scripts/carte_holo.gd` : les couleurs (`TEINTES`), la caméra, les commandes, les textes. `shaders/plan_faces.gdshader`, `plan_traits.gdshader`, `plan_socle.gdshader` et `plan_fond.gdshader` : la lumière des murs, les arêtes, les cercles du socle, le fond. Les formes sont dans `scenes/region/plan.res`.

**À refaire dès qu'une salle change de forme**, dans cet ordre : `godot --headless -s outils/plan.gd`, `python3 outils/plan.py` (il faut `pip install embreex scipy opencv-python triangle`, compter une minute), puis `godot --headless -s outils/plan_range.gd`. Une nouvelle zone s'ajoute dans `ZONES`, et ce qui la relie aux autres dans `LIAISONS` (avec la clé de la porte, s'il y en a une), en haut de `outils/plan.py`.

## La solitude (essai, dans les grottes seulement)

Un Metroidvania, c'est aussi être seul. Cet essai joue sur deux leviers, le son et la visière, dans les grottes uniquement (`discret()` dans `scripts/grottes.gd` ; les autres zones n'ont pas changé, pour comparer).

- **Le lieu se tait.** Le fond sonore n'est plus qu'un air de grotte très bas, sans motif qui revient. Les gouttes tombent une à une, jamais au même endroit ni au même moment.
- **On s'entend soi-même.** Le souffle de Soren dans son casque, plus net quand il s'arrête, plus court après une course, un coup ou un combat. Ses pas sur la pierre. Et l'écho de ses propres bruits (pas, saut, glissade, tirs) : les bêtes et les pirates, eux, gardent leur son tel quel.
- **Le lointain.** Toutes les vingt à cinquante secondes, quelque part, un bruit qu'on n'identifie pas : une pierre qui tombe, la roche qui craque, un courant d'air. Jamais pendant un combat.
- **Presque pas de musique.** Deux ou trois notes de piano, toutes les deux à quatre minutes, seulement quand tout est calme. En ré mineur, comme les cristaux chanteurs.
- **La visière ne dit rien d'elle-même.** Le nom d'un lieu passe une fois quand on le découvre. Le conseil de la salle et les comptes de salles et de recoins n'apparaissent qu'en mode scan, ou sur la carte. Une consigne (un boss, une porte) s'efface au bout de sept secondes ; le scan la redonne.

Et à l'image, six leviers :

- **Chaud contre froid.** La roche et les plantes tirent vers le bleu et s'éteignent d'un quart. Ce qui reste chaud vient après dans le calcul et n'est pas touché : la lampe de Soren, la lueur de ses tirs, les filons d'or. Les codes (doré, rouge, rose) gardent leur sens.
- **Des îlots de lumière.** Les ombres sont presque deux fois plus sombres ; les endroits éclairés n'ont pas bougé.
- **Le lointain s'efface** dans une brume bleue, deux fois plus épaisse.
- **L'immobilité.** Les plantes bougent trois fois moins, les parois respirent moins. À la place, on voit tomber les gouttes : un filet, puis un rond au sol, et le bruit arrive au même instant.
- **Des lieux faits pour plusieurs, vides** (`scripts/halte.gd`, meubles dessinés par `outils/halte.py`) : au bord de la source chaude, une table basse avec ses bols et sept sièges oumés, dont un renversé ; devant la stèle des cristaux, deux rangs de sièges tournés vers elle, une place vide.
- **Sa propre silhouette.** L'ombre de Soren sur le sol là où le jour tombe (calculée dans la matière de roche, `tache` dans `shaders/dessin_sous_sol.gdshaderinc`), et son reflet quand il a les pieds dans l'eau et regarde en bas (`shaders/reflet.gdshader`, posé par `scripts/eau.gd`).

Réglages de l'image : `_air_de`, `BRUME`, `FROID`, `CLARTE` et `_esseuler` dans `scripts/grottes.gd` ; le réglage `seul` des matières de roche et de plantes (0 : comme avant).

Réglages du son : `scripts/solitude.gd` (`GOUTTES`, `LOINTAIN`, `PIANO` : les silences entre deux sons ; `_respirer` : le souffle ; `_marcher` : les pas), `resonner` dans `scripts/sons.gd` (l'écho), `_fond` dans `scripts/grottes.gd` (le niveau du fond). Les sons sont montés par `outils/sons_solitude.py` à partir de vrais enregistrements.

## Le souffle et l'eau sur la visière

Dans tout le jeu, vus de l'intérieur du casque (`scripts/haleine.gd`, `shaders/buee.gdshader`).

**L'essoufflement.** Quand Soren sprinte longtemps (élan plein, plus de 30 km/h, les pieds au sol), il perd son souffle : on l'entend respirer de plus en plus fort et de plus en plus vite, et de la buée monte sur le bas du verre. Elle se regonfle à chaque expiration. Dès qu'il ralentit, le souffle revient, puis la buée s'en va. Glisser sur le verre, tomber ou nager ne coûte rien.

**Sous l'eau.** Quand l'eau arrive à la hauteur du casque, on voit sa surface monter sur la visière. Dessous : un voile turquoise, et tous les sons deviennent sourds. À la sortie, des gouttes restent sur le verre ; quelques-unes ruissellent, toutes sèchent en quelques secondes. Pour l'essayer : le milieu du bassin des Chutes (on y perd pied), ou la citerne de l'aqueduc.

| Réglage (en tête de `scripts/haleine.gd`) | Ce qu'il fait | Valeur |
|---|---|---|
| `MONTEE` | secondes de sprint pour être hors d'haleine | 7 |
| `RETOUR` | secondes pour retrouver son souffle, à l'arrêt | 7 |
| `SEUIL` | part d'effort sous laquelle rien ne se voit ni ne s'entend | 0,22 |
| `BUEE` | secondes que met la buée à quitter le verre | 5 |
| `SECHAGE` | secondes que mettent les gouttes à sécher | 6,5 |

Dans les grottes, l'essai de solitude règle déjà le souffle de Soren : c'est le même son, et la buée le suit.

## Ce qui se casse

Les vases, jarres, caissettes, bidons, lampes du camp, piles de livres et coffres se brisent quand on tire dessus. Ils sont environ mille cinq cents.

- **Un tir simple** suffit (deux pour un coffre). **La grosse décharge** traverse les vases sans ralentir et souffle ceux d'à côté, en vague. Les grenades, les caisses lancées et les tirs des pirates cassent aussi.
- **Glisser, esquiver ou tomber de haut** dans un tas de vases les fait voler. En marchant, Soren passe entre eux sans rien casser.
- **Les caissettes empilées** : casser celle du bas fait tomber les autres.
- **La récompense** : de temps en temps une goutte d'énergie, plus souvent quand Soren est mal en point. Un coffre en donne toujours. Et à force de tout casser (vingt-cinq objets en une visite), un **éclat de réserve** tombe, un seul par zone et par partie : dunes, grottes, aqueduc, temple.
- Le bruit s'entend : la Tympane et les pirates tendent l'oreille.
- Tout est de nouveau en place quand on revient dans la zone.

**Comment c'est fait.** Un vase est découpé d'avance en tessons qui se recollent exactement. À l'instant du choc on voit donc encore le vase, puis il s'ouvre. Les morceaux rebondissent, se couchent à plat, et rentrent dans le sol au bout de six à huit secondes. Le jeu n'en garde jamais plus de quarante de la même forme.

- `scripts/cassables.gd` : un seul nœud par zone. `CHANCES` : l'énergie laissée par chaque objet. `SEUIL` : le nombre d'objets à casser pour l'éclat. `REPOS` : le temps que les morceaux restent au sol. `eclater` : la force du départ.
- `outils/casse.py`, puis `godot --headless -s outils/casse_range.gd` : le dessin des objets et de leurs morceaux, rangés dans `modeles/casse.res`. `GENRES` dit combien de coups il faut (`vie`) et quel bruit ils font (`son`).
- À la surface, `outils/details.py` note leur place au lieu de les fondre dans le décor (`cassable`), et `outils/habits.gd` range la liste. Dans les zones creusées, `godot -s outils/jarres.gd -- grottes aqueduc temple` (avec affichage) relève les jarres semées : **à refaire dès qu'une de ces zones est refaite**.
- `outils/sons_casse.py` : les bruits, montés à partir de vrais vases et de vraies planches cassés.

## Les recoins cachés

La surface cache 27 recoins, les grottes 11 et l'aqueduc 7. Ils sont comptés à part sur la visière. Les faciles donnent une histoire ou un éclat (quatre éclats = 20 points d'énergie), les plus durs une vraie amélioration.

| Pour entrer | Recoins |
|---|---|
| Rebond, glissade, saut | toit du cockpit, toit de la soute, coque ensablée, belvédère, canyon, linteau du temple, arches, niche du puits, sous la passerelle, chemin de ronde, conteneur, arrière-salle, toit des dortoirs, portique du hangar |
| Tir chargé (fissures jaunes) | sous le rebord, la faille |
| Interrupteur touché en plein saut | pont supérieur : **plaques trempées** |
| Semelles de verre | corniche de la cuvette, dans la crevasse : **réserve**, évacuation du forage |
| Tir en éclats (cristaux violets) | la cellule de l'armurerie, la cache de la salle des moteurs : **réserve** |
| Frein | les grandes lames, par les marches aux dessus dorés ou la cheminée de derrière : **réserve**, conduit de la turbine, chantier suspendu et son atelier : **module d'esquive** |
| Scan | derrière la fausse paroi (après la turbine) |
| Deux esquives | balcon de la coque : **réserve** |
| Percuteur (blindages à fissures rouges) | la porte blindée des Dunes : **plaques trempées** ; dans la cité, la cache des toits et la cache des berges : **réserve** ; au chantier, la réserve blindée : **réserve** |
| Regarder derrière l'eau, ou la suivre | au Grand Vide, la grotte de l'eau ; à la prise d'eau, la loge du vannier et la poche du courant : **éclats** |
| Se laisser porter | au Trône, derrière la tête du Géant, dans sa main : **réserve** ; et le fond de sa tasse |
| Grappin (anneaux d'or) | dans la cité, le perchoir des tisserands ; aux Nids, l'aire oubliée ; au Grand Vide, la niche aux draps ; à la prise d'eau, le belvédère du puits : **réserve** |

- **Rebond de mur en mur** : deux murs à 3 m l'un de l'autre se grimpent en sautant de l'un à l'autre, sans le joystick.
- **Nacelle** (`scripts/nacelle.gd`) : elle éjecte Soren tant que le Frein ne l'a pas figée. Une esquive porte à 21 m depuis un mur, les vides en font 22,5 : garder cet écart si on déplace un appui.
- **Verre coupant et pics** (`scripts/verre_coupant.gd`) : 8 et 12 points de dégâts. Les plaques trempées protègent du verre, pas des pics.
- La partie se sauvegarde seule à chaque salle et à chaque objet. « Recommencer au début » l'efface.

## Le Colosse de verre

Mini-boss, dans la cour du guet, au bout de la passerelle. **Il garde les Semelles de verre : impossible d'aller au camp sans le battre.** À l'entrée de Soren, une scène de 13 secondes le montre tomber sur deux pirates et les projeter contre les murs. Deux appuis la passent.

- Ses plaques de verre renvoient les tirs. Seule la chair, dans les fentes, le blesse : il tressaille et vire au rouge.
- Il charge en ligne droite. S'il finit dans un mur ou un pilier, il reste sonné et encaisse le double.
- Il lance des éclats arrachés à son dos, et frappe le sol : des couronnes de pics en sortent, elles se sautent.
- Sous la moitié de sa vie : trois éclats à la fois, et un bond sur Soren.

**Son allure :** une bête massive, bossue, la tête basse, la gueule ouverte sur des crocs dont un cassé, une crinière et des griffes de verre. Sa croûte est du verre brisé : dalles de toutes tailles, de travers, cassées, plus épaisses sur son bras droit et sur sa bosse. Rien n'est symétrique. La chair rougeoie au fond des fentes et dans quelques plaies ouvertes.

Réglages dans `scripts/colosse.gd`, scène dans `scripts/cour.gd`. Le contour de chaque plaque et les points de chair viennent du modèle (`modeles/colosse_plaques.json`) : un tir ricoche sur la vraie forme de la dalle. Si le modèle change, les deux fichiers changent ensemble. Sculpture : `outils/blender/colosse_body.py`, export : `outils/blender/g_colosse.py`.

## Les Semelles de verre et la grande descente

- **C'est la pente qui fait glisser.** Sur le verre fondu (corps dans le groupe `verre`), la pente emporte Soren et l'air le retient. Le sable le freine, et tirer le joystick en arrière aussi. Presque arrêté, il remarche.
- **Ailleurs**, une glissade lancée dans une pente continue tant que ça descend.
- **La descente est une vallée de 250 m**, sans piste ni balise. Le relief apprend un geste à la fois : un versant doux et large ; une cuvette qui tourne, dont les bords se remontent avec de l'élan ; une pente qui finit en crête au-dessus d'une crevasse ; un rocher tombé, à passer couché ; puis un grand versant où tout se mélange. Entre deux, un replat de sable laisse souffler.
- Les drones n'arrivent qu'après la crevasse. Avec assez d'élan, la crête suffit à passer les deux crevasses sans appuyer sur Saut. Une chute coûte 8 points d'énergie et ramène au dernier replat.
- Le tracé et les reliefs se règlent dans `outils/descente.py` (liste `COUPES`), les vagues de drones dans `scripts/descente.gd`, les sensations dans l'inspecteur du joueur (groupe Semelles de verre).
- Le pont du camp ramène vers la cale. Sa grille ne s'ouvre que du côté du camp, puis reste ouverte.

## Le camp de la Main Noire

Au bout de la grande descente. Tout est dans `outils/camp.py`. Sept salles : la cour, les dortoirs, la salle radio, le hangar des drones, l'armurerie, le forage et le pied de la falaise.

- **Les pirates** font leur ronde, discutent, réparent, dorment. Un « ? » : l'un d'eux a entendu un tir ou aperçu quelque chose. Un « ! » : il a vu Soren. Touché par surprise, un pirate encaisse le double. La suite est dans « Les pirates », plus bas.
- **La sirène** : le premier qui repère Soren court la déclencher, et trois renforts arrivent. Un tir la met hors service. **Le projecteur** du mirador se casse en trois tirs.
- **La radio** : chercher la fréquence au curseur. Plus elle est proche, plus le texte devient lisible. Le message de Maar donne, dans l'ordre, les quatre chiffres du code de l'armurerie.
- **L'armurerie** (porte au nord du hangar) : le **Tir en éclats**, une gerbe courte et large qui brise les cristaux violets.
- **Le forage** : casser les trois attaches orange, tout en haut, fait tomber la foreuse sur la grille (`scripts/effondrement.gd`). Le bord du puits cède et Soren tombe dans les grottes. L'ascenseur de la falaise se ralentit au Frein, et monte à l'Observatoire quand Soren revient avec l'Ancre et le Grappin.
- **Au retour des Chutes** (`scripts/retour_camp.gd`) : la falaise saute par morceaux au-dessus de la cour, et une équipe de dynamiteurs garde le pied de l'ascenseur. Une fois Soren monté, la dernière explosion reste figée dans le ciel du camp.
- Les textes de la radio sont dans `scripts/radio.gd`. Radio et digicode partagent `scripts/console.gd`.

### Le Ferrailleur en chef

Il garde le hangar. Sa cuirasse renvoie les tirs, sa tête encaisse peu : son point faible est le compresseur orange, dans son dos. Tout se règle sur le nœud **Chef** (`scripts/chef.gd`).

| Attaque | Ce qui l'annonce | Comment s'en sortir |
|---|---|---|
| Caisses lancées | il lève une caisse au-dessus de lui | se décaler, ou tirer dessus quand elle est près de lui |
| Grappin | un trait rouge | se décaler : planté dans un mur, il reste coincé 2,6 secondes, et on passe derrière |
| Tourbillon | il tend le bras et rugit | glisser dessous ou s'éloigner : il finit étourdi |

À la moitié de sa vie, il lance trois caisses de suite et appelle deux drones. Il laisse le **module aimant** : l'énergie lâchée par les ennemis vient à Soren de 13 m à la ronde. Il ouvre aussi la porte du forage.

## Les grottes sous le verre

Onze salles et onze recoins, presque sans combat, sauf un : la Tympane. On y tombe par le forage du camp, on en ressort par un monte-charge qui rejoint la soute de l'épave. Accès direct sur l'écran de départ.

**Le chemin :** lac de sable, jardin lumineux, galerie des racines, grande caverne, antre de la Tympane, grotte aux cristaux, monte-charge. **À côté :** les terriers, la cascade de sable, l'ossuaire, la source chaude. La porte de pierre, près du monte-charge, mène à l'aqueduc : elle s'ouvre quand le monte-charge marche. Sous la cascade, l'Ancre ouvre le chemin des Profondeurs. Le haut de la faille attend encore la suite.

| Nouveauté | Comment ça marche | Fichier |
|---|---|---|
| Champignons roses | ils font rebondir ; plus haut si on garde Saut appuyé. Les bleus et les verts portent sans rebond | `parasol.gd` |
| Rideau de sable | il écrase et repousse ; seule une esquive le perce. L'Ancre le fige : on passe, et on descend par le trou, au fond de la fosse | `rideau.gd`, `rideau_fige.gd` |
| Cristaux chanteurs | on scanne la stèle, au milieu de la grotte : la visière joue 3, 4 puis 5 notes, à rejouer en tirant sur les cristaux. On peut la rescanner autant qu'on veut. Sans quitter le scan, on voit quel cristal donne quelle note | `cristaux.gd` |
| Scan audio | la récompense de la Tympane ; sans lui, la stèle reste muette. Une partie d'avant la version 0.1.23 le rend, et la bête attend | `objet.gd`, `region.gd` |
| Monte-charge | réparé par les cristaux, il marche ensuite dans les deux sens | `montecharge.gd` |
| Source chaude | rend l'énergie | `source.gd` |

### La Tympane

Le mini-boss des grottes (`scripts/tympane.gd`), dans une grande salle ronde entre la grande caverne et les cristaux. Accès direct sur l'écran de départ. C'est une salamandre pâle de huit mètres, à six pattes, sans yeux. Un éventail de membranes lui sert d'oreille. Elle marche au sol, aux murs et au plafond.

**Elle chasse au bruit** (`scripts/ouie.gd`). Un anneau violet marque ce qu'elle vient d'entendre.

| Bruit | Force |
|---|---|
| Marcher lentement, rester immobile | rien |
| Courir, glisser, retomber d'un saut | faible, entendu de près |
| Tir normal | 0,5 |
| Tir chargé | 0,75, et 0,85 là où il frappe |
| Pierre lancée | 0,9 là où elle tombe |
| Grand cristal qui sonne | 1 |

- **La blesser :** debout, tout ricoche. Il faut l'attirer dans un des cinq grands cristaux (`carillon.gd`, ils repoussent en 26 secondes) ou contre la paroi. Sonnée, elle s'affale, et les quatre grappes de cristaux de son dos se brisent.
- **Ses attaques :** la charge sur le bruit, la morsure si on la frôle, le coup de queue dans son dos, la chute depuis le plafond (rond rouge au sol) et le cri. Un cristal arrête l'onde du cri ; un tir chargé dans l'éventail le coupe avant.
- **À la moitié :** son cri souffle la lumière, et la lampe du casque avec, pour trois secondes. Ensuite il reste la lampe, l'éventail, les cristaux et les tirs pour y voir.
- **Si Soren tombe :** elle remonte au plafond, mais les grappes brisées le restent.
- **La salle** (`scripts/antre.gd`) : une herse de cristal ferme la sortie tant qu'elle est là. L'ancien passage direct vers les cristaux est effondré.
- **Son corps** suit le chemin de son cou, os par os, ce qui lui permet d'épouser le sol, le mur et la voûte. Le modèle sort de `outils/blender/g_tympane.py`. Les réglages du combat sont en haut de `tympane.gd`.

### La faune

Elle n'attaque jamais.

- **Les ourambles** (`harde.gd`, `ouramble.gd`) : trois brouteurs de sept mètres, toujours sur le même sentier. Leur dos porte Soren, et c'est le seul moyen d'atteindre deux corniches. Un tir les arrête et leur fait dresser la tête.
- **Les drefenains** (`drefenain.gd`) : ils ne sortent de leurs trous que si on reste immobile quelques secondes, et plongent au moindre geste.
- **Les lumelins** (`lampions.gd`) : des méduses de l'air. Elles approchent quand on s'arrête et s'éparpillent au premier tir.
- Les fleurs se referment et les plantes s'écartent au passage de Soren (`shaders/flore.gdshader`).

**Le scan.** Garder une bête dans le viseur en mode scan ouvre sa fiche. Les fiches sont gardées dans la partie. Toute bête du groupe `scannables` qui a une fonction `fiche()` peut être scannée.

**Les recoins :** balcon du lac et faille (rebond de mur en mur), canopée et nid des racines (champignons roses), derrière les fougères et sous la source (glissade), derrière le sable (esquive), au-dessus de la harde (à dos de bête), dans le crâne (Tir en éclats), la voix derrière le mur (scan), cage du monte-charge (sauter en route). Ils cachent quatre éclats, une réserve d'énergie, trois carnets et trois mots oumés.

**Fabrication.** La caverne n'est pas en blocs : elle est creusée dans un champ de distance, puis maillée. Sa lumière et celle des plantes sont calculées d'avance, ce qui coûte très peu au téléphone.

**Le style « réaliste cartoon ».** Toutes les salles y sont : de grandes masses de couleur, peu de détails dans les matières, des formes épaisses, aucun trait de contour, et une foule d'objets. Chacune a ses couleurs et ses éléments :

| Salle | Ce qui la distingue |
|---|---|
| Lac de sable | sable doré à longues vagues, éclats noirs tombés de la dune, carcasses à demi enterrées, foreuse échouée |
| Jardin lumineux | mousse, fleurs, parasols, mare bleue |
| Terriers | terre brune, grosses racines orange au plafond, nids, bulbes dorés |
| Galerie des racines | souches orange et champignons roses dans la pénombre |
| Cascade de sable | coulées de sable en trois tons, étagères orange, stalagmites |
| Grande caverne | forêt de fougères arborescentes, lianes, piste de terre de la harde |
| Ossuaire | pierre bleu violet, os crème, corail pâle |
| Source chaude | bassin turquoise, pierre rouille, cheminées à lèvre crème |
| Grotte aux cristaux | cristaux partout, filons d'or dans la roche, jarres et colonnes couchées |
| Monte-charge | réserve oumée : jarres, colonnes, racines ; filons d'or qui s'allument avec le monte-charge |
| Antre de la Tympane | pierre bleue, stalactites, restes de repas ; le milieu reste nu pour le combat |

- *Les formes* : `paver`, `styliser` et `adosser`, dans `outils/grottes_relief.py`. Les parois sont gonflées en grosses pierres rondes (`PAVE` règle leur taille), sans toucher au sol, ni aux recoins ni aux puits. `ROCHERS` et `POINTES` posent les rochers et les stalactites du jardin et de la galerie, `adosser` des groupes de rochers au pied des parois ailleurs, `RACINES` les grandes racines. `LIBRES` garde dégagés les chemins, les objets et les énigmes.
- *Les couleurs* : `TONS` (la pierre de chaque salle) et `teinte`, dans `outils/grottes.py`. `MATIERES`, dans `outils/grottes_scene.py` : ce qui couvre le sol de chaque salle, la clarté des ombres (`penombre`) et la part de blanc dans les lumières (`neutre`).
- *Ce qui remplit les salles* : `outils/grottes_garnir.py`, une ligne par élément (où, combien, quelle taille). Les modèles sont dans `outils/grottes_flore.py` et `outils/grottes_objets.py`. Tout est répété par paquets et disparaît au loin ; rien de cela n'a de collision.
- *Les racines* : leurs fibres suivent le bois, même couché (`fibres`, dans `outils/grottes.py`).
- *La matière* : `shaders/dessin_sous_sol.gdshaderinc`, commune à la roche (`grotte_dessin`) et à la pierre taillée (`pierre_dessin`). Lumière par paliers, creux sombres et arêtes claires entre les pierres, couverture du sol aux bords nets, fissures rares et épaisses, filons d'or, ombres bleutées plutôt que noires. La terre est brune et l'eau bleue, pour qu'on ne confonde pas l'une avec l'autre ; `dessin` sur un nœud `Eau` lui donne ce style. La ligne « un ton en dessous » règle la force générale des couleurs (0,84 ; 1 pour des couleurs pleines).
- *Ce qui est construit* (foreuse, stèle, portique) est habillé comme la surface, par `decor_grottes`.

1. `outils/grottes_relief.py` : ce qui est creusé, ce qui est rempli, les lumières.
2. `outils/grottes_flore.py` : les plantes. `outils/grottes_jeu.py` : salles, recoins, objets, bêtes.
3. Pour tout refaire : `python3 outils/grottes.py`, puis `godot -s outils/vers_godot.gd -- /tmp/grottes.json /tmp/grottes.bin scenes/region/grottes/` (avec affichage : sans lui, les plantes sont perdues), et `godot --headless -s outils/habits.gd -- grottes`.

**Ce qu'on dessine.** Dans les grottes, l'aqueduc et le temple, le jeu ne dessine que les salles qu'on peut voir de là où l'on est. C'est calculé d'avance, case par case, en lançant des rayons partout : `scenes/region/<zone>_vues.tres`, lu par `scripts/vues.gd` et `_montrer` (`scripts/region.gd`). **À refaire dès que la roche ou la pierre d'une zone change**, sinon des trous apparaissent dans les parois : `godot --headless -s outils/vues.gd -- grottes aqueduc temple`, puis `python3 outils/vues.py grottes aqueduc temple` (il faut `pip install embreex scipy`, compter quatre minutes). La liste `VISIBLES` de chaque zone ne sert plus que de secours.

Les modèles des bêtes sortent de `outils/blender/g_ouramble.py` et `g_drefenain.py`, les sons de `outils/sons_grottes.py`.

**Passer d'une zone à l'autre.** `region.aller("grottes", "g1", "chute")` garde tout l'équipement et la sauvegarde. Une seule partie relie toutes les zones, et « Continuer » reprend dans la bonne. Une nouvelle zone s'ajoute dans `SCENES`, en haut de `scripts/region.gd`.

## L'aqueduc oumé

Dix salles et sept recoins, sous la dune du temple. On y entre par les grottes, près du monte-charge. Accès direct sur l'écran de départ : **L'aqueduc** (à sec, depuis l'entrée) et **La citerne** (l'eau revenue).

**À sec.** Vestibule, grande arche au tablier effondré, puis la station de pompage. Les pirates y vident l'aqueduc pour refroidir leurs machines. Leur pompe a trois raccords orange : un tir chacun, et elle explose (`pompe.gd`).

**La fuite** (`deluge.gd`). Le barrage lâche, et Soren dévale le grand canal avec la vague derrière lui. Elle colle à lui sans jamais le tuer : elle le porte et lui prend un peu d'énergie. Elle ralentit s'il traîne, accélère s'il file. Ses réglages sont en haut du fichier.

**Diriger l'eau** (`partiteur.gd`). Au milieu du partiteur, une rigole tournante. Trois disques dorés, un tir sur l'un d'eux, et l'eau change de chemin :

| Disque | Effet | Ouvre |
|---|---|---|
| Vagues | la citerne se remplit | les radeaux, la porte du temple, le dos des filambules |
| Roue | la grande roue tourne, ses augets servent d'ascenseur (`roue_eau.gd`) | la galerie haute et la **gourde** |
| Flèche | le puits se remplit, sa coupelle flotte (`flotteur.gd`) | la surface, dans la dune du temple, dans les deux sens (`margelle.gd`) |

**Sous l'eau.** Soren ne se noie pas : il marche au fond, plus lent et plus léger. Les sons s'étouffent. Le niveau de chaque bassin est un nœud `Bief` (`bief.gd`).

**La gourde oumée** : une réserve de secours qui se remplit toute seule dès que Soren touche de l'eau (bassin, canal, puits, source chaude).

**Les filambules** (`filambule.gd`) : trois échassiers de treize mètres, dont les pattes ressemblent aux colonnes de la citerne. Au moindre bruit, ils se figent, rassemblent leurs pattes et se confondent avec elles (sauf si Soren est au milieu : ils les gardent écartées, pour ne pas le coincer). Si on reste tranquille, ils se remettent à marcher et à boire. Quand la citerne est pleine, leur dos affleure et porte Soren : c'est le seul moyen d'atteindre un recoin. Ils n'attaquent jamais.

**Les recoins :** logement du gardien (glissade), pilier fendu et dessus de la station (rebond de mur en mur), derrière la grande roue, fond de la citerne (Tir en éclats, citerne vide), niche du puits (sauter en route), à dos de filambule. Ils cachent quatre éclats, une réserve d'énergie, deux mots oumés et un carnet. Un troisième mot et un autre carnet sont sur le chemin.

**La suite :** la porte du temple, au bout de la citerne, au ras des hautes eaux. Quand Soren s'en approche, on chuchote derrière (`_ouvrir_seuil`, dans `scripts/aqueduc.gd`). C'est une porte pirate : il la force (voir **Les portes**).

**L'allure.** Le même dessin que les grottes. La roche est bleu canard, en grosses pierres rondes. La pierre des Oumé est crème et rosée : de gros blocs aux coins arrondis, chacun d'un seul ton, de longueurs inégales, un sur quinze gravé de cercles, et des filets d'or qui s'allument avec l'eau (`shaders/pierre_dessin.gdshader`). L'eau est bleue, par larges nappes, avec des traînées d'écume dans le courant. Jarres, colonnes couchées, lianes, racines et mousse sont posées par `outils/aqueduc_garnir.py` ; rien ne pend à hauteur de tête. La station a reçu les guirlandes, les étendards et les tourets des pirates (`decor_aqueduc`, dans `outils/aqueduc_scene.py`).

**Fabrication.** La roche est creusée comme les grottes ; la maçonnerie est taillée au cordeau, pierre par pierre.

1. `outils/aqueduc_relief.py` : ce qui est creusé, et les lampes. `outils/maconnerie.py` : arcs, colonnes, murs, cassures. `outils/aqueduc_pierre.py` : la maçonnerie de chaque salle et les pièces qui bougent.
2. `outils/aqueduc_jeu.py` : salles, recoins, objets, machines, pirates.
3. Pour tout refaire : `python3 outils/aqueduc.py` (il faut `pip install manifold3d mapbox_earcut`), puis `godot -s outils/vers_godot.gd -- /tmp/aqueduc.json /tmp/aqueduc.bin scenes/region/aqueduc/`, avec affichage, et `godot --headless -s outils/habits.gd -- aqueduc`. Si la station change, refaire aussi la carte des pirates : `godot --headless -s outils/carte.gd`.

Le modèle du filambule sort de `outils/blender/g_filambule.py` (sculpture : `filambule_body.py`), les sons de l'eau de `outils/sons_eau.py`.

## Le temple oumé

Neuf salles et quatre recoins, entre l'aqueduc, les dunes et l'arène. Accès direct sur l'écran de départ : **Le temple** (depuis le cellier, sans le Frein), **Le gardien** et **Le grand hall**.

| Salle | Ce qui s'y passe |
|---|---|
| Le cellier | On y arrive par la porte de l'aqueduc. **L'embuscade :** les herses tombent, la lumière se coupe, trois paires d'yeux rouges. Puis le groupe électrogène repart, et le reste de la bande sort du trou percé dans le mur |
| Le sanctuaire | Le terminal du Frein, au milieu. Une porte à deux plaques, pour plus tard (Écho) |
| L'ascenseur | Cinquante-quatre mètres. Il ne marche qu'une fois le Frein acquis |
| La salle des presses | Quatre presses rondes au-dessus d'un vide, un pilier pour souffler au milieu. Au bout, un socle avec un creux rond |
| La salle du gardien | Une statue en morceaux, qui a l'air en panne |
| L'escalier | Une rampe qui s'enroule jusqu'au grand hall. Il s'ouvre avec le cœur du gardien |
| Le grand hall | Les statues, la grande mécanique, l'escalier d'honneur cassé, la tribune. **La grande porte** s'ouvre de l'intérieur, sur les dunes. Ensuite elle se rouvre toute seule, des deux côtés. En face, le couloir de la terrasse et de l'arène |
| La galerie des fresques | Six peintures à lire en mode scan. Au nord, un pont disparu mène à la bibliothèque, pour plus tard (Mémoire) |
| La salle des miroirs | Un double de verre refait les pas de Soren, à l'envers, mais pas avec les mêmes meubles. Récompense : deux esquives à la suite |

**Le gardien** (`scripts/gardien.gd`). Mini-boss en trois phases, sans squelette : dix morceaux qui flottent. Trois plaques tournent autour de son cœur et renvoient les tirs. Le Frein les écarte 4,6 secondes. Ensuite il s'en méfie quelques secondes : ses plaques deviennent orange, et le Frein ne prend pas.

| Attaque | Parade | Phase |
|---|---|---|
| Une main s'abat (rond au sol) | s'écarter | 1, puis deux et trois coups de suite |
| Une main rase le sol | sauter | 1 |
| Son disque part et revient | se baisser ou glisser | 2 |
| Il tourne et fonce, trois fois | esquiver, ou le Frein | 3 |

Réglages en haut du script : `vie_max` (84), `duree_frein`, `mefiance`. Un joueur simulé habile le bat en une minute environ, un joueur moyen en une à trois minutes.

**Les scripts.** `scripts/temple.gd` : l'embuscade, les portes, le jour qui entre par la grande porte. `pilon.gd` : les presses rondes. `plateau_oume.gd` : l'ascenseur. `porte.gd` : la grande porte et les autres (voir **Les portes**). `astre.gd` : la mécanique du hall. `fresque.gd`. `reflet.gd` : le double de verre. `yeux_rouges.gd`.

**Les événements d'une partie.** `region.faire("gardien")` les retient, `region.fait("gardien")` les relit, et la sauvegarde les garde (`faits`) : `seuil`, `embuscade`, `gardien`, `coeur`, `grande_porte`, `miroirs`, `fouisseuse`.

**Pour le refabriquer :**

1. `outils/temple_pierre.py` : la maçonnerie. `vide` creuse l'air d'une salle, `coque` donne ses murs, `met` pose la pierre, `dore` l'or, `nuit` la pierre bleu nuit. `statue(pose)` sculpte un Oumé, `dresser` le pose à la taille voulue.
2. `outils/temple_garnir.py` et `outils/temple_objets.py` : jarres, lampes, livres, sable. `outils/temple_pieces.py` : ce qui bouge (presses, gardien, porte, bannières).
3. `outils/temple_jeu.py` : salles, recoins, objets, machines, pirates.
4. `outils/fresques.py` : les six peintures.
5. `python3 outils/temple.py`, puis `godot -s outils/vers_godot.gd -- /tmp/temple.json /tmp/temple.bin scenes/region/temple/` (avec affichage), puis `godot --headless -s outils/habits.gd -- temple`. Si les murs du cellier ont changé : `outils/carte.gd`.

Dans la matière de la pierre (`shaders/pierre_dessin.gdshader`) : `module` règle la taille des blocs, `fissures` le nombre de lézardes, `ouvert` la part du jour qui entre.

## Les portes

Quatre portes coulissantes séparent les zones. On passe de l'une à l'autre en marchant : ni couloir, ni écran noir.

| Porte | Entre | Sorte | La première fois |
|---|---|---|---|
| Vestibule | grottes et aqueduc | oumée | rendre l'énergie au monte-charge, puis scanner le disque |
| Cellier | aqueduc et temple | pirate | arracher le boîtier avec les pinces, ou le faire sauter : un tir chargé, ou cinq tirs |
| Grande porte | temple et dunes | grande | la commander de l'intérieur |
| Terrasse | temple et arène | oumée | scanner le disque |

**La règle.** Rouge : fermée. Or : ouverte à Soren. Une porte n'est scannée ou forcée qu'une fois (`fait("porte_<clé>")`, `grande_porte`), et pour les deux côtés. Ensuite elle s'ouvre toute seule quand il approche, et se referme derrière lui. Elle ne se referme jamais sur lui ni sur une bête, et elle pousse dehors une caisse oubliée. Dans une partie d'avant les portes, un côté déjà visité compte comme ouvert.

**Le chargement caché** (`scripts/voisinage.gd`) :

1. À moins de 24 mètres, si Soren vient vers la porte, la zone d'à côté se lit en tâche de fond, puis ses collisions se préparent, quelques millisecondes par image.
2. Si elle n'est pas prête quand il arrive, la porte force : elle vibre, elle clignote, elle grince.
3. Porte encore fermée, tout change de place d'un coup : Soren, sa visière, sa lampe et ce qu'il tient passent dans la nouvelle zone, sans bouger. L'ancienne reste là, visible et solide, mais ne décide plus de rien.
4. La porte s'ouvre. L'air, la lumière du ciel et le fond sonore se fondent quand il passe.
5. Elle se referme : la zone qu'il a quittée s'en va, petit à petit. S'il est resté de son côté, c'est la nouvelle qui s'en va, et l'ancienne reprend où elle en était.

L'écran noir (`Region.aller`) ne sert plus qu'à la chute du forage, au monte-charge, au puits et aux salles d'épreuve. C'est aussi le secours si une zone refuse de se charger.

**Règles à garder :**

- Toutes les zones partagent les mêmes coordonnées. Leur racine reste à l'origine, sans rotation. L'arène est dessinée autour de sa terrasse, puis `percer.decaler` la met à sa place, 177,8 mètres à l'ouest.
- Chaque zone s'arrête net au plan de la porte (`outils/percer.py`, appelé par les générateurs). Déplacer une porte : changer ses coordonnées dans les deux générateurs et dans `COUPES`, puis refaire les salles visibles.
- Une porte se pose dans les deux zones, au même endroit, avec la même `cle`, et `cote` à 1 du côté des x positifs, à -1 de l'autre. Elle regarde toujours vers l'est ou l'ouest.
- Le temple est creux dans les dunes et dans l'arène : son dessin est entier, sa collision n'est qu'une coquille (`percer.coquille`), et le sable n'y entre pas (`percer.evider`).
- Une zone n'a qu'un `WorldEnvironment`, nommé `Environnement`. Ses réglages propres sont dans `_sien` ; `_rendre_air` y revient en douceur.
- Un script qui charge un gros modèle dans `_ready` doit le demander avec `preload` : sinon l'image se fige à l'ouverture.

**Refaire les portes.** `python3 outils/portes.py` (il faut `pip install manifold3d`), puis `godot --headless -s outils/portes_range.gd`. Leurs mesures sont dans `MESURES`, en haut de `scripts/porte.gd`. Les pierres à lancer sont taillées d'avance par `outils/cailloux.gd`.

## La lumière des sous-sols

Dans les grottes et l'aqueduc, `scripts/lampe.gd` s'occupe de tout ce qui bouge dans la lumière. Ses réglages sont en haut du fichier.

- **La lampe du casque** s'allume seule sous terre. Le bouton **Lampe** (ou L) la coupe. Elle est plus douce là où le jour tombe : la force par salle est dans `LAMPE`, en haut de `grottes.gd` et `aqueduc.gd`.
- **Ses ombres sont vraies.** Un petit œil placé dans la lampe, sur le côté du casque, regarde ce qu'elle voit : colonnes, bêtes, pirates, cristaux. Si l'image reste sous 45 images par seconde pendant quatre secondes, les ombres du décor s'arrêtent, puis celles des bêtes.
- **Ce qui vit éclaire en respirant.** La lumière des plantes et des cristaux bat lentement, sur eux et sur la roche autour. Elle monte quand Soren approche. Une grosse chute ou une explosion envoie un anneau de lumière qui court dans la grotte.
- **Les tirs et la charge** éclairent les parois en passant, et chaque impact éclaire la roche à une dizaine de mètres.
- **Le jour passe par les fêlures du verre** : ombres des fêlures au sol, lames de lumière et poussière dans les rais (`rai.gd`, `poussiere.gd`).

La roche garde sa lumière calculée d'avance. Chaque point y range aussi la couleur propre de la pierre, et quelle part de sa lumière vient d'un être vivant ou du jour : c'est ce qui permet de la faire bouger pour presque rien. Le code commun est dans `shaders/sous_sol.gdshaderinc`. Une nouvelle zone souterraine n'a qu'à appeler `Lampe.creer(self, matière de la roche)`.

Dans un shader, ne jamais écrire `smoothstep` avec la grande borne en premier : le résultat n'est pas défini et change d'un téléphone à l'autre. Écrire `1.0 - smoothstep(petite, grande, x)`.

**Ne pas entrer dans la pierre.** Une colonne n'est pleine que vue de dehors. Avant de se hisser, Soren vérifie donc que rien ne barre le chemin (`_passe`), et si un pas franchit quand même une paroi, il est ramené (`_garder_dehors`, dans `joueur.gd`). Dernier filet : coincé dans une fente, il pousse le stick et ne bouge plus, il revient en moins de deux secondes là où il marchait (`_se_degager`).

## Les coups reçus

La visière montre d'où vient le coup, et l'état de Soren (`scripts/blessure.gd`, `shaders/degats.gdshader`) :

- **L'éclat** : rouge, du côté du tir ; tout autour s'il vient de face, en bas s'il vient de derrière. Plus fort si le coup est gros ou si la vie est basse.
- **Les bords** rougissent sous 68 % de vie et se ferment peu à peu. Sous 38 %, ils battent comme un cœur, de plus en plus vite.
- **Les fêlures** du verre apparaissent à 72, 50, 32 et 17 % de vie. Elles se referment quand l'énergie remonte.
- La tête part du côté opposé au coup, l'affichage tressaute. `secousses` (dans le joueur) coupe ces mouvements.

Une attaque nouvelle appelle `blesser(points, origine)` si elle repousse Soren, ou `blesser(points, Vector3.INF, venu_de)` si elle ne fait que le toucher.

## Les indices

Un indice ne s'affiche qu'une fois par partie : utiliser `joueur.indice(texte)` au lieu de `joueur.message.emit(texte, durée)`. La région retient ceux qui ont été lus, et la sauvegarde aussi. En revenant dans une salle déjà vue, la visière rappelle son nom puis s'efface ; le conseil de la salle revient tant qu'on est en mode scan.

## Les pirates

Un pirate seul se débrouille. À plusieurs, ils forment une bande qui réfléchit (`scripts/escouade.gd`).

**Les caractères.** Chacun a un prénom et un tempérament, visible au scan :

| Caractère | Courage | Comment il se bat |
|---|---|---|
| Recrue (`bleu`) | Faible | Sursaute, tremble, tire large. Fuit ou se rend quand les autres tombent. |
| Pirate (`gars`) | Moyen | Solide à plusieurs, vacille seul. |
| Ancien (`dur`) | Fort | Garde son calme, contourne, change souvent d'abri. |
| Tête brûlée (`fou`) | Sans limite | Fonce à la lame, en zigzag. |
| Meneur (`meneur`) | Fort | Porte un fanion jaune. Donne les ordres, relève ceux qui craquent. L'abattre fait peur à toute la bande. |

**La peur.** Elle monte quand un camarade tombe (surtout le meneur), quand il est touché, contourné, ou près d'une grenade. Elle baisse à plusieurs, et quand Soren est touché. Elle fait trembler l'arme et rallonge le temps passé à couvert. Trop haute, il craque : il détale en regardant derrière lui, se terre dans un coin, ou s'agenouille les mains en l'air. Un pirate épargné laisse un peu d'énergie et s'en va ; un ancien peut reprendre son arme dès qu'on lui tourne le dos. Le dernier debout se rend, ou devient enragé.

**Les tactiques.** La bande en change toutes les cinq à huit secondes, et le meneur l'annonce :

- *Déborder* : un ou deux passent par le côté, hors de vue, pendant que les autres tirent autour de Soren.
- *Bonds* : une moitié avance, l'autre couvre.
- *Déloger* : Soren se cache ou ne bouge plus, une grenade arrive.
- *Assaut* : Soren est faible, ou ils sont en confiance ; deux chargent.
- *Repli* : le moral tombe, ils reculent d'un cran.
- *Recherche* : ils l'ont perdu et fouillent, l'arme levée (voir « Se cacher »).

Deux tireurs à la fois, trois dès qu'ils sont trois, quatre à partir de six. Une fois touché, un pirate peut rouler de côté au lieu d'attendre le tir suivant. Ils se découvrent pour tirer, rechargent, plongent quand un tir chargé les vise, et sautent les petits vides.

**La difficulté** se règle en haut de `scripts/pirate.gd` :

| Réglage | Ce qu'il change |
|---|---|
| `PALIERS` | Vie et dégâts selon l'endroit : 0,8 au cimetière d'épaves et au camp, 1,1 dans la cale et l'aqueduc. |
| `SURSAUT` | Chance qu'un tir simple casse son geste : une sur deux pour une recrue, une sur cinq pour un ancien. |
| `ROULADE` | Chance de rouler de côté une fois touché. |
| `ECART_TIR`, `VITESSE_TIR` | Précision et vitesse de leurs tirs. |

Vie d'un pirate : 7,5 (6 pour une recrue, 9 pour un ancien, 10,5 pour le meneur), 21 pour un ferrailleur. Un tir enlève 13 points d'énergie, la lame 22, une grenade 32 au plus.

**La grenade** (`scripts/grenade.gd`) est un bidon trafiqué qui clignote ; un cercle rouge montre sa portée. Les pinces l'attrapent, et Tir la renvoie. La garder plus d'une seconde et demie la fait sauter dans la main.

**Se cacher.** Un pirate ne voit que devant lui, et seulement ce qui dépasse.

- *Ce qu'il voit* (`_regarder`, `_attention` dans `scripts/pirate.gd`) : un cône de 48 degrés de chaque côté, jusqu'à 23 mètres en plein jour. Moins loin si Soren est à l'ombre ou baissé ; sous terre, éteindre la lampe divise presque la distance par deux. Plus Soren est loin, baissé ou à moitié caché, plus il met de temps à comprendre : environ une seconde à huit mètres, cinq à vingt mètres.
- *Ce qui cache* (`scripts/regard.gd`) : tout le décor. Les murs, les caisses, même celles qu'on attrape, les vases tant qu'ils sont entiers, et les objets qu'on traverse en marchant (tas de tôle, machines, grandes feuilles). Baissé derrière une grande caisse, Soren est invisible ; debout, sa tête dépasse. Les drones et les projecteurs suivent la même règle.
- *Ce qu'il entend* : les tirs, un vase cassé, une caisse lancée, et les pas. En courant on l'alerte à quatorze mètres, baissé à un mètre à peine. Il va voir **l'endroit du bruit** : une caisse lancée au loin l'attire ailleurs.
- *L'œil dans la visière* (`_yeux` dans `scripts/visiere.gd`) : il apparaît au-dessus d'un pirate qui se doute de quelque chose et se remplit. Plein, Soren est repéré. Il ne se voit que si Soren a le pirate sous les yeux : jamais à travers le décor ni au bord de l'écran, pour ne trahir la position de personne.
- *Les trois filets* en haut à droite de la visière (`_coin`) suivent la courbe du verre : la vitesse (pleine à 80 km/h), la visibilité et la température du canon, avec un cran là où la charge est prête. La visibilité (`Regard.visibilite`) tient compte de la lumière, de la posture, de l'allure et de ce qui entoure Soren. Un pirate que Soren voit, ou vient de voir, compte pour ce qu'il aperçoit vraiment ; les autres n'y changent rien, là encore pour ne pas les trahir.
- *Le doute* : d'abord il s'arrête et regarde. Si ça se précise, il va voir, et il **appelle un collègue** s'il y en a un de libre à moins de trente mètres. Le collègue le rejoint et prend un autre côté. Ils regardent derrière quelques caisses, puis laissent tomber, mais restent méfiants 45 secondes : ils voient mieux et comprennent plus vite.
- *La recherche* : après un combat, s'ils ne le voient plus pendant six secondes, chacun prend son coin. Le premier va où ils l'ont vu en dernier, les autres fouillent les cachettes autour (les abris de leur carte), de plus en plus loin, sans repasser au même endroit. Ils abandonnent au bout de 32 secondes sans le voir (`PATIENCE`, dans `scripts/escouade.gd`).

**La radio.** La visière capte ce qu'ils se disent : si Soren voit celui qui parle, le texte s'affiche au-dessus de sa tête ; sinon il s'écrit en bas de la visière, toujours au même endroit, pour ne pas trahir sa position. Le « ! » ne se voit pas non plus à travers les murs. Les phrases sont dans `MOTS`, en haut de `scripts/escouade.gd`. Aucune voix, seulement un grésillement (`outils/sons_pirates.py`).

**Les rencontres.** Les postes sont dans `PIR` (`outils/region_dunes.py`) et `app` (`outils/camp.py`) : `qui` pour le caractère, `fait` pour l'occupation avant l'alerte, `ronde`, et `vers` pour un messager. Dans la salle des moteurs, la recrue court prévenir la cale : si elle arrive, une embuscade attend Soren.

**Les corps** (`scripts/corps_pirate.gd`). Les gestes viennent de vraies captures de mouvement, libres de droits, adaptées aux deux modèles. Par-dessus, tout est calculé : le pas s'allonge avec la vitesse sans glisser, les jambes courent dans un sens pendant que le buste vise dans l'autre, le corps plie là où le tir le touche, et la chute est physique. Les gardes de la scène du Colosse utilisent les mêmes.

**Après avoir changé une salle où il y a des pirates**, refaire leur carte (cases, abris, sauts) : `godot --headless -s outils/carte.gd`, puis ce qui leur cache la vue : `godot -s outils/regard.gd -- dunes_region aqueduc temple` (avec affichage), `python3 outils/regard.py` et `outils/regard_range.gd` avec les mêmes zones. Pour les mouvements : `outils/mouvements/liste.py` (la liste), puis `adapter.py` et `ranger.gd`.

## Les drones de récup

Ils gênent plus qu'ils ne blessent. Un seul script, `scripts/drone.gd`, et un poste par drone dans le nœud Pirates de la région (`genre`).

| Drone | Ce qu'il fait | Comment s'en sortir |
|---|---|---|
| Guetteur | s'agrippe à l'armure, ralentit et draine un peu | une esquive le décroche et le sonne |
| Crécelle | se charge une seconde, puis paralyse | s'éloigner ou se cacher |
| Cogneur | recule, charge et repousse | se décaler : dans un mur, il reste sonné et encaisse le double |

Pirates et drones lâchent des gouttes d'énergie. Les ennemis d'une salle reviennent à chaque partie reprise, ou après quatre minutes.

## La raie de verre

Elle règne sur la mer de verre et se voit de loin, en rond dans le ciel. Douze mètres d'envergure, 46 m/s en piqué.

- **Trop rapide pour être blessée :** les tirs ricochent. Le Frein tiré pendant son plongeon la cloue 4,5 secondes, et là elle encaisse. Avant d'avoir le Frein, on ne peut que l'éviter : c'est une raison de revenir.
- Elle se cabre et crie, puis plonge au ras du sol. On passe dessous en glissant, ou on se met derrière une aiguille. Sans couloir pour plonger, elle passe au-dessus et sème des éclats.
- Sous la moitié de sa vie, elle enchaîne deux plongeons.
- Elle chasse au ras du sable : au-dessus de 4,6 m et dans les recoins, elle laisse Soren tranquille.
- Récompense : sa glande. Le Frein se recharge en 1,8 seconde au lieu de 3. Elle ne revient pas.

Réglages dans `scripts/raie.gd`.

## Les coyotes de verre

Deux meutes : trois bêtes dans la dune creuse, cinq devant le temple. `scripts/meute.gd` est la tête (où est Soren, qui il regarde, qui il vise), `scripts/coyote.gd` le corps.

- Elles hurlent, observent de loin, puis encerclent. Celui que Soren regarde sert de leurre et feinte ; un autre mord dans le dos. Il grogne juste avant : le son vient du bon côté.
- Visé, un coyote se cache derrière une dune ou une aiguille. Il saute de côté quand il voit partir un tir, et contourne les bulles de Frein.
- Si Soren se perche, ils se mettent à l'abri et attendent.
- À chaque perte, la meute se replie. Le dernier s'enfuit et prévient les autres : les meutes suivantes esquivent mieux et attaquent plus vite, jusqu'à ce qu'on quitte le jeu.
- Chaque coyote abattu rend 8 points d'énergie. Une meute vaincue est remplacée au bout de deux minutes et demie.

**Leur carrure.** Trapus, garrot bombé, gueule large : ils encaissent quatre tirs au lieu de trois, mais courent un peu moins vite (9,2 m/s, contre 10,5 avant la version 0.1.32) et mordent un peu moins fort (7). Mesuré avec un joueur simulé, un combat reste aussi long qu'avant. Réglages en haut de `scripts/coyote.gd`.

**Le mouvement.** Un coyote va où pointe son corps : il prend de l'élan, ralentit dans les virages serrés et penche. Seuls ses bonds le déplacent de côté. `scripts/pattes.gd` pose chaque pied sur le terrain et l'y laisse tant qu'il porte. L'allure suit la vitesse : pas, trot, galop. Ce fichier peut servir à toute autre bête à pattes.

**La voix.** De vrais enregistrements de chiens et de loups, libres de droits (`sons/CREDITS.md`). Chaque bête a son timbre, et le son la suit.

**Les sons de Soren :** le vent de la course reste un souffle et ne monte qu'aux grandes vitesses (`_vent`, fin de `scripts/joueur.gd`). La prise d'un objet joue `saisie.wav`, un quart de seconde. Un son bref se règle là où il est joué, dans `Sons.jouer(nom, volume, hauteur)` ; éviter d'y mettre un son de plusieurs secondes.

**Les voix des autres bêtes** viennent aussi de vrais animaux (`outils/sons_betes.py`) : vaches ralenties pour l'ouramble et le filambule, rat pour le drefenain, oiseaux et singes de forêt pour la raie, lion pour le Colosse, porc et lion pour la Fouisseuse et la Tympane. Une bête paisible demande la parole avant de crier : `Sons.peut_crier(espèce, position)` n'en laisse parler qu'une à la fois, avec sept à vingt secondes de silence, et jamais la même espèce deux fois de suite avant longtemps. Les pas lourds passent par `Sons.pas_lourd`.

La raie et le coyote sont animés os par os par `scripts/anime_os.gd`, sans animation enregistrée. Accès direct sur l'écran de départ, sans toucher à la partie en cours.

## L'allure des bêtes

Les sept bêtes sculptées (coyote, raie, Colosse, Tympane, ouramble, filambule, drefenain) suivent la direction artistique : des aplats à bord net, deux tons par zone, de grosses mèches, de gros éclats de verre taillés en facettes, aucun grain. Celles des dunes portent de l'obsidienne, comme le décor.

- **Refaire un modèle** : `python3 outils/blender/atelier.py coyote dossier` (il faut le module Python `bpy`), puis copier `dossier/glb/coyote.glb` dans `modeles/`. Pour le Colosse, copier aussi `colosse_plaques.json`, qui dit où ses plaques renvoient les tirs.
- `outils/blender/<nom>_body.py` : la forme et les couleurs de chaque bête. `outils/blender/dessin.py` : le style commun (matières, mèches, éclats).
- `shaders/bete.gdshader` : la lumière par paliers et le liseré clair sur le dessus du corps, qui détache la bête du décor. `AnimeOs.teinter`, dans `scripts/anime_os.gd`, l'applique ; chaque bête y donne sa teinte et son liseré.

## La Fouisseuse

Premier boss du jeu. Elle bondit hors du sable : un rond rouge annonce la sortie, un rond orange la retombée. Sa carapace dévie tout, sauf quand le Frein la ralentit. Le noyau de sa queue prend le double de dégâts.

Sa vie est coupée en trois. À chaque tiers perdu, elle s'arrache au Frein et change d'attaque :

1. elle plonge sur Soren ;
2. elle peut jaillir sous ses pieds, et crache des orbes en replongeant ;
3. elle enchaîne deux bonds, et sa retombée lance une onde de choc à sauter.

Sa vie ne remonte pas quand Soren tombe. Après la victoire : la première clé du Cœur, la voix de Maar, la porte de l'ouest et le terrier au sud.

## La cité suspendue (l'ambiance est validée par Romain le 30 décembre)

**Un seul gouffre immense, et le labyrinthe accroché à ses parois** au lieu d'être creusé dedans : on voit toujours le ciel, l'eau et le vide. Les Terrasses, les Bassins et le sanctuaire de l'Ancre ont été refondus dedans : tout tient dans une seule scène, sans écran noir. On y arrive par la porte ouest du Défilé. Sur l'écran de départ : **La cité suspendue**, et un départ direct dans **Les jardins**, **Les bassins** et **Le sanctuaire** (Soren y a le Frein et les Semelles de verre ; l'Ancre se gagne dans le sanctuaire). **L'Agrippe**, sur la ligne des combats, commence sur l'île avec l'Ancre.

**Le repère, c'est la grande cascade figée**, au centre, visible de partout. Elle est creuse : trente-trois dalles en l'air y montent du bassin jusqu'aux toits, et quatre ponts y mènent (un est cassé). En bas, elle traverse la voûte du sanctuaire et s'arrête au-dessus du terminal.

| Étage | Hauteur | Son air | Ses toiles | Ce qu'on y trouve |
|---|---|---|---|---|
| Les toits et les jardins | 16 à 31 m | soleil, vent, bêtes qui volent | indigo | la fente (l'arrivée), les maisons des toits, les ateliers, les séchoirs, et les jardins : une grande brèche à l'ouest, en gradins, avec ses cultures et ses rigoles |
| La cité | 0 à 5 m | brume blanche | prune | deux rues l'une sur l'autre, la tour à grimper, le chemin des toits, le quartier de l'est |
| Les berges et les bassins | -20 à -11 m | ombre froide | jade | le grand rideau figé, la maison sans porte, et la grotte des bassins sous le quartier de l'est |
| Le sanctuaire | -48 à -26 m | presque le silence | jade | un anneau au-dessus de l'eau, l'île et le terminal de l'Ancre |

**La brèche et les blindages.** Au bout de la rue des séchoirs, la Main Noire a percé la paroi : c'est l'entrée du chantier du Boutefeu. Elle a aussi fermé deux caches d'un blindage à fissures rouges, l'une sur les toits, l'autre sur les berges : il faut le Percuteur.

### Les passages sont des parcours

Demande de Romain : on passe d'un quartier à l'autre en sautant, en glissant et en courant sur les murs.

| Parcours | De | À | Ce qu'on y fait |
|---|---|---|---|
| La fente | le Défilé | les toits | glisser sous une dalle basse, courir sur le mur au-dessus d'un trou |
| La course du vent | les toits | les ateliers et les jardins | trois rochers en l'air et deux murs, au-dessus du vide |
| La grande rigole | les jardins | les séchoirs | une glissade sur l'eau figée, avec un saut |
| Le toboggan des tisserands | les séchoirs | la rue haute | une glissade dans la roche |
| La galerie du rideau | le quartier de l'est | la rue basse | un trou à sauter, un mur à courir, une poutre basse |
| Le déversoir | le quartier de l'est | les bassins | une poutre basse, un mur à courir, puis une glissade |
| Le trop-plein | les bassins | les berges | une glissade le long des cuves |
| La grande coulée | la rue basse | les berges | la plus raide, avec un saut |
| La vis | les berges | le sanctuaire | la porte qui bat (il faut le Frein), puis la plus longue glissade |
| L'anneau | l'entrée du sanctuaire | l'île du terminal | deux murs à courir, puis des piliers |
| Le puits | le sanctuaire | la cascade | une fois l'Agrippe endormie : figer une pierre, atteindre la toile rose, remonter d'un bond |

Dans les galeries, tomber ne coûte rien : les trous ont des marches pour revenir au départ. Au-dessus du gouffre, on tombe un étage plus bas et on remonte par la cascade, la cheminée ou les **toiles roses** (rose = rebond). Les murs où l'on court sont droits, en pierre claire, avec un filet d'or à hauteur des pieds.

**Glisser** : les coulées sont dans le groupe `verre`, comme les pistes de la grande descente. Avec les Semelles de verre, Soren y surfe tout seul (20 à 24 m/s en bas).

**Cinq recoins** : la loge du guetteur (à mi-hauteur de la cheminée), la réserve des tisserands (au fond du deuxième trou de la galerie du rideau), la maison sans porte (on y entre par le toit), la remise des plongeurs (dans la grotte des bassins : la doublure étanche), la niche du sanctuaire. Une réserve d'énergie est au fond de la grande cuve : sans la doublure, le froid chasse Soren. **La terrasse du ciel** ne s'atteint qu'avec l'Ancre ; au fond, une porte de pierre claire mène aux **Nids**. Un sixième recoin, **le perchoir des tisserands**, attend le Grappin : un anneau d'or flotte au-dessus du vide, au sud des toits.

### Ce que gardent les recoins des Chutes

Un recoin doit récompenser celui qui le trouve : aucune pièce cachée n'est vide, et chacune raconte quelqu'un.

| Lieu | Recoin | Ce qu'on y trouve |
|---|---|---|
| Cité | la loge du guetteur | sa longue-vue, ses cartes, ses fanions dans un panier |
| Cité | la réserve des tisserands | deux métiers avec l'ouvrage dessus, les cuves de teinture, les écheveaux qui sèchent |
| Cité | la maison sans porte | la table mise pour trois, un bateau d'enfant et des cubes |
| Cité | le perchoir des tisserands | des cerfs-volants, et les bobines qui allaient avec |
| Cité | la niche du sanctuaire | des bêtes d'argile au collier d'or, des bougies : on remerciait l'Agrippe |
| Cité | la remise des plongeurs | les casques de cuivre, les filets, les harpons, les coquillages |
| Cité | les deux caches blindées (Percuteur) | le butin de la Main Noire : étoffes volées, or oumé, caisses, un hamac |
| Nids | le terrier | un nid, trois œufs, et tout ce qui brillait dans la région |
| Nids | l'atelier sous la tour | le dernier métier, les bobines, les écheveaux |
| Chantier | la veine | les cristaux, et un wagonnet plein resté sur ses rails |
| Chantier | la réserve blindée | la dynamite du Boutefeu, rangée avec soin |
| Grand Vide | la grotte de l'eau | la porteuse d'eau, et une tasse pour chacun de ceux qui sont partis |
| Grand Vide | la niche aux draps | le linge encore étendu, les paniers |
| Prise d'eau | la loge du vannier | son lit, ses clés de vannes, la maquette du réseau jusqu'aux Dunes |
| Prise d'eau | la poche du courant | mille ans d'objets emportés par l'eau, et ce qui a poussé dessus |
| Trône | le fond de la tasse | le thé du Géant, jamais fini : les feuilles, le sucre, un petit nid |
| Trône | derrière sa tête | ce que ceux de la ville montaient lui porter : statuettes, fleurs, bougies |

`outils/recoins.py` est la boîte à objets : elle trouve les murs, le sol et le plafond d'une pièce creusée dans la roche (`Recoin(dens)`), et y accroche étagères, tentures, métiers, filets, racines, champignons, cristaux. Chaque lieu compose ses pièces à la fin de `extra`, dans `outils/<lieu>_scene.py`. Les maillages s'appellent `menu_…` : ils ne se dessinent qu'à moins d'une vingtaine de mètres, donc un recoin ne coûte rien quand on est ailleurs. Rien n'y porte de collision.

Les **galeries** qui relient les quartiers sont habillées par `RE.galerie` (même fichier) : chacune annonce où elle mène. Vers le Grand Vide, les paniers et les étoffes de ceux qui sont partis ; vers la prise d'eau, des conduites et des fuites ; vers les Nids, des plumes et un cerf-volant ; vers le chantier, les flèches et les caisses de la Main Noire ; vers le Trône, le chemin des offrandes. Tout est contre les murs, le passage reste libre.

**Les murs des pièces.** Romain : « les murs manquent cruellement de détail ou de contraste ». Dehors, le soleil et les strates dessinent la roche ; dedans, une pièce tenait dans une seule strate et l'ombre y était une couleur unie. Essai sur la prise d'eau (version 0.1.70), validé, puis étendu à la cité, aux Nids, au chantier, au Grand Vide et au Trône. Le Défilé, à ciel ouvert, garde son dessin. Sous un toit de roche :

- la paroi est faite de **grosses pierres** : chacune a sa couleur (prise dans la palette du lieu), une cassure en travers et un bord en facettes ; entre elles, un vrai creux, large ici, serré là, jamais un trait régulier ;
- la **lumière vient des lampes** : calculée d'avance (force, direction, ombre des parois), posée par paliers sur chaque pierre ; près d'une ouverture, le jour renvoyé par la roche s'y ajoute ;
- le **sol** est en terre battue de trois tons à grands bords souples ;
- de loin, les creux et les facettes s'effacent : il ne reste que les couleurs des pierres.

Une zone l'adopte en posant `DEDANS` dans `outils/<lieu>.py` : `taille` des pierres, `creux` et `bord` (profondeur et largeur des joints), `triangles`, `lampes`, `maille` (finesse de la lumière au sol), `lisse` (ce qui garde son enduit, comme les façades de la cité). `lampe_chaude`, dans la palette de `outils/<lieu>_scene.py`, règle la couleur des lampes. `outils/canyon_dedans.py` creuse la roche et calcule la lumière ; `shaders/canyon.gdshader` dessine les pierres. Les deux font **le même calcul**, à partir des mêmes nombres (`scenes/region/pierres.res`, rangés par `outils/pierres_range.gd`) : changer l'un, c'est changer l'autre. Le relief n'est taillé que dans les vraies pièces ; sous un simple surplomb, le dessin suffit. On creuse, on ne gonfle jamais, et la collision garde le mur lisse d'avant (`choc_…`) : rien ne change dans les déplacements.

Pire vue de chaque lieu, avant et après, en milliers de triangles : cité 384 et 385, Nids 361 et 370, chantier 311 et 325, Grand Vide 351 et 367, Trône 340 et 347, prise d'eau 343 et 368.

**Ce qu'on ne dessine pas.** Pour ménager le téléphone, la prise d'eau cache ce qu'on ne peut voir de nulle part dans une salle (`CACHES`, dans `scripts/prise.gd`). La liste se calcule : `godot --headless --path . -s outils/cachables.gd -- prise 1.6` essaie des centaines d'endroits et des milliers de lignes de vue. À relancer si la roche ou les machines changent. La première liste, faite à la main, laissait un trou sur le ciel au camp des pompistes et au belvédère.

La **cache des berges** est creusée dans la vraie paroi (`RBL`, dans `outils/cite.py`) : avant, sa porte blindée était plantée en terrain ouvert, et on pouvait la contourner.

### L'Agrippe, la bête du sanctuaire

Le boss des Chutes (essai ; Romain n'a pas encore donné son avis). Une grande grimpeuse que les Oumé ont laissée garder le lieu : corps de paresseux, gueule de chauve-souris, une peau tendue entre les pattes pour planer. Mille ans de gouttes ont couvert son dos de calcaire. Elle dort contre la voûte, on la prend pour un rocher. **Elle se réveille quand Soren revient sur l'île avec l'Ancre.**

**L'idée du combat : elle se laisse tomber, donc l'Ancre peut la figer en plein vol.** Son dos renvoie les tirs, son ventre qui luit prend tout.

| Attaque | Parade | Phase |
|---|---|---|
| Elle s'arrête, regarde Soren, et plane jusqu'à lui (rond au sol) | l'Ancre pendant le vol, ou s'écarter | 1, puis deux vols de suite en phase 3 |
| Retombée, elle balaie d'un coup de griffes | reculer | 1 |
| Elle secoue la cascade : des glaçons tombent (ronds bleus) | s'écarter, ou en figer un et se mettre dessous : si elle plane dedans, elle s'assomme | 2 |
| Elle descend au ras de l'eau et charge en ligne droite | faire un pas de côté | 2 |
| Elle éteint la salle | suivre la lueur de son ventre et le bruit de ses pas | 3 |

Si Soren tombe, elle reprend les forces de la phase en cours, pas plus. Vaincue, elle ne meurt pas : elle se rendort au bord de l'île, et on peut la scanner. La trappe du puits et la toile rose s'ouvrent, et une réserve d'énergie apparaît. La sauvegarde le retient (`faits` : `agrippe`).

Réglages en haut de `scripts/agrippe.gd` : `vie_max` (96), `duree_prise`, `annonce`, `vol`, `repos`, les dégâts. `PROFIL` décrit la paroi où elle grimpe : à changer si la forme de la salle change. Son corps : `outils/blender/agrippe_body.py`, puis `python3 outils/blender/atelier.py agrippe`. Un joueur simulé habile la bat en deux minutes environ, un joueur moyen en deux à quatre minutes. Ses cris sont, pour l'instant, ceux d'autres bêtes en plus grave.

**L'air change avec la hauteur** : `ETAGES`, en haut de `scripts/cite.gd` (couleur et densité de la brume, lumière, vent). Le même script ne dessine pas le gouffre quand on est dans le sanctuaire, et l'inverse (`PLAFOND`).

**La carte** montre le gouffre de côté, comme une coupe, avec la couleur de chaque étage (`ETAGES` dans `scripts/carte_holo.gd`). Le Défilé n'a pas encore de carte.

**La palette** : pierre crème et gris bleu, mousse vert profond, eau turquoise. La roche des Chutes (`shaders/canyon.gdshader`) prend ses couleurs en réglages ; sans rien préciser, ce sont celles du Défilé. Celles de la cité sont dans `PALETTE`, à la fin de `outils/cite_scene.py`.

| Pour changer | Où |
|---|---|
| Tout ce qui est sculpté. Tout se place par un angle (0 = est, 90 = nord) et une distance à la paroi : rues (`corniche`), maisons (`maison`), passages (`boite`), trous (`fosse`), jardins (`jardins`, `RJ`), grotte et cuves (`grotte`, `CUVES`), sanctuaire (`sanctuaire`) | `outils/cite.py` |
| Une glissade : ses points, puis `couloir` (creuse la roche) et `coulee` (pose l'eau figée ; `ruptures` = les endroits où il faut sauter) | `outils/cite.py` : `TISS`, `COUL_`, `DEV_`, `BASS_`, `VIS`, `RIG_` |
| Un mur où courir : `pan`. Pas plus de 11 m de vide, sinon Soren retombe avant le bout | `outils/cite_scene.py` |
| Les dalles, les ponts, les toiles roses, les objets cachés, les salles, la décoration, la palette, les parcours du robot (`ROUTES`) | `outils/cite_scene.py` |
| La hauteur des rebonds : `rebond` | `scripts/toile_tendue.gd` |

La roche est découpée en huit morceaux (`MORCEAUX`), pour que le téléphone ne dessine que ceux qu'il a devant lui.

Pour refaire la salle (la deuxième commande sans `--headless`), puis la carte si les sols ont bougé (voir **La carte**) :

```
python3 outils/cite.py
godot -s outils/vers_godot.gd -- /tmp/cite.json /tmp/cite.bin scenes/region/cite/
godot --headless -s outils/habits.gd -- cite
```

## Le chantier du Boutefeu

La carrière à ciel ouvert où la Main Noire dynamite la paroi. On y entre par **la brèche**, au bout de la rue des séchoirs, dans la cité suspendue. Le contraste est voulu : la cité est claire, vide et silencieuse ; le chantier est ocre, encombré, plein de monde et de bruit. Fabriqué par `outils/chantier.py` (la roche) et `outils/chantier_scene.py` (ce qui est construit) ; le comportement est dans `scripts/chantier.gd`.

    python3 outils/chantier.py
    godot -s outils/vers_godot.gd -- /tmp/chantier.json /tmp/chantier.bin scenes/region/chantier/
    godot --headless -s outils/habits.gd -- chantier
    godot --headless -s outils/carte.gd -- chantier          (la carte des pirates)

**Le plan.** Des gradins autour d'un trou : la banquette du nord (y = 7), le camp à l'ouest et la mise à feu à l'est (y = 0), les banquettes basses (y = -7), le fond (y = -14). Au milieu, **la tour de forage** : des planchers y tournent jusqu'en haut, et des passerelles cassées en partent sur trois hauteurs. Au sud, derrière un éboulis, **le cratère**.

**Aller à la mise à feu**, au choix :

- par l'ouest : la rampe des wagonnets, le camp, puis **la course du vide** (deux grandes tôles où courir, une benne pendue entre les deux) ;
- par l'ouest encore, mais dans la roche : **les galeries**, la poudrière, et on ressort au fond du camp ;
- par l'est : **les bennes** de la grue, puis une tôle où courir ;
- par le bas : la tour, une passerelle, et un échafaudage.

Tomber ne tue pas. Au fond, une **toile rose** volée aux Oumé renvoie jusqu'à l'entrée ; la **goulotte** (un filon de glace) redescend de la mise à feu.

**La mise à feu** (`scripts/detonateur.gd`). Soren s'approche de la poignée, il appuie. Le fil brûle à travers toute la carrière, trois charges sautent, puis l'éboulis du sud. Le passage reste ouvert pour toute la partie (`faits` : `bouchon`).

**Les recoins :** la veine (éboulis à fissures jaunes, dans les galeries), la réserve blindée (au fond, au nord), et deux carnets.

### Le Boutefeu

`scripts/boutefeu.gd`. Chef des dynamiteurs : tête nue, noir de suie sauf là où étaient ses lunettes, une hotte de dynamite au dos, un marteau-piston à la place du bras droit. Son modèle part de celui du Ferrailleur en chef : `python3 outils/blender/boutefeu.py <dossier> boutefeu '{"tris":21000,"tex":2048}'`.

- **Son bouclier renvoie les tirs.** Sa tête dépasse, mais elle encaisse presque tout. Sa hotte, dans le dos, n'est pas protégée.
- **Il lance de la dynamite** (`scripts/dynamite.gd`). Les pinces l'attrapent, et renvoyée dans ses jambes, elle fait sauter sa garde : c'est la clé du combat.
- **La ruée** : une bande rouge au sol montre où il va passer. S'il finit dans la paroi, son marteau y reste planté. Quand le marteau frappe le sol, l'onde se saute.
- **Phase 2**, il siffle : la carrière saute par cercles (`scripts/mine_feu.gd`), le premier sous Soren. Des pierres tombent, bonnes à lancer.
- **Phase 3**, son bouclier éclate. Il lance trois paquets de suite et se rue deux fois.
- **La fin** : sa hotte prend feu.

À régler sur le nœud **Boutefeu** : `vie_max`, `degats_renvoi`, `duree_sonne`, `vitesse_ruee`, `degats_onde`. Des joueurs simulés, qui visent sans trembler, le battent en 60 à 90 secondes en renvoyant cinq ou six paquets ; à la main, compter plus.

Une fois battu, plus aucun coup de mine ne résonne dans le canyon (`_mine` dans `scripts/canyon.gd`).

### Le Percuteur

L'arme du Boutefeu. Un coup de piston, lourd et court (24 m), qui chauffe beaucoup et bouscule tout autour. Il casse les **boucliers** et les **blindages à fissures rouges** ; il vient aussi à bout des fissures jaunes. Chargé, il frappe plus large. Il n'ouvre que des réserves et des cachettes, jamais la route principale. Réglages : `chauffe_percuteur` dans `scripts/joueur.gd`, et les lignes « percuteur » de `scripts/projectile.gd`.

**Les pirates à bouclier** (`scripts/bouclier.gd`, case `bouclier` d'une `Apparition`). La tôle renvoie les tirs, mais s'écarte quand le porteur tire. Un tir chargé l'écarte un instant, le Percuteur la casse et met l'homme à terre. Il y en a un à la mise à feu ; deux autres arrivent quand Soren ramasse le Percuteur, pour l'essayer tout de suite.

Les boucliers, la dynamite, le détonateur et les portes blindées sont dessinés par `outils/explosifs.py`, puis `godot --headless -s outils/portes_range.gd -- explosifs pirates`.

**Pour le téléphone.** `scripts/chantier.gd` ne dessine ni le cratère quand on est dans la carrière, ni la carrière quand on est dans le cratère, ni l'intérieur des galeries de loin. Le pire des 72 points de vue mesurés fait 328 000 triangles.

## Les Nids

La grande falaise au-dessus de la cité, ses aiguilles de pierre et sa mer de nuages. On y entre par **la terrasse du ciel**, donc avec l'Ancre. C'est là qu'on trouve **le Grappin**. Le contraste est voulu avec le chantier : personne ici, pas un pirate, seulement le vent, la lumière du matin et des bêtes chez elles. Sur l'écran de départ : **Les Nids** (l'arrivée), et **Le Grappin** (la tour du fileur, le Grappin déjà en main).

    python3 outils/nids_pieces.py
    godot --headless -s outils/portes_range.gd -- nids_pieces nids_pieces      (les bêtes, la marche, le dévidoir)
    python3 outils/nids.py
    godot -s outils/vers_godot.gd -- /tmp/nids.json /tmp/nids.bin scenes/region/nids/
    godot --headless -s outils/habits.gd -- nids

**Le chemin.** La falaise est en fer à cheval, ouverte au nord. On monte d'abord sans le Grappin, puis tout s'ouvre.

| Étape | Hauteur | Ce qu'on y fait |
|---|---|---|
| L'arrivée | 12 m | sauter sur le premier nid accroché au-dessus du vide, puis courir sur le vieux pan de mur |
| La crèche | 14 à 21 m | traverser la grotte où grandissent les petits |
| Les pierres qui tombent | 21 à 28 m | en figer deux avec l'Ancre, et monter dessus |
| L'aire de l'ouest | 28 m | sauter l'arche cassée jusqu'à la tour |
| **La tour du fileur** | 28 m | prendre le Grappin |
| L'aiguille du nord | 29 m | le premier anneau ; ensuite, deux anneaux de suite |
| Le grand nid | 34 m | la maison de la mère, avec une réserve d'énergie |
| **L'escalier des nuées** | 39 m | voir plus bas |

**Les raccourcis.** Du grand nid, le vieux torrent ramène au départ en glissant. Et l'anneau d'or qu'on voit dès l'arrivée, inutile sans le Grappin, mène en deux gestes à l'escalier : l'épaule de l'aiguille du milieu, puis sa toile rose.

**Quand on tombe**, on ne revient pas au début de la salle : on reprend au dernier endroit sûr où Soren s'est tenu (les repères du groupe `Reprises`). La chute coûte 8 points d'énergie.

**Trois recoins** : le terrier (au fond de la crèche, en se baissant), l'atelier sous la tour (on s'y laisse tomber par le balcon, une toile rose en fait remonter), l'aire oubliée (il faut le Grappin).

### Le Grappin

Le dévidoir d'un fileur oumé : un fil d'or qui s'accroche aux **anneaux d'or** (`scripts/grappin.gd`, `scripts/anneau.gd`). Aucune charge, aucune chaleur.

- **Accrocher** : le bouton choisit tout seul l'anneau le plus près du regard, à moins de 27 m, plus haut que Soren, et sans rien devant. L'anneau grossit et le bouton s'entoure d'or. Un appui donné un peu trop tôt est gardé un tiers de seconde.
- **Se balancer** : le fil ravale 40 % de sa longueur, ce qui donne l'élan. Le joystick en ajoute. En haut, l'élan s'épuise et Soren redescend : le fil ne lâche jamais tout seul, sauf si une paroi le coupe ou si Soren touche le sol.
- **Lâcher** : Saut, ou le même bouton. Lâcher en remontant donne un coup de pouce vers le haut. On retrouve alors son esquive, son saut de mur et sa course murale.

Réglages en haut de `scripts/grappin.gd` : `PORTEE`, `PART` (la longueur gardée), `VITE` (la vitesse la plus haute), `PESANTEUR`. Repère pour placer un anneau : 9 à 14 m au-dessus du départ, 8 à 13 m devant ; Soren retombe 20 à 28 m plus loin, jusqu'à 6 m plus haut.

### L'escalier des nuées

Le chemin de la ville, prévu au scénario : une volée de dalles qui part dans le ciel, vers une grande porte ronde. À la quatrième marche, Maar la fait sauter sous les yeux de Soren, du haut vers le bas : « Rien de personnel. » Il reste trois marches. Plus tard, la Mémoire rejouera l'escalier. Tout est dans `scripts/nids.gd`. La réplique est écrite, sans voix, tant que les voix sont en attente.

### Les bêtes de la falaise

`scripts/nichee.gd`. Treize bêtes, dont la mère du grand nid, presque trois fois plus grosse. Chacune a son petit cerveau : elle se repose, se lisse les plumes, suit Soren du regard quand il approche, se gonfle, puis s'envole. Un tir en fait partir plusieurs, les plus proches d'abord. En l'air, elles tournent au-dessus du vide, contournent les aiguilles, et reviennent se poser là où Soren n'est pas. De temps en temps, l'une repart faire un tour sans raison. Les petits réclament de loin, se taisent quand on vient, et plongent au fond du nid de trop près. Aucune n'attaque. Elles n'ont pas encore de cri à elles.

**Le reste du décor.** La mer de nuages : `scripts/nuages.gd` et `shaders/nuages.gdshader`. Les nids, les niches, les paniers pendus, les cordes à linge et les fils d'or de la tour : `outils/nids_scene.py`. Les tissus ont été volés aux séchoirs de la cité, dans les mêmes couleurs.

**Pour le téléphone.** Le pire des 80 points de vue mesurés fait 348 000 triangles. Au-delà de la dix-huitième, les marches de l'escalier sont un modèle tout simple.

## Le Grand Vide

La fissure par où la région s'est vidée quand le Cœur s'est tu. **Tout y tombe sans fin** : des rochers, des poutres, des jarres, une maison entière, et la dernière chute d'eau qui coule encore. On traverse sur ce qu'on fige. On y entre par la rue haute de la cité, ou par une galerie au départ des Nids. Il faut **l'Ancre** pour le bas, **l'Ancre et le Grappin** pour le haut. Sur l'écran de départ : **Le Grand Vide**, avec les deux.

    python3 outils/vide_pieces.py
    godot --headless -s outils/portes_range.gd -- vide_pieces vide_pieces      (ce qui tombe : maison, rochers, poutre, jarre, porte, dôme, banc)
    python3 outils/vide.py
    godot -s outils/vers_godot.gd -- /tmp/vide.json /tmp/vide.bin scenes/region/vide/
    godot --headless -s outils/habits.gd -- vide

| Étape | Hauteur | Ce qu'on y fait |
|---|---|---|
| La descente | 0 m | la terrasse des exilés, leur charrette ; les pierres qui tombent se figent et se traversent |
| Les pans | 1,5 à 3 m | figer un pan de mur dans sa chute, et courir dessus |
| Le pont | 3 m | les travées tombent l'une après l'autre : en figer trois, puis courir avant qu'elles repartent |
| Le camp du treuil | 3 m | cinq pirates descendent une charge au bout d'un câble |
| **La grande chute** | 10 à 9 m | figer l'eau : elle devient un mur de verre, sur lequel on court |
| Les porteuses | 16 à 29 m | des pierres à anneau d'or : l'anneau ne tient que si la pierre est figée. L'Ancre, puis le Grappin |
| Le chemin du haut | 17 à 23 m | figer une maison qui passe, y entrer par une porte, en ressortir par l'autre |
| **La porte du Trône** | 29 m | elle mène au Trône du Géant |

**Quand on tombe**, on reprend au dernier replat sûr, pour 8 points d'énergie.

**Deux recoins** : la grotte de l'eau (derrière la grande chute, en longeant la paroi), et la niche aux draps (un anneau caché, tout en haut).

**Ce qui tombe.** `scripts/pierre_anneau.gd` (la porteuse et son anneau), `scripts/maison_chute.gd` (la maison creuse), `scripts/debris.gd` (la foule de petits débris, sans collision), et `BlocChute` pour le reste. Une chose qui tombe finit en bas de la fissure et repart d'en haut : rien ne s'épuise.

**L'eau vive** : `scripts/cascade_vive.gd` et `shaders/cascade_vive.gdshader`. En rideau, elle entraîne Soren vers le bas ; en torrent (`couche`), elle l'emporte dans son sens (`courant`, en mètres par seconde). Figée par l'Ancre, elle devient un mur ou un sol, où l'on glisse avec les Semelles si `glissante` est vrai.

**Pour le téléphone.** Le pire des points de vue mesurés fait 306 000 triangles.

## La prise d'eau

L'endroit où l'aqueduc des Dunes puise dans les Chutes. **L'eau y court encore, parce que l'aqueduc l'appelle.** On y entre par la galerie au bout des bassins de la cité, et on ressort dans la station de pompage de l'aqueduc : c'est le retour vers les Dunes prévu au scénario. Il faut **l'Ancre**. Sur l'écran de départ : **La prise d'eau**.

    python3 outils/prise_pieces.py
    godot --headless -s outils/portes_range.gd -- prise_pieces prise_pieces      (la roue, le manège, les seaux, la vanne)
    python3 outils/prise.py
    godot -s outils/vers_godot.gd -- /tmp/prise.json /tmp/prise.bin scenes/region/prise/
    godot --headless -s outils/habits.gd -- prise

| Étape | Hauteur | Ce qu'on y fait |
|---|---|---|
| Le collecteur | 0 à 3 m | une grosse conduite ronde, à contre-courant : figer le torrent, courir dessus jusqu'à l'îlot, recommencer |
| **Le puits des roues** | 3 m | la grande roue monte Soren d'un étage. Figer la chute qui la pousse l'arrête |
| Le camp des pompistes | 14 m | trois pirates et leur pompe |
| Le manège | 20 m | sauter sur un plateau qui tourne, en descendre de l'autre côté |
| **Le grand toboggan** | 20 à -24 m | une descente de 120 m qui fait le tour du puits, à 25 m/s. Trois torrents la coupent : les figer en glissant, ou sauter |
| La bouche de l'aqueduc | -24 m | la sortie vers les Dunes, et la noria : des seaux qui remontent sans fin au-dessus du collecteur |

**Le retour.** Côté aqueduc, la vanne de pierre (`scripts/bouche_prise.gd`, dans la station) ne s'ouvre pas de l'extérieur. Elle roule quand Soren arrive par l'eau, et reste ouverte (le fait `prise`).

**Trois recoins** : la loge du vannier (on y tombe, sous l'entrée), la poche du courant (il suffit de se laisser emporter par le dernier torrent), le belvédère du puits (il faut le Grappin).

**Les roues** : `scripts/roue_vive.gd`, droite ou couchée (`couchee`), avec la chute qui la pousse (`chute`). **La noria** : `scripts/noria.gd`. **Un trou au milieu d'une galerie** : `scripts/gouffre.gd`.

**La couleur de la roche** passe de l'ocre des Chutes au bleu de l'aqueduc en descendant : `bascule` (la hauteur) et `teinte_bas` dans `shaders/canyon.gdshader`.

**Pour le téléphone.** Le pire des 104 points de vue mesurés fait 323 000 triangles. `CACHES`, en haut de `scripts/prise.gd`, dit ce qu'on ne dessine pas depuis chaque salle.

## Le Trône du Géant

Le sommet du canyon, au-dessus des nuages. On y monte par la porte ronde du Grand Vide. Il faut **l'Ancre et le Grappin**. C'est là qu'est **la deuxième clé du Cœur**. Sur l'écran de départ : **Le Trône** (depuis le bas de l'escalier) et, dans les combats, **Le Géant**.

    python3 outils/geant_pieces.py
    godot --headless -s outils/portes_range.gd -- geant_pieces geant_pieces      (le corps du Géant, bloc par bloc)
    python3 outils/trone_pieces.py
    godot --headless -s outils/portes_range.gd -- trone_pieces trone_pieces      (l'arène, la tasse, la cuillère, la ville au loin)
    python3 outils/trone.py
    godot -s outils/vers_godot.gd -- /tmp/trone.json /tmp/trone.bin scenes/region/trone/
    godot --headless -s outils/habits.gd -- trone

**L'escalier.** Cinq marches de 5,20 m, faites pour lui. Chacune se monte autrement :

| Marche | Comment |
|---|---|
| 1 | par ses éboulis |
| 2 | une pierre de la faille, figée par l'Ancre |
| 3 | deux piliers à 3 m l'un de l'autre, de mur en mur |
| 4 | sa cuillère, posée en travers |
| 5 | l'anneau d'une pierre figée : l'Ancre, puis le Grappin. Bien lancé, on atterrit dans l'arène |

### Le combat

`scripts/geant.gd`. Le Géant est assis sur son Trône, derrière une arène ronde de 12,5 m de rayon. Il est fait de blocs qui flottent, tenus par des fils d'or. Tout son mouvement est calculé : deux bras à coude, un buste qui se penche, une tête qui suit Soren. Trois temps, une barre de vie en trois parts :

1. **Les poings.** Il les abat là où est Soren (un rond rouge prévient), et l'onde se saute. Le poing planté montre son **sceau d'or**, au poignet. Il balaie aussi l'arène du bras : ça se saute. Deux sceaux à briser.
2. **Les mains ouvertes.** Son cœur est derrière deux battants. Ils ne s'ouvrent que quand il force : **l'Ancre retient sa main pendant qu'elle tombe**, et on tire dans le cœur. Il lance aussi des pierres : figées en vol, elles font un abri.
3. **Le cœur à nu.** Les battants tombent, et le bord de l'arène aussi (il reste 9 m de rayon). Un **trait de lumière** traverse l'arène : il se saute, ou une pierre figée l'arrête. Pendant qu'il le charge, le cœur prend plus de dégâts.

**Quand Soren est vaincu**, on reprend au début du temps en cours, pas du combat. Tomber dans le vide coûte 8 points d'énergie, sans rien recommencer.

**Il ne meurt pas.** À la fin, il baisse les bras, regarde Soren, et lui tend la clé dans sa main ouverte. Puis il pose le menton sur son poing, et sa main reste là : **on y monte, elle emmène derrière sa tête**. Pour en redescendre, on remonte dessus.

Réglages en haut de `scripts/geant.gd` : la vie (`vie_max`, `vie_sceau`, `vie_coeur`), la durée des ouvertures (`duree_prise`, `duree_plante`), les dégâts, l'annonce et la vitesse des coups à chaque temps. `ECHELLE` règle sa taille. L'arène, les fils d'or qui la ferment, les bords qui tombent et la clé : `scripts/trone.gd`.

Repères, avec des joueurs simulés : un bon joueur le bat en 2 min 15 environ, un joueur moyen en 3 minutes ou plus. L'Ancre est obligatoire : sans elle, on ne passe pas le deuxième temps.

**Deux recoins** : le fond de la tasse (on y saute depuis la cuillère), et derrière sa tête, d'où l'on voit la ville.

**Pour le téléphone.** Du bas de l'escalier, l'arène et le Géant ne sont pas dessinés : la dernière marche les cache. Le pire des 104 points de vue mesurés fait 371 000 triangles, depuis la niche.

## Les Chutes suspendues : le Défilé de l'ouest

La deuxième région, en cours : le Défilé de l'ouest, qui mène à la cité suspendue (section d'avant).

**Comment on y va.** Dans l'aventure : après la Fouisseuse, on monte l'escalier de l'ouest de l'arène, on passe sous l'arche, et l'escalier des Oumé s'enfonce sous la dune (l'écran devient noir le temps de descendre). On arrive derrière la porte de l'est du défilé ; le même escalier ramène à l'arène. Pour l'essayer tout de suite : le bouton **Le Défilé** de l'écran de départ. La porte de l'ouest, au bout de la rivière, mène aux Terrasses (l'écran devient noir le temps de passer).

**L'idée.** L'inverse des dunes : un canyon vertical, humide, vivant et lumineux, mais muet. La grande cascade est arrêtée net, ses éclaboussures et ses gouttes restent en l'air. Ce qui est figé ne bouge plus du tout ; le peu qui vit encore (l'eau du bassin, les plantes, les toiles) se remarque.

**Ce qu'on y trouve, d'est en ouest :**

- **le défilé** : une fente étroite et sombre, deux blocs coincés au-dessus, de grands cercles oumés gravés dans la roche, et un filet d'or au sol qui montre la route ;
- **le cirque** : la cascade figée au nord, à l'ombre ; le bassin turquoise (on perd pied au milieu) et la rivière ; la paroi sud en plein soleil ;
- **les rochers suspendus** : le coup de mine des pirates a arraché un pan de paroi, et les blocs sont restés en l'air. Ils font un escalier jusqu'à la **corniche des séchoirs**, où les toiles des Oumé pendent encore (recoin) ;
- **le chantier de la Main Noire**, au pied de la paroi sud, et le fil de mine qui court jusqu'à la plaie ;
- **derrière la chute** : on passe de chaque côté des filets d'eau, jusqu'à une alcôve et une cache avec une réserve d'énergie (recoin) ;
- **l'ancien chemin des Oumé** : des dalles dans le sable, puis des pas dans la rivière, jusqu'à la porte de la cité.

**Qui s'y trouve.** Quatre dynamiteurs de la Main Noire sur leur chantier, que les pirates ont nivelé : un fait sa ronde, un travaille au pied de la paroi, deux traînent près du conteneur, et un drone veille au-dessus de l'échafaudage. Ils se battent comme ceux des dunes (abris, contournement, grenades). Une volée de bêtes de falaise est arrêtée en plein virage au-dessus du bassin ; sept autres, bien vivantes, tournent haut dans le cirque et battent des ailes de temps en temps (`scripts/voliers.gd`).

**Les couleurs.** Falaises ocre chaud en strates, eau turquoise franche, verdure en deux verts, eau figée pâle et laiteuse. Le rouge reste aux portes fermées, le doré au chemin.

**La lumière.** L'étoile est haute, au nord : la paroi sud est au soleil, le fond et la paroi nord dans une ombre qui tire vers le bleu, réchauffée par ce que renvoie la roche éclairée. L'ombre des parois est calculée d'avance, point par point ; une peau simplifiée du canyon porte ombre sur Soren et sur ce qui est construit. Des rais traversent le cirque devant la paroi à l'ombre.

**Les sons.** Le vent en fond, l'écho du canyon sur les bruits de Soren, et de loin en loin une mine des pirates, sourde.

| Pour changer | Où |
|---|---|
| La forme du canyon, la chute, les rochers, la corniche | `outils/chutes.py` (un volume qu'on creuse et qu'on remplit, comme les grottes) |
| La volée figée, l'eau figée, les séchoirs, les buttes du fond | `outils/chutes_decor.py` |
| Les portes, le chemin, le chantier et ses pirates, les jarres, les rais | `outils/chutes_scene.py` |
| Ce qui sert à toutes les salles des Chutes : strates, lumière calculée, plantes, ciel, brume | `outils/canyon_*.py` (voir plus bas) |
| Les couleurs de la roche, la mousse, l'ombre | `shaders/canyon.gdshader` |
| L'eau arrêtée | `shaders/eau_figee.gdshader` |
| Le ciel | `shaders/ciel_chutes.gdshader` |
| Le vent, les mines au loin, l'eau où l'on patauge, l'arrivée par une porte | `scripts/canyon.gd` (le même pour toutes les salles des Chutes) |

Pour refaire la salle :

```
python3 outils/chutes.py
godot -s outils/vers_godot.gd -- /tmp/chutes.json /tmp/chutes.bin scenes/region/chutes/
godot --headless -s outils/habits.gd -- chutes
```

La deuxième commande ne doit pas être lancée avec `--headless` : sans vrai moteur d'image, les semis de plantes sont enregistrés vides. Si le chantier change de place ou de forme, refaire aussi la carte des pirates : `godot --headless -s outils/carte.gd`.

**Les outils communs aux salles des Chutes.** Chaque salle a son fichier (`outils/chutes.py`, `outils/cite.py`, et les trois anciennes) qui dessine son plan, puis appelle dans l'ordre :

| Fichier | Ce qu'il fait |
|---|---|
| `outils/canyon_base.py` | la grille, les bruits, les mélanges doux, la direction de l'étoile |
| `outils/canyon_parois.py` | les strates et leurs saillies, puis le volume de roche ; `CALME` (0 à 1) rend la roche plus droite là où elle est taillée |
| `outils/canyon_rond.py` | pour les zones bâties autour d'un centre (la cité, le chantier, les Nids, le Trône) : boîtes, rampes, couloirs et coulées, dits en angle, distance et hauteur |
| `outils/canyon_peau.py` | la peau de la roche, sa lumière calculée d'avance, où pousse la mousse ; `TRIANGLES` règle sa finesse, `VERT_HAUT`, `VERT_MAX` et `VERT_OMBRE` la verdure, `LUEUR_MIN` la pierre claire dans l'ombre |
| `outils/canyon_flore.py` | les modèles de plantes et leur semis, les toiles, l'eau figée, les buttes du fond ; `DENSITE` et `LIANES` règlent leur nombre |
| `outils/canyon_scene.py` | la scène : roche, plantes, ciel, brume, étoile ; `REMPLACE` change une ligne de son en-tête (palette, air, script) |

Une salle de plus dans les Chutes, c'est donc un fichier de plan, un fichier de scène, et une ligne dans `SCENES` et `NOMS` de `scripts/region.gd`.

## Les Chutes suspendues : les Terrasses

**Refondu dans la cité suspendue (plus haut).** Cette salle n'est plus sur le chemin ni sur l'écran de départ. Elle reste de côté dans le projet, et une partie sauvée ici reprend à l'entrée de la cité.

La deuxième salle des Chutes : les cultures et les séchoirs des Oumé, en gradins. C'est un lieu sans ennemi, fait pour se promener et fouiller.

**Comment on y va.** Par la porte de l'ouest du Défilé, en suivant la rivière. Pour l'essayer tout de suite : le bouton **Les Terrasses** de l'écran de départ.

**L'idée.** Tout est resté en place, et il n'y a plus personne : les toiles sur leurs cadres, les cuves de teinture avec la couleur séchée au fond, les lits dans les maisons, les rangs de cultures que personne n'entretient. L'eau des rigoles s'est arrêtée entre deux gradins.

**Ce qu'on y trouve :**

- **la promenade**, au bord de la rivière : l'ancienne allée dallée, les cuves des teinturiers, deux rangs de séchoirs, deux gardiens de pierre ; un filet d'or part de la porte et mène au premier escalier ;
- **les cinq gradins**, au sud, en plein soleil : sur chacun, des séchoirs, des rangs de cultures à moitié disparus, un muret au bord. On monte de l'un à l'autre par un escalier, tantôt à l'est, tantôt à l'ouest. Trois rigoles descendent d'un gradin à l'autre ; derrière la petite cascade arrêtée du deuxième gradin, une niche avec un éclat de mémoire (recoin) ;
- **les maisons**, au nord, à l'ombre : huit pièces creusées dans la paroi, sur deux corniches reliées par des escaliers taillés dans la roche. La corniche du haut est cassée : il faut sauter pour atteindre la dernière maison, où attend une réserve d'énergie (recoin). De grands cercles gravés luisent sur la paroi ;
- **le pont** et le **trou d'eau** (on y perd pied), au milieu ;
- **le gouffre**, à l'ouest : le sol s'arrête, la rivière aussi. Qui tombe reprend au bord, avec un peu d'énergie en moins ;
- **l'escalier des Bassins du bas**, au bord du gouffre : il descend au fond (section suivante) ;
- **deux portes fermées**, pour la suite : le Grand Vide (tout en haut des gradins, à l'ouest) et la porte blindée du chantier du Boutefeu (sur la berge nord, sous l'étendard).

**Les couleurs et la lumière.** Les mêmes que le Défilé. Les gradins sont au soleil, les maisons dans l'ombre bleue. Sur les gradins, la mousse reste en plaques sombres le long des rigoles : tout verts, ils faisaient une pelouse.

| Pour changer | Où |
|---|---|
| Le plan : rivière, gradins (hauteur `H_T`, profondeur `L_T`, nombre `N_T`), corniches, maisons, gouffre, rigoles, escaliers | `outils/terrasses.py` |
| Les rangs de cultures, les cascades arrêtées, les séchoirs (et combien portent une toile) | `outils/terrasses.py`, après l'appel de `canyon_flore.py` |
| Les portes, l'allée, les cuves, les murets, les lits, les objets cachés, les cercles gravés, les rais | `outils/terrasses_scene.py` |
| Où l'on reprend après une chute | les deux salles `te1` et `te2`, dans `outils/terrasses_scene.py` |

Pour refaire la salle (la deuxième commande sans `--headless`, comme pour le Défilé) :

```
python3 outils/terrasses.py
godot -s outils/vers_godot.gd -- /tmp/terrasses.json /tmp/terrasses.bin scenes/region/terrasses/
godot --headless -s outils/habits.gd -- terrasses
```

Une chose à savoir : la peau qui porte ombre est faite ici à partir du volume entier. Une peau plus grossière coupait les angles des gradins et les mettait à l'ombre.

## Les Chutes suspendues : les Bassins du bas

**Refondu dans la cité suspendue (plus haut).** Cette salle n'est plus sur le chemin ni sur l'écran de départ. Elle reste de côté dans le projet, et une partie sauvée ici reprend à l'entrée de la cité.

La troisième salle des Chutes : le fond du gouffre, sous les Terrasses. Un lieu sans ennemi, avec une eau glacée et un nouvel équipement.

**Comment on y va.** Par l'escalier des Bassins, au bord du gouffre des Terrasses (l'écran devient noir le temps de descendre). Pour l'essayer tout de suite : le bouton **Les Bassins** de l'écran de départ.

**L'idée.** La rivière des Terrasses tombait ici. Elle s'est arrêtée en l'air : dix filets figés pendent de l'entaille jusqu'au premier bassin, et des rochers tombés avec elle sont restés suspendus. Du premier bassin, l'eau passait de bassin en bassin, en six étages, jusqu'au grand bassin. Chaque trop-plein s'est figé en rideau. L'eau des bassins, elle, vit encore : turquoise, et glacée.

**Ce qu'on y trouve, d'est en ouest :**

- **l'escalier** : on sort d'un tunnel, en haut de la paroi sud, à côté de la grande chute ; une seule volée descend jusqu'au premier bassin ;
- **le bassin de la chute** et, derrière les filets figés, **l'alcôve du sanctuaire** : deux gardiens de pierre, un grand cercle d'or dans le sol, et la porte du sanctuaire de l'Ancre. **Elle bat trop vite pour qu'on passe : il faut tirer le Frein dessus.** Elle monte alors pour de bon, reste ouverte quelques secondes, et ne retombe jamais sur Soren (`scripts/porte_battante.gd`). Un filet d'or y mène depuis le pied de l'escalier ;
- **les bassins en étages** : quatre bassins plus petits, trois mètres plus bas à chaque fois. Sur la berge nord, à l'ombre, l'allée dallée des Oumé et ses volées de six marches ; sur la berge sud, au soleil, les arbres, de gros blocs et le squelette d'une grande bête ;
- **la remise des teinturiers** (recoin) : une pièce dans la paroi sud, à hauteur du quatrième bassin, à moitié cachée par un bloc. Un éclat de mémoire ;
- **le grand bassin**, large et profond. Dessus, **le ponton des plongeurs de la Main Noire** : c'est là qu'on trouve la **doublure étanche**. Leur cloche est restée au fond ;
- **le kiosque englouti** (recoin), au fond du grand bassin : une réserve d'énergie. À côté, l'anneau du siphon, qui descendra vers les Forges ;
- **la prise d'eau**, dans la paroi sud : sa vanne est fermée (la suite : il faudra l'Ancre).

**L'eau glacée.** On peut patauger partout. Dès que l'eau arrive à la poitrine, le froid compte : un message prévient, puis Soren ressort au dernier point de reprise, avec 8 points d'énergie en moins. Plus c'est profond, plus c'est rapide : environ deux secondes au milieu d'un petit bassin, une et demie au fond du grand. **La doublure étanche** supprime tout ça : on peut alors marcher au fond des bassins, la tête sous l'eau. Elle est gardée avec la partie, comme le reste de l'équipement.

**Les couleurs et la lumière.** Celles du Défilé. La berge sud est au soleil, le fond et la berge nord dans l'ombre bleue ; les margelles des bassins sont d'une pierre pâle, qui ressort dans l'ombre.

| Pour changer | Où |
|---|---|
| Les bassins (place, taille, niveau, profondeur : liste `BASSINS`), les étages (`RX`), la largeur du gouffre, l'escalier, l'alcôve, la remise | `outils/bassins.py` |
| La grande chute, les rideaux figés, les perles | `outils/bassins.py`, après l'appel de `canyon_flore.py` |
| Les portes, l'allée et ses marches, le ponton, le kiosque, les objets cachés, les cercles gravés, les rais, les points de reprise | `outils/bassins_scene.py` |
| Combien de temps on tient dans l'eau froide | `froid`, à la fin de `outils/bassins_scene.py` (5 secondes à la poitrine) ; la règle est dans `scripts/canyon.gd` |
| L'effet de la doublure | `scripts/objet.gd` (genre `DOUBLURE`) et `scripts/canyon.gd` |

Pour refaire la salle (la deuxième commande sans `--headless`) :

```
python3 outils/bassins.py
godot -s outils/vers_godot.gd -- /tmp/bassins.json /tmp/bassins.bin scenes/region/bassins/
godot --headless -s outils/habits.gd -- bassins
```

Les bassins ont chacun leur niveau d'eau : `scripts/canyon.gd` en garde la liste (`bassins`), et le grand bassin est au niveau de la zone (`niveau_eau`).

## Les Chutes suspendues : le sanctuaire de l'Ancre

**Refondu dans la cité suspendue (plus haut).** Cette salle n'est plus sur le chemin ni sur l'écran de départ. Elle reste de côté dans le projet, et une partie sauvée ici reprend à l'entrée de la cité.

La quatrième salle des Chutes, taillée dans la montagne derrière la grande chute. C'est là que Soren prend **l'Ancre**, son deuxième pouvoir oumé. Le gardien du sanctuaire n'est pas encore construit.

**C'est la salle d'essai du style « labyrinthe ».** Romain veut des niveaux pleins de passages, de galeries et de parcours, comme un terrain de jeu. Le sanctuaire a donc trois étages qui se recoupent partout, neuf salles et quatre recoins. Si l'essai est validé, la même idée s'appliquera aux Terrasses et aux Bassins.

**Comment on y va.** Par la porte qui bat, dans l'alcôve des Bassins (il faut le Frein). Pour l'essayer tout de suite : le bouton **Le sanctuaire** de l'écran de départ.

**L'étage du milieu.**

- **La nef** : deux rangs de colonnes, l'allée dallée, deux rigoles où l'eau s'est arrêtée, un puits de jour. Au bout de chaque rigole, un **avaloir** : on peut s'y laisser tomber dans les conduits.
- **La rotonde de l'Ancre** : la coupole, le grand puits de jour, la douve d'eau vive, l'estrade en étoile et le **terminal de l'Ancre**. Rester devant : il envoie Soren dans la salle d'épreuve de l'Ancre, et le ramène avec le pouvoir. Cinq arches s'ouvrent dans son mur, six fenêtres au-dessus, et deux rampes descendent du bord de la douve vers les conduits.
- **Le déambulatoire** : un couloir qui fait tout le tour de la rotonde, de la nef à la nef. Deux **loges** en hauteur, dans son mur : il faut sauter et grimper. Celle du nord est un recoin (un éclat).
- **La chapelle du passeur** (recoin), derrière le mur nord de la nef : une statue au disque d'or, un éclat, et **l'escalier** qui monte à la tribune du nord.
- **Le cellier**, derrière le mur sud : des jarres, et un **puits** qui tombe dans les conduits.

**L'étage du bas.**

- **Les conduits** : deux couloirs sous les rigoles de la nef, deux traverses, un bras vers le puits du cellier. L'eau y est figée partout, au sol et en filets au plafond.
- **La citerne**, sous le seuil. Derrière sa porte basse, **la cheminée** : douze mètres, deux murs face à face. En rebondissant d'un mur à l'autre, on sort tout en haut, dans la tribune du sud.
- **La crypte de l'Ancre** (recoin), sous l'estrade du terminal : un couloir étroit part de la traverse de l'ouest. Un éclat.

**L'étage du haut.**

- **Les deux tribunes**, de chaque côté de la nef, avec une fenêtre au-dessus de chaque colonne. Les **chapiteaux** sont larges : on passe de la fenêtre au chapiteau de plain-pied, puis on saute de l'un à l'autre.
- **Le pont** entre les deux tribunes : son milieu est tombé, il faut sauter.
- **La fosse**, dans la tribune du sud : le sol est tombé sur cinq mètres. On saute, on court sur le mur, ou on descend et on remonte.
- **Les galeries** : chaque tribune continue autour de la rotonde, et ses fenêtres donnent sur le terminal.
- **Le nid du veilleur** (recoin), au bout de la tribune du nord : une marche haute de deux mètres, puis une fenêtre juste au-dessus de la porte d'entrée. Un éclat.

**Avec l'Ancre.** Au fond de la rotonde, deux colonnes de pierres tombent sans fin du plafond. On les fige pour monter au **balcon du Seuil** : un Seuil endormi (pour plus tard, avec le Passage), la porte du gardien (close), et une réserve d'énergie.

**L'Ancre dans l'aventure.** Une fois prise, elle est gardée avec la partie (`ancre`, dans `scripts/region.gd`) : chaque zone pose alors le pouvoir à côté de Soren (`donner_ancre`), et son bouton apparaît à côté de celui du Frein. Elle ne fige que les pierres qui tombent (`scripts/bloc_chute.gd`) : il n'y en a pour l'instant qu'au sanctuaire.

**La lumière.** Sous la montagne, la roche ne reçoit pas de vraie lumière : elle est peinte d'avance. La liste `LAMPES` de `outils/sanctuaire.py` dit où sont les lampes oumées (place, force, portée, et s'il y a aussi une vraie lampe pour ce qui est construit). La roche s'éclaire autour, la mousse n'y pousse que là. Les deux puits de jour sont de vrais trous dans la montagne, dans l'axe de l'étoile.

**L'eau.** Il n'y en a que dans la douve. `scripts/canyon.gd` la connaît par sa liste `bassins`, et `bassins_fond` l'empêche de noyer la crypte, qui est juste en dessous.

**Les sons.** Presque plus de vent, et les mines des pirates sont plus fortes et plus fréquentes : ils creusent tout près (`vent`, `mines_plus`, `mines_attente`, à la fin de `outils/sanctuaire_scene.py`).

| Pour changer | Où |
|---|---|
| Tout ce qui est creusé : salles, couloirs, étages, puits de jour, lampes. Les outils sont en haut du fichier : `boite`, `tunnel` (un couloir droit, qui peut monter), `secteur` (un morceau d'anneau autour de la rotonde), `rayon` (un passage qui part de son centre) | `outils/sanctuaire.py` |
| Ce qui est construit : colonnes et chapiteaux, pont, estrade, terminal, pierres qui tombent, Seuil, cadres des passages, pilastres, dalles, objets cachés, salles et points de reprise | `outils/sanctuaire_scene.py` |
| Le départ vers une salle d'épreuve et le retour | `_terminal`, dans `scripts/canyon.gd` : il marche pour tout terminal dont `epreuve` est rempli |
| La porte qui bat | `scripts/porte_battante.gd` (`hauteur`, et la durée vient du Frein) |

La grille de cette salle est deux fois plus fine que celle des autres (`PAS = .5`) : les couloirs sont étroits. Largeurs qui marchent : 2,2 m pour un couloir, 2,6 m pour une cheminée à rebonds, 2 m de haut au moins sous plafond.

Pour refaire la salle (la deuxième commande sans `--headless`) :

```
python3 outils/sanctuaire.py
godot -s outils/vers_godot.gd -- /tmp/sanctuaire.json /tmp/sanctuaire.bin scenes/region/sanctuaire/
godot --headless -s outils/habits.gd -- sanctuaire
```

## L'Observatoire brisé

Le retour aux Dunes, quand Soren revient des Chutes avec l'Ancre et le Grappin. Il commence sur une explosion et finit dans le silence. Quatre accès directs sur l'écran de départ : la falaise minée, l'Observatoire, le planétarium, le Seuil.

**L'histoire.** Le Boutefeu est mort, ses dynamiteurs continuent : ils veulent faire tomber l'Observatoire pour fouiller les gravats. Soren grimpe la falaise pendant qu'elle saute.

**Le chemin**
1. **La falaise minée.** Cinq étages, une mèche à chacun. Quand elle arrive au bout, les corniches et les échafaudages de cet étage tombent. On monte avec tout ce qu'on a appris aux Chutes : saut, rebord, course sur les murs dorés, dalles à figer au Frein, anneaux du Grappin, pierres blanches à l'Ancre. Raté, on repart du même étage, et la mèche est chaque fois plus longue.
2. **Le parvis.** La plus grosse explosion s'arrête en plein vol, juste derrière Soren, et reste là pour toujours. Plus de pirates, plus de bruit.
3. **La salle des lentilles.** Trois lentilles sur des balcons cassés. Celle qui reçoit la lumière suit le regard de Soren tant qu'il est à côté : il suffit de regarder la suivante. La troisième éclaire le cristal, et le sol s'ouvre comme un œil.
4. **Le planétarium.** Le globe d'Oumara montre quatre régions, et un cinquième lieu, sans nom, tout au fond. Le terminal donne **le Passage** (le portail), après sa salle d'épreuve.
5. **Le Seuil.** Une crevasse trop large, de la pierre claire des deux côtés : on la franchit avec le Passage. Derrière, une grande porte ronde montre une ville. Elle mène à la Gare des Seuils, dans la Cité muette ; de là, une autre porte ramène au sanctuaire de la cité suspendue.
6. **La vis de verre.** Une glissade de cent cinquante mètres dans la roche ramène au camp.

**Les cinq recoins** : l'abri du guetteur (dans la falaise), la chambre de l'astronome (par le balcon du haut), le dos de la coupole (quatre pierres suspendues puis le Grappin), le contrepoids (un trou au pied du mur du planétarium) et la réserve aux lentilles (on la voit par une fenêtre, on y entre avec le Passage).

**Le style.** Dehors, la falaise est en verre noir, presque bleue, avec un filet froid sur les arêtes. En haut, la pierre claire et l'or des Oumé. Dans le planétarium, la nuit : bleu profond, or et étoiles suspendues.

**Où régler quoi**
- `scripts/observatoire.gd` : la durée des mèches (`DUREES`), ce qui tombe à chaque étage (`TOMBE`), les cris, l'arrêt de la dernière explosion.
- `scripts/explosion_figee.gd` : le souffle, les éclats, les flammes figées. `scripts/lentille.gd` et `scripts/cristal_puits.gd` : la lumière. `scripts/globe_oumara.gd` : le globe. `scripts/grand_seuil.gd` et `shaders/seuil.gdshader` : la porte ronde et la ville qu'on y voit.
- Le décor vient de `outils/observatoire.py` (la forme), `outils/observatoire_scene.py` (les salles, les objets, l'habillage) et `outils/observatoire_pieces.py` (les pièces uniques). `shaders/verre_noir.gdshader` : la falaise et la pierre. `shaders/coulee_verre.gdshader` : la glissade.
- Le portail ne marche dans l'aventure qu'une fois le Passage gagné. Avec l'Ancre au bras, le même bouton lance un bloc si le viseur est sur de la pierre claire, et l'Ancre partout ailleurs.

## Les Profondeurs

Sous la cascade de sable des grottes, avec l'Ancre. C'est une zone facultative, et elle a la bête la plus dure de la région. Trois accès directs sur l'écran de départ : la forêt de verre, la gorge, la Souffleuse.

**L'histoire.** Une bête y mange le sable et souffle du verre depuis toujours. Chaque arbre de la forêt est un de ses souffles. Les lentilles de l'Observatoire viennent d'elle.

**Le chemin**
1. **Le puits de sable.** Une bulle de verre pleine de braise, une vitre : la première leçon.
2. **La forêt de verre.** Des branches où l'on marche, sur trois hauteurs, tout autour de l'arbre-mère. Une ligne de bulles en fait le tour et finit devant un sceau de verre. Elle est coupée à trois endroits. Sous chaque trou, une bouche souffle des bulles qui montent : **l'Ancre en fige une dans chaque trou, puis un seul tir fait tout sauter.** Les trois cercles du sceau montrent combien de la ligne est partie.
3. **La gorge.** La bête respire au bout. Elle aspire, puis le feu remonte la galerie. On avance de creux en creux.
4. **Le four.** La Souffleuse.
5. **Le nid.** Ce qu'elle gardait. Une grosse bulle remonte Soren jusqu'à la forêt.

**La récompense : le canon trempé.** Une charge tient deux fois plus longtemps avant de surchauffer, et le canon refroidit plus vite après une surchauffe (`trempe`, dans `scripts/joueur.gd`).

**Les recoins** : la première feuille (tout en haut de l'arbre-mère, trois bulles à figer l'une après l'autre), le premier arbre (sous les racines) et l'atelier des verriers (une fenêtre à barreaux ; on y entre avec le Passage).

### La Souffleuse

| Attaque | Parade | Phase |
|---|---|---|
| Des bulles qui poursuivent Soren | les tirer de loin, ou en figer une | 1 |
| Elle aspire, puis balaie la salle avec du feu | se mettre derrière une colonne ; elle finit par fondre | 1 |
| La charge (bande rouge au sol) | s'écarter. Si elle finit dans une colonne, elle s'assomme. Deux charges de suite en phase 3 | 1 |
| Elle frappe le sol, des anneaux s'élargissent | sauter | 1 |
| Un chapelet de bulles en travers de la salle | s'éloigner : la première emporte les autres | 2 |
| La grande bulle, qui grossit | la crever tant qu'elle est petite, ou se cacher derrière une colonne | 3 |

Son dos renvoie les tirs, sauf ceux du Percuteur. Sa gorge prend tout quand elle gonfle. **Une bulle qui éclate contre elle lui coupe le souffle** : elle reste à terre quelques secondes. Vaincue, elle ne meurt pas.

Un joueur simulé habile la bat en deux minutes et demie à trois minutes et demie, un joueur moyen en trois à quatre minutes, en tombant une ou deux fois. Réglages en haut de `scripts/souffleuse.gd` : `vie_max` (205), `degats_...`, `repos`, `pas`. `SUITES` donne l'ordre des attaques à chaque phase. Son corps : `outils/blender/souffleuse_body.py`, puis `python3 outils/blender/atelier.py souffleuse`. Ses cris sont, pour l'instant, ceux d'autres bêtes en plus grave.

**Le style.** Verre vert bouteille à reflets francs, braise orange, roche prune et bleu nuit. L'orange veut dire : ça brûle ou ça explose.

**Où régler quoi**
- `outils/profondeurs_plan.py` : le plan commun (arbres, branches, ligne de bulles, trous, gorge, four). Tout le reste le lit.
- `outils/profondeurs.py` : la roche. `outils/profondeurs_pieces.py` : les arbres et les pièces de verre. `outils/profondeurs_scene.py` : les salles, les objets, l'habillage.
- `scripts/bulle_verre.gd` : les bulles ; `CHAINE` est la distance que l'explosion saute de l'une à l'autre. `scripts/bouche_verre.gd` : les bouches. `scripts/sceau_verre.gd` : `besoin`, le nombre de bulles de la ligne qu'il faut d'affilée. `scripts/souffle_gorge.gd` : le rythme du feu (`periode`, `vitesse`). `scripts/colonne_verre.gd` : les colonnes du four.
- `shaders/verre_souffle.gdshader` : la matière du verre. `shaders/bulle.gdshader` : la peau des bulles.

```
python3 outils/profondeurs_pieces.py
godot --headless -s outils/portes_range.gd -- profondeurs_pieces profondeurs_pieces
python3 outils/profondeurs.py
godot -s outils/vers_godot.gd -- /tmp/profondeurs.json /tmp/profondeurs.bin scenes/region/profondeurs/
godot --headless -s outils/habits.gd -- profondeurs
```

## La Cité muette (région 3)

Une ville entière, la nuit, et personne. Romain a voulu « la nuit, et une vraie ville immense ». **Il y fait toujours la même nuit : celle du Grand départ.** Le Cadran l'a arrêtée. La lune ne bouge pas, une étoile filante est restée en plein ciel, et les lanternes n'ont pas fini de brûler.

**Un seul plan pour toute la ville.** `outils/ville_plan.py` place les rues, les 3 000 maisons, le canal, le ravin et les neuf monuments. Chaque zone y prend ses maisons détaillées, et montre le reste de la ville à sa vraie place : ce qu'on voit au loin est l'endroit où l'on ira. Les monuments déjà dressés, et leurs futures zones : la gare, le marché, le Conservatoire (les grands tuyaux), le temple de la Mémoire (la lueur turquoise), les Archives, la place du Cadran, la Grande Porte, la porte des nuées et le palais des horlogers, tout en haut.

Douze accès directs sur l'écran de départ : la gare, les faubourgs, les toits, le marché, la salle du Ricochet, la terrasse ; puis la ville haute, le Conservatoire, la Mémoire, la Doyenne, les jardins des toits et la serre.

### La Gare des Seuils

On y arrive par le grand Seuil de l'Observatoire, ou par celui du sanctuaire de l'Ancre. Une rotonde de verre, douze portes rondes : deux marchent encore, et elles servent de passage rapide entre les Dunes et la cité suspendue. La lune tombe par la verrière. Devant la septième porte, une montagne de bagages : ils ont fait la queue, puis ils ont tout laissé.

**Les recoins** : le bureau du chef de gare (sur la galerie) et la lanterne de la coupole (trois anneaux d'or pour le Grappin, l'un au-dessus de l'autre).

### Les Faubourgs bas

Un quartier de 480 maisons entre la gare, le canal et le ravin. **Aucun ennemi.** On marche dans les rues, sur les toits et au fond du canal. Les toits montent par marches d'un mètre et demi : presque tout le quartier se grimpe. Vingt-quatre passages couverts enjambent les rues. Douze maisons s'ouvrent, avec les tables mises ; sept ont un escalier qui sort sur le toit, sous un petit kiosque allumé qu'on repère de loin.

**Le but.** Le pont du marché est fermé par une porte ronde et trois lampes éteintes. Il s'ouvre quand les trois horloges sonnent. On les fait dans l'ordre qu'on veut, d'un tir dans la cloche :

| Horloge | Comment on monte |
|---|---|
| Celle du pain (au centre) | des marches en saillie, tout autour de la tour |
| Celle des lavoirs (à l'ouest) | la porte est murée. On descend dans le canal, un tunnel mène à une citerne, et on monte dans la tour creuse d'un mur à l'autre |
| Celle des tisserands (à l'est) | trois toiles roses, l'une après l'autre, en gardant Saut appuyé |

**Les recoins** : la chambre du passeur d'eau (sous le quai de l'est), le balcon sous le pont cassé, la cour sans porte (par les toits), le mât des veilleurs (deux dalles de pierre claire, avec le Passage ; il faut du recul pour voir celle du haut).

**L'Allumeur** fait sa ronde de 800 mètres, de lanterne en lanterne. Il s'arrête quand Soren approche, le regarde, et repart. Des papillons de nuit tournent autour des lanternes les plus proches.

**Deux ponts de plus** : le pont de l'est, qui s'ouvre avec le Ricochet, et le grand pont, dont les pierres se sont arrêtées en tombant (pour plus tard, avec la Mémoire).

### Le Marché couvert

Trois nefs de verre, des étals encore garnis, et dix pirates qui pillent. On peut se battre, ou passer : entre les étals, par les galeries du haut, ou par **les caves**, qui passent sous toute la halle.

Au nord de la nef de l'ouest, une salle de jeu. Sur son socle : **le Ricochet**. Trois timbres de bronze ouvrent la porte du nord ; on ne les fait sonner que par rebond, et le dernier en veut deux. Derrière, deux volées de marches et une terrasse, face à l'horloge du Cadran.

**Les recoins** : la réserve aux lampes (dans les caves, derrière un timbre) et le perchoir (de la passerelle, on se hisse sur l'arcade, puis on la suit jusqu'au bout).

### Le Ricochet

Une forme de tir, sur le même bouton que les autres. C'était un jeu des Oumé.

- **Simple** : quatre rebonds. **Chargé** : sept.
- Il ne perd rien en route : chaque rebond le rend plus fort. Il part donc fort dans le dos d'un pirate caché.
- Après un rebond, il se penche vers une cible presque alignée (15 degrés).
- Un pointillé vert montre sa route jusqu'au deuxième rebond (`scripts/visee_ricochet.gd`).
- Il ne rebondit pas sur ce qu'il peut blesser.

Réglages : `_bondir` dans `scripts/projectile.gd`, `chauffe_ricochet` dans `scripts/joueur.gd`. Un timbre : `scripts/timbre.gd` (`rebonds` : combien il en exige ; `duree` : il s'éteint après). Une porte à timbres : `scripts/porte_timbres.gd`.

### Un geste de plus : le garde-corps

En sautant contre un toit, Soren passe maintenant par-dessus son garde-corps. Avant, un petit muret suffisait à le bloquer. Ça ne marche qu'après un vrai saut : il ne bascule pas en courant contre une rambarde.

### Les Hauts quartiers et les Jardins des toits

On y entre par le pont de l'est, dans les Faubourgs. Sa porte a maintenant un timbre de bronze, caché dans une niche : il lui faut deux rebonds, donc le Ricochet. Un fil d'or au sol mène du pont au Conservatoire, de là à la place des Syllabes, puis au temple. La rue qui part vers le Cadran reste fermée.

**La porte du temple parle.** Tant que Soren n'a pas appris la langue, il n'entend que des syllabes. Après, elle râle, et elle ouvre.

**Les jardins.** Au-dessus de la rue, 53 toits plantés, à quinze mètres de haut. On y monte par l'escalier de la place des Syllabes, qui n'existe plus : il faut la Mémoire. Ensuite on saute d'un toit à l'autre, avec quelques ponts de bois et une arche, jusqu'à la grande serre.

**La double impulsion** est dans la serre : un second appui sur Saut, en l'air, et Soren repart vers le haut. Elle revient dès qu'il touche le sol ou un mur. Code : `_impulser` dans `scripts/joueur.gd`.

### Le Conservatoire des voix

Un foyer avec les manteaux encore aux crochets, un couloir rond, quatre cabines, et une grande salle avec ses tuyaux.

1. **Les cabines.** Dans chacune, un répétiteur, un métronome à deux bras, dit un mot et le mime. On se met sur le cercle et on fait le geste deux fois : saute, baisse-toi, ne bouge plus, frappe (un tir).
2. **L'examen.** Le Maître dit trois phrases, de plus en plus vite. On obéit, mais seulement s'il a dit « soua » d'abord : sans politesse, un Oumé n'obéit pas. Après deux erreurs, la traduction s'affiche à côté du mot.
3. **La langue.** Réussi, Soren comprend l'oumé, pour toujours : la porte du temple, les souvenirs, et la chambre des voix, où six boîtes ont gardé quelqu'un.

La soufflerie repart aussi : trois grilles, dans la grande salle, portent Soren jusqu'au balcon.

**Les recoins** : la loge du souffleur (sous la tribune, baissé) et la chambre d'écho (par le balcon).

Réglages : les mots et les phrases en haut de `scripts/maitre.gd` (le geste, la politesse, les secondes pour répondre), `scripts/repetiteur.gd`, `scripts/gestes.gd`, `scripts/boite_voix.gd`, `scripts/colonne_air.gd`. Les syllabes sont un son calculé (`outils/sons_ville.py`), pas une voix enregistrée.

### Le temple de la Mémoire

Turquoise et froid aujourd'hui, doré dans le souvenir. Des murs de bocaux, et dans chacun le souvenir de quelqu'un.

**La Mémoire** : quatorze secondes environ, elle rejoue le passé d'un lieu. Elle ne marche que là où un anneau pâle est dessiné au sol : le bouton du second pouvoir devient alors le sien, et l'Ancre le reprend dès qu'on sort. Elle dépense une charge du canon.

| Salle | Ce qu'elle apprend |
|---|---|
| La salle du dernier bocal | le passé efface les gravats d'aujourd'hui |
| Le pont des heures | le passé rend ce qui a disparu. Tombé, on remonte par des blocs, à l'ouest |
| La salle des absents | les fantômes savent des choses : l'un d'eux connaît les dalles qui tiennent |
| La salle aux deux heures | les gravats d'aujourd'hui servent d'échelle, et le passé aussi peut fermer une grille |

Dès que Soren tient la Mémoire, la porte du temple se ferme : la Doyenne veut le voir. Le chemin est le puits de la rotonde, dont la grille était ouverte les jours de fête.

**La Doyenne**, le visage de la plus vieille des Oumé, cassé en sept.

- **En morceaux**, elle ne sent presque rien. Ses morceaux visent (un rond rouge), tombent, restent plantés un instant.
- **Entière**, avec la Mémoire : les six colonnes sont debout aussi. Elle charge son regard (un fil rouge), puis balaie : on se cache derrière une colonne. Ensuite elle ferme les yeux et son front s'ouvre : c'est là. Puis des ondes, à sauter.
- Elle n'est pas détruite. Elle se souvient d'elle, et elle reprend sa place au mur.

Réglages : `vie_max`, `_cadence`, et les durées de `_regarder` dans `scripts/doyenne.gd`.

**Les recoins** : la réserve des enfants (derrière un mur de plâtre, dans le couloir de l'ouest) et le casier des refusés (au fond de la fosse du pont).

**Pour fabriquer un endroit qui se souvient**, dans n'importe quelle zone : un nœud `scripts/lieu_memoire.gd` (`rayon`, `duree`, `phrase`), des morceaux du passé ou du présent avec `scripts/souvenir_ville.gd` (`du_passe`, `lisse`, `fini`), et des fantômes avec `scripts/petit_oume.gd` (`chemin`, `paroles`).

### La place du Cadran

On y arrive par **le grand pont des Faubourgs**, tombé depuis mille ans : la Mémoire le rejoue, quinze secondes, avec les passants dessus. Derrière, la grande avenue, et une barricade de la Main Noire : cinq mètres, il faut la double impulsion. Puis la place : un cadran couché, grand comme un jardin, douze bornes et deux aiguilles arrêtées à onze heures quatre.

Trois verrous se tirent depuis la place et ouvrent les portes restées fermées ailleurs : celle des Hauts quartiers et celle de la terrasse du marché. La troisième, vers la Grande Porte, n'obéit qu'au Voile.

Entre la place et les Archives, **l'esplanade des lecteurs** : un kiosque, un grand livre ouvert, des mâts et des guirlandes. Pour repartir vers les Faubourgs, le pont se rejoue aussi de ce côté-ci.

### Les Archives

À l'ouest de la place. C'est là que la troisième clé était rangée, et la Main Noire est déjà passée.

| Salle | Ce qu'on y fait |
|---|---|
| La salle de lecture | un labyrinthe de rayons de 4,4 m. On le traverse, ou on monte dessus (double impulsion) et on rejoint la galerie par une brèche, là où pend un tapis rouge |
| Le puits du catalogue | vingt-deux mètres de tiroirs. En bas, la suite ; en haut, de tiroir ouvert en tiroir ouvert, un recoin |
| Les rayonnages qui roulent | six rangs. Un rang s'ouvre aujourd'hui, le suivant s'ouvrait hier : on ouvre la Mémoire, on passe, on la referme. Un rayon qui revient pousse Soren au lieu de l'avaler |
| La chambre de la clé | la Mémoire y rejoue le vol (`scripts/vol.gd`) : un grand voile oumé, avec des bottes de pirate |

Recoins : le tiroir du haut, et la chambre de l'archiviste (au milieu des rayonnages). L'escalier de la chambre remonte à la salle de lecture, par une porte qui s'ouvre de ce côté-là.

### Le Voilé

Le lieutenant, sur la place du Cadran, une fois le vol revu. Il est sous un voile de cérémonie qui le rend invisible, et il répète qu'il n'y a personne. `scripts/voile.gd`, `shaders/voile_oume.gdshader`.

1. **Sur les bornes**, invisible. Un fil rouge le trahit, puis il tire. Assez touché, il tombe. Si Soren grimpe le rejoindre, il tombe aussi.
2. **Six voiles** tournent autour de la place, et un seul a des pieds. Un anneau d'or est là : avec la Mémoire, les draps vides disparaissent, et les aiguilles d'autrefois tournent. Elles font mal à tout le monde, lui compris.
3. **Il remet le Cadran en marche.** Il faut sauter par-dessus les aiguilles, et s'écarter de la bande rouge où il va foncer. Après trois charges, il retourne sur une borne.

Il laisse **la troisième clé** et **le Voile**, qui servira plus tard, chez la Main Noire. Réglages : `vie_max`, `VITESSE` (les aiguilles), les durées de `_affut` et de `_charger`.

### La Grande Porte

L'avenue monte de quarante mètres. Une barricade trop haute se passe par le toit de la maison d'à côté, puis c'est la rue aux marches, et la porte : un anneau grand comme une colline, qui ne s'est jamais ouvert. Tout le monde passait par la petite porte, en bas.

**Le Grand départ** (`scripts/grand_depart.gd`) : l'anneau d'or devant la porte rejoue le dernier soir. Trente-quatre Oumé font la queue et discutent pour savoir qui passe en premier. C'est la première révélation : ils dorment sous la ville, et c'est le Cœur qui les garde en vie. La réponse de Maar est écrite, pas encore jouée (les voix sont en attente).

Ensuite les trois clés ouvrent la petite porte. L'escalier descend jusqu'à une porte rouge : les Forges.

Recoin : le toit du veilleur, celui qui n'a rien éteint.

### Le style, et où régler quoi

Pierre sombre, bleue ; or chaud des lanternes ; lune froide. L'or reste la couleur du chemin et de l'énergie, le rouge celle d'une porte fermée, le rose celle du rebond.

- **La lumière est calculée d'avance**, puisque rien ne bouge. `outils/ville_zone.py` (`Cartes`) en fait deux images vues d'en haut : ce que donnent les lanternes, et jusqu'où la lune est cachée. `shaders/ville.gdshader` les pose par paliers. Aucune vraie lampe dehors, sauf celle de l'Allumeur : le téléphone n'a presque rien à calculer.
- `shaders/ciel_nuit.gdshader` : le ciel, la lune, l'étoile filante. `shaders/eau_nuit.gdshader` : l'eau des canaux.
- `outils/ville_bati.py` : les maisons, à trois distances. `ville_dedans.py` : celles où l'on entre, et leurs meubles. `ville_meubles.py` : ce qui traîne dans les rues et sur les toits. `ville_monuments.py` : les monuments au loin. `ville_scene.py` : l'écriture des scènes.
- `scripts/ville.gd` : la base des zones de la Cité. `horloge_ville.gd`, `porte_pont.gd`, `allumeur.gd`, `papillons.gd`. `scripts/solide.gd` : les murs, d'un seul bloc.
- `outils/sons_ville.py` : la cloche, le tic, la lanterne, les syllabes des Oumé, les grands tuyaux et la Mémoire, calculés.
- `outils/ville_rue.py` : tout ce qu'il faut pour un quartier d'extérieur (maisons, murs de fermeture, lanternes, routes). `outils/ville_salle.py` : tout ce qu'il faut pour un intérieur. `outils/ville_ricochet.py` : les miroirs de bronze et les cachettes de timbres.
- La couleur du passé : la fin de `fragment` dans `shaders/ville.gdshader`, et `soir` dans `shaders/ciel_nuit.gdshader`. La couleur des lanternes d'une zone : `feu_lampe`.
- **Le poids de l'image** : environ 300 000 triangles au plus dans la ville haute. Vues de loin, les maisons des Faubourgs sont refaites en version simple (`autour`, dans `outils/ville_rue.py`), et les ornements des murs de quartier ne se dessinent que de près.
- Un quartier haut perché a besoin d'une autre échelle dans les deux images de lumière : `C.ech` (bas et étendue, lanternes puis ombres) dans le fichier de la zone. Sans elle, les lanternes n'éclairent plus au-dessus de quarante mètres.

```
G=<godot> bash outils/ville.sh faubourgs      (toujours en premier : les autres lui empruntent la ville)
G=<godot> bash outils/ville.sh gare
G=<godot> bash outils/ville.sh marche
G=<godot> bash outils/ville.sh jardins
G=<godot> bash outils/ville.sh conservatoire
G=<godot> bash outils/ville.sh memoire
G=<godot> bash outils/ville.sh cadran
G=<godot> bash outils/ville.sh archives
G=<godot> bash outils/ville.sh grande_porte
```

## Les Forges du soir (région 4)

**L'idée, celle de Romain :** une fournaise infernale, où l'on a creusé trop profondément et réveillé ce qu'il ne fallait pas. L'ambiance et la bête sont validées (1er janvier). Romain a aussi tranché : **la Couveuse est un monstre qu'on ne peut pas vaincre.** Six zones sur neuf sont construites. On y entre par l'escalier de la Grande Porte, ou depuis l'écran de départ, onglet **Les Forges** (Soren a alors tous ses outils).

### La Descente

On sort en haut de quelques marches, au-dessus d'un lac de braise. Une roue oumée remonte encore le feu toute seule, des fours brûlent dans les parois. Au milieu, sur une île, le forage de la Main Noire : sa tour, un jour froid qui tombe du puits, et le sceau d'or qu'elle a percé, « Plus bas, on ne creuse pas ».

**Trois cloches ouvrent la porte ronde de l'ouest.** Un tir suffit pour en sonner une.

- Sur l'île, pendue au bras de la grue.
- En bas : on se laisse tomber par le trou de la passerelle, on suit le trottoir de la conduite jusqu'à la chambre du chauffeur, entre deux fours. On remonte par l'échafaudage des pirates.
- En haut : un escalier d'orgues à l'est, puis un creuset qui glisse sur son rail jusqu'au nid de la tour.

**La Couveuse** couve dans le lac, sous la coulée. De loin, c'est un rocher qui respire : elle a sur le dos les mêmes orgues de basalte que toute la caverne. Chaque cloche la tire un peu plus de son sommeil. À la troisième elle appelle, se dresse, et plonge. On ne la revoit plus ici : elle est partie chez elle, dans le Fleuve de braise.

**Recoins :** la chambre du chauffeur, le bivouac sous le balcon, et la corniche de l'ouest, derrière la coulée (un rideau de braise la barre : l'Ancre le fige, on passe dessous). Plus tard, avec le Blindage : un îlot au milieu du lac.

À droite de la porte ronde, une grille ne s'ouvre que de l'autre côté : c'est le retour du Fleuve.

### Les Halles des marteaux

- **La nef.** Cinq marteaux battent sur la chaussée. Les deux premiers prennent leur temps. Le troisième est trop rapide : il faut le Frein. Ralenti, le deuxième porte Soren sur sa tête jusqu'à la galerie du nord.
- **Le laminoir.** Trois tapis au-dessus de la braise, des lingots encore rouges à sauter, des petits marteaux, deux refuges où l'on reprend après une chute. Au bout, un levier : la herse de la nef se lève, et deux marteaux se taisent pour de bon.
- **Le bassin de trempe.** Le seul endroit froid des Forges. Un manège de six plaques sort du four et plonge dans l'eau. Une plaque orange brûle, une plaque noire porte : la bonne monte jusqu'au balcon de l'ouest. Tomber à l'eau ne coûte rien, des marches permettent de ressortir.
- **Recoins :** chez le contremaître (galerie du sud, par le pont du quatrième marteau) et le nid de l'allumeur, au-dessus de l'entrée.
- **La porte de l'ouest** n'a qu'une lampe. Sa cloche pend au-dessus du bassin de trempe : un tir, et elle s'ouvre sur le Fleuve de braise.

### Le Fleuve de braise

Un lac, trois gongs avec chacun leur banc, puis un long canyon. C'est chez la Couveuse.

**Elle ne se bat pas.** Les tirs glissent sur elle, le Frein la tient moins d'une seconde. Elle n'y voit presque rien, mais elle entend. Dans la visière, l'œil des pirates devient une oreille : pleine, elle arrive.

- **Ce qu'elle entend :** courir, retomber d'un saut, tirer, et marcher sur la croûte. Avancer doucement ou accroupi ne fait aucun bruit.
- **Quand elle sort :** ne plus bouger. Elle écoute quelques secondes, puis replonge. Un pas de trop et elle mord : on reprend au dernier endroit sûr, avec 30 d'énergie en moins. Les dalles autour de la morsure coulent, et remontent plus tard.
- **Les gongs :** un tir, et elle va toujours voir, une douzaine de secondes. C'est le moment de passer ailleurs.

**Le chemin.**

1. Du balcon, on descend le long du mur jusqu'à la rive. Des rochers tièdes mènent à la première île : on marche sur son dos sans le savoir. Trop de bruit la réveille.
2. Une fois sur l'île, elle ouvre l'œil, cherche, et s'en va.
3. Trois îles, neuf dalles, jusqu'à la rive sud.
4. **L'atelier** donne **le Blindage** : des bottes de pierre et d'or. La croûte de la braise porte Soren pendant quatre secondes et demie. Deux semelles rougissent sous le viseur ; pleines, elles brûlent et le rejettent. Sur la pierre, elles refroidissent en deux secondes.
5. **Le canyon** : elle sort derrière lui, il n'y a qu'à courir. Les orgues basses servent à refroidir les bottes, et coulent derrière lui.
6. **La porte étroite** : elle n'y passe pas. Elle cogne, elle regarde par la fente, et elle renonce. Derrière, le retour vers la Descente, et la porte de la base de la Main Noire : sa cloche pend au plafond, emmaillotée de chiffons.

**Ce que le lieu raconte (validé par Romain le 1er janvier) :** les marteaux étaient sa berceuse. Les Oumé venaient s'asseoir ici et chanter pour elle. Soren en a fait taire deux.

**Recoins :** la loge du guetteur (au-dessus du balcon), une alcôve dans le canyon, et l'île du bout du lac, qu'on n'atteint qu'avec le Blindage.

Réglages, dans `scripts/traqueuse.gd` : `LENT` et `VITE` (sa nage), `ALLONGE` (la portée de la morsure), et la fonction `_ecouter` (combien pèse chaque bruit). `TIENT` et `FROIDIT`, dans `scripts/forges.gd`, règlent les bottes.

### La base de la Main Noire

**L'idée, validée par Romain :** les pirates font du bruit eux aussi, alors on attire la Couveuse sur eux. Ils le savent. Toute la base marche sur la pointe des pieds : bottes emballées de chiffon, cornes bâillonnées, pancartes « cloche barrée ».

- **Le lieu.** Une darse de braise, et des pontons reliés par des planches qui flottent. Au sud, le quai et le poste de garde. À l'ouest, la fonderie. À l'est, les baraques, sur deux étages. Au milieu, l'arme, avec sa cage vide. Au nord, une porte ronde oumée, et la cheminée qui monte au Relais.
- **Les cornes de brume.** Il y en a cinq. Un tir fait sauter le chiffon, la corne hurle, et la Couveuse vient la faire taire. Ceux qui sont à moins de six mètres de la morsure y restent. La corne aussi.
- **Ce que font les pirates.** Quand elle sort, les durs ne bougent plus, et elle passe à côté. Les autres courent, et elle les entend. Leurs tirs l'attirent aussi. Un pirate qui tombe dans la braise n'en ressort pas.
- **Les planches** coulent là où elle passe, et remontent neuf secondes plus tard.
- **Le chemin.** Deux leviers, un aux baraques (à l'étage), un à la fonderie, ouvrent la porte du Relais. Ils claquent fort : elle vient voir. Dans la cheminée, une corniche monte en tournant, avec trois trous à sauter.
- **Le Relais.** Soren entend l'ordre du chef : « Si Delk échoue, remplacez-la. » Maar l'entend aussi. Puis les cinq cornes se mettent à hurler, et la Couveuse les fait taire une par une. Il faut ressortir.
- **Après,** la base est vide, et le lac du Fleuve aussi : elle est restée ici.
- **La Fusion,** à la fonderie : un crachat de métal blanc qui retombe en cloche. Elle colle et brûle, perce un bouclier en deux coups, et fait fondre les portes soudées (fissures blanches). Elle ne fait presque pas de bruit. Chargée, elle laisse une grande flaque.
- **Recoins :** la cabine de la grue (on grimpe par les marches autour du mât), la baraque soudée en dessous (avec la Fusion), et le guet, sur le toit des baraques.
- **La porte du nord-ouest** mène au Grand forage. Elle reste baissée tant que les cinq cornes n'ont pas hurlé (`fb_alerte`) : ce sont les derniers pirates qui l'ont ouverte, en fuyant par là.

Réglages : `HURLE` et `REPOS` dans `corne_brume.gd`, `fuir_la_bete` dans `pirate.gd` (qui court, qui se fige), `_entendre_courir` dans `traqueuse.gd`.

### Le Grand forage
Le puits que la Main Noire a creusé depuis le camp des Dunes : 120 m de haut, il traverse toutes les couches de la planète. On le remonte, de la fournaise jusqu'au jour. Accès direct : « Le forage ». Zone `forage`, même repère et même niveau de braise que la base. L'axe est en x = -252, z = -229.

| Couche | Ce qu'on y fait |
|---|---|
| **Le carreau** (rouge) | Dès les premières marches, la Couveuse arrive par en dessous : elle pousse la braise devant elle, la gueule ouverte. Plus Soren a d'avance, plus elle se dépêche ; tout près de lui, elle ralentit. Rattrapé, il reprend à la dernière marche sûre et elle lui laisse quelques mètres. Au premier palier, elle mord le trépan, le recrache et redescend. Une seule fois (`fo_montee`) |
| **La Vis** (basalte violet) | La mèche de la foreuse, arrêtée depuis trois jours, tourne toujours. On marche dessus, on saute ses trois trous, et on descend quand elle passe devant le palier. Le Frein la ralentit |
| **La maison coupée** (terre brune) | La foreuse a traversé une maison oumée : la cuisine, la table mise pour cinq, la chambre des enfants, l'atelier. Deux pirates s'y cachent ; ils se rendent. Entre la chambre et l'atelier, deux pierres qui tombent, à figer avec l'Ancre |
| **La nappe** (bleu) | L'eau d'avant le désert. Un torrent à figer avec l'Ancre (ou à sauter avec de l'élan), puis les seaux d'une vieille noria |
| **Le verre noir** (bleu nuit, puis le jour) | Un géant pris dans le verre : on monte sur ses côtes. Tout en haut, le levier du treuil ouvre la trappe du camp, une fois pour toutes (`fo_trappe`). La cage sert ensuite dans les deux sens |

**Trois passages cachés** tournent autour du puits, dans l'épaisseur de la roche :
- **La galerie des mineurs** part du carreau, à mi-hauteur, et ressort dans la cabine du foreur : elle évite la moitié de la Vis. Un éboulement, à passer baissé.
- **L'escalier de la maison** part derrière la tenture de la cuisine, et relie les trois pièces par l'arrière, avec des fenêtres sur le vide.
- **Le cou du géant** : on entre entre ses dents, on marche dans ses vertèbres, on ressort entre ses côtes.

Sept recoins, trois éclats, deux mots, trois carnets, une réserve d'énergie et une réserve de secours. Pas de combat.

- **Les chutes** : on peut descendre à pied ou en sautant. Au-delà de 24 m, on reprend au dernier endroit sûr (`chute`, dans `scripts/puits_forage.gd`).
- **La vitesse de la bête** : la ligne `var v := clampf(...)` de `_monter`, dans le même script : ce qu'elle gagne par mètre d'avance, sa vitesse la plus lente, la plus rapide.
- **La Vis** : `allure`, dans `scripts/vis_forage.gd`. Ses trous et ses rochers : `TROUS_V` et la boucle qui suit, dans `outils/forage_bati.py`.
- **Côté camp** : `scripts/trappe_camp.gd`, deux battants sous un portique marqué II, près de la foreuse. `python3 outils/trappe.py` la pose dans la scène des Dunes ; à relancer si on refait le camp.
- **La lumière d'une braise qui monte** : le réglage `maree` des matières de la roche et du bâti.
- **Un passage fermé** : `besoin`, sur n'importe quel `Passage`, dit quel fait l'ouvre.
- **Un pirate déjà rendu** : `activite = "rendu"`, avec `fixe` pour qu'il ne s'enfuie pas.

**Pour le téléphone.** Le pire des points de vue mesurés fait 215 000 triangles : moins que la base.

### Les Plafonds
Le quartier où les forgerons vivaient : tout entier au plafond, à l'envers, pour que la braise leur fasse un ciel. Aucun pirate, aucune bête à combattre. On y trouve les **Semelles magnétiques**. Accès direct : « Les plafonds ». Zone `plafonds`, même repère et même niveau de braise que le Grand forage. On y entre par une porte oumée posée à l'envers, au bord de la nappe du forage.

**Les Semelles magnétiques** (`scripts/semelles.gd`, une fois pour toutes) :
- **Se coller** : sauter sous une plaque de fer. La tête de Soren se retourne, le joystick et le regard suivent ce qu'on voit.
- **Marcher, courir, sauter** : comme au sol. La plaque le rattrape, et il passe d'une plaque à l'autre.
- **Lâcher** : se baisser. Sur de la pierre, il dérape un instant et tombe. Une table ou un tapis posés sur le fer ne gênent pas.

| Lieu | Ce qu'on y fait |
|---|---|
| **L'arrivée** | Un vrai sol, deux pierres au-dessus de la braise, les Semelles sur leur socle, et la première plaque juste au-dessus |
| **La place** | Le haut fourneau au milieu, sa rampe qui tourne jusqu'en haut, quatre maisons où l'on entre, des étals, du linge, des lampes. Deux herses ferment la sortie |
| **Les aimants qui battent** | Cinq plaques qui s'allument et s'éteignent ; leur or vacille juste avant. Le Frein les ralentit. Au bout, le premier contrepoids |
| **La galerie de l'est** | Derrière les maisons, elle relie les deux contrepoids |
| **Le pont roulant** | Trois sauts, le deuxième contrepoids, et un chariot qui ramène à la place. Trois bras de pierre barrent ses rails : changer de côté, ou sauter |
| **Le puits retourné** | Un pas au sol, un pas au plafond, cinq fois, jusqu'à la porte ronde du temple de l'Écho. Elle a deux serrures, et reste fermée pour l'instant |

Six recoins : la chambre au plafond, la maison du fondeur, le haut du fourneau, l'îlot tout en bas (il faut lâcher), l'atelier du bout, la cabine du pontier. Deux éclats, un mot, deux carnets, une réserve d'énergie et une réserve de secours.

- **Le raccourci** : au deuxième palier du puits, une trappe descend au Relais de la base. Au plafond du Relais, une bouche de fer y remonte, la tête en bas.
- **Rendre une surface magnétique** : la mettre dans le groupe `aimant`. Dans les outils, une forme rangée dans `aimant` prend le script `plafond_aimant.gd`.
- **La portée** : `PORTEE` (à quelle distance une plaque l'attire), `GARDE` (combien de temps il tient en l'air sans rien au-dessus), `DERAPE` (avant de tomber), `REBORD` (ce qu'il enjambe en marchant), `DEMI_TOUR`.
- **Les aimants qui battent** : `allume`, `eteint`, `decalage` (`scripts/electro_aimant.gd`). **Le chariot** : `vers`, `allure`, `attente` (`scripts/chariot_aimant.gd`).
- **Un passage à prendre la tête en bas** : `envers`, sur un `Passage`. Un point de reprise au plafond : la donnée `envers` sur son repère.
- **Construire à l'envers** : dans `outils/plafonds_bati.py`, le quartier se dessine à l'endroit, avec `E_(x, hauteur, z)`, puis `retourner()` le pend au plafond.

**Pour le téléphone.** Le pire des points de vue mesurés fait 205 000 triangles : moins que la base.

### Les braisins

Les petits de la Couveuse. Endormi, un braisin est un bout de basalte qui dépasse du sol. Il se lève quand on approche, se roule en boule et fonce tout droit. En boule, sa carapace renvoie les tirs. Contre un mur il se retourne, le ventre à l'air : deux tirs suffisent. Le Frein le ralentit. Tombé dans la braise, il y reste, il est chez lui. Réglages sur le nœud : `vie`, `degats`, `portee`.

### Comment c'est fait

- `outils/forges.py` fabrique la Descente, `outils/marteaux.py` les Halles, `outils/fleuve.py` et `fleuve_scene.py` le Fleuve, `outils/repaire.py`, `repaire_bati.py` et `repaire_scene.py` la base, `outils/forage.py`, `forage_bati.py` et `forage_scene.py` le Grand forage, `outils/plafonds.py`, `plafonds_bati.py` et `plafonds_scene.py` les Plafonds. Ils partagent `forges_base.py` (sculpter la roche), `forges_formes.py` (orgues, pierre oumée, récup des pirates) et `forges_cuire.py` (la lumière, les maillages, la scène). Ensuite : `godot --headless -s outils/vers_godot.gd -- /tmp/<zone>.json /tmp/<zone>.bin scenes/region/<zone>/`.
- `outils/forges_bete.py` : la Couveuse. Sa tête, sa mâchoire et ses pattes bougent dans le shader (`tete`, `gueule`, `pattes`) ; `couveuse.gd` l'anime dans la Descente, `traqueuse.gd` dans le Fleuve. `outils/braisin.py` : le braisin, en quatre pièces montées par `scripts/braisin.gd`.
- La lumière de la braise est calculée point par point, avec un rebond, et rangée dans les maillages : aucune lampe à calculer sur le téléphone. Ce qui bouge devine la sienne (`mobile`, dans `shaders/forge_bati.gdshader`).
- `shaders/braise.gdshader` : le lac, les coulées, les fours. `couveuse.gdshader` : la peau des bêtes. `eau_trempe.gdshader`, `vapeur.gdshader` : le bassin. Le sol en pans de basalte est le réglage `hexa` de la roche dessinée.
- Les machines : `marteau_oume.gd`, `tapis_forge.gd`, `carrousel_trempe.gd`, `creuset_mobile.gd`, `coulee_vive.gd`, `herse_forge.gd`, `levier_forge.gd`, `cloche_forge.gd`, `porte_forge.gd`, `dalle_braise.gd`, `gong_lac.gd`, `corne_brume.gd`, `relais.gd`, `electro_aimant.gd`, `chariot_aimant.gd`. La petite Couveuse qui nage dans le ciel des Plafonds : `nageuse.gd`. L'arme : `flaque_fusion.gd`.
- `outils/sons_forges.py` : tous les sons de la région.

**Reste à construire :** le temple de l'Écho, la salle du Double, et le Seuil du refuge.

## Les salles d'épreuve oumées

Un essai, à part de l'aventure : on y teste chaque technologie oumée avant de décider où Soren la trouve. On y va par les six terminaux au départ de la zone d'essai, ou par le bouton **Épreuves** de l'écran de départ. Chaque salle est géométrique, à la façon de Tron, dessinée par les Oumé : trois ou quatre épreuves, puis une grande salle libre où un solide d'or attend en hauteur. Tomber ramène au début de l'épreuve. Dans la salle libre, un terminal ramène à la zone d'essai et un autre recommence ; chez le Frein et l'Écho, un troisième appelle deux Rôdeurs.

| Pouvoir | Ce qu'il fait | Limites | Les épreuves |
|---|---|---|---|
| **Frein** | ralentit tout autour de l'impact | il faut un canon chargé ; trois secondes entre deux tirs | presses, navettes trop rapides, rotor, monte-charge |
| **Portail** | relie deux murs | une charge et un bloc à chaque tir, quatre passages par paire | voir plus bas |
| **Ancre** | fige en l'air une pierre qui tombe ou qu'on a lancée : elle devient une plateforme | une charge par pierre ; trois à la fois, dix-huit secondes chacune ; un second tir la relâche | vide, paroi, pierres lancées en cloche, pluie de pierres |
| **Mémoire** | rejoue le passé du lieu : ce qui a disparu est là, les Oumé marchent, et les gravats d'aujourd'hui s'effacent | une charge ; quatorze secondes, puis une courte recharge ; un second appui revient au présent | pont disparu, mur contre porte, ordre des quatre signes, dalles sûres, vieil escalier |
| **Écho** | un double refait les huit dernières secondes de Soren, tirs compris ; on peut monter sur ses épaules | une charge ; un seul à la fois | plaque, deux plaques, deux signes, courte échelle, monte-charge |
| **Temps** (le moteur du temps) | cale Soren sur le temps des Oumé : tout ce qui est figé se met à vivre, un second appui le fige de nouveau | une charge pour le mettre en marche, rien pour figer | pont en morceaux, monte-charge, herses, place des Oumé |

L'ordre des signes et le chemin des dalles changent à chaque visite.

**Les Oumé** (`scripts/petit_oume.gd`) ont une première allure, à valider : petits, museau fin, oreilles couchées, paupières tombantes, robe à col raide, et un grand disque d'or derrière la tête. En souvenir de lumière avec la Mémoire, en chair avec le moteur du temps, où ils parlent quand on s'approche.

**Où régler quoi.**
- `outils/epreuve.py` : les six salles, une fonction par pouvoir ; `outils/tron.py` : leur dessin commun. Pour en refaire une : `python3 outils/epreuve.py ancre`, puis `godot --headless -s outils/habits.gd -- epreuve_ancre`. La refaire remplace la scène.
- `scripts/epreuve.gd` : le déroulé commun (étapes, reprises, terminaux).
- `scripts/outil.gd` : la base d'un pouvoir. `ancre.gd`, `memoire.gd`, `echo.gd` et `moteur_temps.gd` en héritent ; leurs durées et leurs limites sont en haut de chaque fichier. Pour donner un pouvoir à Soren dans une zone, poser son nœud à côté de Joueur et HUD.
- Les pièces réutilisables : `bloc_chute.gd` (pierre qui tombe), `mobile_oume.gd` (pierre qui va et vient : au rythme du temps, du Frein ou d'une plaque), `souvenir.gd` (décor d'une seule époque), `plaque_oume.gd`, `glyphe.gd`, `serrure.gd`, `code_glyphes.gd`, `champ_dalles.gd`, `trophee.gd`. `lisere.gd` dessine leurs filets : turquoise quand ça bouge, or quand c'est tenu, bleu gris hors du temps, rouge quand c'est dangereux.

### Le portail

**La règle des portails.** Le canon tire un **bloc de passage**. Il s'accroche au mur, ses huit pierres s'écartent en couronne, et un iris de pierre se referme dessus. Dès qu'un second bloc est posé, les deux iris s'ouvrent ensemble. Les couleurs sont l'or clair et le jade, l'ouverture est ronde avec un seuil plat : surtout pas deux ovales orange et bleu, qui appartiennent à un autre jeu.
- Seule la **pierre claire** accepte un bloc. Le viseur s'entoure d'un anneau de la couleur du prochain quand la surface convient. Ailleurs, le bloc rebondit et revient dans le canon.
- Les blocs sont la munition : quatre au départ, six au plus. On en ramasse par deux, et ils reviennent au bout de quatorze secondes.
- Une paire sert **quatre fois**, puis les iris se referment. La couronne s'éteint et l'iris se resserre un peu à chaque passage ; les traits sous la réserve de blocs le comptent aussi. Poser un nouveau bloc remet les quatre passages.
- L'élan traverse avec Soren, les tirs et les caisses lancées aussi. **Un tir passe tout droit** : il touche ce que montre le viseur de l'autre côté, sans tourner à l'ouverture.
- **Aucune différence entre la vue et le jeu** : même échelle, même finesse, mêmes couleurs. Un portail vu à travers un portail montre lui aussi l'autre côté.

**Le parcours** : franchir un vide, monter sur une corniche, tomber dans un puits pour être projeté plus loin, ouvrir une porte en tirant à travers les portails, puis une grande salle libre avec sol, plafond et murs clairs. Tomber ramène au début de l'épreuve. 

**Où régler quoi.**
- `scripts/portails.gd` : la réserve de blocs (`charges`, `charges_max`), leur vitesse (`VITESSE`), le nombre de passages (`passages_max`), les couleurs (`TEINTES`), la traversée. Le nœud **Portails** se pose dans une zone à côté de Joueur et HUD : c'est lui qui donne le pouvoir.
- `scripts/portail.gd` : le bloc, la couronne, l'ouverture (`RAYON`) et la vue qu'on a dedans ; `shaders/portail.gdshader` dessine les lames de l'iris. Un portail qu'on ne regarde pas ne coûte rien.
- **La finesse de la vue** : `qualite` (1 = la même finesse que l'image du jeu, réglé à 1,25 parce que la vue est relue de biais) et `NIVEAUX`, les tailles d'image selon la distance. De tout près, seul le morceau visible est dessiné. `profond` coupe la vue d'un portail dans un portail. Sur téléphone, `_menager` (dans `portails.gd`) baisse ces réglages tout seul si une vue ralentit le jeu.
- **Les tirs** : `_ligne_de_tir` (`scripts/joueur.gd`) choisit le point visé, `vise_au_travers` (`scripts/portails.gd`) le cherche de l'autre côté de l'ouverture, et `_traverser` (`scripts/projectile.gd`) transporte tout le trajet d'un bloc. L'aide à la visée ne tire plus vers une cible cachée par un mur.
- `rendre`, dans `shaders/portail.gdshader`, compense un défaut du moteur, qui assombrit un peu tout ce qu'il dessine : sans lui, la vue serait plus sombre que le jeu.
- `scripts/dalle_portail.gd` : la pierre claire. `scripts/eclat_portail.gd` : les blocs à ramasser. `scripts/terminal.gd` : le terminal, réutilisable pour les autres pouvoirs.

## Appli Android

À chaque envoi sur la branche `main`, GitHub compile l'appli et la publie dans l'onglet **Releases**, avec un nouveau numéro (0.1.3, 0.1.4...). Un changement de texte dans un fichier `.md` ne déclenche rien.

L'appli se met ensuite à jour depuis l'écran de départ : elle cherche la dernière version au lancement, la télécharge et ouvre l'installation. Android demande toujours de confirmer.

Le dépôt doit être public pour que l'appli trouve les versions : elle n'utilise aucune clé. Le code est dans `scripts/maj.gd`.

`android/essai.keystore` est une clé d'essai : elle permet d'installer une nouvelle version par-dessus l'ancienne. Elle est visible par tous : n'installe Vask que depuis ce dépôt. Une appli publiée sur le Play Store demandera une vraie clé, à garder hors du dépôt.

## État du projet

**En place :** l'introduction parlée, la carte holographique, la lampe du casque et la lumière vivante des sous-sols, déplacements, canon-bras et sa chaleur, Frein, visière, Rôdeurs, Ferrailleur, presses, réserves d'énergie, module de charge, neuf zones de la région, dont les grottes, l'aqueduc et le temple, le gardien oumé, la gourde, le Colosse, la Fouisseuse, la raie, les meutes de coyotes, les trois drones, la Tympane, les Semelles de verre, la grande descente, le camp des pirates, leur chef, la radio et le Tir en éclats. Aux Chutes : le Défilé, la cité suspendue, l'Agrippe et l'Ancre, le chantier, le Boutefeu et le Percuteur, les Nids et le Grappin, le Grand Vide, la prise d'eau, le Trône et le Géant de pierre. De retour aux Dunes : la falaise minée, l'Observatoire, le Passage et le premier Seuil, puis les Profondeurs et la Souffleuse. **Les Dunes sont complètes.**

**Style dessiné :** tout le jeu. La surface, l'arène, les onze salles des grottes, l'aqueduc, le temple, la zone d'essai, les salles d'épreuve, le vaisseau et la chute de l'introduction, l'écran de départ, et toutes les bêtes.

**À l'essai :** les six pouvoirs oumés, chacun dans sa salle d'épreuve.

**Complètes pour cette partie de l'histoire :** les Chutes suspendues, avec le Défilé de l'ouest, relié à l'arène, puis la cité suspendue, où l'on gagne l'Ancre et où l'on affronte l'Agrippe. De la cité partent le chantier du Boutefeu, les Nids, le Grand Vide et la prise d'eau, qui ramène aux Dunes. Le Grand Vide monte au Trône du Géant. **La région se parcourt maintenant de bout en bout, jusqu'à la deuxième clé.** Restent, plus tard : l'escalier des nuées (avec la Mémoire) et le belvédère (avec la Double impulsion).

**À porter depuis le prototype :** l'hologramme de Maar.

**La Cité muette se parcourt de bout en bout**, de la gare à la Grande Porte, avec la troisième clé et la première révélation. Restent, plus tard : la porte des nuées et le palais des horlogers.

**Les Forges du soir** sont ouvertes : la Descente, les Halles des marteaux, le Fleuve de braise, la base de la Main Noire, le Grand forage, qui remonte au camp des Dunes, et les Plafonds, avec les Semelles magnétiques. On y entre par la petite porte de la Grande Porte.

**Ensuite :** les Forges, sous la ville ; les événements et les énigmes, les autres améliorations et la faune.

## Idées gardées pour plus tard

Rien de tout cela n'est dans l'aventure : ce sont des notes.

**Le terminal et la salle d'épreuve.** Chaque technologie oumée se récupère sur un terminal. Il envoie Soren dans une salle à part, faite pour essayer ce pouvoir-là et lui seul. La pièce est géométrique, à la façon de Tron, avec ses lignes de lumière, mais dessinée par les Oumé. Les six salles existent (voir plus haut). Dans l'aventure, celui du Frein est au sanctuaire du temple, celui du Passage dans le planétarium de l'Observatoire ; les autres viendront avec leurs régions. Pour en placer un : remplir `Epreuve.retour` (zone, état de la partie, entrée, pouvoir donné), comme `_terminal` dans `scripts/temple.gd`.
