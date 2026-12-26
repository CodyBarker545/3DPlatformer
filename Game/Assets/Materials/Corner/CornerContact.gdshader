shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled, fog_disabled, cull_disabled;

// The soft dark spot where a thing stands on the floor. Laid on a flat plane, in metres.
uniform vec2 half_size = vec2(1.0); // Of the thing itself.
uniform float round_by = 0.1;
uniform float reach = 0.55; // How far the shade spreads.
// Laid over, not multiplied: on the Mobile renderer blend_mul darkens even where it should do nothing.
uniform vec3 shade : source_color = vec3(0.13, 0.08, 0.13);
uniform float strength : hint_range(0.0, 1.0) = 0.62;
varying vec2 at;

void vertex() {
	at = VERTEX.xz * vec2(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[2].xyz));
}

void fragment() {
	vec2 q = abs(at) - half_size + round_by;
	float away = length(max(q, vec2(0.0))) + min(max(q.x, q.y), 0.0) - round_by;
	float dark = 1.0 - smoothstep(-0.12, reach, away);
	ALBEDO = shade;
	ALPHA = dark * dark * strength;
}
