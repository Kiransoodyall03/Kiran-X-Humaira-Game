extends "res://tests/smoke/city_common_smoke_test.gd"
## Headless smoke test for the city's Outer ring greybox: the Breach and the Killing Ground
## (docs/CITY.md). Loads scenes/levels/city_outer/CityOuter.tscn and checks that: both navmeshes
## are baked with the current profiles and stay off the blockers; every edge of the level is
## closed as high as she can jump; the stronghold is in sight
## where the plan says; guardian patrols and the townspeople's loops are walkable, and each
## section has 15 people to walk and 10 in place; the large monster can come in through the gap
## and neither enemy notices her at the shrine or on arrival; the shortcut opens only from the
## Killing Ground; the ring is planted and its ground painted; the hidden routes miss every lantern pool; and the heroine really walks the
## lane, ditch, hides and river routes. Shares its helpers with the Common ring's test.
## Run from the project folder:
##   godot --headless --fixed-fps 60 --path . --script res://tests/smoke/city_outer_smoke_test.gd
## Exits 0 on pass, 1 on failure.

const OUTER_LEVEL: String = "res://scenes/levels/city_outer/CityOuter.tscn"
const LANE: Array[String] = ["Arrival", "LaneEast", "LaneMid", "Forecourt", "PassageBreach", "PassageKilling", "ButchersYard", "LaneKilling", "SlagLane", "ForgeGate"]
const DITCH: Array[String] = ["Arrival", "ScrapYard", "DitchTop", "DitchBreach", "RiverBed", "RiverOut", "LaneKilling", "HomesLane"]
const HIDES: Array[String] = ["DitchBreach", "HidesRamp", "Hides", "PlankEast", "PensLane", "HomesLane"]


func _run() -> void:
	_title = "CITY OUTER"
	_max_run_frames = 30000
	var level: Node3D = (load(OUTER_LEVEL) as PackedScene).instantiate() as Node3D
	root.add_child(level)
	_gp = level.get_node("CityOuter_Gameplay") as Node3D
	_player = _gp.get_node("Actors/Heroine") as PlayerController
	_shrine = _gp.get_node("NavSource/BreachWest/Shrine") as Shrine
	_gate = _gp.get_node("NavSource/ShortcutGate") as ShortcutGate
	_nav = _gp.get_node("Navigation") as ZoneNavigation
	await _wait_for_navigation()
	_expect((_player.get_node("Rest") as PlayerRest).respawn_shrine == _shrine, "the rope-tree shrine is the start respawn point")
	_test_navmeshes()
	_test_edges()
	_test_landmark(["Arrival", "ScrapYard", "ShrineFront"])
	_test_loops("Patrols")
	_test_loops("People", "Walk_")
	_test_people()
	_test_enemies()
	_test_scenery(level.get_node("CityOuter_Scenery"), ["BreachEast/Floor_Inner", "BreachWest/Floor_DitchBed", "KillingEast/Floor_RiverBed", "KillingWest/Floor_Inner"])
	_test_unseen("ditch", DITCH)
	_test_unseen("hides", HIDES)
	_expect(_lit_on(LANE).size() >= 3, "the lane route is lit (%s)" % [_lit_on(LANE)])
	var long_way: float = _length(_path(_marker("ShortcutFarSide"), _shrine.spawn_transform().origin))
	_expect(long_way > 90.0, "closed shortcut: the Killing Ground to the shrine is the long way (%.0f m)" % long_way)
	# The fights have their own tests; here the enemies stand still so she can walk past. (In
	# play the duelist does notice her between the arrival and the scrap yard: a first fight.)
	for enemy: String in ["Duelist", "Monster01"]:
		(_gp.get_node("Actors/" + enemy) as EnemyBody).ai_enabled = false
	await _walk_route("lane", LANE, "the forge gate")
	await _walk_route("gate", ["Forecourt", "OuterGate"], "the market's outer gate")
	await _walk_route("ditch", DITCH, "the pit-house lane")
	await _walk_route("hides", HIDES, "the pit-house lane")
	await _walk_route("river", ["RiverBed", "RiverUp", "MarketWaterGate"], "the market's water gate")
	await _test_shortcut_opens(long_way)
	await _test_roots(level.get_node("CityOuter_Scenery"))
	_finish()


func _test_people() -> void:
	for section: String in ["Breach", "Killing"]:
		var walkers: int = 0
		var in_place: int = 0
		var stuck: Array[String] = []
		for node: Node in _gp.get_node("People").get_children():
			if node.name.begins_with("Walk_" + section):
				walkers += int(node.get_meta("walkers"))
			elif node.name.begins_with(section):
				in_place += 1
				var at: Vector3 = (node as Node3D).global_position
				if _flat(NavigationServer3D.map_get_closest_point(_nav.human_map(), at) - at).length() > 1.6:
					stuck.append(node.name)
		_expect(walkers == 15 and in_place == 10, "%s has 15 people to walk and 10 in place (%d, %d)" % [section, walkers, in_place])
		_expect(stuck.is_empty(), "she can walk up to everyone in place in %s (not %s)" % [section, stuck])


func _test_enemies() -> void:
	var monster: Node3D = _gp.get_node("Actors/Monster01") as Node3D
	var duelist: Node3D = _gp.get_node("Actors/Duelist") as Node3D
	for to: Vector3 in [monster.global_position, _marker("ScrapYard")]:
		var path: PackedVector3Array = NavigationServer3D.map_get_path(_nav.large_map(), _marker("Den"), to, true)
		_expect(path.size() >= 2 and _flat(path[path.size() - 1] - to).length() < 0.8, "the large monster can come in through the gap to %s" % to)
	_expect(_reaches(_path(duelist.global_position, _marker("LaneEast")), _marker("LaneEast")), "the duelist can reach the lane")
	for spot: Vector3 in [_marker("Arrival"), _shrine.global_position]:
		var clear: float = minf(monster.global_position.distance_to(spot) - (load("res://data/combat/monster01_ai.tres") as LargeMonsterConfig).aggro_radius,
			duelist.global_position.distance_to(spot) - (load("res://data/combat/duelist_ai.tres") as DuelistConfig).aggro_radius)
		_expect(clear > 3.0, "no enemy notices her at %s (%.0f m to spare)" % [spot, clear])


## The route's path never enters a lantern pool.
func _test_unseen(route: String, markers: Array[String]) -> void:
	for i: int in range(1, markers.size()):
		_expect(_reaches(_path(_marker(markers[i - 1]), _marker(markers[i])), _marker(markers[i])), "the %s route has a path to %s" % [route, markers[i]])
	var lit: Array[String] = _lit_on(markers)
	_expect(lit.is_empty(), "the %s route keeps out of the light (%s)" % [route, lit])


## The lantern pools a route goes through, measured 1 m above the ground.
func _lit_on(markers: Array[String]) -> Array[String]:
	var lit: Array[String] = []
	for i: int in range(1, markers.size()):
		var path: PackedVector3Array = _path(_marker(markers[i - 1]), _marker(markers[i]))
		for pool: Node in _gp.get_node("Stealth").find_children("LanternPool_*", "Area3D", true, false):
			var shape: CollisionShape3D = pool.get_node("Shape") as CollisionShape3D
			var size: Vector3 = (shape.shape as BoxShape3D).size
			for k: int in range(1, path.size()):
				if AABB(-size * 0.5, size).intersects_segment(shape.to_local(path[k - 1] + Vector3.UP), shape.to_local(path[k] + Vector3.UP)) != null and not lit.has(pool.name):
					lit.append(pool.name)
	return lit


## The palisades, gates and invisible walls around the level. The gap in the Breach's palisade
## opens on the monster's causeway, which has walls of its own.
func _test_edges() -> void:
	for wedge: float in [45.0, 15.0, -15.0, -45.0]:
		_test_edge("inner", wedge, Vector2(-43.0, 160.8), Vector2(43.0, 160.8), 4.6, -2.0)
		if wedge == 45.0:
			_test_edge("city (west of the gap)", wedge, Vector2(-64.2, 240.0), Vector2(-4.0, 240.0), 4.6, -2.0)
			_test_edge("city (east of the gap)", wedge, Vector2(8.0, 240.0), Vector2(64.2, 240.0), 4.6, -2.0)
		else:
			_test_edge("city", wedge, Vector2(-64.2, 240.0), Vector2(64.2, 240.0), 4.6, -2.0)
	_test_edge("paddies", 45.0, Vector2(43.2, 161.2), Vector2(64.2, 239.6), 4.6, -2.0)
	_test_edge("kiln", -45.0, Vector2(-43.2, 161.2), Vector2(-64.2, 239.6), 4.6, -2.0)
	_test_edge("causeway end", 45.0, Vector2(-13.8, 272.0), Vector2(17.8, 272.0), 4.6, -2.0)
	_test_edge("causeway west", 45.0, Vector2(-14.0, 240.4), Vector2(-14.0, 271.8), 4.6, -2.0)
	_test_edge("causeway east", 45.0, Vector2(18.0, 240.4), Vector2(18.0, 271.8), 4.6, -2.0)
	# No foothold on the bank beside the ramps, where she could walk around the lit passage.
	var ledge: Array[String] = []
	for wedge: float in [45.0, 15.0, -15.0, -45.0]:
		var ramp: float = 10.0 if wedge == 15.0 else (-6.0 if wedge == -45.0 else INF)
		for i: int in 280:
			var u: float = -42.0 + 0.3 * i
			if absf(u - ramp) < 4.2 or (wedge == -15.0 and absf(u) < 3.2):
				continue
			var turn: Basis = Basis(Vector3.UP, deg_to_rad(wedge))
			var hit: Dictionary = _ray(turn * Vector3(u, 0.4, 162.4), turn * Vector3(u, 0.4, 159.0))
			if hit.is_empty() or (turn.inverse() * (hit["position"] as Vector3)).z < 160.95:
				ledge.append("wedge %d, u %.1f" % [roundi(wedge), u])
	_expect(ledge.is_empty(), "the bank has no ledge to walk along (%d: %s)" % [ledge.size(), ledge.slice(0, 3)])


func _edge_centre() -> Vector2:
	return Vector2(0.0, 200.0)


func _test_shortcut_opens(long_way: float) -> void:
	await _place(_marker("ShortcutNearSide"))
	_expect(_gate.player_in_range() and not _gate.can_open(), "the shortcut doesn't open from the Breach")
	await _place(_marker("ShortcutFarSide"))
	_expect(_gate.try_open(), "the shortcut opens from the Killing Ground")
	# The navigation map takes the opened link over in the background: wait for it.
	var short_way: float = long_way
	for i: int in _gate.config.open_frames + 300:
		await physics_frame
		short_way = _length(_path(_marker("ShortcutFarSide"), _shrine.spawn_transform().origin))
		if _gate.is_open() and short_way < long_way - 30.0:
			break
	_expect(_gate.is_open() and short_way < long_way - 30.0, "open shortcut: the Killing Ground to the shrine is shorter and skips the passage (%.0f m, was %.0f m)" % [short_way, long_way])
