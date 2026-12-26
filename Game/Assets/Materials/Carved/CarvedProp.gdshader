shader_type spatial;

// One look for every prop made by Tools/art/prop_kit.py: painted wood, bare wood, rope, iron, cloth and rubber in one material, so a prop is drawn in one go.
// Shape comes from the mesh and the houses' shared carved wood (HouseWood). Vertex colour: R tone of the piece (wood, cloth) or how far it stands out (rope, iron),
// G what it is made of, B soft shade from its neighbours and the ground, worked out by the kit.
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D surface : hint_default_black, filter_linear_mipmap_anisotropic; // R soft shade, G worn edge, B paint left, A depth of a carving.
uniform bool fixed_wear = false; // On for things that move: wear otherwise follows the place they stand, and would crawl over them.
uniform float depth : hint_range(0.0, 3.0) = 1.0;
group_uniforms colours;
uniform vec3 paint_a : source_color = vec3(0.24, 0.46, 0.45);
uniform vec3 paint_b : source_color = vec3(0.80, 0.77, 0.68);
uniform vec3 paint_c : source_color = vec3(0.60, 0.22, 0.17);
uniform vec3 wood : source_color = vec3(0.50, 0.42, 0.34);
uniform vec3 grey_wood : source_color = vec3(0.60, 0.575, 0.53);  // Where sun and salt have been at it.
uniform vec3 rope_low : source_color = vec3(0.42, 0.32, 0.22);
uniform vec3 rope_high : source_color = vec3(0.76, 0.65, 0.48);
uniform vec3 iron : source_color = vec3(0.23, 0.22, 0.24);
uniform float rusty : hint_range(0.0, 1.0) = 0.0;   // Iron eaten by salt: dull red-brown patches with no shine.
uniform float rough_iron : hint_range(0.0, 1.0) = 0.0; // 1: heavy old iron. Beaten and pitted, its skin flaking off in plates over rust, dull but for its worn edges.
uniform vec3 iron_edge : source_color = vec3(0.56, 0.54, 0.54);
uniform vec3 cloth : source_color = vec3(0.72, 0.67, 0.56);
uniform vec3 cloth_b : source_color = vec3(0.62, 0.27, 0.21);
uniform vec3 cloth_c : source_color = vec3(0.27, 0.45, 0.50);
uniform vec3 cloth_d : source_color = vec3(0.72, 0.51, 0.22);
uniform vec3 rubber : source_color = vec3(0.12, 0.25, 0.22);
uniform float mixed : hint_range(0.0, 1.0) = 0.0; // 1: paint A becomes A, B, C or bare wood, by where the thing stands. For many of the same.
group_uniforms weather;
uniform float worn : hint_range(0.0, 1.0) = 0.45;   // Paint that has come off.
uniform float salt : hint_range(0.0, 1.0) = 0.6;    // Pale patches on what faces the sky.
uniform float damp : hint_range(0.0, 1.0) = 0.6;    // Dark and a little shiny at the foot.
uniform float damp_height = 0.30;                   // Metres above its own foot.
group_uniforms old_wood; // Bare wood left out for years. The kit says for each piece whether its grain runs along the prop's own x or across it.
uniform float weathered : hint_range(0.0, 1.0) = 0.0;
uniform vec3 silver : source_color = vec3(0.66, 0.65, 0.61);    // Where the sun gets at it.
uniform vec3 under : source_color = vec3(0.42, 0.28, 0.17);     // Still brown, where it does not.
uniform vec3 grime : source_color = vec3(0.13, 0.10, 0.09);     // In cracks and where parts meet.
uniform vec3 moss : source_color = vec3(0.33, 0.37, 0.22);      // Low down.
uniform vec3 rust : source_color = vec3(0.36, 0.17, 0.09);      // Round the nails.
uniform vec3 nails_at = vec3(99.0);                             // Where the rows of nails are, along x.
uniform vec3 nails_lean = vec3(0.0);                            // How far those rows lean: at y = 0, and for each metre up.
uniform float half_long = 99.0;                                 // Half its length: board ends are split and pale.
group_uniforms light;
uniform vec3 corner_shade : source_color = vec3(0.36, 0.30, 0.40); // Dark corners keep a colour.
uniform float natural = 0.0;                        // The C key: greyer.
uniform float melt_from = 7.0;                      // From here on fine carving fades, so nothing shimmers.
uniform float melt_to = 30.0;
varying vec3 place;
varying vec3 up_way;
varying flat vec3 own;
varying flat vec2 piece; // Which board it is, and how its grain runs: 0 along x, 1 across it, 0.5 upright.

float hash(vec3 p) {
	uvec3 q = uvec3(ivec3(p)); // Whole numbers: the usual fract() version tears between cells (RegularWater.gdshader).
	uint n = (q.x * 1597334673u) ^ (q.y * 3812015801u) ^ (q.z * 2798796415u);
	n = (n ^ (n >> 15u)) * 2246822519u;
	n ^= n >> 13u;
	return float(n & 16777215u) / 16777215.0;
}

float soft_noise(vec3 p) {
	vec3 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

// The same soft noise, with its slope: x how much, yzw which way it rises.
vec4 noise_slope(vec3 p) {
	vec3 i = floor(p), f = fract(p);
	vec3 u = f * f * (3.0 - 2.0 * f), du = 6.0 * f * (1.0 - f);
	float a = hash(i), b = hash(i + vec3(1, 0, 0)), c = hash(i + vec3(0, 1, 0)), d = hash(i + vec3(1, 1, 0));
	float e = hash(i + vec3(0, 0, 1)), g = hash(i + vec3(1, 0, 1)), h = hash(i + vec3(0, 1, 1)), k = hash(i + vec3(1, 1, 1));
	float k1 = b - a, k2 = c - a, k3 = e - a, k4 = a - b - c + d, k5 = a - c - e + h, k6 = a - b - e + g, k7 = b + c + e + k - a - d - g - h;
	return vec4(a + k1 * u.x + k2 * u.y + k3 * u.z + k4 * u.x * u.y + k5 * u.y * u.z + k6 * u.z * u.x + k7 * u.x * u.y * u.z,
		du * vec3(k1 + k4 * u.y + k6 * u.z + k7 * u.y * u.z, k2 + k5 * u.z + k4 * u.x + k7 * u.z * u.x, k3 + k6 * u.x + k5 * u.y + k7 * u.x * u.y));
}

void vertex() {
	place = VERTEX * vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
	piece = vec2(floor(COLOR.r * 50.0 + 0.5), (step(0.375, fract(COLOR.g * 16.0)) + step(0.625, fract(COLOR.g * 16.0))) * 0.5);
	up_way = MODEL_NORMAL_MATRIX * NORMAL;
	own = fixed_wear ? vec3(0.0) : floor(fract(MODEL_MATRIX[3].xyz * 0.713) * 97.0); // Each one that stands about wears differently.
}

void fragment() {
	int made_of = int(floor(COLOR.g * 16.0));
	float far = smoothstep(melt_from, melt_to, length(VERTEX));
	float broad = soft_noise(place * 1.5 + own + 40.0);
	float open = COLOR.b;
	float sky = smoothstep(0.35, 0.9, normalize(up_way).y);
	float wet = damp * (1.0 - smoothstep(0.35, 1.0, place.y / damp_height + (broad - 0.5) * 0.9));
	vec3 color = vec3(0.10, 0.075, 0.075); // 7: the dark inside a thing.
	float rough = 1.0, metal = 0.0, shine = 0.25;
	NORMAL_MAP_DEPTH = 0.0;
	NORMAL_MAP = vec3(0.5, 0.5, 1.0);
	if (made_of <= 3) {
		bool plain = UV.y < 0.05 && UV.x > 0.95; // A spot no carving uses: plain sheets and turned shapes.
		vec4 s = plain ? vec4(1.0, 0.0, 1.0, 0.0) : texture(surface, UV);
		s.a *= 1.0 - far * 0.6;
		s.g *= 1.0 - far * 0.5;
		vec3 bare = mix(wood, grey_wood, clamp((COLOR.r - 0.35) * 0.7 + smoothstep(0.35, 0.8, broad) * 0.5 + sky * salt * (1.0 - wet) * 0.55, 0.0, 1.0)) * (0.82 + 0.30 * COLOR.r);
		int which = mixed > 0.5 && made_of == 0 ? int(hash(own + 7.0) * 3.99) : made_of; // 3: this one never had any.
		vec3 coat = (which == 0 ? paint_a : (which == 1 ? paint_b : paint_c)) * (0.92 + 0.16 * COLOR.r);
		float chip = s.g * 0.55 + s.a * 0.30 + soft_noise(place * 5.0 + own) * 0.30 + broad * 0.38 + (worn - 0.5) * 0.7;
		float left = which == 3 ? 0.0 : 1.0 - smoothstep(0.68, 0.76, chip);
		bare = mix(bare, coat, which == 3 ? 0.0 : 0.18);
		float crack = 0.0;
		if (weathered > 0.0) {
			vec3 board = own + piece.x * vec3(3.0, 7.0, 5.0); // Each board ages by itself.
			bool stands = abs(piece.y - 0.5) < 0.25;
			vec3 fine = stands ? vec3(1.0, 0.0, 1.0) : (piece.y > 0.5 ? vec3(1.0, 0.0, 0.0) : vec3(0.0, 1.0, 1.0)); // Across the grain.
			float along = stands ? place.y : place.x; // Upright pieces: nails_at is heights, half_long is half the height.
			vec3 q = place + fine * (soft_noise(place * 3.0 + board) - 0.5) * 0.035; // Grain is never quite straight.
			float big = soft_noise(place * mix(vec3(1.3), vec3(4.0), fine) + board);
			float streak = soft_noise(q * mix(vec3(1.2), vec3(26.0), fine) + board);
			float tip = smoothstep(half_long - 0.30, half_long, abs(stands ? place.y - half_long : place.x));
			float age = hash(board + 3.0);
			float sun = clamp(0.30 + sky * 0.35 + (big - 0.5) * 1.1 + (age - 0.35) * 0.6 + tip * 0.35, 0.0, 1.0) * smoothstep(-0.10, 0.45, COLOR.r); // A piece with a low tone stays brown.
			vec3 old = mix(under, silver, smoothstep(0.05, 0.85, sun));
			old *= mix(0.80, 1.12, smoothstep(0.25, 0.75, streak));
			old = mix(old, moss, smoothstep(0.45, 0.75, soft_noise(place * vec3(2.2, 5.0, 5.0) + board + 11.0) + 0.45 * (1.0 - smoothstep(0.05, 0.40, place.y)) - 0.25) * 0.5);
			float line = abs(soft_noise(q * mix(vec3(0.8), vec3(13.0), fine) + board + 5.0) - 0.5);
			crack = (1.0 - smoothstep(0.012, 0.05, line)) * smoothstep(0.42, 0.62, big * 0.6 + tip * 0.5 + age * 0.25) * (1.0 - far);
			vec3 row = abs(vec3(along) - nails_at - nails_lean.x - nails_lean.y * place.y - nails_lean.z * nails_at * place.y);
			float near = min(row.x, min(row.y, row.z)) + (streak - 0.5) * 0.10 + (big - 0.5) * 0.10;
			old = mix(old, rust, (1.0 - smoothstep(0.0, 0.10, near)) * 0.38);
			old = mix(old, silver * 1.12, s.g * 0.6);
			old = mix(old, grime, clamp(smoothstep(0.10, 0.75, s.a) * 0.70 + crack * 0.75 + (1.0 - smoothstep(0.15, 0.62, open)) * 0.6, 0.0, 0.9));
			bare = mix(bare, old, weathered);
		}
		color = mix(bare, coat, left);
		color *= mix(vec3(1.0), vec3(0.58, 0.50, 0.50), smoothstep(0.15, 0.95, s.a) * 0.6); // Hollows.
		color *= 1.0 + 0.45 * s.g * (1.0 - left * 0.6);                                    // Rubbed edges.
		open *= mix(0.72, 1.0, s.r);
		rough = mix(0.80, 0.55, left);
		shine = 0.4;
		NORMAL_MAP = plain ? vec3(0.5, 0.5, 1.0) : texture(normal_map, UV).rgb;
		NORMAL_MAP_DEPTH = depth * (1.0 - far * 0.6);
	} else if (made_of == 4) {
		color = mix(rope_low, rope_high, COLOR.r);
		rough = 0.72; // Low enough for one broad soft light along it.
		shine = 0.35;
	} else if (made_of == 5) {
		color = mix(iron, iron_edge, COLOR.r * COLOR.r * 0.8);
		color = mix(color, vec3(0.34, 0.19, 0.13), smoothstep(0.62, 0.85, broad) * 0.35);
		rough = mix(0.46, 0.30, COLOR.r);
		metal = 0.75;
		shine = 0.6;
		float eaten = rusty * smoothstep(0.38, 0.60, soft_noise(place * 5.0 + own + 20.0) * 0.7 + soft_noise(place * 19.0 + own) * 0.3 + (rusty - 0.5) * 0.25);
		color = mix(color, mix(vec3(0.13, 0.055, 0.035), vec3(0.30, 0.115, 0.05), soft_noise(place * 11.0 + own)), eaten);
		rough = mix(rough, 0.88, eaten);
		metal *= 1.0 - eaten;
		shine = mix(shine, 0.25, eaten);
		if (rough_iron > 0.0) {
			vec3 q = place + own + 60.0;
			vec4 beaten = noise_slope(q * 13.0), skin = noise_slope(q * 21.0 + 7.0), pits = noise_slope(q * 58.0), sand = noise_slope(q * 130.0);
			float near = 1.0 - far;
			// Plates of dark skin. Where they have come off, rust lies a step lower.
			float n = skin.x * 0.62 + beaten.x * 0.38 + (pits.x - 0.5) * 0.16 + (COLOR.r - 0.4) * 0.10 + (0.5 - rusty) * 0.30;
			float plate = smoothstep(0.45, 0.52, n);
			float lip = plate * (1.0 - plate) * 4.0;
			float pit = smoothstep(0.62, 0.80, pits.x);
			vec3 slope = beaten.yzw * 0.30 + skin.yzw * (0.06 + 0.55 * lip) - pits.yzw * (0.10 + 0.22 * pit) * near + sand.yzw * mix(0.16, 0.05, plate) * near;
			slope = mat3(VIEW_MATRIX) * mat3(MODEL_MATRIX) * slope;
			NORMAL = normalize(NORMAL - (slope - NORMAL * dot(slope, NORMAL)) * rough_iron * (1.0 - far * 0.6));
			vec3 dark_skin = iron * mix(0.72, 1.35, beaten.x) * mix(vec3(1.0), vec3(1.10, 0.96, 0.92), broad);
			vec3 under_skin = mix(vec3(0.075, 0.042, 0.034), vec3(0.235, 0.088, 0.040), smoothstep(0.30, 0.78, skin.x * 0.4 + pits.x * 0.35 + sand.x * 0.35));
			float rub = smoothstep(0.66, 1.00, COLOR.r + (pits.x - 0.5) * 0.5 + (beaten.x - 0.5) * 0.9); // Worn bright, in broken patches.
			dark_skin = mix(dark_skin, vec3(0.16, 0.075, 0.05), smoothstep(0.45, 0.75, sand.x * 0.5 + skin.x * 0.5) * 0.45); // Rust bleeds through it.
			vec3 old_iron = mix(under_skin, dark_skin, plate);
			old_iron = mix(old_iron, iron_edge * 0.62, lip * 0.16 * near);
			old_iron *= 1.0 - 0.45 * pit * near;
			old_iron = mix(old_iron, iron_edge, rub * 0.72);
			color = mix(color, old_iron, rough_iron);
			rough = mix(rough, mix(mix(0.92, 0.70, plate), 0.40, rub), rough_iron);
			metal = mix(metal, mix(0.12 * plate, 0.60, rub), rough_iron);
			shine = mix(shine, 0.30, rough_iron);
		}
	} else if (made_of == 6 || (made_of >= 9 && made_of <= 11)) {
		color = made_of == 6 ? cloth * (0.88 + 0.20 * COLOR.r) : (made_of == 9 ? cloth_b : (made_of == 10 ? cloth_c : cloth_d)) * (0.70 + 0.40 * COLOR.r) * (0.93 + 0.14 * broad);
		rough = 0.95;
		shine = 0.15;
	} else if (made_of == 8) {
		color = rubber * (0.9 + 0.2 * COLOR.r);
		rough = 0.26;
		shine = 0.55;
	}
	if (made_of <= 6) {
		color *= mix(vec3(1.0), vec3(0.60, 0.57, 0.62), wet);
		rough = mix(rough, 0.42, wet * 0.8);
	}
	color = mix(color, vec3(dot(color, vec3(0.3, 0.55, 0.15))) * vec3(1.02, 1.0, 0.96), natural * 0.35);
	ALBEDO = color * mix(corner_shade, vec3(1.0), smoothstep(0.0, 0.85, open));
	AO = open;
	AO_LIGHT_AFFECT = 0.35;
	ROUGHNESS = rough;
	METALLIC = metal;
	SPECULAR = shine;
}
