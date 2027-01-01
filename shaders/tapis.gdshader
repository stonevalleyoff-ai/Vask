shader_type spatial;
render_mode unshaded, shadows_disabled;
// Le tapis du laminoir : des lames de fer qui avancent, une sur quatre marquée d'un chevron clair, pour qu'on lise le sens.
uniform float u = 0.0;
varying vec3 pl;
varying vec3 nl;

void vertex() {
	pl = VERTEX;
	nl = NORMAL;
}

void fragment() {
	float x = (pl.x - u) / 0.62;
	float i = floor(x);
	float f = fract(x);
	float h = fract(sin(i * 91.7) * 4375.5);
	float px = clamp(fwidth(x), 0.01, 0.5);
	vec3 c = mix(vec3(0.235, 0.215, 0.245), vec3(0.305, 0.270, 0.285), step(0.5, h));
	c *= 1.0 + 0.45 * (1.0 - smoothstep(0.06, 0.06 + px, f));
	c *= 1.0 - 0.75 * smoothstep(0.90 - px, 0.90, f);
	// la braise d'en dessous se voit entre les lames, sur les bords
	c += vec3(0.42, 0.13, 0.03) * smoothstep(1.1, 1.6, abs(pl.z));
	float v = abs(fract((pl.x - u + abs(pl.z) * 0.55) / 4.96) - 0.5) * 4.96;
	c = mix(c, vec3(0.62, 0.50, 0.38), (1.0 - smoothstep(0.16, 0.16 + px * 0.6, v)) * step(abs(pl.z), 1.05) * 0.75);
	ALBEDO = c * (nl.y > 0.5 ? 1.0 : 0.55);
}
