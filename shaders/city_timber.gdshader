shader_type spatial;
render_mode cull_back;
// Timber of the city's buildings, in eight looks (wood_looks.py paints them). look_map says which building has which; brightness,
// greyness and texture position come from where it stands, as in city_surface.gdshader (thatch), so copies batch into one draw.

global uniform float wetness; // 1 = just after rain
global uniform float windows; // hearth light behind the panes, 0-1
uniform sampler2DArray albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D orm_tex : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float normal_strength : hint_range(0.0, 2.0) = 0.6;
uniform float eave_height = 2.55;
uniform float eave_shade : hint_range(0.0, 1.0) = 0.35; // dark under the eaves
uniform float age_max : hint_range(0.0, 1.0) = 1.0; // the greyest a copy can get: lower for better-kept houses
uniform float grime : hint_range(0.0, 1.0) = 0.85; // rain streaks, soot and rot on upright wood: lower for better-kept houses
uniform float ruin = 0.0; // 1 = the lost street's broken walls (MAT_town_ruin): always stone, cobbles or clay, whatever the map says
uniform float board_bands = 6.0; // the first N board bands (0.07 of the sheet each) trade places per house

// Wood looks, in the order wood_looks.py paints the layers. FOOT = linear colour the wall's foot turns to, and how high.
const vec4 FOOT[8] = vec4[](vec4(0.070, 0.045, 0.027, 0.45), vec4(0.105, 0.085, 0.055, 0.50), vec4(0.030, 0.022, 0.016, 0.35), vec4(0.070, 0.045, 0.027, 0.45),
	vec4(0.050, 0.032, 0.020, 0.45), vec4(0.048, 0.062, 0.018, 1.10), vec4(0.130, 0.080, 0.042, 0.70), vec4(0.075, 0.085, 0.035, 0.70));
const float TOP[8] = float[](0.0, 0.10, 0.0, 0.0, 0.75, 0.15, 0.15, 0.0); // smoke or water dark, growing up from 1.1 m to the eaves
const int ANY[8] = int[](0, 0, 0, 0, 1, 1, 1, 7); // timber that stands on no building's spot
// These three also in scripts/world/city_windows.gd, which hangs a lamp before each lit pane.
const float PANE_V = 0.989; // the dark window panes' place on the sheet
const float AT_HOME = 0.8;
const float SALT = 885.0;
varying flat float lit; // 0 = nobody home, else how bright
varying flat vec3 house;
varying flat float look;
varying flat vec4 foot;
varying flat float top_dark;
varying vec3 model_pos;
varying float up; // how far the surface faces the sky

#include "res://shaders/copy_hash.gdshaderinc"

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = smoothstep(0.0, 1.0, fract(p));
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

#include "res://shaders/wall_looks.gdshaderinc"

void vertex() {
	vec2 cell = round(NODE_POSITION_WORLD.xz * 2.0);
	house = vec3(hash(cell), hash(cell + 17.0) * age_max, hash(cell + 41.0));
	UV.x += floor(house.x * 16.0) / 16.0; // sixteenths keep the end-grain discs whole
	float v = 1.0 - UV.y; // glTF flips V
	if (v < board_bands * 0.07) {
		UV.y = 1.0 - mod(v + 0.07 * floor(fract(house.x * 16.0) * board_bands), board_bands * 0.07);
	}
	WALL_VERTEX
	if (ruin > 0.5) {
		wall_kind = WALLS[ivec4(1, 3, 4, 5)[int(house.x * 3.99)]];
	}
	told &= 15;
	int n_look = told > 0 ? told - 1 : ANY[int(house.z * 7.99)];
	look = float(n_look);
	foot = FOOT[n_look];
	top_dark = TOP[n_look];
	lit = step(hash(cell + SALT), AT_HOME) * (0.75 + 0.5 * house.z);
	model_pos = VERTEX;
	up = normalize(MODEL_NORMAL_MATRIX * NORMAL).y;
}

void fragment() {
	vec3 a = texture(albedo_tex, vec3(UV, look)).rgb;
	vec3 orm = texture(orm_tex, UV).rgb;
	float patches = noise(model_pos.xz * 1.7 + house.xy * 50.0);
	float layer = 1.0 - UV.y > board_bands * 0.07 || abs(up) > 0.5 && ruin < 0.5 ? -1.0 : wall_layer(model_pos, house);
	bool boards = layer < 0.0;
	if (!boards) {
		vec3 bump;
		a = wall_paint(layer, model_pos, house, wall_along, wall_up, bump);
		NORMAL = normalize(NORMAL + bump);
		orm = vec3(1.0, 0.95, 0.0);
	}
	a = mix(a, vec3(dot(a, vec3(0.3, 0.59, 0.11))) * vec3(1.02, 1.0, 0.95), house.y * 0.12);
	a *= 0.88 + 0.24 * house.z;
	a = mix(a, foot.rgb, (boards ? 0.75 : 0.35) * (1.0 - smoothstep(0.0, foot.w, model_pos.y + (patches - 0.5) * foot.w)));
	a *= 1.0 - top_dark * smoothstep(1.1, eave_height, model_pos.y + (patches - 0.5) * 0.8) * (1.0 - step(0.3, up));
	float under_eave = smoothstep(eave_height - 0.55, eave_height, model_pos.y) * (1.0 - step(0.3, up));
	a *= mix(1.0, 1.0 - eave_shade, under_eave * step(model_pos.y, eave_height + 0.05));
	a *= mix(1.0, 0.5, smoothstep(0.6, 0.8, -up)); // undersides
	float upright = grime * (1.0 - step(0.3, abs(up)));
	float across = model_pos.x + model_pos.z;
	float runs = smoothstep(0.42, 0.80, noise(vec2(across * 5.5 + house.x * 90.0, model_pos.y * 0.45))) * smoothstep(0.2, 1.8, model_pos.y);
	float rot = 1.0 - smoothstep(0.0, 0.5, model_pos.y - 0.5 * noise(vec2(across * 1.6 + house.y * 70.0, 3.0))); // rising damp, gone at 1 m: pieces for roofs are modelled above that
	a *= 1.0 - upright * (boards ? 1.0 : 0.55) * (0.14 + 0.38 * runs + 0.34 * rot); // stone and clay stain less than wood
	ALBEDO = a * (1.0 - 0.35 * wetness);
	AO = orm.r;
	ROUGHNESS = orm.g * (1.0 - max(0.45 * wetness * step(0.3, up), 0.30 * upright * rot));
	if (windows * lit > 0.0 && abs(1.0 - UV.y - PANE_V) < 0.002 && abs(up) < 0.3) {
		float glow = 0.55 + 0.6 * noise(vec2(model_pos.x + model_pos.z, model_pos.y) * 5.0); // things stand in front of the fire
		glow *= 1.0 + 0.10 * sin(TIME * 7.3 + house.x * 40.0) + 0.07 * sin(TIME * 11.9 + house.y * 60.0);
		EMISSION = vec3(1.0, 0.50, 0.17) * 1.5 * glow * lit * windows;
	}
	NORMAL_MAP = texture(normal_tex, UV).rgb;
	NORMAL_MAP_DEPTH = boards ? normal_strength : 0.0;
}
