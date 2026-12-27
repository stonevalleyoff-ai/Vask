shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// Corps du tir : un cœur blanc, une gaine colorée qui s'effiloche vers l'arrière. La maille est un fuseau dressé sur Y.
uniform vec3 teinte = vec3(1.0, 0.76, 0.30);
uniform float vie = 1.0;
uniform float graine = 0.0;
uniform float ampleur = 1.0;
varying float h;

float al(vec2 q) { return fract(sin(dot(q, vec2(12.9898, 78.233))) * 43758.5453); }
float br(vec2 q) {
	vec2 i = floor(q); vec2 f = fract(q); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(al(i), al(i + vec2(1, 0)), f.x), mix(al(i + vec2(0, 1)), al(i + vec2(1, 1)), f.x), f.y);
}

void vertex() {
	h = UV.y;
	float o = (1.0 - h);
	VERTEX.x += sin(h * 17.0 + TIME * 41.0 + graine) * 0.16 * o * ampleur;
}

void fragment() {
	float rase = abs(dot(normalize(NORMAL), normalize(VIEW)));
	float n = br(vec2(UV.x * 7.0 + graine, h * 7.0 + TIME * 26.0)) * 0.6 + br(vec2(UV.x * 15.0, h * 17.0 + TIME * 44.0 + graine)) * 0.4;
	float corps = smoothstep(0.02, 0.95, h);
	float effiloche = smoothstep(0.95 - h * 0.95, 1.1 - h * 0.55, n + 0.30 * h);
	float coeur = pow(max(rase, 0.0001), 2.4) * smoothstep(0.35, 0.95, h);
	ALBEDO = (teinte * (corps * effiloche * (0.35 + 0.9 * rase)) * 1.25 + mix(teinte, vec3(1.0), 0.75) * coeur * 1.7) * vie;
}
