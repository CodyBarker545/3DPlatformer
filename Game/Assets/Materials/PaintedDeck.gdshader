shader_type spatial;
#include "res://Assets/Materials/PaintedStep.gdshaderinc"

// Decks, planks, posts and metal chutes on plain blocks: separate boards with ink gaps, joints and nails, sharp at any size.
uniform sampler2D mask : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 color_a : source_color;
uniform vec3 color_b : source_color;
uniform vec3 color_c : source_color;
uniform vec3 under : source_color;
uniform float under_amount : hint_range(0.0, 1.0) = 0.6;
uniform float board_width = 1.0;
uniform float board_length = 9.0;
uniform float metres = 5.0;
uniform float gap = 0.035; // Metres of ink either side of a join.
uniform float nail = 0.045;
uniform float nail_step = 0.0; // Metres between rivets along a join. 0 means two nails at each board end.
uniform bool in_world = true; // Off for things that move or tilt, or the paint would swim.
uniform bool upright = false; // Posts: boards run up the sides.
uniform float wet = 0.0; // Sky shine on the deck.
uniform float shine = 0.0; // Pale wet strokes. Only on things the tongue slips off.
varying vec3 place;
varying vec3 way;

float hash(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

void vertex() {
	place = in_world ? (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz : VERTEX;
	way = in_world ? MODEL_NORMAL_MATRIX * NORMAL : NORMAL;
}

void fragment() {
	vec3 side = abs(way);
	bool top = side.y > max(side.x, side.z);
	vec2 at = top ? place.xz : (side.x > side.z ? place.zy : place.xy); // x along the board, y across.
	if (upright && !top) {
		at = at.yx;
	}
	float row = floor(at.y / board_width);
	float along = at.x + hash(vec2(row, 3.0)) * board_length;
	float piece = floor(along / board_length);
	float id = hash(vec2(row + 17.0, piece + 5.0));
	vec2 local = vec2(along - piece * board_length, at.y - row * board_width);
	vec3 paint = texture(mask, vec2(local.y + id * 37.0, along + id * 91.0) / metres).rgb;
	stroke_tone = paint.r;
	vec3 color = id < 0.4 ? color_a : (id < 0.72 ? color_b : color_c);
	color = mix(color, under, paint.g * under_amount);
	color *= 0.62 + 0.55 * paint.r;
	color = mix(color, vec3(0.86, 0.94, 0.97), smoothstep(0.74, 0.78, paint.r) * shine);
	float across = min(local.y, board_width - local.y);
	float ends = min(local.x, board_length - local.x);
	float edge = min(across, ends);
	float soft = max(max(fwidth(at.x), fwidth(at.y)), 0.004);
	float wobble = gap * (0.45 + 1.1 * paint.r);
	color = mix(color, color * 1.3 + 0.03, (1.0 - smoothstep(wobble * 2.4, wobble * 2.4 + soft, edge)) * 0.6);
	// Thin far lines fade to their average instead of shimmering.
	float line = (1.0 - smoothstep(wobble, wobble + soft, edge)) * clamp(gap * 3.0 / soft, 0.0, 1.0);
	vec2 spot = nail_step > 0.0 ? vec2(abs(fract(along / nail_step) - 0.5) * nail_step, across - 0.17)
			: vec2(ends - 0.2, abs(local.y - board_width * 0.5) - board_width * 0.26);
	line = max(line, (1.0 - smoothstep(nail, nail + soft, length(spot))) * clamp(nail * 2.0 / soft, 0.0, 1.0));
	ALBEDO = mix(color, ink_color, max(line, paint.b) * 0.9);
	EMISSION = ALBEDO * shade_tint * 0.10;
	ROUGHNESS = mix(1.0, 0.35, max(wet, shine));
	SPECULAR = 0.5 * max(wet, shine);
}
