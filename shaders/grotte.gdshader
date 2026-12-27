shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
// Roche des grottes. La lumière est calculée d'avance et rangée dans la couleur des points (racine, sur 4).
// a : verre du plafond, traversé par le jour. uv.x : veine dorée, qui s'allume avec l'énergie oumée.
// uv.y : pierre taillée. 1 : blocs et joints, 0.5 : pierre polie par l'eau.
// CUSTOM0 : couleur propre de la pierre, puis part de la lumière qui vient d'êtres vivants. uv2.x : part qui vient du jour.
#include "res://shaders/sous_sol.gdshaderinc"
uniform sampler2D grain : repeat_enable, filter_linear_mipmap;
uniform float energie : hint_range(0.0, 1.0) = 0.0;
uniform vec4 lueur = vec4(0.0, -999.0, 0.0, 0.0);
uniform vec3 lueur_teinte = vec3(1.0);
uniform float sombre : hint_range(0.0, 1.0) = 0.0;
uniform vec3 jour = vec3(1.0, 1.0, 0.66);
uniform sampler2D carte : filter_nearest, repeat_disable;     // ce que voit l'œil de la lampe
uniform float ombres : hint_range(0.0, 1.0) = 0.0;
varying vec3 pm;
varying vec3 nm;
varying vec4 propre;
varying float jour_part;

float h2(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

void vertex() {
	pm = VERTEX;
	nm = NORMAL;
	propre = CUSTOM0;
	jour_part = UV2.x;
}

// le grain de la roche accroche la lumière rasante
vec3 relief(vec3 p, vec3 n, float h) {
	vec3 px = dFdx(p);
	vec3 py = dFdy(p);
	vec3 a = cross(py, n);
	vec3 b = cross(n, px);
	float det = dot(px, a);
	return normalize(abs(det) * n - sign(det) * (dFdx(h) * a + dFdy(h) * b));
}

float ombre_portee(vec3 p, vec3 n, vec2 ecran) {
	vec3 v = p + n * 0.05 - lampe.xyz;
	float z = dot(v, lampe_z.xyz);
	vec2 u = vec2(dot(v, lampe_x), -dot(v, lampe_y)) / (max(z, 0.05) * OUVERTURE) * 0.5 + 0.5;
	float l = length(v);
	float seuil = l - 0.06 - l * 0.016;
	float t = 6.283 * fract(52.98 * fract(dot(ecran, vec2(0.0671, 0.00584))));
	vec2 r = vec2(cos(t), sin(t)) * 0.0024;
	vec2 q = vec2(-r.y, r.x) * 0.55;
	float s = step(seuil, lire_distance(textureLod(carte, u + r, 0.0))) + step(seuil, lire_distance(textureLod(carte, u - r, 0.0)));
	s += step(seuil, lire_distance(textureLod(carte, u + q, 0.0))) + step(seuil, lire_distance(textureLod(carte, u - q, 0.0)));
	return s * 0.25;
}

void fragment() {
	vec3 a = pow(abs(nm), vec3(4.0));
	a /= a.x + a.y + a.z;
	vec3 g = texture(grain, pm.zy * 0.115).rgb * a.x + texture(grain, pm.xz * 0.115).rgb * a.y + texture(grain, pm.xy * 0.115).rgb * a.z;
	vec3 h = texture(grain, pm.zy * 0.031 + 0.3).rgb * a.x + texture(grain, pm.xz * 0.031 + 0.3).rgb * a.y + texture(grain, pm.xy * 0.031 + 0.3).rgb * a.z;
	vec3 k = texture(grain, pm.zy * vec2(0.42, 0.55)).rgb * a.x + texture(grain, pm.xz * 0.46).rgb * a.y + texture(grain, pm.xy * vec2(0.42, 0.55)).rgb * a.z;
	vec3 c = COLOR.rgb * COLOR.rgb * 4.0;
	// ce que les plantes et les cristaux éclairent bat avec eux ; le jour, lui, passe entre les plaques du verre
	float vie = propre.a * (1.0 - sombre);
	c *= 1.0 + vie * (0.24 * respire(pm) + 0.80 * eveil(pm) + 1.5 * anneau(pm));
	vec2 vers_ciel = pm.xz * 0.037 + vec2(pm.y * 0.010 + TIME * 0.0016, TIME * 0.0011) + (h.rg - 0.5) * 0.10;
	vec3 ciel = texture(grain, vers_ciel).rgb;
	float plaque = smoothstep(0.0, 0.22 + 0.30 * ciel.g, ciel.b) * (0.35 + 1.45 * smoothstep(0.30, 0.72, ciel.r));
	c *= mix(1.0, 0.36 + 0.95 * plaque, smoothstep(0.25, 0.85, jour_part) * (0.25 + 0.75 * smoothstep(0.1, 0.7, nm.y)));
	float d = 0.22 + 0.55 * g.r + 0.35 * k.r + 0.50 * k.g + 0.30 * (h.r - 0.5);
	// strates et petites fêlures sur les parois, gravier au sol
	float paroi = 1.0 - a.y;
	float taille = smoothstep(0.2, 0.45, UV.y);
	paroi *= 1.0 - taille;
	d *= 1.0 + paroi * 0.16 * sin(pm.y * 3.1 + g.r * 7.0 + h.r * 9.0);
	d *= mix(1.0, smoothstep(0.0, 0.16, k.b), 0.26 * paroi) * mix(1.0, smoothstep(0.0, 0.10, g.b), 0.22 * paroi);
	d *= 1.0 + a.y * 0.30 * smoothstep(0.62, 0.80, k.g);
	if (UV.y > 0.7) {
		// des blocs posés en quinconce, le joint creusé et un peu mangé
		vec2 t = a.y > 0.5 ? vec2(1.25, 1.25) : vec2(1.35, 0.64);
		vec2 q = (a.y > 0.5 ? pm.xz : vec2(a.x > a.z ? pm.z : pm.x, pm.y)) / t;
		float rang = floor(q.y);
		q.x += 0.5 * mod(rang, 2.0) + 0.24 * h2(vec2(rang, 3.0));
		vec2 bord = (0.5 - abs(fract(q) - 0.5)) * t;
		float w = min(bord.x, bord.y) + (g.r - 0.5) * 0.034 + (k.r - 0.5) * 0.02;
		float loin = clamp(length(fwidth(pm)) * 14.0, 0.0, 1.0);
		float bloc = h2(floor(q) + 7.0);
		d = mix(d, 0.80, 0.45);
		d *= mix(mix(0.42, 1.0, smoothstep(0.006, 0.034, w)), 0.93, loin) * (0.86 + 0.26 * bloc) * (1.0 + 0.12 * (1.0 - smoothstep(0.04, 0.09, w)) * smoothstep(0.025, 0.05, w));
		c += c * vec3(0.05, 0.0, -0.05) * (bloc - 0.5) * 2.0;
	}
	c *= d;
	c += c * vec3(0.16, 0.02, -0.14) * (h.g - 0.5) * 2.0;
	// plafond de verre : des plaques claires séparées par des fêlures
	float f = smoothstep(0.03, 0.22, h.b) * (0.55 + 0.6 * g.r);
	c = mix(c, jour * vec3(0.36, 0.72, 0.60) * f * (0.6 + 0.7 * k.r) + c * 0.45, COLOR.a);
	float v = UV.x * smoothstep(0.35, 0.65, g.g);
	c = mix(c, vec3(0.55, 0.38, 0.12) * (0.25 + length(c)), v * 0.8);
	c += vec3(1.0, 0.72, 0.26) * v * energie * (1.3 + 0.7 * sin(TIME * 2.2 - pm.z * 0.25 + pm.x * 0.12));
	// la Tympane a soufflé la lumière
	c *= 1.0 - 0.95 * sombre;
	// éclair d'un tir : les parois proches s'allument
	vec3 vl = lueur.xyz - pm;
	float dl = length(vl);
	float al = max(0.0, 1.0 - dl / 11.0);
	vec3 fond = (propre.rgb * 0.85 + 0.05) * d;
	c += fond * lueur_teinte * lueur.w * al * al * (0.35 + 0.65 * max(0.0, dot(nm, vl / max(dl, 0.1))));
	c += fond * feux(pm, nm) * 1.3 + fond * vec3(0.16, 0.62, 0.54) * anneau(pm) * 0.95;
	// la lampe de Soren
	if (lampe.w > 0.0) {
		float f = faisceau(pm);
		if (f > 0.002) {
			vec3 v = lampe.xyz - pm;
			float l = length(v);
			v /= l;
			vec3 nb = relief(pm, nm, d * 0.16 * (1.0 - smoothstep(6.0, 26.0, l)));
			float nl = max(0.0, dot(nb, v)) * smoothstep(-0.05, 0.15, dot(nm, v));
			float o = ombres > 0.5 ? ombre_portee(pm, nm, FRAGCOORD.xy) : 1.0;
			float mouille = pow(nl, 28.0) * (0.10 + 0.30 * k.g);
			vec3 e = (fond * 1.55 * (0.12 + 0.88 * nl) + mouille * 0.30) * vec3(1.0, 0.90, 0.74) * f * (0.05 + 0.95 * o);
			// elle s'efface là où il fait déjà clair, et ne brûle pas ce qui est tout près
			c += e / (1.0 + 0.75 * e.g + 1.6 * dot(c, vec3(0.3, 0.5, 0.2)));
		}
	}
	ALBEDO = c;
}
