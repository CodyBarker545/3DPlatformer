shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled, depth_draw_opaque;

// The dark line around the frog and the robots: the same shape again, a little fatter, seen from behind.
// The line keeps about the same thickness on screen, within limits, so far robots do not turn into blobs.
uniform vec3 color : source_color = vec3(0.045, 0.05, 0.11);
uniform float pixels = 1.0; // At 720 lines. It scales with the window. 0 draws nothing.
uniform float thinnest = 0.004; // Metres.
uniform float thickest = 0.045;

void vertex() {
	vec4 view = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	vec3 out_way = normalize(MODELVIEW_NORMAL_MATRIX * NORMAL);
	float metres_per_pixel = -view.z * 2.0 / (abs(PROJECTION_MATRIX[1][1]) * 720.0);
	view.xyz += out_way * clamp(metres_per_pixel * pixels, thinnest, thickest);
	POSITION = pixels > 0.0 ? PROJECTION_MATRIX * view : vec4(0.0);
}

void fragment() {
	ALBEDO = color;
}
