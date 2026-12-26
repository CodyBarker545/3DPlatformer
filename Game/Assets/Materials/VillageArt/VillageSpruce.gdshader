shader_type spatial;

// Spruces on the far hills. Vertex colour: R soft shade, G the skirt's own tone, B 1 for the trunk. No wind, so nothing far away moves.
uniform vec3 low : source_color = vec3(0.13, 0.26, 0.17);
uniform vec3 high : source_color = vec3(0.27, 0.43, 0.24);
uniform vec3 trunk : source_color = vec3(0.32, 0.22, 0.17);

void fragment() {
	ALBEDO = mix(mix(low, high, COLOR.g * 0.55 + COLOR.r * 0.35), trunk, COLOR.b) * mix(vec3(0.42, 0.46, 0.60), vec3(1.0), COLOR.r);
	AO = COLOR.r;
	AO_LIGHT_AFFECT = 0.25;
	ROUGHNESS = 0.9;
	SPECULAR = 0.2;
}
