shader_type spatial;
render_mode cull_disabled; // A few slivers at the shelf lips are turned over.
// The west cliff, cut from the Iron Cove sculpt. Shape, fine cracks, shade, colour and turf were baked from it into pictures.
#include "res://Assets/Props/Harbour/HarbourPaint.gdshaderinc"
uniform sampler2D baked_normal : filter_linear_mipmap_anisotropic; // In the section's own space, not along the surface.
uniform sampler2D baked_color : source_color, filter_linear_mipmap_anisotropic; // Alpha: how much turf.
uniform sampler2D baked_shade : filter_linear_mipmap;
uniform sampler2D cracks : filter_linear_mipmap_anisotropic, repeat_enable; // Iron Cove's own crack picture. R G slope, B tone, A light between the cracks.
uniform float crack_tile = 3.8; // Metres of the sculpt to one picture, as in Iron Cove.
uniform float crack_depth : hint_range(0.0, 3.0) = 1.1;
uniform float crack_dark : hint_range(0.0, 1.0) = 0.45;
uniform float turf_match : hint_range(0.0, 1.0) = 0.6; // How far the baked turf takes the harbour's own grass colour.
uniform vec3 sun_balance = vec3(0.80, 0.90, 1.0); // The harbour's warm sun turns the baked dusty rose to orange. This takes that back.
uniform float painted : hint_range(0.0, 1.0) = 0.0; // 0 is plain grey, to judge the shape.
varying vec3 rock_at;
varying vec3 rock_up;
varying vec3 sculpt_at;

void vertex() { rock_at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; rock_up = NORMAL; sculpt_at = VERTEX; }
void fragment() {
	vec3 own = texture(baked_normal, UV).xyz * 2.0 - 1.0;
	float known = smoothstep(0.3, 0.6, length(own)) * smoothstep(-0.3, 0.05, dot(own, rock_up)); // Where the bake found nothing, the plain surface stands in.
	own = normalize(mix(rock_up, own, known));
	vec4 paint = texture(baked_color, UV);
	float shade = mix(0.6, max(texture(baked_shade, UV).r, 0.1), known);
	float blade = mix(texture(surface, rock_at.xz / 4.0).g, 0.5, smoothstep(3.0, 13.0, length(VERTEX)));
	vec3 turf = mix(paint.rgb, turf_paint(rock_at, blade, soft_noise(rock_at * vec3(0.55, 0.3, 0.55) + 43.0)), turf_match);
	vec3 dusty = mix(vec3(dot(paint.rgb, vec3(0.2126, 0.7152, 0.0722))), paint.rgb, 0.84) * sun_balance;
	vec3 c = mix(dusty, turf, smoothstep(0.25, 0.6, paint.a));
	// The cracks lie along the beds, seen from three sides so that no face is stretched.
	float pile = sculpt_at.y - 0.245 * sculpt_at.x;
	vec3 w = pow(abs(own), vec3(6.0)); w /= w.x + w.y + w.z;
	vec4 cx = texture(cracks, vec2(sculpt_at.z + 1.7, pile) / crack_tile), cy = texture(cracks, sculpt_at.xz / crack_tile), cz = texture(cracks, vec2(sculpt_at.x, pile) / crack_tile);
	vec4 near_x = texture(cracks, vec2(sculpt_at.z, pile) / crack_tile * 3.1 + 0.4), near_z = texture(cracks, vec2(sculpt_at.x, pile) / crack_tile * 3.1 + 0.4); // A finer set for when he stands close.
	float close = 0.55 * (1.0 - smoothstep(4.0, 14.0, length(VERTEX)));
	float grassy = smoothstep(0.25, 0.6, paint.a);
	vec2 sx = cx.rg * 2.0 - 1.0 + (near_x.rg * 2.0 - 1.0) * close, sy = cy.rg * 2.0 - 1.0, sz = cz.rg * 2.0 - 1.0 + (near_z.rg * 2.0 - 1.0) * close;
	vec3 tilt = vec3(0.0, sx.y, sx.x) * w.x + vec3(sy.x, 0.0, sy.y) * w.y + vec3(sz.x, sz.y, 0.0) * w.z;
	float line = (1.0 - dot(vec3(cx.a, cy.a, cz.a), w)) + (1.0 - mix(near_z.a, near_x.a, w.x / (w.x + w.z + 0.001))) * close * (1.0 - w.y);
	own = normalize(own + tilt * crack_depth * (1.0 - grassy * 0.85));
	c *= 1.0 - crack_dark * line * (1.0 - grassy);
	float crease = 1.0 - crack_dark * line * (1.0 - grassy);
	ALBEDO = mix(grey * crease, c, painted) * mix(corner_shade, vec3(1.0), smoothstep(0.0, 0.7, shade));
	AO = shade;
	AO_LIGHT_AFFECT = 0.3;
	ROUGHNESS = 0.9;
	SPECULAR = 0.2;
	NORMAL = normalize((VIEW_MATRIX * vec4(MODEL_NORMAL_MATRIX * own, 0.0)).xyz);
}
