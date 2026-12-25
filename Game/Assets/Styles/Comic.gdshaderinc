// Inked comic: one hard edge between light and near-black shade, and color in a few clean levels.
// StyleSwitcher.cs puts this in the place of PaintedStep.gdshaderinc, so it needs the same names.
uniform vec3 ink_color : source_color = vec3(0.07, 0.055, 0.11);
uniform vec3 shade_tint : source_color = vec3(0.60, 0.50, 0.74);
varying float stroke_tone;
varying float style_rough;

float style_finish(inout vec3 albedo, inout vec3 emission, vec3 at, vec3 facing, float open, float edge) {
	// Gaps between floor boards flash past underfoot and hurt the eyes, so ground keeps only soft dark marks.
	float ground = smoothstep(0.80, 0.95, facing.y);
	float dark = dot(albedo, vec3(0.3, 0.59, 0.11));
	albedo *= mix(1.0, 0.85, ground); // A lit floor glares against its own gaps.
	albedo *= mix(1.0, max(dark, 0.19) / max(dark, 0.01), ground * 0.85);
#ifndef STYLE_ACTOR
	float tone = max(sqrt(dot(albedo, vec3(0.3, 0.59, 0.11))), 0.02);
	float level = tone * 5.0;
	float soft = clamp(fwidth(level), 0.06, 0.5);
	float flat_tone = (floor(level) + smoothstep(0.5 - soft, 0.5 + soft, fract(level))) / 5.0;
	flat_tone = mix(flat_tone, tone, smoothstep(0.25, 0.5, soft)); // Far off, smooth color instead of shimmer.
	albedo *= pow(max(flat_tone, 0.09) / tone, 2.0);
#endif
	emission = albedo * vec3(0.03, 0.025, 0.06);
	return 0.5;
}

void light() {
	float facing = dot(NORMAL, LIGHT);
	if (LIGHT_IS_DIRECTIONAL) {
		float reach = facing * smoothstep(0.42, 0.58, ATTENUATION) + (stroke_tone - 0.65) * 0.45;
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * smoothstep(0.20, 0.23, reach);
	} else {
		float reach = clamp(facing * 0.7 + 0.3, 0.0, 1.0) * ATTENUATION;
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * (smoothstep(0.04, 0.45, reach) * 0.8 + smoothstep(0.55, 0.60, reach) * 0.2);
	}
}
