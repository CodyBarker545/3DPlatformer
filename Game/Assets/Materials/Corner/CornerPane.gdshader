shader_type spatial;

// Old window glass: it mirrors the sky, and a lamp is on inside.
uniform vec3 glass : source_color = vec3(0.10, 0.11, 0.13);
uniform vec3 lamp : source_color = vec3(1.0, 0.62, 0.22);
uniform float glow = 0.75;

void fragment() {
	vec2 at = UV - vec2(0.5, 0.42);
	float near = 1.0 - smoothstep(0.05, 0.75, length(at * vec2(1.0, 1.2)));
	ALBEDO = glass;
	EMISSION = lamp * glow * mix(0.35, 1.0, near);
	ROUGHNESS = 0.08;
	SPECULAR = 0.6;
}
