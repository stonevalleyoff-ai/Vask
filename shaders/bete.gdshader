shader_type spatial;
render_mode cull_disabled;
// Peau, poil et verre des bêtes : des aplats, la lumière posée par paliers, un liseré du ciel sur le dessus.
// Le liseré sert à jouer : une bête sombre se détache toujours du verre noir ou d'une grotte.
uniform sampler2D couleur : source_color, filter_linear_mipmap;
uniform sampler2D orm : filter_linear_mipmap;
uniform bool points = false;                                    // vrai : la couleur est dans les points (le poil du Colosse)
uniform vec3 teinte : source_color = vec3(1.0);
uniform float lueur = 0.0;                                      // les yeux et les points lumineux
uniform vec3 lisere : source_color = vec3(0.62, 0.70, 0.80);
uniform float force_lisere = 0.30;
varying float verre;
varying float w;

float toon(float nl, float t) {
	return 0.44 * smoothstep(0.02, 0.07, nl + t) + 0.36 * smoothstep(0.36, 0.42, nl + t) + 0.20 * smoothstep(0.76, 0.82, nl + t);
}

void vertex() {
	w = sin(VERTEX.x * 9.0 + VERTEX.y * 7.0) * sin(VERTEX.z * 8.0 - VERTEX.y * 5.0) * 0.07;     // le bord de l'ombre tremble un peu, comme au pinceau
}

void fragment() {
	vec3 c = (points ? pow(COLOR.rgb, vec3(1.0 / 2.2)) : texture(couleur, UV).rgb) * teinte;
	verre = points ? 0.0 : 1.0 - smoothstep(0.24, 0.34, texture(orm, UV).g);
	ALBEDO = c;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
	float nv = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float haut = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y;
	float l = smoothstep(0.58, 0.64, 1.0 - nv + w * 0.6) * smoothstep(-0.15, 0.30, haut);
	EMISSION = c * lueur + lisere * (0.35 + c) * l * force_lisere * (1.0 + 0.6 * verre);
	// la chair à vif rougeoie toute seule
	EMISSION += c * 0.45 * smoothstep(0.42, 0.55, c.r - c.b) * smoothstep(0.78, 0.86, c.r) * step(c.g, c.r * 0.55);
}

void light() {
	DIFFUSE_LIGHT += toon(dot(NORMAL, LIGHT), w) * ATTENUATION * LIGHT_COLOR / PI;
	float r = max(dot(NORMAL, normalize(LIGHT + VIEW)), 0.0);
	SPECULAR_LIGHT += verre * (0.30 * smoothstep(0.90, 0.92, r) + 0.45 * smoothstep(0.975, 0.982, r)) * ATTENUATION * LIGHT_COLOR / PI;
}
