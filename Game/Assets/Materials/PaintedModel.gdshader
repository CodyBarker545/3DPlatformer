shader_type spatial;
#include "res://Assets/Materials/PaintedStep.gdshaderinc"

// Repaints any Meshy prop. Every texel of its own soft picture snaps to the nearest of six keys and takes that key's paint,
// so blurred borders turn into clean brushed ones. Sharp strokes come from a tiling mask laid on in metres.
uniform sampler2D parts : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D mask : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 keys[6] : source_color; // Colors found in the model's picture.
uniform vec3 paints[6] : source_color; // What each one becomes.
uniform vec3 under : source_color = vec3(0.50, 0.40, 0.38); // Bare wood or rust where paint has flaked.
uniform float under_amount : hint_range(0.0, 1.0) = 0.6;
uniform float metres = 4.0;
uniform float brush = 0.10; // How ragged the borders between paints are.
uniform float groove_at = 0.02; // Darker than this in the picture is a seam, drawn as ink.
uniform bool grain_along_x = false; // For boats and other long things.
uniform float clapboard = 0.0; // Metres between level lapped boards on house walls. The first two keys are the wall.
uniform float shine = 0.0; // Pale wet strokes. Only on things the tongue slips off.
uniform sampler2D shade : hint_default_white, filter_linear_mipmap_anisotropic; // From bake_shade.py. R open to the sky, G 0 on worn edges.
uniform float keep : hint_range(0.0, 1.0) = 0.0; // How much of the model's own painted detail shows.
uniform vec3 worn : source_color = vec3(0.86, 0.76, 0.61); // Rubbed edges.
uniform float worn_amount : hint_range(0.0, 1.0) = 0.75;
uniform vec3 hidden : source_color = vec3(0.44, 0.35, 0.57); // What shade is multiplied by.
uniform float roof_above = 0.0; // Metres. Slopes higher than this on the model are drawn as tin sheets. 0 is off.
varying vec3 place;
varying vec3 way;

float hash(vec2 p) {
	uvec2 q = uvec2(ivec2(p));
	uint n = (q.x * 1597334673u) ^ (q.y * 3812015801u);
	n = (n ^ (n >> 15u)) * 2246822519u;
	n ^= n >> 13u;
	return float(n & 16777215u) / 16777215.0;
}

// One roof of overlapping tin sheets, drawn in metres: x along the eaves, y up the slope.
vec3 tin(vec2 at, vec2 blur, vec3 paint, out float line) {
	const vec2 sheet = vec2(1.75, 2.7);
	const float rib = 0.35;
	at.y += 0.05 * sin(at.x * 1.3) + 0.03 * sin(at.x * 4.1); // Hand-cut, not ruled.
	float row = floor(at.y / sheet.y);
	float shift = at.x + hash(vec2(row, 71.0)) * sheet.x;
	float column = floor(shift / sheet.x);
	vec2 id = vec2(column + 40.0, row + 9.0);
	vec2 local = vec2(shift - column * sheet.x, at.y - row * sheet.y);
	float tone = hash(id);
	vec3 color = tone < 0.45 ? vec3(0.150, 0.245, 0.285) : (tone < 0.75 ? vec3(0.105, 0.180, 0.230) : (tone < 0.92 ? vec3(0.205, 0.310, 0.325) : vec3(0.245, 0.215, 0.195)));
	color *= 0.70 + 0.45 * paint.r;
	// Ribs down the sheet: a lit side and a dark side.
	float wave = fract(local.x / rib);
	float near = clamp(rib * 0.25 / max(blur.x, 0.001) - 0.5, 0.0, 1.0);
	color *= 1.0 + near * (0.20 * smoothstep(0.10, 0.22, wave) * (1.0 - smoothstep(0.30, 0.42, wave)) - 0.24 * smoothstep(0.62, 0.74, wave) * (1.0 - smoothstep(0.86, 0.98, wave)));
	// Rust creeps up from the foot of some sheets, in thin streaks along the ribs.
	float reach = (hash(id + 13.0) - 0.45) * 0.8 * (0.35 + 0.65 * hash(vec2(floor(shift / (rib * 0.5)), row + 50.0)));
	float rust = 1.0 - smoothstep(reach - 0.05, reach + 0.05, local.y + (paint.r - 0.65) * 0.5);
	color = mix(color, vec3(0.27, 0.10, 0.05) * (0.7 + 0.5 * paint.r), rust * 0.85);
	// The sheet above throws shade on this one, and this one's own foot catches light.
	color *= mix(vec3(0.50, 0.42, 0.62), vec3(1.0), smoothstep(0.05, 0.26, sheet.y - local.y));
	color = mix(color, color * 1.6 + 0.03, (1.0 - smoothstep(0.09, 0.10 + blur.y, local.y)) * (1.0 - rust));
	float foot = 0.045 + 0.02 * paint.r;
	float seam = 0.022;
	line = (1.0 - smoothstep(foot, foot + blur.y, local.y)) * clamp(foot * 3.0 / blur.y, 0.0, 1.0);
	float side = min(local.x, sheet.x - local.x);
	line = max(line, (1.0 - smoothstep(seam, seam + blur.x, side)) * clamp(seam * 3.0 / blur.x, 0.0, 1.0));
	vec2 nail = vec2((fract(local.x / (rib * 2.0)) - 0.5) * rib * 2.0, local.y - 0.22);
	line = max(line, (1.0 - smoothstep(0.03, 0.03 + max(blur.x, blur.y), length(nail))) * clamp(0.08 / max(blur.x, blur.y), 0.0, 1.0));
	return color;
}

void vertex() {
	vec3 size = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
	place = VERTEX * size;
	way = NORMAL / size;
}

void fragment() {
	vec3 side = abs(way);
	vec2 at = side.y > max(side.x, side.z) ? place.xz : (side.x > side.z ? place.zy : place.xy + 1.7);
	bool lapped = clapboard > 0.0 && side.y < max(side.x, side.z);
	if (lapped || grain_along_x && side.x < max(side.y, side.z)) {
		at = at.yx;
	}
	vec3 paint = texture(mask, at / metres).rgb;
	stroke_tone = paint.r;
	vec3 part = texture(parts, UV).rgb;
	vec3 look = sqrt(part) + (paint.r - 0.65) * brush;
	vec3 color = vec3(0.0);
	float total = 0.0;
	float walls = 0.0;
	for (int i = 0; i < 6; i++) {
		vec3 away = look - sqrt(keys[i]);
		float weight = exp(-dot(away, away) * 260.0) + 1e-9;
		color += paints[i] * weight;
		total += weight;
		walls += i < 2 ? weight : 0.0;
	}
	color /= total;
	const vec3 eye = vec3(0.3, 0.59, 0.11);
	float detail = clamp(dot(part, eye) / max(dot(textureLod(parts, UV, 3.0).rgb, eye), 0.004), 0.45, 1.6);
	color *= mix(1.0, detail, keep);
	color = mix(color, under, paint.g * under_amount);
	color *= 0.62 + 0.55 * paint.r;
	color = mix(color, vec3(0.86, 0.94, 0.97), smoothstep(0.74, 0.78, paint.r) * shine);
	vec2 slope = vec2(place.z, place.y * 1.5);
	vec2 blur = max(fwidth(slope), vec2(0.004));
	vec3 lie = normalize(way);
	bool roof = roof_above > 0.0 && place.y > roof_above && lie.y > 0.28 && lie.y < 0.96 && abs(lie.x) > abs(lie.z) * 1.4;
	float tin_line = 0.0;
	if (roof) {
		paint = texture(mask, slope.yx / metres).rgb;
		stroke_tone = paint.r;
		color = tin(slope, blur, paint, tin_line);
	}
	vec2 baked = texture(shade, UV).rg;
	color = mix(color, worn, (roof ? 0.0 : 1.0 - baked.g) * worn_amount * smoothstep(0.55, 0.70, paint.r));
	color *= mix(hidden, vec3(1.0), smoothstep(0.10, 0.92, baked.r));
	float groove = 1.0 - smoothstep(groove_at * 0.5, groove_at, max(part.r, max(part.g, part.b)));
	if (lapped) {
		float up = fract(place.y / clapboard) * clapboard;
		float soft = max(fwidth(place.y), 0.004);
		groove = max(groove, (1.0 - smoothstep(0.07, 0.07 + soft, up)) * step(0.5, walls / total) * clamp(0.2 / soft, 0.0, 1.0));
	}
	ALBEDO = mix(color, ink_color, (roof ? tin_line : max(paint.b, groove)) * 0.9);
	EMISSION = ALBEDO * shade_tint * 0.10;
	ROUGHNESS = mix(1.0, 0.2, shine);
	SPECULAR = shine * 0.5;
}
