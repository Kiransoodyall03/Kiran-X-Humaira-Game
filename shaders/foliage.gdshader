shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
// Every plant (docs/design/scenery/SCENERY_PLAN.md): leaf cards, grass blades and bark share this wind, so a tree's leaves
// and branches move together. Vertex colour: r = how far it sways, g = shade inside the plant, b = its own random number,
// a = how dry it is (0 green, 1 straw). Each copy also gets its own colour from where it stands, so copies batch.

#include "res://shaders/copy_hash.gdshaderinc"
#include "res://shaders/wind.gdshaderinc"

global uniform float wetness;
uniform sampler2D albedo_tex : source_color, hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 green : source_color = vec3(1.0); // multiplies the texture; blades have no texture, so it is their colour
uniform vec3 dry : source_color = vec3(1.0);
uniform float cutout : hint_range(0.0, 1.0) = 0.4; // 0 = solid (blades, bark)
uniform float normal_strength : hint_range(0.0, 2.0) = 0.5;
uniform float glow_through : hint_range(0.0, 1.0) = 0.35; // light coming through leaves
uniform float roughness : hint_range(0.0, 1.0) = 0.75;
uniform float variety : hint_range(0.0, 1.0) = 0.25; // brightness and warmth difference between copies
uniform float sway = 0.12; // metres at r = 1 in a good gust of a breeze
uniform float flutter = 0.02; // small fast movement of single leaves, metres

varying flat vec2 copy;
varying float silver; // leaves turn their pale side in a gust

void vertex() {
	vec3 root = MODEL_MATRIX[3].xyz; // per copy, in a MultiMesh too
	vec2 cell = round(root.xz * 4.0);
	copy = vec2(hash(cell), hash(cell + 29.0));
	vec3 world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float gust = gust_at(world.xz);
	float bend = gust * (0.7 + 0.3 * sin(wind_run.z * 1.9 + copy.x * 6.28 + dot(world.xz, vec2(0.48, 0.36))));
	bend *= 1.25 / (1.0 + 0.25 * bend); // the further over, the harder to bend
	vec3 move = vec3(wind.x, -0.15 * bend, wind.y) * sway * bend * COLOR.r;
	silver = clamp(gust - 0.6, 0.0, 1.2) * min(COLOR.r * 1.5, 1.0) * COLOR.g;
	float leaf = wind_run.z * (4.0 + COLOR.b * 3.0) + COLOR.b * 40.0;
	move += vec3(sin(leaf), cos(leaf * 1.3), sin(leaf * 0.7)) * flutter * gust * min(COLOR.r * 2.0, 1.0);
	VERTEX += inverse(mat3(MODEL_MATRIX)) * move;
}

void fragment() {
	// Leaves between the camera and her thin out in fine dots instead of filling the screen.
	if (!IN_SHADOW_PASS && smoothstep(1.4, 2.6, length(VERTEX)) < fract(52.9829189 * fract(dot(floor(FRAGCOORD.xy), vec2(0.06711056, 0.00583715))))) {
		discard;
	}
	vec4 t = texture(albedo_tex, UV);
	vec3 a = t.rgb * mix(green, dry, COLOR.a);
	a *= 1.0 + (copy.x - 0.5) * variety + (COLOR.b - 0.5) * 0.18;
	a *= mix(vec3(1.0), vec3(1.10, 1.0, 0.78), copy.y * variety); // some copies a little further into autumn
	ALBEDO = a * COLOR.g * (1.0 + 0.22 * silver) * (1.0 - 0.25 * wetness);
	if (cutout > 0.0) { // keep leaves as full far away as they are close up
		ALPHA = t.a * (1.0 + textureQueryLod(albedo_tex, UV).x * 0.25);
		ALPHA_SCISSOR_THRESHOLD = cutout;
	}
	// Leaf normals point out of the crown on both sides, or the back of every card would be lit from the wrong side.
	NORMAL = normalize(FRONT_FACING ? NORMAL : -NORMAL);
	NORMAL_MAP = texture(normal_tex, UV).rgb;
	NORMAL_MAP_DEPTH = normal_strength;
	ROUGHNESS = roughness * (1.0 - 0.45 * wetness);
	SPECULAR = 0.25;
	AO = COLOR.g;
	BACKLIGHT = a * glow_through;
}
