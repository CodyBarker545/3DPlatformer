shader_type spatial;
render_mode skip_vertex_transform, cull_disabled, depth_draw_never, blend_mix;
// The flat cartoon shapes of the effects: two flat colours and a dark ink edge, drawn with maths, so there is no picture file.
// Light and shade fall on the whole piece at once, so a puff in shade is a shaded puff. Placed by Pieces.gdshader.

// 0 puff, 1 splat with a hole, 2 drop, 3 star, 4 jagged burst, 5 dash, 6 zigzag.
uniform int shape = 0;
uniform int middle_shape = 3;
uniform bool faces_camera = true; // Off for a splat, which lies on its surface.
uniform vec3 body : source_color = vec3(0.86, 0.79, 0.67);
uniform vec3 shade : source_color = vec3(0.55, 0.49, 0.58);
uniform vec3 core : source_color = vec3(0.90, 0.86, 0.78); // The pale middle of the jagged burst.
uniform vec3 ink : source_color = vec3(0.045, 0.05, 0.11);
uniform float ink_pixels = 2.2; // At 720 lines, like the frog's outline.
uniform float own_light = 0.12;
uniform float toward_camera = 0.25; // Metres. Keeps low pieces from being cut by the boards.
uniform float fade_from = 0.45; // Part of its life after which it starts to vanish.

varying flat vec4 piece;
varying flat vec2 light_way;

void vertex() {
	piece = INSTANCE_CUSTOM;
	vec2 turn = vec2(cos(piece.x), sin(piece.x));
	light_way = vec2(turn.x * -0.45 + turn.y * 0.9, turn.y * 0.45 + turn.x * 0.9);
	vec2 corner = vec2(VERTEX.x * turn.x - VERTEX.y * turn.y, VERTEX.x * turn.y + VERTEX.y * turn.x);
	vec3 centre = (VIEW_MATRIX * vec4(MODEL_MATRIX[3].xyz, 1.0)).xyz;
	if (faces_camera)
		VERTEX = centre + vec3(corner * length(MODEL_MATRIX[0].xyz), 0.0);
	else
		VERTEX = (VIEW_MATRIX * MODEL_MATRIX * vec4(corner, 0.0, 1.0)).xyz;
	NORMAL = (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz; // Lit like the ground, however it is turned.
	vec4 screen = PROJECTION_MATRIX * vec4(VERTEX, 1.0);
	vec3 pulled = VERTEX * (1.0 - min(toward_camera / length(VERTEX), 0.5));
	vec4 nearer = PROJECTION_MATRIX * vec4(pulled, 1.0);
	screen.z = nearer.z / nearer.w * screen.w;
	POSITION = screen;
}

float pick(float number) {
	return fract(sin(number * 12.9898 + 4.1) * 43758.5453);
}

float capsule(vec2 p, vec2 a, vec2 b, float ra, float rb) {
	vec2 along = b - a;
	float h = clamp(dot(p - a, along) / dot(along, along), 0.0, 1.0);
	return length(p - a - along * h) - mix(ra, rb, h);
}

// After Inigo Quilez's star. Sharp is from 2 to points.
float star(vec2 p, float r, float points, float sharp) {
	float an = PI / points;
	float en = PI / sharp;
	vec2 acs = vec2(cos(an), sin(an));
	vec2 ecs = vec2(cos(en), sin(en));
	float bn = mod(atan(p.x, p.y), 2.0 * an) - an;
	p = length(p) * vec2(cos(bn), abs(sin(bn)));
	p -= r * acs;
	p += ecs * clamp(-dot(p, ecs), 0.0, r * acs.y / ecs.y);
	return length(p) * sign(p.x);
}

float distance_to(int kind, vec2 p, float seed) {
	if (kind == 0) {
		float d = length(p + vec2(0.0, 0.08)) - 0.46;
		for (int i = 0; i < 4; i++) {
			float a = seed * 6.28 + float(i) * 1.6;
			d = min(d, length(p - vec2(cos(a), sin(a) * 0.75) * 0.36) - 0.24 - 0.14 * pick(seed * 9.0 + float(i)));
		}
		return d;
	}
	if (kind == 1) {
		float d = abs(length(p) - 0.42) - 0.13;
		float part = TAU / 9.0;
		float turn = atan(p.y, p.x) + seed * 6.28;
		float number = mod(floor(turn / part), 9.0);
		float local = (fract(turn / part) - 0.5) * part;
		vec2 q = length(p) * vec2(cos(local), sin(local));
		float reach = 0.56 + 0.24 * pick(number + seed * 31.0);
		float arm = min(capsule(q, vec2(0.42, 0.0), vec2(reach, 0.0), 0.15, 0.06), length(q - vec2(reach, 0.0)) - 0.1);
		float h = clamp(0.5 + 0.5 * (arm - d) / 0.08, 0.0, 1.0);
		return mix(arm, d, h) - 0.08 * h * (1.0 - h);
	}
	if (kind == 2)
		return length(p) - 0.62;
	if (kind == 3)
		return star(p, 0.74, 5.0, 2.9) - 0.05;
	if (kind == 4)
		return star(p, mix(0.62, 0.86, pick(floor((atan(p.x, p.y) + PI) / TAU * 9.0) + seed)), 9.0, 3.2);
	if (kind == 5)
		return capsule(p, vec2(0.0, -0.6), vec2(0.0, 0.45), 0.06, 0.34);
	float bolt = capsule(p, vec2(-0.05, -0.75), vec2(0.2, -0.2), 0.06, 0.17);
	bolt = min(bolt, capsule(p, vec2(0.2, -0.2), vec2(-0.2, 0.1), 0.17, 0.2));
	return min(bolt, capsule(p, vec2(-0.2, 0.1), vec2(0.08, 0.62), 0.2, 0.2));
}

void fragment() {
	int kind = piece.w > 0.5 ? middle_shape : shape;
	vec2 p = UV * vec2(2.0, -2.0) + vec2(-1.0, 1.0);
	float seed = piece.z;
	float d = distance_to(kind, p, seed);
	float inner = distance_to(kind, p - light_way * 0.17, seed);
	// Puffs are eaten away from one side like a drawn cloud. The rest get thinner.
	float gone = clamp((piece.y - fade_from) / (1.0 - fade_from), 0.0, 1.0);
	if (kind == 0) {
		float a = seed * 17.0;
		d = max(d, gone * 1.75 - 0.05 - length(p - vec2(cos(a), sin(a)) * 0.7));
	} else
		d += gone * gone * (kind == 1 ? 0.24 : 0.7);
	float pixel = max(length(dFdx(p)), length(dFdy(p)));
	float line = clamp(ink_pixels * VIEWPORT_SIZE.y / 720.0 * pixel, 0.02, 0.16);
	float whole = 1.0 - smoothstep(-pixel, pixel, d);
	if (whole < 0.01)
		discard;
	float inside = 1.0 - smoothstep(-pixel, pixel, d + line);
	float shaded = smoothstep(-pixel, pixel, inner + 0.02);
	vec3 paint = mix(ink, mix(body, shade, shaded), inside);
	if (kind == 4) {
		float heart = star(p, 0.36, 7.0, 3.0) + gone * 0.4;
		paint = mix(paint, core, 1.0 - smoothstep(-pixel, pixel, heart));
	}
	ALBEDO = paint;
	EMISSION = paint * own_light;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
	ALPHA = whole;
}

void light() {
	float lit = LIGHT_IS_DIRECTIONAL ? 0.45 * smoothstep(0.35, 0.65, ATTENUATION) : 0.4 * ATTENUATION;
	DIFFUSE_LIGHT += LIGHT_COLOR / PI * lit;
}
