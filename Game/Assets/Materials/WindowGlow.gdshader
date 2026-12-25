shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;

// Lamplight behind old glass: bright and pale low in the middle where the lamp stands, amber at the edges, in brush strokes.
uniform vec3 lamp : source_color = vec3(1.0, 0.84, 0.42);
uniform vec3 room : source_color = vec3(0.90, 0.46, 0.12);
uniform float strength = 1.15;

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

void fragment() {
	vec2 lean = vec2(UV.x + UV.y * 0.35, UV.y);
	float stroke = noise(lean * vec2(9.0, 2.2)) - 0.5;
	float glow = 1.0 - distance(UV, vec2(0.5, 0.6)) * 1.25 + stroke * 0.45;
	vec3 color = mix(room, lamp, smoothstep(0.30, 0.42, glow) * 0.6 + smoothstep(0.62, 0.72, glow) * 0.4);
	ALBEDO = color * strength;
}
