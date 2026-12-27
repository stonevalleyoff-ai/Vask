// Ce que partagent les matières de la surface : le ciel peint, son reflet dans l'obsidienne, la lumière posée par paliers.
uniform sampler2D grain : repeat_enable, filter_linear_mipmap;
uniform sampler2D facettes : repeat_enable, filter_linear_mipmap;

const vec3 ETOILE = vec3(-0.24, 0.2, -0.95);                 // direction de l'étoile géante
const vec3 C_HORIZON = vec3(0.830, 0.330, 0.190);
const vec3 C_BRUME = vec3(0.470, 0.290, 0.260);
const vec3 C_MILIEU = vec3(0.042, 0.185, 0.225);
const vec3 C_HAUT = vec3(0.010, 0.062, 0.100);
const vec3 C_ETOILE = vec3(1.0, 0.86, 0.60);

// de grandes taches aux bords souples, calculées : pas d'image, donc jamais de dents. Autour de 0,5
float tache(vec2 p) {
	p += 1.1 * vec2(sin(p.y * 0.83 + 1.3), sin(p.x * 0.71 + 4.1));
	float a = sin(p.x * 1.00 + p.y * 0.62) + sin(p.y * 1.27 - p.x * 0.45 + 2.0) + 0.6 * sin(p.x * 2.13 - p.y * 0.9 + 0.7) + 0.45 * sin(p.y * 2.9 + p.x * 1.7 + 5.0) + 0.25 * sin(p.x * 5.3 + p.y * 1.1);
	return 0.5 + a * 0.14;
}

float palier(float x, float n, float doux) {
	x *= n;
	return (floor(x) + smoothstep(0.5 - doux, 0.5 + doux, fract(x))) / n;
}

// le dégradé du ciel, en larges bandes ; w : tremblé du pinceau
vec3 ciel_bandes(float h, float w) {
	float t = palier(clamp(h + w, 0.0, 1.0), 9.0, 0.16);
	vec3 c = mix(C_HORIZON, C_BRUME, smoothstep(0.0, 0.16, t));
	c = mix(c, C_MILIEU, smoothstep(0.10, 0.42, t));
	return mix(c, C_HAUT, smoothstep(0.36, 0.95, t));
}

// ce que le verre noir renvoie : le ciel, et l'étoile en grand
vec3 reflet_ciel(vec3 d, float w) {
	vec3 c = ciel_bandes(max(d.y, 0.0), w);
	// un reflet n'est jamais aussi rouge que l'horizon : sinon on croirait voir de la lave
	c = mix(vec3(dot(c, vec3(0.30, 0.55, 0.15))) * vec3(0.84, 0.98, 1.16), c, 0.20) * smoothstep(-0.30, 0.02, d.y);
	float a = dot(d, normalize(ETOILE));
	c += C_ETOILE * (0.30 * smoothstep(0.90, 0.915, a) + 0.9 * smoothstep(0.972, 0.980, a));
	return c;
}

// l'éclat d'obsidienne : rend la couleur, et la normale penchée par les cassures
vec3 obsidienne(vec3 p, vec3 n, vec3 v, float e, float relief, inout vec3 nb) {
	vec3 a = abs(n);
	vec2 uv = a.y > 0.62 ? p.xz : (a.x > a.z ? p.zy : p.xy);
	vec3 t = a.y > 0.62 || a.x <= a.z ? vec3(1.0, 0.0, 0.0) : vec3(0.0, 0.0, 1.0);
	vec3 b = a.y > 0.62 ? vec3(0.0, 0.0, 1.0) : vec3(0.0, 1.0, 0.0);
	vec4 f = texture(facettes, uv * 0.046 * e);
	vec4 g = texture(facettes, uv.yx * 0.0125 * e + 0.37);
	vec2 q = ((f.rg - 0.5) * 1.5 + (g.rg - 0.5) * 1.1) * relief;
	nb = normalize(n - t * q.x - b * q.y);
	float nv = max(dot(nb, v), 0.0);
	float fr = 0.17 + 0.80 * pow(1.0 - nv, 3.0);
	vec3 r = reflet_ciel(reflect(-v, nb), (f.a - 0.5) * 0.10);
	vec3 c = vec3(0.0270, 0.0430, 0.0620) * (0.35 + 1.6 * f.a) + r * fr * (0.55 + 0.90 * f.a) * mix(vec3(0.92, 1.0, 1.10), vec3(1.06, 1.0, 0.94), g.a);
	// l'arête vive entre deux éclats, d'un seul côté : un reflet, pas un contour
	c += (0.030 + 0.20 * fr) * vec3(0.55, 0.80, 0.90) * (1.0 - smoothstep(0.02, 0.08, f.b)) * step(0.45, f.a);
	return c;
}

// lumière par paliers : pleine, demi, ombre
float toon(float nl, float w) {
	return 0.42 * smoothstep(0.02, 0.07, nl + w) + 0.36 * smoothstep(0.36, 0.42, nl + w) + 0.22 * smoothstep(0.74, 0.80, nl + w);
}
