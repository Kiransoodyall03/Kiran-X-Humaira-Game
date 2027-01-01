shader_type spatial;
// The city's ground (docs/design/scenery/SCENERY_PLAN.md): trodden clay, mud with puddles, gravel and grey flood sand, laid on
// by world position, so any flat floor or upright bank works without UVs. The mask is painted per level by paint_ground.gd:
// r = how trodden (paths), g = how wet, b = river sand. Each tile's alpha is its height, so dips fill first.

uniform sampler2D clay_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D clay_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D gravel_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D gravel_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D sand_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D sand_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D mud_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable; // these two only with relief
uniform sampler2D mud_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D mask_tex : filter_linear_mipmap, repeat_disable;
uniform vec4 mask_rect = vec4(0.0); // west edge, north edge, width, depth in metres; 0 = no mask, use `plain`
uniform vec3 plain = vec3(0.45, 0.15, 0.0);
global uniform float wetness; // the whole level: 1 = just after rain
#include "res://shaders/weather.gdshaderinc"
#include "res://shaders/rain_ripples.gdshaderinc"
uniform float relief : hint_range(0.0, 1.0) = 0.0; // 1 = the mask's alpha is the ground's height in metres, and g of 1 or more is standing water
uniform float metres_per_tile = 2.0;
uniform float normal_strength : hint_range(0.0, 2.0) = 0.9;
uniform float puddles : hint_range(0.0, 1.0) = 0.6;
uniform float ground_y = 0.0; // the height people walk on here
uniform float river_bed = -2.2; // flat ground this far below it is river bed
uniform vec3 soil : source_color = vec3(0.86, 0.88, 0.91);
uniform vec3 weedy : source_color = vec3(0.27, 0.26, 0.15); // moss and seedlings where nobody walks

varying vec3 pos;
varying vec3 dir;

// The clay's own height, stretched and blurred past its cracks, is the large-scale noise.
float blotch(vec2 uv, float blur) {
	return textureLod(clay_tex, uv, max(blur, textureQueryLod(clay_tex, uv).y)).a;
}

void vertex() {
	pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	dir = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}

void fragment() {
	vec3 face = normalize(dir);
	bool upright = abs(face.y) < 0.5;
	if (relief > 0.0) { // the triangle's own slope: smoothed over the bank's edge, it would smear the pattern down the first half metre
		upright = abs(normalize(cross(dFdy(pos), dFdx(pos))).y) < 0.5;
	}
	vec3 side = upright ? normalize(vec3(face.z, 0.0, -face.x)) : vec3(1.0, 0.0, 0.0);
	if (upright && relief > 0.0) { // one direction per 30 degrees: a crumbling bank would smear the pattern
		float turned = (floor(atan(face.z, face.x) / radians(30.0)) + 0.5) * radians(30.0);
		side = vec3(sin(turned), 0.0, -cos(turned));
	}
	vec3 along = upright ? vec3(0.0, -1.0, 0.0) : vec3(0.0, 0.0, 1.0);
	vec2 p = vec2(dot(pos, side), dot(pos, along)) / metres_per_tile;
	float broad = blotch(p * 0.043, 3.0);
	float mid = blotch(p.yx * 0.21 + 0.37, 5.0);

	vec3 what = plain;
	float damp = wetness * (1.0 - smoothstep(0.9, 1.5, roof_over(pos.xz + (vec2(mid, broad) - 0.5) * 0.9) - pos.y)); // dry under roofs and eaves
	float dip = 0.0; // metres below the ground round it
	float touch = 0.0; // something stands on the ground here
	if (mask_rect.z > 0.0) {
		vec2 at = (pos.xz - mask_rect.xy) / mask_rect.zw;
		what = texture(mask_tex, at + (vec2(mid, broad) - 0.5) * 0.5 / mask_rect.zw).rgb;
		if (relief > 0.0 && !upright) {
			touch = max(-texture(mask_tex, at).b, 0.0);
			what.b = max(what.b, 0.0);
			what = mix(vec3(0.30, 0.30, 0.0), what, smoothstep(0.70, 0.95, face.y)); // no sand or feet where the bank breaks off
			if (ground_y - pos.y < 1.0) { // the mask holds the land's height, not that of the river bed below it
				vec2 cell = 1.0 / vec2(textureSize(mask_tex, 0));
				vec2 slope = vec2(texture(mask_tex, at + vec2(cell.x, 0.0)).a - texture(mask_tex, at - vec2(cell.x, 0.0)).a,
						texture(mask_tex, at + vec2(0.0, cell.y)).a - texture(mask_tex, at - vec2(0.0, cell.y)).a) / (2.0 * cell * mask_rect.zw);
				face = normalize(mix(face, normalize(vec3(-slope.x, 1.0, -slope.y)), smoothstep(0.75, 0.95, face.y) * relief));
				dip = (textureLod(mask_tex, at, 3.5).a - texture(mask_tex, at).a) * relief;
			}
			what.g = mix(what.g, texture(mask_tex, at).g, step(0.9, what.g)); // water lies level: no noise at its edge
		}
	}
	float deep = ground_y - pos.y;
	float bed = upright ? 0.0 : step(-deep, river_bed);
	if (upright && deep > 0.0) { // a cut bank: dark topsoil, clay, then the fan's gravel, wet by the water
		what = vec3(0.35, smoothstep(1.6, 2.5, deep), smoothstep(1.3, 1.7, deep + mid * 0.6));
	}
	float trodden = what.r;
	float wet = max(clamp(what.g * (0.55 + broad * 0.9) + dip * 2.0, 0.0, 1.0), max(bed, damp * 0.75 * float(!upright)));

	float smear = relief * 2.0; // after rain the cracks are closed; `fine` below brings the grain back
	vec4 clay = texture(clay_tex, p, smear);
	vec2 clay_n = texture(clay_normal, p, smear).xy * 2.0 - 1.0;
	float mud = 0.0;
	if (relief > 0.0) {
		trodden = smoothstep(0.22, 0.72, trodden + (mid - 0.5) * 0.4 + (clay.a - 0.5) * 0.25);
		mat2 turn = mat2(vec2(0.8, 0.6), vec2(-0.6, 0.8)); // a second, turned and larger copy hides that the tile repeats
		float other = smoothstep(0.42, 0.58, broad);
		vec2 q = turn * p * 0.71;
		clay = mix(clay, texture(clay_tex, q, smear), other);
		clay_n = mix(clay_n, (texture(clay_normal, q, smear).xy * 2.0 - 1.0) * turn, other) * 0.65;
		clay.rgb = min(clay.rgb, textureLod(clay_tex, p, 5.0).rgb * 1.2); // no pale pebble dots: trodden in
		vec2 fine = turn * p.yx * 3.7; // crumbs: the same sheet, small
		clay.rgb *= 0.62 + 0.76 * texture(clay_tex, fine).a;
		clay_n += (texture(clay_normal, fine).yx * 2.0 - 1.0) * 0.8;
		mud = upright ? 0.0 : smoothstep(0.30, 0.65, trodden) * smoothstep(0.42, 0.62, wet + (mid - 0.5) * 0.3);
		clay = mix(clay, texture(mud_tex, p), mud);
		clay_n = mix(clay_n, texture(mud_normal, p).xy * 2.0 - 1.0, mud);
	}
	vec4 gravel = texture(gravel_tex, p * 0.93);
	vec4 sand = texture(sand_tex, p * 0.71);
	float loose = 1.0 - trodden;
	clay.rgb *= soil * mix(vec3(0.66, 0.64, 0.60), vec3(1.10, 1.08, 1.05), trodden) * (0.82 + 0.36 * broad);
	float green = smoothstep(mix(0.45, 0.50, relief), mix(0.70, 0.62, relief), mid * 0.6 + broad * 0.4 + loose * 0.30 - 0.20) * loose * (1.0 - what.b);
	clay.rgb = mix(clay.rgb, weedy * (0.55 + 0.9 * clay.a), green * mix(0.65, 0.42, relief));
	sand.rgb *= 0.90 + 0.2 * broad;
	sand.rgb = mix(sand.rgb, clay.rgb * 1.15, relief * 0.55 * (1.0 - bed)); // on the banks feet have mixed it with the clay

	float sandy = smoothstep(0.35, 0.65, max(what.b, bed) + (mid - 0.5) * 0.9 - (clay.a - 0.5) * 0.4);
	if (upright) {
		sandy *= 1.0 - 0.8 * relief; // no wind ripples on a cut bank
	}
	float worn = trodden * smoothstep(0.56, 0.72, mid) * mix(0.55, 0.62 * smoothstep(0.015, 0.05, dip), relief); // clay worn through to the stones below, where rain runs
	float stones = max(worn, max(what.b * 0.55, bed * 0.8) * smoothstep(0.42, 0.62, broad * 0.5 + mid * 0.5));
	stones = smoothstep(0.0, 0.25, stones * 1.5 + gravel.a - 1.0);

	vec3 a = mix(mix(clay.rgb, sand.rgb, sandy), gravel.rgb * 0.92, stones);
	float height = mix(mix(clay.a, sand.a * 0.4 + 0.3, sandy), 0.45 + gravel.a * 0.55, stones);
	vec2 n = mix(mix(clay_n, (texture(sand_normal, p * 0.71).xy * 2.0 - 1.0) * (1.0 - 0.6 * relief * (1.0 - bed)), sandy), texture(gravel_normal, p * 0.93).xy * 2.0 - 1.0, stones);
	n += (textureLod(clay_normal, p.yx * 0.17, max(4.0, textureQueryLod(clay_normal, p.yx * 0.17).y)).yx * 2.0 - 1.0) * 1.6 * relief; // lumps half a metre to two metres across

	float pool = upright ? 0.0 : smoothstep(0.0, 0.08, wet * 1.4 - height * 0.9 + (mid - 0.5) * 0.8 - mix(0.6, 0.15, puddles)) * (1.0 - bed);
	if (relief > 0.0) {
		pool = upright ? 0.0 : smoothstep(0.98, 1.05, what.g + (0.5 - height) * 0.16 + damp * (0.27 + 0.05 * rain + dip * 2.0)) * (1.0 - bed);
	}
	a *= 1.0 - clamp(dip * 2.4, 0.0, 0.34); // dips hold damp and shade, humps dry to a pale crust
	a = mix(a, vec3(dot(a, vec3(0.33))) * vec3(1.45, 1.22, 0.92), clamp(-dip * 3.0, 0.0, 0.35) * (1.0 - wet) * (1.0 - green));
	a *= 1.0 - 0.42 * touch;
	a *= mix(vec3(1.0), mix(vec3(0.50, 0.47, 0.44), vec3(0.50, 0.41, 0.33), relief), wet); // wet earth is about half as bright
	a = mix(a, mix(vec3(0.075, 0.062, 0.045), vec3(0.040, 0.034, 0.026), relief), pool * mix(0.75, 0.9, relief));
	if (upright && deep < 0.0) { // a raised bank: earth tamped in layers, streaked by rain
		a *= mix(1.0, (0.70 + 0.60 * texture(clay_tex, vec2(p.x * 0.05, p.y * 0.9)).a) * (0.86 + 0.28 * texture(clay_tex, vec2(p.x * 1.1, p.y * 0.07)).a), relief);
	}
	if (upright) {
		a *= mix(0.55, 1.0, smoothstep(0.05, 0.5, deep + mid * 0.2)) * (0.85 + 0.3 * texture(clay_tex, vec2(p.x * 0.1, p.y * 1.3)).a);
	}
	ALBEDO = a * COLOR.rgb; // shade painted on the raised bank by shape_ground.gd, white elsewhere
	float water = step(0.99, pool); // half-shiny pixels at the rim would smear the sun into a white line round every puddle
	ROUGHNESS = mix(mix(0.95, mix(0.55, 0.75, relief), wet), 0.08, water); // any shinier and mud turns white against a low sun
	SPECULAR = mix(mix(0.3, 0.2, relief), mix(0.5, 0.85, relief), water);
	n *= normal_strength * (1.0 - pool);
	face = normalize(mix(face, vec3(0.0, 1.0, 0.0), pool * relief)); // water lies level
	vec3 bump = normalize(face + side * n.x + along * n.y);
	if (rain > 0.0 && water > 0.0) {
		vec2 rings = rain_rings(pos.xz, rain, TIME) * 0.28 * (1.0 - smoothstep(6.0, 22.0, -VERTEX.z));
		bump = normalize(bump + vec3(-rings.x, 0.0, -rings.y));
	}
	NORMAL = normalize((VIEW_MATRIX * vec4(bump, 0.0)).xyz);
}
