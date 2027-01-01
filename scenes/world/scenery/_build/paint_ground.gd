extends SceneTree
## Paints where a level's ground is trodden, wet or sandy, from the level itself: people wear paths along the patrol loops and
## from every door to the nearest one, roofs drip along the wall feet, the river leaves sand on its banks.
## Writes scenes/levels/<level>/<level>_ground.res (the mask) and MAT_<level>_ground.tres (the floor material that uses it).
## The Common ring also gets its height here (shape_ground.gd): its floors' meshes and collision, and the mask's alpha.
## After moving buildings, rebake the navmesh, run this, and for the Common ring rebake again and replant. Same layout, same ground.
## godot --headless --path . --script res://scenes/world/scenery/_build/paint_ground.gd [-- city_common|city_outer]

const Shape := preload("res://scenes/world/scenery/_build/shape_ground.gd")
const NavmeshBuilder := preload("res://scripts/levels/rebuild_zone01_navmesh.gd")

## Each level: its scene name, the mask's pixel size in metres, the height of the ground, its floor materials: name -> what differs
## from MAT_scenery_ground.tres; how trodden it is even off the paths (crowded camps grow little moss); whether the ground has height.
## Both of the Outer ring's sections share one mask.
const LEVELS := {
	"city_common": ["CityCommon", 0.25, 0.0, {"MAT_city_common_ground": {"relief": 1.0}}, 0.0, true],
	"city_outer": ["CityOuter", 0.4, -2.0, {
		"MAT_city_outer_ground_breach": {"soil": Color(0.75, 0.78, 0.83), "puddles": 0.85},
		"MAT_city_outer_ground_killing": {"soil": Color(0.82, 0.75, 0.71), "puddles": 0.7}}, 0.32, false],
}
## Where people step out, from the middle of each kind of house (x, z). The first one gets a path.
const DOORS := {"house_small": [Vector2(0, 3.1)], "house_small_grass": [Vector2(0, 3.1)], "house_small_old": [Vector2(0, 3.1)], "house_small_side": [Vector2(3.6, 0)], "house_small_side_tall": [Vector2(3.6, 0)], "house_small_low": [Vector2(0, 3.1)], "house_small_tall": [Vector2(0, 3.1)],
	"lean_to_4x3": [Vector2(-0.5, 2.1)], "lean_to_3x4": [Vector2(-0.5, 2.6)], "shed_low_3x2": [Vector2(-0.5, 1.6)], "river_house": [Vector2(0, 2.6)], "river_house_net": [Vector2(0, 2.6)], "river_house_reed": [Vector2(0, 2.6)],
	"house_mid_corner": [Vector2(2.2, 3.6), Vector2(4.3, 1.65)], "house_mid_lean": [Vector2(-1.2, 3.6), Vector2(6.5, -0.6), Vector2(4.5, 2.0)], "house_mid_hood": [Vector2(1.25, 5.1)],
	"house_long": [Vector2(3.1, -0.5), Vector2(-3.1, -0.5)], "storehouse": [Vector2(0, 2.8)], "workshop_flat_roof": [Vector2(3.6, 0)], "workshop_flat_roof_weaver": [Vector2(3.6, 0)], "workshop_flat_roof_basket": [Vector2(3.6, 0)], "workshop_flat_roof_wood": [Vector2(3.6, 0)], "workshop_flat_roof_potter": [Vector2(3.6, 0)],
	"shack_lean": [Vector2(-0.5, 1.9)], "shack_tent": [Vector2(0, 2.4)], "shack_boards": [Vector2(0.6, 2.1)], "pit_house": [Vector2(0, 4.2)], "pit_house_patched": [Vector2(0, 3.9)],
	"smokehouse": [Vector2(0, 2.7)], "butcher_shed": [Vector2(0, 3.2)]}
## Open porches whose model brings its own earth floor, 2 cm up: the ground covers it, so the two don't break through each other.
const PORCHES := {"house_mid_corner": Rect2(0.85, 0.51, 2.61, 2.2), "house_mid_hood": Rect2(0.53, 2.98, 1.44, 1.14)}
const BED_HALF := 3.0 ## the Common ring's river bed, metres to either side
const WORN := {"Stall": 3.0, "Shrine": 2.8, "Gate": 3.2, "Ramp": 2.2, "Landing": 1.4, "Bridge": 3.4, "Crate": 1.1, "Well": 3.2, "FiringMound": 2.0, "FirePit": 2.4, "PigPen": 5.0, "HookPost": 2.6, "RopeTree": 2.6} ## bare round these, metres

var _pixel := 0.25
var _mud := 0.42 ## how wet the middle of a path is
var _rect: Rect2
var _size: Vector2i
var _layers: Array[PackedFloat32Array] = [] ## trodden, wet, sand, worn down (metres), dripped out (metres), ditch (metres)
var _noise := FastNoiseLite.new()
var _errors := SmokeErrorCounter.new()


func _initialize() -> void:
	OS.add_logger(_errors)
	_run.call_deferred()


## A script error ends _run() before it can quit, so it is caught here: the step has to stop and say so.
func _process(_delta: float) -> bool:
	if _errors.errors > 0:
		printerr("GROUND FAILED: ", _errors.first_error)
		quit(1)
	return false


func _run() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var level: String = args[0] if args.size() > 0 else "city_common"
	if not LEVELS.has(level):
		printerr("unknown level '%s' (have %s)" % [level, LEVELS.keys()])
		quit(1)
		return
	_pixel = LEVELS[level][1]
	var gp := (load("res://scenes/levels/%s/%s_Gameplay.tscn" % [level, LEVELS[level][0]]) as PackedScene).instantiate() as Node3D
	root.add_child(gp)
	await process_frame
	_noise.seed = 7
	_noise.frequency = 0.35
	var bodies: Array[Node] = gp.find_children("*", "StaticBody3D", true, false)
	for body: Node in bodies:
		if (body.name as String).begins_with("Floor_"):
			var mesh := body.get_node("Mesh") as MeshInstance3D
			var box: AABB = mesh.global_transform * mesh.get_aabb()
			var flat := Rect2(box.position.x, box.position.z, box.size.x, box.size.z)
			_rect = flat if _rect.size == Vector2.ZERO else _rect.merge(flat)
	_rect = _rect.grow(1.0)
	_size = Vector2i((_rect.size / _pixel).ceil())
	_rect.size = Vector2(_size) * _pixel
	for i: int in 6:
		var layer := PackedFloat32Array()
		layer.resize(_size.x * _size.y)
		if i == 0:
			layer.fill(LEVELS[level][4])
		_layers.append(layer)

	_mud = 0.58 if LEVELS[level][5] else 0.42
	var loops: Array[PackedVector2Array] = []
	var walks: Array[Node] = gp.get_node("Patrols").get_children()
	if gp.has_node("People"):
		walks += gp.get_node("People").get_children().filter(func(n: Node) -> bool: return String(n.name).begins_with("Walk_"))
	for loop: Node in walks:
		var line := PackedVector2Array()
		var out := PackedVector2Array() # the way back wears no trough: two side by side look like wheel ruts
		for point: Node3D in loop.get_children():
			line.append(_flat(point.global_position))
			if not (point.name as String).begins_with("Return_"):
				out.append(line[-1])
		line.append(line[0])
		loops.append(line)
		if LEVELS[level][5]: # a wide worn street with the track most feet take wandering down it
			_path(line, 1.3, 2.2, 0.62, 0.0)
			_stamp(3, out, 1.3, 2.2, 0.25)
			_path(_wander(out), 0.35, 0.45, 1.0, 0.30)
		else:
			_path(line, 0.9, 1.5, 1.0, 0.0)
	for outline_node: NavigationObstacle3D in gp.get_node("NavSource/BlockerFootprints").get_children():
		_drip(outline_node)
	if LEVELS[level][5]: # potholes: rain stands in them
		var rng := RandomNumberGenerator.new()
		rng.seed = 1229
		var wedge_east: Transform3D = (gp.get_node("NavSource/WedgeEast") as Node3D).global_transform
		var streets: Array = loops + [[_flat(wedge_east * Vector3(10, 0, 126)), _flat(wedge_east * Vector3(10, 0, 155))], [_flat(wedge_east * Vector3(8, 0, 141)), _flat(wedge_east * Vector3(-14, 0, 133))]]
		for street: Array in streets:
			for i: int in street.size() - 1:
				var t: float = rng.randf_range(1.0, 5.0)
				while t < (street[i] as Vector2).distance_to(street[i + 1]):
					var hole: Vector2 = (street[i] as Vector2).move_toward(street[i + 1], t) + Vector2.from_angle(rng.randf() * TAU) * rng.randf_range(0.2, 1.3)
					var stretch: Vector2 = Vector2.from_angle(rng.randf() * TAU) * rng.randf_range(0.1, 0.6)
					_stamp(3, [hole - stretch, hole + stretch], 0.25, 0.75, rng.randf_range(0.05, 0.10), true)
					_stamp(1, [hole - stretch, hole + stretch], 0.5, 1.2, 0.8)
					t += rng.randf_range(3.5, 7.0)
	if LEVELS[level][5]: # mud that never dries: under the roof across the gap, and where the porch narrows the market
		var east: Transform3D = (gp.get_node("NavSource/WedgeEast") as Node3D).global_transform
		_stamp(1, [_flat(east * Vector3(6.4, 0, 140.8)), _flat(east * Vector3(1.0, 0, 140.6))], 0.5, 1.4, 0.7)
		_stamp(1, [_flat(east * Vector3(9.2, 0, 152.5)), _flat(east * Vector3(9.9, 0, 147.0))], 0.3, 1.0, 0.55)
	var map: RID = _level_map(gp) if LEVELS[level][5] else (gp.get_node("Navigation") as ZoneNavigation).human_map()
	await _until_ready(map)
	var paths := 0
	for body: Node in bodies:
		var at := body as Node3D
		for word: String in WORN:
			if (body.name as String).contains(word):
				_path([_flat(at.global_position), _flat(at.global_position)], WORN[word] * 0.6, WORN[word] * 0.6, 0.9, 0.0 if word == "Crate" else 0.12)
				if word == "PigPen":
					_stamp(1, [_flat(at.global_position), _flat(at.global_position)], 3.2, 2.5, 0.8)
		var doors: Array = DOORS.get(body.scene_file_path.get_file().get_basename(), [])
		for i: int in doors.size():
			var door: Vector3 = at.global_transform * Vector3(doors[i].x, 0.0, doors[i].y)
			_path([_flat(door), _flat(door)], 0.7, 0.9, 0.9, 0.0)
			if i == 0:
				paths += _way(map, door, loops, 0.25, 0.7, 0.8, 0.12)
		if ((body.name as String).contains("Gate") and not (body.name as String).contains("WaterGate")) or body.scene_file_path.contains("market_stall"): # where the crowd goes
			paths += _way(map, at.global_transform * Vector3(0, 0, 3.0), loops, 1.1, 1.8, 1.0, 0.24)
	for body: Node in bodies:
		if (body.name as String).begins_with("Floor_RiverBed") or (body.name as String).begins_with("Floor_DitchBed"):
			var river: bool = (body.name as String).contains("River")
			var mesh := body.get_node("Mesh") as MeshInstance3D
			var half: Vector3 = mesh.get_aabb().size / 2.0
			if LEVELS[level][5]: # its mesh runs on under the banks
				half.x = BED_HALF
			var along: Vector3 = Vector3(half.x, 0, 0) if half.x > half.z else Vector3(0, 0, half.z)
			var across: Vector3 = Vector3(half.x, 0, half.z) - along
			for side: float in [-1.0, 1.0]:
				var edge: Vector3 = mesh.get_aabb().get_center() + across * side
				var line: Array = [_flat(mesh.global_transform * (edge - along)), _flat(mesh.global_transform * (edge + along))]
				if river: # floods leave sand; the ditch only seeps
					_stamp(2, line, 0.5, 2.6, 0.85 if LEVELS[level][5] else 0.42) # on flat ground a full strip reads as a painted border
				_stamp(1, line, 0.2, 2.2, 0.75 if LEVELS[level][5] else 0.45) # any wetter and the flat ground gets a white rim of puddles
	if LEVELS[level][5]:
		for region: RID in NavigationServer3D.map_get_regions(map):
			NavigationServer3D.free_rid(region)
		NavigationServer3D.free_rid(map)
	var ground: Shape = _shape(gp) if LEVELS[level][5] else null
	gp.free()
	var ok: bool = _errors.errors == 0 and _write(level, paths, ground)
	if ok and ground != null:
		ok = _build_floors(level, ground)
	quit(0 if ok and _errors.errors == 0 else 1)


## What stands on the ground holds it level; the paths wear it down; rain fills the dips that leaves.
func _shape(gp: Node3D) -> Shape:
	var ground := Shape.new(_rect, _pixel, _size)
	var solid: Array[StaticBody3D] = NavmeshBuilder.find_blocker_bodies(gp.get_node("Blockers"))
	for body: StaticBody3D in solid:
		var stand: Dictionary = NavmeshBuilder.footprint(gp, body)
		if stand.is_empty() or float(stand["bottom"]) > 0.4: # the fences on top of the inner bank
			continue
		var kind: String = body.scene_file_path.get_file().get_basename()
		if kind.begins_with("house"): # poor houses let their banks slump, each to its own height
			ground.building(stand["outline"] as PackedVector2Array, 0.18 if kind.begins_with("house_mid") else 0.12 + 0.06 * ground.noise(_flat(body.global_position), 3.0))
		elif kind == "storehouse":
			ground.building(stand["outline"] as PackedVector2Array, 0.0)
		elif kind != "lantern_post": # those go down onto the ground instead: _build_floors
			ground.keep_level(stand["outline"] as PackedVector2Array, 0.15, 2.2 if kind == "crate_1m" or kind.begins_with("market_stall") else 1.1)
	for body: StaticBody3D in gp.get_node("NavSource").find_children("*", "StaticBody3D", true, false):
		var stand: Dictionary = {} if (body.name as String).begins_with("Floor_") else NavmeshBuilder.footprint(gp, body)
		if not stand.is_empty() and float(stand["bottom"]) < 0.4 and float(stand["top"]) > -0.4:
			ground.keep_level(stand["outline"] as PackedVector2Array, 0.3, 1.6)
	for rest: Marker3D in gp.get_node("NavSource").find_children("SpawnPoint", "Marker3D", true, false): # she wakes standing on it
		ground.keep_level(PackedVector2Array([_flat(rest.global_position)]), 0.5, 1.8, false)
	for run: Array in Shape.DITCHES:
		var wedge: Transform3D = (gp.get_node("NavSource/Wedge" + run[0]) as Node3D).global_transform
		var line: Array = run.slice(1).map(func(p: Vector2) -> Vector2: return _flat(wedge * Vector3(p.x, 0.0, p.y)))
		_stamp(5, line, 0.2, 0.75, 0.32)
		_stamp(1, line, 0.3, 0.7, 0.85)
	ground.sink = _layers[3]
	ground.ditch = _layers[5]
	ground.shape(_layers[0])
	for run: Array in Shape.DITCHES:
		var wedge: Transform3D = (gp.get_node("NavSource/Wedge" + run[0]) as Node3D).global_transform
		for k: int in range(1, run.size() - 1):
			for t: int in ceili((run[k] as Vector2).distance_to(run[k + 1])):
				var on: Vector2 = (run[k] as Vector2).move_toward(run[k + 1], t)
				if ground.wall_at(_flat(wedge * Vector3(on.x, 0.0, on.y))) < 0.8:
					push_error("the %s ditch runs into a building at %s: move it in shape_ground.gd" % [run[0], on])
	var into: Dictionary[String, Transform3D] = {}
	for label: String in ["East", "West"]:
		into[label] = (gp.get_node("NavSource/Wedge" + label) as Node3D).global_transform.affine_inverse()
	var water: PackedFloat32Array = ground.water(func(p: Vector2) -> bool: # where she can see it, and not where it would run off into the river
		for label: String in into:
			var q: Vector3 = into[label] * Vector3(p.x, 0.0, p.y)
			if q.z > 91.5 and q.z < 158.5 and absf(q.x) < tan(deg_to_rad(15.0)) * q.z - 1.0 and (label == "East" or absf(q.x) > BED_HALF + Shape.LIP + 1.5):
				return true
		return false)
	for i: int in water.size():
		ground.height[i] -= _layers[4][i] * (1.0 - 0.7 * _layers[0][i]) * ground.free[i] # feet fill the gully in front of a door
		_layers[1][i] = maxf(minf(_layers[1][i], 0.9), water[i]) # 1 and over is standing water
		var p: Vector2 = _rect.position + Vector2(i % _size.x, floori(float(i) / _size.x)) * _pixel
		_layers[2][i] *= 0.75 * smoothstep(0.05, 0.4, ground.noise(p, 6.0, 200.0)) * ground.free[i] # the last flood left sand here and there, none on trodden bridge ends
		_layers[2][i] -= ground.touch[i] # below 0 = shade where something stands on the ground
	for body: StaticBody3D in solid:
		var porch: Rect2 = PORCHES.get(body.scene_file_path.get_file().get_basename(), Rect2())
		if porch.has_area():
			var outline := PackedVector2Array()
			for corner: Vector2 in [porch.position, Vector2(porch.end.x, porch.position.y), porch.end, Vector2(porch.position.x, porch.end.y)]:
				outline.append(_flat(body.global_transform * Vector3(corner.x, 0.0, corner.y)))
			ground.cover(outline, 0.05)
	return ground


func _build_floors(level: String, ground: Shape) -> bool:
	var path: String = "res://scenes/levels/%s/%s_Gameplay.tscn" % [level, LEVELS[level][0]]
	var gp := (load(path) as PackedScene).instantiate(PackedScene.GEN_EDIT_STATE_MAIN) as Node3D
	var out: String = "res://scenes/levels/%s/ground/" % level
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out))
	var east := gp.get_node("NavSource/WedgeEast") as Node3D
	var west := gp.get_node("NavSource/WedgeWest") as Node3D
	var mat := load("res://scenes/levels/%s/MAT_%s_ground.tres" % [level, level]) as Material
	var rows := Vector2(90.0, 160.0)
	var low: Callable = func(r: float) -> float: return -tan(deg_to_rad(15.0)) * r
	var high: Callable = func(r: float) -> float: return tan(deg_to_rad(15.0)) * r
	var error: Error = ground.build_floor(east.get_node("Floor_East") as StaticBody3D, east.transform, low, high, rows, 0, mat, out + "east")
	if error == OK:
		error = ground.build_floor(west.get_node("Floor_WestBank") as StaticBody3D, west.transform, low, func(_r: float) -> float: return -3.0, rows, 1, mat, out + "west_bank")
	if error == OK:
		error = ground.build_floor(west.get_node("Floor_MidBank") as StaticBody3D, west.transform, func(_r: float) -> float: return 3.0, high, rows, -1, mat, out + "mid_bank")
	var flat: Array[Rect2] = []
	for ramp: Node3D in west.get_children().filter(func(n: Node) -> bool: return (n.name as String).begins_with("RiverRamp")):
		var foot: Vector2 = _flat(ramp.position)
		flat.append(Rect2(foot, Vector2.ZERO).expand(_flat(ramp.transform * Vector3(0, 0, -6))).grow_individual(1, 0, 1, 0))
	flat.append(Rect2(_flat(west.transform.affine_inverse() * (gp.get_node("Markers/LowBed") as Node3D).position), Vector2.ZERO))
	flat.append(Rect2(-3.0, 97.8, 6.0, 4.4)) # headroom under the earth bridge
	if error == OK:
		error = ground.build_bed(west.get_node("Floor_RiverBed") as StaticBody3D, west.transform, rows, BED_HALF, flat, mat, out + "river_bed")
	for label: String in ["East", "West"]:
		var wedge := gp.get_node("Blockers/Wedge" + label) as Node3D
		var close: Array[Vector2] = [] # gates in the bank, and roofs and landings a step in front of it
		for thing: Node in wedge.get_children().filter(func(n: Node) -> bool: return (n.name as String).contains("Gate")) \
				+ gp.get_node("NavSource/Wedge" + label).get_children().filter(func(n: Node) -> bool: return n is StaticBody3D and not (n.name as String).begins_with("Floor_")):
			var span := Vector2(INF, -INF)
			for p: Vector2 in NavmeshBuilder.footprint(thing.get_parent(), thing as StaticBody3D).get("outline", PackedVector2Array()) as PackedVector2Array:
				if p.y < 91.4: # any nearer, and she would jam between it and the bank's foot
					span = Vector2(minf(span.x, p.x), maxf(span.y, p.x))
			if span.x < span.y:
				close.append(span)
				print("bank upright behind %s: %s" % [thing.name, span])
		if error == OK:
			error = ground.build_bank(wedge.get_node(label[0] + "_InnerBank") as StaticBody3D, wedge.transform, close, label == "West", mat, out + "inner_bank_" + label.to_lower())
	for post: StaticBody3D in NavmeshBuilder.find_blocker_bodies(gp.get_node("Blockers")):
		if post.scene_file_path.ends_with("lantern_post.tscn"):
			post.position.y = ground.at(_flat(NavmeshBuilder.to_root(gp, post).origin)) - 0.05
	for spot: Node3D in gp.get_node("Markers").get_children() + gp.get_node("Actors").get_children() + gp.get_node("Patrols").find_children("*", "Node3D", true, false).filter(func(n: Node) -> bool: return n.get_child_count() == 0):
		if absf(spot.position.y) < 0.6: # not the ones on roofs or in the river
			spot.position.y = ground.at(_flat(spot.position))
	for body: StaticBody3D in [east.get_node("Floor_East"), west.get_node("Floor_WestBank"), west.get_node("Floor_MidBank")]:
		_lower_base(body.get_node("BaseShape") as CollisionShape3D)
	var scene := PackedScene.new()
	var ok: bool = error == OK and scene.pack(gp) == OK and NavmeshBuilder._save(scene, path)
	gp.free()
	return ok


## The solid block under a floor: below the lowest dip, and behind the river bank's face.
func _lower_base(base: CollisionShape3D) -> void:
	var block := base.shape as ConvexPolygonShape3D
	var points: PackedVector3Array = block.points
	for i: int in points.size():
		if points[i].y > -3.0:
			points[i].y = Shape.BASE_TOP
		if absf(points[i].x) < 5.0:
			points[i].x = signf(points[i].x) * (3.2 + Shape.LIP)
	block.points = points


## A path along the navmesh to the nearest patrol loop. Returns 1 if there is one.
func _way(map: RID, from: Vector3, loops: Array[PackedVector2Array], core: float, fade: float, strength: float, deep: float) -> int:
	var line := PackedVector2Array()
	for step: Vector3 in NavigationServer3D.map_get_path(map, from, _nearest(_flat(from), loops), true):
		line.append(_flat(step))
	if line.size() < 2:
		return 0
	_path(line, core, fade, strength, deep)
	return 1


## The same line, swaying up to 0.4 m to either side.
func _wander(line: PackedVector2Array) -> PackedVector2Array:
	var out := PackedVector2Array()
	for i: int in line.size() - 1:
		var steps: int = maxi(1, ceili(line[i].distance_to(line[i + 1])))
		var side: Vector2 = (line[i + 1] - line[i]).normalized().orthogonal()
		for k: int in steps:
			var p: Vector2 = line[i].lerp(line[i + 1], float(k) / steps)
			out.append(p + side * clampf(_noise.get_noise_2dv(p * 0.55) * 0.9, -0.4, 0.4))
	out.append(line[-1])
	return out


func _flat(p: Vector3) -> Vector2:
	return Vector2(p.x, p.z)


func _nearest(p: Vector2, loops: Array[PackedVector2Array]) -> Vector3:
	var best := Vector2.INF
	for line: PackedVector2Array in loops:
		for i: int in line.size() - 1:
			var q: Vector2 = Geometry2D.get_closest_point_to_segment(p, line[i], line[i + 1])
			if q.distance_squared_to(p) < best.distance_squared_to(p):
				best = q
	return Vector3(best.x, 0.0, best.y)


## A map of the level as if its floors were flat. The saved navmesh lies on the ground these paths wore down, so using that one
## would move them a little every time.
func _level_map(gp: Node3D) -> RID:
	for body: Node in gp.get_node("NavSource").find_children("Floor_*", "StaticBody3D", true, false):
		var top := body.get_node("TopShape" if body.has_node("TopShape") else "Shape") as CollisionShape3D
		if top.shape is ConcavePolygonShape3D:
			var faces: PackedVector3Array = (top.shape as ConcavePolygonShape3D).get_faces()
			for i: int in faces.size():
				if (body.name as String).contains("Bed"):
					faces[i].y = Shape.BED
				elif faces[i].y > -0.7:
					faces[i].y = 0.0
			var level := ConcavePolygonShape3D.new()
			level.set_faces(faces)
			top.shape = level
	var nav := gp.get_node("Navigation") as ZoneNavigation
	var mesh := NavigationMesh.new()
	nav.config.apply_to(mesh, false, nav.human_region.navigation_mesh.geometry_source_group_name)
	var source := NavigationMeshSourceGeometryData3D.new()
	NavigationServer3D.parse_source_geometry_data(mesh, source, nav.human_region)
	NavigationServer3D.bake_from_source_geometry_data(mesh, source)
	var map: RID = NavigationServer3D.map_create()
	NavigationServer3D.map_set_cell_size(map, nav.config.cell_size)
	NavigationServer3D.map_set_cell_height(map, nav.config.cell_height)
	NavigationServer3D.map_set_active(map, true)
	var region: RID = NavigationServer3D.region_create()
	NavigationServer3D.region_set_navigation_mesh(region, mesh)
	NavigationServer3D.region_set_map(region, map)
	return map


func _until_ready(map: RID) -> void:
	for i: int in 120: # until the regions are on it
		if NavigationServer3D.map_get_iteration_id(map) > 0 and NavigationServer3D.map_get_closest_point_owner(map, Vector3.ZERO).is_valid():
			return
		await physics_frame


## A worn line: fully trodden to `core` metres either side, fading over `fade` more, and up to `deep` metres lower than the
## ground beside it. Rain stands in the middle of it.
func _path(line: Array, core: float, fade: float, strength: float, deep: float) -> void:
	if deep > 0.0:
		_stamp(3, line, core, fade, deep)
	_stamp(0, line, core, fade, strength)
	_stamp(1, line, core * 0.4, core + fade * 0.4, _mud * strength)


func _stamp(layer: int, line: Array, core: float, fade: float, strength: float, deeper: bool = false) -> void:
	for i: int in line.size() - 1:
		var a: Vector2 = line[i]
		var b: Vector2 = line[i + 1]
		var box: Rect2 = Rect2(a, Vector2.ZERO).expand(b).grow(core + fade + 0.5)
		_each(box, func(p: Vector2, index: int) -> void:
			var d: float = p.distance_to(Geometry2D.get_closest_point_to_segment(p, a, b)) + _noise.get_noise_2dv(p) * minf(0.5, fade * 0.6)
			var here: float = strength * (1.0 - smoothstep(core, core + fade, d))
			_layers[layer][index] = _layers[layer][index] + here if deeper else maxf(_layers[layer][index], here))


## Under the eaves: a wet line where the thatch drips, and nobody walks against the wall.
func _drip(obstacle: NavigationObstacle3D) -> void:
	var outline := PackedVector2Array()
	for v: Vector3 in obstacle.vertices:
		outline.append(_flat(obstacle.global_transform * v))
	var box := Rect2(outline[0], Vector2.ZERO)
	for p: Vector2 in outline:
		box = box.expand(p)
	if box.get_area() < 9.0: # fences, posts and trees don't drip
		return
	_each(box.grow(3.5), func(p: Vector2, index: int) -> void:
		var d := INF
		for i: int in outline.size():
			d = minf(d, p.distance_to(Geometry2D.get_closest_point_to_segment(p, outline[i], outline[(i + 1) % outline.size()])))
		d += _noise.get_noise_2dv(p * 1.7) * 0.2
		_layers[0][index] = maxf(_layers[0][index], 0.4 * (1.0 - smoothstep(1.0, 3.5, d)))
		_layers[4][index] = maxf(_layers[4][index], 0.03 * (1.0 - smoothstep(0.08, 0.40, absf(d - 0.62))))
		_layers[1][index] = maxf(_layers[1][index], clampf(0.36 + _noise.get_noise_2dv(p * 0.6) * 0.75, 0.1, 0.62) * (1.0 - smoothstep(0.10, 0.34, absf(d - 0.55)))))


func _each(box: Rect2, paint: Callable) -> void:
	var from: Vector2i = Vector2i(((box.position - _rect.position) / _pixel).floor()).clamp(Vector2i.ZERO, _size)
	var to: Vector2i = Vector2i(((box.end - _rect.position) / _pixel).ceil()).clamp(Vector2i.ZERO, _size)
	for y: int in range(from.y, to.y):
		for x: int in range(from.x, to.x):
			paint.call(_rect.position + (Vector2(x, y) + Vector2(0.5, 0.5)) * _pixel, y * _size.x + x)


func _write(level: String, paths: int, ground: Shape) -> bool:
	var channels: int = 3 if ground == null else 4
	var data := PackedFloat32Array()
	data.resize(_size.x * _size.y * channels)
	var total := Vector3.ZERO
	for i: int in _size.x * _size.y:
		for c: int in 3:
			data[i * channels + c] = _layers[c][i]
			total[c] += maxf(_layers[c][i], 0.0) / (_size.x * _size.y)
		if ground != null:
			data[i * channels + 3] = ground.height[i]
	var image := Image.create_from_data(_size.x, _size.y, false, Image.FORMAT_RGBF if ground == null else Image.FORMAT_RGBAF, data.to_byte_array())
	image.convert(Image.FORMAT_RGB8 if ground == null else Image.FORMAT_RGBAH)
	image.generate_mipmaps()
	var folder: String = "res://scenes/levels/%s/" % level
	var mask_path: String = folder + level + "_ground.res"
	var mask := ImageTexture.create_from_image(image)
	var error: Error = ResourceSaver.save(mask, mask_path, ResourceSaver.FLAG_COMPRESS)
	mask.take_over_path(mask_path)
	var mats: Dictionary = LEVELS[level][3]
	for label: String in mats:
		var mat := (load("res://scenes/world/scenery/MAT_scenery_ground.tres") as ShaderMaterial).duplicate() as ShaderMaterial
		mat.set_shader_parameter("mask_tex", mask)
		mat.set_shader_parameter("mask_rect", Vector4(_rect.position.x, _rect.position.y, _rect.size.x, _rect.size.y))
		if LEVELS[level][2] != 0.0:
			mat.set_shader_parameter("ground_y", LEVELS[level][2])
		for parameter: String in mats[label]:
			mat.set_shader_parameter(parameter, mats[label][parameter])
		if error == OK:
			error = ResourceSaver.save(mat, folder + label + ".tres")
	var ok: bool = error == OK and paths > 0 and total.x > 0.02 and total.z > 0.002
	print("SCENERY %s %s: %d x %d px, %d door paths, trodden %.2f wet %.2f sand %.2f" % ["wrote" if ok else "FAILED (nothing after the mask was built):", mask_path, _size.x, _size.y, paths, total.x, total.y, total.z])
	return ok
