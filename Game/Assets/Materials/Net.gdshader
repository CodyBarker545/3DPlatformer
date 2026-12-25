shader_type spatial;
render_mode cull_disabled;

// A fishing net as diamonds of cord with knots. UV is in metres; UV2.x is how far the wind may move it.
uniform vec3 cord : source_color = vec3(0.36, 0.52, 0.42);
uniform vec3 dry : source_color = vec3(0.66, 0.66, 0.47);
uniform float mesh_size = 0.52;
uniform float cord_width = 0.045;
uniform float sway = 0.14;

void vertex() {
	float gust = sin(TIME * 0.9 + VERTEX.x * 0.6 + VERTEX.z * 0.5) + 0.5 * sin(TIME * 2.1 + VERTEX.y);
	VERTEX += NORMAL * gust * sway * UV2.x;
}

void fragment() {
	vec2 at = vec2(UV.x + UV.y * 0.75, UV.x - UV.y * 0.75) / mesh_size;
	vec2 off = abs(fract(at) - 0.5);
	vec2 to_line = 0.5 - off;
	vec2 pixel = fwidth(at);
	vec2 width = max(vec2(cord_width / mesh_size), pixel * 0.6);
	float knot = 1.0 - step(cord_width / mesh_size * 2.3, length(to_line));
	float line = max(step(to_line.x, width.x), step(to_line.y, width.y));
	if (max(line, knot) < 0.5) {
		discard;
	}
	ALBEDO = mix(cord, dry, smoothstep(0.3, 0.9, 0.5 + 0.5 * sin(UV.x * 1.7 + sin(UV.y * 1.3) * 2.0))) * (knot > 0.5 ? 0.7 : 1.0);
	ROUGHNESS = 0.95;
	SPECULAR = 0.1;
}
