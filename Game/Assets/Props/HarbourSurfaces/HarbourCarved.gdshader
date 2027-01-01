shader_type spatial;
// Codex's shore rock and turf edges. Their direction pictures are in the piece's own space (Blender's axes), so light stays right however a piece is turned.
#include "res://Assets/Props/HarbourSurfaces/HarbourSurface.gdshaderinc"
uniform sampler2D stone_color : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D stone_normal : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D stone_shade : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D cracks : filter_linear_mipmap_anisotropic, repeat_enable; // Iron Cove's own, faint, on the quiet tops.
uniform bool turf = false; // A turf edge: the green part takes the ground's own turf, the rest its earth.
uniform vec3 balance = vec3(0.60, 0.59, 0.56); // The warm sun turns the bake orange.
varying vec3 at;
varying vec3 up;
varying mat3 turn;

void vertex() { at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; turn = mat3(normalize(MODEL_MATRIX[0].xyz), normalize(MODEL_MATRIX[1].xyz), normalize(MODEL_MATRIX[2].xyz)); up = turn * NORMAL; }
void fragment() {
	vec3 ax = dFdx(at), ay = dFdy(at), n = normalize(up), b = texture(stone_normal, UV).rgb * 2.0 - 1.0;
	vec3 baked = normalize(turn * vec3(b.x, b.z, -b.y));
	n = normalize(mix(n, baked, smoothstep(-0.1, 0.5, dot(baked, n))));
	vec3 c = texture(stone_color, UV).rgb;
	float shade = texture(stone_shade, UV).r, away = length(VERTEX), close = 1.0 - smoothstep(8.0, 30.0, away), wet = 0.0;
	float soft = soft2(at.xz * 0.45 + at.y * 0.31, 61.0), fine = soft2(at.xz * 1.9 + at.y * 1.3, 62.0);
	if (turf) {
		float green = max(smoothstep(0.66, 0.84, c.g / max(c.r, 0.001)) * smoothstep(-0.35, 0.05, n.y + (fine - 0.5) * 0.3), smoothstep(-0.05, 0.25, n.y + (fine - 0.5) * 0.5)); // Grass rolls over the lip; earth stays below it.
		Layer earth = abs(n.x) > abs(n.z) ? lay(BANK, vec2(at.z, -at.y), vec2(ax.z, -ax.y), vec2(ay.z, -ay.y)) : lay(BANK, vec2(at.x, -at.y), vec2(ax.x, -ax.y), vec2(ay.x, -ay.y));
		earth.color *= vec3(1.15);
		vec2 g = at.xz + vec2(0.0, at.y * 0.6);
		Layer l = lay(TURF, g, ax.xz, ay.xz);
		l.color *= grass_tint(at.xz, 0.55);
		l = over(earth, l, green, 0.7);
		c = l.color; shade = mix(0.75, 1.0, shade) * l.shade;
		n = normalize(n + vec3(l.tilt.x, 0.0, -l.tilt.y) * 0.5 * close);
	} else {
		c *= balance;
		c = mix(vec3(dot(c, vec3(0.3, 0.6, 0.1))) * vec3(1.06, 0.99, 0.93), c, 0.55) * 1.12;
		vec4 a = texture(cracks, at.xz / 3.4);
		float top = smoothstep(0.6, 0.9, n.y) * close;
		c *= 1.0 - 0.28 * (1.0 - a.a) * top;
		n = normalize(n + vec3(a.r * 2.0 - 1.0, 0.0, a.g * 2.0 - 1.0) * 0.30 * top);
		wet = wet_at(at);
		c *= mix(vec3(1.0), vec3(0.42, 0.42, 0.45), wet);
		c = mix(c, vec3(0.040, 0.038, 0.018), smoothstep(0.45, 0.65, fine) * smoothstep(0.42, 0.20, at.y) * smoothstep(-0.35, 0.05, at.y) * 0.75);
		float green = smoothstep(0.80, 0.94, n.y + (soft - 0.5) * 0.5 - (fine - 0.5) * 0.15) * smoothstep(2.2, 3.5, at.y) * 0.9;
		if (green > 0.01) { Layer l = lay(TURF, at.xz, ax.xz, ay.xz), m = lay(MOSS, at.xz, ax.xz, ay.xz); l.color *= grass_tint(at.xz, 0.5); Layer all = over(over(Layer(c, 0.5, vec2(0.0), 1.0), m, clamp(green * 1.3, 0.0, 1.0), 0.6), l, smoothstep(0.5, 1.0, green), 0.6); c = all.color; }
	}
	ALBEDO = c * mix(0.62, 1.0, shade);
	AO = shade;
	AO_LIGHT_AFFECT = 0.25;
	ROUGHNESS = mix(0.9, wet_rough, wet);
	SPECULAR = mix(0.2, wet_gloss, wet);
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
}
