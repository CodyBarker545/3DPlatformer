shader_type spatial;
#include "res://Assets/Materials/PaintedStep.gdshaderinc"

// Real boards wearing the painted sheet WharfBoards.png. Tools/build_wharf_boards.gd picks each board's strip and tint,
// and puts the strip's own average brightness in the vertex alpha, so strokes and not whole boards break up the light.
uniform sampler2D boards : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float wet : hint_range(0.0, 1.0) = 0.1;
uniform float calm : hint_range(0.0, 1.0) = 0.25;
uniform vec3 far_color : source_color = vec3(0.47, 0.425, 0.42); // The boards' average. Far off they melt into it, so gaps cannot shimmer.
uniform float fade_from = 10.0;
uniform float fade_to = 45.0;

void fragment() {
	vec3 paint = texture(boards, UV).rgb;
	paint = mix(paint, vec3(COLOR.a), calm); // Softens the paint's own light and dark.
	stroke_tone = 0.65 + clamp((dot(paint, vec3(0.3, 0.59, 0.11)) - COLOR.a) * 0.6, -0.15, 0.12);
	float far = smoothstep(fade_from, fade_to, length(VERTEX));
	stroke_tone = mix(stroke_tone, 0.65, far);
	ALBEDO = mix(paint * COLOR.rgb * COLOR.rgb * 8.0, far_color, far * 0.85);
	EMISSION = ALBEDO * shade_tint * 0.10;
	ROUGHNESS = mix(1.0, 0.45, wet);
	SPECULAR = 0.5 * wet;
}
