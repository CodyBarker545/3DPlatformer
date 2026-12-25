// The Cartoon look: every painted thing in the wharf is drawn with these few rules.
// Shapes are told apart by light and dark, not lines: tops pale and warm, sides darker, undersides violet.
// Marks.png gives a few broad strokes. They fade out with distance, so far things are plainer.
uniform sampler2D marks : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 ink_color : source_color = vec3(0.07, 0.055, 0.11); // Only so the look can be swapped with the others.
uniform vec3 shade_tint : source_color = vec3(0.60, 0.50, 0.74);
varying float stroke_tone;

// Clean white shines, as on a cartoon car: long leaning bars in pairs. Only for things the tongue slips off.
float shines(vec2 at, float step_across, float step_along) {
	float row = floor(at.y / step_along);
	float slant = at.x + at.y * 0.28 + fract(sin(row * 12.7) * 437.5) * step_across;
	float blur = max(fwidth(at.x) + fwidth(at.y), 0.01);
	vec2 cell = vec2((fract(slant / step_across) - 0.4) * step_across, (fract(at.y / step_along) - 0.5) * step_along);
	float reach = step_along * 0.36;
	float big = 0.17 * step_across * sqrt(max(1.0 - pow(abs(cell.y) / reach, 7.0), 0.0)) * 0.50 - abs(cell.x);
	cell += vec2(-0.19 * step_across, step_along * 0.07);
	float small = 0.045 * step_across * sqrt(max(1.0 - pow(abs(cell.y) / (reach * 0.6), 7.0), 0.0)) - abs(cell.x);
	return max(smoothstep(0.0, blur, big), smoothstep(0.0, blur, small)) * clamp(0.25 * step_across / blur - 0.4, 0.0, 1.0);
}

float gray(vec3 c) {
	return dot(c, vec3(0.3, 0.59, 0.11));
}

vec3 pale(vec3 c) {
	return mix(c * 1.28, vec3(1.0, 0.93, 0.82) * gray(c) * 1.5, 0.22);
}

vec3 deep(vec3 c) {
	return c * vec3(0.62, 0.56, 0.72);
}

// Reds step back toward old barn paint, so the frog's sweater is the only clean red.
vec3 barn(vec3 c) {
	float red = smoothstep(0.45, 0.80, (c.r - max(c.g, c.b)) / max(c.r, 0.02));
	return mix(c, vec3(1.02, 0.30, 0.20) * mix(gray(c), c.r, 0.5) * 1.18, red * 0.75);
}

// x across the grain, y along it, in metres.
vec3 brushed(vec3 c, vec2 at, float metres, float strength, float away) {
	vec3 m = texture(marks, at / metres).rgb;
	strength *= 1.0 - smoothstep(18.0, 60.0, away);
	c = mix(c, pale(c), m.r * strength);
	c = mix(c, deep(c), m.g * strength * 0.75);
	return c * mix(1.0, mix(0.90, 1.10, m.b), 0.5 + 0.5 * strength);
}

// Gives a thing its big light and dark. way is its direction in the world, open is baked shade, 1 in the open.
vec3 form(vec3 c, vec3 way, float open) {
	c = barn(c);
	c *= mix(vec3(0.74, 0.70, 0.80), vec3(1.10, 1.06, 0.98), smoothstep(0.15, 0.75, way.y));
	c *= mix(vec3(1.0), vec3(0.62, 0.55, 0.74), smoothstep(0.35, 0.8, -way.y));
	return c * mix(vec3(0.42, 0.36, 0.58), vec3(1.0), smoothstep(0.08, 0.80, open));
}

#ifdef CHARACTER
// Two flat tones with a crisp edge. Each character lights his own shade, so the world never dulls his colors.
void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		float lit = smoothstep(0.06, 0.12, dot(NORMAL, LIGHT)) * smoothstep(0.40, 0.60, ATTENUATION);
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * lit * 0.55;
	} else {
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * ATTENUATION * 0.25;
	}
}
#else
// One clear edge between light and shade, and a second, softer step up to full sun.
void light() {
	float facing = dot(NORMAL, LIGHT);
	if (LIGHT_IS_DIRECTIONAL) {
		float lit = smoothstep(0.02, 0.14, facing) * 0.70 + smoothstep(0.25, 0.75, facing) * 0.30;
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * lit * smoothstep(0.35, 0.65, ATTENUATION);
	} else {
		float reach = clamp(facing * 0.6 + 0.4, 0.0, 1.0) * ATTENUATION;
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * reach * 0.6;
	}
}
#endif
