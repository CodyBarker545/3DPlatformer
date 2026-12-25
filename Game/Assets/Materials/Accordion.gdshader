shader_type spatial;
#include "res://Assets/Materials/PaintedStep.gdshaderinc"
#include "res://Assets/Materials/AccordionBend.gdshaderinc"

// The squeezebox. The gold folds of its bellows shine once the flies are in; the boxes stay painted.
uniform sampler2D paint : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D mask : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 flame : source_color = vec3(1.0, 0.50, 0.10);
uniform float strength = 1.3;
uniform float metres = 2.5;
varying vec3 place;
varying float angle;

void vertex() {
	place = VERTEX;
	angle = bend(VERTEX, NORMAL);
}

void fragment() {
	vec3 stroke = texture(mask, (place.xy + place.zz * 0.7) / metres).rgb;
	stroke_tone = stroke.r;
	vec3 color = texture(paint, UV).rgb;
	float folds = smoothstep(LEFT, LEFT + 0.02, angle) * (1.0 - smoothstep(RIGHT - 0.02, RIGHT, angle));
	float glow = folds * smoothstep(0.06, 0.25, color.r - color.b);
	ALBEDO = color * (0.70 + 0.45 * stroke.r);
	EMISSION = ALBEDO * shade_tint * 0.10 + mix(color, flame, 0.8) * glow * strength;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
