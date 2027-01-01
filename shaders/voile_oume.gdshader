shader_type spatial;
render_mode cull_disabled, depth_draw_always, diffuse_toon, specular_disabled, shadows_disabled;
// Le grand voile de cérémonie des Oumé : un tissu qui flotte, et qui sait ne plus se laisser voir.
uniform float apparition = 1.0;      // 1 : du tissu. 0 : de l'air qui tremble.
uniform float dore = 0.0;            // la Mémoire le montre, cousu de lumière
uniform float blesse = 0.0;
uniform vec3 traine = vec3(0.0);     // vers où le tissu traîne, dans le repère du voile
uniform float gonfle = 0.0;
varying float haut;
varying vec3 c;

void vertex() {
	haut = clamp(VERTEX.y / 2.0, 0.0, 1.0);
	float k = (1.0 - haut) * (1.0 - haut);
	float a = atan(VERTEX.x, VERTEX.z);
	VERTEX.xz *= 1.0 + gonfle * k * 0.7;
	VERTEX.xz += normalize(VERTEX.xz + vec2(0.001)) * k * (0.07 * sin(TIME * 4.1 + a * 3.0 + VERTEX.y * 5.0) + 0.04 * sin(TIME * 6.7 - a * 5.0));
	VERTEX += traine * (1.0 - haut) * (0.8 + 0.2 * sin(TIME * 9.0 + a * 2.0));
	c = COLOR.rgb;
}

void fragment() {
	vec3 n = normalize(FRONT_FACING ? NORMAL : -NORMAL);
	float b = 1.0 - abs(dot(n, normalize(VIEW)));
	float fils = step(0.86, fract(haut * 9.0 - TIME * 0.5)) * 0.5;
	vec3 t = FRONT_FACING ? c : c * 0.42;
	t = mix(t, vec3(1.0, 0.45, 0.3), blesse * 0.7);
	t = mix(t, vec3(1.0, 0.86, 0.48), dore * (0.45 + 0.4 * b + fils));
	ALBEDO = t;
	// le tissu garde un peu de lumière à lui : on doit le lire de nuit
	EMISSION = t * (0.34 + 0.5 * dore) * (0.55 + 0.45 * smoothstep(0.75, 0.3, b));
	float fond = 0.05 + 0.30 * smoothstep(0.55, 0.95, b) * (0.6 + 0.4 * sin(TIME * 5.0 + haut * 14.0));
	ALPHA = clamp(mix(fond, 1.0, apparition) + dore * 0.4, 0.0, 1.0);
}

void light() {
	float d = dot(NORMAL, LIGHT);
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * (smoothstep(-0.05, 0.05, d) * 0.55 + smoothstep(0.45, 0.55, d) * 0.45) / PI;
}
