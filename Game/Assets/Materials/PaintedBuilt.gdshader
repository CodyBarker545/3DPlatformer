shader_type spatial;
#include "res://Assets/Materials/PaintedStep.gdshaderinc"

// For our own simple props: the paint is in the vertex colours, and UV is metres with the grain running along V.
uniform sampler2D mask : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float metres = 2.2;
uniform float under_amount : hint_range(0.0, 1.0) = 0.45;

void fragment() {
	vec3 stroke = texture(mask, UV / metres).rgb;
	stroke_tone = stroke.r;
	vec3 color = mix(COLOR.rgb, COLOR.rgb * 0.45 + vec3(0.11, 0.075, 0.055), stroke.g * under_amount);
	color *= 0.42 + 0.58 * stroke.r;
	ALBEDO = mix(color, ink_color, stroke.b * 0.8);
	EMISSION = ALBEDO * shade_tint * 0.10;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
