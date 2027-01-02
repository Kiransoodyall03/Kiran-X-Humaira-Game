extends "res://scenes/world/scenery/_build/place_common.gd"
## Plants the Outer ring: writes scenes/levels/city_outer/CityOuter_Scenery.tscn. Poor, crowded ground: rank weeds on the
## rubbish, trodden mud in the lanes, reeds in the ditch, wild grass and flowers only past the ditch. Trees are gone but for
## stumps (solid, so they are in CityOuter_Gameplay.tscn under Blockers/Trees). After moving things, run it again:
## godot --headless --path . --script res://scenes/world/scenery/_build/place_outer.gd

const OUTER_WEDGES := {"BreachEast": 45.0, "BreachWest": 15.0, "KillingEast": -15.0, "KillingWest": -45.0}
const FENCE := {"short_grass": 0.15, "cogon_grass": 0.15, "goosefoot": 0.07, "mugwort": 0.06, "cocklebur": 0.06, "wild_lettuce": 0.06, "susuki": 0.04, "dwarf_bamboo": 0.04, "hop_mound": 0.03, "paper_mulberry": 0.03, "fountain_grass": 0.05, "knotweed": 0.05}
## What grows at the foot of each kind of thing: most where rubbish and dung feed it.
const FEET := {
	"shack": {"knotweed": 0.08, "lane_weeds": 0.09, "short_grass": 0.07, "goosefoot": 0.04, "mugwort": 0.02, "cocklebur": 0.03},
	"pit_house": {"short_grass": 0.20, "cogon_grass": 0.10, "knotweed": 0.07, "mugwort": 0.04, "goosefoot": 0.04, "wild_lettuce": 0.03, "lane_weeds": 0.05},
	"scrap_heap": {"goosefoot": 0.13, "mugwort": 0.10, "cocklebur": 0.10, "knotweed": 0.08, "hop_mound": 0.04, "wild_lettuce": 0.04},
	"bone_heap": {"goosefoot": 0.15, "mugwort": 0.10, "cocklebur": 0.12, "knotweed": 0.10},
	"windbreak": {"short_grass": 0.16, "mugwort": 0.06, "lane_weeds": 0.10, "cocklebur": 0.05},
	"pig_pen": {"goosefoot": 0.13, "knotweed": 0.16, "cocklebur": 0.07, "lane_weeds": 0.10},
	"house_small": {"short_grass": 0.22, "lane_weeds": 0.10, "knotweed": 0.10, "goosefoot": 0.06, "mugwort": 0.06, "cocklebur": 0.05},
	"tent": {"short_grass": 0.12, "lane_weeds": 0.10, "knotweed": 0.06, "mugwort": 0.02}, "cattle_hold": {"goosefoot": 0.14, "knotweed": 0.12, "lane_weeds": 0.10},
	"ruin": {"short_grass": 0.14, "knotweed": 0.14, "goosefoot": 0.08, "mugwort": 0.08, "cocklebur": 0.05, "hop_mound": 0.05}, "grave_mounds": {"short_grass": 0.22, "patrinia": 0.20},
	"smokehouse": {"short_grass": 0.10, "lane_weeds": 0.12, "goosefoot": 0.05}, "storehouse": {"short_grass": 0.16, "lane_weeds": 0.12, "knotweed": 0.08},
}

var _floors: Array[PackedVector2Array] = []
var _outlines: Dictionary[String, PackedVector2Array] = {}


func _initialize() -> void:
	_level = "city_outer"
	_scene = "CityOuter"
	_ground = -2.0
	super()


func _layout() -> void:
	_households(_group("Households")) # before the weeds, which would take the places
	_beds(_group("Water"))
	_feet(_group("Homes"))
	_fire_smoke(_group("Smoke"))
	_litter(_group("Litter"))
	_fences(_group("Fences"), FENCE, 0.09)
	var margin: Node3D = _group("Margin")
	_scatter(margin, "Strip", 0.13, {"susuki": 0.20, "cogon_grass": 0.18, "bracken": 0.14, "patrinia": 0.09, "bush_clover": 0.07, "fountain_grass": 0.12, "short_grass": 0.12, "kudzu_mound": 0.02})
	_field(margin)
	_scatter(margin, "GapCauseway", 0.10, {"susuki": 0.18, "cogon_grass": 0.20, "bracken": 0.10, "patrinia": 0.08, "fountain_grass": 0.14, "short_grass": 0.20})
	var mud: Node3D = _group("Mud")
	for part: String in ["Inner", "Bank"]:
		_scatter(mud, part, 0.024, {"lane_weeds": 0.32, "short_grass": 0.32, "knotweed": 0.12, "cocklebur": 0.04, "fountain_grass": 0.05})
	_trees(_group("Outside"))


func _read_level() -> void:
	super()
	for walk: Node in _gp.get_node("People").get_children():
		if String(walk.name).begins_with("Walk_"):
			var line := PackedVector2Array()
			for point: Node3D in walk.get_children():
				line.append(Vector2(point.global_position.x, point.global_position.z))
			_loops.append(line)
		else:
			_clear(walk as Node3D, 1.0)
	for marker: Node3D in _gp.get_node("Markers").get_children():
		_clear(marker, 1.5)
	for part: Node in _gp.get_node("Blockers").find_children("*", "StaticBody3D", true, false):
		var label: String = part.name
		if label.contains("FirePit") or label.contains("HookPost"):
			_clear(part as Node3D, 1.6)
		elif label.contains("RopeTree"):
			_clear(part as Node3D, 2.4)
	for i: int in 9: # the monster's way in through the gap
		_clear(_spot("BreachEast", 2.0, 238.0 + 3.0 * i), 3.6)
	for outline: NavigationObstacle3D in _gp.get_node("NavSource/BlockerFootprints").get_children():
		var line := PackedVector2Array()
		for v: Vector3 in outline.vertices:
			var p: Vector3 = outline.global_transform * v
			line.append(Vector2(p.x, p.z))
		_outlines[String(outline.name)] = line
	for body: Node3D in _floor_bodies(""):
		var top := body.get_node_or_null("TopShape") as CollisionShape3D
		if top == null:
			continue
		var points := PackedVector2Array()
		for v: Vector3 in (top.shape as ConvexPolygonShape3D).points:
			var p: Vector3 = top.global_transform * v
			if absf(p.y - _ground) < 0.05:
				points.append(Vector2(p.x, p.z))
		if points.size() > 2:
			_floors.append(Geometry2D.convex_hull(points))


func _floor_bodies(word: String) -> Array[Node3D]:
	var found: Array[Node3D] = []
	for body: Node in _gp.get_node("NavSource").find_children("Floor_*", "StaticBody3D", true, false):
		if String(body.name).contains(word) or word.is_empty():
			found.append(body as Node3D)
	return found


func _on_ground(q: Vector2) -> bool:
	return _floors.any(func(floor_outline: PackedVector2Array) -> bool: return Geometry2D.is_point_in_polygon(q, floor_outline))


## A throwaway marker at (u, r) in a wedge's own grid.
func _spot(wedge: String, u: float, r: float) -> Node3D:
	var node := Node3D.new()
	_gp.add_child(node)
	node.global_position = _at(wedge, u, r)
	return node


func _at(wedge: String, u: float, r: float, y: float = _ground) -> Vector3:
	return Vector3(u, y, r).rotated(Vector3.UP, deg_to_rad(OUTER_WEDGES[wedge]))


## Both sides of the ditch and the river, and the banks above them. The middle stays open: it is the low route.
func _beds(parent: Node3D) -> void:
	for body: Node3D in _floor_bodies("Bed"):
		var river: bool = String(body.name).contains("River")
		var mesh := body.get_node("Mesh") as MeshInstance3D
		var box: AABB = mesh.get_aabb()
		var flow: Vector3 = Vector3.RIGHT if box.size.x > box.size.z else Vector3.BACK
		var across: Vector3 = Vector3(flow.z, 0.0, flow.x)
		var length: float = box.size.dot(flow)
		var half: float = box.size.dot(across) * 0.5
		var turned: Vector3 = mesh.global_basis * flow
		var yaw: float = atan2(-turned.z, turned.x)
		var wet := {"reeds": 0.26, "cattails": 0.14, "sedge": 0.16, "arrowhead": 0.07, "driftwood": 0.03, "cobbles": 0.16 if river else 0.02}
		for side: float in [-1.0, 1.0]:
			var t := 1.5
			while t < length - 1.5:
				var middle: Vector3 = box.get_center() + flow * (t - length * 0.5)
				var p: Vector3 = mesh.global_transform * (middle + across * side * (half - 0.55))
				p.y = (mesh.global_transform * box).end.y - 0.02
				_plant(parent, _pick(wet), p, yaw + _rng.randf_range(-0.15, 0.15), _rng.randf_range(0.8, 1.05) if river else _rng.randf_range(0.65, 0.9), false)
				var bank: Vector3 = _down(mesh.global_transform * (middle + across * side * (half + 0.6)))
				_plant(parent, _pick({"susuki": 0.09, "cogon_grass": 0.14, "sedge": 0.10, "short_grass": 0.14, "goosefoot": 0.05, "mugwort": 0.05, "cocklebur": 0.07, "fountain_grass": 0.06}), bank, yaw, _rng.randf_range(0.7, 0.95))
				t += _rng.randf_range(1.3, 2.0)


## What a family has saved stands beside its tent, as in the Common ring: looks only, off the lanes and clear of other things.
func _households(parent: Node3D) -> void:
	var kinds: Array[String] = ["mess_firewood", "mess_kitchen", "mess_jars", "mess_ash", "mess_baskets", "mess_firewood", "mess_poles", "mess_fish", "mess_clay"]
	var n := 0
	for body: Node in _gp.get_node("Blockers").find_children("*", "StaticBody3D", true, false):
		var file: String = body.scene_file_path.get_file()
		if not ["tent_ridge", "tent_lean", "tent_round", "ruin_", "pit_house", "shack", "butcher_shed", "smokehouse"].any(func(k: String) -> bool: return file.begins_with(k)):
			continue
		var home := body as Node3D
		var outline: PackedVector2Array = _outlines[String(body.name)]
		for side: float in ([1.0, -1.0] if n % 2 == 0 else [-1.0, 1.0]):
			var out: Vector3 = home.global_basis.x.normalized() * side
			var far := 0.0
			for q: Vector2 in outline:
				far = maxf(far, (Vector3(q.x, 0, q.y) - home.global_position).dot(out))
			var at: Vector3 = _down(home.global_position + out * (far + 0.55) + home.global_basis.z.normalized() * _rng.randf_range(-0.4, 0.6))
			var spot := Vector2(at.x, at.z)
			if not _on_ground(spot) or _near_way(spot, 1.5) or _outlines.values().any(func(o: PackedVector2Array) -> bool: return not Geometry2D.intersect_polygons(o, Geometry2D.offset_polyline(PackedVector2Array([spot - Vector2(0.7, 0), spot + Vector2(0.7, 0)]), 0.35)[0]).is_empty()):
				continue
			_put_town(parent, kinds[n % kinds.size()], at, rad_to_deg(atan2(out.x, out.z)), _rng.randf_range(0.85, 1.05))
			_keep_clear.append(Vector3(at.x, at.z, 0.8))
			n += 1
			break


func _near_way(q: Vector2, reach: float) -> bool:
	for way: PackedVector2Array in _loops:
		for i: int in way.size():
			if Geometry2D.get_closest_point_to_segment(q, way[i], way[(i + 1) % way.size()]).distance_to(q) < reach:
				return true
	return _keep_clear.any(func(c: Vector3) -> bool: return Vector2(c.x, c.y).distance_to(q) < c.z)


## What the attacks left lying: thick near the gap, thin far from it. Flat enough to step over.
func _litter(parent: Node3D) -> void:
	var gap: Vector3 = _at("BreachEast", 2.0, 236.0)
	var kinds: Array[String] = ["litter_ash", "litter_beams", "litter_rubble", "litter_ash", "litter_rags", "litter_beams"]
	var n := 0
	for i: int in 2600:
		var wedge: String = OUTER_WEDGES.keys()[i % 4]
		var r: float = _rng.randf_range(163.5, 236.0)
		var at: Vector3 = _at(wedge, _rng.randf_range(-0.26, 0.26) * r, r)
		var q := Vector2(at.x, at.z)
		if _rng.randf() > clampf(1.15 - at.distance_to(gap) / 150.0, 0.24, 0.9) or not _on_ground(q) or _outlines.values().any(func(o: PackedVector2Array) -> bool: return Geometry2D.is_point_in_polygon(q, o)):
			continue
		if parent.get_children().any(func(other: Node) -> bool: return (other as Node3D).position.distance_to(at) < 3.2):
			continue
		_put_town(parent, kinds[n % kinds.size()], at, _rng.randf_range(0, 360), _rng.randf_range(0.8, 1.25))
		n += 1


## Every other open fire smokes.
func _fire_smoke(parent: Node3D) -> void:
	var n := 0
	for body: Node in _gp.get_node("Blockers").find_children("*Fire*", "StaticBody3D", true, false):
		if String(body.name).contains("CampFire") or String(body.name).contains("FirePit"):
			n += 1
			if n % 2 == 0:
				_put_town(parent, "hearth_smoke", (body as Node3D).global_position + Vector3.UP * 0.7, 0.0, _rng.randf_range(0.06, 0.10))


## Weeds along everything people built or threw down, clear of the doors.
func _feet(parent: Node3D) -> void:
	for body: Node in _gp.get_node("Blockers").find_children("*", "StaticBody3D", true, false):
		var file: String = body.scene_file_path.get_file()
		var kinds: Array = FEET.keys().filter(func(k: String) -> bool: return file.begins_with(k))
		if kinds.is_empty() or not _outlines.has(String(body.name)):
			continue
		var house := body as Node3D
		var door_mesh := body.get_node_or_null("GreyboxMesh/Door") as Node3D
		var door: Vector3 = door_mesh.global_position if door_mesh != null else house.global_transform * Vector3(0, 0, 2.0 if file.begins_with("tent") or file.begins_with("shack") else 3.0)
		var outline: PackedVector2Array = _outlines[String(body.name)]
		var middle := Vector2.ZERO
		for q: Vector2 in outline:
			middle += q / outline.size()
		for i: int in outline.size():
			var a: Vector2 = outline[i]
			var b: Vector2 = outline[(i + 1) % outline.size()]
			var out: Vector2 = (b - a).orthogonal().normalized()
			if out.dot((a + b) * 0.5 - middle) < 0.0:
				out = -out
			var t: float = _rng.randf_range(0.3, 0.9)
			while t < a.distance_to(b) - 0.2:
				var q: Vector2 = a.move_toward(b, t) + out * 0.42
				if kinds[0] in ["scrap_heap", "bone_heap", "windbreak", "pig_pen"] or q.distance_to(Vector2(door.x, door.z)) > 1.6:
					var piece: String = _pick(FEET[kinds[0]] as Dictionary)
					_plant(parent, piece, Vector3(q.x, _ground, q.y), atan2(out.x, out.y), _rng.randf_range(0.42, 0.55) if piece == "hop_mound" else _rng.randf_range(0.65, 0.95))
				t += _rng.randf_range(1.1, 1.8)


func _scatter(parent: Node3D, word: String, per_m2: float, table: Dictionary) -> void:
	for body: Node3D in _floor_bodies(word):
		if String(body.name).contains("Bed") or (word == "Bank" and String(body.name).contains("Strip")):
			continue
		var mesh := body.get_node("Mesh") as MeshInstance3D
		var box: AABB = mesh.get_aabb()
		for i: int in int(box.size.x * box.size.z * per_m2):
			var p: Vector3 = _down(mesh.global_transform * (box.position + Vector3(_rng.randf() * box.size.x, 0.0, _rng.randf() * box.size.z)))
			_plant(parent, _pick(table), p, _rng.randf() * TAU, _rng.randf_range(0.75, 1.05))


## Just outside the gap: a rice field half cut when the monsters came.
func _field(parent: Node3D) -> void:
	for column: int in 3:
		for row: int in 4:
			for side: int in 2:
				var p: Vector3 = _at("BreachEast", (-12.4 if side == 0 else 9.6) + 1.95 * column, 246.0 + 1.95 * row)
				_put(parent, "rice_patch" if side == 0 else "stubble", Transform3D(Basis(Vector3.UP, deg_to_rad(45.0)), p))
				_keep_clear.append(Vector3(p.x, p.z, 1.3))


## Trees across the moat: few, and further off than she can go.
func _trees(parent: Node3D) -> void:
	for spot: Array in [["chestnut", "BreachEast", -34.0, 254.0], ["oak_large", "BreachEast", 36.0, 257.0], ["wild_mulberry", "BreachEast", -24.0, 252.0], ["oak_large", "BreachWest", -22.0, 256.0],
			["hackberry", "BreachWest", 28.0, 255.0], ["chestnut", "KillingEast", 18.0, 254.0], ["wild_mulberry", "KillingEast", -10.0, 252.0], ["willow_many", "KillingEast", -30.0, 252.0],
			["oak_large", "KillingWest", 12.0, 254.0], ["hackberry", "KillingWest", -36.0, 255.0], ["cedar_tall", "KillingWest", 44.0, 260.0]]:
		_put(parent, spot[0], Transform3D(Basis(Vector3.UP, _rng.randf() * TAU).scaled(Vector3.ONE * _rng.randf_range(0.92, 1.12)), _at(spot[1], spot[2], spot[3], -2.4)))
