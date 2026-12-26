shader_type spatial;

// Weathered timber for plain greybox beams, posts and planks, which have no picture layout. The grain follows the piece's long side.
// The grooves are worked out here, so light catches them. Coloured by paint, worn away in patches.
uniform vec3 wood : source_color = vec3(0.375, 0.325, 0.28);
uniform vec3 grey_wood : source_color = vec3(0.47, 0.46, 0.435); // Salt and sun.
uniform vec3 paint : source_color = vec3(0.5, 0.5, 0.5);
uniform float painted : hint_range(0.0, 1.0) = 0.0;
uniform float board = 0.42;                                     // Metres. A beam thinner than this is one piece.
uniform float natural = 0.0;
instance uniform int grain_way = 1;                                // The long side: 0 x, 1 y, 2 z.
varying vec3 place;
varying vec3 side;

float hash(vec2 p) {
	uvec2 q = uvec2(ivec2(p)); // Whole numbers: the usual fract() version tears between cells (RegularWater.gdshader).
	uint n = (q.x * 1597334673u) ^ (q.y * 3812015801u);
	n = (n ^ (n >> 15u)) * 2246822519u;
	n ^= n >> 13u;
	return float(n & 16777215u) / 16777215.0;
}

float soft_noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

// x across the boards, y along them.
float carved(vec2 p) {
	float gap = abs(fract(p.x / board + 0.5) - 0.5) * board;
	float grain = soft_noise(vec2(p.x * 13.0, p.y * 0.9)) * 0.7 + soft_noise(vec2(p.x * 31.0, p.y * 1.7)) * 0.3;
	return smoothstep(0.0, 0.03, gap) * 0.022 + grain * 0.010;
}

void vertex() {
	place = VERTEX;
	side = NORMAL;
}

void fragment() {
	vec3 a = abs(side);
	vec3 p = grain_way == 0 ? place.yxz : (grain_way == 1 ? place : place.xzy); // y is now along the grain.
	vec3 n = grain_way == 0 ? a.yxz : (grain_way == 1 ? a : a.xzy);
	vec2 at = n.x > n.z ? vec2(p.z, p.y) : vec2(p.x, p.y);
	bool end = n.y > max(n.x, n.z);
	at = end ? p.xz : at;
	at.x += 0.5 * board;
	float far = smoothstep(9.0, 32.0, length(VERTEX));
	float here = carved(at);
	float which = floor(at.x / board);
	float broad = soft_noise(at * vec2(0.9, 0.35) + which * 7.3);
	vec3 color = mix(wood, grey_wood, smoothstep(0.25, 0.8, broad)) * (0.88 + 0.24 * hash(vec2(which, 3.0)));
	color = mix(color, paint * (0.9 + 0.2 * broad), painted * smoothstep(0.72, 0.60, broad * 0.6 + here * 14.0));
	color *= mix(mix(0.62, 1.0, smoothstep(0.0, 0.022, here)), 0.94, far);
	color = mix(color, vec3(dot(color, vec3(0.3, 0.55, 0.15))), natural * 0.3);
	// The slope of the carving, seen on the screen.
	vec3 dx = dFdx(VERTEX), dy = dFdy(VERTEX);
	vec3 r1 = cross(dy, NORMAL), r2 = cross(NORMAL, dx);
	float det = dot(dx, r1);
	vec3 slope = sign(det) * (dFdx(here) * r1 + dFdy(here) * r2);
	NORMAL = normalize(mix(normalize(abs(det) * NORMAL - slope), NORMAL, far));
	ALBEDO = color;
	ROUGHNESS = 0.86;
	SPECULAR = 0.3;
}
