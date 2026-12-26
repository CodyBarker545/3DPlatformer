shader_type spatial;
render_mode cull_disabled;
#include "res://Assets/Styles/PaintedComic/Comic.gdshaderinc"

// Clapboard and tin sheets on the sheds, drawn in each board's own metres, so the drawing bends with a bent wall.
// A board has its own tone, a line of shade that swells on one edge and a lit, chipped lip on the other. Tin has ribs and rust instead.
uniform vec3 color_a : source_color = vec3(0.61, 0.16, 0.13);
uniform vec3 color_b : source_color = vec3(0.52, 0.12, 0.12);
uniform vec3 color_c : source_color = vec3(0.70, 0.23, 0.17);
uniform vec3 under : source_color = vec3(0.50, 0.33, 0.31);
varying vec3 world_way;

void vertex() {
	world_way = MODEL_NORMAL_MATRIX * NORMAL;
}

void fragment() {
	float id = UV2.y;
	float away = length(VERTEX);
	vec3 color = id < 0.36 ? color_a : (id < 0.7 ? color_b : color_c);
	vec2 at = vec2(UV.x + id * 37.0, UV.y + id * 91.0);
	float soft = max(fwidth(UV.x), 0.004);
	float near = clamp(0.16 / soft, 0.0, 1.0);
	if (color_a.b > color_a.r) {
		color = mix(color, vec3(0.215, 0.330, 0.365), 0.55);
		float wave = fract(UV.x / 0.42);
		color *= 1.0 + near * (0.22 * smoothstep(0.08, 0.14, wave) * (1.0 - smoothstep(0.32, 0.38, wave)) - 0.24 * smoothstep(0.62, 0.68, wave) * (1.0 - smoothstep(0.90, 0.96, wave)));
		color = mix(color, vec3(0.330, 0.135, 0.065), flaked(at / 5.0, 0.16).x * 0.8);
		color = surface == 3 ? surfaced(color, at, 1.0, 1) : color;
	} else {
		vec2 bare = flaked(at / 5.0, 0.09); // Paint gone, grey wood under it.
		color = grained(color, at, 0.62, away);
		color = mix(color, under * vec3(0.92, 0.98, 1.0), bare.x * 0.75);
		if (surface > 0) { // Painted boards come out a little darker near by, so these do too.
			bare.y = 0.21 * (1.0 - smoothstep(0.03, 0.12, clamp(fwidth(texture(marks, at / 5.0).b), 0.004, 0.2)));
		}
		color = mix(color, deep(color), bare.y * 0.8);
	}
	color = mix(color, pale(color), chipped(UV2.x - UV.x, vec2(at.y, id * 9.0), 0.035) * 0.55);
	float swell = 0.045 + 0.055 * texture(marks, vec2(id * 5.0, at.y / 7.0)).b;
	vec3 line = mix(deep(color), inky(color), comic * 0.8 * (1.0 - smoothstep(14.0, 40.0, away)));
	color = mix(color, line, (1.0 - smoothstep(swell, swell + soft, UV.x)) * near * 0.95);
	vec3 way = normalize(world_way) * (FRONT_FACING ? 1.0 : -1.0);
	ALBEDO = form(color, way, COLOR.r);
	found = lay(at, 0.0, 0.0, NORMAL, VIEW, VERTEX);
	felt = touched(NORMAL, VERTEX, at, 1.0, stuff);
	AO = shade_depth();
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
