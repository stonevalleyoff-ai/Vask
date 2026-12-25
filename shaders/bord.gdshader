shader_type spatial;
render_mode fog_disabled, ambient_light_disabled, shadows_disabled;
// Intérieur du Créancier. La lumière est calculée d'avance (deux planches : normale, secours) et on passe de l'une à l'autre.
// Les vraies lampes (étincelles, tirs, gyrophares) s'ajoutent par-dessus.
uniform sampler2D couleur : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D orm : filter_linear_mipmap;
uniform sampler2D jour : filter_linear_mipmap;
uniform sampler2D secours : filter_linear_mipmap;
uniform float k_jour = 1.0;
uniform float k_secours = 0.0;
uniform bool lampes = false;
void fragment() {
	vec3 c = texture(couleur, UV).rgb;
	if (lampes) {
		float rouge = step(c.g * 2.5, c.r);
		ALBEDO = vec3(0.0);
		EMISSION = c * mix(0.04 + 2.4 * k_jour, 0.10 + 2.6 * k_secours, rouge);
	} else {
		vec3 a = texture(jour, UV).rgb;
		vec3 b = texture(secours, UV).rgb;
		ALBEDO = c;
		// on relève les ombres et on retient les blancs : lisible sur un téléphone, en plein jour
		vec3 l = 4.0 * (a * a * k_jour + b * b * 2.6 * k_secours);
		l = l * 1.9 / (1.0 + 0.62 * l);
		EMISSION = c * (l + vec3(0.050, 0.048, 0.052) * (0.35 + k_jour) + vec3(0.095, 0.026, 0.022) * k_secours);
		ROUGHNESS = texture(orm, UV).g;
		SPECULAR = 0.35;
	}
}
