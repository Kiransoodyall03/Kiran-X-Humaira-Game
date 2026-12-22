shader_type spatial;
// Boulders and river stones (docs/design/scenery/SCENERY_PLAN.md). The stone pattern is laid on from three sides, so any
// shape works without UVs. Vertex colour: r = moss allowed, g = shade in cracks and at the foot, b = this stone's own number.

#include "res://shaders/copy_hash.gdshaderinc"

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float metres_per_tile = 2.0;
uniform float normal_strength : hint_range(0.0, 2.0) = 0.8;
uniform vec3 stone : source_color = vec3(1.0);
uniform vec3 moss : source_color = vec3(0.29, 0.33, 0.16);
uniform float moss_amount : hint_range(0.0, 1.0) = 0.6;
uniform float variety : hint_range(0.0, 1.0) = 0.3;

varying vec3 pos;
varying vec3 dir;
varying flat vec2 copy;

void vertex() {
	vec2 cell = round(MODEL_MATRIX[3].xz * 4.0);
	copy = vec2(hash(cell), hash(cell + 29.0));
	pos = mat3(MODEL_MATRIX) * VERTEX + vec3(copy.x, 0.0, copy.y) * 7.0 + COLOR.b * 3.0;
	dir = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}

void fragment() {
	vec3 w = pow(abs(normalize(dir)), vec3(4.0));
	w /= w.x + w.y + w.z;
	vec3 p = pos / metres_per_tile;
	vec3 a = texture(albedo_tex, p.zy).rgb * w.x + texture(albedo_tex, p.xz).rgb * w.y + texture(albedo_tex, p.xy).rgb * w.z;
	vec2 nx = texture(normal_tex, p.zy).xy * 2.0 - 1.0;
	vec2 ny = texture(normal_tex, p.xz).xy * 2.0 - 1.0;
	vec2 nz = texture(normal_tex, p.xy).xy * 2.0 - 1.0;
	vec3 bump = vec3(0.0, nx.y, nx.x) * w.x + vec3(ny.x, 0.0, ny.y) * w.y + vec3(nz.xy, 0.0) * w.z;
	vec3 n = normalize(dir + bump * normal_strength);
	a *= stone * (1.0 + (copy.x - 0.5) * variety + (COLOR.b - 0.5) * variety * 1.6);
	a = mix(a, a * vec3(1.12, 1.0, 0.84), copy.y * variety);
	float patchy = texture(albedo_tex, p.xz * 0.37).g + texture(albedo_tex, p.xz * 2.3).g; // reuses the stone pattern as noise
	float green = smoothstep(0.35, 0.85, n.y) * smoothstep(0.50, 0.60, patchy) * COLOR.r * moss_amount;
	ALBEDO = mix(a, moss * (0.7 + 0.5 * a.g / 0.25 * 0.5), green) * COLOR.g;
	ROUGHNESS = mix(0.82, 0.97, green);
	SPECULAR = 0.35;
	AO = COLOR.g;
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
}
