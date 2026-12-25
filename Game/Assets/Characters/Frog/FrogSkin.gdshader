shader_type spatial;
// Wet frog skin. The bumps are in the normal map. Over them lies a smooth film of water with its own sharp
// highlight (clearcoat), and a soft made-up sky for it to mirror, because our levels have no reflections.
render_mode diffuse_burley, specular_schlick_ggx;

uniform sampler2D color_map : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic;
// R shade in creases, G roughness, B wetness.
uniform sampler2D surface_map : hint_default_white, filter_linear_mipmap_anisotropic;

uniform float bump_depth : hint_range(0.0, 2.0) = 1.0;
uniform float roughness_scale : hint_range(0.0, 2.0) = 1.0;
group_uniforms calm_color;
// Heroes in other platformers are under a tenth pure color. See Docs/Art/Techniques.md.
uniform float color_strength : hint_range(0.0, 1.0) = 0.68;
uniform float feet_shade : hint_range(0.0, 1.0) = 0.68; // The feet are this much of the head's brightness.
uniform float feet_to_chest = 0.8; // Metres.
varying float up;
group_uniforms wet_film;
uniform float film : hint_range(0.0, 1.0) = 1.0;
uniform float film_roughness : hint_range(0.02, 0.6) = 0.14;
// How far the film follows the bumps under it. 0 is a thick smooth coat.
uniform float film_follows_bumps : hint_range(0.0, 1.0) = 0.35;
group_uniforms mirrored_sky;
uniform float sky_strength : hint_range(0.0, 2.0) = 1.2;
uniform vec3 sky_color : source_color = vec3(0.80, 0.90, 1.0);
uniform vec3 ground_color : source_color = vec3(0.10, 0.16, 0.14);
group_uniforms light_through_skin;
// Thin skin lets a little light through from behind.
uniform vec3 through_color : source_color = vec3(0.16, 0.22, 0.03);

void vertex() {
	up = (MODEL_MATRIX * vec4(VERTEX, 1.0)).y - MODEL_MATRIX[3].y;
}

void fragment() {
	vec3 surface = texture(surface_map, UV).rgb;
	vec3 bumps = texture(normal_map, UV).xyz * 2.0 - 1.0;
	bumps.z = sqrt(max(0.0, 1.0 - dot(bumps.xy, bumps.xy)));
	vec3 skin = texture(color_map, UV).rgb;
	float low = 1.0 - smoothstep(0.0, feet_to_chest, up);
	skin = mix(vec3(dot(skin, vec3(0.3, 0.59, 0.11))), skin, color_strength * (1.0 - 0.2 * low));
	ALBEDO = skin * mix(1.0, feet_shade, low);
	AO = surface.r;
	AO_LIGHT_AFFECT = 0.35;
	ROUGHNESS = clamp(surface.g * roughness_scale, 0.05, 1.0);
	SPECULAR = 0.5;
	CLEARCOAT = film * surface.b;
	CLEARCOAT_ROUGHNESS = film_roughness;
	BACKLIGHT = through_color;

	vec3 film_normal = normalize(TANGENT * bumps.x * film_follows_bumps + BINORMAL * bumps.y * film_follows_bumps + NORMAL * bumps.z);
	float facing = clamp(dot(film_normal, VIEW), 0.0, 1.0);
	vec3 mirrored = (INV_VIEW_MATRIX * vec4(reflect(-VIEW, film_normal), 0.0)).xyz;
	// Two bright breaks in the clouds, narrow so they read as wet streaks and not as haze, and a faint sky.
	float sky = smoothstep(-0.05, 0.5, mirrored.y) * 0.22;
	sky += smoothstep(0.80, 0.90, dot(mirrored, normalize(vec3(-0.45, 0.80, 0.40)))) * 0.75;
	sky += smoothstep(0.88, 0.94, dot(mirrored, normalize(vec3(0.65, 0.60, -0.45)))) * 0.75;
	vec3 seen = mix(ground_color * 0.3, sky_color, clamp(sky, 0.0, 1.0)) * max(sky, 0.15);
	float bounce = 0.16 + 0.84 * pow(1.0 - facing, 3.5);
	seen *= mix(ALBEDO * 1.6, vec3(1.0), clamp(sky, 0.0, 1.0));
	EMISSION = seen * bounce * sky_strength * film * surface.b * surface.r;

	NORMAL_MAP = texture(normal_map, UV).rgb;
	NORMAL_MAP_DEPTH = bump_depth;
}
