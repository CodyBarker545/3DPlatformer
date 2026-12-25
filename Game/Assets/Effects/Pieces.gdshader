shader_type particles;
render_mode disable_velocity, disable_force;
// Lays out the few big pieces of one burst: evenly round a ring or a fan, out fast and then slowing.
// Every place is worked out from the piece's number and age, so a ring is always a ring.
// The node's scale sizes the whole burst. CUSTOM: roll, age 0 to 1, a random number, 1 for the piece in the middle.

uniform float count = 8.0; // The node's Amount.
uniform float arc_degrees = 360.0; // Less than 360 is a fan toward the node's front (-Z, or up when flat).
uniform bool flat_ring = false; // Lies in the node's XY plane, facing its Z, instead of round its feet.
uniform float start_out = 0.3;
uniform float travel = 0.6;
uniform float lift = 0.12;
uniform float rise = 0.15;
uniform float drop = 0.0; // Metres it falls by the end.
uniform float smallest = 0.2; // Half the width of a piece.
uniform float largest = 0.3;
uniform float middle = 0.0; // Half the width of one still piece in the middle. 0 has none.
uniform float uneven = 0.6; // How far pieces stray from even spacing.

float pick(float number, uint seed) {
	return fract(sin(number * 12.9898 + float(seed % 997u) * 7.233) * 43758.5453);
}

void start() {
	CUSTOM = vec4(0.0);
}

void process() {
	float id = float(INDEX);
	float used = max(1.0, floor(count * AMOUNT_RATIO + 0.5));
	float age = CUSTOM.y + DELTA / LIFETIME;
	bool still = middle > 0.0 && INDEX == 0u;
	if (middle > 0.0) {
		used -= 1.0;
		id -= 1.0;
	}
	float a = pick(id + 1.0, RANDOM_SEED);
	float b = pick(id + 31.0, RANDOM_SEED);
	float c = pick(id + 67.0, RANDOM_SEED);
	float t = min(age, 1.0);
	float out_way = 1.0 - pow(1.0 - t, 3.0);
	float pop = 1.0 - pow(1.0 - min(t * 5.0, 1.0), 2.0);

	float turn = radians(arc_degrees) * ((id + 0.5 + (a - 0.5) * uneven) / max(used, 1.0) - 0.5);
	vec3 way = flat_ring ? vec3(sin(turn), cos(turn), 0.0) : vec3(sin(turn), 0.0, -cos(turn));
	vec3 up = flat_ring ? vec3(0.0, 0.0, 1.0) : vec3(0.0, 1.0, 0.0);
	vec3 at = way * (start_out + travel * out_way * mix(0.75, 1.15, b)) + up * (lift + rise * out_way);
	float size = mix(smallest, largest, c) * mix(0.45, 1.0, pop);
	if (still) {
		at = vec3(0.0);
		size = middle * mix(0.4, 1.0, pop);
	}
	mat3 frame = mat3(EMISSION_TRANSFORM);
	TRANSFORM = mat4(vec4(frame[0] * size, 0.0), vec4(frame[1] * size, 0.0), vec4(frame[2] * size, 0.0),
		EMISSION_TRANSFORM * vec4(at, 1.0) - vec4(0.0, drop * t * t, 0.0, 0.0));
	CUSTOM = vec4(still ? (a - 0.5) * 0.5 : flat_ring ? -turn : (b - 0.5) * 0.8, age, c, still ? 1.0 : 0.0);
	COLOR = vec4(1.0);
	if (age > 1.0)
		ACTIVE = false;
}
