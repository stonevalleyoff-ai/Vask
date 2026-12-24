shader_type spatial;
// Panneaux répétés tous les 4 m, projetés selon l'orientation : la grille donne la sensation de vitesse.
uniform vec3 couleur : source_color = vec3(0.25, 0.5, 0.5);
uniform vec3 joint : source_color = vec3(0.12, 0.28, 0.3);
uniform float rugosite : hint_range(0.0, 1.0) = 0.55;
uniform float metal : hint_range(0.0, 1.0) = 0.0;
uniform float usure : hint_range(0.0, 1.0) = 0.35;
uniform float lueur : hint_range(0.0, 2.0) = 0.0;
varying vec3 pm;
varying vec3 nm;

float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float bruit(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y);
}
void vertex() {
	pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	nm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment() {
	vec3 a = abs(nm);
	vec2 uv = a.y > a.x && a.y > a.z ? pm.xz : (a.x > a.z ? pm.zy : pm.xy);
	vec2 g = uv / 4.0;
	vec2 c = floor(g);
	vec2 f = fract(g);
	vec2 lw = fwidth(g) * 1.2 + 0.006;
	float l = max(1.0 - smoothstep(0.0, lw.x, min(f.x, 1.0 - f.x)), 1.0 - smoothstep(0.0, lw.y, min(f.y, 1.0 - f.y)));
	float demi = (1.0 - smoothstep(0.0, lw.y, abs(f.y - 0.5))) * 0.55;
	float n = bruit(uv * 0.9) * 0.6 + bruit(uv * 5.0) * 0.4;
	float raies = bruit(vec2(uv.x * 1.3, uv.y * 14.0));
	vec3 col = couleur * (0.82 + 0.22 * h2(c) + 0.25 * (n - 0.5));
	col = mix(col, col * 1.35 + 0.03, usure * smoothstep(0.66, 0.86, raies) * 0.6);
	col = mix(col, joint, clamp(l + demi, 0.0, 1.0));
	ALBEDO = col;
	ROUGHNESS = clamp(rugosite + (n - 0.5) * 0.35, 0.08, 1.0);
	METALLIC = metal;
	EMISSION = col * lueur;
}
