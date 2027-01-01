shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// Clouds on a band round the whole land, painted once and turning slowly. They are here and not in the sky, so the level's
// light and sky stay as they are: hide the Clouds node to do without. Texture: r = lit part, a = cover.

#include "res://shaders/land_haze.gdshaderinc"

global uniform vec3 cloud_light; // colours the two below, 1 = plain day
global uniform vec3 cloud_shade;
uniform sampler2D clouds_tex : filter_linear_mipmap, repeat_enable;
uniform vec3 lit : source_color = vec3(0.87, 0.87, 0.87);
uniform vec3 shaded : source_color = vec3(0.52, 0.57, 0.65);
uniform float cover : hint_range(0.0, 1.0) = 0.9;
global uniform float cloud_drift; // how far round they have blown, 0-1
global uniform float cloud_cover; // 0 clear, 1 as painted, 2 shut

varying vec3 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec4 c = textureLod(clouds_tex, vec2(UV.x + cloud_drift, UV.y), 0.0);
	float shut = clamp(cloud_cover - 1.0, 0.0, 1.0);
	c.r = mix(c.r, 0.7, shut * 0.75); // one grey ceiling, with no islands in it
	vec3 view = normalize(at - CAMERA_POSITION_WORLD);
	ALBEDO = mix(mix(shaded * cloud_shade, lit * cloud_light, c.r), sky_behind(normalize(vec3(view.x, 0.0, view.z))), clamp(0.75 - view.y * 3.0, 0.0, 0.75)); // low clouds are far off
	ALPHA = mix(c.a * min(cloud_cover, 1.0), 1.0, shut * 0.85) * cover * smoothstep(0.02, 0.09, view.y) * smoothstep(0.0, 0.3, UV.y); // thins out before the band's open top
}
