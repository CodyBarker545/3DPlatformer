shader_type spatial;

// Rope whose strands are modelled. Vertex colour: R the strand's tone, G its crest, B shade between strands.
uniform vec3 low : source_color = vec3(0.45, 0.33, 0.21);
uniform vec3 high : source_color = vec3(0.80, 0.67, 0.46);

void fragment() {
	ALBEDO = mix(low, high, clamp(COLOR.g * 0.85 + (COLOR.r - 0.6) * 0.3, 0.0, 1.0));
	AO = COLOR.b;
	AO_LIGHT_AFFECT = 0.35;
	ROUGHNESS = 0.95;
	SPECULAR = 0.2;
}
