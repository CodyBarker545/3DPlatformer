shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled, depth_draw_opaque;

// A drawn line round a near prop, as a hand would do it: heavy underneath, thin or missing on top, swelling and tapering out.
// It is gone past about 25 metres, so nothing far off can flicker.
uniform float comic = 0.6;
uniform vec3 color : source_color = vec3(0.115, 0.060, 0.130);
uniform float pixels = 4.6; // At 720 lines, where it is fattest and the slider is at 1.
uniform float thickest = 0.10; // Metres.

void vertex() {
	vec3 at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 way = normalize(MODEL_NORMAL_MATRIX * NORMAL);
	float hand = 0.45 + 0.75 * sin(at.x * 0.9 + at.y * 1.3) * sin(at.z * 1.1 - at.y * 0.7 + 1.0);
	hand += mix(0.45, -0.55, smoothstep(-0.5, 0.7, way.y));
	vec4 view = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	float wide = comic * max(hand, 0.0) * (1.0 - smoothstep(9.0, 26.0, -view.z));
	float metres_per_pixel = -view.z * 2.0 / (abs(PROJECTION_MATRIX[1][1]) * 720.0);
	view.xyz += normalize(MODELVIEW_NORMAL_MATRIX * NORMAL) * (min(metres_per_pixel * pixels, thickest) * wide - 0.004);
	POSITION = PROJECTION_MATRIX * view;
}

void fragment() {
	ALBEDO = color;
}
