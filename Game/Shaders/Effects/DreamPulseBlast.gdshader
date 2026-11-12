shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_back, shadows_disabled;
uniform vec4 energy_color : source_color = vec4(0.08,1.0,0.3,1.0);
uniform float opacity : hint_range(0.0,1.0) = 0.48;
uniform float pulse_age = 0.0;
uniform float fade : hint_range(0.0,1.0) = 0.0;
float hash(vec2 p) { return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float noise(vec2 p) {
 vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f);
 return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);
}
void vertex() {
 float angle=UV.x*6.2831853;
 float ripple=sin(angle*5.0+UV.y*15.0-pulse_age*17.0)*0.045
             +sin(angle*9.0-UV.y*19.0+pulse_age*11.0)*0.025;
 VERTEX.xy *= 1.0+ripple*sin(UV.y*3.1415927);
}
void fragment() {
 // Circular coordinates avoid a discontinuity at the mesh UV seam.
 vec2 circle=vec2(cos(UV.x*6.2831853),sin(UV.x*6.2831853));
 float cloud=noise(circle*3.0+vec2(UV.y*8.0-pulse_age*7.0,UV.y*4.0));
 cloud=cloud*0.7+noise(circle*7.0-vec2(pulse_age*3.0,UV.y*14.0))*0.3;
 float stream=0.5+0.5*sin(UV.y*29.0-pulse_age*24.0+cloud*5.0);
 float ends=smoothstep(0.0,0.035,UV.y)*(1.0-smoothstep(0.78,1.0,UV.y));
 float facing=pow(abs(dot(normalize(NORMAL),normalize(VIEW))),1.25);
 float dissolve=smoothstep(fade*1.25-0.2,fade*1.25+0.12,cloud);
 ALBEDO=energy_color.rgb*(0.75+cloud*0.45+stream*0.2);
 ALPHA=opacity*ends*facing*(0.75+cloud*0.25)*(1.0-fade)*dissolve;
}
