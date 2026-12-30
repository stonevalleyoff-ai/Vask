shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// Une eau qui court pour de bon, peinte en trois tons. uv.x : mètres dans le sens du courant, uv.y : de 0 à 1 en travers.
// t : son temps à elle, que le script arrête quand l'Ancre la fige. fige : 0 elle court, 1 elle est prise. COLOR.rgb : la lumière du lieu.
uniform float t = 0.0;
uniform float fige = 0.0;
uniform float alerte = 0.0;
uniform float larg = 8.0;
uniform float houle = 0.35;
uniform vec3 fond : source_color = vec3(0.10, 0.36, 0.47);
uniform vec3 moyen : source_color = vec3(0.24, 0.60, 0.68);
uniform vec3 clair : source_color = vec3(0.90, 0.97, 0.96);
uniform vec3 verre : source_color = vec3(0.62, 0.90, 0.88);

float h2(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float bruit(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y);
}

void vertex() {
	float y = UV.y * larg;
	VERTEX += NORMAL * houle * (bruit(vec2((UV.x - t) * 0.42, y * 0.8)) - 0.5) * 2.0;
}

void fragment() {
	float y = UV.y * larg;
	float x = UV.x - t;
	float a = bruit(vec2(x * 0.20, y * 1.5)) * 0.6 + bruit(vec2((UV.x - t * 1.25) * 0.42, y * 3.1 + 7.0)) * 0.4;
	float b = bruit(vec2((UV.x - t * 1.12) * 0.13, y * 0.75 + 3.0));
	vec3 c = mix(fond, moyen, smoothstep(0.42, 0.45, a));
	c = mix(c, clair, smoothstep(0.60, 0.63, a * 0.62 + b * 0.42));
	// prise : le même dessin, devenu verre, avec un liseré à chaque pli
	vec3 v = mix(verre * 0.72, verre, smoothstep(0.42, 0.45, a));
	v = mix(v, vec3(0.95, 1.0, 0.98), smoothstep(0.60, 0.63, a * 0.62 + b * 0.42));
	v += vec3(1.0, 0.80, 0.36) * 0.30 * (smoothstep(0.425, 0.435, a) - smoothstep(0.445, 0.46, a));
	c = mix(c, v, fige);
	c = mix(c, vec3(1.0, 0.36, 0.22), alerte * 0.45);
	ALBEDO = c * COLOR.rgb;
	// les bords s'effilochent
	float bord = min(UV.y, 1.0 - UV.y) * larg;
	if (bord < 0.55 * bruit(vec2(x * 0.5, UV.y * 4.0 + 11.0))) {
		discard;
	}
}
