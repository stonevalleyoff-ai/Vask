shader_type spatial;
render_mode fog_disabled;
// Les dunes, vues d'en haut pendant la chute : elles défilent sans fin (avance, en mètres).
uniform float avance = 0.0;
uniform vec3 brume : source_color = vec3(0.60, 0.36, 0.30);
varying vec2 pm;
varying float recul;
float h2(vec2 p) { p = mod(p, 512.0); return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float bruit(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y);
}
float dune(vec2 p) {
	float a = bruit(p * 0.011 + bruit(p * 0.006) * 1.5);
	return a * 34.0 + abs(bruit(p * 0.035 + 4.0) - 0.5) * -13.0 + bruit(p * 0.12) * 2.2;
}
void vertex() {
	pm = VERTEX.xz - vec2(0.0, avance);
	VERTEX.y += dune(pm);
	float e = 2.0;
	NORMAL = normalize(vec3(dune(pm - vec2(e, 0.0)) - dune(pm + vec2(e, 0.0)), 2.0 * e, dune(pm - vec2(0.0, e)) - dune(pm + vec2(0.0, e))));
	recul = length(VERTEX.xz);
}
void fragment() {
	float t1 = bruit(pm * 0.020 + 7.0);
	float t2 = bruit(pm * 0.11) * 0.6 + bruit(pm * 0.45) * 0.4;
	vec3 nw = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec3 v = normalize((INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz);
	// de grands éclats d'obsidienne, chacun penché à sa façon
	vec2 p = pm * 0.060 + 0.5 * vec2(bruit(pm * 0.05), bruit(pm * 0.05 + 9.0));
	vec2 q = floor(p);
	vec2 f = fract(p);
	vec3 nb = normalize(nw + 0.34 * vec3(h2(q) - 0.5, 0.0, h2(q + 31.0) - 0.5));
	vec3 r = reflect(-v, nb);
	float fr = 0.10 + 0.75 * pow(1.0 - clamp(dot(nb, v), 0.0, 1.0), 3.0);
	float pal = floor(clamp(r.y, 0.0, 1.0) * 5.0) / 5.0;
	vec3 ciel = mix(vec3(0.46, 0.42, 0.46), vec3(0.10, 0.26, 0.32), pal);
	vec3 g = vec3(0.022, 0.034, 0.050) * (0.6 + 1.2 * h2(q + 5.0)) + ciel * fr;
	g += vec3(0.10, 0.18, 0.20) * (1.0 - smoothstep(0.02, 0.05, min(f.x, f.y))) * fr;
	vec3 s = mix(vec3(0.30, 0.205, 0.145), vec3(0.44, 0.315, 0.22), step(0.52, t2));
	s *= 1.0 - 0.20 * smoothstep(0.70, 0.76, sin(pm.x * 0.6 + pm.y * 0.3 + t2 * 9.0) * 0.5 + 0.5);
	float sable = smoothstep(0.50, 0.515, t1 * 0.75 + t2 * 0.25 - (1.0 - nw.y) * 0.5);
	float loin = smoothstep(330.0, 800.0, recul);
	ALBEDO = mix(s * sable, vec3(0.0), loin);
	EMISSION = mix(g * (1.0 - sable), brume, loin);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
