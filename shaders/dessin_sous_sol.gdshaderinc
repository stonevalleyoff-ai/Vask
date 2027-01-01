// Le dessin des sous-sols, commun à la roche (grotte_dessin) et à la pierre taillée des Oumé (pierre_dessin, qui définit TAILLE).
// Roche en « réaliste cartoon » : de grandes masses de couleur, une lumière posée par paliers, des creux bien marqués
// entre les pierres, un liseré clair sur leurs arêtes, et seulement quelques fissures, épaisses au milieu et fines au bout.
// La lumière est calculée d'avance et rangée dans la couleur des points (racine, sur 4) ; a : verre du plafond, traversé par le jour.
// CUSTOM0 : couleur propre de la pierre, puis part de la lumière qui vient d'êtres vivants. uv2.x : part qui vient du jour.
// uv.x : bois (racines), ou veine d'énergie oumée si c'est négatif. uv.y : distance au creux le plus proche, sur 3 mètres.
// Chaque salle a ses réglages, dans outils/grottes_scene.py (MATIERES) : ce qui couvre le sol, et combien la lampe y compte.
// Sur le bois, uv.y et uv2.y disent où l'on est autour de la racine : les fibres la suivent, même couchée.
#include "res://shaders/roche.gdshaderinc"
varying vec3 pm;
varying vec3 nm;
varying vec4 propre;
varying float jour_part;
varying float vert;                 // uv2.y : là où la mousse et la terre ont le droit de pousser

uniform vec4 mare = vec4(0.0, -999.0, 0.0, 1.0);      // centre de la mare (y : niveau de l'eau), et jusqu'où va sa rive
// Essai de solitude (grottes) : 1 = le monde tire vers le froid et s'éteint un peu, les parois respirent moins, et Soren a une ombre.
uniform float seul = 0.0;
uniform vec4 pieds = vec4(0.0, -999.0, 0.0, 0.0);     // les pieds de Soren, et vers où il regarde
uniform vec3 jour_vers = vec3(-0.21, 0.877, 0.432);   // d'où vient le jour (JourVerre)
uniform float penombre = 1.0;       // clarté des ombres : 1 dans une salle ouverte au jour, moins dans une salle où la lampe doit servir
// ce qui se pose sur le dessus des pierres et au sol : mousse et terre au jardin, sable et sable tassé près du lac...
uniform vec3 dessus_a = vec3(0.10, 0.29, 0.22);
uniform vec3 dessus_b = vec3(0.19, 0.41, 0.21);
uniform vec3 plaque_a = vec3(0.25, 0.18, 0.14);
uniform vec3 plaque_b = vec3(0.33, 0.25, 0.18);
uniform float plaques = 0.622;      // plus bas : davantage de plaques
uniform float monte = 0.30;         // jusqu'où la couverture grimpe sur les pierres : 0.3 pour la mousse, 0.55 pour du sable
uniform float touffes = 1.0;
uniform float neutre = 0.15;        // part de blanc dans les lumières colorées : plus haut, la pierre garde mieux sa couleur
uniform float rides = 0.0;          // vagues du sable
uniform vec3 filon = vec3(0.86, 0.60, 0.22);
uniform float pale = 1.0;           // clarté générale de la pierre taillée
uniform float module = 1.0;         // taille des blocs : plus grand au temple
uniform float fissures = 1.0;       // combien de lézardes
uniform float hexa = 0.0;           // un sol d'orgues de basalte : la largeur d'un pan, en mètres (0 : pas de pans)
uniform float maree = -9999.0;      // Forges : le niveau d'une braise qui monte ; elle éclaire ce qui est juste au-dessus
uniform float ouvert = 1.0;         // part du jour qui entre : la grande porte du temple peut être fermée
const float PALIERS = 0.95;         // nombre de paliers chaque fois que la lumière double

void vertex() {
	pm = VERTEX;
	nm = NORMAL;
	propre = CUSTOM0;
	jour_part = UV2.x;
	vert = UV2.y;
}

vec3 trois(vec3 a, float e, float o) {
	return texture(grain, pm.zy * e + o).rgb * a.x + texture(grain, pm.xz * e + o).rgb * a.y + texture(grain, pm.xy * e + o).rgb * a.z;
}

float h2(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

// de grandes taches aux bords souples, calculées : pas d'image, donc jamais de bord en escalier. Autour de 0,565, comme le grain
float tache(vec2 p) {
	p += 1.1 * vec2(sin(p.y * 0.83 + 1.3), sin(p.x * 0.71 + 4.1));
	float t = sin(p.x + p.y * 0.62) + sin(p.y * 1.27 - p.x * 0.45 + 2.0) + 0.6 * sin(p.x * 2.13 - p.y * 0.9 + 0.7) + 0.45 * sin(p.y * 2.9 + p.x * 1.7 + 5.0) + 0.25 * sin(p.x * 5.3 + p.y * 1.1);
	return 0.565 + t * 0.154;
}

// le même grain, lissé : pour les contours souples
float doux(vec3 a, float e, float o) {
	return textureLod(grain, pm.zy * e + o, 2.6).r * a.x + textureLod(grain, pm.xz * e + o, 2.6).r * a.y + textureLod(grain, pm.xy * e + o, 2.6).r * a.z;
}

// Ombre d'une boule sur ce point : large et floue quand elle est loin.
float tache(vec3 s, float r) {
	float t = dot(s, jour_vers);
	return step(0.0, t) * (1.0 - smoothstep(r, r + 0.08 + 0.07 * t, length(s - jour_vers * t)));
}

void fragment() {
	vec3 a = pow(abs(nm), vec3(6.0));
	a /= a.x + a.y + a.z;
	vec3 g = trois(a, 0.045, 0.0);
	vec3 h = trois(a, 0.0165, 0.3);
	float d1 = doux(a, 0.030, 0.2);
	float touche = (d1 - 0.5) * 0.7 + (h.r - 0.5) * 0.4;
	vec3 brute = max(propre.rgb, vec3(0.03));
	vec3 lum = COLOR.rgb * COLOR.rgb * 4.0 / brute / 1.5;
	float vie = propre.a * (1.0 - sombre);
	lum *= mix(1.0, ouvert, jour_part);
	// l'ombre de Soren, là où le jour tombe : la seule silhouette qu'il croisera. Six boules : jambes, torse, épaules, casque.
	if (seul > 0.0 && jour_part > 0.12) {
		vec3 q = pieds.xyz - pm;
		if (dot(q.xz, q.xz) < 30.0 && abs(q.y) < 6.0) {
			vec3 cote = vec3(cos(pieds.w), 0.0, -sin(pieds.w)) * 0.27;
			float o = max(tache(q + vec3(0.0, 0.28, 0.0), 0.19), max(tache(q + vec3(0.0, 0.70, 0.0), 0.22), tache(q + vec3(0.0, 1.10, 0.0), 0.25)));
			o = max(o, max(tache(q + vec3(0.0, 1.38, 0.0) + cote, 0.18), max(tache(q + vec3(0.0, 1.38, 0.0) - cote, 0.18), tache(q + vec3(0.0, 1.68, 0.0), 0.20))));
			lum *= 1.0 - 0.70 * o * smoothstep(0.12, 0.55, jour_part) * seul;
		}
	}
	lum *= 1.0 + vie * (0.24 * (1.0 - 0.6 * seul) * respire(pm) + 0.80 * eveil(pm) + 1.5 * anneau(pm));
	vec3 ciel = texture(grain, pm.xz * 0.030 + vec2(pm.y * 0.010 + TIME * 0.0016, TIME * 0.0011)).rgb;
	float plaque = 0.35 + 1.25 * smoothstep(0.42, 0.56, ciel.r);
	lum *= mix(1.0, plaque, smoothstep(0.25, 0.85, jour_part) * (0.25 + 0.75 * smoothstep(0.1, 0.7, nm.y)));
	// la lumière par paliers : le bord de chaque palier est posé au pinceau
	if (maree > -9000.0) {
		lum += vec3(1.9, 0.56, 0.12) * exp(-max(pm.y - maree, 0.0) * 0.30) * (0.30 + 0.70 * smoothstep(-0.8, 0.9, -nm.y));
	}
	float force = dot(lum, vec3(0.30, 0.50, 0.20));
	vec3 teinte = lum / max(force, 0.001);
	float e = log2(force + 0.02) * PALIERS + touche * 0.9;
	float q = floor(e) + smoothstep(0.32, 0.68, fract(e));
	force = max(0.0, exp2((q - touche * 0.9) / PALIERS) - 0.02);
	// en plein jour la couleur reste franche au lieu de blanchir
	force = 1.12 * force / (1.0 + 0.95 * force);
	teinte = mix(teinte, vec3(1.0), neutre);
	// la couleur : deux tons par zone, l'ombre tire vers le violet
	vec3 c = propre.rgb;
	float ton = smoothstep(0.45, 0.55, 0.5 + touche);
	c *= mix(vec3(0.80, 0.82, 1.02), vec3(1.12, 1.10, 1.0), ton);
	float sol = smoothstep(0.45, 0.70, nm.y);
#ifdef TAILLE
	// pierre oumée : de gros blocs aux coins ronds, chacun d'un seul ton ; le dessus prend la lumière, le dessous reste dans l'ombre
	float or_ = step(0.75, UV.x);
	c = propre.rgb * pale;
	vec2 taille = (a.y > 0.5 ? vec2(2.1, 2.1) : vec2(1.9, 0.95)) * module;
	vec2 qb = ((a.y > 0.5 ? pm.xz : vec2(a.x > a.z ? pm.z : pm.x, pm.y)) + (vec2(d1, h.g) - 0.5) * 0.30) / taille;
	float rang = floor(qb.y);
	// des blocs longs et courts : chaque rangée a sa mesure
	float mesure = 0.72 + 0.85 * h2(vec2(rang, 11.0));
	taille.x *= mesure;
	qb.x = qb.x / mesure + 0.5 * mod(rang, 2.0) + 0.30 * h2(vec2(rang, 3.0));
	vec2 n2 = floor(qb);
	vec2 ici2 = (fract(qb) - 0.5) * taille;                        // place dans le bloc, en mètres
	float g1 = h2(n2 + 7.0);
	float g2 = h2(n2 + 31.0);
	float r2 = 0.05 + 0.13 * g2;
	vec2 e2 = abs(ici2) - taille * 0.5 + r2;
	float bord2 = -(length(max(e2, 0.0)) + min(max(e2.x, e2.y), 0.0) - r2);      // distance au bord du bloc
	float flou = clamp(length(fwidth(pm)) * 1.2, 0.006, 0.20);
	c *= g1 < 0.34 ? vec3(0.86, 0.86, 0.93) : (g1 < 0.74 ? vec3(1.0) : vec3(1.13, 1.09, 1.0));
	c *= mix(vec3(0.90, 0.90, 0.97), vec3(1.05, 1.04, 1.0), smoothstep(0.47, 0.53, d1 + (g2 - 0.5) * 0.12));
	float loin = smoothstep(26.0, 60.0, -VERTEX.z);
	float mur = 1.0 - smoothstep(0.5, 0.8, a.y);
	// biseaux : clair en haut du bloc, sombre en bas
	float large = 0.050 + 0.030 * g2;
	float biseau = 1.0 - smoothstep(large, large + flou, bord2);
	c *= 1.0 + biseau * (1.0 - loin) * mix(0.08, ici2.y > 0.0 ? 0.19 : -0.17, mur);
	// un bloc sur neuf porte un cercle gravé, au cordeau
	if (g1 > 0.93 && loin < 1.0 && or_ < 0.5) {
		float rc = length(ici2);
		float t1 = 1.0 - smoothstep(0.022, 0.022 + flou, abs(rc - 0.30));
		float t2 = 1.0 - smoothstep(0.016, 0.016 + flou, abs(rc - 0.19));
		float t3 = 1.0 - smoothstep(0.055, 0.055 + flou, rc);
		c *= 1.0 - 0.42 * max(max(t1, t2), t3) * (1.0 - loin);
	}
	// joints creux, et quelques coins sautés
	float saute = step(0.72, g2) * (1.0 - smoothstep(0.0, flou, length(ici2 - sign(vec2(g1 - 0.5, 0.4 - g1)) * taille * 0.5) - 0.20 - 0.22 * g1 - (d1 - 0.5) * 0.7));
	c = mix(c, c * vec3(0.60, 0.58, 0.68), saute * (1.0 - or_));
	float joint = 1.0 - smoothstep(0.008, 0.008 + flou, bord2);
	c = mix(c, c * vec3(0.42, 0.38, 0.50), joint * mix(0.95, 0.40, loin) * (1.0 - or_));
	c = mix(c, vec3(0.86, 0.60, 0.22) * (0.90 + 0.20 * smoothstep(0.48, 0.52, d1)), or_);
#endif
#ifdef TAILLE
	float bois = 0.0;
	float veine = 0.0;
	float b = 3.0;
#else
	float bois = step(0.5, UV.x);
	float veine = max(0.0, -UV.x);
	float b = UV.y * 3.0 + (g.g - 0.5) * 0.45;
#endif
	float creux = (1.0 - smoothstep(0.10, 0.62, b)) * (1.0 - sol) * (1.0 - bois);
	float arete = (1.0 - bois) * smoothstep(0.55, 0.72, b) * (1.0 - smoothstep(0.90, 1.45, b)) * (1.0 - sol) * smoothstep(-0.35, 0.45, nm.y);
	c = mix(c, c * vec3(0.26, 0.20, 0.42), creux * 0.85);
	c *= 1.0 + 0.42 * arete;
	// mousse posée sur le dessus des pierres et au sol, terre brune par plaques : des bords nets, festonnés
	float feston = (d1 - 0.5) * 0.75;
#ifdef TAILLE
	feston += 0.16 * (1.0 - smoothstep(0.02, 0.16, bord2)) - 0.05;          // la mousse suit les joints
#endif
	float m = smoothstep(monte, monte + 0.045, nm.y + feston) * smoothstep(0.45, 0.50, vert + feston * 0.6) * (1.0 - bois);
#ifdef TAILLE
	m *= 1.0 - or_;
#endif
	float ourlet = m * (1.0 - smoothstep(monte + 0.045, monte + 0.17, nm.y + feston));
	vec3 mousse = mix(dessus_a, dessus_b, ton) * (1.0 + 0.20 * ourlet);
	float d2 = nm.y > 0.5 ? tache(pm.xz * 0.62 + pm.y * 0.3) : 0.0;
	float terre = smoothstep(plaques, plaques + 0.012, d2) * smoothstep(0.62, 0.78, nm.y);
	mousse = mix(mousse, mix(plaque_a, plaque_b, smoothstep(plaques + 0.048, plaques + 0.060, d2)), terre);
	// un liseré sombre entre la terre et la mousse
	mousse *= 1.0 - 0.35 * smoothstep(plaques - 0.015, plaques, d2) * (1.0 - smoothstep(plaques + 0.006, plaques + 0.016, d2)) * smoothstep(0.62, 0.78, nm.y);
	mousse *= 0.84 + 0.32 * smoothstep(0.35, 0.65, h.r);
	// des touffes, posées en petites touches
	vec3 tf = texture(grain, pm.xz * 0.115 + d1 * 0.04).rgb;
	float touffe = smoothstep(0.80, 0.88, tf.b) * smoothstep(0.47, 0.53, d1) * smoothstep(0.80, 0.92, nm.y) * (1.0 - terre) * touffes;
	mousse *= 1.0 + touffe * (tf.g > 0.5 ? 0.30 : -0.22);
	if (rides > 0.0) {
		// le sable : de longues vagues à bord net, qui se perdent par endroits
		float w = fract(dot(pm.xz, vec2(0.34, 0.55)) + tache(pm.xz * 0.27 + 5.0) * 1.7);
		float crete = smoothstep(0.10, 0.16, w) * (1.0 - smoothstep(0.30, 0.46, w));
		mousse *= 1.0 + rides * (0.26 * crete - 0.12) * smoothstep(0.46, 0.62, tache(pm.xz * 0.21 + 11.0)) * smoothstep(0.70, 0.90, nm.y);
	}
	// la rive : du sable clair au bord de l'eau (l'écume est dans eau.gdshader)
	float rive = 1.0 - smoothstep(0.80, 1.0, length(pm.xz - mare.xz) / mare.w);
	float haut = pm.y - mare.y;
	mousse = mix(mousse, vec3(0.40, 0.38, 0.30), rive * (1.0 - smoothstep(0.20, 0.25, haut + feston * 0.5)));
	c = mix(c, mousse, m);
	if (hexa > 0.0) {
		// le dessus des orgues : des pans serrés, chacun son ton, une arête claire ; la cendre en cache une partie
		vec2 ph = pm.xz / hexa + (vec2(d1, h.g) - 0.5) * 0.55;
		vec2 h1 = mod(ph, vec2(1.0, 1.732)) - vec2(0.5, 0.866);
		vec2 h3 = mod(ph - vec2(0.5, 0.866), vec2(1.0, 1.732)) - vec2(0.5, 0.866);
		vec2 gv = dot(h1, h1) < dot(h3, h3) ? h1 : h3;
		vec2 qui = floor((ph - gv) * 2.0 + 0.5);
		gv = abs(gv);
		float bd = (0.5 - max(dot(gv, vec2(0.5, 0.866)), gv.x)) * hexa;
		float fl = clamp(length(fwidth(pm)) * 1.1, 0.006, 0.25);
		float nu = smoothstep(0.62, 0.78, nm.y) * (1.0 - smoothstep(0.70, 0.715, tache(pm.xz * 0.33 + 3.0))) * (1.0 - smoothstep(30.0, 60.0, -VERTEX.z));
		float th = h2(qui + 5.0);
		vec3 pan = mix(dessus_a, dessus_b, 0.25) * (th < 0.35 ? vec3(0.62, 0.60, 0.70) : (th < 0.75 ? vec3(0.78, 0.76, 0.84) : vec3(0.98, 0.94, 0.96)));
		pan *= 1.0 + 0.30 * (1.0 - smoothstep(0.075, 0.075 + fl, bd));
		pan = mix(pan, pan * vec3(0.30, 0.26, 0.38), 1.0 - smoothstep(0.018 + 0.03 * h2(qui + 9.0), 0.022 + 0.03 * h2(qui + 9.0) + fl, bd));
		c = mix(c, pan, nu);
	}
	// l'énergie oumée court dans la pierre : un filon au bord franc, un cœur clair
	float dans = 0.0;
	float coeur = 0.0;
	if (veine > 0.02) {
		// un long filon qui serpente, et des branches plus fines qui en partent
		vec3 w = pm + (tache(vec2(pm.x + pm.z, pm.y) * 0.9) - 0.565) * 1.3;
		float f1 = abs(sin(dot(w, vec3(0.131, 0.083, 0.062)) + 1.9 * sin(dot(w, vec3(-0.057, 0.142, 0.101)))) + 0.7 * sin(dot(w, vec3(0.071, -0.118, 0.137)) + 1.0));
		float f2 = abs(sin(dot(w, vec3(0.213, -0.171, 0.094)) + 1.5 * sin(dot(w, vec3(0.118, 0.061, -0.203))))) + 1.6 * smoothstep(0.10, 0.75, f1);
		// la distance au filon, en mètres : sa largeur reste la même partout
		float metre = max(length(fwidth(pm)), 0.0001);
		float fv = min(f1 / max(fwidth(f1) / metre, 0.02), f2 / max(fwidth(f2) / metre, 0.03) * 1.8);
		float large = (0.15 + 0.17 * smoothstep(0.4, 0.6, h.r)) * smoothstep(0.15, 0.7, veine) * (1.0 - m);
		float net = clamp(metre, 0.02, 0.25);
		float la = step(0.08, large);
		dans = la * (1.0 - smoothstep(large, large + net, fv));
		coeur = la * (1.0 - smoothstep(large * 0.40, large * 0.40 + net, fv));
		c = mix(c, c * 0.5, la * (1.0 - smoothstep(large + 0.09, large + 0.09 + net, fv)) * (1.0 - dans));
	}
	c = mix(c, mix(filon * 0.72, filon * vec3(1.04, 1.12, 1.25), coeur), dans);
	// les racines : de longues fibres
	float fil = textureLod(grain, vec2(atan(vert - 0.5, UV.y - 0.5) * 0.318310, dot(pm, vec3(0.010, 0.013, 0.008))), 1.6).g;
	c *= 1.0 + bois * (0.16 * (1.0 - smoothstep(0.38, 0.42, fil)) - 0.32 * smoothstep(0.50, 0.55, fil));
	// les fissures : rares, franches
	float ici = smoothstep(0.54, 0.74, h.g + (g.r - 0.5) * 0.3) * (1.0 - sol) * (1.0 - COLOR.a) * (1.0 - m) * (1.0 - bois);
	ici *= fissures;
	c *= 1.0 - 0.68 * (1.0 - smoothstep(0.0, 0.02 + 0.11 * ici, g.b)) * smoothstep(0.05, 0.4, ici);
	vec3 fond = c;
	// l'ombre n'est jamais noire : elle garde la couleur de la pierre, en plus bleu
	vec3 oume = c * dans * (0.16 + 0.10 * coeur + energie * (0.26 + 0.12 * sin(TIME * 2.2 - pm.z * 0.25 + pm.x * 0.12)));
#ifdef TAILLE
	oume = c * or_ * (0.18 + energie * (0.75 + 0.30 * sin(TIME * 2.2 - pm.z * 0.25 + pm.x * 0.12)));
#endif
	c = c * teinte * force * 1.55 + c * vec3(0.21, 0.22, 0.33) * (0.60 + 0.40 * nm.y) * penombre;
	// seul : plus froid, un peu éteint. Les filons d'or, la lampe et les tirs viennent après, et gardent leur chaleur
	c = mix(vec3(dot(c, vec3(0.30, 0.55, 0.15))), c, 1.0 - 0.24 * seul) * mix(vec3(1.0), vec3(0.80, 0.94, 1.15), seul);
	c += oume;
	// plafond de verre : de grandes plaques, chacune sa teinte, un joint épais, un biseau clair
	float vitre = smoothstep(0.20, 0.27, COLOR.a + (d1 - 0.5) * 0.30);
	if (vitre > 0.0 && UV.x > -2.0) {
		float p = h.b;
		// certains joints sont épais, d'autres se perdent
		float joint = 0.030 + 0.115 * smoothstep(0.40, 0.66, g.r);
		// la teinte change lentement d'un bout à l'autre du plafond ; la plaque, elle, est unie
		float t = smoothstep(0.35, 0.65, texture(grain, pm.xz * 0.0052 + 0.15).r);
		vec3 v = mix(vec3(0.05, 0.50, 0.72), vec3(0.42, 0.72, 0.50), t);
		v *= 0.70 + 0.30 * smoothstep(0.20, 0.60, p);
		v = mix(vec3(0.015, 0.10, 0.12), v, smoothstep(joint * 0.6, joint, p));
		v += vec3(0.16, 0.18, 0.20) * smoothstep(joint, joint + 0.05, p) * (1.0 - smoothstep(joint + 0.08, joint + 0.24, p));
		c = mix(c, v * (0.40 + 0.72 * COLOR.a) * jour, vitre);
	}
	// un ton en dessous : les couleurs restent nettes sans crier
	c = mix(vec3(dot(c, vec3(0.30, 0.55, 0.15))), c, 0.84);
	c *= 1.0 - 0.95 * sombre;
	// éclair d'un tir, charge du canon : même calcul que la roche ordinaire
	vec3 vl = lueur.xyz - pm;
	float dl = length(vl);
	float al = max(0.0, 1.0 - dl / 11.0);
	c += fond * lueur_teinte * lueur.w * al * al * (0.35 + 0.65 * max(0.0, dot(nm, vl / max(dl, 0.1))));
	c += fond * feux(pm, nm) * 1.3 + fond * vec3(0.16, 0.62, 0.54) * anneau(pm) * 0.95;
	if (lampe.w > 0.0) {
		float fa = faisceau(pm);
		if (fa > 0.002) {
			vec3 v = lampe.xyz - pm;
			v /= length(v);
			float nl = max(0.0, dot(nm, v));
			// deux tons sous la lampe aussi
			nl = mix(nl, 0.30 + 0.70 * smoothstep(0.38, 0.52, nl + touche * 0.25), 0.6) * smoothstep(-0.05, 0.15, dot(nm, v));
			float o = ombres > 0.5 ? ombre_portee(pm, nm, FRAGCOORD.xy) : 1.0;
			vec3 l = fond * 1.45 * (0.12 + 0.88 * nl) * vec3(1.0, 0.90, 0.74) * fa * (0.05 + 0.95 * o);
			c += l / (1.0 + 0.75 * l.g + 1.6 * dot(c, vec3(0.3, 0.5, 0.2)));
		}
	}
	ALBEDO = c;
}
