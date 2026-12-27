shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, fog_disabled;
// La fenêtre d'un portail : la vue de l'autre côté, un iris qui s'ouvre, un bord de lumière.
// Tant que l'autre portail manque, des cercles oumés tournent sur un fond sombre.
uniform sampler2D vue : filter_linear, repeat_disable;
uniform vec3 teinte = vec3(1.0);
uniform float ouverture = 1.0;
uniform float lie = 0.0;
uniform float rapport = 0.74;
uniform vec2 coin = vec2(0.0);       // le morceau de fenêtre que montre l'image, depuis le bas à gauche
uniform vec2 part = vec2(1.0);

void fragment() {
	vec2 p = (UV - 0.5) * 2.0;
	float r = pow(pow(abs(p.x), 3.2) + pow(abs(p.y), 3.2), 1.0 / 3.2);
	float a = atan(p.y, p.x);
	// l'iris : huit pétales qui se retirent
	float o = ouverture * (1.0 - 0.30 * (1.0 - ouverture) * (0.5 + 0.5 * cos(a * 8.0 + ouverture * 5.0)));
	if (r > o) {
		discard;
	}
	vec2 q = vec2(p.x * rapport, p.y);
	float l = length(q);
	float t = a + TIME * 0.5;
	float g = smoothstep(0.02, 0.0, abs(l - 0.62) - 0.012) + smoothstep(0.02, 0.0, abs(l - 0.36) - 0.010) * step(0.0, sin(t * 3.0)) + smoothstep(0.03, 0.0, abs(l - 0.14) - 0.02);
	g += smoothstep(0.02, 0.0, abs(l - 0.49) - 0.03) * step(0.86, sin(t * 8.0 - TIME * 1.5));
	vec3 fond = mix(vec3(0.05, 0.07, 0.14), teinte * 0.35, smoothstep(0.2, 1.0, r)) + teinte * g * 0.8;
	vec3 c = mix(fond, texture(vue, vec2((UV.x - coin.x) / part.x, 1.0 - (1.0 - UV.y - coin.y) / part.y)).rgb, lie);
	float bord = smoothstep(o - 0.12, o, r);
	c = mix(c, teinte, bord * bord * 0.9);
	ALBEDO = mix(c, teinte * 0.4 + 0.6, smoothstep(o - 0.028, o - 0.012, r) * 0.7);
}
