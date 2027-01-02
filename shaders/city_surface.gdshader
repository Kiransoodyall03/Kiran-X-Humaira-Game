shader_type spatial;
render_mode cull_back;
// Thatch and reed walls of the city (docs/design/city/HOUSE_SMALL_SPEC.md section 7; the timber has city_timber.gdshader). Every copy of a building gets its own brightness,
// greyness, moss and texture position from where it stands, so copies batch into one draw and need no edits.

global uniform float wetness; // 1 = just after rain
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D orm_tex : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float normal_strength : hint_range(0.0, 2.0) = 0.6;
uniform float moss_amount : hint_range(0.0, 1.0) = 0.0;
uniform float wall_tint : hint_range(0.0, 1.0) = 1.0; // grass walls are darker than the roof
uniform vec3 wall_box = vec3(3.06, 2.56, 2.56); // thatch inside this half-width, height and half-depth is a grass wall
uniform float age_max : hint_range(0.0, 1.0) = 1.0; // the greyest and mossiest a copy can get: lower for better-kept houses
uniform float grime : hint_range(0.0, 1.0) = 0.85; // rain streaks on reed walls, rotting patches on roofs: lower for better-kept houses
uniform vec3 moss_dir = vec3(-0.707, 0.0, -0.707); // damp side: world north-west

// Reed walls: fresh straw, weathered grey, smoke-brown, greenish.
const vec3 REED[4] = vec3[](vec3(1.12, 0.96, 0.72), vec3(0.72, 0.68, 0.62), vec3(0.58, 0.45, 0.33), vec3(0.84, 0.82, 0.56));

varying flat vec3 house;
varying flat vec3 reed;
varying vec3 model_pos;
varying vec2 facing; // x = world up, y = faces the damp side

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
	reed = REED[int(hash(cell + 73.0) * 3.99)];
	WALL_VERTEX
	model_pos = VERTEX;
	vec3 n = normalize(MODEL_NORMAL_MATRIX * NORMAL);
	facing = vec2(n.y, smoothstep(0.0, 0.4, dot(n, moss_dir)) * step(0.3, n.y));
}

void fragment() {
	vec3 a = texture(albedo_tex, UV).rgb;
	vec3 orm = texture(orm_tex, UV).rgb;
	float patches = noise(model_pos.xz * 1.7 + house.xy * 50.0);
	a = mix(a, vec3(dot(a, vec3(0.3, 0.59, 0.11))) * vec3(1.02, 1.0, 0.95), house.y * 0.6);
	a *= 0.88 + 0.24 * house.z;
	a = mix(a, vec3(0.112, 0.153, 0.034), smoothstep(0.55, 0.8, patches) * facing.y * house.y * moss_amount);
	vec3 outside = step(wall_box, abs(model_pos));
	a *= mix(wall_tint, 1.0, max(outside.x, max(outside.y, outside.z)));
	a *= mix(0.6, 1.0, smoothstep(0.0, 0.45, model_pos.y + patches * 0.12)); // damp, muddy foot
	a *= mix(vec3(1.0), reed, step(abs(facing.x), 0.3) * step(model_pos.y, 2.45));
	a *= mix(1.0, 0.5, smoothstep(0.6, 0.8, -facing.x)); // undersides
	float wall = (1.0 - step(0.3, abs(facing.x))) * step(model_pos.y, 2.6);
	float across = model_pos.x + model_pos.z;
	float runs = smoothstep(0.40, 0.78, noise(vec2(across * 4.5 + house.x * 90.0, model_pos.y * 0.5)));
	float rot = 1.0 - smoothstep(0.0, 0.5, model_pos.y - 0.5 * noise(vec2(across * 1.6 + house.y * 70.0, 3.0)));
	float old = smoothstep(0.35, 0.75, noise(model_pos.xz * vec2(0.9, 1.3) + house.zy * 60.0)); // straw gone soft and dark
	a *= 1.0 - grime * mix(step(0.3, facing.x) * (0.08 + 0.34 * old), 0.16 + 0.34 * runs + 0.34 * rot, wall);
	float depth = normal_strength;
	float layer = wall > 0.0 && abs(1.0 - UV.y - 0.635) < 0.176 ? wall_layer(model_pos, house) : -1.0; // the sheet's band for grass panels
	if (layer >= 0.0) {
		vec3 bump;
		a = wall_paint(layer, model_pos, house, wall_along, wall_up, bump) * (1.0 - grime * 0.55 * (0.14 + 0.38 * runs + 0.34 * rot));
		a *= mix(1.0, 0.65, smoothstep(2.0, 2.55, model_pos.y)); // dark under the eaves
		NORMAL = normalize(NORMAL + bump);
		orm = vec3(1.0, 0.95, 0.0);
		depth = 0.0;
	}
	ALBEDO = a * (1.0 - 0.35 * wetness);
	AO = orm.r;
	ROUGHNESS = orm.g * (1.0 - 0.45 * wetness * step(0.3, facing.x));
	NORMAL_MAP = texture(normal_tex, UV).rgb;
	NORMAL_MAP_DEPTH = depth;
}
