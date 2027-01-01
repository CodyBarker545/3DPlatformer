shader_type spatial;
render_mode cull_disabled, diffuse_burley;

// Grass clumps and flowers in a soft wind. Vertex colour: R how far up (0 root, 1 tip), G what it is (0 leaf, 0.5 petal, 1 heart), B its tone.
// Instance data: x a random number, y its tone, z and w the distances where thinning out starts and ends.
//
// The wind (a gust front that rolls over the field, a bend that grows with the square of the height, and a small dip) follows
// "Grass wind shader, swaying blades with moving gusts" by gennai, https://godotshaders.com/shader/grass-wind-shader-swaying-blades-with-moving-gusts/
// MIT License, Copyright (c) 2026 gennai (https://gennai.itch.io). Permission is hereby granted, free of charge, to any person obtaining a copy
// of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation
// the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the
// Software is furnished to do so, subject to the following conditions: The above copyright notice and this permission notice shall be included in
// all copies or substantial portions of the Software. THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED,
// INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
// AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
// FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
uniform vec3 root : source_color = vec3(0.205, 0.30, 0.17); // Close to the turf, so a clump grows out of it.
uniform vec3 tip : source_color = vec3(0.45, 0.545, 0.29);
uniform vec3 petal_low : source_color = vec3(0.85, 0.65, 0.10);
uniform vec3 petal_high : source_color = vec3(0.97, 0.82, 0.22);
uniform vec3 heart : source_color = vec3(0.80, 0.55, 0.10);
group_uniforms wind;
uniform vec2 wind_way = vec2(1.0, 0.45);
uniform float wind_strength : hint_range(0.0, 0.5) = 0.11; // Metres a tip moves in a gust.
uniform float wind_speed : hint_range(0.0, 4.0) = 0.8;
uniform float gust_size = 5.0; // Metres from gust to gust.
uniform bool painted_bloom = false;
varying float stem_height;
varying float dark;
varying flat float coverage;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float soft_noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

void vertex() {
	vec3 at = MODEL_MATRIX[3].xyz;
	// Keep the entire silhouette. Thin the pixels of distant plants before
	// VillageGrowth drops them from the sorted MultiMesh.
	float away = distance(at, CAMERA_POSITION_WORLD);
	float left = 1.0 - smoothstep(INSTANCE_CUSTOM.z, INSTANCE_CUSTOM.w, away);
	coverage = smoothstep(0., .30, left * 1.30 - INSTANCE_CUSTOM.x);
	vec2 way = normalize(wind_way);
	float t = TIME * wind_speed;
	float gust = smoothstep(0.35, 0.85, soft_noise(at.xz / gust_size - way * t * 0.55));
	float sway = sin(t * 2.3 + INSTANCE_CUSTOM.x * 6.28 + at.x) * 0.25;
	float stem = painted_bloom ? clamp(VERTEX.y,0.,1.) : COLOR.r;
	stem_height = stem;
	float bend = (0.25 + gust + sway * (0.4 + gust)) * wind_strength * stem * stem;
	vec3 push = vec3(way.x * bend, -bend * bend * 2.0, way.y * bend);
	VERTEX += inverse(mat3(MODEL_MATRIX)) * push;
	dark = mix(mix(0.66, 0.92, smoothstep(6.0, 24.0, away)), 1.0, smoothstep(0.0, 0.55, COLOR.r)); // Softer far away, or a field of clumps flickers as he runs.
	COLOR.a = INSTANCE_CUSTOM.y;
}

void fragment() {
	// Ordered screen-door fade keeps the depth buffer and avoids transparent sorting.
	if (coverage < 1.) {
		uvec2 pixel = uvec2(FRAGCOORD.xy);
		float threshold = (float((pixel.x * 17u + pixel.y * 29u) & 63u) + .5) / 64.;
		if (coverage < threshold) discard;
	}
	vec3 leaf = mix(root, tip, COLOR.r * (0.7 + 0.3 * COLOR.b)) * (0.90 + 0.20 * COLOR.a);
	vec3 petal = mix(petal_low, petal_high, COLOR.b);
	vec3 color = COLOR.g < 0.25 ? leaf * dark : (COLOR.g < 0.75 ? petal : heart);
	if (painted_bloom) {
		float bloom = smoothstep(.23,.56,stem_height);
		color = mix(mix(root,tip,stem_height*.72),COLOR.rgb*.78,bloom);
	}
	ALBEDO = color;
	ROUGHNESS = 0.8;
	SPECULAR = 0.2;
	BACKLIGHT = color * 0.25;
	if (!FRONT_FACING) NORMAL = -NORMAL; // Godot turned it for the back; keep pointing up.
}
