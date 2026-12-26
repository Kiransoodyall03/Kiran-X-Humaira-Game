// The haze over everything outside the city: each thing fades into the sky straight behind it, blue first. One place for the
// sky's colours: if the level's sky changes, change these two to match (linear values of its top and horizon colour).
const vec3 SKY_TOP = vec3(0.1229, 0.1739, 0.2633);
const vec3 SKY_HORIZON = vec3(0.3753, 0.3881, 0.4064);

vec3 sky_behind(vec3 view_ray) {
	return mix(SKY_TOP, SKY_HORIZON, pow(1.0 - max(view_ray.y, 0.0), 4.0));
}

vec3 land_haze(float metres) {
	return 1.0 - exp(-max(metres - 240.0, 0.0) * vec3(1.0 / 2700.0, 1.0 / 2050.0, 1.0 / 1550.0));
}
