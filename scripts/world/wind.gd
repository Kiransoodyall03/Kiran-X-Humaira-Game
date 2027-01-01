@tool
extends Node
## The wind of every level (autoload `Wind`). Gusts are a pattern that travels over the land, so grass, leaves, cloth and smoke
## answer one after another as a gust passes. shaders/wind.gdshaderinc reads it; a level's weather sets `strength` and `gusts`.

const PATTERN: float = 1024.0 ## metres after which the gusts repeat: gust_at() in the shader fits whole waves in it
const BEARING: float = 0.6435 ## blows towards (0.8, 0.6) in x and z, and veers about that
const SPEED: float = 4.0 ## metres a second the gusts travel in a breeze

var strength: float = 1.0 ## 0 = still, 1 = breeze, 3 = storm
var gusts: float = 0.8 ## 0 = steady, 1 = comes and goes completely

var _time: float = 0.0
var _way: Vector2 = Vector2.from_angle(BEARING)
var _run: Vector3 = Vector3.ZERO ## x, y = how far the gusts have travelled, z = a clock that runs faster in stronger wind


func _process(delta: float) -> void:
	_time = fmod(_time + delta, 3600.0) # every period below fits a whole number of times in an hour
	var veer: float = BEARING + 0.22 * sin(_time * TAU / 180.0) + 0.10 * sin(_time * TAU / 60.0)
	var now: float = strength * (1.0 + 0.18 * sin(_time * TAU / 45.0) + 0.10 * sin(_time * TAU / 25.0))
	_way = Vector2.from_angle(veer)
	var step: Vector2 = _way * SPEED * sqrt(maxf(now, 0.0)) * delta
	_run = Vector3(fposmod(_run.x + step.x, PATTERN), fposmod(_run.y + step.y, PATTERN), fmod(_run.z + delta * (0.6 + 0.4 * now), TAU * 5000.0)) # whole turns for the shaders' one-decimal factors
	RenderingServer.global_shader_parameter_set(&"wind", Vector4(_way.x, _way.y, now, gusts))
	RenderingServer.global_shader_parameter_set(&"wind_run", _run)


func way() -> Vector2:
	return _way


func calm_down() -> void:
	strength = 1.0
	gusts = 0.8


## How hard it blows at a spot: gust_at() in the shader, bar the slow swell of the whole wind.
func at(spot: Vector3) -> float:
	var p: Vector2 = (Vector2(spot.x, spot.z) - Vector2(_run.x, _run.y)) * TAU / PATTERN
	var a: float = sin(p.dot(Vector2(17, 9)) + 1.4 * sin(p.dot(Vector2(-7, 13))))
	var b: float = sin(p.dot(Vector2(37, -23)) + 1.1 * sin(p.dot(Vector2(11, 29))))
	return strength * lerpf(0.55, 0.55 + 0.36 * a + 0.16 * b, gusts)
