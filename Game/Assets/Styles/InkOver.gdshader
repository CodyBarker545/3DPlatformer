shader_type canvas_item;

// Draws over the finished 3D picture, under the health ring and menus. First it melts small brush marks into clean
// shapes with crisp edges, then it inks: solid black where it is dark, and a line only where two shapes really meet.
// Inking the raw paint instead turns every speck into a mark, which reads as fuzz. Used by StyleSwitcher.cs.
uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear;
uniform vec3 ink : source_color = vec3(0.055, 0.03, 0.09);
uniform float clean = 6.0; // Marks smaller than this melt away, in pixels on a 1080 screen.
uniform float width = 1.8; // Of a line, in pixels on a 1080 screen.
uniform float bite = 0.30; // How strong an edge must be to get a line. Lower draws more lines.
uniform float black = 0.16; // Anything darker than this turns to solid ink.
uniform float levels = 0.0; // Steps of brightness left in the paint. 0 leaves it alone.
uniform float loud = 1.15;

const vec3 EYE = vec3(0.299, 0.587, 0.114);

void fragment() {
	float scale = 1.0 / (1080.0 * SCREEN_PIXEL_SIZE.y);
	vec2 px = SCREEN_PIXEL_SIZE * scale;
	vec3 middle = textureLod(screen, SCREEN_UV, 0.0).rgb;
	vec3 total = vec3(0.0);
	float weights = 0.0;
	float around = 0.0;
	// Each pixel takes the calmest of eight patches around it: flat inside a shape, sharp at its edge.
	for (int k = 0; k < 8; k++) {
		vec3 mean = middle, square = middle * middle;
		for (int n = 1; n <= 6; n++) {
			float turn = (float(k) + (n % 2 == 0 ? -0.32 : 0.32)) * 0.785398;
			vec3 c = textureLod(screen, SCREEN_UV + vec2(cos(turn), sin(turn)) * px * clean * float(n) / 6.0, 0.0).rgb;
			mean += c;
			square += c * c;
		}
		mean /= 7.0;
		float w = 1.0 / (1.0 + pow(dot(abs(square / 7.0 - mean * mean), vec3(1.0)) * 1200.0, 4.0));
		total += mean * w;
		weights += w;
		around += dot(mean, EYE) / 8.0;
	}
	vec3 paint = total / weights;
	float here = dot(paint, EYE);
	float soft = clamp(fwidth(here), 0.012, 0.05);
	float dark = 1.0 - smoothstep(black - soft, black + soft, here);
	float line = smoothstep(bite, bite + 0.10, (around - here) / (around + 0.10));
	if (levels > 0.0) {
		float at = here * levels;
		float flat_tone = (floor(at) + smoothstep(0.40, 0.60, fract(at))) / levels;
		paint *= mix(1.0, flat_tone / max(here, 0.02), 0.6);
	}
	paint = max(mix(vec3(dot(paint, EYE)), paint, loud), vec3(0.0));
	COLOR = vec4(mix(paint, ink, max(line * 0.85, dark * 0.95)), 1.0);
}
