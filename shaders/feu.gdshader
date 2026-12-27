shader_type canvas_item;
// Le feu de la rentrée dans l'air : des langues de plasma remontent les bords de la verrière.
uniform float force = 0.0;
uniform float t = 0.0;
uniform float gel = 0.0;
uniform vec4 fissures[6];
uniform int nb_fissures = 0;
float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float bruit(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y);
}
void fragment() {
	vec2 c = UV - vec2(0.5, 0.46);
	c.x *= 1.35;
	float r = length(c);
	float a = atan(c.y, c.x);
	// les flammes partent du centre et filent vers les bords
	float l = bruit(vec2(a * 5.0 + 20.0, r * 3.2 - t * 6.5)) * 0.55 + bruit(vec2(a * 13.0 + 50.0, r * 7.0 - t * 11.0)) * 0.45;
	float f = smoothstep(0.24, 0.82, r + (l - 0.5) * 0.62) * force;
	vec3 col = mix(vec3(1.0, 0.30, 0.08), vec3(1.0, 0.82, 0.48), smoothstep(0.35, 0.95, l * f * 1.5));
	COLOR = vec4(col, clamp(f * (0.35 + 0.75 * l), 0.0, 0.92));
	// temps figé : un voile froid, plus dense au bord
	float g = gel * (0.16 + 0.55 * smoothstep(0.25, 0.85, r) * (0.7 + 0.3 * bruit(c * 9.0)));
	// (la couleur d'abord : sans feu, seul le givre compte)
	COLOR.rgb = mix(COLOR.rgb, vec3(0.50, 0.93, 0.95), g / max(g + COLOR.a, 0.001));
	COLOR.a = max(COLOR.a, g);
	// verrière fendue
	for (int i = 0; i < nb_fissures; i++) {
		vec2 q = (UV - fissures[i].xy) * vec2(1.78, 1.0);
		float d = length(q);
		float b = atan(q.y, q.x) + (bruit(q * 26.0 + float(i) * 7.0) - 0.5) * 0.16;
		float k = 7.0 + float(i % 3) * 2.0;
		float ray = abs(fract(b / 6.2832 * k + h2(vec2(float(i), 3.0))) - 0.5) / k * 6.2832 * d;
		float rond = abs(fract(d / fissures[i].z * 3.0 + bruit(vec2(floor(b / 6.2832 * k) * 3.7, float(i))) * 0.9) - 0.5) * fissures[i].z / 3.0;
		float lr = fissures[i].z * (0.35 + 0.65 * h2(vec2(floor(b / 6.2832 * k + h2(vec2(float(i), 3.0))), float(i))));
		float t1 = (1.0 - smoothstep(0.0008, 0.0024, ray)) * step(d, lr);
		float t2 = (1.0 - smoothstep(0.0004, 0.0016, rond)) * step(d, fissures[i].z * 0.62) * step(0.5, h2(floor(vec2(b * k * 0.16, d / fissures[i].z * 3.0))));
		float m = max(t1, t2) * (1.0 - d / fissures[i].z * 0.55);
		COLOR = mix(COLOR, vec4(0.92, 0.98, 1.0, 1.0), m * 0.75);
		COLOR.a = max(COLOR.a, m * 0.75);
	}
}
