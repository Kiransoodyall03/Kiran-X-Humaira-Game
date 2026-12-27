shader_type sky;
// The city's sky: the same colours the land fades into, with the sun in it. Set by scripts/world/city_light.gd.

#include "res://shaders/land_haze.gdshaderinc"

uniform float sun_disc : hint_range(0.0, 1.0) = 1.0;

void sky() {
	vec3 c = sky_behind(EYEDIR);
	c = mix(c, sky_horizon * 0.55, smoothstep(0.0, 0.25, -EYEDIR.y)); // the ground's half, seen only in reflections
	if (LIGHT0_ENABLED && !AT_CUBEMAP_PASS) {
		c += LIGHT0_COLOR * sun_disc * smoothstep(0.99945, 0.99975, dot(EYEDIR, LIGHT0_DIRECTION)) * 6.0;
	}
	COLOR = c;
}
