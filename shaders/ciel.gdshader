shader_type sky;
// Ciel d'Oumara, peint : un crépuscule permanent en larges bandes, l'étoile géante et ses halos, de longs nuages étirés.
#include "res://shaders/surface.gdshaderinc"
uniform float bas = -0.12;           // jusqu'où le ciel descend sous l'horizon : plus bas quand on regarde le désert de très haut

float graine(vec3 p) { return fract(sin(dot(floor(p), vec3(12.9, 78.2, 37.7))) * 43758.5); }

void sky() {
	vec3 d = EYEDIR;
	float h = clamp(d.y, -1.0, 1.0);
	float az = atan(d.x, -d.z) * 0.1591549;
	float w = textureLod(grain, vec2(az * 3.0, h * 0.8), 1.5).r - 0.5;
	vec3 c = ciel_bandes(max(h, 0.0), w * 0.055);
	// étoiles : peu, de deux tailles
	vec3 q = d * 120.0;
	float s = step(0.9965, graine(q)) * (1.0 - smoothstep(0.18, 0.34, length(fract(q) - 0.5)));
	c += s * smoothstep(0.35, 0.62, h) * vec3(0.75, 0.85, 0.80);
	// l'étoile et ses halos
	float a = acos(clamp(dot(d, normalize(ETOILE)), -1.0, 1.0)) + w * 0.010;
	c = mix(c, C_ETOILE, 0.10 * (1.0 - smoothstep(0.330, 0.338, a)));
	c = mix(c, C_ETOILE, 0.18 * (1.0 - smoothstep(0.262, 0.268, a)));
	c = mix(c, C_ETOILE, 0.34 * (1.0 - smoothstep(0.208, 0.213, a)));
	float disque = 1.0 - smoothstep(0.158, 0.162, a);
	c = mix(c, vec3(1.0, 0.90, 0.68) * 1.15, disque);
	// nuages : des traits de pinceau couchés, éclairés par-dessous
	float n1 = textureLod(grain, vec2(az * 2.0 + 0.2, h * 5.5), 1.0).r;
	float n2 = textureLod(grain, vec2(az * 5.0, h * 14.0 + 0.4), 1.0).r;
	float nu = n1 * 0.7 + n2 * 0.3;
	float ou = smoothstep(0.015, 0.06, h) * (1.0 - smoothstep(0.20, 0.42, h));
	float nuage = smoothstep(0.565, 0.580, nu) * ou;
	vec3 cn = mix(vec3(0.62, 0.24, 0.16), vec3(0.20, 0.13, 0.17), smoothstep(0.05, 0.26, h));
	cn = mix(cn, cn * 1.7 + 0.03, smoothstep(0.60, 0.612, nu));
	c = mix(c, cn, nuage * 0.85);
	// sous l'horizon, pour les reflets et la brume
	c = mix(c, vec3(0.10, 0.06, 0.06), 1.0 - smoothstep(bas, 0.0, h));
	COLOR = c;
}
