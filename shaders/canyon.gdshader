shader_type spatial;
render_mode specular_disabled;
// Roche des Chutes suspendues : des strates d'ocre aux bords nets, de la mousse sur les replats, l'ombre bleue des parois.
// Couleur du point : r part de soleil, calculée d'avance (outils/chutes.py) ; g verdure ; b creux ; a roche fraîchement cassée.
// uv.x : la lumière que les parois au soleil renvoient ; uv.y : 1 sur le sol et les corniches, 0 sur les rochers.
#include "res://shaders/surface.gdshaderinc"
uniform float eau = -2.25;
uniform float loin = 0.0;           // 1 : les buttes du fond, sans mousse ni rivage
// la palette : ocre par défaut (le Défilé). La cité suspendue pose la sienne, crème et gris bleu.
uniform vec3 strate_a = vec3(0.74, 0.47, 0.27);
uniform vec3 strate_b = vec3(0.63, 0.37, 0.21);
uniform vec3 strate_c = vec3(0.52, 0.28, 0.18);
uniform vec3 strate_d = vec3(0.84, 0.64, 0.42);
uniform vec3 terre_a = vec3(0.60, 0.43, 0.27);
uniform vec3 terre_b = vec3(0.71, 0.53, 0.34);
uniform vec3 neuf_a = vec3(0.88, 0.72, 0.52);
uniform vec3 neuf_b = vec3(0.78, 0.58, 0.40);
uniform vec3 mousse_a = vec3(0.25, 0.39, 0.15);
uniform vec3 mousse_b = vec3(0.36, 0.50, 0.19);
uniform vec3 ombre_froide = vec3(0.07, 0.12, 0.25);
uniform vec3 ombre_chaude = vec3(0.58, 0.32, 0.12);
// en s'enfonçant, la roche peut changer de couleur : la hauteur où elle bascule, et sa teinte en bas
uniform float bascule = -1000.0;
uniform vec3 teinte_bas = vec3(1.0);
varying vec3 pm;
varying vec3 nm;
varying float jour;
varying float tremble;
// les pièces et les galeries sous la roche (outils/canyon_dedans.py) : x lumière des lampes, y 1 sous un toit ; vers la lampe ; profondeur creusée
varying vec2 dedans;
varying vec3 vers_lampe;
varying float creuse;
uniform sampler2D pierres : filter_nearest, repeat_enable;
uniform vec3 taille = vec3(1.95, 1.15, 1.95);
uniform vec3 lampe_chaude = vec3(1.0, 0.74, 0.44);
uniform vec3 nuit = vec3(0.20, 0.25, 0.42);

float h1(float n) { return fract(sin(n * 127.1) * 43758.5453); }

vec3 strate(float i) {
	float t = h1(i);
	vec3 c = t < 0.34 ? strate_a : (t < 0.66 ? strate_b : (t < 0.88 ? strate_c : strate_d));
	return c;
}

// de grosses pierres, calculées comme dans outils/canyon_dedans.py : rend la distance au joint (m), le numéro de la pierre, vers où est son cœur, et où l'on est par rapport à lui
float pierre(vec3 p, out float num, out vec3 coeur, out vec3 ici) {
	vec3 w = p + vec3(sin(p.y * 1.1 + p.z * 0.7), 0.5 * sin(p.x * 0.9 + p.z * 0.8 + 1.0), sin(p.x * 0.8 + p.y * 1.3 + 2.0)) * 0.22;
	ivec3 c = ivec3(floor(w / taille - 0.5));
	float d1 = 1e9;
	float d2 = 1e9;
	vec3 s1 = vec3(0.0);
	vec3 s2 = vec3(0.0);
	num = 0.0;
	for (int i = 0; i < 8; i++) {
		ivec3 q = c + ivec3(i & 1, (i >> 1) & 1, (i >> 2) & 1);
		ivec3 m = q & ivec3(31);
		vec4 g = texelFetch(pierres, ivec2(m.z, m.x * 32 + m.y), 0);
		vec3 s = (vec3(q) + 0.5 + (g.xyz - 0.5) * 0.72) * taille;
		vec3 e = w - s;
		float d = dot(e, e);
		if (d < d1) {
			d2 = d1;
			s2 = s1;
			d1 = d;
			s1 = s;
			num = g.w;
		} else if (d < d2) {
			d2 = d;
			s2 = s;
		}
	}
	vec3 v = s1 - s2;
	float l = max(length(v), 0.001);
	coeur = v / l;
	ici = w - s1;
	return (d2 - d1) / (2.0 * l);
}

void vertex() {
	pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	nm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	dedans = CUSTOM0.xy;
	vers_lampe = vec3(CUSTOM0.z * 2.0 - 1.0, UV2.x, CUSTOM0.w * 2.0 - 1.0);
	creuse = UV2.y;
}

void fragment() {
	vec3 n = normalize(nm);
	float g1 = tache(pm.xz * 0.045 + pm.y * 0.02);
	float g2 = tache(vec2(pm.x + pm.z * 0.6, pm.y * 1.4) * 0.11 + 3.0);
	float g3 = tache(pm.xz * 0.21 + 7.0);
	tremble = (g2 - 0.5) * 0.30;
	// les strates : des bandes de trois ocres et d'un crème, qui ondulent un peu
	float ys = (pm.y + (g1 - 0.5) * 5.0 + pm.x * 0.03) / 2.5;
	float i = floor(ys);
	float f = fract(ys);
	vec3 c = mix(strate(i - 1.0), strate(i), smoothstep(0.0, 0.05, f));
	// un liseré clair en haut de chaque bande, là où la roche déborde
	c *= 1.0 + 0.13 * smoothstep(0.84, 0.88, f) * (1.0 - smoothstep(0.3, 0.7, n.y));
	// le dessus : terre claire, en deux tons
	float plat = smoothstep(0.60, 0.66, n.y + (g3 - 0.5) * 0.25) * mix(smoothstep(0.4, 0.6, UV.y), 1.0, loin);
	vec3 terre = mix(terre_a, terre_b, smoothstep(0.49, 0.52, g1 * 0.6 + g3 * 0.4));
	c = mix(c, terre, plat);
	// la roche fraîche, là où la mine a mordu : pâle, à facettes
	c = mix(c, mix(neuf_a, neuf_b, smoothstep(0.48, 0.52, g2)), smoothstep(0.30, 0.38, COLOR.a + (g3 - 0.5) * 0.2) * (1.0 - loin));
	// la mousse : deux verts, bord net, surtout à plat
	float v = COLOR.g + (g3 - 0.5) * 0.45 - (1.0 - smoothstep(0.15, 0.55, n.y)) * 0.6;
	c = mix(c, mousse_a, smoothstep(0.42, 0.45, v) * (1.0 - loin));
	c = mix(c, mousse_b, smoothstep(0.60, 0.63, v) * (1.0 - loin));
	// le rivage : sable mouillé, puis le fond vu à travers l'eau
	float rive = (1.0 - smoothstep(eau + 0.30, eau + 0.38, pm.y + (g3 - 0.5) * 0.5)) * (1.0 - loin);
	// près de l'eau, le sable garde les rides du courant : de fins traits clairs
	float ride = sin(pm.x * 2.1 + pm.z * 1.3 + g3 * 9.0) * 0.5 + 0.5;
	c *= 1.0 + 0.16 * smoothstep(0.86, 0.92, ride) * plat * (1.0 - smoothstep(eau + 0.4, eau + 1.5, pm.y)) * (1.0 - loin);
	c = mix(c, vec3(0.45, 0.35, 0.26), rive);
	c = mix(c, vec3(0.20, 0.40, 0.40), (1.0 - smoothstep(eau - 0.25, eau - 0.10, pm.y)) * (1.0 - loin));
	float bas = 1.0 - smoothstep(bascule - 7.0, bascule + 7.0, pm.y + (g1 - 0.5) * 6.0);
	c = mix(c, dot(c, vec3(0.34)) * teinte_bas, bas * 0.88 * step(-999.0, bascule));
	// les creux : plus sombres, d'un ton violet
	float creux = COLOR.b + (g2 - 0.5) * 0.22;
	c *= mix(vec3(0.62, 0.55, 0.64), vec3(1.0), 0.5 * smoothstep(0.10, 0.14, creux) + 0.5 * smoothstep(0.34, 0.38, creux));
	// le fond du canyon est plus froid
	c *= mix(vec3(0.84, 0.92, 1.05), vec3(1.0), smoothstep(-3.0, 24.0, pm.y));
	jour = smoothstep(0.42, 0.50, COLOR.r + tremble * 0.6);
	float sous = smoothstep(0.45, 0.55, dedans.y + (g3 - 0.5) * 0.15) * (1.0 - jour) * (1.0 - loin);
	vec3 piece = vec3(0.0);
	if (sous > 0.0) {
		float mur = 1.0 - smoothstep(0.55, 0.70, n.y);
		float pres = 1.0 - smoothstep(16.0, 46.0, -VERTEX.z);          // de loin, il ne reste que les couleurs des pierres
		float teint = bas * 0.88 * step(-999.0, bascule);
		float num;
		vec3 coeur;
		vec3 ici;
		float b = pierre(pm + n * creuse, num, coeur, ici) + (g3 - 0.5) * 0.05;
		float net = clamp(length(fwidth(pm)) * 1.5, 0.012, 0.25);
		float hasard = fract(num * 7.31);
		// un creux n'est pas un trait : large ici, serré là, et par endroits les pierres se touchent
		float ouvre = smoothstep(0.36, 0.72, tache(vec2(pm.x + pm.z * 0.8, pm.y * 1.3 - pm.z * 0.4) * 0.9 + 21.0));
		// chaque pierre a sa couleur, prise dans la palette du lieu, et deux tons à bord net
		vec3 p = num < 0.40 ? strate_a : (num < 0.70 ? strate_b : (num < 0.90 ? strate_c : strate_d));
		p = mix(p, dot(p, vec3(0.34)) * teinte_bas, teint * 0.8);
		p *= (0.84 + 0.32 * hasard) * (num < 0.90 ? 1.0 : 0.80);
		p = mix(mix(p, (strate_a + strate_b) * 0.5, 0.55 * (1.0 - teint)), p, pres);
		p *= mix(0.86, 1.06, smoothstep(0.48, 0.52, g2 + (hasard - 0.5) * 0.5));
		// là où l'on a creusé la roche, elle est fraîche : plus pâle
		p = mix(p, mix(neuf_a, neuf_b, smoothstep(0.35, 0.65, num)) * (0.80 + 0.26 * hasard), smoothstep(0.30, 0.38, COLOR.a + (g3 - 0.5) * 0.2));
		// le sol : terre battue en trois tons, à grands bords souples
		float s1 = tache(pm.xz * 0.55 + 11.0);
		float s2 = tache(pm.zx * 1.25 + 4.0);
		vec3 t = mix(terre_a * 0.72, terre_a, smoothstep(0.44, 0.47, s1));
		t = mix(t, terre_b, smoothstep(0.60, 0.63, s1 * 0.6 + s2 * 0.4));
		t *= 1.0 - 0.16 * smoothstep(0.63, 0.65, s2);
		t = mix(t, dot(t, vec3(0.34)) * teinte_bas, teint * 0.7);
		t = mix(t, c, smoothstep(0.42, 0.45, v));
		vec3 q = mix(t, p, mur);
		// le bord de la pierre tourne vers le creux, en deux facettes franches ; une cassure traverse les grandes faces
		vec3 vers = coeur - n * dot(coeur, n);
		float bord1 = 0.20 + 0.22 * hasard;
		float tourne = 0.50 * (1.0 - smoothstep(bord1, bord1 + net, b)) + 0.80 * (1.0 - smoothstep(bord1 * 0.45, bord1 * 0.45 + net, b)) * (0.35 + 0.65 * ouvre);
		vec3 coupe = normalize(vec3(sin(num * 41.0), 0.75 * cos(num * 57.0), cos(num * 41.0)));
		coupe = normalize(coupe - n * dot(coupe, n) + vec3(0.0, 0.001, 0.0));
		float cote = dot(ici, coupe) + (hasard - 0.5) * 0.5 + (g2 - 0.5) * 0.5;
		vec3 np = normalize(n + (coupe * mix(-0.26, 0.30, smoothstep(-net, net, cote)) - vers * tourne) * mur * (0.35 + 0.65 * pres));
		float joint = (1.0 - smoothstep(0.10 * ouvre, 0.10 * ouvre + net, b)) * mur * smoothstep(0.02, 0.10, ouvre) * (0.25 + 0.75 * pres);
		// une arête claire, d'un seul côté : là où la pierre regarde vers le haut
		float arete = smoothstep(bord1 * 0.45 - net, bord1 * 0.45, b) * (1.0 - smoothstep(bord1, bord1 + net, b)) * mur * smoothstep(0.10, 0.45, -vers.y);
		q *= 1.0 + 0.30 * arete;
		q *= mix(vec3(1.0), vec3(0.32, 0.26, 0.48), joint);
		// la lampe, par paliers posés au pinceau : elle vient d'un côté, et chaque pierre a sa face claire et sa face sombre
		float l = dedans.x * 2.5 * clamp(0.16 + 0.95 * dot(np, normalize(vers_lampe + vec3(0.0, 0.001, 0.0))), 0.04, 1.0) * (1.0 - 0.6 * joint);
		float e = log2(l + 0.05) * 1.2 + (g2 - 0.5) * 0.7;
		l = max(0.0, exp2((floor(e) + smoothstep(0.40, 0.60, fract(e)) - (g2 - 0.5) * 0.7) / 1.2) - 0.05);
		piece = q * (nuit * (0.78 + 0.62 * np.y) + ombre_chaude * UV.x * (0.75 + 0.45 * np.y) * (1.0 - 0.5 * joint) + lampe_chaude * 1.75 * l / (1.0 + 0.9 * l));
	}
	ALBEDO = c;
	// l'ombre garde la couleur de la roche et tire vers le bleu ; la paroi d'en face lui renvoie un peu de chaud
	EMISSION = mix(c * (1.0 - jour) * (ombre_froide + ombre_chaude * mix(max(UV.x, 0.10), 0.4, loin)), piece, sous);
	ROUGHNESS = 1.0;
}

void light() {
	DIFFUSE_LIGHT += toon(dot(NORMAL, LIGHT), tremble) * ATTENUATION * LIGHT_COLOR / PI * jour;
}
