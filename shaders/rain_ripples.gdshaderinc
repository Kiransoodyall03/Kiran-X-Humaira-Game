// Rings where drops hit standing water. Returns the slope they add in x and z.
#include "res://shaders/copy_hash.gdshaderinc"

vec2 rain_rings(vec2 spot, float hard, float clock) {
	vec2 slope = vec2(0.0);
	for (int layer = 0; layer < 2; layer++) {
		vec2 p = spot * (3.2 + float(layer) * 1.3) + float(layer) * 7.7;
		vec2 cell = floor(p);
		float turn = clock * (1.25 + 0.25 * float(layer)) + hash(cell + 91.0);
		vec2 key = cell + floor(turn) * 57.0;
		vec2 off = fract(p) - 0.5 - (vec2(hash(key), hash(key + 13.0)) - 0.5) * 0.4;
		float age = fract(turn);
		float far = length(off);
		float wave = (far - age * 0.3) * 34.0;
		slope += off / max(far, 0.001) * sin(wave) * smoothstep(3.6, 0.0, abs(wave)) * (1.0 - age) * step(hash(key + 29.0), hard);
	}
	return slope;
}
