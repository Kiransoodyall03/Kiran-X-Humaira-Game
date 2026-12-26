shader_type spatial;
render_mode diffuse_lambert, specular_disabled, fog_disabled;
// The land round the city, looks only (docs/design/scenery/LAND_AROUND.md): fields from a map seen from above, woods from a
// tile of tree crowns. Laid on by world position. Vertex colour: r = woods (0 open ground), g = shade (valleys dark),
// b = kind of wood, a = 1 on the far ranges, which are too far off for single crowns.

#include "res://shaders/land_haze.gdshaderinc"

uniform sampler2D map_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec4 map_rect = vec4(-1400.0, -1400.0, 2800.0, 2800.0); // x, z of its corner, then its size
uniform sampler2D crowns_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable; // brightness; alpha = each crown's own number
uniform sampler2D crowns_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float crowns_size = 120.0; // metres one tile covers
uniform vec3 evergreen : source_color = vec3(0.16, 0.22, 0.12);
uniform vec3 leafy : source_color = vec3(0.33, 0.37, 0.16);
uniform vec3 turning : source_color = vec3(0.47, 0.39, 0.16);
uniform float relief : hint_range(0.0, 2.0) = 1.0;

varying vec3 at;
varying vec3 up_dir;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	up_dir = MODEL_NORMAL_MATRIX * NORMAL;
}

void fragment() {
	vec2 uv = at.xz / crowns_size;
	vec4 crown = texture(crowns_tex, uv);
	float broad = texture(crowns_tex, uv.yx * 0.21 + 0.37).a; // groups of like trees, so the tile doesn't repeat
	float kind = clamp(COLOR.b + (broad - 0.5) * 0.9 + (crown.a - 0.5) * 0.5, 0.0, 1.0);
	vec3 wood = mix(evergreen, leafy, smoothstep(0.42, 0.72, kind));
	wood = mix(wood, turning, smoothstep(0.80, 0.98, kind) * 0.7);
	wood *= mix(crown.r * 1.9, 1.0, COLOR.a);
	vec3 ground = texture(map_tex, (at.xz - map_rect.xy) / map_rect.zw).rgb;
	float tussock = texture(crowns_tex, at.xz * 0.13).r; // the crowns again, small: rough grass close by
	ground *= mix(1.0, 0.55 + 1.0 * tussock, 0.8 * (1.0 - smoothstep(120.0, 420.0, length(at - CAMERA_POSITION_WORLD))));
	float woods = smoothstep(0.15, 0.75, COLOR.r + (crown.r - 0.5) * 0.5 * step(0.01, COLOR.r));
	vec3 view = at - CAMERA_POSITION_WORLD;
	vec3 haze = land_haze(length(view));
	ALBEDO = mix(ground, wood, woods) * COLOR.g * (1.0 - haze);
	EMISSION = sky_behind(normalize(view)) * haze;
	vec3 n = texture(crowns_normal, uv).rgb * 2.0 - 1.0;
	vec3 world = normalize(up_dir) + vec3(n.x, 0.0, -n.y) * relief * woods * (1.0 - COLOR.a);
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(world), 0.0)).xyz);
	ROUGHNESS = 1.0;
	AO = COLOR.g;
}
