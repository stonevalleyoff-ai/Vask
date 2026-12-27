shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, fog_disabled, shadows_disabled;
// L'anneau d'Oumara : des siècles d'épaves et de poussière. La maille est un carré, l'anneau est dessiné dedans.
uniform vec3 vers_etoile = vec3(-0.80, 0.58, 0.05);
uniform float planete = 0.46;
uniform float opacite = 1.0;
varying vec3 lo;
varying vec3 et;
float h1(float p) { return fract(sin(p * 127.1) * 43758.5453); }
float bruit(float p) { float i = floor(p); float f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(h1(i), h1(i + 1.0), f); }
float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
void vertex() { lo = VERTEX; et = normalize(inverse(mat3(MODEL_MATRIX)) * vers_etoile); }
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float a = atan(p.y, p.x);
	float d = 0.35 + 0.65 * bruit(r * 60.0) * (0.55 + 0.45 * bruit(r * 190.0 + 9.0));
	d *= 1.0 - 0.85 * (1.0 - smoothstep(0.0, 0.015, abs(r - 0.78)));
	float bord = smoothstep(0.58, 0.63, r) * (1.0 - smoothstep(0.93, 1.0, r));
	float grain = step(0.985, h2(floor(vec2(a * 260.0, r * 240.0))));
	// l'ombre de la planète sur l'anneau
	vec2 e = normalize(vec2(et.x, et.z));
	float long = dot(p, e);
	float ombre = 1.0 - 0.85 * step(long, 0.0) * (1.0 - smoothstep(planete - 0.05, planete, abs(dot(p, vec2(-e.y, e.x)))));
	vec3 c = mix(vec3(0.42, 0.30, 0.22), vec3(0.95, 0.78, 0.58), bruit(r * 34.0 + 3.0));
	ALBEDO = c * (0.75 + 1.1 * grain) * ombre;
	ALPHA = clamp(bord * (d * 0.62 + grain * 0.5), 0.0, 1.0) * opacite;
}
