shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never, shadows_disabled, fog_disabled;
// Le signe d'un terminal oumé : cercles emboîtés, graduations qui tournent, et un arc qui se remplit.
uniform float part = 0.0;
uniform float presence = 1.0;

float trait(float d, float e) {
	return 1.0 - smoothstep(e, e + 0.012, abs(d));
}

void fragment() {
	vec2 p = (UV - 0.5) * 2.0;
	float l = length(p);
	float a = atan(p.x, -p.y);
	float t = TIME * 0.35;
	vec3 or_ = vec3(1.0, 0.76, 0.36);
	vec3 turq = vec3(0.40, 0.95, 0.88);
	float g = trait(l - 0.52, 0.012) + trait(l - 0.30, 0.010) * step(-0.2, sin((a + t) * 3.0)) + trait(l - 0.13, 0.035);
	float grad = trait(l - 0.42, 0.035) * step(0.80, sin((a - t) * 14.0));
	float arc = trait(l - 0.80, 0.055) * step(a / 6.28318 + 0.5, part);
	float rail = trait(l - 0.80, 0.008);
	vec3 c = turq * (g + grad * 0.8) + or_ * (arc * 1.2 + rail);
	ALBEDO = c;
	ALPHA = clamp(g * 0.9 + grad * 0.7 + arc + rail * 0.6, 0.0, 1.0) * presence;
}
