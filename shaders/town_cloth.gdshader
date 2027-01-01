shader_type spatial;
render_mode cull_disabled;
// Things in the town that hang: cloth, mats, ropes, drying goods. Colour comes from the model's vertices; their alpha is how far
// each point swings (0 = tied fast). Same wind as the plants (foliage.gdshader). Fades out right in front of the camera.

#include "res://shaders/copy_hash.gdshaderinc"
#include "res://shaders/wind.gdshaderinc"

global uniform float wetness;
uniform float hang = 0.75; // metres a cloth hangs down where alpha is 1: it swings up on that arc
uniform float swing = 0.5; // radians in a good gust of a breeze
uniform float glow_through : hint_range(0.0, 1.0) = 0.45; // sun through the weave

varying vec3 rest;

void vertex() {
	rest = VERTEX;
	vec3 world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float own = hash(round(MODEL_MATRIX[3].xz * 4.0));
	float along = dot(world.xz, vec2(0.8, 0.6));
	float face = abs(dot(normalize(MODEL_MATRIX[2].xz), wind.xy)); // side on, it slips past
	float gust = gust_at(world.xz) * (0.45 + 0.55 * face);
	float bend = gust * (0.55 + 0.45 * sin(wind_run.z * 1.7 + own * 6.28 + along * 1.1));
	float angle = 1.25 * (1.0 - exp(-swing * bend / 1.25)); // never quite level
	float ripple = (0.03 + 0.05 * gust) * sin(wind_run.z * 5.3 - VERTEX.y * 6.0 + along * 3.0);
	vec3 move = vec3(wind.x, 0.0, wind.y) * (hang * sin(angle) + ripple) + vec3(0.0, hang * (1.0 - cos(angle)), 0.0);
	vec3 local = inverse(mat3(MODEL_MATRIX)) * (move * COLOR.a);
	float out_way = sign(VERTEX.z);
	local.z += out_way * max(-local.z * out_way, 0.0) * smoothstep(0.2, 0.4, abs(VERTEX.z)); // hung on a wall or gate: never into it
	VERTEX += local;
}

void fragment() {
	// Clay, moss, stone and wood use this material too, to be drawn at any distance: they never swing, so they get no weave.
	float weave = 0.94 + 0.06 * sin(rest.y * 90.0) * sin((rest.x + rest.z) * 90.0) * smoothstep(0.0, 0.05, COLOR.a) * (1.0 - smoothstep(2.0, 8.0, -VERTEX.z));
	ALBEDO = COLOR.rgb * weave * (1.0 - 0.4 * wetness);
	ROUGHNESS = 0.9 - 0.25 * wetness;
	SPECULAR = 0.2;
	BACKLIGHT = COLOR.rgb * glow_through;
	NORMAL = FRONT_FACING ? NORMAL : -NORMAL;
	ALPHA_HASH_SCALE = 1.0;
	ALPHA = smoothstep(0.35, 1.1, -VERTEX.z);
}
