shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// Une nappe de brume de la cité suspendue : de grandes taches à deux tons, au bord net, qui glissent à peine.
uniform vec3 clair = vec3(0.90, 0.95, 0.97);
uniform vec3 creux = vec3(0.66, 0.77, 0.84);
uniform float force = 0.6;
uniform float seuil = 0.46;         // plus c'est bas, plus la nappe est pleine
uniform float rayon = 32.0;
varying vec3 pm;

void vertex() {
	pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float h2(vec2 p) {
	return fract(sin(dot(p, vec2(12.71, 31.17))) * 4375.85);
}

float mou(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
	return mix(mix(h2(i), h2(i + vec2(1.0, 0.0)), f.x), mix(h2(i + vec2(0.0, 1.0)), h2(i + vec2(1.0, 1.0)), f.x), f.y);
}

void fragment() {
	// de grands rouleaux allongés, comme des nuages vus d'en haut
	vec2 u = vec2(pm.x * 0.050 + pm.z * 0.020, pm.z * 0.082 - pm.x * 0.018) + pm.y * 0.37;
	float n = mou(u + TIME * vec2(0.010, 0.006)) * 0.62 + mou(u * 2.3 - TIME * vec2(0.012, 0.004)) * 0.26 + mou(u * 5.1 + TIME * 0.008) * 0.12;
	float bord = 1.0 - smoothstep(0.80, 1.0, length(pm.xz) / rayon);
	float plein = smoothstep(seuil, seuil + 0.035, n) * 0.62 + smoothstep(seuil + 0.09, seuil + 0.125, n) * 0.38;
	// de tout près elle s'efface : on passe au travers sans voir de plan
	float d = length(VERTEX);
	float pres = smoothstep(1.5, 11.0, d);
	ALBEDO = mix(creux, clair, smoothstep(seuil + 0.09, seuil + 0.125, n));
	ALPHA = plein * bord * pres * force;
}
