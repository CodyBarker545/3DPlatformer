// "Cartoon, detailed": the game's own paint and every mark in it, under the Cartoon look's clean light and calmer colors.
// StyleSwitcher.cs puts this in the place of PaintedStep.gdshaderinc, so it needs the same names.
uniform vec3 ink_color : source_color = vec3(0.07, 0.055, 0.11);
uniform vec3 shade_tint : source_color = vec3(0.60, 0.50, 0.74);
uniform float strength = 0.80; // How colorful scenery is. The frog and robots have their own shaders and keep theirs.
varying float stroke_tone;
varying float style_rough;

float style_finish(inout vec3 albedo, inout vec3 emission, vec3 at, vec3 facing, float open, float edge) {
	float grey = dot(albedo, vec3(0.3, 0.59, 0.11));
	albedo = mix(vec3(grey), albedo, strength);
	// Shapes are told apart by light and dark: tops pale, sides darker, undersides and folds violet.
	albedo *= mix(vec3(0.84, 0.81, 0.89), vec3(1.10, 1.07, 1.01), smoothstep(0.15, 0.75, facing.y));
	albedo *= mix(vec3(1.0), vec3(0.72, 0.65, 0.82), smoothstep(0.35, 0.8, -facing.y));
	albedo *= mix(vec3(0.62, 0.56, 0.74), vec3(1.0), smoothstep(0.08, 0.80, open));
	return 0.5;
}

// One clean edge between light and shade, and a softer step up to full sun. No ragged brushing, which is what gets busy.
void light() {
	float facing = dot(NORMAL, LIGHT);
	if (LIGHT_IS_DIRECTIONAL) {
		float lit = smoothstep(0.02, 0.12, facing) * 0.70 + smoothstep(0.25, 0.75, facing) * 0.30;
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * lit * smoothstep(0.35, 0.65, ATTENUATION);
	} else {
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * clamp(facing * 0.65 + 0.35, 0.0, 1.0) * ATTENUATION * 0.8;
	}
}
