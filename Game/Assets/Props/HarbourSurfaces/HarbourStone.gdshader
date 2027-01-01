shader_type spatial;
render_mode cull_disabled;
// Rock that is not baked on its own. Grey-brown and worn on hills and the low shore; red and layered on the sea cliff.
// Vertex color, where the mesh has it: R how open it is, G worn edge, B the bed's own tone, A 1 on a turf cap.
#include "res://Assets/Props/HarbourSurfaces/HarbourSurface.gdshaderinc"
uniform bool red = false;
uniform bool has_marks = true;
uniform sampler2D cracks : filter_linear_mipmap_anisotropic, repeat_enable; // Iron Cove's own. R G slope, B tone, A light between the cracks.
uniform vec3 rose : source_color = vec3(0.545, 0.385, 0.345);
uniform vec3 rust : source_color = vec3(0.415, 0.275, 0.245);
uniform vec3 plum : source_color = vec3(0.335, 0.250, 0.275);
uniform vec3 sandy : source_color = vec3(0.640, 0.490, 0.420);
uniform vec3 grey_tint = vec3(1.0, 0.97, 0.94);
varying vec3 at;
varying vec3 up;
varying vec3 own;

void vertex() { at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; up = normalize(mat3(MODEL_MATRIX) * NORMAL); own = MODEL_MATRIX[3].xyz; }
void fragment() {
	vec3 ax = dFdx(at), ay = dFdy(at);
	vec3 n = normalize(up);
	vec4 marks = has_marks ? COLOR : vec4(1.0, 0.0, 0.5, 0.0);
	float away = length(VERTEX), close = 1.0 - smoothstep(10.0, 45.0, away);
	vec3 w = pow(abs(n), vec3(6.0)); w /= w.x + w.y + w.z;
	float pile = at.y - 0.245 * at.x;
	float soft = soft2(at.xz * 0.45 + at.y * 0.31, 61.0), fine = soft2(at.xz * 1.9 + at.y * 1.3, 62.0);
	vec3 c; vec3 tilt; float shade;
	if (red) {
		vec2 sx = vec2(at.z + 1.7, pile) / 3.8, sy = at.xz / 3.8, sz = vec2(at.x, pile) / 3.8;
		vec4 cx = texture(cracks, sx), cy = texture(cracks, sy), cz = texture(cracks, sz);
		vec4 a = cx * w.x + cy * w.y + cz * w.z;
		vec4 b = texture(cracks, sx * 3.1 + 0.4) * w.x + texture(cracks, sy * 3.1 + 0.4) * w.y + texture(cracks, sz * 3.1 + 0.4) * w.z;
		float bed = soft2(vec2(pile * 1.15 + soft * 0.35, at.x * 0.03), 63.0), thin = soft2(vec2(pile * 4.6 + soft * 0.6, at.x * 0.08), 64.0);
		float tone = clamp(0.32 + (bed - 0.5) * 0.5 + 0.25 + (thin - 0.5) * 0.35 * close + (a.b - 0.5) * 0.7 + (b.b - 0.5) * 0.4 * close + (soft - 0.5) * 0.35, 0.0, 1.0);
		c = mix(rust, rose, smoothstep(0.15, 0.6, tone)); c = mix(c, sandy, smoothstep(0.62, 0.95, tone) * 0.8); c = mix(c, plum, smoothstep(0.55, 0.8, soft2(vec2(at.x * 0.7 + at.z * 0.7, at.y * 0.12), 65.0)) * 0.45 * (1.0 - w.y));
		c *= (1.0 - 0.45 * (1.0 - a.a)) * (1.0 - 0.3 * (1.0 - b.a) * close);
		tilt = (vec3(0.0, cx.y * 2.0 - 1.0, cx.x * 2.0 - 1.0) * w.x + vec3(cy.x * 2.0 - 1.0, 0.0, cy.y * 2.0 - 1.0) * w.y + vec3(cz.x * 2.0 - 1.0, cz.y * 2.0 - 1.0, 0.0) * w.z) * 1.1;
		tilt += vec3((b.r * 2.0 - 1.0) * (w.z + w.y), (b.g * 2.0 - 1.0) * (1.0 - w.y), (b.r * 2.0 - 1.0) * w.x) * 0.6 * close;
		if (!has_marks) { c *= mix(1.0, 0.62, smoothstep(0.35, 0.75, soft2(at.xz * 0.9 + at.y * 0.7, 66.0)) * 0.55) * mix(0.80, 1.08, smoothstep(-0.3, 0.7, n.y)); tilt *= 1.5; }
		shade = 1.0;
	} else {
		// Small stones take their own piece of the picture, or a wall would look like one painted board.
		vec3 p = at + fract(own * vec3(3.7, 5.3, 4.1)) * 6.0;
		Layer a = read_at(ROCK, vec2(p.z, -p.y) / 6.0, vec2(ax.z, -ax.y) / 6.0, vec2(ay.z, -ay.y) / 6.0), b = read_at(ROCK, p.xz / 6.0, ax.xz / 6.0, ay.xz / 6.0), d = read_at(ROCK, vec2(p.x, -p.y) / 6.0, vec2(ax.x, -ax.y) / 6.0, vec2(ay.x, -ay.y) / 6.0);
		c = (a.color * w.x + b.color * w.y + d.color * w.z) * grey_tint * (0.86 + 0.28 * hash3(floor(own * 7.0) + 2000.0));
		tilt = (vec3(0.0, a.tilt.y, a.tilt.x) * w.x + vec3(b.tilt.x, 0.0, -b.tilt.y) * w.y + vec3(d.tilt.x, d.tilt.y, 0.0) * w.z) * 1.1;
		shade = a.shade * w.x + b.shade * w.y + d.shade * w.z;
	}
	c = mix(c, c * 1.25 + 0.03, smoothstep(0.3, 0.75, marks.g) * 0.5); // Worn edges are paler.
	float wet = wet_at(at);
	c *= mix(vec3(1.0), vec3(0.40, 0.40, 0.43), wet);
	c = mix(c, vec3(0.035, 0.032, 0.016), smoothstep(0.45, 0.65, fine) * smoothstep(0.42, 0.20, at.y) * smoothstep(-0.35, 0.05, at.y) * 0.75); // Weed on the tide line.
	// Grass and moss settle on what lies level.
	float cap = has_marks ? step(0.5, marks.a) : 0.0;
	float green = max(cap * smoothstep(-0.1, 0.35, n.y + (fine - 0.5) * 0.5), smoothstep(has_marks ? 0.84 : 0.70, has_marks ? 0.95 : 0.84, n.y + (soft - 0.5) * 0.30 + (fine - 0.5) * 0.12) * smoothstep(1.6, 3.0, at.y));
	if (green > 0.01) {
		Layer l = lay(TURF, at.xz, ax.xz, ay.xz); l.color *= grass_tint(at.xz, 0.5);
		Layer base = Layer(c, 0.5, vec2(0.0), shade), m = lay(MOSS, at.xz, ax.xz, ay.xz);
		base = over(base, m, clamp(green * 1.3, 0.0, 1.0) * (1.0 - cap), 0.6); base = over(base, l, mix(smoothstep(0.5, 1.0, green), green, cap), 0.6);
		tilt = mix(tilt, vec3(base.tilt.x, 0.0, -base.tilt.y), smoothstep(0.2, 0.8, green)); c = base.color; shade = base.shade;
	}
	if (cap > 0.5) c = mix(mix(vec3(0.030, 0.017, 0.010), vec3(0.085, 0.050, 0.028), fine), c, smoothstep(0.1, 0.5, green));
	ALBEDO = c * mix(0.55, 1.0, shade) * mix(corner_shade, vec3(1.0), smoothstep(0.0, 0.8, marks.r));
	AO = marks.r * mix(0.6, 1.0, shade);
	AO_LIGHT_AFFECT = 0.3;
	ROUGHNESS = mix(0.9, wet_rough, wet);
	SPECULAR = mix(0.2, wet_gloss, wet);
	n = normalize(n + tilt * mix(0.35, 1.0, close));
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
}
