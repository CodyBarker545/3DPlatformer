shader_type spatial;
render_mode cull_disabled;
#include "res://Assets/Materials/PaintedStep.gdshaderinc"

// Loose boards and tin sheets. UV is metres from the left edge and along. UV2 is (width, a random number per board).
uniform sampler2D mask : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 color_a : source_color = vec3(0.61, 0.16, 0.13);
uniform vec3 color_b : source_color = vec3(0.52, 0.12, 0.12);
uniform vec3 color_c : source_color = vec3(0.70, 0.23, 0.17);
uniform vec3 under : source_color = vec3(0.50, 0.33, 0.31); // Bare wood, or rust.
uniform float under_amount : hint_range(0.0, 1.0) = 1.0;
uniform float metres = 5.0;
uniform float edge_ink = 0.055;

void fragment() {
	float id = UV2.y;
	vec2 at = vec2(UV.x + id * 37.0, UV.y + id * 91.0) / metres;
	vec3 paint = texture(mask, at).rgb;
	stroke_tone = paint.r;
	vec3 color = id < 0.36 ? color_a : (id < 0.7 ? color_b : color_c);
	color = mix(color, under, paint.g * under_amount);
	color *= 0.62 + 0.55 * paint.r;
	color *= mix(vec3(0.40, 0.31, 0.54), vec3(1.0), smoothstep(0.12, 0.80, COLOR.r)); // Baked shade: under eaves and porch. White if the model has none.
	float side = min(UV.x, UV2.x - UV.x);
	float wobble = edge_ink * (0.5 + 1.1 * paint.r);
	float soft = max(fwidth(UV.x), 0.004);
	color = mix(color, color * 1.35 + 0.04, (1.0 - smoothstep(wobble * 2.2, wobble * 2.2 + soft, side)) * 0.7);
	float line = max(1.0 - smoothstep(wobble, wobble + soft, side), paint.b);
	ALBEDO = mix(color, ink_color, line * 0.92);
	AO = 1.0;
	EMISSION = ALBEDO * shade_tint * 0.10;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
