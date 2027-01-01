shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled, skip_vertex_transform;
// Les flammèches qui montent du lac de braise, en tournant dans l'air chaud, et s'éteignent avant le plafond.
// INSTANCE_CUSTOM : quatre nombres au hasard, de 0 à 1.
uniform vec3 boite = vec3(96.0, 52.0, 96.0);
uniform float force = 1.0;
varying vec3 feu;

void vertex() {
	vec4 h = INSTANCE_CUSTOM;
	float t = fract(h.y + TIME * (0.020 + 0.035 * h.w));
	vec3 p = vec3((h.x - 0.5) * boite.x, t * boite.y, (h.z - 0.5) * boite.z);
	p.x += sin(TIME * (0.4 + h.w * 0.5) + h.x * 50.0) * (0.6 + 2.2 * t) + 3.0 * sin(t * 5.0 + h.z * 20.0);
	p.z += cos(TIME * (0.35 + h.w * 0.4) + h.z * 50.0) * (0.6 + 2.2 * t);
	vec4 v = VIEW_MATRIX * MODEL_MATRIX * vec4(p, 1.0);
	float e = smoothstep(0.0, 0.04, t) * (1.0 - smoothstep(0.35 + 0.5 * h.w, 1.0, t)) * (0.55 + 0.45 * sin(TIME * (3.0 + 5.0 * h.w) + h.x * 90.0));
	feu = mix(vec3(0.95, 0.16, 0.03), vec3(1.0, 0.62, 0.20), (1.0 - t) * h.w + 0.25) * e * force;
	float r = 0.045 + 0.10 * h.w * h.w;
	float m = -v.z * 0.0017;
	feu *= min(1.0, r * r / (m * m + 1e-6));
	v.xy += VERTEX.xy * max(r, m) * vec2(0.8, 1.35);
	VERTEX = v.xyz;
	NORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	vec2 q = abs(UV * 2.0 - 1.0);
	ALBEDO = feu * smoothstep(1.0, 0.55, q.x + q.y);
}
