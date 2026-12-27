shader_type spatial;
// Small wares and tools: clay, baskets, grain, fish, straw. Colour comes from the model's vertices, with a little grain and dirt.
// Their alpha glows: embers.

#include "res://shaders/copy_hash.gdshaderinc"

global uniform float wetness;

varying vec3 at;

float speck(vec3 p) {
	vec2 i = floor(p.xz * 60.0 + p.y * 23.0);
	return hash(i);
}

void vertex() {
	at = VERTEX;
}

void fragment() {
	vec3 a = COLOR.rgb * (0.92 + 0.16 * speck(at) * (1.0 - smoothstep(2.0, 7.0, -VERTEX.z)));
	ALBEDO = a * mix(0.75, 1.0, smoothstep(0.0, 0.25, at.y)) * (1.0 - 0.35 * wetness);
	ROUGHNESS = 0.85 - 0.4 * wetness;
	SPECULAR = 0.3;
	EMISSION = COLOR.rgb * COLOR.a * 5.0;
}
