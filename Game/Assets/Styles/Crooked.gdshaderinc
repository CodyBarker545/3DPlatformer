// Crooked and colorful: flat strong color, one soft-edged step of light, no strokes.
// StyleSwitcher.cs puts this in the place of PaintedStep.gdshaderinc, so it needs the same names.
uniform vec3 ink_color : source_color = vec3(0.07, 0.055, 0.11);
uniform vec3 shade_tint : source_color = vec3(0.60, 0.50, 0.74);
varying float stroke_tone;
varying float style_rough;

float style_finish(inout vec3 albedo, inout vec3 emission, vec3 at, vec3 facing, float open, float edge) {
	float grey = dot(albedo, vec3(0.3, 0.59, 0.11));
	albedo = max(mix(vec3(grey), albedo, 1.3), vec3(0.0));
	emission = albedo * vec3(0.10, 0.05, 0.13);
	return 0.5;
}

void light() {
	float facing = dot(NORMAL, LIGHT);
	if (LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * (smoothstep(0.06, 0.22, facing * ATTENUATION) * 0.75 + smoothstep(0.35, 0.95, facing * ATTENUATION) * 0.25);
	} else {
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * smoothstep(0.0, 0.7, clamp(facing * 0.5 + 0.5, 0.0, 1.0) * ATTENUATION);
	}
}
