shader_type sky;
// Ciel des Chutes suspendues, peint : plus clair que celui des dunes, l'étoile géante haute au nord, de longs nuages crème.
uniform sampler2D grain : repeat_enable, filter_linear_mipmap;
uniform vec3 ETOILE = vec3(0.1223, 0.8225, -0.5557);

float palier(float x, float n, float doux) {
	x *= n;
	return (floor(x) + smoothstep(0.5 - doux, 0.5 + doux, fract(x))) / n;
}

void sky() {
	vec3 d = EYEDIR;
	float h = clamp(d.y, -1.0, 1.0);
	float az = atan(d.x, -d.z) * 0.1591549;
	float w = textureLod(grain, vec2(az * 3.0, h * 0.8), 1.5).r - 0.5;
	float t = palier(clamp(max(h, 0.0) + w * 0.05, 0.0, 1.0), 8.0, 0.16);
	vec3 c = mix(vec3(0.95, 0.85, 0.68), vec3(0.64, 0.80, 0.80), smoothstep(0.0, 0.20, t));
	c = mix(c, vec3(0.30, 0.59, 0.72), smoothstep(0.14, 0.58, t));
	c = mix(c, vec3(0.13, 0.40, 0.60), smoothstep(0.50, 1.0, t));
	// l'étoile et ses halos
	float a = acos(clamp(dot(d, ETOILE), -1.0, 1.0)) + w * 0.010;
	vec3 e = vec3(1.0, 0.93, 0.74);
	c = mix(c, e, 0.12 * (1.0 - smoothstep(0.330, 0.338, a)));
	c = mix(c, e, 0.20 * (1.0 - smoothstep(0.262, 0.268, a)));
	c = mix(c, e, 0.36 * (1.0 - smoothstep(0.208, 0.213, a)));
	c = mix(c, vec3(1.0, 0.95, 0.80) * 1.12, 1.0 - smoothstep(0.158, 0.162, a));
	// nuages : des traits de pinceau couchés
	float n1 = textureLod(grain, vec2(az * 2.0 + 0.2, h * 4.0), 1.0).r;
	float n2 = textureLod(grain, vec2(az * 5.0, h * 11.0 + 0.4), 1.0).r;
	float nu = n1 * 0.7 + n2 * 0.3;
	float ou = smoothstep(0.03, 0.12, h) * (1.0 - smoothstep(0.45, 0.80, h));
	vec3 cn = mix(vec3(0.99, 0.93, 0.80), vec3(0.86, 0.90, 0.90), smoothstep(0.05, 0.5, h));
	c = mix(c, cn, smoothstep(0.575, 0.590, nu) * ou * 0.85);
	c = mix(c, cn * 1.04, smoothstep(0.615, 0.627, nu) * ou * 0.5);
	c = mix(c, vec3(0.62, 0.70, 0.70), 1.0 - smoothstep(-0.12, 0.0, h));
	COLOR = c;
}
