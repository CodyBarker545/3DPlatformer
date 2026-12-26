// The Painted comic look: painted like the game, clean like Cartoon, with solid shadows and dark accents from the inked comic.
// Marks.png (Tools/paint_comic.py) is the drawing: R pale strokes, G dark strokes and knots, B a field cut for flakes and chips.
// comic is the menu's one slider. At 0 nothing is inked. Ink sits in deep shade and in a few strokes on near things, never on the floor.
uniform float comic = 0.6;
// The menu's three switches, 0 or 1.
uniform float colored = 1.0; // Shade is full of blue and violet, and only its deepest part is dark. Off, it drops straight to dark.
uniform float skylit = 1.0; // A crisp cool edge of sky light down the shaded side.
uniform float brushed = 1.0; // Light crosses to shade in a few tapered strokes.

uniform sampler2D marks : hint_default_black, filter_linear_mipmap_anisotropic, repeat_enable;
// The surface test: 0 painted, 1 flat, 2 graphic, 3 natural. Light, line, ink and the color of each material stay the same.
// Every mark is laid on in metres. The models' own pictures only say which part has which color, except in painted.
uniform int surface = 0;
uniform int stuff = 0; // What it is made of, for the natural one: 0 wood, 1 metal, 2 rope, 3 rubber, 4 stone.
uniform sampler2D bold_marks : hint_default_black, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grain_marks : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rough_marks : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
varying vec4 felt; // Natural only: the way the bumpy surface faces, and in w how much it shines.
uniform vec3 ink_color : source_color = vec3(0.07, 0.055, 0.11); 
uniform vec3 shade_tint : source_color = vec3(0.60, 0.50, 0.74);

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
	return mix(c * 1.34, vec3(1.0, 0.93, 0.82) * gray(c) * 1.5, 0.30);
}

vec3 deep(vec3 c) {
	return c * vec3(0.52, 0.45, 0.54);
}

// Not black: the thing's own color, gone very dark and violet.
vec3 inky(vec3 c) {
	return c * vec3(0.17, 0.12, 0.20) + vec3(0.010, 0.006, 0.020);
}

// Reds lean toward old barn paint, so the frog's cooler red stays his.
vec3 barn(vec3 c) {
	float red = smoothstep(0.45, 0.80, (c.r - max(c.g, c.b)) / max(c.r, 0.02));
	return mix(c, vec3(1.03, 0.125, 0.095) * mix(gray(c), c.r, 0.70) * 1.18, red * 0.75);
}

// The pictures vary round 0.5, or are taken off their own average, so a material keeps its color in every surface.
vec3 surfaced(vec3 c, vec2 at, float strength, int made_of) {
	if (surface == 2) {
		vec3 b = texture(bold_marks, at / 6.0).rgb;
		float s = made_of == 0 ? min(strength * 1.5, 1.0) : 0.0; // Only wood has a grain to draw.
		return c * (1.0 + 0.020 * s) * mix(1.0, 0.56, b.r * s) * mix(1.0, 1.20, b.g * s);
	}
	if (surface == 3) {
		vec3 g = texture(grain_marks, at * 0.25).rgb;
		vec3 r = texture(rough_marks, at * 0.25).rgb;
		float s = min(strength * 1.4, 1.0);
		if (made_of == 0) {
			c *= (1.0 + (g.r - 0.5) * 0.85 * s) * (1.0 + (g.b - 0.5) * 0.55 * s);
			c = mix(c, vec3(gray(c)) * vec3(0.98, 1.0, 1.02), clamp((g.b - 0.45) * 0.9, 0.0, 0.35) * s); // Salt greys it in patches.
			return c * (1.0 - 0.70 * g.g * s);
		}
		return c * (1.0 + ((made_of == 1 ? r.r : made_of == 2 ? r.b : made_of == 4 ? r.g : 0.5 + (r.r - 0.5) * 0.3) - 0.5) * 0.9);
	}
	return c;
}

// The average color painted grain leaves, for the surfaces that have none.
vec3 grain_average(vec3 c, float strength) {
	c = mix(c, pale(c), 0.063 * strength * 0.8);
	return mix(c, deep(c), 0.095 * strength * 0.8);
}

// Drawn wood. at is x across the grain, y along it, in metres. Marks.png covers four metres.
// A stroke is a tone of the wood itself. On things near him the dark ones turn to ink with the slider; the floor asks for less than 0.5 and never does.
vec3 grained(vec3 c, vec2 at, float strength, float away) {
	if (surface > 0) {
		return surfaced(grain_average(c, strength), at, strength, stuff);
	}
	vec3 m = texture(marks, at * 0.25).rgb;
	float ink = comic * smoothstep(0.50, 0.60, strength) * (1.0 - smoothstep(10.0, 30.0, away));
	strength *= mix(1.0, 0.25, smoothstep(14.0, 55.0, away));
	c = mix(c, pale(c), m.r * strength * 0.8);
	return mix(c, mix(deep(c), inky(c), ink * 0.7), m.g * strength * 0.80);
}

// Two flat tones with a drawn border.
vec3 patchy(vec3 c, vec2 at, float metres, float strength) {
	if (surface > 0) {
		return c * (1.0 - 0.13 * strength);
	}
	float m = texture(marks, at / metres).b;
	float soft = max(fwidth(m), 0.02);
	return c * mix(1.0 - strength, 1.0 + strength * 0.5, smoothstep(0.42 - soft, 0.42 + soft, m));
}

// How much of a flake is here, 0 or 1, and in y the thin dark lip where the paint stands off the wood.
vec2 flaked(vec2 at, float share) {
	if (surface == 1) {
		return vec2(0.0);
	}
	if (surface == 2) { // One big chip where there would be many.
		return vec2(texture(bold_marks, at * 0.9).b * step(0.07, share), 0.0);
	}
	float m = texture(marks, at).b;
	float soft = clamp(fwidth(m), 0.004, 0.2);
	float paint = smoothstep(1.0 - share - soft, 1.0 - share + soft, m);
	float under = smoothstep(1.0 - share - 0.045 - soft, 1.0 - share - 0.045 + soft, m);
	return vec2(paint, (under - paint) * (1.0 - smoothstep(0.03, 0.12, soft)) * (surface == 3 ? 0.0 : 1.0));
}

// A lit, chipped edge. edge is metres to the edge of the board, at runs along it.
float chipped(float edge, vec2 at, float wide) {
	if (surface > 0) {
		return 0.0; // A painted highlight.
	}
	float m = texture(marks, at * vec2(0.31, 0.45)).b;
	float soft = max(fwidth(edge), 0.003);
	float reach = wide * (0.45 + 1.7 * smoothstep(0.62, 0.80, m) + 0.5 * m);
	return (1.0 - smoothstep(reach, reach + soft, edge)) * clamp(wide * 3.0 / soft, 0.0, 1.0);
}

// Gives a thing its big light and dark. way is its direction in the world, open is baked shade, 1 in the open.
// Deep in a corner the shade gets a hard border and turns to ink.
vec3 form(vec3 c, vec3 way, float open) {
	c = barn(c);
	c *= mix(vec3(0.76, 0.71, 0.80), vec3(1.10, 1.06, 0.98), smoothstep(0.15, 0.75, way.y));
	c *= mix(vec3(1.0), mix(vec3(0.62, 0.55, 0.74), vec3(0.34, 0.26, 0.44), comic), smoothstep(0.35, 0.8, -way.y));
	c *= mix(vec3(0.50, 0.42, 0.56), vec3(1.0), smoothstep(0.08, 0.80, open));
	c /= 1.0 + max(gray(c) - 0.38, 0.0) * 1.3; // Cream in full sun would glare.
	float reach = 0.05 + 0.34 * comic;
	float soft = clamp(fwidth(open), 0.02, 0.15);
	return mix(c, inky(c), (1.0 - smoothstep(reach - soft, reach + soft, open)) * smoothstep(0.0, 0.25, comic) * 0.85);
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
varying vec3 found; // What lay() found: the push of a stroke, how rounded this is, and the edge for sky light.

// What light() needs to know about this spot. at is metres, the grain along y, and stays with the thing.
// edge is 1 on a corner of the shape, floor_part 1 on floors.
vec3 lay(vec2 at, float edge, float floor_part, vec3 normal, vec3 view, vec3 vertex) {
	vec3 m = texture(marks, at / 7.0).rgb;
	float push = (m.r - m.g) * brushed * (1.0 - floor_part) * (1.0 - smoothstep(18.0, 45.0, length(vertex)));
	float facing = clamp(dot(normal, view), 0.0, 1.0);
	// Flat faces have no edge of their own to light, and their strokes would cover all of them.
	float curve = smoothstep(0.10, 0.35, length(fwidth(normal)) / max(length(fwidth(vertex)), 0.0001)) * (1.0 - floor_part);
	// Only where the shape turns away within a few pixels, so the light stays a line and never fills a side,
	// nor whole ropes and nets that are only a few pixels wide.
	float turned = smoothstep(0.58, 0.64, 1.0 - facing) * smoothstep(0.018, 0.034, fwidth(facing)) * (1.0 - smoothstep(0.14, 0.22, fwidth(facing)));
	float cool = max(turned, edge) * (1.0 - floor_part) * (1.0 - smoothstep(20.0, 50.0, length(vertex)));
	return vec3(push, curve, cool);
}

// Bumps for the natural surface, from the same pictures as its color. Only the light on it feels them: shadows and the comic edge stay put.
vec4 touched(vec3 normal, vec3 vertex, vec2 at, float amount, int made_of) {
	if (surface != 3) {
		return vec4(normal, 0.0);
	}
	const float reach = 0.004;
	vec2 p = at * 0.25;
	const float e = 0.001; // Four millimetres.
	vec3 here; vec3 beside; vec3 above;
	if (made_of == 0) {
		here = texture(grain_marks, p).rgb; beside = texture(grain_marks, p + vec2(e, 0.0)).rgb; above = texture(grain_marks, p + vec2(0.0, e)).rgb;
	} else {
		here = texture(rough_marks, p).rgb; beside = texture(rough_marks, p + vec2(e, 0.0)).rgb; above = texture(rough_marks, p + vec2(0.0, e)).rgb;
	}
	vec3 pick = made_of == 0 ? vec3(1.0, -2.0, 0.0) : made_of == 1 ? vec3(0.6, 0.0, 0.0) : made_of == 2 ? vec3(0.0, 0.0, 1.0) : made_of == 4 ? vec3(0.0, 2.5, 0.0) : vec3(0.15, 0.0, 0.0);
	vec2 slope = vec2(dot(beside - here, pick), dot(above - here, pick)) * 0.0075 / reach * amount;
	// Which way at runs over the surface.
	vec3 dx = dFdx(vertex), dy = dFdy(vertex);
	vec2 ax = dFdx(at), ay = dFdy(at);
	vec3 a = cross(dy, normal), b = cross(normal, dx);
	vec3 along_x = a * ax.x + b * ay.x, along_y = a * ax.y + b * ay.y;
	float scale = inversesqrt(max(max(dot(along_x, along_x), dot(along_y, along_y)), 1e-12));
	float near = 1.0 - smoothstep(12.0, 35.0, length(vertex));
	vec3 bumpy = normalize(normal - (along_x * slope.x + along_y * slope.y) * scale * near);
	float shine = made_of == 1 ? 0.55 : made_of == 3 ? 0.45 : made_of == 0 ? 0.10 : 0.05;
	return vec4(bumpy, shine * (0.4 + 1.2 * here.r) * near);
}

float shade_depth() {
	return mix(0.45, 1.0, colored) - 0.15 * comic;
}

// Three steps: warm light, colored shade, and the small deep darks that form() paints.
void light() {
	float facing = dot(NORMAL, LIGHT);
	if (LIGHT_IS_DIRECTIONAL) {
		float lit = smoothstep(0.09, 0.13, facing + found.x * 0.17 * found.y) * smoothstep(0.38, 0.62, ATTENUATION + found.x * 0.42 * step(0.02, ATTENUATION));
		if (surface == 3) {
			DIFFUSE_LIGHT += LIGHT_COLOR / PI * lit * clamp(1.0 + (dot(felt.xyz, LIGHT) - facing) * 1.6, 0.35, 1.6);
			float glint = pow(max(dot(felt.xyz, normalize(LIGHT + VIEW)), 0.0), mix(14.0, 60.0, felt.w));
			SPECULAR_LIGHT += LIGHT_COLOR / PI * glint * felt.w * lit * 0.6;
		} else {
			DIFFUSE_LIGHT += LIGHT_COLOR / PI * lit;
		}
		vec3 shade = vec3(0.115, 0.125, 0.270) * mix(1.0, 0.65, smoothstep(-0.30, -0.36, facing));
		DIFFUSE_LIGHT += shade * colored * (1.0 - lit);
		SPECULAR_LIGHT += vec3(0.140, 0.250, 0.390) * found.z * skylit * (1.0 - lit);
	} else {
		float reach = clamp(facing * 0.6 + 0.4, 0.0, 1.0) * ATTENUATION;
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * reach * 0.6;
	}
}
#endif
