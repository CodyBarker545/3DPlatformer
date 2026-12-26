shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// The new look's wood. All its shape is in the normal map, so light does the drawing. Nothing is brushed on:
// a calm wood colour, worn paint where the model says paint is left, paler rubbed edges, darker hollows.
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D surface : filter_linear_mipmap_anisotropic; // R soft shade, G worn edge, B paint left, A depth of a carving.
uniform float depth : hint_range(0.0, 3.0) = 1.1;
group_uniforms wood;
uniform vec3 wood_a : source_color = vec3(0.60, 0.47, 0.36); // Boards sit between these two, never far apart, so the floor stays calm.
uniform vec3 wood_b : source_color = vec3(0.68, 0.56, 0.44);
uniform vec3 rubbed : source_color = vec3(0.82, 0.72, 0.58);
uniform vec3 hollow : source_color = vec3(0.40, 0.27, 0.24);
uniform float wood_rough : hint_range(0.0, 1.0) = 0.88;
group_uniforms paint;
uniform vec3 house : source_color = vec3(0.66, 0.15, 0.12);
uniform vec3 trim : source_color = vec3(0.90, 0.85, 0.74);
uniform vec3 boat_paint : source_color = vec3(0.16, 0.50, 0.50);
uniform float paint_rough : hint_range(0.0, 1.0) = 0.52;
group_uniforms calm;
uniform float melt_from = 5.0; // Metres from the camera. Beyond this, carving and gaps fade toward the plain board, so a far floor cannot shimmer.
uniform float melt_to = 24.0;
uniform float melt : hint_range(0.0, 1.0) = 0.85;
group_uniforms shade;
uniform vec3 corner_shade : source_color = vec3(0.40, 0.33, 0.44); // Dark corners keep a colour.

void fragment() {
	vec4 s = texture(surface, UV);
	float far = smoothstep(melt_from, melt_to, length(VERTEX)) * melt;
	s.rga = mix(s.rga, vec3(0.92, 0.12, 0.12), far);
	vec3 wood = mix(wood_a, wood_b, COLOR.r);
	wood = mix(wood, hollow, smoothstep(0.15, 0.95, s.a) * 0.6);
	wood = mix(wood, rubbed, s.g * 0.35);
	vec3 coat = COLOR.g < 0.25 ? house : (COLOR.g < 0.75 ? trim : boat_paint);
	coat *= 0.93 + 0.14 * COLOR.r;
	float painted = smoothstep(0.35, 0.65, s.b);
	vec3 color = mix(wood, coat, painted);
	float open = s.r * mix(COLOR.b, 0.75, far);
	ALBEDO = color * mix(corner_shade, vec3(1.0), smoothstep(0.05, 0.95, open));
	AO = open;
	AO_LIGHT_AFFECT = 0.25;
	ROUGHNESS = mix(wood_rough, paint_rough, painted);
	SPECULAR = 0.4;
	NORMAL_MAP = texture(normal_map, UV).rgb;
	NORMAL_MAP_DEPTH = depth * (1.0 - far * 0.75);
}
