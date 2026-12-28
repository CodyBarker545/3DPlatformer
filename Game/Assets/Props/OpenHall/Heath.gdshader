shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_disabled;

// Terrain3D supplies the live region maps, including edits made with its brushes.
uniform int _region_map[1024];
uniform int _region_map_size = 32;
uniform float _region_size = 256.;
uniform highp sampler2DArray _height_maps : repeat_disable;
uniform highp sampler2DArray _color_maps : source_color, filter_linear_mipmap, repeat_disable;
varying float inclination;
varying vec3 heath;
varying vec3 v_vertex;
varying float v_vertex_xz_dist;
varying vec3 v_camera_pos;

ivec3 region(vec2 point) {
	vec2 cell = floor(point / _region_size);
	ivec2 id = ivec2(cell) + _region_map_size / 2;
	int index = clamp(id.y * _region_map_size + id.x, 0, 1023);
	return ivec3(ivec2(point-cell*_region_size), _region_map[index]-1);
}
float elevation(vec2 point) {
	ivec3 address = region(point);
	if (address.z < 0) return -9.;
	return texelFetch(_height_maps,address,0).r;
}
void vertex() {
	v_vertex = (MODEL_MATRIX * vec4(VERTEX,1.)).xyz;
	v_camera_pos = CAMERA_POSITION_WORLD;
	v_vertex_xz_dist = distance(v_vertex.xz,v_camera_pos.xz);
	vec2 p = round(v_vertex.xz);
	VERTEX.y = elevation(p);
	v_vertex.y = VERTEX.y;
	vec2 dx = vec2(1.,0.);
	NORMAL = normalize(vec3(elevation(p-dx)-elevation(p+dx),2.,elevation(p-dx.yx)-elevation(p+dx.yx)));
	inclination = NORMAL.y;
	ivec3 cell = region(p);
	heath = texelFetch(_color_maps,ivec3(cell.xy,max(cell.z,0)),0).rgb;
}
void fragment() {
	float fold = .32 * sin(v_vertex.x*.58 + v_vertex.z*.73);
	float bed = fract((v_vertex.y + .28*v_vertex.x - .24*v_vertex.z + fold)*.41);
	float split = smoothstep(.0,.18,bed) * (1.-smoothstep(.86,1.,bed));
	float cliff = 1. - smoothstep(.57,.89,inclination);
	vec3 shade = heath * mix(vec3(1.),vec3(.57,.59,.72) + .32*split,cliff);
	ALBEDO = shade * mix(.38,1.,smoothstep(-1.4,1.6,v_vertex.y + fold));
	ROUGHNESS = 1.;
}
