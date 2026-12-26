shader_type spatial;
render_mode diffuse_lambert, specular_disabled, shadows_disabled, fog_disabled;
// Far trees and roofs outside the city (scenes/world/scenery/land_around.tscn). Vertex alpha 1 = leaves: rgb is only their
// shade and each copy takes its own green from where it stands; alpha 0 = rgb is the colour itself (thatch, wood).

#include "res://shaders/copy_hash.gdshaderinc"
#include "res://shaders/land_haze.gdshaderinc"

uniform sampler2D crowns_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform vec3 evergreen : source_color = vec3(0.24, 0.30, 0.17);
uniform vec3 leafy : source_color = vec3(0.38, 0.42, 0.22);
uniform vec3 turning : source_color = vec3(0.52, 0.45, 0.22);

varying vec3 at;
varying flat vec3 leaf;

void vertex() {
	vec2 foot = MODEL_MATRIX[3].xz;
	float kind = hash(floor(foot / 70.0)) * 0.5 + hash(floor(foot * 8.0)) * 0.5;
	leaf = mix(mix(evergreen, leafy, smoothstep(0.35, 0.7, kind)), turning, smoothstep(0.82, 0.96, kind) * 0.7);
	leaf *= 0.85 + 0.3 * hash(floor(foot * 8.0) + 7.0);
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec3 view = at - CAMERA_POSITION_WORLD;
	vec3 haze = land_haze(length(view));
	vec3 own = mix(COLOR.rgb, leaf * COLOR.r * (0.35 + 1.35 * texture(crowns_tex, UV).r), COLOR.a);
	ALBEDO = own * (1.0 - haze);
	EMISSION = sky_behind(normalize(view)) * haze;
	ROUGHNESS = 1.0;
}
