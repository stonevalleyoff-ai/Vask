shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// Ce qu'on devine du grand hall du temple, depuis les dunes, quand la porte est ouverte : l'allée bleue, deux rangées de lampes, le couloir du fond.
void fragment() {
	vec2 u = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y);
	float horizon = 0.36;
	vec3 c = mix(vec3(0.10, 0.075, 0.07), vec3(0.23, 0.165, 0.13), smoothstep(1.0, 0.2, u.y));
	if (u.y < horizon) {
		// le sol fuit vers le fond
		float d = (horizon - u.y) / horizon;
		float x = u.x / max(d, 0.05);
		c = mix(vec3(0.20, 0.15, 0.13), vec3(0.42, 0.33, 0.25), d);
		c = mix(c, mix(vec3(0.06, 0.09, 0.17), vec3(0.09, 0.17, 0.32), d), step(abs(x), 0.62));
		c = mix(c, vec3(0.72, 0.50, 0.20) * (0.4 + 0.6 * d), step(abs(abs(x) - 0.66), 0.035));
	}
	// des colonnes, de plus en plus petites
	for (int i = 0; i < 3; i++) {
		float k = pow(0.58, float(i));
		float a = smoothstep(0.012, 0.0, abs(abs(u.x) - 0.86 * k) - 0.085 * k);
		c = mix(c, vec3(0.36, 0.28, 0.22) * (0.55 + 0.45 * k) * (0.75 + 0.5 * step(abs(u.x), 0.86 * k)), a * step(horizon - 0.33 * k, u.y));
		float l = length(vec2(abs(u.x) - 0.64 * k, (u.y - horizon + 0.10 * k) * 1.05)) / k;
		c = mix(c, vec3(0.42, 0.95, 0.85), smoothstep(0.036, 0.030, l));
		c += vec3(0.10, 0.22, 0.20) * exp(-l * 9.0);
	}
	float porte = step(abs(u.x), 0.075) * step(u.y, horizon + 0.10) * step(horizon - 0.02, u.y);
	c = mix(c, vec3(0.95, 0.70, 0.40), porte);
	ALBEDO = c * (0.75 + 0.35 * smoothstep(0.55, 0.0, u.y));
}
