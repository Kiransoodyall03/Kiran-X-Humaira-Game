shader_type spatial;
render_mode diffuse_lambert, specular_disabled, cull_disabled, shadows_disabled, fog_disabled, skip_vertex_transform;
// Birds circling outside the city. Custom data: circle radius (m), speed (m/s), place on the circle (0-1), wing beats a second
// (0 = gliding). The copy's origin is the middle of its circle, its scale the wingspan. Vertex x = along the wings, -z = ahead.

#include "res://shaders/land_haze.gdshaderinc"

global uniform float night;

varying vec3 at;

void vertex() {
	vec3 middle = MODEL_MATRIX[3].xyz;
	float size = length(MODEL_MATRIX[0].xyz);
	float bed = 0.3 + 0.5 * fract(INSTANCE_CUSTOM.z * 7.0); // off to roost, one by one
	size *= 1.0 - smoothstep(bed, bed + 0.08, night);
	float a = TAU * (INSTANCE_CUSTOM.z + TIME / 3600.0 * round(INSTANCE_CUSTOM.y / INSTANCE_CUSTOM.x * 3600.0 / TAU)); // whole circles an hour: the clock starts again then
	vec3 out_dir = vec3(cos(a), 0.0, sin(a));
	vec3 ahead = vec3(-sin(a), 0.0, cos(a));
	float beat = sin(TIME * INSTANCE_CUSTOM.w * TAU + INSTANCE_CUSTOM.z * 40.0) * 0.55 * step(0.01, INSTANCE_CUSTOM.w) + 0.16;
	float wing = abs(VERTEX.x);
	vec3 up = vec3(0.0, 1.0, 0.0) - out_dir * 0.35; // leaning into the turn
	up += normalize(CAMERA_POSITION_WORLD - middle) * 0.9 * (CAMERA_POSITION_WORLD.y < middle.y ? -1.0 : 1.0); // and showing her its underside: edge-on, a far bird is a row of dots
	up = normalize(up - ahead * dot(up, ahead));
	vec3 side = cross(ahead, up);
	at = middle + out_dir * INSTANCE_CUSTOM.x * (1.0 + 0.25 * sin(a * 2.0 + INSTANCE_CUSTOM.z * 9.0)) + vec3(0.0, sin(a * 3.0 + INSTANCE_CUSTOM.z * 20.0) * 3.0, 0.0);
	at += size * (side * VERTEX.x - ahead * VERTEX.z * 1.7 + up * (VERTEX.y + beat * wing * wing * 2.0));
	VERTEX = (VIEW_MATRIX * vec4(at, 1.0)).xyz;
	NORMAL = (VIEW_MATRIX * vec4(up, 0.0)).xyz;
}

void fragment() {
	vec3 view = at - CAMERA_POSITION_WORLD;
	vec3 haze = land_haze(length(view));
	ALBEDO = COLOR.rgb * (1.0 - haze);
	EMISSION = sky_behind(normalize(view)) * haze;
}
