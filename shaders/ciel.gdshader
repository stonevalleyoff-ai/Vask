shader_type sky;
// Ciel d'Oumara : crépuscule permanent et étoile géante.
uniform vec3 haut : source_color = vec3(0.043, 0.169, 0.22);
uniform vec3 milieu : source_color = vec3(0.165, 0.392, 0.439);
uniform vec3 horizon : source_color = vec3(0.941, 0.659, 0.518);
uniform vec3 etoile : source_color = vec3(1.0, 0.95, 0.82);
uniform vec3 direction_etoile = vec3(-0.24, 0.2, -0.95);

float bruit(vec3 p) { return fract(sin(dot(floor(p), vec3(12.9, 78.2, 37.7))) * 43758.5); }

void sky() {
	float h = clamp(EYEDIR.y, -1.0, 1.0);
	vec3 c = mix(horizon, milieu, smoothstep(0.02, 0.42, h));
	c = mix(c, haut, smoothstep(0.35, 0.95, h));
	float s = step(0.9972, bruit(EYEDIR * 190.0)) * smoothstep(0.35, 0.7, h);
	c += s * 0.7;
	float a = acos(clamp(dot(EYEDIR, normalize(direction_etoile)), -1.0, 1.0));
	c = mix(c, etoile, 0.18 * (1.0 - smoothstep(0.262, 0.27, a)));
	c = mix(c, etoile, 0.32 * (1.0 - smoothstep(0.208, 0.215, a)));
	c = mix(c, etoile * 1.25, (1.0 - smoothstep(0.158, 0.163, a)));
	COLOR = c;
}
