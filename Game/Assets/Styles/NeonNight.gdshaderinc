// Comic night: a cool moon on one side, a hot pink glow on the other, and black where they never meet.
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

const vec3 INK = vec3(0.010, 0.006, 0.030);
const vec3 GLOW_WAY = vec3(0.62, 0.10, 0.78); // Where the pink comes from in the world, away from the moon.

float style_finish(inout vec3 albedo, inout vec3 emission, vec3 at, vec3 facing, float open, float edge) {
	albedo = s_strong(albedo, 1.5);
	float fold = smoothstep(0.52, 0.34, open + (s_noise(at * 1.6) - 0.5) * 0.16);
	albedo = mix(albedo, INK, fold * 0.96);
	float glow = smoothstep(0.30, 0.36, dot(facing, normalize(GLOW_WAY)) + (s_noise(at * 1.6) - 0.5) * 0.16);
	emission = (albedo * 0.75 + 0.012) * vec3(0.95, 0.16, 0.62) * glow * (1.0 - fold) * 0.75;
	emission += albedo * vec3(0.05, 0.04, 0.12);
	return 0.5;
}

void light() {
	float facing = dot(NORMAL, LIGHT);
	if (LIGHT_IS_DIRECTIONAL) {
		float reach = facing * smoothstep(0.42, 0.58, ATTENUATION);
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * smoothstep(0.18, 0.21, reach);
	} else {
		float reach = clamp(facing * 0.7 + 0.3, 0.0, 1.0) * ATTENUATION;
		vec3 lamp = LIGHT_COLOR / (1.0 + max(LIGHT_COLOR.r, max(LIGHT_COLOR.g, LIGHT_COLOR.b)) * 0.09); // Strong lamps must not bleach a small room.
		DIFFUSE_LIGHT += lamp / PI * (smoothstep(0.05, 0.09, reach) * 0.35 + smoothstep(0.30, 0.34, reach) * 0.65);
	}
}
