class_name LightMood
extends Resource
## One light and weather for a city level: sun, sky, haze, wind, rain, wet ground and lamps. Shown by CityLight. The final light is Humaira's; these are
## four to choose from (docs/design/city/COMMON_RING_DRESSING.md).

@export_group("Sun")
@export var sun_rotation: Vector3 = Vector3(-15.0, -78.0, 0.0) ## degrees
@export var sun_color: Color = Color.WHITE
@export_range(0.0, 8.0, 0.05) var sun_energy: float = 1.0
@export_range(0.0, 1.0, 0.01) var shadow_opacity: float = 1.0
@export_group("Sky")
@export var sky_top: Color = Color(0.386, 0.454, 0.551)
@export var sky_horizon: Color = Color(0.646, 0.656, 0.67)
@export var sun_glow: Color = Color.BLACK ## added to the sky round the sun
@export_range(0.0, 4.0, 0.05) var sun_glow_energy: float = 1.0
@export_range(0.0, 1.0, 0.01) var sun_disc: float = 1.0
@export_range(0.0, 1.0, 0.01) var moon: float = 0.0 ## the light above is the moon's: shows its disc
@export_range(0.0, 1.0, 0.01) var night: float = 0.0 ## stars out, hens and birds gone
@export var cloud_light: Color = Color.WHITE
@export var cloud_shade: Color = Color.WHITE
@export_group("Shade and haze")
@export var ambient_color: Color = Color(0.79, 0.85, 1.0)
@export_range(0.0, 4.0, 0.01) var ambient_energy: float = 0.5
@export_range(0.0, 0.05, 0.0001) var near_haze: float = 0.004 ## per metre: 0.004 hides a quarter at 70 m
@export_range(0.0, 10.0, 0.05) var far_haze: float = 1.0 ## the land outside the city
@export_range(0.0, 0.5, 0.001) var ground_mist: float = 0.0 ## thicker towards the ground
@export_range(0.0, 1.0, 0.01) var sun_scatter: float = 0.2
@export_group("Weather")
@export_range(0.0, 1.0, 0.01) var rain: float = 0.0 ## falling now
@export_range(0.0, 3.0, 0.05) var wind: float = 1.0 ## 0 = still, 1 = breeze, 3 = storm
@export_range(0.0, 1.0, 0.01) var gusts: float = 0.8 ## 0 = steady
@export_range(0.0, 2.0, 0.01) var cloud_cover: float = 1.0 ## 1 = as painted, 2 = shut
@export_group("Finish")
@export_range(0.1, 4.0, 0.01) var exposure: float = 1.0
@export_range(0.5, 1.5, 0.01) var contrast: float = 1.0
@export_range(0.0, 2.0, 0.01) var saturation: float = 1.0
@export_range(0.0, 1.0, 0.01) var wetness: float = 0.0 ## 1 = just after rain
@export_range(0.0, 8.0, 0.05) var lamp_energy: float = 1.0
@export_range(0.0, 1.0, 0.01) var windows: float = 0.0 ## hearth light in the windows of those at home


## A new light, `t` (0-1) of the way to another. A sun that has to move sets first and rises again in its new place.
func toward(other: LightMood, t: float) -> LightMood:
	var between := LightMood.new()
	for entry: Dictionary in (get_script() as Script).get_script_property_list():
		if entry["type"] in [TYPE_FLOAT, TYPE_COLOR]:
			var key: String = entry["name"]
			between.set(key, lerp(get(key), other.get(key), t))
	between.sun_rotation = sun_rotation if t < 0.5 else other.sun_rotation
	if not sun_rotation.is_equal_approx(other.sun_rotation):
		var up: float = smoothstep(0.0, 1.0, absf(2.0 * t - 1.0))
		between.sun_energy *= up
		between.sun_glow_energy *= up
		var showing: LightMood = self if t < 0.5 else other # never both on one light
		between.sun_disc = showing.sun_disc * up
		between.moon = showing.moon * up
	return between
