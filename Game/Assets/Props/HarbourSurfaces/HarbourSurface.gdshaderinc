// Shared by the harbour's ground, stone, blades and pebbles. Places are in world metres, so neighbours always match.
// The patches are real blades and stones, modelled and photographed from above by Tools/art/harbour_patches.py.
const int TURF = 0, MEADOW = 1, DIRT = 2, COBBLE = 3, SHINGLE = 4, BANK = 5, ROCK = 6, MOSS = 7;
const float TILE[8] = {3.5, 4.0, 5.0, 5.0, 2.5, 4.0, 6.0, 3.0}; // Metres, as in harbour_patches.py.
uniform sampler2DArray patch_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable; // A: how high it stands.
uniform sampler2DArray patch_form : filter_linear_mipmap_anisotropic, repeat_enable; // R G which way it faces, B how much sky it sees.
uniform vec3 corner_shade : source_color = vec3(0.30, 0.28, 0.42); // Dark corners keep a colour.
uniform vec3 damp_grass = vec3(0.86, 0.96, 1.10); // What the grass colour is multiplied by, in wide soft masses.
uniform vec3 olive_grass = vec3(1.00, 0.99, 1.12);
uniform vec3 straw_grass = vec3(1.04, 0.99, 1.75);
uniform vec3 grass_light = vec3(1.25, 1.27, 2.0); // The bake left the grass dark between its blades.
uniform float wet_line = 0.30; // Metres over the sea that the waves keep dark.
uniform float wet_rough = 0.52; // Lower is glossier. Under 0.4 the whole beach glares white against the sun.
uniform float wet_gloss = 0.32;

uniform float small_detail : hint_range(0.0, 1.3) = 1.0; // 0: calm paint. 1: every blade and stone as it was baked. HarbourSurfaces.gd sets both for all.
uniform float color_calm : hint_range(0.0, 1.0) = 0.6; // Pulls stones toward the cliff's rose and grey, and grass toward a warm light green.
const vec3 USUAL[8] = {vec3(0.134, 0.183, 0.027), vec3(0.197, 0.200, 0.047), vec3(0.244, 0.178, 0.120), vec3(0.282, 0.229, 0.205), vec3(0.251, 0.208, 0.188), vec3(0.150, 0.102, 0.066), vec3(0.227, 0.184, 0.150), vec3(0.100, 0.130, 0.016)}; // Each patch's mean color, linear. harbour_surface_pack.py prints them.
const vec3 CALM[8] = {vec3(1.10, 1.14, 1.05), vec3(1.10, 1.14, 1.05), vec3(1.16, 1.14, 1.12), vec3(1.06, 1.0, 0.98), vec3(1.06, 1.0, 0.98), vec3(1.1), vec3(1.05), vec3(1.08, 1.12, 1.0)};

const float LOUD[8] = {0.50, 0.55, 0.60, 0.80, 0.80, 0.62, 0.80, 0.65}; // How much of its own light and dark each patch keeps. The grass is a soft carpet under the blades.

struct Layer { vec3 color; float high; vec2 tilt; float shade; };

float hash3(vec3 p) {
	uvec3 q = uvec3(ivec3(p)); // Whole numbers: the usual fract() version tears between cells.
	uint n = (q.x * 1597334673u) ^ (q.y * 3812015801u) ^ (q.z * 2798796415u);
	n = (n ^ (n >> 15u)) * 2246822519u;
	n ^= n >> 13u;
	return float(n & 16777215u) / 16777215.0;
}
float soft2(vec2 p, float s) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash3(vec3(i, s)), hash3(vec3(i + vec2(1, 0), s)), f.x), mix(hash3(vec3(i + vec2(0, 1), s)), hash3(vec3(i + vec2(1, 1), s)), f.x), f.y);
}
// Wide masses of color, the same for the ground and for the blades that stand on it.
vec3 grass_tint(vec2 at, float dry) {
	float wide = soft2(at / 9.0, 3.0) * 0.65 + soft2(at / 3.4, 1.0) * 0.35;
	float other = soft2(at / 6.5 + 31.0, 5.0) * 0.7 + soft2(at / 2.1 + 9.0, 8.0) * 0.3;
	vec3 c = mix(vec3(1.0), damp_grass, smoothstep(0.48, 0.70, wide + (0.5 - dry) * 0.3) * 0.9);
	c = mix(c, olive_grass, smoothstep(0.50, 0.30, wide) * 0.8);
	return mix(c, straw_grass, smoothstep(0.60, 0.90, other + (dry - 0.5) * 0.45) * 0.55) * grass_light;
}
Layer read_at(int k, vec2 uv, vec2 gx, vec2 gy) {
	vec4 a = textureGrad(patch_color, vec3(uv, float(k)), gx, gy);
	vec3 b = textureGrad(patch_form, vec3(uv, float(k)), gx, gy).rgb;
	float loud = small_detail * LOUD[k];
	vec3 c = mix(USUAL[k], a.rgb, loud);
	c = mix(c, USUAL[k] * (dot(c, vec3(0.33)) / dot(USUAL[k], vec3(0.33))) * CALM[k], color_calm * 0.75); // Same light and dark, one family of color.
	return Layer(max(c, vec3(0.0)), a.a, (b.rg * 2.0 - 1.0) * mix(0.35, 1.0, loud), mix(1.0, b.b, loud));
}
Layer between(Layer a, Layer b, float t) { return Layer(mix(a.color, b.color, t), mix(a.high, b.high, t), mix(a.tilt, b.tilt, t), mix(a.shade, b.shade, t)); }
// One patch, laid in big irregular pieces that are each shifted, so that no repeat shows from above. Where two pieces meet, the higher blade or stone wins.
Layer lay(int k, vec2 at, vec2 gx, vec2 gy) {
	float s = 1.0 / TILE[k];
	float n = soft2(at * s * 0.62, 21.0 + float(k)) * 7.0;
	float i = floor(n), f = n - i;
	vec2 uv = at * s; gx *= s; gy *= s;
	vec2 first = fract(vec2(i * 0.37, i * 0.73)), second = fract(vec2((i + 1.0) * 0.37, (i + 1.0) * 0.73));
	if (f < 0.25) return read_at(k, uv + first, gx, gy);
	if (f > 0.75) return read_at(k, uv + second, gx, gy);
	Layer a = read_at(k, uv + first, gx, gy), b = read_at(k, uv + second, gx, gy);
	return between(a, b, smoothstep(0.38, 0.62, f + (b.high - a.high) * 0.35));
}
// b over a. Not a fade: at the border the higher one shows, so stones stand out of the dirt and grass grows between them.
Layer over(Layer a, Layer b, float w, float bite) { return between(a, b, smoothstep(0.42, 0.58, w + (b.high - a.high) * bite * 4.0 * w * (1.0 - w))); }
float wet_at(vec3 at) { return 1.0 - smoothstep(wet_line - 0.12, wet_line + 0.14, at.y + (soft2(at.xz * 1.3, 41.0) - 0.5) * 0.22); }
