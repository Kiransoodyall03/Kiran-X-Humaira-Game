shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, skip_vertex_transform;
// Falling rain round the camera, one quad a drop, placed by its number (scripts/world/city_weather.gd). `kind`: 0 = streaks,
// 1 = splashes where they land, 2 = drips from eaves (the copy stands at the eave, custom x = the height it falls to).

#include "res://shaders/copy_hash.gdshaderinc"
#include "res://shaders/land_haze.gdshaderinc"
#include "res://shaders/weather.gdshaderinc"

const float BOX = 40.0; // metres; the near rain's box is half of it, so `fallen` can start again here

global uniform float wetness;
uniform int kind = 0;
uniform vec3 fallen; // metres the rain has moved, within BOX
uniform vec3 fall = vec3(0.0, -9.0, 0.0); // metres a second

varying float strength;

void vertex() {
	vec2 id = vec2(float(INSTANCE_ID), float(kind) * 31.0);
	vec3 own = vec3(hash(id), hash(id + 1000.0), hash(id + 5000.0));
	vec3 eye = CAMERA_POSITION_WORLD;
	vec3 at = vec3(0.0);
	vec3 long_way = vec3(0.0, 1.0, 0.0);
	float wide = 0.0;
	bool shown = false;
	strength = 0.0;
	if (kind == 0) {
		float box = INSTANCE_ID % 4 == 0 ? BOX * 0.5 : BOX;
		at = mod(own * box + fallen - eye, box) - box * 0.5 + eye;
		float far = distance(at, eye);
		long_way = -normalize(fall) * (0.30 + 0.25 * own.x);
		wide = max(0.007, far * 0.0017);
		strength = mix(0.16, 0.30, smoothstep(2.0, 9.0, far)) * smoothstep(0.6, 2.0, far) * (1.0 - smoothstep(0.35, 0.5, far / box));
		shown = hash(id + 9000.0) < rain && at.y > roof_over(at.xz);
	} else if (kind == 1) {
		float turn = TIME * 4.0 + own.x;
		vec2 key = id + floor(turn) * 17.0;
		at.xz = mod(vec2(hash(key), hash(key + 300.0)) * 16.0 - eye.xz, 16.0) - 8.0 + eye.xz;
		at.y = roof_over(at.xz);
		vec4 beside = textureGather(roof_map, (at.xz - roof_rect.xy) * roof_rect.zw);
		float step_here = max(max(beside.x, beside.y), max(beside.z, beside.w)) - min(min(beside.x, beside.y), min(beside.z, beside.w));
		float age = fract(turn);
		long_way *= 0.02 + 0.05 * sin(age * PI);
		wide = 0.04 + 0.08 * age;
		strength = 0.42 * (1.0 - age) * (1.0 - smoothstep(5.0, 8.0, distance(at, eye)));
		shown = own.y < rain && at.y > -50.0 && step_here < 0.6; // not across the edge of a roof
	} else {
		at = MODEL_MATRIX[3].xyz;
		float far = distance(at, eye);
		float period = mix(0.7, 2.2, own.y);
		float t = fract(TIME / period + own.x) * period;
		at.y -= 4.9 * t * t;
		long_way *= 0.04 + 0.25 * t;
		wide = max(0.008, far * 0.0016);
		strength = 0.6 * (1.0 - smoothstep(18.0, 28.0, far));
		shown = own.z < wetness * 0.9 && at.y > INSTANCE_CUSTOM.x; // goes on after the rain
	}
	shown = shown && strength > 0.01;
	vec3 side = normalize(cross(long_way, at - eye));
	at += long_way * UV.y + side * (UV.x - 0.5) * wide;
	VERTEX = shown ? (VIEW_MATRIX * vec4(at, 1.0)).xyz : vec3(0.0);
}

void fragment() {
	float shape = 1.0;
	if (kind == 0) {
		shape = sin(UV.x * PI) * smoothstep(0.0, 0.25, UV.y) * smoothstep(1.0, 0.4, UV.y);
	} else if (kind == 1) { // spray: thick at the foot, thin and wide above
		float x = abs(UV.x - 0.5) * 2.0;
		shape = smoothstep(0.35 + 0.65 * UV.y, 0.0, x) * smoothstep(1.0, 0.0, UV.y);
	}
	ALBEDO = sky_horizon * 1.35;
	ALPHA = strength * shape;
}
