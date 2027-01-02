extends SceneTree
## Turns the Outer ring into camps (docs/design/city/OUTER_RING_CAMPS.md). It takes out most shacks, half the pit houses and the last whole
## houses, then finds room for ruins, camps, stalls and defences: clear of every lane, loop, marker and hiding place, and of each other.
## Same seed, same town. Everything it puts in is called Camp_*, so it can run again. Run build_outer.sh, not only this.
## godot --headless --path . --script res://scenes/world/city/_build/layout_outer.gd

const LEVEL := "res://scenes/levels/city_outer/CityOuter_Gameplay.tscn"
const WEDGES := {"BreachEast": 45.0, "BreachWest": 15.0, "KillingEast": -15.0, "KillingWest": -45.0}
const GROUND := -2.0
## Of each kind already there, every n-th stays (0 = none).
const KEEP := {"ShackLean": 5, "ShackBoards": 4, "ShackTent": 0, "PitHouse": 3, "PitHousePatched": 3, "ScrapHeap": 2, "Windbreak": 2, "HouseSmallOld": 0, "Storehouse": 0}
const DROP: Array[String] = ["KE_Windbreak_00"] ## in the corner by the ditch: the navmesh has a sliver under it
const LANES: Array[Array] = [
	["Arrival", "LaneEast", "LaneMid", "Forecourt", "PassageBreach", "PassageKilling", "ButchersYard", "LaneKilling", "SlagLane", "ForgeGate"],
	["Arrival", "ScrapYard", "DitchTop"], ["HidesRamp", "Hides", "PlankEast", "PensLane", "HomesLane"], ["RiverOut", "LaneKilling", "HomesLane"],
	["ShrineFront", "Forecourt"], ["ShrineFront", "ShortcutNearSide"], ["ButchersYard", "Hides", "ShortcutFarSide"]]
## At the gap: [piece, u, r, turn] in BreachEast. Front (+z) faces the gap and the dark beyond it.
const GAP := [
	["lookout", -14.0, 232.0, 0], ["lookout", 21.0, 214.0, 20],
	["stake_row", -9.5, 236.3, 12], ["stake_row", 13.5, 236.3, -12], ["stake_row", 18.2, 236.5, 4], ["stake_row", -14.4, 236.7, 0], ["stake_row", -19.3, 236.2, -6], ["stake_row", 23.2, 235.9, -8],
	["stake_row", -11.0, 222.0, 20], ["stake_row", 14.5, 219.5, -18], ["stake_row", -17.0, 219.0, 30], ["stake_row", 20.0, 207.0, -30],
	["fire_trench", -10.5, 218.5, 15], ["fire_trench", 11.5, 214.5, -12], ["fire_trench", -16.0, 214.5, 24], ["fire_trench", 27.0, 223.0, -20],
	["alarm_rope", -18.5, 224.5, 16], ["alarm_rope", 20.5, 224.8, -12], ["alarm_rope", -26.0, 229.0, 8], ["alarm_rope", 31.0, 230.0, -8],
	["hiding_pit", -22.0, 216.0, 40], ["hiding_pit", 24.0, 216.5, -30], ["hiding_pit", -14.0, 208.0, 10], ["hiding_pit", 30.0, 212.0, 60],
	["tent_torn", -24.0, 221.5, 10], ["tent_torn", 30.0, 219.0, -25], ["tent_torn", -13.0, 203.0, -8], ["tent_torn", 15.0, 207.0, 14], ["tent_torn", 34.0, 225.0, -40],
]
## Cut into open ground, walked over: [u, r, turn] in BreachEast.
const SCARS := [[3.0, 233.0, 6], [5.5, 224.5, -14], [-1.5, 216.0, 22], [8.0, 205.0, -30], [-6.0, 228.0, 40]]
const TENTS: Array[String] = ["tent_ridge", "tent_lean", "tent_round", "tent_ridge", "tent_lean"]
const RUINS: Array[String] = ["ruin_corner", "ruin_gable", "ruin_front", "ruin_corner", "ruin_front", "ruin_gable"]
const STALLS: Array[String] = ["camp_stall_food", "camp_stall_pots", "camp_stall_salt", "camp_stall_cloth", "camp_stall_scrap"]
## Names as in STALLS; where the lanes meet.
const MARKET := {"BreachWest": "Forecourt", "BreachEast": "LaneEast", "KillingWest": "LaneKilling"}

var _gp: Node3D
var _rng := RandomNumberGenerator.new()
var _taken: Array[PackedVector2Array] = []
var _floors: Array[PackedVector2Array] = []
var _ways: Array[PackedVector2Array] = [] ## people walk here
var _sizes: Dictionary[String, Rect2] = {}
var _count: Dictionary[String, int] = {}
var _fires: Array[Vector2] = []


func _initialize() -> void:
	var errors := SmokeErrorCounter.new()
	OS.add_logger(errors)
	_rng.seed = 2701
	_gp = (load(LEVEL) as PackedScene).instantiate(PackedScene.GEN_EDIT_STATE_MAIN) as Node3D
	_models()
	_clear_out()
	_read()
	for at: Array in GAP:
		var found := false
		for k: int in 60: # where the table says, or as near to it as there is room
			found = _put(at[0], "BreachEast", Vector2(at[1], at[2]) + Vector2.from_angle(2.4 * k) * 0.11 * k, at[3], 0.2, 0.9)
			if found:
				break
		if not found:
			print("  no room at the gap for %s %s" % [at[0], at])
	for at: Array in SCARS:
		_add("claw_scar", "BreachEast", Vector2(at[0], at[1]), at[2])
	for side: String in MARKET:
		_market(side, _marker(MARKET[side]))
	for side: String in WEDGES:
		_street(side)
	for side: String in WEDGES:
		_beside(side, "cattle_hold", 2 if side != "KillingEast" else 1, Vector2(175.0, 222.0))
		_camps(side)
		_beside(side, "grave_mounds", 2, Vector2(184.0, 224.0))
		_beside(side, "tent_torn", 1, Vector2(195.0, 222.0))
		_beside(side, "hiding_pit", 2, Vector2(178.0, 222.0))
		_beside(side, "bandage_line", 2, Vector2(170.0, 218.0))
		_beside(side, "camp_sledge", 3, Vector2(168.0, 222.0))
	var packed := PackedScene.new()
	var ok: bool = errors.errors == 0 and packed.pack(_gp) == OK and ResourceSaver.save(packed, LEVEL) == OK
	print("LAYOUT %s: %s" % ["wrote" if ok else "FAILED, nothing written: " + errors.first_error, _count])
	_gp.free()
	quit(0 if ok else 1)


## The level's own plain boxes, and the model each gets instead: [body, model, its middle from the body's, turn, size].
const MODELS := [
	["Blockers/KillingEast/WaterGate_Market", "water_gate", Vector3(0, -0.25, 0), 0.0, Vector3.ONE], ["Blockers/KillingEast/WaterGate_City", "water_gate", Vector3(0, -0.25, 0), 180.0, Vector3.ONE],
	["NavSource/BreachWest/DitchLanding_Breach", "roof_plank_2m", Vector3(0, 0.1, 0), 0.0, Vector3(0.75, 1, 1)], ["NavSource/KillingEast/DitchLanding_Hides", "roof_plank_2m", Vector3(0, 0.1, 0), 0.0, Vector3(0.75, 1, 1)],
	["NavSource/KillingEast/RiverLanding_WestBank", "roof_plank_2m", Vector3(0, 0.1, 0), 0.0, Vector3(1, 1, 0.75)],
]


func _models() -> void:
	for row: Array in MODELS:
		var body: Node = _gp.get_node(row[0])
		var box: Node = body.get_node_or_null("Mesh")
		if box == null:
			continue # has its model
		body.remove_child(box)
		box.free()
		var model := (load("res://scenes/world/city/models/SM_%s.glb" % row[1]) as PackedScene).instantiate() as Node3D
		model.name = "Model"
		model.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(row[3])).scaled(row[4]), row[2])
		body.add_child(model)
		model.owner = _gp


func _clear_out() -> void:
	for side: String in WEDGES:
		for old: Node in _buildings(side).get_children():
			var words: PackedStringArray = String(old.name).split("_")
			var nth: int = KEEP.get(words[1], 1) if words.size() > 2 else 1
			if words[0] == "Camp" or DROP.has(String(old.name)) or nth == 0 or nth > 1 and words[2].to_int() % nth != 0:
				old.get_parent().remove_child(old)
				old.free()


func _read() -> void:
	var standing: Dictionary[String, bool] = {}
	for body: Node in _gp.get_node("Blockers").find_children("*", "StaticBody3D", true, false):
		standing[String(body.name)] = true
	for outline: NavigationObstacle3D in _gp.get_node("NavSource/BlockerFootprints").get_children():
		if standing.has(String(outline.name)) or not String(outline.name).begins_with("Camp_") and not _was_building(String(outline.name)):
			_taken.append(_flat(_place(outline), outline.vertices))
	for body: Node in _gp.get_node("NavSource").find_children("Floor_*", "StaticBody3D", true, false):
		var top := body.get_node_or_null("TopShape") as CollisionShape3D
		if top != null:
			var points := PackedVector3Array()
			for v: Vector3 in (top.shape as ConvexPolygonShape3D).points:
				if absf((_place(top) * v).y - GROUND) < 0.05:
					points.append(v)
			if points.size() > 2:
				_floors.append(Geometry2D.convex_hull(_flat(_place(top), points)))
	for loop: Node in _gp.get_node("Patrols").get_children() + _gp.get_node("People").get_children():
		if loop.get_child_count() > 1 and (loop.get_parent().name == &"Patrols" or String(loop.name).begins_with("Walk_")):
			var line := PackedVector2Array()
			for point: Node3D in loop.get_children():
				line.append(_xz(_place(point).origin))
			line.append(line[0])
			_ways.append(line)
		else:
			_taken.append(_disc(_xz(_place(loop).origin), 1.2))
	for lane: Array in LANES:
		var line := PackedVector2Array()
		for stop: String in lane:
			line.append(_marker(stop))
		_ways.append(line)
	for marker: Node3D in _gp.get_node("Markers").get_children():
		_taken.append(_disc(_xz(_place(marker).origin), 2.2))
	for actor: Node3D in _gp.get_node("Actors").get_children():
		_taken.append(_disc(_xz(_place(actor).origin), 5.5 if String(actor.name).begins_with("Monster") else 3.0))
	_taken.append(_disc(_xz(_place(_gp.get_node("NavSource/BreachWest/Shrine")).origin), 4.5))
	for hide: Node in _gp.get_node("Stealth").find_children("HideSpot_*", "Area3D", true, false):
		var shape := hide.get_node("Shape") as CollisionShape3D
		var half: Vector3 = (shape.shape as BoxShape3D).size * 0.5
		_taken.append(_flat(_place(shape), PackedVector3Array([Vector3(-half.x, 0, -half.z), Vector3(half.x, 0, -half.z), Vector3(half.x, 0, half.z), Vector3(-half.x, 0, half.z)])))
	# The monster's way: wide, and nothing with a collision on it.
	for leg: Array in [["Den", "Gap"], ["Gap", "ScrapYard"]]:
		_taken.append(Geometry2D.offset_polyline(PackedVector2Array([_marker(leg[0]), _marker(leg[1])]), 3.4)[0])
	_taken.append(Geometry2D.offset_polyline(PackedVector2Array([_marker("Gap"), _xz(_place(_gp.get_node("Actors/Monster01")).origin)]), 3.4)[0])


func _was_building(label: String) -> bool:
	return label.length() > 3 and label.substr(0, 3) in ["BE_", "BW_", "KE_", "KW_"]


## Ruined houses side by side along the Common ring's wall: the lost street.
func _street(side: String) -> void:
	var u := -40.0
	var n := 0
	while u < 40.0:
		var placed := false
		for r: float in [165.4, 166.4, 167.4]:
			if _put(RUINS[n % RUINS.size()], side, Vector2(u, r), _rng.randf_range(-7, 7), 0.9, 1.1):
				placed = true
				break
		n += 1 if placed else 0
		u += 7.0 if placed else 0.7


## Tents round one fire, their openings towards it.
func _camps(side: String) -> void:
	var spots: Array[Vector2] = []
	for i: int in 900:
		spots.append(Vector2(_rng.randf_range(-58, 58), _rng.randf_range(172, 223)))
	for at: Vector2 in spots:
		var here: Vector2 = _world(side, at)
		if absf(at.x) > at.y * tan(deg_to_rad(15.0)) or _fires.any(func(f: Vector2) -> bool: return f.distance_to(here) < 13.0) or here.distance_to(_world("BreachEast", Vector2(2, 240))) < 30.0 or not _free("camp_fire", side, at, 0, 1.6, 1.2):
			continue
		var tents: Array[Array] = []
		var mark: int = _taken.size()
		var first: float = _rng.randf_range(0, 72)
		for k: int in 5:
			var kind: String = TENTS[(k + _fires.size()) % TENTS.size()]
			for shift: float in [0.0, 14.0, -14.0]:
				var turn: float = first + 72.0 * k + shift
				var spot: Vector2 = at + Vector2(0, 1).rotated(deg_to_rad(turn)) * _rng.randf_range(4.1, 4.7)
				var face: float = rad_to_deg(atan2(at.x - spot.x, at.y - spot.y))
				if _free(kind, side, spot, face, 0.35, 1.0):
					_taken.append(_outline(kind, side, spot, face))
					tents.append([kind, spot, face])
					break
		_taken.resize(mark)
		if tents.size() < 3:
			continue
		_put("camp_fire", side, at, _rng.randf_range(0, 90), 0.0, 0.0)
		_fires.append(here)
		for tent: Array in tents:
			_add(tent[0], side, tent[1], tent[2])


func _market(side: String, middle: Vector2) -> void:
	var left: int = 5 if side == "BreachWest" else 3
	var inward := Transform2D(-deg_to_rad(WEDGES[side]), Vector2.ZERO).affine_inverse()
	for ring: float in [3.4, 4.2, 5.2, 6.4, 7.8, 9.2, 11.0, 13.0]:
		for k: int in 24:
			if left == 0:
				return
			var spot: Vector2 = inward * (middle + Vector2.from_angle(TAU * k / 24.0 + ring) * ring)
			var to: Vector2 = inward * middle - spot
			if _put(STALLS[left - 1], side, spot, rad_to_deg(atan2(to.x, to.y)), 0.5, 1.1):
				left -= 1


func _beside(side: String, piece: String, many: int, span: Vector2) -> void:
	for i: int in 500:
		if many == 0:
			return
		var at := Vector2(_rng.randf_range(-56, 56), _rng.randf_range(span.x, span.y))
		if absf(at.x) < at.y * tan(deg_to_rad(15.0)) and _put(piece, side, at, _rng.randf_range(-180, 180), 0.5, 1.1):
			many -= 1


func _put(piece: String, side: String, at: Vector2, turn: float, gap: float, lane: float) -> bool:
	if not _free(piece, side, at, turn, gap, lane):
		return false
	_add(piece, side, at, turn)
	return true


func _free(piece: String, side: String, at: Vector2, turn: float, gap: float, lane: float) -> bool:
	var body: PackedVector2Array = _outline(piece, side, at, turn)
	for corner: Vector2 in body:
		if not _floors.any(func(f: PackedVector2Array) -> bool: return Geometry2D.is_point_in_polygon(corner, f)):
			return false
	var wide: PackedVector2Array = Geometry2D.offset_polygon(body, maxf(gap, 0.01))[0]
	if _taken.any(func(other: PackedVector2Array) -> bool: return not Geometry2D.intersect_polygons(wide, other).is_empty()):
		return false
	var beside: PackedVector2Array = Geometry2D.offset_polygon(body, maxf(lane, 0.01))[0]
	return not _ways.any(func(way: PackedVector2Array) -> bool: return not Geometry2D.intersect_polyline_with_polygon(way, beside).is_empty())


func _add(piece: String, side: String, at: Vector2, turn: float) -> void:
	var body := (load("res://scenes/world/city/%s.tscn" % piece) as PackedScene).instantiate(PackedScene.GEN_EDIT_STATE_INSTANCE) as Node3D
	var n: int = _count.get(piece, 0)
	_count[piece] = n + 1
	body.name = "Camp_%s_%02d" % [piece.to_pascal_case(), n]
	body.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(turn)), Vector3(at.x, GROUND, at.y))
	_buildings(side).add_child(body)
	body.owner = _gp
	if piece != "claw_scar":
		_taken.append(_outline(piece, side, at, turn))


func _outline(piece: String, side: String, at: Vector2, turn: float) -> PackedVector2Array:
	if not _sizes.has(piece):
		var box := AABB()
		var scene := (load("res://scenes/world/city/%s.tscn" % piece) as PackedScene).instantiate()
		for mesh: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
			box = mesh.mesh.get_aabb() if box.size == Vector3.ZERO else box.merge(mesh.mesh.get_aabb())
		scene.free()
		_sizes[piece] = Rect2(box.position.x, box.position.z, box.size.x, box.size.z)
	var r: Rect2 = _sizes[piece]
	var place := Transform3D(Basis(Vector3.UP, deg_to_rad(WEDGES[side])), Vector3.ZERO) * Transform3D(Basis(Vector3.UP, deg_to_rad(turn)), Vector3(at.x, 0, at.y))
	return _flat(place, PackedVector3Array([Vector3(r.position.x, 0, r.position.y), Vector3(r.end.x, 0, r.position.y), Vector3(r.end.x, 0, r.end.y), Vector3(r.position.x, 0, r.end.y)]))


func _world(side: String, at: Vector2) -> Vector2:
	return _xz(Vector3(at.x, 0, at.y).rotated(Vector3.UP, deg_to_rad(WEDGES[side])))


func _buildings(side: String) -> Node:
	return _gp.get_node("Blockers/%s/Buildings" % side)


func _marker(label: String) -> Vector2:
	return _xz(_place(_gp.get_node("Markers/" + label)).origin)


func _flat(place: Transform3D, points: PackedVector3Array) -> PackedVector2Array:
	var line := PackedVector2Array()
	for v: Vector3 in points:
		line.append(_xz(place * v))
	return line


func _disc(middle: Vector2, radius: float) -> PackedVector2Array:
	var line := PackedVector2Array()
	for k: int in 12:
		line.append(middle + Vector2.from_angle(TAU * k / 12.0) * radius)
	return line


## Where a node stands in the level; the level stays out of the tree, so that none of its scripts run and change it.
func _place(node: Node) -> Transform3D:
	var at := Transform3D.IDENTITY
	while node != null:
		if node is Node3D:
			at = (node as Node3D).transform * at
		node = node.get_parent()
	return at


func _xz(v: Vector3) -> Vector2:
	return Vector2(v.x, v.z)
