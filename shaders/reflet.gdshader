shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
// Le reflet de Soren dans l'eau, quand il se penche dessus : son casque, ses épaules, le point chaud de sa lampe.
// La seule silhouette qu'il croise. Posé par scripts/eau.gd, dans l'essai de solitude.
uniform float force = 1.0;
uniform float lampe = 1.0;

void fragment() {
	vec2 p = (UV - 0.5) * vec2(2.0, -2.0);              // y vers l'avant du regard
	float bord = 1.0 - smoothstep(0.80, 1.0, length(p));
	// l'eau bouge : le reflet ondule, jamais tout à fait net
	p.x += 0.035 * sin(p.y * 9.0 + TIME * 1.7) + 0.018 * sin(p.y * 23.0 - TIME * 2.6);
	p.y += 0.020 * sin(p.x * 12.0 + TIME * 1.3);
	// le casque, le cou, les épaules : trois formes fondues en une
	float casque = (length((p - vec2(0.0, 0.22)) / vec2(0.26, 0.30)) - 1.0) * 0.26;
	vec2 e = abs(p - vec2(0.0, -0.40)) - vec2(0.30, 0.05);
	float epaules = length(max(e, 0.0)) + min(max(e.x, e.y), 0.0) - 0.15;
	vec2 n = abs(p - vec2(0.0, -0.12)) - vec2(0.10, 0.16);
	float cou = length(max(n, 0.0)) + min(max(n.x, n.y), 0.0) - 0.04;
	float corps = 1.0 - smoothstep(-0.02, 0.035, min(casque, min(epaules, cou)));
	// la visière : une fente pâle ; la lampe : un point chaud au front
	float fente = (1.0 - smoothstep(0.030, 0.050, abs(p.y - 0.22))) * (1.0 - smoothstep(0.15, 0.19, abs(p.x)));
	vec2 l = p - vec2(0.0, 0.43);
	float feu = exp(-dot(l, l) * 110.0) * lampe;
	ALBEDO = vec3(0.012, 0.028, 0.05) + vec3(0.30, 0.62, 0.60) * fente * 0.55 + vec3(1.0, 0.86, 0.62) * feu * 1.6;
	ALPHA = clamp(corps * 0.58 + feu * 0.9, 0.0, 1.0) * force * bord;
}
