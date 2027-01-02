extends SceneTree
## Headless smoke test for the city's Common ring greybox (docs/CITY.md). Loads
## scenes/levels/city_common/CityCommon.tscn and checks that: both navmeshes are baked with
## the current profiles, after the last move of a blocker, and have no polygons inside one; the
## level's edges and the fences beside the shut shortcut are closed as high as she can jump; the stronghold is in
## sight from the arrival point, the market and the rooftops; every patrol loop is walkable;
## the closed shortcut leaves only the long way from the yard to the shrine, it opens only
## from the yard side and then makes the way short; and the heroine really walks (input, not
## teleport) the street, rooftop and river routes from the outer gate to the middle gate.
## Also checks each kind of small house and the three better-off houses: the model, shared materials
## and LODs are there, the ridge sits on the collision roof and the wall box has its size; that the scenery is there and blocks nothing it shouldn't;
## that the market's mouth is tight but passable, with its lofts above her camera;
## that rain stops at roofs and one weather drifts into the next;
## and that the ground she sees, walks on and that was painted are the same, with nothing hanging above it. Fails on any engine/script error, and on a frame-budget timeout instead of hanging.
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
	"res://scenes/world/city/house_small_low.tscn",
	"res://scenes/world/city/house_small_tall.tscn",
	"res://scenes/world/city/house_small_side_tall.tscn",
]
const HOUSE_COPIES: int = 40
const HOUSE_WALLS: Vector3 = Vector3(6.0, 2.6, 5.0) ## low and tall copies: 0.9 and 1.1 times the height
## The better-off houses and their main wall box.
const MID_HOUSES: Dictionary[String, Vector3] = {
	"res://scenes/world/city/house_mid_corner.tscn": Vector3(4.4, 2.6, 5.5),
	"res://scenes/world/city/house_mid_lean.tscn": Vector3(6.5, 2.6, 6.0),
	"res://scenes/world/city/house_mid_hood.tscn": Vector3(7.0, 2.6, 6.0),
}
const MID_HOUSE_COPIES: int = 7
const Roots: GDScript = preload("res://scripts/world/roots.gd")
const Homes: GDScript = preload("res://scenes/world/scenery/_build/homes.gd")
const Layout: GDScript = preload("res://scenes/world/city/_build/layout_common.gd")
const NavmeshBuilder: GDScript = preload("res://scripts/levels/rebuild_zone01_navmesh.gd")

var _title: String = "CITY COMMON"
var _max_run_frames: int = 12000
var _failures: int = 0
var _camera_far: int = 0 ## frames walked with the camera 2.5 m or more from her, of _camera_seen
var _camera_seen: int = 0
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
	await _wait_for_navigation()
	_expect((_player.get_node("Rest") as PlayerRest).respawn_shrine == _shrine, "the plaza shrine is the start respawn point")
	await _test_weather(level.get_node("TEMP_PlaceholderLighting") as Node3D)
	_test_houses()
	_test_navmeshes()
	_test_scenery(level.get_node("CityCommon_Scenery"), ["WedgeEast/Floor_East", "WedgeWest/Floor_WestBank", "WedgeWest/Floor_MidBank", "WedgeWest/Floor_RiverBed"])
	_test_ground(level.get_node("CityCommon_Scenery"))
	_test_bank()
	for wedge: float in [15.0, -15.0]:
		_test_edge("inner", wedge, Vector2(-23.9, 89.8), Vector2(23.9, 89.8), 8.6)
		_test_edge("outer", wedge, Vector2(-42.6, 160.0), Vector2(42.6, 160.0), 5.4)
		_test_edge("side", wedge, Vector2(24.12, 90.0) * Vector2(signf(wedge), 1.0), Vector2(42.87, 160.0) * Vector2(signf(wedge), 1.0), 5.4)
	# Nor can she jump past the shut shortcut: from the shrine's tree or from the roofs beside the yard.
	_test_edge("shortcut", 0.0, Vector2(0.0, 93.0), Vector2(0.0, 118.0), 9.0)
	_test_edge("yard", -15.0, Vector2(3.2, 114.0), Vector2(30.4, 114.0), 9.0)
	_test_landmark(["Arrival", "Market", "HighRoof"])
	_test_loops("Patrols")
	_test_wells()
	_test_animals(level.get_node("CityCommon_Scenery/Animals") as Node3D)
	_test_pockets()
	_test_closed_shortcut()
	await _walk_route("street", ["Arrival", "Market", "RingStreet", "StreetVia", "Yard", "MiddleGate"])
	await _walk_route("rooftop", ["Arrival", "HighStart", "HighRoof", "HighRiver", "HighEnd", "MiddleGate"])
	await _walk_route("river", ["Arrival", "LowStart", "LowBed", "LowEnd", "MiddleGate"])
	_expect(_camera_far >= 0.9 * _camera_seen, "the camera has room on the walked routes (2.5 m or more on %.0f%%)" % (100.0 * _camera_far / _camera_seen))
	await _test_open_shortcut()
	await _test_roots(level.get_node("CityCommon_Scenery"))
	_test_overhead(level.get_node("CityCommon_Scenery/Overhead"))
	_test_homes(level.get_node("CityCommon_Scenery/Homes"))
	_test_squeeze()
	_finish()


func _test_weather(light: Node3D) -> void:
	var weather: Node3D = light.get_node("Weather") as Node3D
	var wind: Node = root.get_node("Wind") # by path: --script compiles this before autoloads have names
	var moods: Array = light.get("moods")
	var tries: int = 0
	while not weather.roofs_mapped() and tries < 300:
		tries += 1
		await physics_frame
	_expect(weather.roofs_mapped(), "the roofs are mapped for the rain (%d frames)" % tries)
	var house: Node3D = _gp.find_children("*", "Node3D", true, false).filter(func(n: Node) -> bool: return n.scene_file_path == HOUSES[0])[0] as Node3D
	var street: Vector3 = _player.global_position
	_expect(weather.roof_at(house.global_position) > house.global_position.y + 2.5, "rain stops at a house's roof (%.1f)" % weather.roof_at(house.global_position))
	_expect(absf(weather.roof_at(street) - street.y) < 1.0, "and reaches the open street (%.1f, she stands at %.1f)" % [weather.roof_at(street), street.y])
	var wall: Node3D = _gp.get_node("Boundary_Invisible/East/BankShape") as Node3D
	var wet_wall: bool = true
	for u: int in range(-20, 21):
		wet_wall = wet_wall and weather.roof_at(wall.global_transform * Vector3(u, 0.0, 0.0)) < 8.5
	_expect(wet_wall, "rain falls through the invisible walls")
	var dripping: int = weather.find_children("*", "MultiMeshInstance3D", false, false).size()
	_expect(dripping == 4, "rain, splashes, leaves and eave drips are there (%d)" % dripping)
	light.show_mood(0)
	_expect(weather.rain_now() == 0.0, "the evening is dry")
	light.mood = 3
	light._process(light.CHANGE_SECONDS * 0.4)
	_expect(weather.rain > 0.05 and weather.rain < 0.95 and wind.strength > moods[0].wind and wind.strength < moods[3].wind, "rain and wind come on gradually (rain %.2f, wind %.2f)" % [weather.rain, wind.strength])
	light._process(light.CHANGE_SECONDS)
	_expect(is_equal_approx(weather.rain, moods[3].rain) and is_equal_approx(wind.strength, moods[3].wind), "and arrive (rain %.2f, wind %.2f)" % [weather.rain, wind.strength])
	weather._process(weather.SOAK_SECONDS / 3.0)
	_expect(weather.wet_now() > 0.05 and weather.wet_now() < 0.5, "the ground takes longer to soak (%.2f)" % weather.wet_now())
	weather._process(weather.SOAK_SECONDS)
	_expect(is_equal_approx(weather.wet_now(), moods[3].wetness), "and soaks through (%.2f)" % weather.wet_now())
	light.show_mood(0)
	var windows: Node3D = light.get_node("Windows") as Node3D
	light.show_mood(1)
	_expect(moods[1].night == 1.0 and windows.count() >= 25, "windows light the streets at night (%d)" % windows.count())
	var dark: int = 0
	for home: String in Homes.HOMES:
		if Homes.HOMES[home][0] == "empty":
			var dead: Node3D = _gp.find_child(home, true, false) as Node3D
			dark += int(dead != null and not windows.at_home(dead.global_position))
	_expect(dark == 2, "nobody lights a fire in the empty houses (%d dark)" % dark)
	light.show_mood(0)


func _test_houses() -> void:
	var total: int = 0
	for path: String in HOUSES:
		total += _test_copies(path, HOUSE_WALLS * Vector3(1.0, 0.9 if path.contains("_low") else 1.1 if path.contains("_tall") else 1.0, 1.0))
	_expect(total == HOUSE_COPIES, "every small-house spot is filled (%d)" % total)
	total = 0
	for path: String in MID_HOUSES:
		total += _test_copies(path, MID_HOUSES[path])
	_expect(total == MID_HOUSE_COPIES, "every better-off house stands in its place (%d)" % total)


func _test_copies(path: String, walls: Vector3) -> int:
	var kind: String = path.get_file().get_basename()
	var copies: Array[Node] = _gp.get_node("Blockers").find_children("*", "StaticBody3D", true, false).filter(
		func(b: Node) -> bool: return b.scene_file_path == path)
	_expect(not copies.is_empty(), "the district has %s (%d)" % [kind, copies.size()])
	if not copies.is_empty():
		_test_house(kind, copies[0], walls)
	return copies.size()


func _test_house(kind: String, house: Node, walls: Vector3) -> void:
	var box: BoxShape3D = (house.get_node("WallsShape") as CollisionShape3D).shape as BoxShape3D
	_expect(box != null and box.size.is_equal_approx(walls) and house.has_node("RoofShape"), "%s keeps the greybox's collision" % kind)
	var models: Array[Node] = house.find_children("*", "MeshInstance3D", true, false)
	var mesh: Mesh = (models[0] as MeshInstance3D).mesh if models.size() == 1 else null
	_expect(mesh != null and mesh.get_surface_count() == 2, "%s is one mesh with two surfaces" % kind)
	if mesh == null:
		return
	var roof: float = 0.0
	var roof_shape: CollisionShape3D = house.get_node("RoofShape") as CollisionShape3D
	for p: Vector3 in (roof_shape.shape as ConvexPolygonShape3D).points:
		roof = maxf(roof, (roof_shape.transform * p).y)
	var over: float = ((house.get_node("Model") as Node3D).transform * mesh.get_aabb()).end.y - roof
	_expect(over > 0.04 and over < 0.15, "%s's ridge sits on its collision roof (%.2f m above)" % [kind, over])
	for i: int in mesh.get_surface_count():
		var mat: ShaderMaterial = mesh.surface_get_material(i) as ShaderMaterial
		var textured: bool = mat != null
		for t: String in ["albedo_tex", "normal_tex", "orm_tex"]:
			textured = textured and mat.get_shader_parameter(t) is Texture
		var lods: int = (RenderingServer.mesh_get_surface(mesh.get_rid(), i).get("lods", []) as Array).size()
		_expect(textured and lods >= 1, "%s surface %d uses a textured shared material and has LODs (%d)" % [kind, i, lods])


func _test_navmeshes() -> void:
	var blockers: Array[Node] = _gp.get_node("Blockers").find_children("*", "StaticBody3D", true, false)
	_expect(blockers.size() > 100, "the district has its blockers (%d)" % blockers.size())
	var stale: Array[String] = _stale_footprints()
	_expect(stale.is_empty(), "every blocker stands where the navmesh was baked around it (else rebake; %d: %s)" % [stale.size(), stale.slice(0, 3)])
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


## Plants are looks only: what she can bump into has to be under Blockers, where the navmesh is cut around it.
func _test_scenery(scenery: Node, floors: Array[String]) -> void:
	_expect(scenery.find_children("*", "MeshInstance3D", true, false).size() > 500, "the district is planted")
	var land: Node = scenery.get_node_or_null("land_around_0")
	_expect(land != null and land.find_children("*", "MultiMeshInstance3D", true, false).size() > 20 and land.find_children("*", "CollisionObject3D", true, false).is_empty(), "the land round the city is there, looks only")
	var in_reach: Array[String] = []
	for body: Node3D in scenery.find_children("*", "StaticBody3D", true, false):
		var at: Vector3 = Vector3(body.global_position.x, 0.0, body.global_position.z)
		if _flat(NavigationServer3D.map_get_closest_point(_nav.human_region.get_navigation_map(), at) - at).length() < 1.5:
			in_reach.append(body.name)
	_expect(in_reach.is_empty(), "no scenery outside Blockers is solid where she can walk (%s)" % [in_reach])
	var solid: Array[Node] = _gp.get_node("Blockers/Trees").get_children()
	if _gp.has_node("Blockers/Plots"):
		solid += _gp.get_node("Blockers/Plots").find_children("*", "StaticBody3D", true, false)
	var uncut: Array[Node] = solid.filter(func(t: Node) -> bool: return (NavmeshBuilder.call("footprint", _gp, t) as Dictionary).is_empty())
	_expect(solid.size() > 12 and uncut.is_empty(), "the navmesh goes round every tree and plot fence (%d, not: %s)" % [solid.size(), uncut])
	for floor_name: String in floors:
		var ground: ShaderMaterial = (_gp.get_node("NavSource/%s/Mesh" % floor_name) as MeshInstance3D).get_active_material(0) as ShaderMaterial
		_expect(ground != null and ground.get_shader_parameter("mask_tex") is Texture2D and ground.get_shader_parameter("clay_tex") is Texture2D,
				"%s has the painted ground" % floor_name)


## The ground she sees, the one she walks on and the painted one are the same (paint_ground.gd ran to its end), buildings and
## blockers stand on it, and nothing planted or dropped hangs in the air or lies inside a house.
func _test_ground(scenery: Node) -> void:
	var floors: Array[Node] = _gp.get_node("NavSource").find_children("Floor_*", "StaticBody3D", true, false)
	var not_floor: Array[RID] = []
	for body: Node in _gp.find_children("*", "CollisionObject3D", true, false):
		if not floors.has(body):
			not_floor.append((body as CollisionObject3D).get_rid())
	for body: Node in floors:
		var seen: PackedVector3Array = (body.get_node("Mesh") as MeshInstance3D).mesh.get_faces()
		var solid := (body.get_node("TopShape" if body.has_node("TopShape") else "Shape") as CollisionShape3D).shape as ConcavePolygonShape3D
		_expect(solid != null and seen == solid.get_faces(), "%s looks the way it feels underfoot" % body.name)
	var ground := (_gp.get_node("NavSource/WedgeEast/Floor_East/Mesh") as MeshInstance3D).get_active_material(0) as ShaderMaterial
	_expect(ground.get_shader_parameter("relief") == 1.0, "the ground's material shows its height")
	var rect: Vector4 = ground.get_shader_parameter("mask_rect")
	var mask: Image = (ground.get_shader_parameter("mask_tex") as Texture2D).get_image()
	var painted_at: Callable = func(p: Vector3) -> float:
		return mask.get_pixelv(Vector2i(Vector2((p.x - rect.x) / rect.z, (p.z - rect.y) / rect.w) * Vector2(mask.get_size())).clamp(Vector2i.ZERO, mask.get_size() - Vector2i.ONE)).a
	var checked: int = 0
	var off: Array[String] = []
	for wedge: float in [15.0, -15.0]:
		for r: float in range(92, 159, 3):
			for u: float in range(-40, 41, 2):
				if absf(u) > tan(deg_to_rad(15.0)) * r - 1.0 or (wedge < 0.0 and absf(u) < 5.5):
					continue
				# Off the mesh's grid: a ray exactly through a corner can slip between the triangles.
				var p: Vector3 = Vector3(u + 0.13, 0.0, r + 0.17).rotated(Vector3.UP, deg_to_rad(wedge))
				var hit: Dictionary = _floor_below(p + Vector3.UP, 3.0, not_floor)
				var painted: float = painted_at.call(p)
				checked += 1
				if hit.is_empty() or absf((hit["position"] as Vector3).y - painted) > 0.08:
					off.append("wedge %d u %d r %d" % [wedge, u, r])
	_expect(checked > 1000 and off.size() < checked * 0.01, "the ground's height is the painted one (%d of %d off: %s)" % [off.size(), checked, off.slice(0, 3)])
	var undermined: Array[String] = []
	var hanging: Array[String] = []
	var homes: Array[RID] = []
	for body: StaticBody3D in NavmeshBuilder.call("find_blocker_bodies", _gp.get_node("Blockers")) as Array[StaticBody3D]:
		var stand: Dictionary = NavmeshBuilder.call("footprint", _gp, body)
		if stand.is_empty() or float(stand["bottom"]) > 2.5 or float(stand["bottom"]) < -1.0: # on top of the bank, or in the river
			continue
		var centre := Vector3((stand["center"] as Vector2).x, 0.0, (stand["center"] as Vector2).y)
		if absf(float(stand["bottom"]) - (painted_at.call(centre) as float)) > 0.1:
			hanging.append(body.name)
		var kind: String = body.scene_file_path.get_file()
		if kind.begins_with("house") or kind == "storehouse.tscn":
			homes.append(body.get_rid())
			for corner: Vector2 in (stand["outline"] as PackedVector2Array) + PackedVector2Array([stand["center"]]):
				var under: Vector2 = (stand["center"] as Vector2).lerp(corner, 0.8)
				if (painted_at.call(Vector3(under.x, 0.0, under.y)) as float) < -0.06 and not undermined.has(String(body.name)):
					undermined.append(body.name)
	_expect(homes.size() > 50 and undermined.is_empty(), "no dip or ditch runs under a building (%d, not: %s)" % [homes.size(), undermined])
	_expect(hanging.is_empty(), "every blocker stands on the ground (not: %s)" % [hanging])
	var floating: Array[String] = []
	var indoors: Array[String] = []
	var pieces: int = 0
	for group: String in ["River", "Houses", "Fences", "Edges", "Litter", "Open"]:
		for piece: Node3D in scenery.get_node(group).get_children():
			pieces += 1
			var inside := PhysicsPointQueryParameters3D.new()
			inside.position = piece.global_position + Vector3.UP * 0.6
			if root.world_3d.direct_space_state.intersect_point(inside).any(func(hit: Dictionary) -> bool: return homes.has(hit["rid"])):
				indoors.append(piece.name)
			if _floor_below(piece.global_position + Vector3.UP * 0.1, 0.16, not_floor).is_empty():
				floating.append(piece.name)
	_expect(pieces > 2000 and floating.is_empty(), "everything on the ground touches it (%d of %d don't: %s)" % [floating.size(), pieces, floating.slice(0, 4)])
	_expect(indoors.is_empty(), "nothing grows or lies inside a house (%d do: %s)" % [indoors.size(), indoors.slice(0, 4)])


## No plant hangs in the air: every root of it, not just its middle, reaches a surface you can see.
func _test_roots(scenery: Node3D) -> void:
	Roots.call("add_surfaces", _gp, root)
	Roots.call("add_surfaces", scenery.get_node("land_around_0"), root)
	await physics_frame
	await physics_frame
	var hanging: Array[String] = []
	var plants: int = 0
	for plant: Node3D in scenery.find_children("*", "Node3D", true, false):
		if plant.scene_file_path.get_base_dir() != "res://scenes/world/scenery" or plant.name == "land_around_0":
			continue
		plants += 1
		if String(plant.name).begins_with("eave_flowers"): # they hang over the thatch: it lies under their inner side
			var ray := PhysicsRayQueryParameters3D.create(plant.to_global(Vector3(0.0, 0.8, -0.12)), plant.to_global(Vector3(0.0, -0.25, -0.12)), Roots.LAYER)
			if root.world_3d.direct_space_state.intersect_ray(ray).is_empty():
				hanging.append("%s has no eave under it" % plant.name)
			continue
		if String(plant.name).begins_with("vine_pole"): # both ends lie on a roof
			for end: float in [-2.55, 2.55]:
				var ray := PhysicsRayQueryParameters3D.create(plant.to_global(Vector3(0.0, 3.45, 0.0)), plant.to_global(Vector3(end, 3.45, 0.0)), Roots.LAYER)
				if root.world_3d.direct_space_state.intersect_ray(ray).is_empty():
					hanging.append("%s has a free end" % plant.name)
			continue
		for gap: float in Roots.call("gaps", plant, plant.global_transform, root.world_3d.direct_space_state) as PackedFloat32Array:
			if gap > Roots.HANGS:
				hanging.append("%s/%s %.2f m" % [plant.get_parent().name, plant.name, gap])
				break
	var heaps: Array[Node] = []
	if scenery.has_node("Mess"):
		heaps = scenery.get_node("Mess").get_children()
	for heap: Node3D in heaps.slice(Layout.MESS.size()): # the first ones stand between things on purpose
		for side: float in [-1.5, 1.5]:
			var ray := PhysicsRayQueryParameters3D.create(heap.to_global(Vector3(0.0, 0.7, 0.3)), heap.to_global(Vector3(side, 0.7, 0.3)), ~Roots.LAYER)
			if not root.world_3d.direct_space_state.intersect_ray(ray).is_empty():
				hanging.append("%s runs into a wall" % heap.name)
	_expect(plants > 1000 and hanging.is_empty(), "no plant hangs in the air, no pole or heap ends wrong (%d of %d do: %s)" % [hanging.size(), plants, hanging.slice(0, 5)])


## Every building wears its wood look, and what households hung on or laid on it touches it. After _test_roots: it needs its surfaces.
func _test_homes(homes: Node3D) -> void:
	for path: String in ["res://assets/env/city_house_small/MAT_city_timber.tres", "res://assets/env/city_house_mid/MAT_city_mid_timber.tres", "res://scenes/world/city/MAT_town_timber.tres"]:
		var timber := load(path) as ShaderMaterial
		var its_map := timber.get_shader_parameter("look_map") as Texture2D
		var sheets := timber.get_shader_parameter("albedo_tex") as TextureLayered
		_expect(its_map != null and its_map.resource_path == "res://scenes/world/city/look_map.res" and sheets != null and sheets.get_layers() == 8, "%s has the look map and eight sheets" % path.get_file())
		for skin: ShaderMaterial in [timber, load(path.replace("timber", "thatch")) as ShaderMaterial]: # boards and grass panels alike
			for sheet: String in ["wall_tex", "wall_normal_tex"]:
				var walls := skin.get_shader_parameter(sheet) as TextureLayered
				_expect(walls != null and walls.get_layers() == 4 and skin.get_shader_parameter("look_map") == its_map, "%s has four walls in %s" % [skin.resource_path.get_file(), sheet])
	var looks: Image = (load("res://scenes/world/city/look_map.res") as Texture2D).get_image()
	var wrong: Array[String] = []
	for kind: String in Layout.LOOKS:
		for side: String in Layout.LOOKS[kind]:
			var digits: String = Layout.LOOKS[kind][side]
			for i: int in digits.length():
				var label: String = "%s_%s_%02d" % [side[0], kind.to_pascal_case(), i]
				var body := _gp.get_node_or_null("Blockers/Wedge%s/Buildings/%s" % [side, label]) as Node3D
				if body == null or roundi(looks.get_pixel(roundi((body.global_position.x + 90.0) * 2.0), roundi((body.global_position.z - 70.0) * 2.0)).r * 255.0) != int(digits[i]) + 1 + 16 * int((Layout.MATS[kind][side] as String)[i]):
					wrong.append(label)
	_expect(wrong.is_empty(), "every building has the wood look and walls its table gives it (not: %s)" % [wrong])
	var boards: int = 0
	var all: int = 0
	for kind: Dictionary in Layout.MATS.values():
		for digits: String in kind.values():
			boards += digits.count("0")
			all += digits.length()
	_expect(boards * 4 <= all, "at most one building in four is boards only (%d of %d)" % [boards, all])
	var wanted: int = 0
	for home: Array in Homes.HOMES.values():
		wanted += (home[1] as Array).size() + (home[2] as Array).size() + (home[3] as Array).size()
	var loose: Array[String] = []
	for piece: Node3D in homes.get_children():
		var on_roof: bool = String(piece.name).begins_with("dress_roof")
		var spots: Array[Vector3] = [Vector3(0.0, 0.0, 0.3)] # beside a wall: its foot is on the ground
		if String(piece.name).begins_with("dress_ridge"):
			spots = [Vector3(-0.5, 1, 0), Vector3(0.5, 1, 0)]
		elif on_roof:
			spots = [Vector3(-0.8, 1, -0.5), Vector3(0.8, 1, -0.5), Vector3(-0.8, 1, 0.5), Vector3(0.8, 1, 0.5)]
			var box: AABB = (piece.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh.get_aabb()
			for x: float in [box.position.x + 0.1, box.end.x - 0.1]: # and its corners in no other roof
				spots.append(Vector3(x, 1, box.position.z + 0.1))
				spots.append(Vector3(x, 1, box.end.z - 0.1))
		for i: int in spots.size():
			var p: Vector3 = piece.global_transform * spots[i]
			var ray := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 0.9, p + Vector3.DOWN * 3.0, Roots.LAYER)
			var hit: Dictionary = root.world_3d.direct_space_state.intersect_ray(ray)
			var over: float = 9.0 if hit.is_empty() else p.y - (hit["position"] as Vector3).y
			if over < -0.15 or (over > 0.15 and i < 4): # a corner may stick out over the eave
				loose.append("%s %.2f m" % [piece.name, over])
				break
	_expect(homes.get_child_count() == wanted and loose.is_empty(), "what households added to their houses touches them (%d of %d pieces; not: %d %s)" % [homes.get_child_count(), wanted, loose.size(), loose.slice(0, 8)])


## Nothing stands so close to the leaning bank under the middle wall that she would jam between the two: she is 0.7 m wide.
func _test_bank() -> void:
	var tight: Array[String] = []
	for wedge: float in [15.0, -15.0]:
		for step: int in range(-92, 93):
			for y: float in [0.35, 1.0]:
				var turn := Basis(Vector3.UP, deg_to_rad(wedge))
				var between: Vector3 = turn * Vector3(step * 0.25, y, 90.65)
				var bank: Dictionary = _ray(between, between - turn.z * 1.5)
				var thing: Dictionary = _ray(between, between + turn.z * 1.5)
				if not bank.is_empty() and not thing.is_empty() and (bank["position"] as Vector3).distance_to(thing["position"] as Vector3) < 0.8:
					tight.append("%s u %.2f" % [(thing["collider"] as Node).name, step * 0.25])
	_expect(tight.is_empty(), "she fits between the bank and what stands in front of it (%d spots too tight: %s)" % [tight.size(), tight.slice(0, 3)])


func _floor_below(from: Vector3, reach: float, not_floor: Array[RID]) -> Dictionary:
	var ray := PhysicsRayQueryParameters3D.create(from, from + Vector3.DOWN * reach)
	ray.exclude = not_floor
	var hit: Dictionary = root.world_3d.direct_space_state.intersect_ray(ray)
	if hit.is_empty(): # a ray can slip through the seam between two triangles
		ray.from += Vector3(0.01, 0.0, 0.013)
		ray.to += Vector3(0.01, 0.0, 0.013)
		hit = root.world_3d.direct_space_state.intersect_ray(ray)
	return hit


## Blockers whose saved footprint doesn't match where they stand now.
func _stale_footprints() -> Array[String]:
	var stale: Array[String] = []
	var saved: Array[Node] = _gp.get_node("NavSource/BlockerFootprints").get_children()
	var next: int = 0
	for body: StaticBody3D in NavmeshBuilder.call("find_blocker_bodies", _gp.get_node("Blockers")) as Array[StaticBody3D]:
		var fp: Dictionary = NavmeshBuilder.call("footprint", _gp, body)
		if fp.is_empty():
			continue
		if next >= saved.size():
			stale.append(body.name)
			continue
		var obstacle: NavigationObstacle3D = saved[next] as NavigationObstacle3D
		next += 1
		var outline: PackedVector2Array = fp["outline"]
		var center: Vector2 = fp["center"]
		var at: Vector3 = _gp.to_local(obstacle.global_position)
		var same: bool = obstacle.vertices.size() == outline.size() \
				and absf(at.y + obstacle.height - float(fp["top"])) < 0.02 # its top; the margin is below the bottom
		for i: int in outline.size():
			same = same and Vector2(at.x + obstacle.vertices[i].x, at.z + obstacle.vertices[i].z).distance_to(outline[i]) < 0.02
		if not same:
			stale.append("%s (%s)" % [body.name, center])
	if next < saved.size():
		stale.append("%d footprints without a blocker" % (saved.size() - next))
	return stale


## Something solid closes the edge from a to b (a wedge's u, r) all along, from 0.3 m above the
## ground up to `top`, whichever way she jumps at it.
func _test_edge(edge: String, wedge: float, a: Vector2, b: Vector2, top: float, ground: float = 0.0) -> void:
	var turn: Basis = Basis(Vector3.UP, deg_to_rad(wedge))
	var along: Vector2 = (b - a).normalized()
	var out: Vector2 = Vector2(along.y, -along.x)
	if out.dot((a + b) * 0.5 - _edge_centre()) < 0.0:
		out = -out
	var open: Array[String] = []
	for i: int in ceili(a.distance_to(b) / 0.3) + 1:
		var p: Vector2 = a.move_toward(b, 0.3 * i)
		var y: float = ground + 0.3
		while y <= top:
			var from: Vector2 = p - out * 1.6
			var to: Vector2 = p + out * 1.6
			if _ray(turn * Vector3(from.x, y, from.y), turn * Vector3(to.x, y, to.y)).is_empty():
				open.append("u %.1f, r %.1f, y %.1f" % [p.x, p.y, y])
			y += 0.5
	_expect(open.is_empty(), "the %s edge of wedge %d is closed (%d open: %s)" % [edge, roundi(wedge), open.size(), open.slice(0, 3)])


## Middle of a wedge (u, r): edges face away from it.
func _edge_centre() -> Vector2:
	return Vector2(0.0, 125.0)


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


func _test_landmark(spots: Array[String]) -> void:
	# The level's invisible walls hide nothing.
	var unseen: Array[RID] = []
	for body: Node in _gp.get_node("Boundary_Invisible").find_children("*", "StaticBody3D", true, false):
		unseen.append((body as StaticBody3D).get_rid())
	for spot: String in spots:
		var hit: Dictionary = _ray(_marker(spot) + Vector3.UP * 1.6, _marker("StrongholdTop"), unseen)
		_expect(hit.is_empty(), "the stronghold is in sight from %s (blocked by %s)" % [spot, hit.get("collider")])
		var seen: int = 0
		for x: float in [-12.0, -6.0, 0.0, 6.0, 12.0]:
			if not _backdrop_blocks(_marker(spot) + Vector3.UP * 1.6, _marker("StrongholdTop") + Vector3(x, 1.0, 0.0)):
				seen += 1
		_expect(seen >= 3, "the backdrop leaves most of the stronghold's ridge in sight from %s (%d of 5 points)" % [spot, seen])


## Whether one of the backdrop's houses or fences (they have no collision) crosses the line.
## The stronghold's own hall and towers, within 40 m of the centre, don't count.
func _backdrop_blocks(from: Vector3, to: Vector3) -> bool:
	var backdrop: Array[Node] = _gp.get_node("Backdrop_Silhouettes").find_children("*", "MultiMeshInstance3D", true, false)
	if backdrop.is_empty():
		_expect(false, "the backdrop has its houses")
		return true
	for node: Node in backdrop:
		var shapes: MultiMeshInstance3D = node as MultiMeshInstance3D
		var faces: TriangleMesh = shapes.multimesh.mesh.generate_triangle_mesh()
		# Read from the buffer: headless runs answer get_instance_transform() with the identity.
		var buffer: PackedFloat32Array = shapes.multimesh.buffer
		if buffer.size() != shapes.multimesh.instance_count * 12:
			_expect(false, "the backdrop's %s are saved with their places" % shapes.name)
			return true
		for i: int in range(0, buffer.size(), 12):
			var place: Transform3D = Transform3D(
				Vector3(buffer[i], buffer[i + 4], buffer[i + 8]), Vector3(buffer[i + 1], buffer[i + 5], buffer[i + 9]),
				Vector3(buffer[i + 2], buffer[i + 6], buffer[i + 10]), Vector3(buffer[i + 3], buffer[i + 7], buffer[i + 11]))
			if _flat(place.origin).length() < 40.0:
				continue
			var inv: Transform3D = (shapes.global_transform * place).affine_inverse()
			if not faces.intersect_segment(inv * from, inv * to).is_empty():
				return true
	return false


func _test_loops(parent: String, prefix: String = "") -> void:
	var loops: Array[Node] = _gp.get_node(parent).get_children().filter(func(n: Node) -> bool: return n.name.begins_with(prefix))
	_expect(not loops.is_empty(), "%s has loops (%d)" % [parent, loops.size()])
	for patrol: Node in loops:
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
		_expect(ok, "%s is a walkable loop (%d points)" % [patrol.name, count])


## Cloth over the streets hangs clear of the camera.
func _test_overhead(overhead: Node) -> void:
	var low: Array[String] = []
	var cloths: Array[Node] = overhead.find_children("*", "MeshInstance3D", true, false).filter(func(m: Node) -> bool: return "timber" not in m.name)
	for cloth: MeshInstance3D in cloths:
		if (cloth.global_transform * cloth.get_aabb()).position.y < 3.3:
			low.append(String(cloth.get_parent().name))
	var ropes: int = 0
	for line: Node3D in overhead.get_children():
		if not (String(line.name).begins_with("line_") or String(line.name).begins_with("pennant_")):
			continue
		ropes += 1
		var half: float = 6.08 if String(line.name).begins_with("line_street") else 4.08
		for end: float in [-half, half]: # tied to a roof at both ends
			var ray := PhysicsRayQueryParameters3D.create(line.to_global(Vector3.ZERO), line.to_global(Vector3(end, 0.0, 0.0)), Roots.LAYER)
			if root.world_3d.direct_space_state.intersect_ray(ray).is_empty():
				low.append("%s has a free end" % line.name)
	_expect(ropes >= 10 and cloths.size() > ropes and low.is_empty(), "nothing over the streets hangs below 3.3 m, and %d ropes are tied at both ends (not: %s)" % [ropes, low])


## The market's mouth is tight, but she and the guards fit through, and what was built out over it is above her camera.
func _test_squeeze() -> void:
	var low: Array[String] = []
	var built_out: int = 0
	for body: Node in _gp.get_node("Blockers").find_children("*", "StaticBody3D", true, false):
		var shapes: Array[Node] = body.find_children("*", "CollisionShape3D", true, false)
		if body.get_parent().name != "Buildings" or shapes.is_empty() or shapes.any(func(s: CollisionShape3D) -> bool: return not s.shape is ConvexPolygonShape3D):
			continue
		built_out += 1
		for shape: CollisionShape3D in shapes:
			for p: Vector3 in (shape.shape as ConvexPolygonShape3D).points:
				if (shape.global_transform * p).y < 3.3 and not low.has(String(body.name)):
					low.append(String(body.name))
	_expect(built_out == 22 and low.is_empty(), "the %d lofts and roofs built out over the street hang above 3.3 m (not: %s)" % [built_out, low])
	var east: Transform3D = (_gp.get_node("NavSource/WedgeEast") as Node3D).global_transform
	var tight: Array[String] = []
	for way: Array in [[Vector3(10, 0.2, 145), Vector3.RIGHT, 3.9], [Vector3(10, 0.2, 147), Vector3.RIGHT, 3.9], [Vector3(10, 0.2, 151), Vector3.RIGHT, 3.9], [Vector3(3, 0.2, 141), Vector3.BACK, 4.0]]:
		var wide: float = 0.0
		for side: float in [-1.0, 1.0]:
			var from: Vector3 = east * (way[0] as Vector3)
			var ray := PhysicsRayQueryParameters3D.create(from, from + east.basis * (way[1] as Vector3) * side * 12.0, 1)
			var hit: Dictionary = root.world_3d.direct_space_state.intersect_ray(ray)
			wide += 99.0 if hit.is_empty() else from.distance_to(hit["position"])
		if wide < (way[2] as float) or wide > 5.0:
			tight.append("%.2f m at %s" % [wide, way[0]])
	_expect(tight.is_empty(), "the market's mouth is 4 to 5 m wide (not: %s)" % [tight])
	var fences: Array[Node] = _gp.get_node("Blockers").find_children("*", "StaticBody3D", true, false).filter(func(b: Node) -> bool: return b.name.contains("YardFence"))
	var near: Array[String] = []
	var stacks: int = 0
	for body: Node3D in _gp.get_node("Blockers").find_children("*", "StaticBody3D", true, false):
		var kind: String = body.scene_file_path.get_file()
		if not (kind.begins_with("stack_") or kind.begins_with("loft_")):
			continue
		if kind.begins_with("stack_"):
			stacks += 1
			if not body.get_parent().get_children().any(func(b: Node3D) -> bool: return b != body and b.position.distance_to(body.position) < 0.1):
				near.append("%s stands on no shed" % body.name)
		for fence: Node3D in fences:
			for shape: CollisionShape3D in fence.find_children("*", "CollisionShape3D", true, false):
				if shape.shape is BoxShape3D:
					var half: Vector3 = (shape.shape as BoxShape3D).size / 2.0
					var gap := INF
					for roof: Node in body.find_children("*", "CollisionShape3D", true, false):
						if (roof as CollisionShape3D).shape is ConvexPolygonShape3D:
							for p: Vector3 in ((roof as CollisionShape3D).shape as ConvexPolygonShape3D).points:
								var edge: Vector3 = (roof as CollisionShape3D).global_transform * p
								var at: Vector3 = shape.global_transform.affine_inverse() * edge
								gap = minf(gap, _flat(shape.global_transform * at.clamp(-half, half) - edge).length())
					if gap < 8.4 and not near.has(String(body.name)): # as far as a sprinting jump off a 4.7 m roof carries before it drops below the fence's top
						near.append(String(body.name))
						print("       %s is %.1f m from %s" % [body.name, gap, fence.name])
	_expect(fences.size() > 5 and stacks == 20 and near.is_empty(), "%d rooms stand on sheds, and none is a jump away from the shut yard (not: %s)" % [stacks, near])


## Something solid other than the ground within `reach`. A ray from inside a wall doesn't see the wall, so ask for a shape.
func _in_the_way(at: Vector3, reach: float) -> bool:
	var q := PhysicsShapeQueryParameters3D.new()
	var ball := SphereShape3D.new()
	ball.radius = reach
	q.shape = ball
	q.transform.origin = at + Vector3.UP * (reach + 0.2)
	q.collision_mask = 1
	return _player.get_world_3d().direct_space_state.intersect_shape(q).any(func(h: Dictionary) -> bool: return not String((h["collider"] as Node).name).begins_with("Floor"))


## The fowl stand on the ground they scratch, clear of walls, and the dogs lie on it.
func _test_animals(animals: Node3D) -> void:
	var wrong: Array[String] = []
	var birds: int = 0
	for flock: Node in animals.find_children("*", "MultiMeshInstance3D", true, false):
		var multi: MultiMesh = (flock as MultiMeshInstance3D).multimesh
		birds += multi.instance_count
		var rows: PackedFloat32Array = multi.buffer
		for i: int in multi.instance_count:
			var at := Vector3(rows[i * 20 + 3], rows[i * 20 + 7], rows[i * 20 + 11])
			var hit: Dictionary = _ray(at + Vector3.UP * 0.5, at + Vector3.DOWN)
			if hit.is_empty() or absf((hit["position"] as Vector3).y - at.y) > 0.08:
				wrong.append("%s %d" % [flock.name, i])
			elif _in_the_way(at, 0.5): # as far as it strolls
				wrong.append("%s %d is in something" % [flock.name, i])
	var dogs: Array[Node] = animals.get_children().filter(func(n: Node) -> bool: return String(n.name).begins_with("dog_"))
	for dog: Node3D in dogs:
		var hit: Dictionary = _ray(dog.global_position + Vector3.UP * 0.5, dog.global_position + Vector3.DOWN)
		if hit.is_empty() or absf((hit["position"] as Vector3).y - dog.global_position.y) > 0.08:
			wrong.append(String(dog.name))
		elif _in_the_way(dog.global_position, 0.3):
			wrong.append("%s is in something" % dog.name)
	_expect(birds >= 12 and dogs.size() == 2 and wrong.is_empty(), "%d fowl and %d dogs are on the ground (not: %s)" % [birds, dogs.size(), wrong])


## Every part of the ring has its own well (Kiran's decision), and she can walk up to it.
func _test_wells() -> void:
	var parts: Dictionary[String, Vector2] = {"market": Vector2(7.2, 111.9), "shrine square": Vector2(-14.3, 102.2), "rows": Vector2(-16.9, 146.5),
		"river row": Vector2(6.6, 141.0), "west bank": Vector2(-17.0, 119.0), "workshop yard": Vector2(23.5, 97.5)}
	var wells: Array[Node] = _gp.get_node("Blockers").find_children("*Well*", "StaticBody3D", true, false)
	_expect(wells.size() == parts.size(), "there is one well for each part of the ring (%d)" % wells.size())
	for part: String in parts:
		var spot: Vector2 = parts[part]
		var at: Vector3 = Vector3(spot.x, 0.0, spot.y).rotated(Vector3.UP, deg_to_rad(-15.0 if part in ["river row", "west bank", "workshop yard"] else 15.0))
		var there: bool = wells.any(func(w: Node) -> bool: return _flat((w as Node3D).global_position - at).length() < 1.0)
		var path: PackedVector3Array = _path(_marker("Arrival"), at)
		_expect(there and path.size() > 1 and _flat(path[-1] - at).length() < 2.0, "the %s's well is there and she can reach it" % part)


## From a roof she can drop into gaps between houses that no path leads to. Each one she fits in needs something to climb out by.
func _test_pockets() -> void:
	var step: float = 0.15
	var space: PhysicsDirectSpaceState3D = root.world_3d.direct_space_state
	var her := PhysicsShapeQueryParameters3D.new()
	var body := CapsuleShape3D.new()
	body.radius = 0.35
	body.height = 1.7
	her.shape = body
	var floors: Array[RID] = []
	for ground: Node in _gp.get_node("NavSource").find_children("Floor_*", "StaticBody3D", true, false):
		floors.append((ground as StaticBody3D).get_rid())
	her.exclude = floors + [_player.get_rid()] as Array[RID]
	var steps: Array[Node] = _gp.get_node("Blockers").find_children("*", "StaticBody3D", true, false).filter(func(b: Node) -> bool:
		return b.name.contains("Firewood") or b.name.contains("Crate") or b.name.contains("Stack"))
	var trapped: Array[String] = []
	var pockets: int = 0
	for wedge: float in [15.0, -15.0]:
		var free: Dictionary[Vector2i, bool] = {}
		for j: int in range(ceili(90.6 / step), floori(159.4 / step)):
			var wide: int = floori((tan(deg_to_rad(15.0)) * j * step - 0.6) / step)
			for i: int in range(-wide, wide + 1):
				if wedge < 0.0 and absf(i * step) < 4.2: # the river has its own ways out
					continue
				her.transform = Transform3D(Basis.IDENTITY, Vector3(i * step, 1.25, j * step).rotated(Vector3.UP, deg_to_rad(wedge)))
				if space.intersect_shape(her, 1).is_empty():
					free[Vector2i(i, j)] = true
		while not free.is_empty():
			var pocket: Array[Vector2i] = [free.keys()[0]]
			free.erase(pocket[0])
			var k: int = 0
			while k < pocket.size():
				for by: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN, Vector2i.ONE, -Vector2i.ONE, Vector2i(1, -1), Vector2i(-1, 1)]:
					if free.erase(pocket[k] + by):
						pocket.append(pocket[k] + by)
				k += 1
			var middle: Vector2 = Vector2.ZERO
			for cell: Vector2i in pocket:
				middle += Vector2(cell) * step / pocket.size()
			if pocket.size() < 8 or pocket.size() > 6000 or not pocket.any(func(cell: Vector2i) -> bool: # nowhere she fits in from above
					return [2.4, 3.9, 5.4].all(func(high: float) -> bool:
						her.transform = Transform3D(Basis.IDENTITY, Vector3(cell.x * step, high, cell.y * step).rotated(Vector3.UP, deg_to_rad(wedge)))
						return space.intersect_shape(her, 1).is_empty())):
				continue
			pockets += 1
			var way_out: bool = steps.any(func(b: Node) -> bool:
				return pocket.any(func(cell: Vector2i) -> bool:
					return _flat((b as Node3D).global_position - Vector3(cell.x * step, 0.0, cell.y * step).rotated(Vector3.UP, deg_to_rad(wedge))).length() < 1.35))
			if not way_out:
				trapped.append("wedge %d u %.1f r %.1f (%d cells)" % [wedge, middle.x, middle.y, pocket.size()])
	_expect(trapped.is_empty(), "she can climb out of every closed gap between houses (%d gaps, not: %s)" % [pockets, trapped])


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
func _walk_route(route: String, markers: Array[String], goal_name: String = "the middle gate") -> void:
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
	_expect(absf(_player.global_position.y - _marker(markers[-1]).y) < 0.5, "%s route: she walks it to %s (%.0f m)" % [route, goal_name, walked])


func _camera() -> Camera3D:
	return _player.get_viewport().get_camera_3d()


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
		_camera_far += 1 if _player.camera_rig.global_position.distance_to(_camera().global_position) >= 2.5 else 0
		_camera_seen += 1
	Input.action_release(&"move_forward")
	return at >= path.size()


# --- helpers

## Waits until both navmeshes are on their maps (big ones are added a while after loading).
func _wait_for_navigation() -> void:
	for i: int in 600:
		await physics_frame
		if NavigationServer3D.map_get_iteration_id(_nav.human_map()) == 0 \
				or NavigationServer3D.map_get_iteration_id(_nav.large_map()) == 0:
			continue
		if NavigationServer3D.map_get_closest_point_owner(_nav.human_map(), _player.global_position).is_valid() \
				and NavigationServer3D.map_get_closest_point_owner(_nav.large_map(), _player.global_position).is_valid():
			return
	_expect(false, "both navmeshes load")


func _marker(n: String) -> Vector3:
	return (_gp.get_node("Markers/" + n) as Node3D).global_position


func _path(from: Vector3, to: Vector3) -> PackedVector3Array:
	return NavigationServer3D.map_get_path(_nav.human_map(), from, to, true)


func _reaches(path: PackedVector3Array, to: Vector3) -> bool:
	return path.size() >= 2 and path[path.size() - 1].distance_to(to) < 0.8


func _ray(from: Vector3, to: Vector3, exclude: Array[RID] = []) -> Dictionary:
	var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(from, to, 1, exclude)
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
	if _frames_run > _max_run_frames and not _finished:
		_expect(false, "finished within %d frames (watchdog)" % _max_run_frames)
		_finish()


func _finish() -> void:
	if _finished:
		return
	_finished = true
	_expect(_errors.errors == 0, "no engine/script errors (%d; first: %s)" % [_errors.errors, _errors.first_error])
	print(_title, " SMOKE TEST ", "PASSED" if _failures == 0 else "FAILED (%d)" % _failures)
	quit(0 if _failures == 0 else 1)


func _expect(condition: bool, message: String) -> void:
	if condition:
		print("  ok   ", message)
	else:
		_failures += 1
		print("  FAIL ", message)
