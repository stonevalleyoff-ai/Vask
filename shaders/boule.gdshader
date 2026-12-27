shader_type spatial;
render_mode unshaded, blend_add, cull_back, depth_draw_never, shadows_disabled, fog_disabled;
// Boule de plasma : la surface bouillonne, des filaments courent dessus, le cœur est blanc.
uniform vec3 teinte = vec3(1.0, 0.76, 0.30);
uniform float force = 1.0;
uniform float bouillon = 0.22;
varying vec3 n0;

float al(vec3 q) { return fract(sin(dot(q, vec3(12.9898, 78.233, 37.719))) * 43758.5453); }
float br(vec3 q) {
	vec3 i = floor(q); vec3 f = fract(q); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(al(i), al(i + vec3(1, 0, 0)), f.x), mix(al(i + vec3(0, 1, 0)), al(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(al(i + vec3(0, 0, 1)), al(i + vec3(1, 0, 1)), f.x), mix(al(i + vec3(0, 1, 1)), al(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

void vertex() {
	n0 = NORMAL;
	VERTEX += NORMAL * (br(NORMAL * 2.6 + TIME * 5.5) - 0.42) * bouillon;
}

void fragment() {
	float r = clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0);
	float a = br(n0 * 4.5 + vec3(0.0, TIME * 3.5, TIME * 1.7));
	float fil = (1.0 - smoothstep(0.0, 0.10, abs(a - 0.5))) * (1.0 - r * 0.6);
	ALBEDO = (teinte * (0.30 + 0.80 * pow(max(1.0 - r, 0.0001), 1.4) + fil * 1.6 + 0.5 * a) + mix(teinte, vec3(1.0), 0.6) * pow(max(r, 0.0001), 7.0) * 1.1) * force;
}
