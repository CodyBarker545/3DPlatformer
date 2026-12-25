shader_type spatial;
#include "res://Assets/Materials/PaintedStep.gdshaderinc"

// Lids, planks, shelves and floors on plain blocks. Painted to match the fish boxes they sit on: broad tan boards with flaked
// teal, rubbed pale edges and dark ends, from the same painted sheet as the deck (WharfBoards.png). Lighter and warmer than
// the deck, so a place to land still stands out from the floor below.
uniform sampler2D boards : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 tint = vec3(1.08, 0.98, 0.88);
uniform float bright = 0.215; // Every board is brought near this. The deck uses 0.17.
uniform float board_width = 0.95;
uniform float board_length = 9.0;
uniform float gap = 0.013;
uniform float nail = 0.03;
uniform bool in_world = true; // Off for things that move or tilt, or the paint would swim.
uniform float punch : hint_range(0.0, 2.0) = 1.35; // Strength of the painted light and dark. 1 is as drawn.
uniform float rub : hint_range(0.0, 1.0) = 0.8; // Pale, ragged board edges.
uniform float shade_ends : hint_range(0.0, 1.0) = 0.55; // How dark boards go toward their ends.
varying vec3 place;
varying vec3 way;

// Average brightness of each painted board: silver, warm, pale, tarred, knotted, teal flakes.
const float AVERAGE[6] = float[6](0.24, 0.166, 0.42, 0.054, 0.253, 0.137);
const float SHARE[6] = float[6](1.04, 1.0, 1.08, 0.86, 1.02, 0.95);

float hash(vec2 p) {
	uvec2 q = uvec2(ivec2(p));
	uint n = (q.x * 1597334673u) ^ (q.y * 3812015801u);
	n = (n ^ (n >> 15u)) * 2246822519u;
	n ^= n >> 13u;
	return float(n & 16777215u) / 16777215.0;
}

// Smooth noise, 0 to 1.
float drift(vec2 p) {
	vec2 cell = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(cell), hash(cell + vec2(1.0, 0.0)), f.x), mix(hash(cell + vec2(0.0, 1.0)), hash(cell + vec2(1.0, 1.0)), f.x), f.y);
}

void vertex() {
	place = in_world ? (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz : VERTEX;
	way = in_world ? MODEL_NORMAL_MATRIX * NORMAL : NORMAL;
}

void fragment() {
	vec3 side = abs(way);
	bool top = side.y > max(side.x, side.z);
	vec2 at = top ? place.xz : (side.x > side.z ? place.zy : place.xy); // x along the board, y across.
	float width = top ? board_width : 0.45;
	float row = floor(at.y / width);
	float along = at.x + hash(vec2(row, 3.0)) * board_length;
	float piece = floor(along / board_length);
	float id = hash(vec2(row + 17.0, piece + 5.0));
	float pick = hash(vec2(row + 41.0, piece + 23.0));
	// Mostly warm and flaked teal like the boxes. No tarred boards: those look like a hole in a small lid.
	int strip = pick < 0.50 ? 1 : (pick < 0.70 ? 5 : (pick < 0.92 ? 2 : 0));
	vec2 local = vec2(along - piece * board_length, at.y - row * width);
	float turn = id < 0.5 ? 1.0 : -1.0;
	float run = local.x / (board_width * 12.14); // The painted strip is about 12 times as long as it is wide.
	run = turn > 0.0 ? run : 1.0 - run;
	vec2 uv = vec2(clamp(run, 0.002, 0.998), (float(strip) * 128.0 + 24.0 + clamp(local.y / width, 0.0, 1.0) * 88.0) / 768.0);
	// Steps between boards must not reach the mip choice, or each join would draw a blurred seam.
	vec2 scale = vec2(turn / (board_width * 12.14), 88.0 / 768.0 / width);
	vec3 paint = textureGrad(boards, uv, dFdx(at) * scale, dFdy(at) * scale).rgb;
	float average = AVERAGE[strip];
	float teal = smoothstep(0.01, 0.05, paint.g - paint.r);
	float light = dot(paint, vec3(0.3, 0.59, 0.11)) / average;
	paint *= pow(max(light, 0.01), punch - 1.0);
	stroke_tone = 0.65 + clamp((dot(paint, vec3(0.3, 0.59, 0.11)) - average) * 0.6, -0.15, 0.12);
	vec3 color = paint * (strip == 5 ? vec3(0.98, 0.97, 0.92) : tint) * bright * SHARE[strip] / average * (0.94 + 0.12 * hash(vec2(row + 7.0, piece + 61.0)));
	color = mix(color, vec3(0.068, 0.235, 0.205) * (0.55 + 0.4 * light), teal); // The boxes' own teal.
	color *= top ? 1.0 : 0.8;
	float across = top ? min(local.y, board_width - local.y) : 1.0; // The thin side of a lid is one board.
	float ends = min(local.x, board_length - local.x);
	float edge = min(across, ends);
	float soft = max(max(fwidth(at.x), fwidth(at.y)), 0.004);
	float wobble = gap * (0.7 + 0.6 * smoothstep(0.0, average * 2.0, paint.g));
	float rough = drift(vec2(at.x * 1.6, at.y * 9.0)) * 0.6 + drift(vec2(at.x * 5.0, at.y * 21.0)) * 0.4;
	color *= mix(vec3(1.0), vec3(0.50, 0.41, 0.52), smoothstep(1.5, 0.1, ends + rough * 0.9) * shade_ends);
	float band = 0.012 + 0.13 * smoothstep(0.42, 0.85, rough);
	color = mix(color, vec3(0.62, 0.50, 0.35) * bright * 2.6, (1.0 - smoothstep(band, band + soft + 0.01, edge)) * rub);
	color *= way.y < -0.5 ? vec3(0.44, 0.35, 0.57) : vec3(1.0); // Nothing lights the underside of a deck.
	// Thin far lines fade to their average instead of shimmering.
	float line = (1.0 - smoothstep(wobble, wobble + soft, edge)) * clamp(gap * 3.0 / soft, 0.0, 1.0);
	vec2 spot = vec2(ends - 0.26, abs(local.y - board_width * 0.5) - board_width * 0.27);
	line = max(line, float(top) * (1.0 - smoothstep(nail, nail + soft, length(spot))) * clamp(nail * 2.0 / soft, 0.0, 1.0));
	ALBEDO = mix(color, ink_color, line * 0.9);
	EMISSION = ALBEDO * shade_tint * 0.10;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
