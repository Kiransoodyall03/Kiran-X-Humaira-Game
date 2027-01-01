// The wind, the same for everything that moves in it. Set every frame by scripts/world/wind.gd (autoload Wind).
global uniform vec4 wind; // xy = which way it blows (x, z), z = strength: 1 a breeze, 3 a storm, w = how much it comes and goes
global uniform vec3 wind_run; // xy = metres the gusts have travelled, z = a clock that runs faster in stronger wind

// Strength here and now: about 0 to 1 in a breeze. Whole waves in 1024 m, so wind_run can start again there.
float gust_at(vec2 spot) {
	vec2 p = (spot - wind_run.xy) * (6.2831853 / 1024.0);
	float a = sin(dot(p, vec2(17.0, 9.0)) + 1.4 * sin(dot(p, vec2(-7.0, 13.0))));
	float b = sin(dot(p, vec2(37.0, -23.0)) + 1.1 * sin(dot(p, vec2(11.0, 29.0))));
	return wind.z * mix(0.55, 0.55 + 0.36 * a + 0.16 * b, wind.w);
}
