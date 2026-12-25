shader_type spatial;
#include "res://Assets/Materials/PaintedStep.gdshaderinc"

// For a prop whose picture is fully painted already, shadows, strokes and all. Only the shared stepped light is added.
uniform sampler2D picture : source_color, filter_linear_mipmap_anisotropic;

void fragment() {
	ALBEDO = texture(picture, UV).rgb;
	stroke_tone = 0.60 + (dot(ALBEDO, vec3(0.33)) - 0.2) * 0.5;
	EMISSION = ALBEDO * shade_tint * 0.16;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
