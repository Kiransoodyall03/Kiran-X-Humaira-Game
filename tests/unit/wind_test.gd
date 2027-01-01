extends GdUnitTestSuite
## The shared wind (scripts/world/wind.gd, shaders/wind.gdshaderinc) and the drift between two lights.


func test_wind_blows_harder_and_lighter_but_never_backwards() -> void:
	Wind.strength = 2.0
	Wind.gusts = 1.0
	var least: float = INF
	var most: float = -INF
	for i: int in 2000:
		var here: float = Wind.at(Vector3(i * 0.7, 0.0, i * 0.31))
		least = minf(least, here)
		most = maxf(most, here)
	Wind.calm_down()
	assert_float(least).is_between(0.0, 0.4)
	assert_float(most).is_between(1.6, 2.2)


func test_the_shader_and_the_script_share_one_gust_pattern() -> void:
	var numbers := RegEx.create_from_string("(?i)vec(?:tor)?2\\((-?\\d+)(?:\\.0)?, (-?\\d+)(?:\\.0)?\\)")
	var found: Array[Array] = [[], []]
	var texts: Array[String] = [FileAccess.get_file_as_string("res://shaders/wind.gdshaderinc"), FileAccess.get_file_as_string("res://scripts/world/wind.gd")]
	for i: int in 2:
		for hit: RegExMatch in numbers.search_all(texts[i]):
			found[i].append([hit.get_string(1).to_int(), hit.get_string(2).to_int()])
	assert_array(found[0]).has_size(4)
	assert_array(found[1]).is_equal(found[0])


func test_the_shader_and_the_script_light_the_same_windows() -> void:
	var shader: String = FileAccess.get_file_as_string("res://shaders/city_timber.gdshader")
	assert_str(shader).contains("PANE_V = %s;" % CityWindows.PANE_V)
	assert_str(shader).contains("AT_HOME = %s;" % CityWindows.AT_HOME)
	assert_str(shader).contains("SALT = %.1f;" % CityWindows.SALT)


func test_a_sun_that_moves_sets_first() -> void:
	var from: LightMood = load("res://data/world/mood_evening.tres")
	var to: LightMood = load("res://data/world/mood_mist.tres")
	assert_float(from.toward(to, 0.5).sun_energy).is_equal_approx(0.0, 0.001)
	assert_vector(from.toward(to, 0.4).sun_rotation).is_equal(from.sun_rotation)
	assert_vector(from.toward(to, 0.6).sun_rotation).is_equal(to.sun_rotation)
	assert_float(from.toward(to, 1.0).wind).is_equal_approx(to.wind, 0.001)
	assert_float(from.toward(to, 0.0).sun_energy).is_equal_approx(from.sun_energy, 0.001)
	var night: LightMood = load("res://data/world/mood_night.tres")
	assert_float(from.toward(night, 0.4).moon).is_equal(0.0)
	assert_float(from.toward(night, 0.6).sun_disc).is_equal(0.0)
	assert_float(from.toward(night, 1.0).moon).is_equal_approx(1.0, 0.001)
