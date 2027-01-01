shader_type spatial;

// Turf, trodden earth, beach and flat red rock in one. The shape is in the normal maps, so light does the drawing; the colours stay calm.
// UV counts the repeating ground picture. Vertex colour: R soft shade on a lip, G where a lip turns and catches the light, B turf hanging over (0: the bare ground goes over the edge).
uniform sampler2D turf_normal : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D dirt_normal : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D surface : filter_linear_mipmap_anisotropic; // R turf shade, G how high a blade lies, B earth shade, A stones in the earth.
uniform sampler2D sand : filter_linear_mipmap_anisotropic; // R G slope, B shade, A pebbles.
uniform sampler2D slab : filter_linear_mipmap_anisotropic; // R G slope, B shade, A tone.
uniform sampler2D mask : filter_linear_mipmap, repeat_disable; // The land from above: R trodden, G soft shade, B dry (1 is hay), A 0 earth, 0.5 flat rock, 1 sand.
uniform vec2 map_corner = vec2(-74.0, -72.0); // Where the mask's first pixel lies in the world, and what it covers, in metres. As in Tools/art/village_ground.py.
uniform vec2 map_size = vec2(172.0, 142.0);
group_uniforms turf;
uniform vec3 turf_low : source_color = vec3(0.235, 0.345, 0.185);
uniform vec3 turf_high : source_color = vec3(0.385, 0.475, 0.245);
uniform vec3 turf_dry : source_color = vec3(0.52, 0.54, 0.31);
uniform vec3 lip_light : source_color = vec3(0.50, 0.60, 0.30); // Where the turf rolls over an edge.
uniform vec3 patch_cool : source_color = vec3(0.215, 0.375, 0.265); // Broad patches, 8 to 25 m wide, so the grass is not one green.
uniform vec3 patch_olive : source_color = vec3(0.405, 0.415, 0.205);
uniform vec3 patch_straw : source_color = vec3(0.565, 0.515, 0.305);
uniform float patches : hint_range(0.0, 1.0) = 0.75;
uniform float turf_depth : hint_range(0.0, 3.0) = 0.55;
group_uniforms earth;
uniform vec3 dirt_a : source_color = vec3(0.49, 0.36, 0.245);
uniform vec3 dirt_b : source_color = vec3(0.60, 0.46, 0.34);
uniform vec3 pressed_stone : source_color = vec3(0.55, 0.42, 0.37);
uniform float dirt_depth : hint_range(0.0, 3.0) = 0.43;
uniform vec3 hay : source_color = vec3(0.70, 0.57, 0.26);
group_uniforms shore;
uniform vec3 sand_a : source_color = vec3(0.66, 0.54, 0.38);
uniform vec3 sand_b : source_color = vec3(0.76, 0.65, 0.48);
uniform vec3 pebble_a : source_color = vec3(0.50, 0.36, 0.33);
uniform vec3 pebble_b : source_color = vec3(0.68, 0.62, 0.58);
uniform vec3 slab_a : source_color = vec3(0.47, 0.315, 0.28);
uniform vec3 slab_b : source_color = vec3(0.61, 0.44, 0.375);
uniform vec3 edge_light : source_color = vec3(0.80, 0.66, 0.50); // Where bare ground rolls over an edge.
group_uniforms earth;
uniform float bank : hint_range(0.0, 0.3) = 0.043; // How deep the lane looks worn in. It is flat.
group_uniforms calm;
uniform float melt_from = 2.8; // Metres from the camera. Beyond this the detail fades, so a far floor cannot shimmer.
uniform float melt_to = 11.0;
uniform float melt : hint_range(0.0, 1.0) = 0.9;
group_uniforms shade;
uniform vec3 corner_shade : source_color = vec3(0.30, 0.31, 0.42); // Dark corners keep a colour.
instance uniform bool ridge_study = false;
varying vec2 on_map; // Not a short name: SeeThrough.cs adds its own code to every shader.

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

void vertex() {
	on_map = ((MODEL_MATRIX * vec4(VERTEX, 1.0)).xz - map_corner) / map_size;
}

void fragment() {
	vec4 s = texture(surface, UV);
	vec4 m = texture(mask, on_map);
	vec4 beach = texture(sand, UV);
	vec4 plate = texture(slab, UV);
	float far = smoothstep(melt_from, melt_to, length(VERTEX)) * melt;
	// The turf ends in blades, not in a drawn line.
	float earth = smoothstep(0.36, 0.64, m.r + (0.55 - s.g) * 0.36 * (1.0 - far) * smoothstep(0.02, 0.2, m.r));
	earth *= 1.0 - COLOR.b;
	float high = mix(s.g, 0.5, far);
	// Broad greener and drier swathes, from the map: they are what is left of the turf far away.
	vec3 turf = mix(turf_low, turf_high, clamp(high + (m.b - 0.45) * mix(0.35, 1.1, far), 0.0, 1.0));
	turf = mix(turf, turf_dry, clamp(m.b - 0.25, 0.0, 1.0) * mix(0.55, 0.8, far));
	vec2 metre = on_map * map_size;
	float wide = soft_noise(metre / 17.0 + 3.7) * 0.65 + soft_noise(metre / 6.5) * 0.35;
	float other = soft_noise(metre / 12.0 + 31.0) * 0.7 + soft_noise(metre / 4.0 + 9.0) * 0.3;
	float tone = 0.78 + 0.44 * high; // The patches keep the blades' light and dark.
	turf = mix(turf, patch_cool * tone, smoothstep(0.50, 0.68, wide) * patches);
	turf = mix(turf, patch_olive * tone, smoothstep(0.52, 0.36, wide) * patches * 0.8);
	turf = mix(turf, patch_straw * tone, smoothstep(0.60, 0.76, other) * patches * 0.7);
	turf = mix(turf, lip_light, COLOR.g * 0.8);
	turf = mix(turf, vec3(.093,.054,.028), COLOR.b * (1.0 - smoothstep(.0,.23,COLOR.g)));
	vec3 dirt = mix(dirt_a, dirt_b, m.b);
	dirt = mix(dirt, pressed_stone, s.a * 0.7);
	// Sand runs into the cracks of the rock, not along a drawn line.
	float rocky = smoothstep(0.12, 0.38, m.a + (plate.b - 0.8) * 0.25 * step(0.02, m.a));
	float sandy = smoothstep(0.62, 0.88, m.a);
	float pebble = beach.a * (1.0 - far * 0.8);
	vec3 shore = mix(mix(sand_a, sand_b, m.b), mix(pebble_a, pebble_b, beach.a), smoothstep(0.1, 0.3, pebble) * (1.0 - far * 0.7));
	dirt = mix(dirt, mix(slab_a, slab_b, mix(plate.a, 0.5, far * 0.6) * 0.7 + m.b * 0.3), rocky);
	dirt = mix(dirt, shore, sandy);
	dirt = mix(dirt, mix(edge_light, slab_b * 1.15, rocky * (1.0 - sandy)), COLOR.g * 0.6);
	turf = mix(turf, hay * (0.62 + 0.40 * high) * (0.75 + 0.32 * smoothstep(0.9, 1.0, m.b)), smoothstep(0.86, 0.97, m.b) * (1.0 - COLOR.g));
	// Preserve broad sweeps of colour when the small normal detail fades.
	float ridge = 0.;
	if (ridge_study) {
		vec2 local = metre + map_corner - vec2(72.,-2.5);
		ridge = (1. - smoothstep(.12,.39,m.a)) * (1. - smoothstep(.84,.98,m.b));
		vec2 wind = vec2(local.x + local.y * .45, local.y - local.x * .45);
		float bed = soft_noise(wind * vec2(.46,1.24) + wide * 4.);
		float blades = texture(surface,wind * vec2(.23,.48)).g;
		float value = bed * .62 + blades * .38;
		vec3 grass = mix(vec3(.032,.115,.052),vec3(.19,.34,.046),smoothstep(.18,.68,value));
		grass = mix(grass,vec3(.40,.44,.075),smoothstep(.57,.84,value));
		turf = mix(turf,grass * (.69 + .6*s.r),ridge * .83 * (1.-COLOR.b));
		// A pressed centre, gravel shoulders and moss breaking through the verge.
		vec4 gravel = texture(sand, wind * vec2(.43,.56));
		vec4 rock = texture(slab, wind * vec2(.22,.31));
		float grit = smoothstep(.27,.62,gravel.a + .19*(bed-.5));
		float worn = smoothstep(.52,.96,m.r + .26*(bed-.5));
		vec3 clay = mix(vec3(.235,.098,.056),vec3(.51,.284,.127),.57*worn + .43*bed);
		clay *= .72 + .32*s.b + .19*gravel.b;
		clay = mix(clay,vec3(.51,.366,.245)*(.6 + .55*rock.b),grit*(.76-.44*worn));
		dirt = mix(dirt,clay,ridge*.83);
		float crust = smoothstep(.58,.73,.62*bed + rock.a*.38 + .16*(1.-m.g));
		turf = mix(turf,vec3(.067,.138,.046)*(.65+.63*rock.b),crust*ridge*.64);
		// Wind-combed meadow, reddish peat and loose stones along the worn margins.
		float folds = soft_noise(wind*vec2(.81,1.93)+vec2(1.72*bed,wide));
		float meadow = smoothstep(.21,.79,folds*.46+bed*.34+wide*.20);
		vec3 growth = mix(vec3(.029,.096,.041),vec3(.229,.354,.069),meadow);
		growth *= .69+.52*s.r+.20*blades;
		turf = mix(turf,growth,ridge*.58*(1.-COLOR.b));
		float dry_field = smoothstep(.86,.97,m.b)*(1.-COLOR.b);
		turf = mix(turf,mix(growth,vec3(.375,.367,.077),.31+.40*folds)*(.57+.75*s.r),dry_field*.89);
		float shoulder = smoothstep(.12,.49,m.r)*(1.-smoothstep(.55,.94,m.r));
		float gravel_edge = smoothstep(.38,.67,gravel.a*.64+rock.a*.36+folds*.17);
		dirt = mix(dirt,vec3(.365,.206,.144)*(.72+.51*plate.b),ridge*shoulder*.76);
		dirt *= 1.+ridge*(.26*(gravel.b-.52)+.18*(folds-.5));
		earth = mix(earth,smoothstep(.30,.68,m.r+.36*(folds-.5)+.19*(gravel_edge-.5)),ridge*shoulder);
		plate = mix(plate,rock,ridge);
		rocky = max(rocky,ridge * (.18 + .48*grit));
		earth = mix(earth,smoothstep(.27,.73,m.r + (blades-.5)*.42 + (folds-.5)*.25)*(1.-COLOR.b),ridge*(1.-.73*shoulder));
	}
	float bare_open = mix(mix(s.b, plate.b, rocky), beach.b, sandy);
	float open = mix(mix(s.r, 0.86, far), mix(bare_open, 0.92, far), earth) * m.g * COLOR.r;
	ALBEDO = mix(turf, dirt, earth) * mix(corner_shade, vec3(1.0), smoothstep(0.0, 0.95, open));
	AO = open;
	AO_LIGHT_AFFECT = 0.25;
	ROUGHNESS = mix(0.88, 0.95, earth) - .19 * ridge * rocky;
	SPECULAR = 0.25;
	vec2 a = (texture(turf_normal, UV).xy * 2.0 - 1.0) * turf_depth;
	vec2 b = (texture(dirt_normal, UV).xy * 2.0 - 1.0) * dirt_depth;
	b = mix(mix(b, (plate.rg * 2.0 - 1.0) * 0.8, rocky), (beach.rg * 2.0 - 1.0) * 0.6, sandy);
	vec2 bend = mix(a, b, earth) * (1.0 - (0.8 - ridge * .52) * far);
	vec2 px = 1.0 / vec2(textureSize(mask, 0));
	vec2 down = vec2(texture(mask, on_map + vec2(px.x, 0.0)).r - texture(mask, on_map - vec2(px.x, 0.0)).r, texture(mask, on_map + vec2(0.0, px.y)).r - texture(mask, on_map - vec2(0.0, px.y)).r) / (2.0 * px * map_size);
	bend += vec2(down.x, -down.y) * bank * 2.0 * (1.0 - COLOR.g) * (1.0 - far);
	NORMAL_MAP = vec3(clamp(bend, -0.95, 0.95) * 0.5 + 0.5, 1.0);
	NORMAL_MAP_DEPTH = 1.0;
}
