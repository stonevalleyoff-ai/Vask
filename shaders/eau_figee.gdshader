shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// Eau arrêtée net : pâle, laiteuse, immobile. Rien ne bouge ici, c'est voulu.
// uv.x : en travers du filet ; uv.y : le long de la chute. Couleur r : part de soleil, calculée d'avance.
varying vec3 pm;
varying vec3 nw;
varying float jour;

void vertex() {
	pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	nw = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	jour = COLOR.r;
}

void fragment() {
	vec3 v = normalize(CAMERA_POSITION_WORLD - pm);
	vec3 n = normalize(nw) * (FRONT_FACING ? 1.0 : -1.0);
	float nv = max(dot(n, v), 0.0);
	// de longs filets, en deux tons nets, et des crêtes presque blanches
	float s = sin(UV.x * 23.0 + sin(UV.y * 3.1) * 1.7) + 0.6 * sin(UV.x * 57.0 + UV.y * 2.0);
	vec3 c = mix(vec3(0.58, 0.81, 0.83), vec3(0.80, 0.92, 0.91), smoothstep(-0.05, 0.05, s));
	c = mix(c, vec3(0.93, 0.98, 0.97), smoothstep(0.92, 1.0, s) * 0.85);
	// sur la tranche, l'eau est épaisse : un turquoise plus profond
	c = mix(vec3(0.30, 0.62, 0.70), c, smoothstep(0.20, 0.34, nv));
	c += vec3(0.10, 0.09, 0.08) * smoothstep(0.93, 0.97, nv);
	c *= 0.93 + 0.12 * n.y;
	// à l'ombre elle reste claire, un peu bleue ; au soleil elle éclate
	ALBEDO = c * mix(vec3(0.80, 0.90, 1.02), vec3(1.12, 1.07, 0.98), smoothstep(0.40, 0.55, jour));
}
