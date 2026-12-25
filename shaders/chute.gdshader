shader_type spatial;
render_mode fog_disabled;
// Les dunes, vues d'en haut pendant la chute : elles défilent sans fin (avance, en mètres).
uniform float avance = 0.0;
uniform vec3 brume : source_color = vec3(0.90, 0.62, 0.48);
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
	float n = bruit(pm * 0.11) * 0.6 + bruit(pm * 0.45) * 0.4;
	vec3 nw = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz;
	float v = clamp(smoothstep(0.45, 0.62, bruit(pm * 0.02 + 7.0) * 0.75 + n * 0.25) + smoothstep(0.10, 0.3, 1.0 - nw.y), 0.0, 1.0);
	vec3 s = mix(vec3(0.62, 0.32, 0.15), vec3(0.93, 0.62, 0.34), clamp(n + 0.16 * sin(pm.x * 0.6 + n * 9.0), 0.0, 1.0));
	float bande = smoothstep(0.42, 0.5, abs(fract(pm.y * 0.03 + n * 0.7) - 0.5));
	vec3 g = mix(vec3(0.05, 0.27, 0.30), vec3(0.34, 0.80, 0.70), clamp(n * 0.7 + bande * 0.4, 0.0, 1.0));
	float loin = smoothstep(330.0, 800.0, recul);
	ALBEDO = mix(mix(s, g, v), vec3(0.0), loin);
	EMISSION = brume * loin;
	ROUGHNESS = mix(0.95, 0.25, v);
	SPECULAR = mix(0.5, 0.0, loin);
}
