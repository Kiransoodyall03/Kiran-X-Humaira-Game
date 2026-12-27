shader_type spatial;
render_mode cull_back;
// City buildings (docs/design/city/HOUSE_SMALL_SPEC.md section 7). Every copy of a building gets its own brightness,
// greyness, moss and texture position from where it stands, so copies batch into one draw and need no edits.

global uniform float wetness; // 1 = just after rain
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D orm_tex : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float normal_strength : hint_range(0.0, 2.0) = 0.6;
uniform float eave_height = 2.55;
uniform float eave_shade : hint_range(0.0, 1.0) = 0.35; // dark under the eaves: timber only
uniform float moss_amount : hint_range(0.0, 1.0) = 0.0; // thatch only
uniform float wall_tint : hint_range(0.0, 1.0) = 1.0; // thatch only: grass walls are darker than the roof
uniform vec3 wall_box = vec3(3.06, 2.56, 2.56); // thatch inside this half-width, height and half-depth is a grass wall
uniform float age_max : hint_range(0.0, 1.0) = 1.0; // the greyest and mossiest a copy can get: lower for better-kept houses
uniform float board_bands = 0.0; // timber: the first N board bands (0.07 of the sheet each) trade places per house
uniform vec3 moss_dir = vec3(-0.707, 0.0, -0.707); // damp side: world north-west

varying flat vec3 house;
varying vec3 model_pos;
varying vec2 facing; // x = world up, y = faces the damp side

float hash(vec2 p) { // p is whole numbers; integer maths, so every GPU gives the same houses
	uvec2 q = uvec2(ivec2(p));
	uint h = q.x * 1597334677u ^ q.y * 3812015801u;
	h = (h ^ (h >> 16u)) * 2246822519u;
	h = (h ^ (h >> 13u)) * 3266489917u;
	return float(h ^ (h >> 16u)) / 4294967295.0;
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = smoothstep(0.0, 1.0, fract(p));
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

void vertex() {
	vec2 cell = round(NODE_POSITION_WORLD.xz * 2.0);
	house = vec3(hash(cell), hash(cell + 17.0) * age_max, hash(cell + 41.0));
	UV.x += floor(house.x * 16.0) / 16.0; // sixteenths keep the end-grain discs whole
	float v = 1.0 - UV.y; // glTF flips V
	if (v < board_bands * 0.07) {
		UV.y = 1.0 - mod(v + 0.07 * floor(fract(house.x * 16.0) * board_bands), board_bands * 0.07);
	}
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
	float under_eave = smoothstep(eave_height - 0.55, eave_height, model_pos.y) * (1.0 - step(0.3, facing.x));
	a *= mix(1.0, 1.0 - eave_shade, under_eave * step(model_pos.y, eave_height + 0.05));
	a *= mix(1.0, 0.5, smoothstep(0.6, 0.8, -facing.x)); // undersides
	ALBEDO = a * (1.0 - 0.35 * wetness);
	AO = orm.r;
	ROUGHNESS = orm.g * (1.0 - 0.45 * wetness * step(0.3, facing.x));
	NORMAL_MAP = texture(normal_tex, UV).rgb;
	NORMAL_MAP_DEPTH = normal_strength;
}
