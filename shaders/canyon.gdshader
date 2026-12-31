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

float h1(float n) { return fract(sin(n * 127.1) * 43758.5453); }

vec3 strate(float i) {
	float t = h1(i);
	vec3 c = t < 0.34 ? strate_a : (t < 0.66 ? strate_b : (t < 0.88 ? strate_c : strate_d));
	return c;
}

void vertex() {
	pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	nm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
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
	ALBEDO = c;
	// l'ombre garde la couleur de la roche et tire vers le bleu ; la paroi d'en face lui renvoie un peu de chaud
	EMISSION = c * (1.0 - jour) * (ombre_froide + ombre_chaude * mix(max(UV.x, 0.10), 0.4, loin));
	ROUGHNESS = 1.0;
}

void light() {
	DIFFUSE_LIGHT += toon(dot(NORMAL, LIGHT), tremble) * ATTENUATION * LIGHT_COLOR / PI * jour;
}
