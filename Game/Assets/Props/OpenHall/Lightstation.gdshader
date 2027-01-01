shader_type spatial;
render_mode diffuse_burley, specular_disabled;
// Salt-worn painted masonry, standing-seam lantern roof and tarred boards.
uniform sampler2D grain : repeat_enable, filter_linear_mipmap_anisotropic;
uniform int finish = 0; // tower, roof, wood, gallery trim
varying vec3 p;
varying vec3 axis;
void vertex() {
	p = VERTEX;
	axis = NORMAL;
}
void fragment() {
	float angle = atan(p.z,p.x + .00001) / TAU + .5;
	float h = p.y;
	vec2 uv = vec2(angle * 12., h * .24);
	vec2 board = abs(axis.y) > .5 ? p.zx : vec2(abs(axis.x) > .5 ? p.z : p.x,p.y);
	if (finish == 2) uv = board * vec2(.32,2.1);
	vec3 salt = texture(grain,uv).rgb;
	vec3 wear = texture(grain,uv * vec2(3.,2.) + .16).rgb;
	float brush = dot(salt - .5,vec3(.43,.28,.16)) + .24*(wear.g-.5);
	vec3 paint = vec3(.56,.068,.042);
	if (finish == 0) {
		// One broad daymark, with the red foot above the tide.
		float red = max(1.-step(3.01,h),step(17.6,h)-step(23.4,h));
		vec3 milk = mix(vec3(.59,.665,.69),vec3(.955,.882,.708),.52+brush);
		paint = mix(milk,paint,red);
		vec2 brick = vec2(angle*34.,h*1.55);
		brick.x += .5*mod(floor(brick.y),2.);
		vec2 edge = abs(fract(brick)-.5);
		float joint = max(smoothstep(.48,.5,edge.x),smoothstep(.45,.5,edge.y));
		paint *= 1.-.15*joint*(1.-smoothstep(10.,36.,length(VERTEX)));
		paint *= .70+.30*smoothstep(-.05,.95,h+brush*.55);
		float belt = min(abs(h-3.),min(abs(h-17.6),abs(h-23.4)));
		paint = mix(paint,vec3(.118,.06,.047),1.-smoothstep(.065,.095,belt));
		paint = mix(paint,vec3(.93,.58,.19),1.-smoothstep(.016,.034,abs(belt-.148)));
		paint = mix(paint,vec3(.53,.43,.328),smoothstep(.70,.84,salt.r*.62+wear.g*.38)*.6);
	} else if (finish == 1) {
		float rib = fract(angle*32.);
		paint *= .7 + .3*smoothstep(.01,.08,rib) + .32*smoothstep(.93,.99,rib);
		paint *= .72+.28*smoothstep(41.1,41.5,h);
	} else if (finish == 3) {
		paint = mix(vec3(.025,.049,.068),vec3(.071,.131,.142),salt.g);
		float band = min(abs(h-34.61),abs(h-41.1));
		paint = mix(paint,vec3(.84,.419,.095),1.-smoothstep(.038,.064,band));
		if (axis.y > .65) paint = vec3(.24,.172,.125);
	} else {
		float seam = abs(fract(board.y*3.5+.5)-.5);
		float streak = sin(board.y*87.+salt.g*7.+p.z*.36);
		paint = mix(vec3(.132,.057,.036),vec3(.46,.281,.137),.54+.16*streak+brush);
		paint *= (.58+.42*smoothstep(.006,.048,seam))*(.74+.26*abs(axis.y));
	}
	ALBEDO = paint * (1.+brush*.76);
	ROUGHNESS = .86;
}
