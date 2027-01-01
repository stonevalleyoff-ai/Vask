shader_type spatial;
render_mode unshaded, shadows_disabled;
// Un lingot qui sort du four : orange, un cœur jaune, et des bords qui noircissent déjà.
varying vec3 pl;
varying vec3 nl;

void vertex() {
	pl = VERTEX;
	nl = NORMAL;
}

void fragment() {
	float t = sin(pl.x * 5.0 + pl.z * 3.1 + TIME * 0.6) + sin(pl.z * 6.7 - pl.y * 4.0 - TIME * 0.4);
	float e = min(0.45 - abs(pl.x), 0.31 - abs(pl.y));
	vec3 c = mix(vec3(0.985, 0.365, 0.060), vec3(1.0, 0.775, 0.330), smoothstep(0.45, 0.55, t));
	c = mix(c, vec3(0.70, 0.105, 0.040), smoothstep(-0.9, -1.0, t));
	ALBEDO = c * (0.82 + 0.18 * nl.y);
}
