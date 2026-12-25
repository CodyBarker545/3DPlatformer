shader_type spatial;

// The storm lantern: its orange glass shines, its iron does not.
uniform sampler2D paint : source_color, filter_linear_mipmap_anisotropic;
uniform vec3 flame : source_color = vec3(1.0, 0.70, 0.28);
uniform float strength = 1.3;

void fragment() {
	vec3 color = texture(paint, UV).rgb;
	float glass = smoothstep(0.10, 0.28, color.r - color.b);
	ALBEDO = color * (1.0 - glass);
	EMISSION = mix(color, flame, 0.65) * glass * strength;
	ROUGHNESS = 0.75;
	SPECULAR = 0.3;
}
