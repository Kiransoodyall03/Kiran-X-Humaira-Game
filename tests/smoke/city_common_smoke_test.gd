extends SceneTree
## Headless smoke test for the city's Common ring greybox (docs/CITY.md). Loads
## scenes/levels/city_common/CityCommon.tscn and checks that: both navmeshes are baked with
## the current profiles and have no polygons inside a solid blocker; the stronghold is in
## sight from the arrival point, the market and the rooftops; every patrol loop is walkable;
## the closed shortcut leaves only the long way from the yard to the shrine, it opens only
## from the yard side and then makes the way short; and the heroine really walks (input, not
## teleport) the street, rooftop and river routes from the outer gate to the middle gate.
## Also checks each kind of small house: its model, shared materials and LODs are there and its
## collision still has the greybox's size. Fails on any engine/script error, and on a frame-budget timeout instead of hanging.
## Run from the project folder, after `--import` if the house assets or its shader changed
## (--script never imports):
##   godot --headless --path . --script res://tests/smoke/city_common_smoke_test.gd
## Exits 0 on pass, 1 on failure.

const LEVEL: String = "res://scenes/levels/city_common/CityCommon.tscn"
const HOUSES: Array[String] = [
	"res://scenes/world/city/house_small.tscn",
	"res://scenes/world/city/house_small_grass.tscn",
	"res://scenes/world/city/house_small_side.tscn",
	"res://scenes/world/city/house_small_old.tscn",
]
const HOUSE_COPIES: int = 40
const MAX_RUN_FRAMES: int = 12000

var _failures: int = 0
var _errors: SmokeErrorCounter = SmokeErrorCounter.new()
var _frames_run: int = 0
var _finished: bool = false
var _gp: Node3D
var _player: PlayerController
var _shrine: Shrine
var _gate: ShortcutGate
var _nav: ZoneNavigation


func _initialize() -> void:
	OS.add_logger(_errors)
	physics_frame.connect(_watchdog)
	_run.call_deferred()


func _run() -> void:
	var level: Node3D = (load(LEVEL) as PackedScene).instantiate() as Node3D
	root.add_child(level)
	_gp = level.get_node("CityCommon_Gameplay") as Node3D
	_player = _gp.get_node("Actors/Heroine") as PlayerController
	_shrine = _gp.get_node("NavSource/WedgeEast/Shrine") as Shrine
	_gate = _gp.get_node("NavSource/ShortcutGate") as ShortcutGate
	_nav = _gp.get_node("Navigation") as ZoneNavigation
	for i: int in 120:
		await physics_frame
		if i > 4 and NavigationServer3D.map_get_iteration_id(_nav.human_map()) > 0:
			break
	_expect((_player.get_node("Rest") as PlayerRest).respawn_shrine == _shrine, "the plaza shrine is the start respawn point")
	_test_houses()
	_test_navmeshes()
	_test_landmark()
	_test_patrols()
	_test_closed_shortcut()
	await _walk_route("street", ["Arrival", "Market", "RingStreet", "StreetVia", "Yard", "MiddleGate"])
	await _walk_route("rooftop", ["Arrival", "HighStart", "HighRoof", "HighRiver", "HighEnd", "MiddleGate"])
	await _walk_route("river", ["Arrival", "LowStart", "LowBed", "LowEnd", "MiddleGate"])
	await _test_open_shortcut()
	_finish()


func _test_houses() -> void:
	var total: int = 0
	for path: String in HOUSES:
		var kind: String = path.get_file().get_basename()
		var copies: Array[Node] = _gp.get_node("Blockers").find_children("*", "StaticBody3D", true, false).filter(
			func(b: Node) -> bool: return b.scene_file_path == path)
		total += copies.size()
		_expect(not copies.is_empty(), "the district has %s (%d)" % [kind, copies.size()])
		if not copies.is_empty():
			_test_house(kind, copies[0])
	_expect(total == HOUSE_COPIES, "every small-house spot is filled (%d)" % total)


func _test_house(kind: String, house: Node) -> void:
	var box: BoxShape3D = (house.get_node("WallsShape") as CollisionShape3D).shape as BoxShape3D
	_expect(box != null and box.size == Vector3(6.0, 2.6, 5.0) and house.has_node("RoofShape"), "%s keeps the greybox's collision" % kind)
	var models: Array[Node] = house.find_children("*", "MeshInstance3D", true, false)
	var mesh: Mesh = (models[0] as MeshInstance3D).mesh if models.size() == 1 else null
	_expect(mesh != null and mesh.get_surface_count() == 2, "%s is one mesh with two surfaces" % kind)
	if mesh == null:
		return
	for i: int in mesh.get_surface_count():
		var mat: ShaderMaterial = mesh.surface_get_material(i) as ShaderMaterial
		var textured: bool = mat != null
		for t: String in ["albedo_tex", "normal_tex", "orm_tex"]:
			textured = textured and mat.get_shader_parameter(t) is Texture2D
		var lods: int = (RenderingServer.mesh_get_surface(mesh.get_rid(), i).get("lods", []) as Array).size()
		_expect(textured and lods >= 1, "%s surface %d uses a textured shared material and has LODs (%d)" % [kind, i, lods])


func _test_navmeshes() -> void:
	var blockers: Array[Node] = _gp.get_node("Blockers").find_children("*", "StaticBody3D", true, false)
	_expect(blockers.size() > 100, "the district has its blockers (%d)" % blockers.size())
	for region: NavigationRegion3D in [_nav.human_region, _nav.large_region]:
		var mesh: NavigationMesh = region.navigation_mesh
		_expect(mesh.get_polygon_count() > 0 and _nav.config.matches(mesh, region == _nav.large_region),
			"%s is baked with the current profile (%d polygons)" % [region.name, mesh.get_polygon_count()])
		var verts: PackedVector3Array = mesh.get_vertices()
		var bad: Array[String] = []
		for p: int in mesh.get_polygon_count():
			var poly: PackedInt32Array = mesh.get_polygon(p)
			var c: Vector3 = Vector3.ZERO
			for vi: int in poly:
				c += verts[vi] / float(poly.size())
			for b: Node in blockers:
				if _inside(b, c):
					bad.append("%s at %s" % [b.name, c])
		_expect(bad.is_empty(), "%s has no polygons in or on blockers (%d: %s)" % [region.name, bad.size(), bad.slice(0, 3)])


## True if `point` is in or within 0.3 m above one of `body`'s collision boxes.
func _inside(body: Node, point: Vector3) -> bool:
	for child: Node in body.get_children():
		var shape_node: CollisionShape3D = child as CollisionShape3D
		var box: BoxShape3D = shape_node.shape as BoxShape3D if shape_node != null else null
		if box == null:
			continue
		var local: Vector3 = shape_node.to_local(point)
		var half: Vector3 = box.size * 0.5
		if absf(local.x) < half.x and absf(local.z) < half.z and local.y > -half.y and local.y < half.y + 0.3:
			return true
	return false


func _test_landmark() -> void:
	for spot: String in ["Arrival", "Market", "HighRoof"]:
		var hit: Dictionary = _ray(_marker(spot) + Vector3.UP * 1.6, _marker("StrongholdTop"))
		_expect(hit.is_empty(), "the stronghold is in sight from %s (blocked by %s)" % [spot, hit.get("collider")])


func _test_patrols() -> void:
	for patrol: Node in _gp.get_node("Patrols").get_children():
		var count: int = patrol.get_child_count()
		var ok: bool = count >= 3
		for i: int in count:
			var from: Vector3 = (patrol.get_child(i) as Node3D).global_position
			var to: Vector3 = (patrol.get_child((i + 1) % count) as Node3D).global_position
			var leg: PackedVector3Array = _path(from, to)
			# A long leg means a detour: the two points aren't on the same walkable ground.
			if not _reaches(leg, to) or _length(leg) > from.distance_to(to) * 1.5 + 4.0:
				ok = false
				print("       %s leg %d: %.1f m for %.1f m" % [patrol.name, i, _length(leg), from.distance_to(to)])
		_expect(ok, "patrol %s is a walkable loop (%d points)" % [patrol.name, count])


func _test_closed_shortcut() -> void:
	var path: PackedVector3Array = _path(_marker("Yard"), _shrine.spawn_transform().origin)
	_expect(_reaches(path, _shrine.spawn_transform().origin) and _length(path) > 50.0,
		"closed shortcut: the yard to the shrine is the long way (%.0f m)" % _length(path))


func _test_open_shortcut() -> void:
	var near: Vector3 = _marker("ShortcutNearSide")
	var far: Vector3 = _marker("ShortcutFarSide")
	await _place(near)
	_expect(_gate.player_in_range() and not _gate.can_open(), "the shortcut doesn't open from the shrine side")
	await _place(far)
	_expect(_gate.try_open(), "the shortcut opens from the yard side")
	for i: int in _gate.config.open_frames + 8:
		await physics_frame
	var path: PackedVector3Array = _path(_marker("Yard"), _shrine.spawn_transform().origin)
	_expect(_gate.is_open() and _length(path) < 40.0, "open shortcut: the yard to the shrine is short (%.0f m)" % _length(path))


## Walks her from the first marker through the rest with real movement input, following the
## navmesh path of each leg.
func _walk_route(route: String, markers: Array[String]) -> void:
	await _place(_marker(markers[0]))
	var walked: float = 0.0
	for i: int in range(1, markers.size()):
		var goal: Vector3 = _marker(markers[i])
		var path: PackedVector3Array = _path(_player.global_position, goal)
		if not _reaches(path, goal):
			_expect(false, "%s route: a path to %s exists" % [route, markers[i]])
			return
		walked += _length(path)
		if not await _follow(path):
			_expect(false, "%s route: she reaches %s (stuck at %s)" % [route, markers[i], _player.global_position])
			return
	_expect(absf(_player.global_position.y) < 0.5, "%s route: she walks it to the middle gate (%.0f m)" % [route, walked])


func _follow(path: PackedVector3Array) -> bool:
	var budget: int = int(_length(path) / _player.config.walk_speed * 60.0 * 1.5) + 120
	var at: int = 1
	Input.action_press(&"move_forward")
	while at < path.size() and budget > 0:
		var to: Vector3 = path[at] - _player.global_position
		if _flat(to).length() < 0.3 and absf(to.y) < 1.0:
			at += 1
			continue
		_player.camera_rig.set_view_yaw(atan2(-to.x, -to.z))
		await physics_frame
		budget -= 1
	Input.action_release(&"move_forward")
	return at >= path.size()


# --- helpers

func _marker(n: String) -> Vector3:
	return (_gp.get_node("Markers/" + n) as Node3D).global_position


func _path(from: Vector3, to: Vector3) -> PackedVector3Array:
	return NavigationServer3D.map_get_path(_nav.human_map(), from, to, true)


func _reaches(path: PackedVector3Array, to: Vector3) -> bool:
	return path.size() >= 2 and path[path.size() - 1].distance_to(to) < 0.8


func _ray(from: Vector3, to: Vector3) -> Dictionary:
	var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(from, to, 1)
	return _player.get_world_3d().direct_space_state.intersect_ray(q)


func _place(pos: Vector3) -> void:
	_player.global_position = pos
	_player.velocity = Vector3.ZERO
	_player.reset_physics_interpolation()
	for i: int in 6:
		await physics_frame


static func _length(path: PackedVector3Array) -> float:
	var total: float = 0.0
	for i: int in range(1, path.size()):
		total += path[i - 1].distance_to(path[i])
	return total


static func _flat(v: Vector3) -> Vector3:
	return Vector3(v.x, 0.0, v.z)


func _watchdog() -> void:
	_frames_run += 1
	if _frames_run > MAX_RUN_FRAMES and not _finished:
		_expect(false, "finished within %d frames (watchdog)" % MAX_RUN_FRAMES)
		_finish()


func _finish() -> void:
	if _finished:
		return
	_finished = true
	_expect(_errors.errors == 0, "no engine/script errors (%d; first: %s)" % [_errors.errors, _errors.first_error])
	print("CITY COMMON SMOKE TEST ", "PASSED" if _failures == 0 else "FAILED (%d)" % _failures)
	quit(0 if _failures == 0 else 1)


func _expect(condition: bool, message: String) -> void:
	if condition:
		print("  ok   ", message)
	else:
		_failures += 1
		print("  FAIL ", message)
