shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled, depth_draw_opaque;

// Ink.gdshader with a hand in it: heavy underneath, thin on top, and swelling along the way.
uniform vec3 color : source_color = vec3(0.02, 0.015, 0.04);
uniform float pixels = 3.0; // At 720 lines.
uniform float thinnest = 0.012; // Metres.
uniform float thickest = 0.11;
uniform float wild = 1.0; // 0 is an even line; above 1 it is a loose brush.

void vertex() {
	vec3 at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 way = normalize(MODEL_NORMAL_MATRIX * NORMAL);
	float hand = max(0.85 + 0.35 * wild * sin(at.x * 1.1 + at.y * 1.7) * sin(at.z * 1.3 - at.y * 0.6), 0.12);
	hand *= mix(1.35, 0.6, smoothstep(-0.6, 0.8, way.y));
	vec4 view = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	float metres_per_pixel = -view.z * 2.0 / (abs(PROJECTION_MATRIX[1][1]) * 720.0);
	view.xyz += normalize(MODELVIEW_NORMAL_MATRIX * NORMAL) * clamp(metres_per_pixel * pixels, thinnest, thickest) * hand;
	POSITION = PROJECTION_MATRIX * view;
}

void fragment() {
	ALBEDO = color;
}
