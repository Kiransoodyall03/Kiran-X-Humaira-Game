extends CanvasLayer
## Esc in any level: stops the game and offers the areas to go to (autoload `LevelMenu`, asked for by Kiran 2027-01-02). Esc again goes
## back. F3 shows the stealth test boxes (hiding places, lantern light), which are hidden in play. Before this, Esc only let go of the mouse (third_person_camera.gd); the menu does that too, and catches it again.

## Label, level, and the marker in its Markers node where she starts ("" = where the level puts her).
const AREAS: Array[Array] = [
	["Common ring: the Great Market", "res://scenes/levels/city_common/CityCommon.tscn", ""],
	["Outer ring: the Breach", "res://scenes/levels/city_outer/CityOuter.tscn", ""],
	["Outer ring: the Killing Ground", "res://scenes/levels/city_outer/CityOuter.tscn", "ButchersYard"],
	["Zone 01", "res://scenes/levels/zone01/Zone01.tscn", ""],
	["Sandbox: training ground", "res://scenes/levels/sandbox/Sandbox.tscn", ""],
]

var _boxes_shown: bool = false
var _screen: ColorRect
var _title: Label
var _buttons: Array[Button] = []


func _ready() -> void:
	layer = 100
	process_mode = Node.PROCESS_MODE_ALWAYS
	_screen = ColorRect.new()
	_screen.color = Color(0.03, 0.025, 0.02, 0.78)
	_screen.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_screen)
	var middle := CenterContainer.new()
	middle.set_anchors_preset(Control.PRESET_FULL_RECT)
	_screen.add_child(middle)
	var list := VBoxContainer.new()
	list.custom_minimum_size.x = 420.0
	list.add_theme_constant_override("separation", 10)
	middle.add_child(list)
	_title = Label.new()
	_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_title.add_theme_font_size_override("font_size", 28)
	list.add_child(_title)
	_add(list, "Go back", close)
	for area: Array in AREAS:
		_add(list, area[0], go_to.bind(area[1], area[2]))
	_add(list, "Quit", get_tree().quit)
	var hint := Label.new()
	hint.text = "In the city, L changes the light and weather. F3 shows the stealth boxes."
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	list.add_child(hint)
	_screen.hide()
	get_tree().node_added.connect(_on_node_added)
	for box: Node in get_tree().root.find_children("DebugVolume", "VisualInstance3D", true, false):
		_on_node_added(box)


func _on_node_added(node: Node) -> void:
	if node.name == &"DebugVolume" and node is VisualInstance3D:
		(node as VisualInstance3D).visible = _boxes_shown


func _input(event: InputEvent) -> void:
	var key := event as InputEventKey
	if key != null and key.pressed and not key.echo and key.physical_keycode == KEY_F3:
		_boxes_shown = not _boxes_shown
		for box: Node in get_tree().root.find_children("DebugVolume", "VisualInstance3D", true, false):
			_on_node_added(box)
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		if _screen.visible:
			close()
		else:
			open()


func is_open() -> bool:
	return _screen.visible


func open() -> void:
	_title.text = "Where to?"
	_screen.show()
	get_tree().paused = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	_buttons[0].grab_focus()


func close() -> void:
	_screen.hide()
	get_tree().paused = false
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func go_to(level: String, marker: String = "") -> void:
	if _buttons[0].disabled: # already on the way
		return
	_busy(true)
	_title.text = "Loading..."
	for i: int in 2: # so that the word is on screen before the game stands still
		await get_tree().process_frame
	var problem: Error = get_tree().change_scene_to_file(level)
	if problem == OK:
		await get_tree().scene_changed
		_start_at(get_tree().current_scene, marker)
	_busy(false)
	if problem == OK:
		close()
	else:
		_title.text = "This area can't be loaded (%s)" % error_string(problem)


func _start_at(level: Node, marker: String) -> void:
	if marker.is_empty():
		return
	var spot := level.find_child(marker, true, false) as Node3D
	var she := level.find_child("Heroine", true, false) as Node3D
	if spot == null or she == null:
		push_error("LevelMenu: no %s or no heroine in %s" % [marker, level.name])
		return
	she.global_position = spot.global_position + Vector3.UP * 0.1


func _busy(on: bool) -> void:
	for button: Button in _buttons:
		button.disabled = on


func _add(list: VBoxContainer, text: String, action: Callable) -> void:
	var button := Button.new()
	button.text = text
	button.custom_minimum_size.y = 44.0
	button.pressed.connect(action)
	list.add_child(button)
	_buttons.append(button)
