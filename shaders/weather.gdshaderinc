// What scripts/world/city_weather.gd tells the shaders: how hard it rains, and how high the first thing under the open sky stands.
global uniform float rain; // 0-1
global uniform sampler2D roof_map : filter_linear, repeat_disable; // metres
global uniform vec4 roof_rect; // west, north, 1 / width, 1 / depth; 0 = no map: open sky everywhere

float roof_over(vec2 spot) { // -100 where nothing is known
	vec2 at = (spot - roof_rect.xy) * roof_rect.zw;
	if (roof_rect.z <= 0.0 || any(lessThan(at, vec2(0.0))) || any(greaterThan(at, vec2(1.0)))) {
		return -100.0;
	}
	return textureLod(roof_map, at, 0.0).r;
}
