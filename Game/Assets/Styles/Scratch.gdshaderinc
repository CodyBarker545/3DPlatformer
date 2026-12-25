// Bold ink: clean, strong color, and solid black shapes in folds and shade.
// StyleSwitcher.cs puts this in the place of PaintedStep.gdshaderinc, so it needs the same names.
// at: where on the thing, in metres. facing: its normal in the world. open: 0 deep in a fold. edge: 0 on a worn corner.
uniform vec3 ink_color : source_color = vec3(0.07, 0.055, 0.11);
uniform vec3 shade_tint : source_color = vec3(0.60, 0.50, 0.74);
varying float stroke_tone;
varying float style_rough;

float s_hash(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}
float s_noise(vec3 p) {
	vec3 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(s_hash(i), s_hash(i + vec3(1, 0, 0)), f.x), mix(s_hash(i + vec3(0, 1, 0)), s_hash(i + vec3(1, 1, 0)), f.x), f.y),
			mix(mix(s_hash(i + vec3(0, 0, 1)), s_hash(i + vec3(1, 0, 1)), f.x), mix(s_hash(i + vec3(0, 1, 1)), s_hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
float s_fade(vec3 at, float size) { // 1 near, 0 where marks of this size would shimmer.
	return 1.0 - smoothstep(0.18, 0.5, length(fwidth(at)) / size);
}
vec3 s_strong(vec3 color, float much) {
	return max(mix(vec3(dot(color, vec3(0.3, 0.59, 0.11))), color, much), vec3(0.0));
}

const vec3 INK = vec3(0.012, 0.008, 0.022);

float style_finish(inout vec3 albedo, inout vec3 emission, vec3 at, vec3 facing, float open, float edge) {
	albedo = s_strong(albedo, 1.35);
	// Gaps between floor boards flash past underfoot and hurt the eyes, so ground keeps only soft dark marks.
	float ground = smoothstep(0.80, 0.95, facing.y);
	float tone = dot(albedo, vec3(0.3, 0.59, 0.11));
	albedo *= mix(1.0, 0.85, ground); // A lit floor glares against its own gaps.
	albedo *= mix(1.0, max(tone, 0.19) / max(tone, 0.01), ground * 0.85);
	// Clean shapes of black in folds. The edge wanders slowly like a brush; fine noise here would only look fuzzy.
	float hand = (s_noise(at * 1.6) - 0.5) * 0.16;
	float fold = smoothstep(0.47, 0.41, open + hand) * (1.0 - ground * 0.8);
	albedo = mix(albedo, INK, fold * 0.95);
	emission = albedo * mix(vec3(0.03, 0.025, 0.06), vec3(0.12, 0.09, 0.17), ground); // Ground in shade stays readable.
	return 0.5;
}

void light() {
	float facing = dot(NORMAL, LIGHT);
	if (LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * smoothstep(0.17, 0.20, facing * smoothstep(0.42, 0.58, ATTENUATION));
	} else {
		float reach = clamp(facing * 0.7 + 0.3, 0.0, 1.0) * ATTENUATION;
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * (smoothstep(0.08, 0.12, reach) * 0.45 + smoothstep(0.42, 0.46, reach) * 0.55);
	}
}
