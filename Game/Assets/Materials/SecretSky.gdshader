shader_type spatial;
// The inside of a big ball round the secret room: a deep blue sky with stars and slow northern lights.
render_mode unshaded, shadows_disabled, fog_disabled;

uniform vec3 low : source_color = vec3(0.16, 0.2, 0.5);
uniform vec3 high : source_color = vec3(0.05, 0.06, 0.24);
uniform vec3 green : source_color = vec3(0.3, 0.95, 0.6);
uniform vec3 violet : source_color = vec3(0.65, 0.4, 0.95);
varying vec3 way;

float hash(vec3 p) { return fract(sin(dot(p, vec3(12.99, 78.23, 37.72))) * 43758.55); }

void vertex() { way = VERTEX; }

void fragment() {
	vec3 d = normalize(way);
	vec3 color = mix(low, high, smoothstep(-0.5, 0.7, d.y));
	vec3 cell = d * 60.0;
	float star = hash(floor(cell));
	float dot_shape = 1.0 - smoothstep(0.1, 0.3, length(fract(cell) - 0.5));
	color += vec3(1.0, 0.96, 0.85) * step(0.985, star) * dot_shape;
	float turn = atan(d.x, d.z);
	for (int i = 0; i < 2; i++) {
		float k = float(i);
		float height = 0.22 + 0.2 * k + 0.09 * sin(turn * (3.0 + k) + TIME * 0.12 + k * 2.0) + 0.04 * sin(turn * 9.0 - TIME * 0.2);
		float up = d.y - height;
		float band = smoothstep(-0.015, 0.02, up) * exp(-max(up, 0.0) * 9.0);
		band *= 0.65 + 0.35 * sin(turn * 46.0 + sin(turn * 7.0) * 3.0 + TIME * 0.4);
		color += mix(green, violet, clamp(up * 5.0 + 0.4 * k, 0.0, 1.0)) * band * 0.75;
	}
	ALBEDO = color;
}
