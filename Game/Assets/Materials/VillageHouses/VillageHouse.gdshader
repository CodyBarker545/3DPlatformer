shader_type spatial;

// The village's houses, built from carved boards (Tools/art/house_kit.py). All shape is in the shared normal picture, so light draws it.
// Vertex colour: R the piece's own tone, G what it is made of, B soft shade from its neighbours. Each house has its own paint and wear.
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D surface : hint_default_black, filter_linear_mipmap_anisotropic; // R soft shade, G worn edge, B paint left, A depth of a carving.
uniform float depth : hint_range(0.0, 3.0) = 1.0;
group_uniforms paint;
uniform vec3 wall : source_color = vec3(0.55, 0.16, 0.13);
uniform vec3 trim : source_color = vec3(0.84, 0.81, 0.73);
uniform vec3 roof : source_color = vec3(0.35, 0.34, 0.38);
uniform vec3 door : source_color = vec3(0.25, 0.36, 0.38);
uniform vec3 wood : source_color = vec3(0.50, 0.41, 0.33);
uniform vec3 under_paint : source_color = vec3(0.58, 0.53, 0.47); // Weathered wood that shows where paint is gone.
uniform vec3 brick : source_color = vec3(0.44, 0.255, 0.215);
uniform vec3 stone : source_color = vec3(0.48, 0.45, 0.43);
uniform float worn : hint_range(0.0, 1.0) = 0.35;  // How much paint has come off.
uniform float faded : hint_range(0.0, 1.0) = 0.25; // How far the sun has bleached it, more toward the top.
uniform float seed = 0.0;
group_uniforms light;
uniform vec3 lamp : source_color = vec3(1.0, 0.66, 0.27);
uniform float glow = 0.34; // Daylight: a warm pane, not a lamp. Windows must not shout louder than the way on.
uniform float natural = 0.0; // The C key: greyer, more weathered.
uniform vec3 corner_shade : source_color = vec3(0.42, 0.36, 0.46);
uniform float melt_from = 10.0; // Beyond this many metres fine carving fades, so nothing shimmers.
uniform float melt_to = 45.0;
varying vec3 place;

float hash(vec3 p) {
	p = fract(p * vec3(0.1031, 0.1030, 0.0973) + seed * 0.137);
	p += dot(p, p.yxz + 33.33);
	return fract((p.x + p.y) * p.z);
}

float soft_noise(vec3 p) {
	vec3 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

void vertex() {
	place = VERTEX;
}

void fragment() {
	int made_of = int(floor(COLOR.g * 10.0));
	vec4 s = texture(surface, UV);
	float far = smoothstep(melt_from, melt_to, length(VERTEX));
	s.a *= 1.0 - far * 0.6;
	float broad = soft_noise(place * vec3(0.45, 0.8, 0.45));
	float fine = soft_noise(place * vec3(1.6, 5.0, 1.6));
	bool painted = made_of < 3 || made_of == 8;
	vec3 bare = (made_of == 3 ? wood : under_paint) * (0.86 + 0.28 * COLOR.r);
	vec3 coat = made_of == 0 ? wall : (made_of == 1 ? trim : (made_of == 2 ? roof : door));
	// Neighbouring boards stay close, on a floor closer still.
	coat *= made_of == 2 ? 0.95 + 0.10 * COLOR.r : 0.90 + 0.20 * COLOR.r;
	float sun = faded * clamp(0.35 + 0.9 * broad, 0.0, 1.0);
	coat = mix(coat, vec3(dot(coat, vec3(0.3, 0.55, 0.15))) * 1.25 + 0.05, sun * 0.55);
	// Paint goes first along edges and cracks, and in a few broad patches the weather reaches.
	float chip = s.g * 0.55 + s.a * 0.25 + fine * 0.38 + broad * 0.30 + (worn - 0.5) * 0.40;
	float gone = smoothstep(0.66, 0.76, chip) * (made_of == 2 ? 0.4 : (made_of == 1 ? 0.6 : 0.85));
	float kept = made_of == 8 ? 1.0 : smoothstep(0.35, 0.65, max(s.b, 1.0 - worn * 1.6));
	float left = painted ? min(kept, 1.0 - gone) : 0.0;
	bare = painted ? mix(bare, coat * 0.9, 0.30) : bare;
	vec3 color = mix(bare, coat, left);
	color = made_of == 5 ? brick * (0.78 + 0.44 * COLOR.r) : (made_of == 6 ? stone * (0.80 + 0.40 * COLOR.r) : color);
	color = mix(color, color * vec3(0.62, 0.55, 0.55), smoothstep(0.15, 0.95, s.a) * 0.55);
	color *= 1.0 + 0.14 * s.g * (1.0 - far);
	color = mix(color, vec3(dot(color, vec3(0.3, 0.55, 0.15))) * vec3(1.02, 1.0, 0.96), natural * 0.35);
	float open = mix(0.75, 1.0, s.r) * COLOR.b;
	vec3 shine = vec3(0.0);
	float rough = mix(0.88, made_of == 2 ? 0.78 : 0.60, left);
	NORMAL_MAP = texture(normal_map, UV).rgb;
	NORMAL_MAP_DEPTH = depth * (1.0 - far * 0.6);
	if (made_of == 4) { // Glass, with or without a lamp behind it.
		color = mix(vec3(0.07, 0.09, 0.13), vec3(0.30, 0.17, 0.06), COLOR.r);
		shine = lamp * glow * COLOR.r * mix(0.45, 1.25, COLOR.b);
		rough = 0.12;
		open = 1.0;
		NORMAL_MAP_DEPTH = 0.0;
	} else if (made_of == 7) {
		color = vec3(0.16, 0.12, 0.11);
		rough = 1.0;
		NORMAL_MAP_DEPTH = 0.0;
	}
	ALBEDO = color * mix(corner_shade, vec3(1.0), smoothstep(0.05, 0.95, open));
	AO = open;
	AO_LIGHT_AFFECT = 0.3;
	EMISSION = shine;
	ROUGHNESS = rough;
	SPECULAR = made_of == 4 ? 0.6 : 0.35;
}
