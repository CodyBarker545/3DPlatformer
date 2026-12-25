// Cel shaded: light falls in two flat steps with one crisp edge, like a cartoon drawn on clear sheets.
// StyleSwitcher.cs puts this in the place of PaintedStep.gdshaderinc, so it needs the same names.
uniform vec3 ink_color : source_color = vec3(0.07, 0.055, 0.11);
uniform vec3 shade_tint : source_color = vec3(0.60, 0.50, 0.74);
varying float stroke_tone;
varying float style_rough;

float style_finish(inout vec3 albedo, inout vec3 emission, vec3 at, vec3 facing, float open, float edge) {
	float grey = dot(albedo, vec3(0.3, 0.59, 0.11));
#ifdef STYLE_ACTOR
	albedo = mix(vec3(grey), albedo, 0.95) * 0.88; // He keeps the calmer colors the game gave him.
#else
	albedo = max(mix(vec3(grey), albedo, 1.12), vec3(0.0));
#ifndef STYLE_FLAT
	// Paint settles into a few clean levels, like cut paper. Not on ground, where it would flash past underfoot.
	float ground = smoothstep(0.80, 0.95, facing.y);
	float tone = max(sqrt(grey), 0.02);
	float level = tone * 4.0;
	float soft = clamp(fwidth(level), 0.05, 0.5);
	float flat_tone = (floor(level) + smoothstep(0.5 - soft, 0.5 + soft, fract(level))) / 4.0;
	flat_tone = mix(flat_tone, tone, max(ground, smoothstep(0.25, 0.5, soft))); // Far off, smooth color instead of shimmer.
	albedo *= pow(max(flat_tone, 0.14) / tone, 2.0);
#endif
#endif
	emission = albedo * vec3(0.05, 0.05, 0.10); // Shade leans to blue.
	return 0.5;
}

// A crisp step at any distance: the edge is about a pixel and a half wide.
float cel(float value, float at) {
	float soft = clamp(fwidth(value), 0.004, 0.08);
	return smoothstep(at - soft, at + soft, value);
}

void light() {
	float facing = dot(NORMAL, LIGHT);
	if (LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * cel(facing, 0.12) * smoothstep(0.44, 0.56, ATTENUATION);
	} else {
		float reach = clamp(facing * 0.7 + 0.3, 0.0, 1.0) * ATTENUATION;
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * (cel(reach, 0.10) * 0.35 + cel(reach, 0.40) * 0.45);
	}
}
