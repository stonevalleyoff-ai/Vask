shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// Une bouffée de vapeur, dessinée : deux tons, un bord net qui bourgeonne, et qui se troue en vieillissant.
uniform float age = 0.0;
uniform float graine = 0.0;

float h1(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float mou(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h1(i), h1(i + vec2(1.0, 0.0)), f.x), mix(h1(i + vec2(0.0, 1.0)), h1(i + vec2(1.0, 1.0)), f.x), f.y);
}

void fragment() {
	vec2 q = UV * 2.0 - 1.0;
	float n = mou(q * 2.2 + graine + vec2(0.0, age * 1.5)) * 0.65 + mou(q * 5.0 - graine) * 0.35;
	float d = 0.92 - length(q) + (n - 0.5) * 0.75 - age * age * 0.75;
	float e = 0.03 + fwidth(d);
	float a = smoothstep(0.0, e, d);
	vec3 c = mix(vec3(0.50, 0.53, 0.64), vec3(0.83, 0.84, 0.88), smoothstep(0.20, 0.20 + e, d + q.y * -0.12));
	ALBEDO = c;
	ALPHA = a * 0.62 * (1.0 - age * 0.6) * smoothstep(0.0, 0.06, age);
}
