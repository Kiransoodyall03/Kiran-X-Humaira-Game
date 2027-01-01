shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled, skip_vertex_transform;
// Hearth smoke over far villages: one upright strip a column, turned to the camera, leaning with the same wind as the plants.
// UV: x across, y up. The copy's scale is how wide and how tall it stands.

#include "res://shaders/land_haze.gdshaderinc"
#include "res://shaders/wind.gdshaderinc"

global uniform vec3 cloud_shade;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable; // its alpha
uniform vec3 smoke_color : source_color = vec3(0.45, 0.46, 0.49);
uniform float strength : hint_range(0.0, 1.0) = 0.6;
uniform float height = 90.0;

varying vec3 at;
varying float own;

void vertex() {
	vec3 foot = MODEL_MATRIX[3].xyz;
	own = fract(foot.x * 0.137 + foot.z * 0.071);
	float t = UV.y;
	float tall = height * length(MODEL_MATRIX[1].xyz);
	vec3 p = foot + vec3(0.0, tall * t, 0.0);
	float lean = mix(0.28, 0.62, fract(own * 7.0)) * wind.z * (0.6 + 0.4 * clamp(gust_at(foot.xz - wind.xy * t * tall) / max(wind.z, 0.01), 0.0, 1.5)); // a gust climbs the column
	p.xz += wind.xy * tall * lean * pow(t, mix(1.4, 2.4, fract(own * 13.0)) / (0.6 + 0.4 * wind.z)); // no two lean alike
	p.y -= tall * t * 0.45 * smoothstep(1.0, 3.0, wind.z); // a strong wind beats it down
	// every TIME step below fits a whole number of times in an hour, when the clock starts again
	p.xz += vec2(sin(t * 7.0 - TIME * TAU / 18.0 + own * 40.0), cos(t * 5.0 - TIME * TAU / 24.0 + own * 70.0)) * 3.4 * t * min(1.0, length(MODEL_MATRIX[1].xyz) * 1.5); // hearths in the city are small copies
	vec3 across = normalize(cross(vec3(0.0, 1.0, 0.0), CAMERA_POSITION_WORLD - foot));
	at = p + across * (UV.x - 0.5) * mix(2.6, 17.0, pow(t, 0.75)) * length(MODEL_MATRIX[0].xyz);
	VERTEX = (VIEW_MATRIX * vec4(at, 1.0)).xyz;
	NORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	vec3 view = at - CAMERA_POSITION_WORLD;
	float n = texture(noise_tex, vec2(UV.x * 0.16 + own, UV.y * 0.9 - TIME * 0.01)).a * 0.55 + texture(noise_tex, vec2(UV.x * 0.42 + own * 3.0, UV.y * 2.2 - TIME * 0.02)).a * 0.45;
	float edge = 1.0 - abs(UV.x * 2.0 - 1.0);
	float body = smoothstep(0.0, 0.75, edge - (0.62 - n) * mix(0.9, 2.2, UV.y));
	ALBEDO = mix(smoke_color * cloud_shade, sky_behind(normalize(view)), land_haze(length(view)) * 0.45);
	ALPHA = body * strength * smoothstep(0.0, 0.05, UV.y) * pow(1.0 - UV.y, 1.2) * clamp(0.25 + 1.5 * n, 0.0, 1.2);
}
