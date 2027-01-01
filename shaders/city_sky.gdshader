shader_type sky;
// The city's sky: the same colours the land fades into, with the sun or the moon in it, and stars. Set by scripts/world/city_light.gd.

#include "res://shaders/land_haze.gdshaderinc"
#include "res://shaders/copy_hash.gdshaderinc"

const float MOON = 0.020; // radians from middle to rim: four times life size
const vec3 POLE = vec3(0.0, 0.574, -0.819); // the north star, over 35 degrees north
const vec3 GALAXY = vec3(0.60, -0.42, 0.68); // square to the Milky Way

global uniform vec3 wind_run; // its clock makes the stars twinkle: TIME would redraw the sky's reflections every frame
global uniform float night;
uniform float sun_disc : hint_range(0.0, 1.0) = 1.0;
uniform float moon : hint_range(0.0, 1.0) = 0.0;

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = smoothstep(0.0, 1.0, fract(p));
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

// One star at most in each square of a grid on a cube round her.
vec3 star_layer(vec3 ray, float grid, float share, float size, float bright) {
	vec3 a = abs(ray);
	int axis = a.x > a.y && a.x > a.z ? 0 : (a.y > a.z ? 1 : 2);
	float along = ray[axis];
	vec2 at = vec2(ray[(axis + 1) % 3], ray[(axis + 2) % 3]) / abs(along) * grid;
	vec2 cell = floor(at);
	vec2 key = cell + vec2(float(axis) * 700.0 + (along > 0.0 ? 350.0 : 0.0), grid);
	if (hash(key) > share) {
		return vec3(0.0);
	}
	vec2 spot = (cell + 0.25 + 0.5 * vec2(hash(key + 11.0), hash(key + 23.0))) / grid;
	vec3 star;
	star[axis] = sign(along);
	star[(axis + 1) % 3] = spot.x;
	star[(axis + 2) % 3] = spot.y;
	float own = hash(key + 37.0);
	float glow = smoothstep(size, size * 0.25, distance(normalize(star), ray));
	float twinkle = 1.0 - 0.35 * (0.5 + 0.5 * sin(wind_run.z * (2.0 + floor(own * 30.0) * 0.1) + own * 60.0));
	vec3 tint = mix(vec3(1.0, 0.80, 0.62), vec3(0.72, 0.84, 1.0), smoothstep(0.1, 0.7, hash(key + 53.0)));
	return tint * glow * twinkle * bright * (0.35 + 0.65 * own * own * own);
}

vec3 stars(vec3 ray) {
	vec3 pole_side = normalize(cross(POLE, vec3(1.0, 0.0, 0.0)));
	vec3 d = vec3(ray.x, dot(ray, POLE), dot(ray, pole_side));
	vec3 galaxy = normalize(GALAXY);
	float off = dot(ray, galaxy);
	vec3 round_x = normalize(cross(galaxy, vec3(0.0, 1.0, 0.0)));
	float turn = atan(dot(ray, cross(galaxy, round_x)), dot(ray, round_x));
	vec2 p = vec2(turn * 3.0, off * 6.0) + 40.0;
	float cloud = noise(p) * 0.5 + noise(p * 2.3 + 9.0) * 0.3 + noise(p * 5.1 + 21.0) * 0.2;
	float band = exp(-off * off * 22.0);
	float dust = smoothstep(0.10, 0.0, abs(off + (noise(p * 0.8 + 70.0) - 0.5) * 0.18)) * smoothstep(0.35, 0.6, cloud); // the dark lane
	vec3 c = vec3(0.085, 0.095, 0.125) * band * smoothstep(0.25, 0.75, cloud) * (1.0 - 0.75 * dust);
	c += star_layer(d, 17.0, 0.22, 0.0034, 1.6);
	c += star_layer(d, 43.0, 0.16 + 0.25 * band, 0.0021, 0.40);
	c += star_layer(d, 90.0, 0.08 + 0.6 * band, 0.0017, 0.17);
	return c * smoothstep(0.02, 0.35, ray.y);
}

vec4 moon_disc(vec3 ray, vec3 to_moon) { // a = how much of the sky it covers
	vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), to_moon));
	vec2 p = vec2(dot(ray, side), dot(ray, cross(to_moon, side))) / MOON;
	float r = length(p);
	if (r > 1.1 || dot(ray, to_moon) < 0.0) {
		return vec4(0.0);
	}
	vec3 face = vec3(p, sqrt(max(1.0 - r * r, 0.0)));
	float seas = smoothstep(0.42, 0.66, noise(p * 1.9 + 31.0) * 0.65 + noise(p * 4.5 + 7.0) * 0.35);
	float lit = smoothstep(-0.05, 0.25, dot(face, normalize(vec3(-0.55, 0.15, 0.62)))); // three days before full
	vec3 c = vec3(1.0, 0.97, 0.88) * mix(1.0, 0.48, seas) * 1.05;
	return vec4(c, smoothstep(1.0, 0.94, r) * mix(0.12, 1.0, lit)); // the dark edge fades into the sky
}

void sky() {
	vec3 c = sky_behind(EYEDIR);
	c = mix(c, sky_horizon * 0.55, smoothstep(0.0, 0.25, -EYEDIR.y)); // the ground's half, seen only in reflections
	if (!AT_CUBEMAP_PASS) {
		if (night > 0.0 && EYEDIR.y > 0.0) {
			c += stars(EYEDIR) * night * (1.0 - 0.9 * moon * smoothstep(0.80, 1.0, dot(EYEDIR, sun_side))); // moonlight drowns those near it
		}
		if (LIGHT0_ENABLED) {
			c += LIGHT0_COLOR * sun_disc * smoothstep(0.99945, 0.99975, dot(EYEDIR, LIGHT0_DIRECTION)) * 6.0;
			vec4 m = moon_disc(EYEDIR, LIGHT0_DIRECTION) * vec4(vec3(1.0), moon);
			c = mix(c, m.rgb, m.a);
		}
	}
	COLOR = c;
}
