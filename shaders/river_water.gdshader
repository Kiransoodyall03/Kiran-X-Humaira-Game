shader_type spatial;
render_mode unshaded, depth_draw_never;
// The Common ring's shallow river: brown water that shows its bed at the edges, mirrors the sky at a low angle, and drifts
// towards the outer gate (the mesh's +Z). Foam gathers where it is thinnest.

#include "res://shaders/land_haze.gdshaderinc"
#include "res://shaders/wind.gdshaderinc"
#include "res://shaders/weather.gdshaderinc"
#include "res://shaders/rain_ripples.gdshaderinc"

uniform sampler2D depth_tex : hint_depth_texture, filter_nearest;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable; // its alpha
uniform float speed = 0.35; // metres a second
uniform vec3 deep_color : source_color = vec3(0.17, 0.15, 0.10);
uniform vec3 foam_color : source_color = vec3(0.80, 0.78, 0.70);

varying vec2 across_along;
varying vec3 at;

float ripple(vec2 p) { // stretched along the stream; the two layers slip past each other
	float t = TIME * speed;
	return texture(noise_tex, vec2(p.x * 0.21, (p.y - t) * 0.07)).a * 0.6 + texture(noise_tex, vec2(p.x * 0.55 + 0.37, (p.y - t * 1.6) * 0.19)).a * 0.4;
}

void vertex() {
	across_along = VERTEX.xz;
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(depth_tex, SCREEN_UV).r, 1.0);
	vec3 view = normalize(at - CAMERA_POSITION_WORLD);
	float deep = max(VERTEX.z - behind.z / behind.w, 0.0) * abs(view.y); // straight down, not along the look
	vec2 p = across_along;
	float n = ripple(p);
	vec2 slope = vec2(ripple(p + vec2(0.06, 0.0)) - n, ripple(p + vec2(0.0, 0.12)) - n) * (0.55 + 0.3 * gust_at(at.xz));
	if (rain > 0.0 && roof_over(at.xz) < at.y + 0.9) { // not under bridges and roofs; a well's rim is lower than that
		slope += rain_rings(at.xz, rain, TIME) * 0.35 * (1.0 - smoothstep(6.0, 22.0, -VERTEX.z));
	}
	vec3 face = normalize(vec3(-slope.x, 1.0, -slope.y));
	vec3 sky = sky_behind(normalize(reflect(view, normalize(mat3(MODEL_MATRIX) * face)) + vec3(0.0, 0.02, 0.0)));
	float mirror = 0.06 + 0.80 * pow(1.0 - max(dot(-view, face), 0.0), 3.0);
	float foam = smoothstep(0.56, 0.66, n + 0.22 * (1.0 - smoothstep(0.0, 0.07, deep))) * (1.0 - smoothstep(0.03, 0.16, deep));
	float bright = dot(sky_horizon, vec3(0.33));
	vec3 water = mix(deep_color * bright * (0.95 + 0.2 * n), sky, mirror);
	ALBEDO = mix(water, foam_color * bright, foam * 0.55);
	ALPHA = smoothstep(0.0, 0.03, deep) * mix(mix(0.45, 0.88, smoothstep(0.02, 0.2, deep)), 1.0, mirror);
}
