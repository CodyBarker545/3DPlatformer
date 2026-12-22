shader_type spatial;
// A ring of kicked-up dust: solid at the ground, ragged at the top. Drawn on a 1 m tube that the script scales.
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;

uniform vec4 color : source_color = vec4(0.96, 0.90, 0.74, 1.0);
uniform vec4 ink : source_color = vec4(0.10, 0.09, 0.08, 1.0);
uniform float strength : hint_range(0.0, 1.0) = 1.0;
uniform float radius = 1.0;
varying float up;
varying float around;

void vertex() {
	up = VERTEX.y;
	around = atan(VERTEX.x, VERTEX.z);
}

void fragment() {
	float teeth = floor(max(8.0, radius * 9.0));
	float edge = 0.72 + 0.28 * abs(sin(around * teeth * 0.5 + radius * 2.0));
	if (up > edge) discard;
	float line = smoothstep(edge - 0.16, edge - 0.10, up);
	ALBEDO = mix(color.rgb, ink.rgb, line);
	ALPHA = strength * mix(0.9, 0.55, up);
}
