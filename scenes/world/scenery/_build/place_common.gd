extends SceneTree
## Plants the Common ring: writes scenes/levels/city_common/CityCommon_Scenery.tscn (looks only: nothing in it blocks her or
## the navmesh). Where things go follows docs/design/scenery/SCENERY_PLAN.md: reeds in the river, scrub on the banks, weeds at
## wall feet, hop on fences, no woodland. Trees people walk round are in CityCommon_Gameplay.tscn under Blockers/Trees.
## place_outer.gd builds on this one for the Outer ring. Same seed, same garden. It is the last of the four steps after moving
## buildings (SCENERY_PLAN.md, "After moving a building"): on its own it would plant on the old ground.
## godot --headless --path . --script res://scenes/world/scenery/_build/place_common.gd

const Shape := preload("res://scenes/world/scenery/_build/shape_ground.gd")
const Paint := preload("res://scenes/world/scenery/_build/paint_ground.gd")
const Roots := preload("res://scripts/world/roots.gd")
const DIR := "res://scenes/world/scenery/"
const Layout := preload("res://scenes/world/city/_build/layout_common.gd")
const Homes := preload("res://scenes/world/scenery/_build/homes.gd")
const TOWN := "res://scenes/world/city/models/SM_%s.glb"
const WEDGES := {"East": 15.0, "West": -15.0}
const DOOR := 1.25 ## half width kept clear in front of doors (metres)
const PATROL_CLEAR := 1.5
const ROOT_SHOWS := 0.04 ## metres of air under a root nobody notices

## What the fences and crops get.
const FENCE_WEEDS := {"short_grass": 0.21, "cogon_grass": 0.18, "mugwort": 0.05, "goosefoot": 0.05, "cocklebur": 0.04, "wild_lettuce": 0.05, "dwarf_bamboo": 0.05, "deutzia_hedge": 0.02, "paper_mulberry": 0.04, "susuki": 0.05, "knotweed": 0.05, "fountain_grass": 0.05}
const CROPS := {"Plot_Hemp": "hemp_plants", "Plot_Millet": "millet_plot"} ## the other plots grow melons
## Each kind of house: half its size, then what stays clear: [wall, middle along it, half width].
const HOUSES := {
	"house_small": [Vector2(3.0, 2.5), [Vector2(0, 1), 0.0, DOOR]], "house_small_grass": [Vector2(3.0, 2.5), [Vector2(0, 1), 0.0, DOOR]], "house_small_old": [Vector2(3.0, 2.5), [Vector2(0, 1), 0.0, DOOR]],
	"house_small_side": [Vector2(3.0, 2.5), [Vector2(1, 0), 0.0, DOOR + 0.9]], "house_long": [Vector2(2.5, 5.0), [Vector2(1, 0), -0.5, DOOR], [Vector2(-1, 0), -0.5, DOOR]], "storehouse": [Vector2(2.5, 2.0)],
	"house_small_low": [Vector2(3.0, 2.5), [Vector2(0, 1), 0.0, DOOR]], "house_small_tall": [Vector2(3.0, 2.5), [Vector2(0, 1), 0.0, DOOR]], "house_small_side_tall": [Vector2(3.0, 2.5), [Vector2(1, 0), 0.0, DOOR + 0.9]],
	"lean_to_4x3": [Vector2(2.0, 1.5), [Vector2(0, 1), -0.5, DOOR]], "lean_to_3x4": [Vector2(1.5, 2.0), [Vector2(0, 1), -0.5, DOOR]], "shed_low_3x2": [Vector2(1.5, 1.0), [Vector2(0, 1), -0.5, DOOR]],
	"house_mid_corner": [Vector2(3.5, 2.75), [Vector2(0, 1), 2.2, 1.9], [Vector2(1, 0), 1.65, 1.6]], "house_mid_lean": [Vector2(3.25, 3.0), [Vector2(0, 1), -1.2, DOOR], [Vector2(1, 0), 0.0, 9.0]],
	"house_fallen": [Vector2(4.0, 3.25)],
	"house_mid_hood": [Vector2(3.5, 3.0), [Vector2(0, 1), 1.25, DOOR + 0.6]],
}
const WALL_WEEDS := {"short_grass": 0.34, "lane_weeds": 0.17, "knotweed": 0.16, "cogon_grass": 0.10, "cocklebur": 0.07, "mugwort": 0.07, "goosefoot": 0.06, "wild_lettuce": 0.03}
const EDGE_WEEDS := {"short_grass": 0.46, "cogon_grass": 0.16, "lane_weeds": 0.16, "knotweed": 0.14, "fountain_grass": 0.04, "mugwort": 0.04}
const OPEN_WEEDS := {"short_grass": 0.42, "cogon_grass": 0.20, "lane_weeds": 0.18, "knotweed": 0.08, "fountain_grass": 0.05, "mugwort": 0.03, "litter_twigs": 0.04}
const TALL_WEEDS := {"mugwort": 0.24, "susuki": 0.16, "goosefoot": 0.16, "cocklebur": 0.14, "wild_lettuce": 0.12, "bush_clover": 0.08, "fern": 0.10}
## Parts of the ring: how rank the weeds stand, how many heaps gather against walls, and what fits there besides the household's own.
const LUSH := {"market": 1.4, "shrine": 1.25, "rows": 1.6, "river": 1.45, "west": 1.6, "yard": 1.15}
const HEAPS := {"market": 15, "shrine": 6, "rows": 20, "river": 14, "west": 17, "yard": 8}
const LOCAL := {"market": ["kitchen", "baskets", "jars", "loom"], "shrine": ["thatch", "garden", "swept"], "rows": ["garden", "ash", "thatch", "firewood"], "river": ["fish", "boards", "poles", "ash"], "west": ["boards", "firewood", "loom", "poles"], "yard": ["clay", "firewood", "jars", "ash"]}
const OWN := {"fieldhand": ["garden", "thatch"], "mender": ["thatch", "boards"], "cook": ["kitchen", "ash"], "fisher": ["fish"], "hoarder": ["boards", "loom"], "gourds": ["garden", "baskets"], "carver": ["firewood", "boards"], "widow": ["loom", "firewood"], "drinker": ["jars", "clay"],
	"bigfamily": ["ash", "baskets"], "leaning": ["boards", "firewood"], "sweeper": ["swept"], "newlyweds": ["swept"], "empty": ["thatch"]}
## What hangs from roof to roof in each part, in turn.
const LINES := {"market": ["line_wash", "line_harvest", "line_wash_b"], "shrine": ["pennant_straw"], "rows": ["line_harvest", "line_wash_b"], "river": ["line_yellow", "line_wash"], "west": ["line_mats", "line_wash_b", "line_harvest", "line_wash"], "yard": ["line_mats", "line_wash"]}
const FLOCKS := [["East", -12.0, 133.5, 5], ["East", -8.0, 108.0, 5], ["West", -20.0, 122.0, 5], ["West", 12.0, 139.0, 4]] ## wedge, u, r on open ground, how many: the last one is the cock
const DOGS := [["dog_curled", "W_HouseSmall_00"], ["dog_side", "E_HouseMidHood_00"]] ## at a big family's and at the cook's
const SWALLOWED: Array[String] = ["E_HouseSmallOld_00", "W_HouseSmallOld_00"] ## nobody lives there any more
const LILIES := [["East", -21.4, 91.8, 0.0], ["East", -20.2, 93.6, 10.0], ["East", -18.6, 91.8, -8.0], ["West", -28.0, 151.6, 5.0], ["West", -31.6, 151.9, -12.0], ["West", -34.0, 151.2, 0.0]]
const BANK_WEEDS := {"short_grass": 0.36, "cogon_grass": 0.18, "litter_stones": 0.10, "knotweed": 0.12, "mugwort": 0.08, "cocklebur": 0.06, "susuki": 0.05, "litter_twigs": 0.05}
const FLAT := ["litter_straw", "litter_wood", "litter_sherds", "litter_stones", "litter_twigs", "short_grass", "lane_weeds", "knotweed", "melon_vine", "cobbles"] ## these lie along a slope; the rest stands up

var _level := "city_common"
var _scene := "CityCommon"
var _ground := 0.0 ## height of the ground people walk on
var _rng := RandomNumberGenerator.new()
var _root: Node3D
var _gp: Node3D
var _solid: Array[PackedVector2Array] = []
var _keep_clear: Array[Vector3] = [] ## x, z, radius
var _loops: Array[PackedVector2Array] = []
var _counts: Dictionary[String, int] = {}
var _not_floor: Array[RID] = []
var _planted := PackedVector2Array()
var _household: Dictionary[String, String] = {} ## building -> who lives there
var _taken: Array[Vector3] = [] ## x, z, half width: stretches of wall that already have something on or against them
var _hung: Array[Vector3] = [] ## what is already slung from roof to roof
var _vents: Array[Vector3] = [] ## smoke holes with a straw cap
var _cloaked: Dictionary[String, float] = {} ## fence runs already under vines -> on which side
var _errors := SmokeErrorCounter.new()


func _initialize() -> void:
	OS.add_logger(_errors)
	_run.call_deferred()


## A script error ends _run() before it can quit, so it is caught here: the step has to stop and say so.
func _process(_delta: float) -> bool:
	if _errors.errors > 0:
		printerr("SCENERY FAILED, nothing written: ", _errors.first_error)
		quit(1)
	return false


func _run() -> void:
	_rng.seed = 1221
	var path: String = "res://scenes/levels/%s/%s" % [_level, _scene]
	_gp = (load(path + "_Gameplay.tscn") as PackedScene).instantiate() as Node3D
	root.add_child(_gp)
	await process_frame
	for body: Node in _gp.find_children("*", "CollisionObject3D", true, false):
		if not (body.name as String).begins_with("Floor_"):
			_not_floor.append((body as CollisionObject3D).get_rid())
	Roots.add_surfaces(_gp, root)
	var land := (load(DIR + "land_around.tscn") as PackedScene).instantiate() as Node3D # the single trees outside stand on it
	root.add_child(land)
	Roots.add_surfaces(land, root)
	await physics_frame
	await physics_frame
	_read_level()
	_root = Node3D.new()
	_root.name = _scene + "_Scenery"
	_layout()
	_put(_root, "land_around", Transform3D.IDENTITY)
	if _errors.errors > 0: # a piece is missing: keep the last good scene
		return
	var scene := PackedScene.new()
	var error: Error = scene.pack(_root)
	if error == OK:
		error = ResourceSaver.save(scene, path + "_Scenery.tscn")
	print("SCENERY %s %s: %s" % ["wrote" if error == OK else "FAILED to write", path + "_Scenery.tscn", _counts])
	_root.free()
	_gp.free()
	quit(0 if error == OK else 1)


func _layout() -> void:
	_homes(_group("Homes"))
	var animals: Node3D = _group("Animals")
	_dogs(animals) # before the weeds, which keep off their beds
	_wild(_group("Wild"))
	_heaps(_group("Mess"))
	_river(_group("River"))
	_walls(_group("Houses"))
	_fences(_group("Fences"), FENCE_WEEDS, 0.03)
	_plots(_group("Plots"))
	_edges(_group("Edges"))
	_litter(_group("Litter"))
	_outside(_group("Outside"))
	_open(_group("Open"))
	_bank(_group("Bank"))
	_hang(_group("Overhead"))
	_lines(_root.get_node("Overhead"))
	_smoke(_group("Smoke"))
	_fowl(animals)


## Which of the ring's six parts a spot lies in.
func _part(p: Vector3) -> String:
	var side: String = "East" if p.x > 0.0 else "West"
	var at: Vector3 = p.rotated(Vector3.UP, -deg_to_rad(WEDGES[side]))
	if side == "East":
		return "market" if at.x > (2.0 if at.z < 121.0 else -1.0) else "shrine" if at.z < 121.0 else "rows"
	return "west" if at.x < -6.5 else "yard" if at.z < 117.0 else "river"


## The stretch of wall `t` metres to the right of its middle, seen from outside: z points out of it.
func _wall(house: Node3D, half: Vector2, wall: Vector2, t: float) -> Transform3D:
	var turn := Basis(Vector3.UP, atan2(wall.x, wall.y))
	return house.global_transform * Transform3D(turn, turn * Vector3(t, 0.0, half.x if wall.x != 0.0 else half.y))


## Whether a piece `wide` metres long fits against it: no door, nothing there yet, no guard brushing past, and `lane` metres left in front.
func _wall_free(house: StaticBody3D, file: String, wall: Vector2, at: Transform3D, wide: float, lane: float) -> bool:
	var here: Vector3 = house.global_transform.affine_inverse() * at.origin
	for door: Array in (HOUSES[file] as Array).slice(1):
		if door[0] == wall and absf((here.z if wall.x != 0.0 else here.x) - (door[1] as float)) < (door[2] as float) + wide / 2.0:
			return false
	for used: Vector3 in _taken:
		if Vector2(at.origin.x, at.origin.z).distance_to(Vector2(used.x, used.y)) < used.z + wide / 2.0:
			return false
	for x: float in [-wide / 2.0, wide / 2.0]: # no neighbour's corner in it either
		var sideways := PhysicsRayQueryParameters3D.create(at * Vector3(0.0, 0.7, 0.3), at * Vector3(x, 0.7, 0.3), ~Roots.LAYER)
		sideways.exclude = [house.get_rid()]
		if not root.world_3d.direct_space_state.intersect_ray(sideways).is_empty():
			return false
	for i: int in 5:
		var x: float = wide * (i / 4.0 - 0.5)
		if not _free(at * Vector3(x, 0.0, 0.7)):
			return false
		var ray := PhysicsRayQueryParameters3D.create(at * Vector3(x, 1.0, 0.02), at * Vector3(x, 1.0, lane), ~Roots.LAYER)
		ray.exclude = [house.get_rid()]
		if not root.world_3d.direct_space_state.intersect_ray(ray).is_empty():
			return false
	return true


func _take(at: Transform3D, wide: float) -> void:
	_taken.append(Vector3(at.origin.x, at.origin.z, wide / 2.0))


func _houses() -> Array[Node]:
	return _gp.get_node("Blockers").find_children("*", "StaticBody3D", true, false).filter(func(b: Node) -> bool: return HOUSES.has(b.scene_file_path.get_file().get_basename()))


## A tall plant that has to fit what it climbs: lowered a little until every root is in the ground, never made smaller. False = no room.
func _climb(parent: Node3D, piece: String, xf: Transform3D, most: float = 0.2) -> bool:
	var node := (load(DIR + piece + ".tscn") as PackedScene).instantiate() as Node3D
	var worst: float = 0.0
	for gap: float in Roots.gaps(node, xf, root.world_3d.direct_space_state):
		worst = maxf(worst, gap)
	if worst > most:
		print("SCENERY no room for %s at %.1v (%.2f m of air)" % [piece, xf.origin, worst])
		node.free()
		return false
	xf.origin.y -= maxf(0.0, worst - ROOT_SHOWS)
	node.free()
	_put_up(parent, piece, xf)
	return true


## A plant that hangs or climbs, exactly there: no ground under it to look for.
func _put_up(parent: Node3D, piece: String, xf: Transform3D) -> void:
	var node := (load(DIR + piece + ".tscn") as PackedScene).instantiate() as Node3D
	node.name = "%s_%d" % [piece, _counts.get(piece, 0)]
	node.transform = xf
	parent.add_child(node)
	node.owner = _root
	_counts[piece] = _counts.get(piece, 0) + 1


## What climbs: two houses under kudzu, hop over eaves and fences, vines on poles from roof to roof, flowers on old eaves, and the
## walls that lost their boards.
func _wild(parent: Node3D) -> void:
	for plot: Node3D in _gp.get_node("Blockers/Plots").get_children():
		if CROPS.get(String(plot.name), "") == "hemp_plants": # its bundles lean on the wall beside it
			var p: Vector3 = plot.global_transform * Vector3(-1.46, 0.0, 0.9)
			_taken.append(Vector3(p.x, p.z, 1.2))
	for label: String in SWALLOWED:
		var house := _gp.get_node("Blockers").find_child(label, true, false) as Node3D
		if not _climb(parent, "house_cloak", house.global_transform, 0.25):
			push_error("the ground round %s is too uneven for its kudzu" % label)
	var vines: Array[Vector3] = []
	for house: StaticBody3D in _houses():
		var file: String = house.scene_file_path.get_file().get_basename()
		var f: Array = Homes.frame(file)
		var who: String = _household.get(String(house.name), "")
		if f.is_empty() or String(house.name) in SWALLOWED:
			continue
		var half: Vector2 = HOUSES[file][0]
		var part: String = _part(house.global_position)
		var eaves: Array[Vector2] = [Vector2(1, 0), Vector2(-1, 0)]
		var ends: Array[Vector2] = [Vector2(0, 1), Vector2(0, -1)]
		if f[0]:
			eaves = [Vector2(0, 1), Vector2(0, -1)]
			ends = [Vector2(1, 0), Vector2(-1, 0)]
		if (f[2] as float) < 3.0 and (f[1] as float) > 2.6 and not who in Homes.SWEPT and _rng.randf() < 0.9 * LUSH[part]:
			var spots: Array[Transform3D] = []
			for wall: Vector2 in eaves:
				var length: float = half.y if wall.x != 0.0 else half.x
				for t: float in [1.7 - length, 0.0, length - 1.7]:
					var at: Transform3D = _wall(house, half, wall, t)
					if _wall_free(house, file, wall, at, 3.0, 1.5) and vines.all(func(v: Vector3) -> bool: return v.distance_to(at.origin) > 5.0):
						spots.append(at)
			if not spots.is_empty():
				var at: Transform3D = spots[_rng.randi() % spots.size()]
				at.basis = at.basis.scaled_local(Vector3(1.0 if _rng.randf() < 0.5 else 0.88, (f[2] as float) / 2.6, 1.0))
				if _climb(parent, "eave_vine", at):
					vines.append(at.origin)
					_take(at, 3.0)
		if (who in Homes.RUN_DOWN or who == "widow" or who == "mender") and _rng.randf() < 0.8:
			for wall: Vector2 in ends + eaves:
				var at: Transform3D = _wall(house, half, wall, _rng.randf_range(-0.9, 0.9))
				if _wall_free(house, file, wall, at, 1.7, 1.3):
					_put_dressing(parent, "wall_gap" if _counts.get("dress_wall_gap", 0) <= _counts.get("dress_wall_patch", 0) else "wall_patch", at)
					_take(at, 1.7)
					break
		if (who in Homes.RUN_DOWN or who in ["widow", "gourds", "fieldhand"]) and _rng.randf() < 0.7:
			var side: Vector2 = eaves[_rng.randi() % 2]
			var turn := Basis(Vector3.UP, atan2(side.x, side.y))
			_put_up(parent, "eave_flowers", house.global_transform * Transform3D(turn, turn * Vector3(_rng.randf_range(-1.8, 1.8), f[2], f[1])))
	_cloak_fences(parent)
	_vine_poles(parent)
	for spot: Array in LILIES:
		_put(parent, "spider_lily", Transform3D(Basis(Vector3.UP, deg_to_rad(WEDGES[spot[0]] + (spot[3] as float))), _wedge(spot[0], spot[1], 0.0, spot[2])))


## Hop over the 3 m fences, three to five runs at a time, thinning out at the end; then bare boards again.
func _cloak_fences(parent: Node3D) -> void:
	var left: int = 0 # runs still to cover; below 0 = to leave bare
	for body: Node in _gp.get_node("Blockers").find_children("*", "StaticBody3D", true, false):
		var run := body as Node3D
		if not run.scene_file_path.ends_with("palisade_run_4m.tscn") or run.global_position.y > 0.5:
			continue
		if left == 0:
			left = _rng.randi_range(3, 5)
		elif left == -1:
			left = 0
			continue
		elif left < 0:
			left += 1
			continue
		left -= 1
		var piece: String = "fence_cloak" if left > 0 else "fence_cloak_end"
		if left == 0:
			left = -_rng.randi_range(2, 4)
		for side: float in [1.0, -1.0]:
			var out: Vector3 = run.global_basis.z * side
			if not _free(_down(run.global_position) + out * 0.9):
				continue
			var turn := Basis(Vector3.UP, atan2(out.x, out.z)).scaled_local(Vector3(-1.0 if left > 0 and left % 2 == 1 else 1.0, 1.0, 1.0)) # every other one mirrored
			if _climb(parent, piece, Transform3D(turn, _down(run.global_position) + out * 0.2), 0.3):
				_cloaked[String(run.name)] = side
				break


## Straight across, `high` metres up, from this roof's slope to the next one's: [middle, which way, how far], or nothing if there is
## no slope there; with `gables` a gable will do too, for a rope. Looks from the collision first, then at what you see, as the thatch lies a little off it.
func _span(house: StaticBody3D, f: Array, side: float, t: float, high: float, longest: float, gables: bool = false) -> Array:
	var flat: Vector3 = house.global_basis * (Vector3(0, 0, side) if f[0] else Vector3(side, 0, 0))
	var from: Vector3 = house.global_position + flat * ((f[1] as float) * ((f[3] as float) - high) / ((f[3] as float) - (f[2] as float))) + flat.cross(Vector3.UP) * t
	from.y = high
	var ray := PhysicsRayQueryParameters3D.create(from + flat * 0.1, from + flat * longest, ~Roots.LAYER)
	var hit: Dictionary = root.world_3d.direct_space_state.intersect_ray(ray)
	if hit.is_empty() or (hit["normal"] as Vector3).dot(-flat) < 0.45 or (not gables and (hit["normal"] as Vector3).y < 0.3) or Homes.frame((hit["collider"] as Node).scene_file_path.get_file().get_basename()).is_empty():
		return []
	ray.from = from.lerp(hit["position"], 0.5)
	ray.to = (hit["position"] as Vector3) + flat
	ray.collision_mask = Roots.LAYER
	hit = root.world_3d.direct_space_state.intersect_ray(ray)
	if hit.is_empty():
		return []
	ray.to = from - flat * 0.8 # and this roof's own thatch
	var own: Dictionary = root.world_3d.direct_space_state.intersect_ray(ray)
	if own.is_empty():
		return []
	from = own["position"]
	var across: float = from.distance_to(hit["position"])
	var middle: Vector3 = from + flat * across / 2.0
	return [middle, flat, across] if _on_ground(Vector2(middle.x, middle.z)) else []


## A long pole laid from one roof to the one across the lane, with vines on it. Found by looking level across from every eave.
func _vine_poles(parent: Node3D) -> void:
	for house: StaticBody3D in _houses():
		var f: Array = Homes.frame(house.scene_file_path.get_file().get_basename())
		if f.is_empty() or (f[2] as float) > 3.0 or String(house.name) in SWALLOWED:
			continue
		for side: float in [1.0, -1.0]:
			for t: float in [0.0, -0.8, 0.8, -1.6, 1.6, -2.2, 2.2]:
				var span: Array = _span(house, f, side, t, 3.45, 6.5)
				if span.is_empty() or span[2] < 3.3 or _hung.any(func(p: Vector3) -> bool: return p.distance_to(span[0]) < 8.0):
					continue
				var way: Vector3 = span[1]
				_put_up(parent, "vine_pole", Transform3D(Basis(Vector3.UP, atan2(-way.z, way.x)).scaled_local(Vector3(((span[2] as float) + 0.35) / 5.0, 1.0, 1.0)), (span[0] as Vector3) * Vector3(1, 0, 1)))
				_hung.append(span[0])
				break


## Washing, harvest, dyed cloth and mats on ropes from roof to roof, each part of the ring its own. None hangs across the view of
## the stronghold that the city test guards.
func _lines(parent: Node3D) -> void:
	for piece: Array in Layout.OVERHEAD:
		_hung.append(_wedge(piece[1], piece[2], piece[3], piece[4]))
	for wide: bool in [true, false]: # the ring street first
		var turns: Dictionary[String, int] = {}
		for house: StaticBody3D in _houses():
			var f: Array = Homes.frame(house.scene_file_path.get_file().get_basename())
			if f.is_empty() or String(house.name) in SWALLOWED:
				continue
			for side: float in [1.0, -1.0]:
				for try: int in 10:
					var high: float = 4.5 if try < 5 else 5.0 # tall houses and storehouses hold theirs higher
					if high > (f[3] as float) - 0.15 or high < (f[2] as float):
						continue
					var span: Array = _span(house, f, side, [0.0, -1.0, 1.0, -2.0, 2.0][try % 5], high, 14.6 if wide else 10.2, true)
					if span.is_empty() or not _hangs_well(span, wide):
						continue
					var middle: Vector3 = span[0]
					var kinds: Array = ["line_street"] if wide else LINES[_part(middle)]
					var turn: int = turns.get(_part(middle), 0)
					turns[_part(middle)] = turn + 1
					var way: Vector3 = (span[1] as Vector3) * (1.0 if turn % 2 == 0 else -1.0) # the same line, the other way round
					_put_town(parent, kinds[turn % kinds.size()], middle, 0.0)
					(parent.get_child(-1) as Node3D).transform = Transform3D(Basis(Vector3.UP, atan2(-way.z, way.x)).scaled_local(Vector3(((span[2] as float) + 0.3) / (12.0 if wide else 8.0), 1.0 if wide else 1.2, 1.0 if wide else 1.2)), middle)
					_hung.append(middle)
					break


## Long enough, over the ring street if it is a wide one, not beside another, and out of the guarded views of the stronghold.
func _hangs_well(span: Array, wide: bool) -> bool:
	var middle: Vector3 = span[0]
	if span[2] < (10.2 if wide else 5.8) or (wide and absf(Vector2(middle.x, middle.z).length() - 119.0) > 6.0):
		return false
	var apart: float = 9.0 if wide else 6.0
	if _hung.any(func(p: Vector3) -> bool: return Vector2(p.x, p.z).distance_to(Vector2(middle.x, middle.z)) < apart):
		return false
	var half: Vector3 = (span[1] as Vector3) * (span[2] as float) / 2.0
	for tower: Node in _gp.get_node("Blockers").find_children("*MarketTower*", "Node3D", true, false):
		var at: Vector3 = (tower as Node3D).global_position
		at.y = middle.y
		if Geometry3D.get_closest_point_to_segment(at, middle - half, middle + half).distance_to(at) < 2.8: # not through its platform
			return false
	var top: Vector3 = (_gp.get_node("Markers/StrongholdTop") as Node3D).global_position
	for spot: String in ["Arrival", "Market", "HighRoof"]:
		var near: Vector3 = Geometry3D.get_closest_point_to_segment(middle, (_gp.get_node("Markers/" + spot) as Node3D).global_position + Vector3.UP * 1.6, top)
		if absf(near.y - middle.y) < 1.5 and Vector2(near.x, near.z).distance_to(Vector2(middle.x, middle.z)) < (span[2] as float) / 2.0:
			return false
	return true


## Hens scratching about in small flocks, each with a cock. All of them are two draw calls.
func _fowl(parent: Node3D) -> void:
	var birds: Dictionary[String, PackedFloat32Array] = {"hen": PackedFloat32Array(), "rooster": PackedFloat32Array()}
	var spots: Array[Vector2] = []
	for flock: Array in FLOCKS:
		var middle: Vector3 = _wedge(flock[0], flock[1], 0.0, flock[2])
		var left: int = flock[3]
		for i: int in 400:
			if left == 0:
				break
			var p: Vector3 = middle + Vector3(_rng.randfn(0.0, 2.0), 0.0, _rng.randfn(0.0, 2.0))
			var q := Vector2(p.x, p.z)
			if _in_ditch(p) or spots.any(func(o: Vector2) -> bool: return o.distance_to(q) < (1.5 if left == 1 else 1.25)) or Array(_planted).any(func(o: Vector2) -> bool: return o.distance_to(q) < 0.6) or _taken.any(func(o: Vector3) -> bool: return Vector2(o.x, o.y).distance_to(q) < 1.4):
				continue
			var low: float = INF
			var high: float = -INF
			var clear: bool = _free(p)
			for k: int in 8: # it strolls 0.45 m, and has a body
				var step: Vector3 = Vector3.RIGHT.rotated(Vector3.UP, k * TAU / 8.0)
				clear = clear and _free(p + step * 0.75)
				var hit: Dictionary = _floor_at(p + step * 0.45)
				low = minf(low, (hit["position"] as Vector3).y if not hit.is_empty() else -INF)
				high = maxf(high, (hit["position"] as Vector3).y if not hit.is_empty() else INF)
			if not clear or high - low > 0.09 or low < -0.09: # a slope, or a wet rut
				continue
			var kind: String = "rooster" if left == 1 else "hen"
			var turn := Basis(Vector3.UP, _rng.randf() * TAU) * Basis.from_scale(Vector3.ONE * _rng.randf_range(0.9, 1.1))
			var shade: float = _rng.randf_range(0.75, 1.15)
			birds[kind].append_array([turn.x.x, turn.y.x, turn.z.x, p.x, turn.x.y, turn.y.y, turn.z.y, (low + high) / 2.0, turn.x.z, turn.y.z, turn.z.z, p.z,
				shade, shade * _rng.randf_range(0.88, 1.0), shade * _rng.randf_range(0.8, 1.0), 1.0, _rng.randf(), _rng.randf_range(0.5, 1.0), 0.0, 0.0])
			spots.append(q)
			left -= 1
		if left > 0:
			push_error("no room for %d fowl at %s" % [left, flock])
	for kind: String in birds:
		var multi := MultiMesh.new()
		multi.transform_format = MultiMesh.TRANSFORM_3D
		multi.use_colors = true
		multi.use_custom_data = true
		var model := (load(TOWN % kind) as PackedScene).instantiate()
		multi.mesh = (model.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
		model.free()
		multi.instance_count = birds[kind].size() / 20
		multi.buffer = birds[kind]
		var node := MultiMeshInstance3D.new()
		node.name = kind.to_pascal_case() + "s"
		node.multimesh = multi
		node.extra_cull_margin = 0.8 # the shader strolls them about
		node.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		parent.add_child(node)
		node.owner = _root
		_counts[kind] = multi.instance_count


func _in_ditch(p: Vector3) -> bool:
	for ditch: Array in Shape.DITCHES:
		for i: int in range(1, ditch.size() - 1):
			if Geometry3D.get_closest_point_to_segment(p, _wedge(ditch[0], ditch[i].x, p.y, ditch[i].y), _wedge(ditch[0], ditch[i + 1].x, p.y, ditch[i + 1].y)).distance_to(p) < 1.5:
				return true
	return false


## Two dogs asleep against their households' walls.
func _dogs(parent: Node3D) -> void:
	for dog: Array in DOGS:
		var house := _gp.get_node("Blockers").find_child(dog[1], true, false) as StaticBody3D
		var file: String = house.scene_file_path.get_file().get_basename()
		var done: bool = false
		for wall: Vector2 in [Vector2(0, 1), Vector2(1, 0), Vector2(-1, 0), Vector2(0, -1)]:
			for t: float in [-1.8, 1.8, -1.0, 1.0, 0.0]:
				var at: Transform3D = _wall(house, HOUSES[file][0], wall, t)
				if done or not _wall_free(house, file, wall, at, 1.3, 2.4):
					continue
				var bed: Vector3 = at * Vector3(0.0, 0.0, 0.5)
				_put_town(parent, dog[0], Vector3(bed.x, (_floor_at(bed)["position"] as Vector3).y, bed.z), rad_to_deg(at.basis.get_euler().y))
				_take(at, 1.3)
				_keep_clear.append(Vector3(bed.x, bed.z, 1.4))
				done = true
		if not done:
			push_error("no wall for %s at %s" % dog)


## What gathers against walls: the layout's own few by hand, then so many for each part of the ring, each fitting who lives there.
## No kind twice within 14 m.
func _heaps(parent: Node3D) -> void:
	var made: Array[Array] = []
	for heap: Array in Layout.MESS:
		var at := Transform3D(Basis(Vector3.UP, deg_to_rad(WEDGES[heap[1]] + heap[4])), _wedge(heap[1], heap[2], 0.0, heap[3]))
		_heap(parent, heap[0], at)
		made.append([heap[0], at.origin])
	var houses: Array[Node] = _houses()
	var left: Dictionary = HEAPS.duplicate()
	for at: Array in made:
		left[_part(at[1])] -= 1
	for i: int in 9000:
		var house := houses[_rng.randi() % houses.size()] as StaticBody3D
		var part: String = _part(house.global_position)
		var file: String = house.scene_file_path.get_file().get_basename()
		if left[part] <= 0 or String(house.name) in SWALLOWED or file.begins_with("river_house"):
			continue
		var half: Vector2 = HOUSES[file][0]
		var wall: Vector2 = [Vector2(0, 1), Vector2(0, -1), Vector2(1, 0), Vector2(-1, 0)][_rng.randi() % 4]
		var size: float = 1.0 if i < 5000 else 0.8 # then smaller ones, where the big ones found no room
		var room: float = maxf(0.0, (half.x if wall.x == 0.0 else half.y) - 1.65 * size)
		var at: Transform3D = _wall(house, half, wall, _rng.randf_range(-room, room))
		var own: Array = OWN.get(_household.get(String(house.name), ""), [])
		var kinds: Array = LOCAL[part] if own.is_empty() or _rng.randf() < 0.3 and own != ["swept"] else own
		var kind: String = kinds[_rng.randi() % kinds.size()]
		if (file.begins_with("lean_to") or file.begins_with("shed_low")) and not kind in ["ash", "baskets", "clay", "firewood", "jars"]: # the others lean 2 m up the wall
			continue
		if made.any(func(m: Array) -> bool: return at.origin.distance_to(m[1]) < (9.0 if m[0] == kind else 3.4)) or not _wall_free(house, file, wall, at, 3.3 * size, 1.9 + 1.2 * size):
			continue
		_heap(parent, kind, at.scaled_local(Vector3.ONE * size))
		made.append([kind, at.origin])
		left[part] -= 1
	print("SCENERY heaps not placed: %s" % [left])


func _heap(parent: Node3D, kind: String, at: Transform3D) -> void:
	var floor_hit: Dictionary = _floor_at(at * Vector3(0.0, 0.0, 0.5))
	_put_town(parent, "mess_" + kind, at.origin, 0.0)
	(parent.get_child(-1) as Node3D).transform = Transform3D(at.basis, Vector3(at.origin.x, (floor_hit["position"] as Vector3).y - 0.02 if not floor_hit.is_empty() else at.origin.y, at.origin.z))
	_take(at, 3.3 * at.basis.x.length())
	var front: Vector3 = at * Vector3(0.0, 0.0, 0.45)
	_keep_clear.append(Vector3(front.x, front.z, 1.0))


## Cloth, ropes and mats between the roofs, from the layout's table.
func _hang(parent: Node3D) -> void:
	for piece: Array in Layout.OVERHEAD:
		_put_town(parent, piece[0], _wedge(piece[1], piece[2], piece[3], piece[4]), WEDGES[piece[1]] + piece[5], piece[6])


func _smoke(parent: Node3D) -> void:
	for hearth: Array in Layout.SMOKE:
		_put_town(parent, "hearth_smoke", _wedge(hearth[0], hearth[1], hearth[2], hearth[3]), 0.0, hearth[4])
		if hearth.size() > 5: # thicker
			(parent.get_child(-1) as Node3D).scale.x *= hearth[5]
	for vent: Vector3 in _vents: # and every other house with a smoke hole
		if Layout.SMOKE.all(func(h: Array) -> bool: return _wedge(h[0], h[1], vent.y, h[3]).distance_to(vent) > 3.0):
			_put_town(parent, "hearth_smoke", vent, 0.0, _rng.randf_range(0.09, 0.13))


## What each household hangs on, leans against and lets grow on its house (homes.gd).
func _homes(parent: Node3D) -> void:
	for label: String in Homes.HOMES:
		var body := _gp.get_node("Blockers").find_child(label, true, false) as Node3D
		if body == null:
			push_error("homes.gd: no building called %s" % label)
			return
		var f: Array = Homes.frame(body.scene_file_path.get_file().get_basename())
		var home: Array = Homes.HOMES[label]
		_household[label] = home[0]
		for p: Array in home[1]:
			_put_dressing(parent, p[0], body.global_transform * Homes.on_slope(f, p[1], p[2]))
		for p: Array in home[2]:
			_put_dressing(parent, p[0], body.global_transform * Homes.on_ridge(f, p[1]))
			if p[0] == "ridge_vent":
				_vents.append(body.global_transform * Homes.on_ridge(f, p[1]) * Vector3(0.0, 1.3, 0.0))
		for p: Array in home[3]:
			var at: Transform3D = body.global_transform * Homes.on_wall(f, p[1], p[2])
			_put_dressing(parent, p[0], at)
			var front: Vector3 = at * Vector3(0.0, 0.0, 0.3)
			_keep_clear.append(Vector3(front.x, front.z, 1.0))
			_taken.append(Vector3(at.origin.x, at.origin.z, 1.0))


func _put_dressing(parent: Node3D, piece: String, at: Transform3D) -> void:
	_put_town(parent, "dress_" + piece, at.origin, 0.0)
	(parent.get_child(-1) as Node3D).transform = at


## One of the city's own models, exactly there.
func _put_town(parent: Node3D, piece: String, at: Vector3, degrees: float, size: float = 1.0) -> void:
	var node := (load(TOWN % piece) as PackedScene).instantiate() as Node3D
	node.name = "%s_%d" % [piece, _counts.get(piece, 0)]
	node.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(degrees)).scaled(Vector3.ONE * size), at)
	parent.add_child(node)
	node.owner = _root
	_counts[piece] = _counts.get(piece, 0) + 1


func _group(label: String) -> Node3D:
	var node := Node3D.new()
	node.name = label
	_root.add_child(node)
	node.owner = _root
	return node


func _read_level() -> void:
	for obstacle: NavigationObstacle3D in _gp.get_node("NavSource/BlockerFootprints").get_children():
		var outline := PackedVector2Array()
		for v: Vector3 in obstacle.vertices:
			var p: Vector3 = obstacle.global_transform * v
			outline.append(Vector2(p.x, p.z))
		_solid.append(Geometry2D.offset_polygon(outline, 0.1)[0]) # the outline is a hair smaller than the walls
	for loop: Node in _gp.get_node("Patrols").get_children():
		var line := PackedVector2Array()
		for point: Node3D in loop.get_children():
			line.append(Vector2(point.global_position.x, point.global_position.z))
		_loops.append(line)
	for part: Node in _gp.get_node("NavSource").find_children("*", "StaticBody3D", true, false):
		var label: String = part.name
		if label.contains("Ramp") or label.contains("Landing") or label.contains("Bridge"):
			_clear(part as Node3D, 3.4 if label.contains("Ramp") else 2.6)
		if label.begins_with("RiverRamp"): # all the way up
			for z: float in [-2.0, -4.0, -6.0]:
				var p: Vector3 = (part as Node3D).global_transform * Vector3(0.0, 0.0, z)
				_keep_clear.append(Vector3(p.x, p.z, 1.8))
	_clear(_gp.find_child("Shrine", true, false) as Node3D, 2.6)
	if _level == "city_common": # the guards' path bends here, off the straight line between two points
		var bend: Vector3 = _wedge("East", 0.8, 0.0, 122.2)
		_keep_clear.append(Vector3(bend.x, bend.z, 1.5))
	_clear(_gp.find_child("ShortcutGate", true, false) as Node3D, 2.8)
	for part: Node in _gp.get_node("Blockers").find_children("*", "StaticBody3D", true, false):
		var label: String = part.name
		for door: Vector2 in Paint.DOORS.get(part.scene_file_path.get_file().get_basename(), []) as Array:
			var step: Vector3 = (part as Node3D).global_transform * Vector3(door.x, 0.0, door.y)
			_keep_clear.append(Vector3(step.x, step.z, 0.9))
		if label.contains("Gate"):
			_clear(part as Node3D, 3.6)
		elif label.contains("Stall") or label.contains("Well"):
			_clear(part as Node3D, 2.4)
		elif label.contains("Crate") or label.contains("Lantern"):
			_clear(part as Node3D, 1.0)


func _clear(node: Node3D, radius: float) -> void:
	_keep_clear.append(Vector3(node.global_position.x, node.global_position.z, radius))


func _free(p: Vector3, on_floor: bool = true) -> bool:
	var q := Vector2(p.x, p.z)
	for c: Vector3 in _keep_clear:
		if q.distance_to(Vector2(c.x, c.y)) < c.z:
			return false
	if not on_floor:
		return true
	for outline: PackedVector2Array in _solid:
		if Geometry2D.is_point_in_polygon(q, outline):
			return false
	for line: PackedVector2Array in _loops:
		for i: int in line.size():
			if q.distance_to(Geometry2D.get_closest_point_to_segment(q, line[i], line[(i + 1) % line.size()])) < PATROL_CLEAR:
				return false
	return _on_ground(q)


## Inside the district's outline and not over the river or its crumbling edge.
func _on_ground(q: Vector2) -> bool:
	for deg: float in WEDGES.values():
		var p: Vector2 = q.rotated(deg_to_rad(deg)) # into the wedge's own grid
		if p.y > 90.4 and p.y < 159.6 and absf(p.x) < tan(deg_to_rad(15.0)) * p.y - (0.3 if signf(p.x) == signf(deg) else 0.0):
			return deg > 0.0 or absf(p.x) > 3.2 + Shape.LIP
	return false


func _pick(table: Dictionary) -> String:
	var roll: float = _rng.randf()
	for piece: String in table:
		roll -= table[piece]
		if roll < 0.0:
			return piece
	return ""


func _floor_at(p: Vector3) -> Dictionary:
	var ray := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 1.2, p + Vector3.DOWN * 1.2)
	ray.exclude = _not_floor
	ray.collision_mask = ~Roots.LAYER
	return root.world_3d.direct_space_state.intersect_ray(ray)


## `as_is` = not on the ground: it stays where it was put.
func _put(parent: Node3D, piece: String, xf: Transform3D, as_is: bool = false) -> void:
	if piece.is_empty():
		return
	var hit: Dictionary = {} if as_is else _floor_at(xf.origin)
	if piece in FLAT and not as_is:
		if hit.is_empty() or (hit["normal"] as Vector3).y < 0.8: # over the river, or on the face of its bank
			return
		xf = Transform3D(Basis(Quaternion(Vector3.UP, hit["normal"] as Vector3)) * xf.basis, hit["position"] as Vector3)
	elif not hit.is_empty(): # on the ground as it really lies, a little way in
		xf.origin = (hit["position"] as Vector3) + Vector3.DOWN * 0.02
	var node := (load(DIR + piece + ".tscn") as PackedScene).instantiate() as Node3D
	if piece != "land_around":
		xf = _rooted(node, xf)
		if xf.basis.y.is_zero_approx(): # nowhere to stand
			node.free()
			return
	node.name = "%s_%d" % [piece, _counts.get(piece, 0)]
	node.transform = xf
	_planted.append(Vector2(xf.origin.x, xf.origin.z))
	parent.add_child(node)
	node.owner = _root
	_counts[piece] = _counts.get(piece, 0) + 1


## Down or smaller until no root hangs in the air: a patch is flat, and the ground bends under it. All zero when nothing fits.
func _rooted(plant: Node3D, xf: Transform3D) -> Transform3D:
	var top: float = xf.origin.y
	for i: int in 8:
		var worst: float = 0.0
		for gap: float in Roots.gaps(plant, xf, root.world_3d.direct_space_state):
			worst = maxf(worst, gap)
		if worst <= ROOT_SHOWS:
			return xf
		if xf.origin.y - worst + ROOT_SHOWS > top - 0.05: # its other side goes a little deeper
			xf.origin.y -= worst - ROOT_SHOWS + 0.005
		else:
			xf.basis = xf.basis.scaled_local(Vector3.ONE * 0.75)
	return Transform3D(Basis.from_scale(Vector3.ZERO), xf.origin)


func _plant(parent: Node3D, piece: String, p: Vector3, yaw: float, size: float, on_floor: bool = true) -> void:
	if _free(p, on_floor) and not _floor_at(p).is_empty(): # not where the river bank has crumbled away
		_put(parent, piece, Transform3D(Basis(Vector3.UP, yaw).scaled(Vector3.ONE * size), p))


func _wedge(which: String, u: float, y: float, r: float) -> Vector3:
	return Vector3(u, y, r).rotated(Vector3.UP, deg_to_rad(WEDGES[which]))


func _river(parent: Node3D) -> void:
	var turn: float = deg_to_rad(WEDGES["West"])
	for side: float in [-1.0, 1.0]:
		var r: float = 91.5
		while r < 159.0: # the middle 3 m of the bed stay open: it is the low route
			var y := -2.7
			if (side < 0.0 or r < 108.0 or r > 113.0):
				_plant(parent, _pick({"reeds": 0.34, "cattails": 0.16, "sedge": 0.16, "arrowhead": 0.08, "driftwood": 0.09, "cobbles": 0.18}), _wedge("West", side * _rng.randf_range(2.35, 2.55), y, r), turn + PI / 2 + _rng.randf_range(-0.15, 0.15), _rng.randf_range(0.85, 1.05), false)
			r += _rng.randf_range(1.3, 1.9)
		r = 91.0
		while r < 159.0: # bank tops
			var piece: String = _pick({"susuki": 0.13, "dwarf_bamboo": 0.09, "cogon_grass": 0.16, "short_grass": 0.16, "sedge": 0.08, "mugwort": 0.05, "cocklebur": 0.06, "bush_clover": 0.03})
			_plant(parent, piece, _wedge("West", side * _rng.randf_range(4.0, 4.9), 0.0, r), turn + PI / 2, _rng.randf_range(0.7, 0.95))
			r += _rng.randf_range(0.9, 1.6)
	for i: int in 9:
		_plant(parent, "cobbles", _wedge("West", _rng.randf_range(-1.2, 1.2), -2.7, _rng.randf_range(100.0, 156.0)), _rng.randf() * TAU, _rng.randf_range(0.8, 1.2), false)


## Weeds along the foot of every wall, in runs with bare earth between them, never in front of a door.
func _walls(parent: Node3D) -> void:
	for body: Node in _gp.get_node("Blockers").find_children("*", "StaticBody3D", true, false):
		var file: String = body.scene_file_path.get_file().get_basename()
		if not HOUSES.has(file):
			continue
		var house := body as Node3D
		var who: String = _household.get(String(body.name), "")
		if who in Homes.SWEPT:
			continue
		var half: Vector2 = HOUSES[file][0]
		var lush: float = LUSH[_part(house.global_position)] if _level == "city_common" else 1.0
		for wall: Vector2 in [Vector2(0, 1), Vector2(0, -1), Vector2(1, 0), Vector2(-1, 0)]:
			var length: float = half.x if wall.x == 0.0 else half.y
			var t: float = -length + _rng.randf_range(0.0, 1.5)
			while t < length:
				var stop: float = minf(t + _rng.randf_range(0.8, 2.8), length)
				while t < stop:
					if not _at_door(file, wall, t):
						var piece: String = "hop_mound" if wall.y < 0.0 and _rng.randf() < 0.04 else "wall_asters" if _rng.randf() < 0.05 else _pick(WALL_WEEDS)
						var local: Vector2 = wall * (half + Vector2.ONE * _rng.randf_range(0.30, 0.62)) + Vector2(wall.y, wall.x).abs() * t
						_plant(parent, piece, house.global_transform * Vector3(local.x, 0.0, local.y), house.global_rotation.y + atan2(wall.x, wall.y), _rng.randf_range(0.42, 0.55) if piece == "hop_mound" else _rng.randf_range(0.5, 0.9) * maxf(lush, 1.3 if who in Homes.RUN_DOWN else 1.0))
					t += _rng.randf_range(0.45, 0.75)
				t += _rng.randf_range(0.9, 2.6) / lush


func _at_door(file: String, wall: Vector2, t: float) -> bool:
	return (HOUSES[file] as Array).slice(1).any(func(door: Array) -> bool: return door[0] == wall and absf(t - (door[1] as float)) < (door[2] as float))


## Grass in runs where nobody steps: along the shoulders of the worn streets and the lips of the ditches.
func _edges(parent: Node3D) -> void:
	for loop: PackedVector2Array in _loops:
		for side: float in [-1.0, 1.0]:
			_run_along(parent, loop + PackedVector2Array([loop[0]]), side, 2.3, 3.4, Vector2(3.0, 9.0), 0.75)
	for ditch: Array in Shape.DITCHES:
		var line := PackedVector2Array()
		for corner: Vector2 in ditch.slice(1):
			var p: Vector3 = _wedge(ditch[0], corner.x, 0.0, corner.y)
			line.append(Vector2(p.x, p.z))
		for side: float in [-1.0, 1.0]:
			_run_along(parent, line, side, 0.75, 1.15, Vector2(0.6, 2.2), 0.8)
		if _level == "city_common":
			_run_along(parent, line, 1.0 if _rng.randf() < 0.5 else -1.0, 0.45, 0.6, Vector2(1.0, 3.0), 0.95, {"ditch_buckwheat": 1.0}, 1.5)
		_run_along(parent, line, 1.0, -0.15, 0.15, Vector2(3.0, 7.0), 0.6, {"sedge": 0.35, "litter_stones": 0.35, "litter_sherds": 0.15, "litter_twigs": 0.15})


## `near`..`far` metres to one side of a line; `gap` = bare ground between runs.
func _run_along(parent: Node3D, line: PackedVector2Array, side: float, near: float, far: float, gap: Vector2, size: float, table: Dictionary = EDGE_WEEDS, every: float = 0.6) -> void:
	var left: float = _rng.randf_range(gap.x, gap.y)
	var stop := false
	for i: int in line.size() - 1:
		var along: Vector2 = (line[i + 1] - line[i]).normalized()
		var length: float = line[i].distance_to(line[i + 1])
		var t := 0.0
		while t < length:
			if left <= 0.0:
				stop = not stop
				left = _rng.randf_range(2.0, 6.0) * every if stop else _rng.randf_range(gap.x, gap.y)
			if stop:
				var p: Vector2 = line[i] + along * t + along.orthogonal() * side * _rng.randf_range(near, far)
				_plant(parent, _pick(table), Vector3(p.x, _ground, p.y), atan2(along.x, along.y) + (PI / 2 if every > 1.0 else 0.0) + _rng.randf_range(-0.4, 0.4) * minf(1.0, 0.6 / every), size * _rng.randf_range(0.75, 1.2))
			var step: float = every * _rng.randf_range(0.75, 1.33)
			t += step
			left -= step


## What people drop and the wind leaves: straw under the eaves, chips and sherds behind the houses, stones where rain runs down the
## street, twigs under trees and brush fences.
func _litter(parent: Node3D) -> void:
	for body: Node in _gp.get_node("Blockers").find_children("*", "StaticBody3D", true, false):
		var file: String = body.scene_file_path.get_file().get_basename()
		var at := body as Node3D
		var drops: Array = []
		if HOUSES.has(file) and not _household.get(String(body.name), "") in Homes.SWEPT:
			var half: Vector2 = HOUSES[file][0]
			drops = [["litter_straw", 0.55, Vector2(_rng.randf_range(-half.x, half.x), (half.y + 0.95) * (1.0 if _rng.randf() < 0.5 else -1.0))], ["litter_straw", 0.35, Vector2((half.x + 0.9) * (1.0 if _rng.randf() < 0.5 else -1.0), _rng.randf_range(-half.y, half.y))],
				["litter_wood", 0.30, Vector2(_rng.randf_range(-half.x, half.x), -half.y - 1.2)], ["litter_sherds", 0.25, Vector2(_rng.randf_range(-half.x, half.x), -half.y - 1.5)]]
			if file == "house_mid_lean": # the woodworker's own
				drops += [["litter_wood", 1.0, Vector2(4.6, 1.9)], ["litter_wood", 1.0, Vector2(6.6, 0.4)], ["litter_wood", 1.0, Vector2(4.4, -0.6)]]
		elif file.begins_with("market_stall"):
			drops = [["litter_straw", 0.5, Vector2(_rng.randf_range(-1.2, 1.2), 1.5)]]
		elif file in ["brush_fence", "brush_fence_fallen"]:
			drops = [["litter_twigs", 0.5, Vector2(_rng.randf_range(-0.6, 0.6), 0.7)]]
		elif at.get_parent().name == "Trees":
			drops = [["litter_twigs", 1.0, Vector2(1.3, 0.4)], ["litter_twigs", 0.7, Vector2(-0.7, -1.5)]]
		for drop: Array in drops:
			if _rng.randf() < (drop[1] as float):
				var p: Vector3 = at.global_transform * Vector3((drop[2] as Vector2).x, 0.0, (drop[2] as Vector2).y)
				if _on_ground(Vector2(p.x, p.z)) and not _in_wall(p, body as StaticBody3D):
					_put(parent, drop[0] as String, Transform3D(Basis(Vector3.UP, _rng.randf() * TAU).scaled(Vector3.ONE * _rng.randf_range(0.8, 1.15)), Vector3(p.x, _ground, p.z)))
	for loop: PackedVector2Array in _loops:
		for i: int in loop.size():
			var a: Vector2 = loop[i]
			var b: Vector2 = loop[(i + 1) % loop.size()]
			_strew(parent, a, b, {"litter_stones": 0.75, "litter_straw": 0.25}, Vector2(4.0, 11.0))
	var lane: Array = [_wedge("East", 10.0, 0.0, 126.0), _wedge("East", 10.0, 0.0, 156.0)] # up the market, where most is dropped
	_strew(parent, Vector2(lane[0].x, lane[0].z), Vector2(lane[1].x, lane[1].z), {"litter_straw": 0.45, "litter_sherds": 0.25, "litter_stones": 0.30}, Vector2(1.2, 3.6))
	var gap: Array = [_wedge("East", 6.4, 0.0, 140.8), _wedge("East", 0.0, 0.0, 140.6)] # and under the roof across the gap
	_strew(parent, Vector2(gap[0].x, gap[0].z), Vector2(gap[1].x, gap[1].z), {"litter_straw": 0.6, "litter_sherds": 0.2, "litter_stones": 0.2}, Vector2(1.0, 2.5))


## Inside the walls of another building than `own`.
func _in_wall(p: Vector3, own: StaticBody3D) -> bool:
	var at := PhysicsPointQueryParameters3D.new()
	at.position = p + Vector3.UP * 0.6
	at.exclude = [own.get_rid()]
	at.collision_mask = ~Roots.LAYER
	return not root.world_3d.direct_space_state.intersect_point(at, 1).is_empty()


## Litter along a street from a to b, `gap` metres apart.
func _strew(parent: Node3D, a: Vector2, b: Vector2, table: Dictionary, gap: Vector2) -> void:
	var t: float = _rng.randf_range(1.0, gap.x + 1.0)
	while t < a.distance_to(b):
		var p: Vector2 = a.move_toward(b, t) + (b - a).normalized().orthogonal() * _rng.randf_range(-1.7, 1.7)
		if _on_ground(p):
			_plant(parent, _pick(table), Vector3(p.x, _ground, p.y), atan2((b - a).x, (b - a).y) + PI / 2, _rng.randf_range(0.7, 1.1), false)
		t += _rng.randf_range(gap.x, gap.y)


## Tufts on the open ground feet leave alone, wherever nothing else grows yet: without them the green swells look mown.
func _open(parent: Node3D) -> void:
	var ground: ShaderMaterial = (_gp.get_node("NavSource/WedgeEast/Floor_East/Mesh") as MeshInstance3D).get_active_material(0) as ShaderMaterial
	var rect: Vector4 = ground.get_shader_parameter("mask_rect")
	var mask: Image = (ground.get_shader_parameter("mask_tex") as Texture2D).get_image()
	for i: int in 2600:
		var spot: Vector3 = _wedge("East" if _rng.randf() < 0.5 else "West", _rng.randf_range(-42.0, 42.0), 0.0, _rng.randf_range(91.0, 159.0))
		var at := Vector2(spot.x, spot.z)
		if not _on_ground(at) or not _free(spot) or Array(_planted).any(func(p: Vector2) -> bool: return p.distance_to(at) < 1.9):
			continue
		var painted: Color = mask.get_pixelv(Vector2i((at - Vector2(rect.x, rect.y)) / Vector2(rect.z, rect.w) * Vector2(mask.get_size())))
		if painted.r > 0.35 or painted.g > 0.9 or _rng.randf() < 0.3: # paths and puddles; and some stays bare
			_planted.append(at)
			continue
		var lush: float = LUSH[_part(spot)]
		for k: int in _rng.randi_range(2, 5):
			var p: Vector2 = at + Vector2.from_angle(_rng.randf() * TAU) * _rng.randf_range(0.0, 0.9)
			_plant(parent, _pick(TALL_WEEDS if lush > 1.2 and _rng.randf() < 0.45 else OPEN_WEEDS), Vector3(p.x, _ground, p.y), _rng.randf() * TAU, _rng.randf_range(0.5, 1.0))


## The earth bank under the middle wall: grass hanging over its top, weeds and fallen crumbs along its foot.
func _bank(parent: Node3D) -> void:
	for which: String in WEDGES:
		var ends: Array[Vector3] = [_wedge(which, -23.6, 0.0, 90.0), _wedge(which, 23.6, 0.0, 90.0)]
		_run_along(parent, PackedVector2Array([Vector2(ends[0].x, ends[0].z), Vector2(ends[1].x, ends[1].z)]), -1.0, 0.55, 0.95, Vector2(0.8, 3.2), 0.85, BANK_WEEDS)
		var u := -23.6
		while u < 23.6:
			var top: Vector3 = _wedge(which, u, 3.0, 90.06)
			var size: float = _rng.randf_range(0.55, 0.95)
			if _rng.randf() < 0.55 and _free(top, false): # squeezed flat against the fence behind it
				_put(parent, _pick({"cogon_grass": 0.55, "fountain_grass": 0.2, "short_grass": 0.25}), Transform3D(Basis(Vector3.UP, deg_to_rad(WEDGES[which])) * Basis.from_scale(Vector3(size, size, 0.22)), top), true)
			u += _rng.randf_range(0.5, 1.5)


func _fences(parent: Node3D, table: Dictionary, vines: float) -> void:
	for body: Node in _gp.get_node("Blockers").find_children("*", "StaticBody3D", true, false):
		var run := body as Node3D
		if not run.scene_file_path.ends_with("palisade_run_4m.tscn") or run.global_position.y > 0.5:
			continue
		for side: float in [1.0, -1.0]:
			var out: Vector3 = run.global_basis.z * side
			var facing: float = atan2(out.x, out.z)
			if not _on_ground(Vector2(run.global_position.x, run.global_position.z) + Vector2(out.x, out.z)):
				continue
			if _cloaked.get(String(run.name), 0.0) == side:
				continue
			if _rng.randf() < vines:
				_plant_flush(parent, "hop_fence", _down(run.global_position + out * 0.21), facing, _rng.randf_range(0.85, 1.05), run.global_position + out * 1.0)
				continue
			for t: float in [-1.0, 1.0]:
				var piece: String = _pick(table)
				_plant(parent, piece, _down(run.global_position) + out * (0.95 if piece in ["deutzia_hedge", "paper_mulberry", "dwarf_bamboo", "susuki"] else 0.65) + run.global_basis.x * (t + _rng.randf_range(-0.3, 0.3)), facing, _rng.randf_range(0.75, 1.0))


func _down(p: Vector3) -> Vector3:
	return Vector3(p.x, _ground, p.z)


## For a piece that touches a wall: `probe`, in front of it, has to be free instead.
func _plant_flush(parent: Node3D, piece: String, p: Vector3, yaw: float, size: float, probe: Vector3) -> void:
	if _free(probe):
		_put(parent, piece, Transform3D(Basis(Vector3.UP, yaw).scaled(Vector3.ONE * size), p))


## What grows inside the fenced plots beside the houses (Blockers/Plots). A plot's house wall is at x = -1.5.
func _plots(parent: Node3D) -> void:
	for plot: Node3D in _gp.get_node("Blockers/Plots").get_children():
		var crop: String = CROPS.get(String(plot.name), "melon_vine")
		for t: float in [-0.98, 0.98]:
			var turn: float = _rng.randf() * TAU if crop == "melon_vine" else 0.0
			_put(parent, crop, plot.global_transform * Transform3D(Basis(Vector3.UP, turn).scaled(Vector3.ONE * _rng.randf_range(0.86, 0.95)), Vector3(0.45 if crop == "hemp_plants" else 0.0, 0.0, t)))
		if crop == "hemp_plants":
			_put(parent, "hemp_bundles", plot.global_transform * Transform3D(Basis(Vector3.UP, PI / 2), Vector3(-1.46, 0.0, 0.9)))
		else: # gourds climb the outside of the first fence still standing
			for fence: Node3D in plot.get_children():
				if fence.scene_file_path.ends_with("brush_fence.tscn"):
					var out: Vector3 = plot.global_basis * Vector3(signf(fence.position.x), 0.0, 0.0)
					_put(parent, "gourd_fence", Transform3D(Basis(Vector3.UP, atan2(out.x, out.z)), fence.global_position + out * 0.12))
					break


## Single trees behind the fences: the plain was nearly treeless, so there are few and they stand apart.
func _outside(parent: Node3D) -> void:
	for spot: Array in [["hackberry", "East", 49.0, 141.0, 0.0], ["oak_large", "East", 40.0, 112.0, 0.0], ["willow_bank", "West", -4.0, 167.0, -2.0], ["willow_bank", "West", 5.5, 173.0, -2.0],
			["oak_large", "West", -49.0, 150.0, 0.0], ["oak_large", "West", -53.5, 143.0, 0.0], ["cedar_tall", "West", -37.0, 101.0, 0.0], ["hackberry", "East", -12.0, 176.0, -2.0], ["peach", "East", 38.0, 118.5, 0.0], ["wild_mulberry", "East", 47.0, 152.0, 0.0], ["wild_mulberry", "West", -46.5, 157.0, 0.0], ["chestnut", "East", 43.0, 130.0, 0.0], ["chestnut", "West", -43.0, 116.0, 0.0]]:
		_put(parent, spot[0], Transform3D(Basis(Vector3.UP, _rng.randf() * TAU).scaled(Vector3.ONE * _rng.randf_range(0.92, 1.12)), _wedge(spot[1], spot[2], spot[4], spot[3])))
