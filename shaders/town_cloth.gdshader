shader_type spatial;
render_mode cull_disabled;
// Things in the town that hang: cloth, mats, ropes, drying goods. Colour comes from the model's vertices; their alpha is how far
// each point swings (0 = tied fast). Same wind as the plants (foliage.gdshader). Fades out right in front of the camera.

#include "res://shaders/copy_hash.gdshaderinc"

global uniform float wetness;
uniform float sway = 0.22; // metres at alpha 1
uniform vec2 wind_dir = vec2(0.8, 0.6);
uniform float glow_through : hint_range(0.0, 1.0) = 0.45; // sun through the weave

varying vec3 rest;

void vertex() {
	rest = VERTEX;
	vec3 world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float own = hash(round(MODEL_MATRIX[3].xz * 4.0));
	float along = dot(world.xz, wind_dir);
	float gust = 0.55 + 0.45 * sin(along * 0.18 - TIME * 0.9) * sin(along * 0.07 + world.z * 0.05 - TIME * 0.37);
	float bend = gust * (0.6 + 0.4 * sin(TIME * 1.7 + own * 6.28 + along * 1.1)) + 0.12 * sin(TIME * 4.1 + VERTEX.y * 5.0 + along * 3.0);
	VERTEX += inverse(mat3(MODEL_MATRIX)) * (vec3(wind_dir.x, 0.0, wind_dir.y) * sway * bend * COLOR.a);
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
