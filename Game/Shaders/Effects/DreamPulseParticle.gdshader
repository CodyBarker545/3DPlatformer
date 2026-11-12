shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;

uniform float brightness : hint_range(0.1, 4.0) = 1.4;
uniform float softness : hint_range(0.5, 3.0) = 1.3;
varying vec4 particle_color;

void vertex() {
	particle_color = COLOR;
	// Camera-facing sprites retain each particle's size, with no image texture.
	mat4 billboard = mat4(
		vec4(INV_VIEW_MATRIX[0].xyz * length(MODEL_MATRIX[0].xyz), 0.0),
		vec4(INV_VIEW_MATRIX[1].xyz * length(MODEL_MATRIX[1].xyz), 0.0),
		vec4(INV_VIEW_MATRIX[2].xyz * length(MODEL_MATRIX[2].xyz), 0.0),
		MODEL_MATRIX[3]);
	MODELVIEW_MATRIX = VIEW_MATRIX * billboard;
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float angle = atan(p.y, p.x);
	float lobes = 1.0 + 0.07 * sin(angle * 5.0 + TIME * 2.5);
	float radial = length(p) * lobes;
	float soft = pow(max(1.0 - smoothstep(0.08, 1.0, radial), 0.0), softness);
	float shimmer = 0.94 + 0.06 * sin(TIME * 10.0 + p.x * 5.0 + p.y * 3.0);
	ALBEDO = particle_color.rgb * brightness * shimmer;
	ALPHA = particle_color.a * soft;
}
