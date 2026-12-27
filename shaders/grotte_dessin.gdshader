shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
// Roche en « réaliste cartoon » : de grandes masses de couleur, une lumière posée par paliers, des creux bien marqués
// entre les pierres, un liseré clair sur leurs arêtes, et seulement quelques fissures, épaisses au milieu et fines au bout.
// Mêmes données que grotte.gdshader, sauf uv.x : bois (racines), et uv.y : distance au creux le plus proche, sur 3 mètres.
// Sur le bois, uv.y et uv2.y disent où l'on est autour de la racine : les fibres la suivent, même couchée.
#include "res://shaders/roche.gdshaderinc"
varying vec3 pm;
varying vec3 nm;
varying vec4 propre;
varying float jour_part;
varying float vert;                 // uv2.y : là où la mousse et la terre ont le droit de pousser

uniform vec4 mare = vec4(0.0, -999.0, 0.0, 1.0);      // centre de la mare (y : niveau de l'eau), et jusqu'où va sa rive
uniform float penombre = 1.0;       // clarté des ombres : 1 dans une salle ouverte au jour, moins dans une salle où la lampe doit servir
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

// le même grain, lissé : pour les contours souples
float doux(vec3 a, float e, float o) {
	return textureLod(grain, pm.zy * e + o, 2.6).r * a.x + textureLod(grain, pm.xz * e + o, 2.6).r * a.y + textureLod(grain, pm.xy * e + o, 2.6).r * a.z;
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
	lum *= 1.0 + vie * (0.24 * respire(pm) + 0.80 * eveil(pm) + 1.5 * anneau(pm));
	vec3 ciel = texture(grain, pm.xz * 0.030 + vec2(pm.y * 0.010 + TIME * 0.0016, TIME * 0.0011)).rgb;
	float plaque = 0.35 + 1.25 * smoothstep(0.42, 0.56, ciel.r);
	lum *= mix(1.0, plaque, smoothstep(0.25, 0.85, jour_part) * (0.25 + 0.75 * smoothstep(0.1, 0.7, nm.y)));
	// la lumière par paliers : le bord de chaque palier est posé au pinceau
	float force = dot(lum, vec3(0.30, 0.50, 0.20));
	vec3 teinte = lum / max(force, 0.001);
	float e = log2(force + 0.02) * PALIERS + touche * 0.9;
	float q = floor(e) + smoothstep(0.32, 0.68, fract(e));
	force = max(0.0, exp2((q - touche * 0.9) / PALIERS) - 0.02);
	// en plein jour la couleur reste franche au lieu de blanchir
	force = 1.12 * force / (1.0 + 0.95 * force);
	teinte = mix(teinte, vec3(1.0), 0.15);
	// la couleur : deux tons par zone, l'ombre tire vers le violet
	vec3 c = propre.rgb;
	float ton = smoothstep(0.45, 0.55, 0.5 + touche);
	c *= mix(vec3(0.80, 0.82, 1.02), vec3(1.12, 1.10, 1.0), ton);
	float sol = smoothstep(0.45, 0.70, nm.y);
	float bois = step(0.5, UV.x);
	float b = UV.y * 3.0 + (g.g - 0.5) * 0.45;
	float creux = (1.0 - smoothstep(0.10, 0.62, b)) * (1.0 - sol) * (1.0 - bois);
	float arete = (1.0 - bois) * smoothstep(0.55, 0.72, b) * (1.0 - smoothstep(0.90, 1.45, b)) * (1.0 - sol) * smoothstep(-0.35, 0.45, nm.y);
	c = mix(c, c * vec3(0.26, 0.20, 0.42), creux * 0.85);
	c *= 1.0 + 0.42 * arete;
	// mousse posée sur le dessus des pierres et au sol, terre brune par plaques : des bords nets, festonnés
	float feston = (d1 - 0.5) * 0.75;
	float m = smoothstep(0.30, 0.345, nm.y + feston) * smoothstep(0.35, 0.60, vert + feston * 0.6) * (1.0 - bois);
	float ourlet = m * (1.0 - smoothstep(0.345, 0.47, nm.y + feston));
	vec3 mousse = mix(vec3(0.10, 0.29, 0.22), vec3(0.19, 0.41, 0.21), ton) * (1.0 + 0.20 * ourlet);
	float d2 = doux(a, 0.021, 0.55);
	float terre = smoothstep(0.622, 0.634, d2) * smoothstep(0.62, 0.78, nm.y);
	mousse = mix(mousse, mix(vec3(0.25, 0.18, 0.14), vec3(0.33, 0.25, 0.18), smoothstep(0.670, 0.682, d2)), terre);
	// un liseré sombre entre la terre et la mousse
	mousse *= 1.0 - 0.35 * smoothstep(0.607, 0.622, d2) * (1.0 - smoothstep(0.628, 0.638, d2)) * smoothstep(0.62, 0.78, nm.y);
	mousse *= 0.84 + 0.32 * smoothstep(0.35, 0.65, h.r);
	// des touffes, posées en petites touches
	vec3 tf = texture(grain, pm.xz * 0.115 + d1 * 0.04).rgb;
	float touffe = smoothstep(0.80, 0.88, tf.b) * smoothstep(0.47, 0.53, d1) * smoothstep(0.80, 0.92, nm.y) * (1.0 - terre);
	mousse *= 1.0 + touffe * (tf.g > 0.5 ? 0.30 : -0.22);
	// la rive : du sable clair au bord de l'eau (l'écume est dans eau.gdshader)
	float rive = 1.0 - smoothstep(0.80, 1.0, length(pm.xz - mare.xz) / mare.w);
	float haut = pm.y - mare.y;
	mousse = mix(mousse, vec3(0.40, 0.38, 0.30), rive * (1.0 - smoothstep(0.20, 0.25, haut + feston * 0.5)));
	c = mix(c, mousse, m);
	// les racines : de longues fibres
	float fil = textureLod(grain, vec2(atan(vert - 0.5, UV.y - 0.5) * 0.318310, dot(pm, vec3(0.010, 0.013, 0.008))), 1.6).g;
	c *= 1.0 + bois * (0.16 * (1.0 - smoothstep(0.38, 0.42, fil)) - 0.32 * smoothstep(0.50, 0.55, fil));
	// les fissures : rares, franches
	float ici = smoothstep(0.54, 0.74, h.g + (g.r - 0.5) * 0.3) * (1.0 - sol) * (1.0 - COLOR.a) * (1.0 - m) * (1.0 - bois);
	c *= 1.0 - 0.68 * (1.0 - smoothstep(0.0, 0.02 + 0.11 * ici, g.b)) * smoothstep(0.05, 0.4, ici);
	vec3 fond = c;
	// l'ombre n'est jamais noire : elle garde la couleur de la pierre, en plus bleu
	c = c * teinte * force * 1.55 + c * vec3(0.21, 0.22, 0.33) * (0.60 + 0.40 * nm.y) * penombre;
	// plafond de verre : de grandes plaques, chacune sa teinte, un joint épais, un biseau clair
	float vitre = smoothstep(0.20, 0.27, COLOR.a + (d1 - 0.5) * 0.30);
	if (vitre > 0.0) {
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
