@tool
class_name CityLight
extends Node3D
## The light of a city level, with several moods to switch between: `next_light` (L) while playing, `mood` in the editor.
## Keep the children's names: scenery/_build/scenes.gd copies them for the plant garden.

const LAMPS: StringName = &"city_lamp"

@export var moods: Array[LightMood] = []
@export_range(0, 2) var mood: int = 0:
	set(value):
		mood = value
		if is_node_ready():
			show_mood(value)

@onready var _world: WorldEnvironment = $WorldEnvironment
@onready var _sun: DirectionalLight3D = $Sun


func _ready() -> void:
	show_mood(mood)


func _exit_tree() -> void: # other levels keep the plain sky
	for key: String in ["sky_top", "sky_horizon", "sun_side", "sun_glow", "near_haze", "far_haze", "cloud_light", "cloud_shade", "wetness"]:
		var setting: Dictionary = ProjectSettings.get_setting("shader_globals/" + key)
		RenderingServer.global_shader_parameter_set(key, setting["value"])


func _unhandled_input(event: InputEvent) -> void:
	if not Engine.is_editor_hint() and event.is_action_pressed(&"next_light"):
		mood = (mood + 1) % moods.size()


func show_mood(index: int) -> void:
	if index < 0 or index >= moods.size():
		push_error("CityLight has no mood %d" % index)
		return
	var m: LightMood = moods[index]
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
	_set_global(&"sky_top", m.sky_top)
	_set_global(&"sky_horizon", m.sky_horizon)
	_set_global(&"sun_glow", m.sun_glow, m.sun_glow_energy)
	_set_global(&"cloud_light", m.cloud_light)
	_set_global(&"cloud_shade", m.cloud_shade)
	RenderingServer.global_shader_parameter_set(&"sun_side", _sun.global_basis.z)
	RenderingServer.global_shader_parameter_set(&"near_haze", m.near_haze)
	RenderingServer.global_shader_parameter_set(&"far_haze", m.far_haze)
	RenderingServer.global_shader_parameter_set(&"wetness", m.wetness)
	for lamp: Node in get_tree().get_nodes_in_group(LAMPS):
		(lamp as Light3D).light_energy = m.lamp_energy


func _set_global(key: StringName, color: Color, energy: float = 1.0) -> void:
	var c: Color = color.srgb_to_linear() * energy
	RenderingServer.global_shader_parameter_set(key, Vector3(c.r, c.g, c.b))
