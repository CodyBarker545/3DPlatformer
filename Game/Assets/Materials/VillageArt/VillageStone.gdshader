shader_type spatial;

// Loose red stones. Vertex colour: R soft shade toward the ground, G the stone's own tone. The bumps are the earth's.
uniform sampler2D bumps : hint_normal, filter_linear_mipmap_anisotropic;
uniform vec3 rock_a : source_color = vec3(0.44, 0.27, 0.24);
uniform vec3 rock_b : source_color = vec3(0.60, 0.43, 0.37);
uniform vec3 corner_shade : source_color = vec3(0.30, 0.25, 0.38);

void fragment() {
	ALBEDO = mix(rock_a, rock_b, COLOR.g) * mix(corner_shade, vec3(1.0), smoothstep(0.1, 0.95, COLOR.r));
	AO = COLOR.r;
	AO_LIGHT_AFFECT = 0.25;
	ROUGHNESS = 0.82;
	SPECULAR = 0.35;
	NORMAL_MAP = texture(bumps, UV * 2.0).rgb;
	NORMAL_MAP_DEPTH = 0.8;
}
