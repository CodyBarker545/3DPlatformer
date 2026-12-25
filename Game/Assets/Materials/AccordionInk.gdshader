shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled, depth_draw_opaque;
#include "res://Assets/Materials/AccordionBend.gdshaderinc"

// Ink.gdshader for the squeezebox: the same line, bent with the bellows.
uniform vec3 color : source_color = vec3(0.045, 0.05, 0.11);
uniform float pixels = 1.0; // At 720 lines. It scales with the window.
uniform float thinnest = 0.004; // Metres.
uniform float thickest = 0.045;

void vertex() {
	float angle = bend(VERTEX, NORMAL);
	// Thin between the pleats, or from afar the lines meet and hide the glow.
	float most = angle > LEFT && angle < RIGHT ? 0.007 : thickest;
	vec4 view = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	vec3 out_way = normalize(MODELVIEW_NORMAL_MATRIX * NORMAL);
	float metres_per_pixel = -view.z * 2.0 / (abs(PROJECTION_MATRIX[1][1]) * 720.0);
	view.xyz += out_way * clamp(metres_per_pixel * pixels, min(thinnest, most), most);
	POSITION = PROJECTION_MATRIX * view;
}

void fragment() {
	ALBEDO = color;
}
