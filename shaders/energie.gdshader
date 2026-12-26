shader_type spatial;
render_mode unshaded, shadows_disabled;
// Parties lumineuses du canon-bras : l'énergie coule de l'avant-bras vers la bouche, et chauffe à blanc avec la charge.
uniform vec3 teinte = vec3(1.0, 0.76, 0.30);
uniform float force = 0.35;
uniform float debit = 1.0;
varying vec3 p;

void vertex() {
	p = VERTEX;
}

void fragment() {
	float a = atan(p.y, p.x);
	float veine = 0.5 + 0.5 * sin(p.z * 95.0 + debit * 9.0 + sin(a * 3.0 + debit * 2.0) * 1.8);
	float fil = pow(0.5 + 0.5 * sin(a * 4.0 + p.z * 46.0 + debit * 5.0), 6.0);
	float f = force * (0.62 + 0.45 * veine) + fil * force * 0.7;
	ALBEDO = teinte * (0.20 + 1.15 * f) + vec3(1.0) * smoothstep(0.55, 1.6, f) * 0.85;
}
