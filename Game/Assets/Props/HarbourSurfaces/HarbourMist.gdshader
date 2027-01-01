shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
// A soft low cloud that turns to the camera. It fades where it meets the ground, near the eye and toward its rim, so it never hides the frog or an edge.
uniform sampler2D depth_texture : hint_depth_texture, filter_nearest;
uniform vec3 color : source_color = vec3(0.80, 0.87, 0.93);
uniform float thick : hint_range(0.0, 1.0) = 0.30;
uniform float clear_near = 12.0; // Metres from the eye that stay clear.
uniform float clear_far = 26.0;
varying float away;
float hash(vec2 p) { uvec2 q = uvec2(ivec2(p) + 4096); uint n = (q.x * 1597334673u) ^ (q.y * 3812015801u); n = (n ^ (n >> 15u)) * 2246822519u; return float((n ^ (n >> 13u)) & 16777215u) / 16777215.0; }
float soft(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
void vertex() {
	vec3 foot = MODEL_MATRIX[3].xyz, look = CAMERA_POSITION_WORLD - foot;
	look.y = 0.0;
	look = normalize(look + vec3(0.0001));
	mat4 turned = mat4(vec4(look.z, 0.0, -look.x, 0.0), vec4(0.0, 1.0, 0.0, 0.0), vec4(look, 0.0), vec4(foot, 1.0));
	MODELVIEW_MATRIX = VIEW_MATRIX * turned;
	away = distance(CAMERA_POSITION_WORLD, foot);
}
void fragment() {
	vec4 b = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(depth_texture, SCREEN_UV).r, 1.0);
	float room = VERTEX.z - b.z / b.w;
	vec2 p = UV * 2.0 - 1.0;
	float body = smoothstep(1.0, 0.15, length(p * vec2(1.0, 1.05)));
	float wisps = soft(UV * vec2(5.0, 2.5) + vec2(TIME * 0.025 + NODE_POSITION_WORLD.x, 0.0)) * 0.65 + soft(UV * vec2(11.0, 6.0) - vec2(TIME * 0.035, NODE_POSITION_WORLD.z)) * 0.35;
	ALBEDO = color;
	ALPHA = thick * body * smoothstep(0.15, 0.75, wisps + 0.15) * smoothstep(0.0, 3.5, room) * smoothstep(clear_near, clear_far, -VERTEX.z);
}
