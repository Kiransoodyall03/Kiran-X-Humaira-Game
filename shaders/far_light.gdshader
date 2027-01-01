shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled, skip_vertex_transform;
// Fires and lit windows of the city beyond the level: one soft dot each, turned to the camera. scripts/world/city_windows.gd.

#include "res://shaders/copy_hash.gdshaderinc"
#include "res://shaders/land_haze.gdshaderinc"

global uniform float windows;
varying float bright;

void vertex() {
	vec3 at = MODEL_MATRIX[3].xyz;
	float far = distance(at, CAMERA_POSITION_WORLD);
	float own = hash(round(at.xz * 8.0));
	bright = windows * (0.8 + 0.4 * own) * (1.0 + 0.12 * sin(TIME * 6.7 + own * 50.0)) * (1.0 - land_haze(far).g) * smoothstep(20.0, 35.0, far);
	vec3 eye = (VIEW_MATRIX * vec4(at, 1.0)).xyz;
	eye.xy += (UV - 0.5) * max(length(MODEL_MATRIX[0].xyz), far * 0.007);
	VERTEX = bright > 0.004 ? eye : vec3(0.0);
}

void fragment() {
	float r = length(UV - 0.5) * 2.0;
	float shape = smoothstep(0.32, 0.12, r) + 0.30 * pow(max(1.0 - r, 0.0), 2.0);
	ALBEDO = vec3(1.0, 0.50, 0.17) * 1.3 * shape * bright;
}
