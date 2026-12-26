shader_type spatial;
render_mode cull_disabled;
#include "res://Assets/Styles/PaintedComic/Comic.gdshaderinc"

// The game's flags in the Cartoon look: whole cloth without holes, in barn red. UV.x counts flags and crosses each one, UV.y runs down. UV2.x is how far the wind may move it.
uniform vec3 red : source_color = vec3(0.66, 0.19, 0.14);
uniform vec3 rust : source_color = vec3(0.50, 0.23, 0.20);
uniform float blow = 0.55;

float hash(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

void vertex() {
	float loose = UV2.x * UV2.x;
	float wave = sin(TIME * 4.2 - UV2.x * 3.4 + VERTEX.x * 1.3 + VERTEX.z);
	VERTEX += vec3(0.8, 0.35, 0.5) * loose * blow * (0.9 + 0.35 * sin(TIME * 0.7 + VERTEX.x * 0.3)) + NORMAL * wave * 0.16 * UV2.x;
}

void fragment() {
	float which = floor(UV.x);
	float x = fract(UV.x);
	float tear = 0.62 + 0.36 * noise(vec2(UV.x * 5.0, which * 3.7)) - 0.18 * noise(vec2(UV.x * 21.0, 4.0));
	float side = 0.05 * noise(vec2(UV.y * 9.0, which)) + 0.10 * UV.y * noise(vec2(UV.y * 4.0, which + 9.0));
	if (UV.y > tear || x < side || x > 1.0 - side ) {
		discard;
	}
	float fold = noise(vec2(UV.x * 8.0, UV.y * 1.6));
	vec3 color = mix(red, rust, step(0.6, hash(vec2(which, 3.0))));
	ALBEDO = barn(color) * mix(0.75, 1.05, smoothstep(0.40, 0.50, fold));
	BACKLIGHT = color * 0.12;
	found = lay(UV, 0.0, 1.0, NORMAL, VIEW, VERTEX);
	felt = vec4(NORMAL, 0.0);
	AO = shade_depth();
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
