// The sky's colours and the haze everything fades into, blue first. The numbers are global shader values, set by the light of
// the level (scripts/world/city_light.gd); their defaults in project.godot match Godot's plain sky, for levels without one.
global uniform vec3 sky_top; // linear
global uniform vec3 sky_horizon;
global uniform vec3 sun_side; // points at the sun
global uniform vec3 sun_glow; // added round the sun
global uniform float near_haze; // per metre, the same as the level's own fog: that one covers the city, this one the land
global uniform float far_haze; // 1 = clear day

vec3 sky_behind(vec3 view_ray) {
	vec3 sky = mix(sky_top, sky_horizon, pow(1.0 - max(view_ray.y, 0.0), 4.0));
	float round_sun = max(dot(view_ray, sun_side), 0.0);
	return sky + sun_glow * (0.35 * pow(round_sun, 4.0) + 0.65 * pow(round_sun, 24.0));
}

vec3 land_haze(float metres) {
	return 1.0 - exp(-max(metres - 240.0, 0.0) * far_haze * vec3(1.0 / 2700.0, 1.0 / 2050.0, 1.0 / 1550.0) - metres * near_haze);
}
