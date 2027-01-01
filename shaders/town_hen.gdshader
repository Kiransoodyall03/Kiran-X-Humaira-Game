shader_type spatial;
// Hens and roosters that stroll, peck, scratch and look about, all in vertex(), so a whole flock is one MultiMesh; and sleeping
// dogs (`asleep`). Models: scenes/world/city/_build/animals.py, which says what UV holds. INSTANCE_CUSTOM: x = phase 0-1,
// y = how lively, 0-1 (0 = not set: 0.6). A bird strays up to 0.42 m from its spot, so the node needs an extra cull margin.
// The engine's clock starts again every hour: every period here divides 3600 s and every count wraps with it.

#include "res://shaders/copy_hash.gdshaderinc"

global uniform float wetness;
uniform bool asleep = false;

const float HOUR = 3600.0;
const float BEAT = 1.5; // one thing done while standing: a bout of pecks, a scratch, or nothing
const float TURN = 0.5;
const float CYCLE = 0.55; // both feet once
const float STRIKE = 0.3;
// The joints, in the hen's size (animals.py); the rooster is the same bird grown.
const float ROOSTER = 1.36;
const float HIP = 0.16;
const vec3 NECK = vec3(0.0, 0.232, 0.080);
const vec3 HEAD = vec3(0.0, 0.340, 0.126);

mat3 pitch(float a) { // + = nose down
	return mat3(vec3(1.0, 0.0, 0.0), vec3(0.0, cos(a), sin(a)), vec3(0.0, -sin(a), cos(a)));
}

mat3 yaw(float a) { // 0 = +z, a quarter turn = +x
	return mat3(vec3(cos(a), 0.0, -sin(a)), vec3(0.0, 1.0, 0.0), vec3(sin(a), 0.0, cos(a)));
}

float rnd(float bird, float n, float what) {
	return hash(vec2(bird * 32.0 + what, n));
}

// Holds still, then jumps to a new value (-1 to 1): how a hen moves its head.
float jerk(float bird, float t, float period, float what) {
	float n = floor(t / period);
	float old = rnd(bird, mod(n - 1.0 + HOUR / period, HOUR / period), what);
	return mix(old, rnd(bird, n, what), smoothstep(0.0, 0.07, t - n * period)) * 2.0 - 1.0;
}

// Where it stands after stroll n. Three eighths of a turn on each time, so two spots in a row are never close.
vec2 spot(float bird, float n, float count) {
	n = mod(n + count, count);
	float a = TAU * 0.375 * n + (rnd(bird, n, 1.0) - 0.5) * 0.9;
	return vec2(sin(a), cos(a)) * mix(0.15, 0.42, rnd(bird, n, 2.0));
}

void move_bird(inout vec3 v, inout vec3 normal, vec2 rig, vec3 root, vec4 custom) {
	float grown = rig.x > 7.5 ? ROOSTER : 1.0;
	int part = int(rig.x + 0.5) % 8;
	float w = rig.y;
	v /= grown;

	float phase = fract(custom.x + hash(round(root.xz * 8.0)));
	float bird = floor(phase * 4096.0);
	float lively = custom.y > 0.0 ? min(custom.y, 1.0) : 0.6;
	float t = mod(TIME + phase * HOUR, HOUR);

	// One stroll in each slot, somewhere in it; it stands before and after.
	float slots[4] = {15.0, 10.0, 9.0, 7.5};
	float slot = slots[int(clamp(lively * 2.5 + rnd(bird, 0.0, 3.0) * 1.5, 0.0, 3.0))];
	float count = HOUR / slot;
	float n = floor(t / slot);
	float now = t - n * slot;
	vec2 from = spot(bird, n - 1.0, count) / grown;
	vec2 to = spot(bird, n, count) / grown;
	vec2 before = from - spot(bird, n - 2.0, count) / grown;
	vec2 way = to - from;
	float cycles = max(2.0, round(length(way) / 0.14));
	float moving = TURN + cycles * CYCLE;
	float start = BEAT * floor(rnd(bird, n, 4.0) * (floor((slot - moving) / BEAT) + 0.999));
	float face0 = atan(before.x, before.y);
	float turn = mod(atan(way.x, way.y) - face0 + PI, TAU) - PI;

	float turned = clamp((now - start) / TURN, 0.0, 1.0);
	float gone = clamp((now - start - TURN) / CYCLE, 0.0, cycles); // in cycles
	bool walking = gone > 0.0 && gone < cycles;
	float face = face0 + turn * smoothstep(0.0, 1.0, turned);
	vec2 body = mix(from, to, gone / cycles);

	// What it does with this beat of standing.
	float stood = now < start ? now : now - start - moving;
	float until = now < start ? start : slot - start - moving;
	float beat = floor(stood / BEAT);
	float x = stood - beat * BEAT;
	float id = n * 32.0 + beat + (now < start ? 0.0 : 16.0);
	float what = stood >= 0.0 && (beat + 1.0) * BEAT <= until ? rnd(bird, id, 5.0) : 1.0;
	float often = 0.25 + 0.4 * lively;
	bool scratch = what > often && what < often * 1.3;
	float lean = 0.0; // body down
	float hit = 0.0; // beak at the ground
	if (what < often) {
		float strikes = 2.0 + floor(rnd(bird, id, 6.0) * 2.99);
		float s = (x - 0.1) / STRIKE;
		lean = smoothstep(0.0, 0.14, x) * (1.0 - smoothstep(0.0, 0.14, x - 0.1 - strikes * STRIKE + 0.07));
		hit = s > 0.0 && s < strikes ? smoothstep(0.0, 0.22, fract(s)) * (1.0 - smoothstep(0.36, 0.72, fract(s))) : 0.0;
	}
	float raking = scratch ? smoothstep(0.0, 0.1, x) * (1.0 - smoothstep(1.3, 1.42, x)) : 0.0;
	float dip = 0.44 * lean + 0.10 * lean * hit + 0.16 * raking;
	float down = lean * mix(0.62, 1.0, hit) + 0.12 * raking;
	float up = 1.0 - max(lean, raking);

	mat3 turned_body = yaw(face);
	if (part == 2 || part == 3) {
		// The foot has a place of its own on the ground; the leg is drawn between it and the hip.
		float o = part == 2 ? 0.6 : 0.1;
		float c = gone + o;
		float i = floor(c);
		float swing = walking ? smoothstep(0.6, 1.0, c - i) : 0.0;
		vec2 stands = vec2(i, i + 1.0) + 0.3 - o; // under the body halfway through each stand
		stands = mix(stands, vec2(0.0), lessThan(vec2(i, i + 1.0), vec2(0.5)));
		stands = mix(stands, vec2(cycles), greaterThan(vec2(i, i + 1.0), vec2(cycles - 0.5)));
		vec2 foot = gone <= 0.0 ? from : gone >= cycles ? to : from + way * mix(stands.x, stands.y, swing) / cycles;
		float lift = 0.035 * sin(PI * swing);
		// Turning on the spot: one foot, then the other.
		float step_round = clamp(turned * 2.0 - (part == 2 ? 0.0 : 1.0), 0.0, 1.0);
		lift += 0.025 * sin(PI * step_round);
		mat3 turned_foot = yaw(face0 + turn * smoothstep(0.0, 1.0, step_round));
		vec3 sole = turned_foot * v;
		if (raking > 0.0 && (rnd(bird, id, 7.0) < 0.5) == (part == 2)) { // reach forward, rake back
			float r = fract(x / 0.36);
			float reach = r < 0.35 ? mix(-0.05, 0.06, r / 0.35) : mix(0.06, -0.05, smoothstep(0.35, 0.8, r));
			sole += turned_foot * vec3(0.0, (r < 0.35 ? 0.035 * sin(PI * r / 0.35) : 0.0) + 0.004, reach) * raking;
			lift += 0.004 * raking;
		}
		sole += vec3(foot.x, lift, foot.y);
		vec3 hip = turned_body * v + vec3(body.x, 0.0, body.y);
		v = mix(hip, sole, w) + turned_foot * vec3(0.0, 0.0, -lift * 2.4 * w * (1.0 - w));
		normal = mix(turned_body * normal, turned_foot * normal, w);
		v *= grown;
		return;
	}

	mat3 r = mat3(1.0);
	if (part == 1) {
		// Beak first, then the neck, each turned more the further it is from the body.
		float nod = w * w;
		float look = jerk(bird, t, 1.2, 8.0) * 0.75 + jerk(bird, t, 0.4, 9.0) * 0.18;
		look *= up * (walking ? 0.25 : 1.0) * w;
		mat3 beak = pitch((-0.6 * down + jerk(bird, t, 0.4, 10.0) * 0.16 * up) * nod);
		v = beak * (v - HEAD) + HEAD;
		mat3 bend = pitch(1.65 * down * w);
		v = bend * yaw(look) * (v - NECK) + NECK;
		r = bend * yaw(look) * beak;
		if (walking) { // the head stays where it is in the world, then catches up: twice a cycle
			float f = fract(gone * 2.0);
			v.z += w * 0.024 * (f < 0.7 ? 1.0 - f / 0.35 : (f - 0.7) / 0.15 - 1.0) * min(1.0, min(gone, cycles - gone) * 4.0);
		}
		v.y += 0.012 * jerk(bird, t, 1.2, 11.0) * up * w;
	} else if (part == 4) {
		r = pitch((jerk(bird, t, 1.2, 12.0) * 0.10 - 0.15 * lean) * w);
		vec3 rump = vec3(0.0, 0.25, -0.11);
		v = r * (v - rump) + rump;
	}
	mat3 tip = pitch(dip);
	v = tip * (v - vec3(0.0, HIP, 0.0)) + vec3(0.0, HIP, 0.0);
	v = turned_body * v + vec3(body.x, 0.0, body.y);
	normal = turned_body * tip * r * normal;
	v *= grown;
}

global uniform float night;

void vertex() {
	vec3 root = MODEL_MATRIX[3].xyz; // per copy, in a MultiMesh too
	if (asleep) {
		float own = hash(round(root.xz * 8.0));
		float t = mod(TIME + own * HOUR, HOUR);
		float breath = fract(t / 4.0); // in, slower out, a rest
		breath = smoothstep(0.0, 0.38, breath) * (1.0 - smoothstep(0.42, 0.85, breath));
		float flick = mod(t, 9.0) - 6.0 * rnd(floor(own * 4096.0), floor(t / 9.0), 1.0);
		flick = flick > 0.0 && flick < 0.42 ? abs(sin(flick / 0.42 * TAU)) : 0.0; // twice, quickly
		if (UV.x < 0.5) {
			VERTEX.y += 0.02 * breath * UV.y;
		} else {
			VERTEX += vec3(-0.028, -0.014, -0.02) * flick * UV.y;
		}
	} else {
		move_bird(VERTEX, NORMAL, UV, root, INSTANCE_CUSTOM);
	}
	if (!asleep) { // off to roost, one by one
		float bed = 0.3 + 0.5 * hash(round(root.xz * 8.0) + 5.0);
		VERTEX *= 1.0 - smoothstep(bed, bed + 0.08, night);
	}
}

void fragment() {
	ALBEDO = COLOR.rgb * (1.0 - 0.35 * wetness);
	ROUGHNESS = 0.9 - 0.25 * wetness;
	SPECULAR = 0.2;
}
