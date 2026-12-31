shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
// Le verre que souffle la bête : vert bouteille, lisse, avec une bande de reflet franche et un bord clair. Les couleurs viennent des sommets
// (outils/profondeurs_pieces.py), alpha du sommet = part de braise qui reste au pied. `souffle` : la forêt s'allume quand la bête respire, tout en bas.
uniform float souffle = 0.0;
uniform vec3 bord : source_color = vec3(0.62, 0.95, 0.80);
uniform vec3 braise : source_color = vec3(1.0, 0.42, 0.10);
varying vec3 pm;
varying vec3 nw;

void vertex() {
	pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	nw = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 n = normalize(nw);
	vec3 v = normalize(CAMERA_POSITION_WORLD - pm);
	float nv = clamp(dot(n, v), 0.0, 1.0);
	// le regard entre un peu dans la matière : le milieu est plus sombre, le bord s'éclaire
	float r = 1.0 - nv;
	vec3 c = COLOR.rgb * mix(0.62, 1.0, smoothstep(0.30, 0.42, r));
	// deux bandes de reflet, de chaque côté, comme sur une bouteille
	vec3 d = normalize(cross(v, vec3(0.0, 1.0, 0.0)));
	float x = dot(n, d) + 0.05 * sin(pm.y * 1.7);
	float b = smoothstep(0.34, 0.37, x) * (1.0 - smoothstep(0.47, 0.50, x)) + 0.7 * smoothstep(-0.63, -0.60, x) * (1.0 - smoothstep(-0.56, -0.53, x));
	float dessus = smoothstep(0.45, 0.60, n.y);
	c = mix(c, bord * 0.62, b * 0.55 * (1.0 - dessus));
	c = mix(c, COLOR.rgb * 1.35 + 0.03, dessus * 0.6);
	ALBEDO = c;
	float a = COLOR.a;
	vec3 e = bord * smoothstep(0.70, 0.78, r) * 0.16 * (1.0 - dessus);
	e += COLOR.rgb * 0.22;
	// quand la bête souffle, la braise monte dans les troncs, par anneaux, et s'essouffle avec la hauteur
	float h = exp(-max(pm.y, 0.0) / 7.0) * step(-3.0, pm.y);
	float anneaux = smoothstep(0.55, 0.62, 0.5 + 0.5 * sin(pm.y * 2.4 - TIME * 4.0 + pm.x * 0.6)) * souffle * h;
	float f = a * (1.0 + 0.5 * souffle) + 0.10 * sin(pm.y * 3.0 + pm.x * 2.0);
	e += braise * max(smoothstep(0.42, 0.62, f) * (0.26 + 0.5 * souffle), anneaux * 0.75 * (1.0 - dessus));
	EMISSION = e;
	ROUGHNESS = 0.6;
}

// la lumière par paliers, comme sur le reste du jeu
void light() {
	float d = clamp(dot(NORMAL, LIGHT), 0.0, 1.0) * ATTENUATION;
	float p = 0.25 * smoothstep(0.02, 0.05, d) + 0.35 * smoothstep(0.20, 0.25, d) + 0.40 * smoothstep(0.52, 0.58, d);
	DIFFUSE_LIGHT += p * LIGHT_COLOR / PI;
}
