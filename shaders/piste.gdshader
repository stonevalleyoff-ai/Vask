shader_type spatial;
// Piste de verre : des filets clairs dans le sens de la marche et des bandes en travers, pour sentir la vitesse.
render_mode cull_disabled;
uniform vec3 creux : source_color = vec3(0.10, 0.36, 0.38);
uniform vec3 clair : source_color = vec3(0.45, 0.86, 0.78);
float h1(float x) { return fract(sin(x * 91.7) * 4375.5); }
void fragment() {
	float u = UV.x * 2.0 - 1.0;
	float bande = smoothstep(0.90, 0.97, fract(UV.y));
	float x = UV.x * 22.0;
	float filet = smoothstep(0.80, 0.98, h1(floor(x))) * smoothstep(0.5, 0.2, abs(fract(x) - 0.5));
	float bord = smoothstep(0.93, 0.97, abs(u));
	vec3 c = mix(creux, clair, 0.18 + 0.42 * abs(u) * abs(u) + filet * 0.35 + bande * 0.3);
	c = mix(c, vec3(0.94, 0.81, 0.30), bord);
	ALBEDO = c;
	ROUGHNESS = 0.16;
	EMISSION = c * 0.10;
	if (!FRONT_FACING) { NORMAL = -NORMAL; }
}
