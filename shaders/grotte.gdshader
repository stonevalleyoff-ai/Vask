shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
// Roche des grottes. La lumière est calculée d'avance et rangée dans la couleur des points (racine, sur 4).
// a : verre du plafond, traversé par le jour. uv.x : veine dorée, qui s'allume avec l'énergie oumée.
uniform sampler2D grain : repeat_enable, filter_linear_mipmap;
uniform float energie : hint_range(0.0, 1.0) = 0.0;
uniform vec4 lueur = vec4(0.0, -999.0, 0.0, 0.0);
uniform vec3 lueur_teinte = vec3(1.0);
uniform float sombre : hint_range(0.0, 1.0) = 0.0;
uniform vec3 jour = vec3(1.0, 1.0, 0.66);
varying vec3 pm;
varying vec3 nm;

void vertex() {
	pm = VERTEX;
	nm = NORMAL;
}

void fragment() {
	vec3 a = pow(abs(nm), vec3(4.0));
	a /= a.x + a.y + a.z;
	vec3 g = texture(grain, pm.zy * 0.115).rgb * a.x + texture(grain, pm.xz * 0.115).rgb * a.y + texture(grain, pm.xy * 0.115).rgb * a.z;
	vec3 h = texture(grain, pm.zy * 0.031 + 0.3).rgb * a.x + texture(grain, pm.xz * 0.031 + 0.3).rgb * a.y + texture(grain, pm.xy * 0.031 + 0.3).rgb * a.z;
	vec3 k = texture(grain, pm.zy * vec2(0.42, 0.55)).rgb * a.x + texture(grain, pm.xz * 0.46).rgb * a.y + texture(grain, pm.xy * vec2(0.42, 0.55)).rgb * a.z;
	vec3 c = COLOR.rgb * COLOR.rgb * 4.0;
	float d = 0.22 + 0.55 * g.r + 0.35 * k.r + 0.50 * k.g + 0.30 * (h.r - 0.5);
	// strates et petites fêlures sur les parois, gravier au sol
	float paroi = 1.0 - a.y;
	d *= 1.0 + paroi * 0.16 * sin(pm.y * 3.1 + g.r * 7.0 + h.r * 9.0);
	d *= mix(1.0, smoothstep(0.0, 0.16, k.b), 0.26 * paroi) * mix(1.0, smoothstep(0.0, 0.10, g.b), 0.22 * paroi);
	d *= 1.0 + a.y * 0.30 * smoothstep(0.62, 0.80, k.g);
	c *= d;
	c += c * vec3(0.16, 0.02, -0.14) * (h.g - 0.5) * 2.0;
	// plafond de verre : des plaques claires séparées par des fêlures
	float f = smoothstep(0.03, 0.22, h.b) * (0.55 + 0.6 * g.r);
	c = mix(c, jour * vec3(0.36, 0.72, 0.60) * f * (0.6 + 0.7 * k.r) + c * 0.45, COLOR.a);
	float v = UV.x * smoothstep(0.35, 0.65, g.g);
	c = mix(c, vec3(0.55, 0.38, 0.12) * (0.25 + length(c)), v * 0.8);
	c += vec3(1.0, 0.72, 0.26) * v * energie * (1.3 + 0.7 * sin(TIME * 2.2 - pm.z * 0.25 + pm.x * 0.12));
	// la Tympane a soufflé la lumière
	c *= 1.0 - 0.95 * sombre;
	// éclair d'un tir : les parois proches s'allument
	vec3 vl = lueur.xyz - pm;
	float dl = length(vl);
	float al = max(0.0, 1.0 - dl / 11.0);
	c += (vec3(0.10) + normalize(c + 0.02 * (1.0 - 0.9 * sombre)) * 0.22) * d * lueur_teinte * lueur.w * al * al * (0.35 + 0.65 * max(0.0, dot(nm, vl / max(dl, 0.1))));
	ALBEDO = c;
}
