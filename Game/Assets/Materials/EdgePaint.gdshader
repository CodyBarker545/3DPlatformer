shader_type spatial;

// Paint along the rim of a flat top: worn gold where he must land or catch, a brushed ink line where an edge is only solid.
// Either on its own block a hair bigger than the real one, or as the Material Overlay of the block itself (then set lift),
// where the line follows the block when it is resized.
uniform vec3 color : source_color = vec3(0.045, 0.05, 0.11);
uniform vec3 worn : source_color = vec3(0.045, 0.05, 0.11);
uniform float across = 0.09; // Metres of paint in from the rim.
uniform float drop = 0.05; // Metres of paint down the side.
uniform float chips : hint_range(0.0, 1.0) = 0.0;
uniform float lift = 0.0; // Metres to stand off the block it is laid over.
uniform float shown : hint_range(0.0, 1.0) = 1.0; // 0 draws nothing.
uniform float shine = 0.0; // Keeps gold readable in the shade.
varying vec3 at;
varying vec3 way;
varying vec3 half_size;

float hash(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

void vertex() {
	vec3 size = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
	VERTEX += sign(VERTEX) * lift / size;
	at = VERTEX * size;
	half_size = abs(at); // Every point of a plain block is a corner.
	way = NORMAL;
	VERTEX *= step(0.5, shown);
}

void fragment() {
	vec2 rim = half_size.xz - abs(at.xz);
	vec2 spot = at.xz + at.y * 0.7 + half_size.xz * 3.1;
	float rough = noise(spot * 2.3) * 0.6 + noise(spot * 7.0 + 19.0) * 0.4;
	float reach = way.y > 0.5 ? min(rim.x, rim.y) / across : (half_size.y - at.y) / drop;
	if (way.y < -0.5 || reach > 0.55 + rough * 0.9) {
		discard;
	}
	float chip = noise(spot * vec2(3.0, 3.6) + 50.0) * 0.55 + noise(spot * 11.0) * 0.45;
	if (chip < chips * (0.35 + 0.45 * clamp(reach, 0.0, 1.0))) {
		discard;
	}
	vec3 paint = mix(worn, color, smoothstep(0.38, 0.46, noise(spot * vec2(1.6, 5.0) + 90.0) * 0.6 + chip * 0.4));
	ALBEDO = paint;
	EMISSION = paint * shine;
	ROUGHNESS = 0.9;
	SPECULAR = 0.15;
}
