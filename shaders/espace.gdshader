shader_type sky;
// Ciel de l'introduction : l'espace, puis le crépuscule d'Oumara quand on entre dans l'air (air de 0 à 1).
#include "res://shaders/surface.gdshaderinc"
uniform float air = 0.0;
uniform vec3 direction_etoile = vec3(-0.36, 0.20, -0.86);
uniform float penche = 0.0;

float h3(vec3 p) { return fract(sin(dot(p, vec3(12.9, 78.2, 37.7))) * 43758.5); }
float bruit(vec3 p) {
	vec3 i = floor(p); vec3 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y),
		mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z);
}
void sky() {
	vec3 d = EYEDIR;
	// espace : deux voiles de gaz et des étoiles de deux tailles
	float n = bruit(d * 2.6 + 3.0) * 0.6 + bruit(d * 6.3) * 0.3 + bruit(d * 14.0) * 0.1;
	vec3 e = mix(vec3(0.004, 0.012, 0.022), vec3(0.02, 0.10, 0.13), smoothstep(0.42, 0.78, n));
	e += vec3(0.20, 0.08, 0.04) * smoothstep(0.55, 0.9, bruit(d * 3.4 + 11.0)) * 0.55;
	vec3 q = floor(d * 230.0);
	float s = h3(q);
	e += vec3(1.0, 0.95, 0.85) * step(0.9983, s) * (0.35 + 0.65 * h3(q + 7.0));
	vec3 q2 = d * 90.0; vec3 c2 = floor(q2); float s2 = step(0.9986, h3(c2 + 3.0));
	e += vec3(0.8, 0.95, 1.0) * s2 * (1.0 - smoothstep(0.0, 0.5, length(fract(q2) - 0.5))) * 1.6;
	// air
	float y = d.y + 0.06;
	float az = atan(d.x, -d.z) * 0.1591549;
	float w = bruit(vec3(az * 26.0, d.y * 7.0, 3.0)) - 0.5;
	vec3 a = ciel_bandes(max(y, 0.0), w * 0.06);
	// les mêmes nuages qu'au sol : des traits de pinceau couchés, éclairés par-dessous
	float nu = bruit(vec3(az * 16.0, y * 30.0, 1.0)) * 0.7 + bruit(vec3(az * 44.0, y * 80.0, 5.0)) * 0.3;
	vec3 cn = mix(vec3(0.62, 0.24, 0.16), vec3(0.20, 0.13, 0.17), smoothstep(0.05, 0.26, y));
	cn = mix(cn, cn * 1.7 + 0.03, smoothstep(0.66, 0.68, nu));
	a = mix(a, cn, smoothstep(0.58, 0.60, nu) * smoothstep(0.015, 0.06, y) * (1.0 - smoothstep(0.22, 0.44, y)) * 0.85);
	vec3 c = mix(e, a, air);
	float g = acos(clamp(dot(d, normalize(direction_etoile)), -1.0, 1.0));
	vec3 et = vec3(1.0, 0.93, 0.78);
	// dans le vide : un disque franc et une couronne qui fond ; dans l'air : les anneaux que l'on connaît au sol
	vec3 et2 = normalize(direction_etoile);
	vec3 dv = d - et2 * dot(d, et2);
	float an = atan(dv.y, dv.x);
	float ray = 0.5 + 0.5 * sin(an * 9.0 + 1.3) * sin(an * 5.0 + 0.4);
	float r = max(g - 0.150, 0.0);
	vec3 vide = c + (vec3(1.0, 0.62, 0.32) * (0.55 * exp(-r * 9.0) + 0.20 * exp(-r * 2.6)) * (0.80 + 0.20 * ray) + et * 0.5 * exp(-r * 32.0));
	vec3 sol = c + et * 0.13 * exp(-g * 5.5);
	sol = mix(sol, et, 0.20 * (1.0 - smoothstep(0.262, 0.27, g)));
	sol = mix(sol, et, 0.34 * (1.0 - smoothstep(0.208, 0.215, g)));
	c = mix(vide, sol, air);
	c = mix(c, et * 1.3, (1.0 - smoothstep(0.156, 0.163, g)));
	COLOR = c;
}
