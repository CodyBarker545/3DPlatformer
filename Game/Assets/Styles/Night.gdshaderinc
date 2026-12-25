// Storybook night: the paint stays, light rolls softly over it, and lamps glow.
// StyleSwitcher.cs puts this in the place of PaintedStep.gdshaderinc, so it needs the same names.
uniform vec3 ink_color : source_color = vec3(0.07, 0.055, 0.11);
uniform vec3 shade_tint : source_color = vec3(0.60, 0.50, 0.74);
varying float stroke_tone;
varying float style_rough;

float style_finish(inout vec3 albedo, inout vec3 emission, vec3 at, vec3 facing, float open, float edge) {
	emission *= 0.5;
	return 0.5;
}

void light() {
	float facing = dot(NORMAL, LIGHT);
	if (LIGHT_IS_DIRECTIONAL) {
		float reach = facing * ATTENUATION + (stroke_tone - 0.65) * 0.22;
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * smoothstep(-0.02, 0.62, reach);
	} else {
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * smoothstep(0.0, 0.8, clamp(facing * 0.6 + 0.4, 0.0, 1.0) * ATTENUATION + (stroke_tone - 0.65) * 0.08);
	}
}
