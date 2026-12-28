shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// Derrière la carte : le jeu figé, noyé dans la nuit bleue de la visière.
uniform sampler2D jeu : filter_linear, repeat_disable;
uniform float ouvert = 1.0;
varying vec2 u;

void vertex() {
	u = VERTEX.xy + 0.5;
	POSITION = vec4(VERTEX.xy * 2.0, 0.5, 1.0);
}

void fragment() {
	vec2 q = u - vec2(0.5);
	vec3 g = texture(jeu, vec2(u.x, 1.0 - u.y)).rgb;
	float l = dot(g, vec3(0.3, 0.55, 0.15));
	vec3 nuit = mix(vec3(0.010, 0.030, 0.052), vec3(0.016, 0.070, 0.092), smoothstep(0.75, 0.0, length(q * vec2(1.0, 1.2))));
	vec3 c = nuit + mix(vec3(l), g, 0.4) * vec3(0.05, 0.10, 0.12);
	c *= 0.94 + 0.06 * step(0.5, fract(FRAGCOORD.y * 0.25));
	ALBEDO = mix(g, c, ouvert);
	ALPHA = 1.0;
}
