shader_type spatial;
#include "res://Assets/Styles/PaintedComic/Comic.gdshaderinc"

// Any Meshy prop. Its own picture says which of six paints goes where, with hard borders. Then it is drawn on:
// grain, planks or tin ribs, and chips along the edges that Tools/bake_shade.py found.
uniform sampler2D parts : source_color, filter_linear_mipmap_anisotropic;
uniform vec3 keys[6] : source_color;
uniform vec3 paints[6] : source_color;
uniform bool grain_along_x = false; // Only the boat.
uniform float clapboard = 0.0;
uniform float shine = 0.0; // Things the tongue slips off: smooth, with a few hard white shines.
uniform sampler2D shade : hint_default_white, filter_linear_mipmap_anisotropic; // R open to the sky, G 0 on worn edges.
uniform float worn_amount : hint_range(0.0, 1.0) = 0.75; // Low on the big shed's legs, which wear the wet strokes but are not slippery.
uniform float keep : hint_range(0.0, 1.0) = 0.0;
uniform float roof_above = 0.0;
uniform float groove_at = 0.0; // Only the inside of the big shed asks for 0.0005.
varying vec3 place;
varying vec3 way;
varying vec3 world_way;

float number(vec2 p) {
	uvec2 q = uvec2(ivec2(p));
	uint n = (q.x * 1597334673u) ^ (q.y * 3812015801u);
	n = (n ^ (n >> 15u)) * 2246822519u;
	n ^= n >> 13u;
	return float(n & 16777215u) / 16777215.0;
}

// Overlapping tin sheets in metres: x along the eaves, y up the slope. Big ribs, a lit foot, a little rust.
vec3 tin(vec2 at) {
	const vec2 sheet = vec2(2.6, 3.2);
	vec2 blur = max(fwidth(at), vec2(0.004));
	float row = floor(at.y / sheet.y);
	float shift = at.x + number(vec2(row + 9.0, 71.0)) * sheet.x;
	float column = floor(shift / sheet.x);
	vec2 id = vec2(column + 40.0, row + 9.0);
	vec2 local = vec2(shift - column * sheet.x, at.y - row * sheet.y);
	vec3 color = mix(vec3(0.150, 0.250, 0.300), vec3(0.235, 0.345, 0.375), floor(number(id) * 3.0) * 0.5);
	float wave = fract(local.x / 0.52);
	float near = clamp(0.16 / blur.x - 0.5, 0.0, 1.0);
	float w = clamp(blur.x / 0.52, 0.01, 0.5);
	color *= 1.0 + near * 0.26 * smoothstep(0.08, 0.08 + w, wave) * (1.0 - smoothstep(0.30, 0.30 + w, wave));
	color *= 1.0 - near * 0.28 * smoothstep(0.62, 0.62 + w, wave) * (1.0 - smoothstep(0.92, 0.92 + w, wave));
	vec2 rust = flaked(vec2(at.x, at.y * 0.5) / 7.0, 0.30 * (1.0 - smoothstep(0.2, 1.4, local.y)));
	color = mix(color, vec3(0.330, 0.135, 0.065), rust.x * 0.85);
	float under = 1.0 - smoothstep(0.10, 0.10 + blur.y, sheet.y - local.y);
	color = mix(color, mix(deep(color), inky(color), comic), under * 0.9);
	return mix(color, color * 1.7 + 0.02, 1.0 - smoothstep(0.09, 0.09 + blur.y, local.y));
}

void vertex() {
	vec3 size = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
	place = VERTEX * size;
	way = NORMAL / size;
	world_way = MODEL_NORMAL_MATRIX * NORMAL;
}

void fragment() {
	vec3 side = abs(way);
	vec3 lie = normalize(way);
	bool flat_top = side.y > max(side.x, side.z);
	vec2 at = flat_top ? place.xz : (side.x > side.z ? place.zy : place.xy + 1.7);
	bool lapped = clapboard > 0.0 && !flat_top;
	if (lapped || grain_along_x && side.x < max(side.y, side.z)) {
		at = at.yx;
	}
	float away = length(VERTEX);
	float near = 1.0 - smoothstep(12.0, 40.0, away);
	vec4 drawn = texture(marks, at * 0.25);
	bool is_tin = false;
	vec3 part = texture(parts, UV).rgb;
	vec3 look = sqrt(part) + (surface > 0 ? 0.0 : (drawn.b - 0.5) * 0.05); // The border between two paints follows the flakes.
	vec3 color = vec3(0.0);
	float total = 0.0;
	float walls = 0.0;
	for (int i = 0; i < 6; i++) {
		vec3 off = look - sqrt(keys[i]);
		float weight = exp(-dot(off, off) * 420.0) + 1e-9;
		color += paints[i] * weight;
		total += weight;
		walls += i < 2 ? weight : 0.0;
	}
	color /= total;
	bool pot = worn_amount == 0.45; // Only the lobster pots ask for this. Their picture jumps between greens and tans on every slat.
	color = pot ? mix(color, paints[0] * 1.25, 0.55) : color;
	color *= groove_at > 0.0 && groove_at < 0.001 ? vec3(1.42, 1.24, 0.96) : vec3(1.0); // Bare wood in the shade, not plum.
	// The model's own folds and seams, in three clear steps. The deepest take the ink.
	float detail = gray(part) / max(gray(textureLod(parts, UV, 5.0).rgb), 0.004);
	float soft = clamp(fwidth(detail), 0.03, 0.3);
	float lines = keep * (1.0 - smoothstep(20.0, 60.0, away)) * (pot ? 0.5 : 1.0) * (surface > 0 ? 0.0 : 1.0);
	color = mix(color, deep(color), (1.0 - smoothstep(0.62 - soft, 0.62 + soft, detail)) * lines * 0.9);
	color = mix(color, inky(color), (1.0 - smoothstep(0.30 - soft, 0.30 + soft, detail)) * lines * comic);
	color = mix(color, pale(color), smoothstep(1.30 - soft, 1.30 + soft, detail) * lines * 0.6);
	vec2 baked = vec2(texture(shade, UV).r, texture(shade, UV, 2.0).g);
	if (roof_above > 0.0 && place.y > roof_above && lie.y > 0.28 && lie.y < 0.96 && abs(lie.x) > abs(lie.z) * 1.4) {
		is_tin = true;
		at = vec2(place.z, place.y * 1.5);
		color = tin(at);
		color = surface == 3 ? surfaced(color, at, 1.0, 1) : color;
	} else {
		if (grain_along_x && !flat_top) { // Hull planks: they follow the sheer of the boat.
			float high = place.y - 0.0042 * place.x * place.x;
			float plank = high / 0.80;
			float blur = max(fwidth(high), 0.004);
			float up = fract(plank) * 0.80;
			float swell = 0.030 + 0.030 * texture(marks, vec2(place.x / 11.0, floor(plank) * 0.31)).b; // The line thickens and thins.
			color *= mix(0.92, 1.07, number(vec2(floor(plank) + 50.0, floor(place.x / 7.0 + floor(plank) * 0.37) + 50.0)));
			color = mix(color, mix(deep(color), inky(color), comic * near), (1.0 - smoothstep(swell, swell + blur, up)) * clamp(0.15 / blur, 0.0, 1.0) * 0.85);
			color = mix(color, pale(color), smoothstep(swell, swell + blur, up) * (1.0 - smoothstep(0.11, 0.11 + blur, up)) * clamp(0.12 / blur, 0.0, 1.0) * (surface > 0 ? 0.0 : 0.5));
		}
		if (lapped) { // A clapboard: a line of its own shade below, a lit lip above it.
			float up = fract(place.y / clapboard) * clapboard;
			float blur = max(fwidth(place.y), 0.004);
			float wall = step(0.5, walls / total);
			color *= mix(1.0, mix(0.93, 1.07, number(vec2(floor(place.y / clapboard) + 9.0, floor((place.x + place.z) / 4.0) + 50.0))), wall);
			color = mix(color, deep(color), (1.0 - smoothstep(0.08, 0.08 + blur, up)) * clamp(0.2 / blur, 0.0, 1.0) * wall);
			color = mix(color, pale(color), smoothstep(clapboard - 0.07 - blur, clapboard - 0.07, up) * clamp(0.15 / blur, 0.0, 1.0) * wall * (surface > 0 ? 0.0 : 0.45));
		}
		color = grained(color, at, shine > 0.0 && surface < 3 ? 0.0 : 0.75, away);
		float worn = (1.0 - baked.g) * worn_amount * step(shine, 0.3) * (surface > 0 ? 0.0 : 1.0);
		color = mix(color, pale(pale(color)), smoothstep(0.46, 0.54, worn * (0.55 + drawn.b * 0.9)) * 0.75);
	}
	color = form(color, normalize(world_way), baked.r);
	float square_on = max(side.x, side.z) / max(length(way), 0.0001);
	float glint = shine > 0.0 && worn_amount > 0.5 && surface != 1 && surface != 3 ? shines(at, 4.6, 6.0) * smoothstep(0.80, 0.86, square_on) : 0.0;
	ALBEDO = mix(color, vec3(0.93, 0.98, 1.0), glint);
	EMISSION = ALBEDO * glint * 0.25;
	found = lay(at, smoothstep(0.60, 0.70, 1.0 - baked.g) * smoothstep(0.55, 0.65, baked.r) * smoothstep(-0.3, 0.0, world_way.y) * step(clapboard, 0.0), 0.0, NORMAL, VIEW, VERTEX);
	felt = touched(NORMAL, VERTEX, at, 1.0, is_tin ? 1 : stuff);
	AO = shade_depth();
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
