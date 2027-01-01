shader_type spatial;
render_mode diffuse_lambert_wrap, specular_disabled, cull_disabled, shadows_disabled, skip_vertex_transform;
// Dead leaves and chaff carried by the wind round the camera: more of them the harder it blows. scripts/world/city_weather.gd.

#include "res://shaders/copy_hash.gdshaderinc"
#include "res://shaders/wind.gdshaderinc"
#include "res://shaders/weather.gdshaderinc"

const float BOX = 40.0; // metres, as in rain.gdshader; 10 high
uniform vec3 drifted; // metres they have been carried, within BOX

varying vec3 tint;

void vertex() {
	vec2 id = vec2(float(INSTANCE_ID), 77.0);
	vec3 own = vec3(hash(id), hash(id + 1000.0), hash(id + 5000.0));
	vec3 eye = CAMERA_POSITION_WORLD;
	vec3 box = vec3(BOX, 10.0, BOX);
	vec3 at = mod(own * box + drifted - eye, box) - box * 0.5 + eye;
	float clock = wind_run.z * (0.7 + own.x) + own.y * 40.0;
	at += vec3(sin(clock * 1.7), 0.5 * sin(clock * 2.3), cos(clock * 1.3)) * 0.35; // each on its own crooked way
	float turn = clock * (2.0 + 3.0 * own.z);
	vec3 a = vec3(cos(turn), sin(turn) * 0.7, sin(clock));
	vec3 b = normalize(cross(a, vec3(sin(clock * 0.9), 0.6, cos(turn * 0.6))));
	a = normalize(a);
	float far = distance(at, eye);
	float chance = clamp(gust_at(at.xz) * 0.5 - 0.12, 0.0, 1.0) - hash(id + 9000.0);
	bool shown = chance > 0.0 && at.y > roof_over(at.xz) && far > 0.8 && far < 19.0;
	float size = (0.035 + 0.045 * own.y) * smoothstep(0.0, 0.1, chance) * (1.0 - smoothstep(4.0, 4.8, abs(at.y - eye.y))) * (1.0 - smoothstep(16.0, 19.0, far)); // no popping
	vec2 corner = (UV - 0.5) * size;
	at += a * corner.x * 1.8 + b * corner.y * (1.0 - 1.2 * abs(UV.x - 0.5));
	VERTEX = shown ? (VIEW_MATRIX * vec4(at, 1.0)).xyz : vec3(0.0);
	NORMAL = (VIEW_MATRIX * vec4(cross(a, b), 0.0)).xyz;
	tint = mix(mix(vec3(0.33, 0.20, 0.08), vec3(0.46, 0.34, 0.12), own.x), vec3(0.20, 0.22, 0.08), step(0.75, own.z));
}

void fragment() {
	ALBEDO = tint;
	ROUGHNESS = 1.0;
}
