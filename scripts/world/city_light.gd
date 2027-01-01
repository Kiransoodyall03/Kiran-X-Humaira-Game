@tool
class_name CityLight
extends Node3D
## The light and weather of a city level, with several moods: `next_light` (L) drifts to the next while playing, `mood` in the
## editor shows one at once.
## Keep the children's names: scenery/_build/scenes.gd copies them for the plant garden.

const LAMPS: StringName = &"city_lamp"
const CHANGE_SECONDS: float = 14.0

@export var moods: Array[LightMood] = []
@export_range(0, 3) var mood: int = 0:
	set(value):
		mood = value
		if is_node_ready():
			if Engine.is_editor_hint():
				show_mood(value)
			else:
				change_to(value)

@onready var _world: WorldEnvironment = $WorldEnvironment
@onready var _sun: DirectionalLight3D = $Sun
@onready var _weather: CityWeather = $Weather
@onready var _windows: Node3D = $Windows ## its script runs in the game only

var _shown: LightMood
var _from: LightMood
var _to: LightMood ## null = not changing
var _changed: float = 0.0 ## 0-1
var _clock: float = 0.0


func _ready() -> void:
	show_mood(mood)


func _enter_tree() -> void: # _ready runs only once, but the editor takes the scene out and puts it back
	if _shown != null:
		_show.call_deferred(_shown)


func _exit_tree() -> void: # other levels keep the plain sky
	for key: String in ["sky_top", "sky_horizon", "sun_side", "sun_glow", "near_haze", "far_haze", "cloud_light", "cloud_shade", "wetness", "cloud_drift", "cloud_cover", "rain", "night", "windows"]:
		var setting: Dictionary = ProjectSettings.get_setting("shader_globals/" + key)
		RenderingServer.global_shader_parameter_set(key, setting["value"])
	Wind.calm_down()


func _process(delta: float) -> void:
	if _to != null:
		_changed = minf(_changed + delta / CHANGE_SECONDS, 1.0)
		_show(_from.toward(_to, smoothstep(0.0, 1.0, _changed)))
		if _changed >= 1.0:
			_to = null
	_clock = fmod(_clock + delta, 600.0)
	var haze: float = _shown.near_haze * (1.0 + 0.7 * _weather.rain_now()) # curtains of rain
	_world.environment.fog_density = haze
	RenderingServer.global_shader_parameter_set(&"near_haze", haze)
	for lamp: Node in get_tree().get_nodes_in_group(LAMPS): # the flame ducks in a gust
		var light: Light3D = lamp as Light3D
		var own: float = light.global_position.x * 3.0
		var flicker: float = 0.5 + 0.3 * sin(_clock * TAU * 1.3 + own) + 0.2 * sin(_clock * TAU * 3.7 + own * 2.0)
		light.light_energy = _shown.lamp_energy * (1.0 - minf(0.06 + 0.16 * Wind.at(light.global_position), 0.5) * flicker)


func _unhandled_input(event: InputEvent) -> void:
	if not Engine.is_editor_hint() and event.is_action_pressed(&"next_light"):
		mood = (mood + 1) % moods.size()


## One of the moods at once.
func show_mood(index: int) -> void:
	if not _has(index):
		return
	_to = null
	_show(moods[index])
	_weather.settle()


## Drifts there over CHANGE_SECONDS.
func change_to(index: int) -> void:
	if not _has(index):
		return
	_from = _shown
	_to = moods[index]
	_changed = 0.0


func _has(index: int) -> bool:
	if index < 0 or index >= moods.size():
		push_error("CityLight has no mood %d" % index)
		return false
	return true


func _show(m: LightMood) -> void:
	_shown = m
	_sun.rotation_degrees = m.sun_rotation
	_sun.light_color = m.sun_color
	_sun.light_energy = m.sun_energy
	_sun.shadow_opacity = m.shadow_opacity
	var env: Environment = _world.environment
	env.ambient_light_color = m.ambient_color
	env.ambient_light_energy = m.ambient_energy
	env.fog_enabled = m.near_haze > 0.0
	env.fog_density = m.near_haze
	env.fog_light_color = m.sky_horizon
	env.fog_sun_scatter = m.sun_scatter
	env.fog_height = 1.5
	env.fog_height_density = m.ground_mist
	env.tonemap_exposure = m.exposure
	env.adjustment_contrast = m.contrast
	env.adjustment_saturation = m.saturation
	(env.sky.sky_material as ShaderMaterial).set_shader_parameter(&"sun_disc", m.sun_disc)
	(env.sky.sky_material as ShaderMaterial).set_shader_parameter(&"moon", m.moon)
	_set_global(&"sky_top", m.sky_top)
	_set_global(&"sky_horizon", m.sky_horizon)
	_set_global(&"sun_glow", m.sun_glow, m.sun_glow_energy)
	_set_global(&"cloud_light", m.cloud_light)
	_set_global(&"cloud_shade", m.cloud_shade)
	RenderingServer.global_shader_parameter_set(&"sun_side", _sun.global_basis.z)
	RenderingServer.global_shader_parameter_set(&"near_haze", m.near_haze)
	RenderingServer.global_shader_parameter_set(&"far_haze", m.far_haze)
	RenderingServer.global_shader_parameter_set(&"night", m.night)
	RenderingServer.global_shader_parameter_set(&"windows", m.windows)
	if not Engine.is_editor_hint():
		(_windows as CityWindows).glow(m.windows)
	RenderingServer.global_shader_parameter_set(&"cloud_cover", m.cloud_cover)
	_weather.rain = m.rain
	_weather.wet = m.wetness
	Wind.strength = m.wind
	Wind.gusts = m.gusts
	for lamp: Node in get_tree().get_nodes_in_group(LAMPS):
		(lamp as Light3D).light_energy = m.lamp_energy


func _set_global(key: StringName, color: Color, energy: float = 1.0) -> void:
	var c: Color = color.srgb_to_linear() * energy
	RenderingServer.global_shader_parameter_set(key, Vector3(c.r, c.g, c.b))
