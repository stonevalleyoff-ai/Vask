shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled, skip_vertex_transform;
// Grains de poussière. Dans un rai : ils montent et tournent dans le cylindre. Dans le faisceau : ils flottent autour de Soren.
// INSTANCE_CUSTOM : quatre nombres au hasard, de 0 à 1.
#include "res://shaders/sous_sol.gdshaderinc"
uniform bool autour = false;
uniform vec3 teinte = vec3(1.0, 0.95, 0.7);
uniform float rayon = 4.0;
uniform float hauteur = 20.0;
uniform float force = 1.0;
varying float eclat;

void vertex() {
	vec4 h = INSTANCE_CUSTOM;
	vec3 p;
	if (autour) {
		vec3 boite = vec3(11.0, 7.0, 11.0);
		vec3 g = h.xyz * boite + vec3(sin(TIME * 0.21 + h.w * 40.0), TIME * 0.045 + 0.5 * sin(TIME * 0.17 + h.x * 30.0), cos(TIME * 0.19 + h.y * 40.0)) * vec3(0.7, 1.0, 0.7);
		vec3 o = lampe.xyz + lampe_z.xyz * 4.2;
		p = o + mod(g - o, boite) - boite * 0.5;
		float l = distance(p, lampe.xyz);
		eclat = faisceau(p) * smoothstep(0.7, 1.8, l) * (1.0 - smoothstep(4.0, 9.0, l)) * 0.22;
	} else {
		float a = h.x * 6.283 + TIME * (0.03 + 0.05 * h.w);
		float r = sqrt(h.y) * rayon;
		float y = fract(h.z + TIME * (0.004 + 0.006 * h.w));
		p = (MODEL_MATRIX * vec4(cos(a) * r + 0.4 * sin(TIME * 0.3 + h.w * 50.0), (y - 0.5) * hauteur, sin(a) * r, 1.0)).xyz;
		eclat = force * smoothstep(0.0, 0.08, y) * (1.0 - smoothstep(0.6, 1.0, y)) * (0.35 + 0.65 * smoothstep(0.2, 1.0, sin(TIME * (0.5 + h.w) + h.x * 60.0)));
	}
	vec4 v = VIEW_MATRIX * vec4(p, 1.0);
	// jamais plus fin qu'un point de l'écran, mais alors plus pâle
	float t = (autour ? 0.010 : 0.030) * (0.6 + 0.9 * h.w);
	float m = -v.z * 0.0016;
	eclat *= min(1.0, t * t / (m * m + 1e-6));
	v.xy += VERTEX.xy * max(t, m);
	VERTEX = v.xyz;
	NORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	vec2 q = UV * 2.0 - 1.0;
	ALBEDO = teinte * eclat * max(0.0, 1.0 - dot(q, q));
}
