shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
// La mer de nuages des Nids : de gros rouleaux peints en trois tons, qui se gonflent à peine. Au loin elle rejoint la couleur du ciel.
uniform vec3 clair = vec3(1.0, 0.965, 0.89);
uniform vec3 moyen = vec3(0.84, 0.86, 0.88);
uniform vec3 creux = vec3(0.60, 0.68, 0.79);
uniform vec3 horizon = vec3(0.95, 0.865, 0.71);
uniform vec3 etoile = vec3(0.67, 0.72, -0.17);
varying vec3 pm;
varying vec3 nm;
varying float h;

vec2 h22(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
	q += dot(q, q.yzx + 33.33);
	return fract((q.xx + q.yz) * q.zy);
}

// des bosses rondes, serrées les unes contre les autres : la plus haute l'emporte
float bosses(vec2 p, float t) {
	vec2 i = floor(p);
	float m = 0.0;
	for (int x = -1; x <= 1; x++) {
		for (int y = -1; y <= 1; y++) {
			vec2 c = i + vec2(float(x), float(y));
			vec2 k = h22(c);
			vec2 d = p - c - 0.5 - 0.42 * (k - 0.5) - 0.10 * vec2(sin(t + k.x * 6.0), cos(t * 0.8 + k.y * 6.0));
			float r = 0.62 + 0.40 * k.y;
			m = max(m, sqrt(max(0.0, r * r - dot(d, d))));
		}
	}
	return m;
}

float relief(vec2 p) {
	vec2 g = vec2(TIME * 0.10, TIME * 0.05);
	return bosses((p + g) * vec2(0.052, 0.066), TIME * 0.10) * 5.2 + bosses((p + g * 1.6) * 0.135 + 7.0, TIME * 0.16) * 1.9 - 4.6;
}

void vertex() {
	vec3 p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float loin = length(p.xz);
	h = relief(p.xz);
	float e = 1.1 + loin * 0.012;
	nm = normalize(vec3(h - relief(p.xz + vec2(e, 0.0)), e, h - relief(p.xz + vec2(0.0, e))));
	VERTEX.y += h * (1.0 - 0.5 * smoothstep(120.0, 380.0, loin));
	pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec3 n = normalize(nm);
	float l = dot(n, normalize(etoile)) * 0.95 + h * 0.050 - 0.06;
	vec3 c = mix(creux, moyen, smoothstep(0.34, 0.42, l));
	c = mix(c, clair, smoothstep(0.66, 0.72, l));
	float d = length(pm.xz - CAMERA_POSITION_WORLD.xz);
	c = mix(c, horizon, smoothstep(60.0, 330.0, d) * 0.92);
	ALBEDO = c;
}
