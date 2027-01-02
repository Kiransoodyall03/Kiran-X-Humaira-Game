extends SceneTree
## Headless smoke test for the Esc level menu: Esc stops the game and shows it, Esc again goes on, and every area on it loads with the
## heroine in it, standing where the menu says.
##   godot --headless --fixed-fps 60 --path . --script res://tests/smoke/level_menu_smoke_test.gd
## Exits 0 on pass, 1 on failure.

var _bad: int = 0
var _errors := SmokeErrorCounter.new()


func _initialize() -> void:
	OS.add_logger(_errors)
	_run.call_deferred()


func _run() -> void:
	var menu: Node = root.get_node("LevelMenu")
	_expect(not menu.call("is_open") and not paused, "the menu starts shut")
	await _escape()
	_expect(menu.call("is_open") and paused, "Esc opens it and stops the game")
	await _escape()
	_expect(not menu.call("is_open") and not paused, "Esc again goes back to the game")
	for area: Array in menu.get("AREAS"):
		await _escape()
		await menu.call("go_to", area[1], area[2])
		var she: Node3D = current_scene.find_child("Heroine", true, false) as Node3D if current_scene != null else null
		_expect(current_scene != null and current_scene.scene_file_path == area[1] and she != null and not paused and not menu.call("is_open"), "%s loads" % area[0])
		if area[2] != "" and she != null:
			var spot := current_scene.find_child(area[2], true, false) as Node3D
			_expect(she.global_position.distance_to(spot.global_position) < 0.5, "%s starts at %s" % [area[0], area[2]])
		for i: int in 30:
			await physics_frame
		if she != null:
			_expect(she.global_position.y > -10.0, "%s: she stands on something" % area[0])
	change_scene_to_file("res://scenes/levels/city_common/CityCommon.tscn")
	await scene_changed
	_expect(_boxes().size() > 0 and not _boxes().any(_shown), "the stealth boxes are hidden in play")
	await _press_f3()
	_expect(_boxes().all(_shown), "F3 shows them")
	await _press_f3()
	_expect(not _boxes().any(_shown), "F3 again hides them")
	_expect(_errors.errors == 0, "no errors (%s)" % _errors.first_error)
	print("LEVEL MENU %s" % ("passed" if _bad == 0 else "FAILED: %d" % _bad))
	quit(0 if _bad == 0 else 1)


func _boxes() -> Array[Node]:
	return current_scene.find_children("DebugVolume", "VisualInstance3D", true, false)


func _shown(box: Node) -> bool:
	return (box as VisualInstance3D).visible


func _press_f3() -> void:
	var press := InputEventKey.new()
	press.physical_keycode = KEY_F3
	press.pressed = true
	Input.parse_input_event(press)
	await process_frame
	await process_frame


func _escape() -> void:
	for down: bool in [true, false]:
		var press := InputEventAction.new()
		press.action = "ui_cancel"
		press.pressed = down
		Input.parse_input_event(press)
		await process_frame
	await process_frame


func _expect(good: bool, what: String) -> void:
	print("  %s %s" % ["ok  " if good else "FAIL", what])
	if not good:
		_bad += 1
