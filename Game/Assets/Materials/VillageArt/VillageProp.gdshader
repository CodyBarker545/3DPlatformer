shader_type spatial;

// Houses and props we already had, in the new soft light: their own painted picture, with bumps and dark corners baked from the detailed original.
uniform sampler2D paint : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D bumps : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D dark : hint_default_white, filter_linear_mipmap;
uniform float depth = 1.0;
uniform float strength = 1.0;                                   // How bright the picture is under this light.
uniform float rough = 0.85;
uniform float glow = 0.0;                                       // Windows: where the picture is see-through it shines.
uniform float natural = 0.0;                                    // The C key: greyer, more weathered.
uniform float repaint = 0.0;                                    // 1: walls of the hue below get the new colour.
uniform vec3 old_paint : source_color = vec3(0.7, 0.1, 0.1);
uniform vec3 new_paint : source_color = vec3(0.1, 0.3, 0.7);

void fragment() {
	vec4 c = texture(paint, UV);
	vec3 col = c.rgb;
	if (repaint > 0.0) {
		float light = dot(col, vec3(0.3, 0.5, 0.2));
		vec3 way = normalize(col - vec3(min(col.r, min(col.g, col.b))) + 1e-4);
		vec3 want = normalize(old_paint - vec3(min(old_paint.r, min(old_paint.g, old_paint.b))) + 1e-4);
		float top = max(col.r, max(col.g, col.b));
		float sat = (top - min(col.r, min(col.g, col.b))) / max(top, 1e-3);
		float is_wall = smoothstep(0.90, 0.97, dot(way, want)) * smoothstep(0.62, 0.80, sat);
		vec3 painted = new_paint * light / max(dot(old_paint, vec3(0.3, 0.5, 0.2)), 1e-3);
		col = mix(col, painted, is_wall * repaint);
	}
	float corner = texture(dark, UV).r;
	col *= strength;
	col = mix(col, vec3(dot(col, vec3(0.3, 0.55, 0.15))) * vec3(1.02, 1.0, 0.96), natural * 0.3);
	ALBEDO = col * mix(0.5, 1.0, corner);
	AO = corner;
	AO_LIGHT_AFFECT = 0.35;
	NORMAL_MAP = texture(bumps, UV).rgb;
	NORMAL_MAP_DEPTH = depth;
	EMISSION = c.rgb * glow * clamp((1.0 - c.a) / 0.7, 0.0, 1.0);
	ROUGHNESS = rough;
	SPECULAR = 0.35;
}
