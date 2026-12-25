shader_type spatial;
#include "res://Assets/Styles/Cartoon/Cartoon.gdshaderinc"

// The fish box. Its cleaned picture says what is wood and what is teal, and which of three tones each plank gets.
uniform sampler2D picture : source_color, filter_linear_mipmap_anisotropic;
uniform vec3 wood : source_color = vec3(0.575, 0.475, 0.375);
uniform vec3 teal : source_color = vec3(0.20, 0.51, 0.47);
varying vec3 world_way;

void vertex() {
	world_way = MODEL_NORMAL_MATRIX * NORMAL;
}

void fragment() {
	vec3 paint = texture(picture, UV, 1.0).rgb;
	float flake = smoothstep(0.02, 0.06, paint.g - paint.r);
	float tone = sqrt(gray(paint));
	vec3 color = mix(wood, teal, flake);
	vec3 dark = color * vec3(0.50, 0.40, 0.50);
	color = mix(dark, color, smoothstep(0.16, 0.30, tone));
	color = mix(color, pale(color), smoothstep(0.42, 0.56, tone) * 0.6);
	ALBEDO = form(color, normalize(world_way), 1.0);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
