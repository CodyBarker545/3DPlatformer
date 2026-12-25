shader_type spatial;

// Three-strand rope: slanted pale strands with ink in the grooves. UV is around, then metres along.
uniform vec3 straw : source_color = vec3(0.70, 0.55, 0.35);
uniform vec3 shade : source_color = vec3(0.40, 0.27, 0.19);
uniform vec3 ink : source_color = vec3(0.12, 0.09, 0.13);

void fragment() {
	if (IN_SHADOW_PASS) {
		discard; // Thin ropes throw long shadows in the low sun, and his own shadow has to stay the clear one.
	}
	float lay = fract(UV.x + UV.y * 1.15);
	float strand = abs(lay * 3.0 - floor(lay * 3.0) - 0.5) * 2.0;
	float blur = clamp(fwidth(UV.y) * 5.0, 0.0, 1.0); // Far off, the twist becomes one colour instead of shimmering.
	vec3 color = mix(straw, shade, smoothstep(0.25, 0.7, strand));
	color = mix(color, ink, smoothstep(0.78, 0.96, strand) * 0.6);
	ALBEDO = mix(color, mix(straw, shade, 0.45), blur);
	ROUGHNESS = 0.95;
	SPECULAR = 0.1;
}
