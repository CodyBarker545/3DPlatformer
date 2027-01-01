// Shared by the harbour's ground, rock and turf. Places are in world metres, so nothing stretches and neighbours always match.
uniform sampler2D corner_map : filter_linear, repeat_disable; // 1 where the look is finished, 0 where the land is still plain grey.
uniform vec2 map_corner = vec2(-84.0, -120.0);
uniform vec2 map_size = vec2(168.0, 144.0);
uniform float harbour_finished : hint_range(0.0, 1.0) = 1.0; // 0 shows all the land in plain grey, to judge its shape alone.
uniform sampler2D turf_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D surface : filter_linear_mipmap_anisotropic, repeat_enable; // R turf shade, G how high a blade lies, B earth shade, A stones in the earth.
uniform vec3 turf_low : source_color = vec3(0.175, 0.300, 0.140);
uniform vec3 turf_high : source_color = vec3(0.345, 0.445, 0.200);
uniform vec3 turf_cool : source_color = vec3(0.155, 0.320, 0.215);
uniform vec3 turf_olive : source_color = vec3(0.390, 0.395, 0.180);
uniform vec3 turf_straw : source_color = vec3(0.560, 0.500, 0.265);
uniform vec3 corner_shade : source_color = vec3(0.27, 0.25, 0.42); // Dark corners keep a colour.
uniform vec3 grey : source_color = vec3(0.60, 0.595, 0.58);

float hash3(vec3 p) {
	uvec3 q = uvec3(ivec3(p)); // Whole numbers: the usual fract() version tears between cells (RegularWater.gdshader).
	uint n = (q.x * 1597334673u) ^ (q.y * 3812015801u) ^ (q.z * 2798796415u);
	n = (n ^ (n >> 15u)) * 2246822519u;
	n ^= n >> 13u;
	return float(n & 16777215u) / 16777215.0;
}
float soft_noise(vec3 p) {
	vec3 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash3(i), hash3(i + vec3(1,0,0)), f.x), mix(hash3(i + vec3(0,1,0)), hash3(i + vec3(1,1,0)), f.x), f.y),
		mix(mix(hash3(i + vec3(0,0,1)), hash3(i + vec3(1,0,1)), f.x), mix(hash3(i + vec3(0,1,1)), hash3(i + vec3(1,1,1)), f.x), f.y), f.z);
}
float finished_at(vec2 ground) { return texture(corner_map, (ground - map_corner) / map_size).r; }

// Broad masses of color first: cool hollows, olive and straw on the dry rises. blade: how high the grass lies here.
vec3 turf_paint(vec3 at, float blade, float dry) {
	vec3 c = mix(turf_low, turf_high, clamp(blade * 0.8 + 0.1 + (dry - 0.5) * 0.5, 0.0, 1.0));
	float wide = soft_noise(vec3(at.xz / 9.0, 3.7)) * 0.65 + soft_noise(vec3(at.xz / 3.4, 1.3)) * 0.35;
	float other = soft_noise(vec3(at.xz / 6.5 + 31.0, 5.0)) * 0.7 + soft_noise(vec3(at.xz / 2.1 + 9.0, 8.0)) * 0.3;
	float tone = 0.72 + 0.5 * blade;
	c = mix(c, turf_cool * tone, smoothstep(0.52, 0.70, wide + (0.5 - dry) * 0.25) * 0.75);
	c = mix(c, turf_olive * tone, smoothstep(0.50, 0.34, wide) * 0.6);
	return mix(c, turf_straw * tone, smoothstep(0.60, 0.80, other + (dry - 0.5) * 0.35) * 0.62);
}
