shader_type spatial;
#include "res://Assets/Materials/PaintedStep.gdshaderinc"

// For Meshy props whose own colours are already right: keeps them, and adds the shared brushwork and stepped light.
uniform sampler2D paint : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D mask : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float metres = 4.0;
uniform float glow = 0.0; // Where the picture is see-through (alpha 0.3) it shines by itself: hooks, windows, lamps.
varying vec3 place;
varying vec3 way;

void vertex() {
	place = VERTEX;
	way = NORMAL;
}

void fragment() {
	vec3 side = abs(way);
	vec2 at = side.y > max(side.x, side.z) ? place.xz : (side.x > side.z ? place.zy : place.xy + 1.7);
	stroke_tone = texture(mask, at / metres).r;
	vec4 color = texture(paint, UV);
	ALBEDO = color.rgb * (0.72 + 0.50 * stroke_tone);
	EMISSION = ALBEDO * (shade_tint * 0.10 + glow * (1.0 - color.a) / 0.7);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
