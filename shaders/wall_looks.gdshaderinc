// What a building's walls are made of besides boards and grass: fieldstone, cobbles in clay, clay plaster, woven reed (wall_looks.py
// paints them). look_map says which building has which; the same for its boards (city_timber) and its grass panels (city_surface).
// Include after hash() and noise(). vertex() starts with WALL_VERTEX, fragment() asks wall_layer() and, if it is >= 0, wall_paint().
uniform sampler2DArray wall_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray wall_normal_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D look_map : filter_nearest, repeat_disable, hint_default_black; // R8, two pixels a metre: 0 = no building, else look + 1 + 16 x walls
uniform vec2 look_origin = vec2(-90.0, 70.0); // world x, z of its first pixel

// As MATS in layout_common.gd: (layer below, layer above, where the upper one starts in metres); -1 = boards or grass as modelled.
const vec3 WALLS[8] = vec3[](vec3(-1.0, -1.0, 0.0), vec3(0.0, 0.0, 0.0), vec3(0.0, -1.0, 1.45), vec3(0.0, 2.0, 0.85), vec3(2.0, 2.0, 0.0), vec3(1.0, 1.0, 0.0), vec3(1.0, 3.0, 1.05), vec3(3.0, 3.0, 0.0));
const float WALL_SIZE = 2.4; // metres to a sheet
varying flat vec3 wall_kind;
varying vec3 wall_along; // the wall's own level direction and up, in view space
varying vec3 wall_up;

// What the map tells about the building that stands there.
int wall_told(vec3 stands) {
	ivec2 spot = clamp(ivec2(round((stands.xz - look_origin) * 2.0)), ivec2(0), textureSize(look_map, 0) - 1);
	return int(round(texelFetch(look_map, spot, 0).r * 255.0));
}

// For vertex(): only it may set varyings. Afterwards `told & 15` is the building's wood look + 1, or 0 where none stands.
#define WALL_VERTEX \
	int told = wall_told(NODE_POSITION_WORLD); \
	wall_kind = WALLS[(told >> 4) & 7]; \
	wall_along = (MODELVIEW_MATRIX * vec4(abs(NORMAL.x) > abs(NORMAL.z) ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0), 0.0)).xyz; \
	wall_up = (MODELVIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz;

float wall_layer(vec3 pos, vec3 own) {
	float edge = wall_kind.z + 0.16 * (noise(vec2((pos.x + pos.z) * 4.0, own.x * 30.0)) - 0.5);
	return pos.y < edge ? wall_kind.x : wall_kind.y;
}

// The colour; `bump` is what to add to the normal in view space.
vec3 wall_paint(float layer, vec3 pos, vec3 own, vec3 along, vec3 upward, out vec3 bump) {
	vec3 at = vec3((pos.x + pos.z) / WALL_SIZE + own.x, -pos.y / WALL_SIZE - own.z, layer);
	vec3 n = texture(wall_normal_tex, at).rgb * 2.0 - 1.0;
	bump = normalize(along) * n.x + normalize(upward) * n.y;
	vec3 warm = layer > 1.5 ? vec3(1.10, 0.98, 0.84) : vec3(1.08, 1.0, 0.92);
	return texture(wall_tex, at).rgb * mix(warm, vec3(0.92, 0.97, 1.0), own.z);
}
