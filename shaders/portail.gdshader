shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, fog_disabled;
// L'ouverture d'un passage : la vue de l'autre côté, et l'iris de huit lames de pierre qui la découvre.
// Tant que l'autre passage manque, l'iris reste fermé sur une pupille de lumière.
uniform sampler2D vue : filter_linear, repeat_disable;
uniform vec3 teinte = vec3(1.0);
uniform float iris = 0.0;            // 0 : fermé, 1 : les lames sont toutes rentrées sous la couronne
uniform float lie = 0.0;
uniform vec2 taille = vec2(2.8, 2.5);
uniform vec2 centre = vec2(0.0, -0.15);
uniform float rayon = 1.4;
uniform vec2 coin = vec2(0.0);       // le morceau de fenêtre que montre l'image, depuis le bas à gauche
uniform vec2 part = vec2(1.0);

void fragment() {
	vec2 q = vec2(UV.x - 0.5, 0.5 - UV.y) * taille - centre;
	float r = length(q);
	if (r > rayon + 0.01) {
		discard;
	}
	// chaque lame est tout ce qui dépasse d'une droite ; les huit droites tournent en s'écartant
	float ap = iris * (rayon + 0.10);
	float tour = (1.0 - iris) * 2.1;
	float d = -1.0;                    // distance au bord de la lame qu'on voit
	float voisine = -1.0;
	vec2 n = vec2(1.0, 0.0);
	float trou = -10.0;
	if (iris < 0.999) {
		float avant = dot(q, vec2(cos(tour), sin(tour))) - ap;
		for (int i = 0; i < 8; i++) {
			float a = tour + float(i + 1) * 0.7853982;
			vec2 m = vec2(cos(a), sin(a));
			float suite = dot(q, m) - ap;
			trou = max(trou, suite);
			if (avant > 0.0 && suite <= 0.0) {
				d = avant;
				voisine = suite;
				n = vec2(cos(a - 0.7853982), sin(a - 0.7853982));
			}
			avant = suite;
		}
	}
	vec3 c;
	if (d > 0.0) {
		// la lame : pierre teintée, deux tons à bord net, un liseré clair, l'ombre de la lame d'au-dessus
		float jour = dot(n, normalize(vec2(-0.45, 0.9)));
		c = mix(vec3(0.10, 0.15, 0.25), teinte, 0.40 + 0.14 * step(-0.35, jour) + 0.14 * step(0.45, jour));
		c *= 1.0 - 0.38 * smoothstep(-0.13, -0.10, voisine);
		c *= 1.0 - 0.25 * smoothstep(0.018, 0.012, abs(d - 0.30));
		c = mix(c, mix(teinte, vec3(1.0), 0.45), smoothstep(0.045, 0.035, d));
	} else {
		vec3 fond = mix(teinte, vec3(1.0), 0.5) * (0.75 + 0.25 * sin(TIME * 3.0));
		c = mix(fond, texture(vue, vec2((UV.x - coin.x) / part.x, 1.0 - (1.0 - UV.y - coin.y) / part.y)).rgb, lie * smoothstep(0.02, 0.10, iris));
		float b = max(trou, r - rayon);
		c = mix(c, teinte, 0.8 * smoothstep(-0.07, 0.0, b) * smoothstep(-0.07, 0.0, b));
	}
	ALBEDO = c;
}
