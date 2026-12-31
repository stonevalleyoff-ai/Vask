shader_type spatial;
render_mode specular_disabled;
// La falaise de l'Observatoire et les Profondeurs : le verre noir des Dunes, en grands éclats, et la pierre claire des Oumé, en gros blocs.
// Mêmes données que shaders/canyon.gdshader (outils/canyon_*.py). Couleur du point : r part de soleil ; g sable ; b creux ; a pierre taillée (1) ou verre (0).
#include "res://shaders/surface.gdshaderinc"
uniform float eau = -2.25;
uniform float loin = 0.0;
uniform float echelle = 1.15;       // finesse des éclats, dehors
uniform vec3 strate_a = vec3(0.205, 0.245, 0.345);
uniform vec3 strate_b = vec3(0.150, 0.180, 0.275);
uniform vec3 strate_c = vec3(0.110, 0.125, 0.215);
uniform vec3 strate_d = vec3(0.265, 0.225, 0.330);
uniform vec3 terre_a = vec3(0.250, 0.172, 0.122);
uniform vec3 terre_b = vec3(0.365, 0.262, 0.185);
uniform vec3 neuf_a = vec3(0.850, 0.780, 0.660);
uniform vec3 neuf_b = vec3(0.720, 0.640, 0.540);
uniform vec3 neuf_c = vec3(0.600, 0.520, 0.480);
uniform vec3 neuf_d = vec3(0.420, 0.430, 0.520);
uniform vec3 mousse_a = vec3(0.250, 0.172, 0.122);
uniform vec3 mousse_b = vec3(0.365, 0.262, 0.185);
uniform vec3 ombre_froide = vec3(0.20, 0.25, 0.42);
uniform vec3 ombre_chaude = vec3(0.34, 0.24, 0.20);
uniform vec3 centre = vec3(0.0, 46.0, -30.0);     // les blocs taillés tournent autour de cet axe, jusqu'à rond mètres
uniform float rond = 17.0;
uniform vec2 bloc = vec2(2.7, 1.32);
uniform sampler2D pierres : filter_nearest, repeat_enable;
uniform vec3 taille = vec3(2.6, 1.7, 2.6);
uniform vec3 lampe_chaude = vec3(1.0, 0.74, 0.44);
uniform vec3 nuit = vec3(0.30, 0.36, 0.56);
varying vec3 pm;
varying vec3 nm;
varying float jour;
varying float tremble;
varying vec2 dedans;
varying vec3 vers_lampe;
varying float creuse;

// les mêmes grosses pierres que dans outils/canyon_dedans.py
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

float hasard2(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453); }

// un mur de gros blocs taillés, en rangs décalés : rend la distance au joint, et un nombre propre au bloc
float rangs(vec2 u, vec2 t, out float num, out vec2 ici) {
	float r = floor(u.y / t.y);
	float h = hasard2(vec2(r, 3.0));
	float x = u.x / t.x + 0.5 * mod(r, 2.0) + h * 0.23;
	float c = floor(x);
	// un bloc sur quatre en vaut deux
	num = hasard2(vec2(c, r));
	ici = vec2((fract(x) - 0.5) * t.x, (fract(u.y / t.y) - 0.5) * t.y);
	return min(t.x * 0.5 - abs(ici.x), t.y * 0.5 - abs(ici.y));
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
	vec3 v = normalize(CAMERA_POSITION_WORLD - pm);
	float g1 = tache(pm.xz * 0.050 + pm.y * 0.02);
	float g2 = tache(vec2(pm.x + pm.z * 0.6, pm.y * 1.4) * 0.14 + 3.0);
	float g3 = tache(pm.xz * 0.21 + 7.0);
	tremble = (g2 - 0.5) * 0.30;
	jour = smoothstep(0.42, 0.50, COLOR.r + tremble * 0.6);
	float sous = smoothstep(0.45, 0.55, dedans.y + (g3 - 0.5) * 0.15) * (1.0 - loin);
	float mur = 1.0 - smoothstep(0.55, 0.70, abs(n.y));
	float plat = smoothstep(0.60, 0.68, n.y);
	float pres = 1.0 - smoothstep(18.0, 60.0, -VERTEX.z);
	float net = clamp(length(fwidth(pm)) * 1.5, 0.012, 0.25);
	float bati = smoothstep(0.42, 0.50, COLOR.a);
	vec3 c;                              // la couleur de la matière
	vec3 np = n;                         // sa face, pour la lumière des lampes
	vec3 brille = vec3(0.0);             // ce que le verre renvoie du ciel
	float joint = 0.0;
	if (bati > 0.5) {
		// la pierre des Oumé : de gros blocs aux coins ronds, d'un ton chacun
		vec3 q = pm - centre;
		float r = length(q.xz);
		float a = atan(q.x, q.z);
		vec2 u;
		vec3 t1;
		vec3 t2 = vec3(0.0, 1.0, 0.0);
		vec2 t = bloc;
		if (abs(n.y) > 0.62) {
			// un sol ou une voûte : des couronnes
			if (r < rond) {
				float k = max(floor(r / 1.7), 0.0);
				float nb = max(4.0, floor((k + 0.5) * 1.7 * 6.2832 / 2.2));
				u = vec2((a / 6.2832 + 0.5) * nb * 2.2, r);
				t = vec2(2.2, 1.7);
				t1 = normalize(vec3(q.z, 0.0, -q.x) + vec3(0.001, 0.0, 0.0));
				t2 = normalize(vec3(q.x, 0.0, q.z) + vec3(0.001, 0.0, 0.0));
			} else {
				u = pm.xz;
				t = vec2(2.2, 1.7);
				t1 = vec3(1.0, 0.0, 0.0);
				t2 = vec3(0.0, 0.0, 1.0);
			}
		} else if (r < rond) {
			float nb = floor(max(r, 2.0) * 6.2832 / bloc.x + 0.5);
			u = vec2((a / 6.2832 + 0.5) * nb * bloc.x, pm.y);
			t1 = normalize(vec3(q.z, 0.0, -q.x) + vec3(0.001, 0.0, 0.0));
		} else {
			bool lx = abs(n.x) > abs(n.z);
			u = vec2(lx ? pm.z : pm.x, pm.y);
			t1 = lx ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0);
		}
		float num;
		vec2 ici;
		float b = rangs(u, t, num, ici) + (g3 - 0.5) * 0.03;
		float h = fract(num * 7.31);
		c = num < 0.42 ? neuf_a : (num < 0.74 ? neuf_b : (num < 0.93 ? neuf_c : neuf_d));
		c *= 0.88 + 0.22 * h;
		c = mix((neuf_a + neuf_b) * 0.46, c, 0.35 + 0.65 * pres);
		c *= mix(0.86, 1.05, smoothstep(0.48, 0.52, tache(u * 0.55 + num * 3.0)));
		// le pied des murs est plus sombre, la poussière s'est posée sur les sols
		float bord1 = 0.13 + 0.08 * h;
		vec2 d = vec2(t.x * 0.5 - abs(ici.x), t.y * 0.5 - abs(ici.y));
		vec3 vers = d.x < d.y ? t1 * sign(ici.x) : t2 * sign(ici.y);
		float tourne = (1.0 - smoothstep(bord1, bord1 + net, b));
		np = normalize(n + (vers * 0.55 * tourne + (t1 * (h - 0.5) + t2 * (fract(num * 3.7) - 0.5)) * 0.34) * (0.3 + 0.7 * pres));
		float ouvre = smoothstep(0.30, 0.70, tache(u * 0.7 + 21.0));
		joint = (1.0 - smoothstep(0.022 + 0.05 * ouvre, 0.022 + 0.05 * ouvre + net, b)) * (0.25 + 0.75 * pres) * (0.35 + 0.65 * ouvre);
		float arete = tourne * (1.0 - joint) * smoothstep(0.2, 0.6, dot(vers, vec3(0.0, 1.0, 0.0)) + 0.35);
		c *= 1.0 + 0.16 * arete * mur;
		// un bloc sur douze porte un cercle gravé, rempli d'or passé
		if (num > 0.915 && mur > 0.5 && pres > 0.2) {
			float o = length(ici);
			c = mix(c, vec3(0.86, 0.62, 0.24), (1.0 - smoothstep(0.022, 0.022 + net, abs(o - 0.33))) * 0.9);
			c *= 1.0 - 0.35 * (1.0 - smoothstep(0.12, 0.12 + net, o));
		}
		float poudre = smoothstep(0.52, 0.55, g1 * 0.6 + g3 * 0.4 + 0.1 * (1.0 - bati)) * plat;
		c = mix(c, terre_b * 1.35, poudre * 0.55);
	} else if (sous > 0.5) {
		// sous un toit : de gros éclats de verre taillés, chacun sa face claire et sa face sombre
		float num;
		vec3 coeur;
		vec3 ici;
		float b = pierre(pm + n * creuse, num, coeur, ici) + (g3 - 0.5) * 0.05;
		float h = fract(num * 7.31);
		c = num < 0.36 ? strate_a : (num < 0.68 ? strate_b : (num < 0.90 ? strate_c : strate_d));
		c *= 0.86 + 0.40 * h;
		c = mix((strate_a + strate_b) * 0.5, c, 0.45 + 0.55 * pres);
		vec3 vers = coeur - n * dot(coeur, n);
		float bord1 = 0.16 + 0.24 * h;
		float tourne = 0.55 * (1.0 - smoothstep(bord1, bord1 + net, b)) + 0.75 * (1.0 - smoothstep(bord1 * 0.45, bord1 * 0.45 + net, b));
		vec3 coupe = normalize(vec3(sin(num * 41.0), 0.75 * cos(num * 57.0), cos(num * 41.0)));
		coupe = normalize(coupe - n * dot(coupe, n) + vec3(0.0, 0.001, 0.0));
		float cote = dot(ici, coupe) + (h - 0.5) * 0.5;
		np = normalize(n + (coupe * mix(-0.42, 0.46, smoothstep(-net, net, cote)) - vers * tourne) * mix(0.35, 1.0, mur) * (0.35 + 0.65 * pres));
		float ouvre = smoothstep(0.36, 0.72, tache(vec2(pm.x + pm.z * 0.8, pm.y * 1.3 - pm.z * 0.4) * 0.9 + 21.0));
		joint = (1.0 - smoothstep(0.08 * ouvre, 0.08 * ouvre + net, b)) * mur * smoothstep(0.02, 0.10, ouvre) * (0.25 + 0.75 * pres);
		// l'arête vive du verre : un reflet froid, d'un seul côté
		float arete = smoothstep(bord1 * 0.45 - net, bord1 * 0.45, b) * (1.0 - smoothstep(bord1, bord1 + net, b)) * smoothstep(-0.05, 0.45, -vers.y + (h - 0.5) * 0.7);
		c += vec3(0.10, 0.17, 0.21) * arete * (0.4 + 0.6 * pres);
		// et par grandes plaques, un éclat qui glisse quand on bouge
		float l = pow(max(dot(normalize(np + v), normalize(vers_lampe + vec3(0.0, 0.3, 0.0))), 0.0), 14.0);
		c += vec3(0.16, 0.20, 0.24) * smoothstep(0.42, 0.50, l) * (0.35 + 0.65 * h);
		// le sol : du sable brûlé dans les creux
		float s1 = tache(pm.xz * 0.55 + 11.0);
		vec3 t = mix(terre_a, terre_b, smoothstep(0.47, 0.50, s1));
		c = mix(c, t, plat * smoothstep(0.46, 0.49, g1 * 0.5 + tache(pm.xz * 0.33 + 5.0) * 0.5 + COLOR.g * 0.25));
	} else {
		vec3 nb = n;
		brille = obsidienne(pm, n, v, echelle, 1.0, nb);
		c = vec3(0.0);
		np = nb;
		float m = (g1 * 0.70 + g3 * 0.30) - 0.52 - (1.0 - n.y) * 2.6;
		float s = smoothstep(0.0, 0.004, m) * step(0.5, n.y);
		vec3 t = mix(terre_a, terre_b, smoothstep(0.49, 0.51, g2));
		float ride = sin(pm.x * 1.25 + pm.z * 0.75 + g2 * 6.0) * 0.5 + 0.5;
		t *= 1.0 - 0.24 * smoothstep(0.80, 0.90, ride);
		c = t * s;
		brille *= 1.0 - s;
	}
	c *= mix(vec3(1.0), vec3(0.34, 0.28, 0.48), joint);
	float creux = COLOR.b + (g2 - 0.5) * 0.22;
	c *= mix(vec3(0.66, 0.60, 0.72), vec3(1.0), 0.5 * smoothstep(0.10, 0.14, creux) + 0.5 * smoothstep(0.34, 0.38, creux));
	// la lampe, par paliers posés au pinceau
	float l = dedans.x * 2.5 * clamp(0.14 + 0.98 * dot(np, normalize(vers_lampe + vec3(0.0, 0.001, 0.0))), 0.03, 1.0) * (1.0 - 0.6 * joint);
	float e = log2(l + 0.05) * 1.2 + (g2 - 0.5) * 0.7;
	l = max(0.0, exp2((floor(e) + smoothstep(0.40, 0.60, fract(e)) - (g2 - 0.5) * 0.7) / 1.2) - 0.05);
	vec3 verre_ = lampe_chaude * 1.75 * l / (1.0 + 0.9 * l);
	vec3 ombre = nuit * (0.62 + 0.42 * np.y) * mix(1.0, 0.72, sous) + ombre_chaude * UV.x * (0.75 + 0.45 * np.y) * (1.0 - 0.5 * joint);
	// le verre prend la lampe autrement : la couleur reste sombre, l'éclat est chaud
	if (bati <= 0.5 && sous <= 0.5) {
		// à l'ombre de la falaise, chaque éclat garde son ton : une face vers le ciel, une face vers le vide, et une arête vive entre deux
		vec3 an = abs(n);
		vec2 uv = an.y > 0.62 ? pm.xz : (an.x > an.z ? pm.zy : pm.xy);
		vec4 f = texture(facettes, uv * 0.046 * echelle);
		vec4 g = texture(facettes, uv.yx * 0.0125 * echelle + 0.37);
		float face = 0.55 * dot(np, vec3(-0.42, 0.70, 0.57)) + 0.45 * dot(np, vec3(0.75, 0.25, 0.60));
		float ton = palier(clamp(0.10 + face * 0.42 + (f.a - 0.5) * 0.95 + (g.a - 0.5) * 0.45, 0.0, 1.0), 6.0, 0.08);
		float verre = 1.0 - 0.8 * step(0.01, c.r);
		brille = brille * 1.10 + mix(vec3(0.012, 0.016, 0.034), vec3(0.120, 0.165, 0.235), ton * ton) * verre;
		brille += vec3(0.075, 0.125, 0.155) * (1.0 - smoothstep(0.02, 0.07, f.b)) * step(0.42, f.a) * verre;
		brille += verre_ * mix(vec3(0.03, 0.02, 0.02), vec3(0.17, 0.115, 0.08), ton) * verre;
	}
	ALBEDO = c;
	EMISSION = brille + c * (ombre * (1.0 - 0.75 * jour) + verre_);
	NORMAL = normalize((VIEW_MATRIX * vec4(mix(n, np, 0.8), 0.0)).xyz);
	ROUGHNESS = 1.0;
}

void light() {
	DIFFUSE_LIGHT += toon(dot(NORMAL, LIGHT), tremble) * ATTENUATION * LIGHT_COLOR / PI * jour;
}
