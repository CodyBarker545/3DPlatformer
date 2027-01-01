shader_type spatial;
render_mode cull_disabled, diffuse_burley;
// Blades that grow out of the painted turf: the same color masses at the root, a little lighter at the tip, and a soft wind.
// Vertex color: R how far up. Instance data: x a random number, y how much straw, z and w where thinning out starts and ends.
#include "res://Assets/Props/HarbourSurfaces/HarbourSurface.gdshaderinc"
uniform sampler2D place : filter_linear, repeat_disable;
uniform vec3 blade_root : source_color = vec3(0.235, 0.285, 0.115);
uniform vec3 blade_tip : source_color = vec3(0.430, 0.500, 0.190);
uniform vec3 blade_straw : source_color = vec3(0.620, 0.545, 0.320);
uniform float wind : hint_range(0.0, 0.5) = 0.09; // Metres that a tip half a metre high moves in a gust.
varying vec3 tint;
varying flat float left;

void vertex() {
	vec3 foot = MODEL_MATRIX[3].xyz;
	float away = distance(foot, CAMERA_POSITION_WORLD), stem = COLOR.r;
	left = smoothstep(0.0, 0.3, (1.0 - smoothstep(INSTANCE_CUSTOM.z, INSTANCE_CUSTOM.w, away)) * 1.3 - INSTANCE_CUSTOM.x);
	float gust = smoothstep(0.35, 0.85, soft2(foot.xz / 5.0 - vec2(0.44, 0.2) * TIME, 71.0));
	float bend = (0.25 + gust + sin(TIME * 1.8 + INSTANCE_CUSTOM.x * 6.28 + foot.x) * 0.25 * (0.4 + gust)) * wind * stem * stem * 2.0 * max(VERTEX.y, 0.0) * length(MODEL_MATRIX[1].xyz);
	VERTEX += inverse(mat3(MODEL_MATRIX)) * vec3(bend, -bend * bend, bend * 0.45);
	float dry = textureLod(place, (foot.xz + vec2(84.0, 120.0)) / vec2(168.0, 144.0), 0.0).b;
	vec3 tip = mix(blade_tip, blade_straw, step(fract(INSTANCE_CUSTOM.x * 7.3 + COLOR.b * 3.1), INSTANCE_CUSTOM.y));
	if (COLOR.g > 0.5) { tint = mix(vec3(0.030, 0.062, 0.016), vec3(0.145, 0.235, 0.050), stem) * (0.80 + 0.40 * COLOR.b) * mix(vec3(1.0), vec3(1.25, 1.0, 0.8), dry); }
	else tint = mix(blade_root * mix(0.72, 1.0, smoothstep(5.0, 22.0, away)), tip, stem) * grass_tint(foot.xz, dry) * (0.86 + 0.28 * COLOR.b);
	NORMAL = normalize(mix(NORMAL, inverse(mat3(MODEL_MATRIX)) * vec3(0.0, 1.0, 0.0), COLOR.g > 0.5 ? 0.25 : 0.72)); // Lit like the turf, or a clump stands out as a dark spot.
}
void fragment() {
	if (left < 1.0) { // A fixed screen of dots, so nothing pops and nothing needs sorting.
		uvec2 p = uvec2(FRAGCOORD.xy);
		if (left < (float((p.x * 17u + p.y * 29u) & 63u) + 0.5) / 64.0) discard;
	}
	ALBEDO = tint;
	ROUGHNESS = 0.75;
	SPECULAR = 0.15;
	BACKLIGHT = tint * 0.3;
	if (!FRONT_FACING) NORMAL = -NORMAL;
}
