shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// La braise des Forges : un lac de roche fondue. Des plaques de croûte sombre dérivent, et le feu se voit entre elles, en trois tons à bord net.
// mode 0 : le lac (place dans le monde) ; 1 : une coulée (uv.x en travers, uv.y le long, en mètres) ; 2 : le fond d'un four.
uniform int mode = 0;
uniform float taille = 5.5;          // la largeur d'une plaque de croûte, en mètres
uniform vec3 bete = vec3(0.0, 0.0, 999.0);      // là où une bête couve, la croûte est cassée : centre (x, z), rayon
varying vec3 pm;

void vertex() {
	pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

vec2 h22(vec2 p) {
	p = fract(p * vec2(0.1031, 0.1030));
	p += dot(p, p.yx + 33.33);
	return fract(vec2((p.x + p.y) * p.x, (p.x + p.y) * p.y) * 17.13);
}

// la distance au bord de la plaque la plus proche
float plaque(vec2 p, float vif, out vec2 qui) {
	vec2 n = floor(p);
	vec2 f = fract(p);
	float a = 8.0;
	float b = 8.0;
	for (int j = -1; j <= 1; j++) {
		for (int i = -1; i <= 1; i++) {
			vec2 g = vec2(float(i), float(j));
			vec2 h = h22(n + g);
			vec2 r = g + 0.5 + 0.38 * sin(TIME * vif * (0.4 + h.y) + 6.283 * h) - f;
			float d = dot(r, r);
			if (d < a) {
				b = a;
				a = d;
				qui = n + g;
			} else if (d < b) {
				b = d;
			}
		}
	}
	return sqrt(b) - sqrt(a);
}

float doux(vec2 p) {
	p += 1.1 * vec2(sin(p.y * 0.83 + 1.3), sin(p.x * 0.71 + 4.1));
	return 0.5 + 0.17 * (sin(p.x + p.y * 0.62) + sin(p.y * 1.27 - p.x * 0.45 + 2.0) + 0.6 * sin(p.x * 2.13 - p.y * 0.9 + 0.7));
}

void fragment() {
	vec2 q;
	vec3 c;
	const vec3 CROUTE = vec3(0.135, 0.062, 0.078);
	const vec3 ROUGE = vec3(0.70, 0.105, 0.040);
	const vec3 ORANGE = vec3(0.985, 0.365, 0.060);
	const vec3 JAUNE = vec3(1.0, 0.775, 0.330);
	if (mode == 2) {
		// le ventre d'un four : de grandes langues qui montent, le cœur presque jaune
		float r = length(UV);
		float l1 = doux(vec2(UV.x * 0.62 + 2.0, UV.y * 0.26 - TIME * 0.50));
		float l2 = doux(vec2(UV.x * 1.35 + 7.0, UV.y * 0.50 - TIME * 0.95));
		float h = 1.02 - r * 0.085 + (l1 - 0.5) * 0.55 + (l2 - 0.5) * 0.22 - UV.y * 0.028;
		c = mix(ROUGE, ORANGE, smoothstep(0.34, 0.37, h));
		c = mix(c, JAUNE, smoothstep(0.66, 0.69, h));
		c = mix(c, vec3(1.0, 0.94, 0.70), smoothstep(0.90, 0.94, h));
	} else {
		vec2 p = mode == 0 ? pm.xz + vec2(TIME * 0.16, TIME * 0.09) : vec2(UV.x * 1.9, (UV.y - TIME * 2.6) * 0.42);
		float t = mode == 0 ? taille : 1.9;
		vec2 tord = vec2(doux(p * 0.34), doux(p.yx * 0.31 + 9.0)) - 0.5;
		float d = plaque((p + tord * 2.6) / t, 0.16, q) * t;
		float d2 = plaque((p + tord * 1.4) / t * 2.7 + 4.0, 0.22, q) * t / 2.7;
		float chaud = doux(p * 0.105 + 20.0 + TIME * 0.012);
		if (mode == 0) {
			chaud += 0.55 * (1.0 - smoothstep(bete.z * 0.55, bete.z, length(pm.xz - bete.xy)));
		}
		// là où il fait le plus chaud il n'y a plus de croûte, et ailleurs les fentes sont minces
		float large = mix(0.10, 1.75, smoothstep(0.30, 0.86, chaud)) * (mode == 0 ? 1.0 : 0.42);
		float feu = large - d;
		float fin = large * 0.30 - d2;
		float pixel = clamp(length(fwidth(pm)) * 0.9, 0.02, 0.6);
		c = CROUTE * (0.80 + 0.45 * step(0.5, h22(q + 3.0).x));
		c = mix(c, c * 1.9 + vec3(0.06, 0.005, 0.0), 1.0 - smoothstep(0.0, 0.35 + pixel, d - large));     // le bord de la plaque rougit
		c = mix(c, ROUGE, smoothstep(-pixel, pixel, max(feu, fin)));
		c = mix(c, ORANGE, smoothstep(-pixel, pixel, max(feu - 0.16, fin - 0.10)));
		c = mix(c, JAUNE, smoothstep(-pixel, pixel, feu - 0.62 - 0.25 * sin(TIME * 0.7 + p.x * 0.3)));
		if (mode == 1) {
			c = mix(ORANGE, c, 0.62);
			c = mix(c, JAUNE, 0.55 * smoothstep(0.30, 0.34, doux(vec2(UV.x * 2.7, (UV.y - TIME * 4.2) * 0.25)) - 0.30));
		}
	}
	ALBEDO = c * (0.96 + 0.04 * sin(TIME * 1.3 + pm.x * 0.05));
}
