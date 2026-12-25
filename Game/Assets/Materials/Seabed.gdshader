shader_type spatial;
#include "res://Assets/Materials/PaintedStep.gdshaderinc"

// The sandy floor under the sunny water: shallow around the wharf, dropping away outside it. Look only, nothing solid.
uniform sampler2D web : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 sand : source_color = vec3(0.80, 0.72, 0.54);
uniform vec3 sand_dark : source_color = vec3(0.70, 0.62, 0.48);
uniform vec3 weed : source_color = vec3(0.16, 0.32, 0.27);
uniform vec4 wharf = vec4(0.0, 8.0, 88.0, 82.0); // Shallow inside this box: x, z to x, z.
uniform float shallow_at = -7.4;
uniform float deep_at = -20.0;
uniform float drop = 60.0; // Metres from shallow to deep.
varying vec3 world;

float ground(vec2 at) {
	vec2 out_ = max(max(wharf.xy - at, at - wharf.zw), 0.0);
	float away = smoothstep(0.0, drop, length(out_));
	float bumps = textureLod(web, at / 70.0, 3.0).g - 0.5;
	return mix(shallow_at, deep_at, away) + bumps * mix(1.0, 4.0, away);
}

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world.y = ground(world.xz);
	VERTEX.y = world.y - MODEL_MATRIX[3].y;
	const float e = 2.0;
	NORMAL = normalize(vec3(world.y - ground(world.xz + vec2(e, 0.0)), e, world.y - ground(world.xz + vec2(0.0, e))));
}

void fragment() {
	// The picture sways a little, as if seen through moving water.
	vec2 at = world.xz + 0.10 * vec2(sin(TIME * 0.9 + world.z * 0.8), cos(TIME * 0.8 + world.x * 0.7));
	float cloud = texture(web, at / 46.0).g;
	float fine = texture(web, at / 6.0).g;
	stroke_tone = 0.5 + 0.3 * fine;
	vec3 color = mix(sand, sand_dark, smoothstep(0.44, 0.54, cloud * 0.92 + fine * 0.08));
	color = mix(color, weed, smoothstep(0.70, 0.74, texture(web, at / 38.0 + 0.37).g * 0.9 + fine * 0.10));
	vec2 turned = mat2(vec2(0.80, 0.60), vec2(-0.60, 0.80)) * at;
	float light = texture(web, at / 8.0 + TIME * vec2(0.020, 0.012)).r * 0.5 + texture(web, turned / 6.5 - TIME * vec2(0.016, -0.018)).r * 0.5;
	color *= 0.90 + 0.50 * smoothstep(0.50, 0.72, light); // Sunlight bent by the waves.
	ALBEDO = color;
	EMISSION = ALBEDO * 0.16;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
