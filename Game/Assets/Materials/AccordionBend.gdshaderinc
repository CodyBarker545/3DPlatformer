// Opens and closes the squeezebox. Its pleats all fan out from one point below it, so the fan is squeezed
// around that point while the two boxes only turn. Shared by the paint and the ink line, so they never part.
uniform float open = 1.0; // 1 is as modelled, small is shut, a little over 1 is pulled wide.
const vec2 APEX = vec2(0.1408, -1.1099); // Printed by build_accordion.py.
const float LEFT = -0.221; // Angles where the bellows meet the boxes.
const float RIGHT = 0.357;

float fan_angle(vec3 at) {
	return atan(at.x - APEX.x, at.y - APEX.y);
}

vec2 turned(vec2 v, float by) {
	return vec2(v.x * cos(by) + v.y * sin(by), v.y * cos(by) - v.x * sin(by));
}

float bend(inout vec3 at, inout vec3 normal) {
	float angle = fan_angle(at);
	float middle = (LEFT + RIGHT) * 0.5;
	float by = (clamp(angle, LEFT, RIGHT) - middle) * (open - 1.0);
	at.xy = APEX + turned(at.xy - APEX, by);
	normal.xy = turned(normal.xy, by);
	return angle;
}
