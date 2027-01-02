extends SceneTree
## Puts the Common ring's buildings, sheds, wells and loose things where this table says (docs/design/city/COMMON_RING_DRESSING.md).
## It replaces everything under Blockers/Wedge*/Buildings except KEEP, moves the fenced plots and adds the guards' way back.
## It also puts in the river crossings and water gates (same names). Other gates, fences, markers, workshops and stealth spots are not its business. Run build_common.sh, not only this.
## godot --headless --path . --script res://scenes/world/city/_build/layout_common.gd

const LEVEL := "res://scenes/levels/city_common/CityCommon_Gameplay.tscn"
const KEEP: Array[String] = ["E_Lantern_0", "E_Lantern_1", "W_Lantern_2", "W_Lantern_3", "W_Lantern_4", "Stack_4"]
## piece -> wedge -> [u, r, turn in degrees]: across and out from the city's middle. Turn 0 faces outward (+r); side doors face +u.
const PIECES := {
	"crate_1m": {"East": [[-18.75, 100.75, 0], [14.5, 122.75, 0], [-5, 116.75, 0], [-27.6, 154.3, 0], [-29.5, 157.4, 8]], "West": [[-23.2, 115.5, 25], [30.4, 155.9, 0], [11.5, 104.5, 0], [6.25, 97.75, 0], [20.25, 105, 0], [25.75, 110.75, 0], [-13.8, 113.6, 0], [-24.5, 119.75, 0], [-4, 106, 0]]},
	"firewood_steps": {"East": [[-19.1, 157.9, 90], [-12.1, 157.5, 15], [-5.7, 146.5, 0]], "West": [[33.4, 127.2, 0], [24.7, 158.4, 165], [-14.2, 155.1, 120]]},
	"firing_mound": {"West": [[7.5, 104.5, 0]]},
	"gourd_shelf": {"East": [[23.4, 128.5, -90], [-9.5, 128.5, -90], [-30.5, 124.2, -15], [23.9, 116.3, 2]], "West": [[-28.5, 142.1, -4], [16.8, 139.9, -90], [7.5, 130.3, -85]]},
	"house_long": {"East": [[3.4, 133.6, 0], [3.25, 149, 3], [16.6, 131.1, 0], [17.0, 142.7, 2], [16.7, 153.1, -3]]},
	"house_mid_corner": {"East": [[14.8, 111, 0], [-11, 95.75, 0], [26.5, 136.75, 0]]},
	"house_mid_hood": {"East": [[-6, 128.5, 180], [26.9, 128.5, 180]], "West": [[19.5, 129.5, 180]]},
	"house_mid_lean": {"East": [[-24, 128.5, 180]]},
	"house_small": {"East": [[-28.4, 122.2, 165], [12.1, 95, 3]], "West": [[10.5, 130, 5]]},
	"house_small_grass": {"East": [[27, 145.7, 63], [13.1, 103.7, -178], [18.5, 95, -3], [-24.7, 110.6, 125]], "West": [[-28.3, 139.6, 176], [-20.3, 96, 87]]},
	"house_small_low": {"East": [[25.1, 152.6, 94], [23.8, 105.5, -78]], "West": [[-17, 153.5, -130]]},
	"house_small_old": {"East": [[-8.3, 157, -180], [34.8, 151.2, -90], [23.8, 113.3, -88]], "West": [[-35.5, 155.7, 180], [15.5, 109.6, -172]]},
	"house_small_side": {"East": [[-9.3, 147.7, 176], [-16.4, 128.3, -86], [-30.7, 153, 93]], "West": [[29.4, 130.5, 42], [33.5, 141.9, 8], [24.4, 142, 88], [10.7, 156.5, 89], [21.3, 156.4, 95], [27.3, 153.8, 127], [-22.9, 129.1, -73], [-22.3, 138.8, 101], [-11.8, 127.8, 169], [-10.5, 153.9, 94]]},
	"house_small_side_tall": {"East": [[-20, 153.6, 63], [-15, 155.7, 59]], "West": [[19.3, 139.9, 90], [16.1, 156.5, 91], [33.6, 153.3, 91], [-14.2, 135.9, -92], [-23.3, 156.6, 94]]},
	"house_fallen": {"West": [[-29.1, 155.8, -177]]},
	"house_small_tall": {"East": [[5.3, 95.3, -24]], "West": [[28.9, 123.5, 91], [-23, 108.4, -177]]},
	"lean_to_3x4": {"East": [[-9.6, 137.1, 3], [-3, 145.7, 178], [-3.7, 155.8, -176], [28.6, 123.8, 87], [34.2, 156, -93], [17.2, 124.3, 89], [3.1, 103.3, 177], [22.4, 101.1, -78], [6, 124.8, 178], [-15.2, 140.2, 7]], "West": [[33.4, 132.6, 130], [18.5, 147.4, -5], [21.1, 124.8, 92], [11.6, 124.2, 94], [-30.9, 132.2, -1], [-35.5, 148.5, 176], [-32.3, 148, -177], [-24.5, 148.3, 175], [-9.8, 144.9, 178], [-10.2, 137.5, 0], [-19, 100.8, 86], [-22.6, 101.1, -2], [-18.4, 108.3, 180], [20.1, 107.9, -169], [30.8, 158, 93], [23.7, 109.9, -5]]},
	"lean_to_4x3": {"East": [[-16.5, 136.6, -177], [-4.1, 149.2, -2], [27.2, 157.6, 89], [6, 105.1, 86], [-4.4, 114.5, -2], [-17.5, 123.5, 173], [-21.6, 122.5, 169], [-24.1, 99.7, -28], [-23.2, 96.6, 153], [-37.7, 156.2, -94], [-25.6, 156, -26], [37.8, 157.5, 88], [3, 155.7, -1]], "West": [[11.5, 115.75, 1], [21, 115.8, -2], [-16.1, 145.3, -147], [-10, 133.1, 97], [7.3, 115.8, 3], [-24.1, 117.4, -12], [6.1, 110.7, -172], [10.3, 110, -163], [25.6, 106.4, 176], [-8.3, 115.1, 92], [-25.2, 113.2, -85], [41.6, 156.1, -64]]},
	"market_stall_salt": {"East": [[7, 130.4, 0]]}, "market_stall_cloth": {"East": [[13, 128.2, 180], [7, 135.2, 0]]}, "market_stall_pots": {"East": [[13, 132.9, 180]]},
	"market_stall_meat": {"East": [[7.1, 146.4, 0]]}, "market_stall_food": {"East": [[13.3, 139.4, 180]]}, "market_stall_baskets": {"East": [[13.3, 144.4, 180]]}, "market_stall_tools": {"East": [[7, 151.2, 0]]},
	"market_tower": {"East": [[0.5, 116, 0]]},
	"pot_tree": {"West": [[24.9, 98, 0]]},
	"river_house": {"West": [[-3.5, 127.8, -90]]}, "river_house_net": {"West": [[-3.5, 134, -90], [3.5, 155.2, 90]]}, "river_house_reed": {"West": [[-3.6, 145.8, -90]]},
	"shed_low_3x2": {"East": [[23.2, 144, 155], [-0.5, 107.8, -180], [17.4, 106.6, 90], [13.1, 147.7, -89], [24.1, 156.8, 3], [-21.6, 158, -117], [35.6, 146.5, -90], [-4.7, 93.2, -90], [-16.1, 93, 178], [12.2, 114.9, 2], [-6.1, 144.1, 179], [-21.5, 114.1, 126], [-4.7, 124.3, 179], [22.5, 97.8, 89], [23.3, 124.4, 178], [-9.3, 144, 174], [-32.8, 137.8, -89], [-8, 113.9, 0], [-33.2, 157.3, 5], [6.1, 155.6, 91], [12.86, 156.46, -93], [-10.66, 113.12, -91]], "West": [[15.3, 115.3, -3], [24.6, 115.3, 2], [-21.4, 148.9, 176], [-15.2, 93.6, -90], [21.3, 146.5, 90], [35.9, 157.4, 3], [34, 145.5, 6], [-14.4, 157.2, 2], [20.4, 111.1, 7], [-27.6, 116.2, -13], [-25.5, 125.6, -163], [-25.9, 131.8, -75], [-19.7, 127, 109], [-30.6, 128.6, 89], [27.1, 134.1, -47], [-29.6, 149, 92], [8.36, 133.86, 6], [-9.58, 122.38, 166], [36.7, 145.75, 94], [13.66, 148.38, 30]]},
	"storehouse": {"East": [[-1, 95, 0], [-1, 103, 0], [-1, 111, 0], [-17.7, 97.2, 29], [-5.6, 135.8, -177], [-29.1, 137, 180], [-21.2, 137.3, -3], [2.2, 125.8, -86], [-23.6, 144.7, 176], [-28.8, 144.8, 179], [-34, 144.8, -179], [-25.4, 151.7, 177], [-35.9, 152, 179]], "West": [[11.1, 146.3, -146], [-20.6, 113.4, 28], [40.5, 152, -152]]},
	# Built on where there was no room (squeeze.py).
	"roof_gap": {"East": [[3.2, 141.3, -5], [-11.66, 128.5, -90], [-8.82, 152.35, -4], [29.96, 152, -90]], "West": [[-13.33, 131.49, -11]]}, "porch_patched": {"East": [[13.15, 151.7, -93], [3.2, 143.75, 183]], "West": [[-11.96, 124.17, 169], [-21.19, 142.69, 11]]}, "crack_shed": {"East": [[13.75, 136.9, -90], [-25.86, 141.88, 172], [-35.94, 142.17, 178], [-20.39, 115.97, 38], [21.73, 145.15, -23]], "West": [[8.93, 124.2, -82], [31.94, 135, -47], [7.76, 145.34, -143], [-8.03, 131.39, 98]]},
	"loft_open": {"East": [[6.25, 144.6, 93], [13.45, 155.7, -93], [-13.2, 152.7, 149], [0.25, 149.16, -87], [26.5, 140, 0]], "West": [[20.5, 136.4, -180], [27.6, 133.73, -48], [-26.56, 107.38, -87]]}, "loft_shut": {"East": [[6.4, 153.5, 93], [13.7, 141.9, -88], [13.6, 138.95, -88], [0.4, 137.3, -90], [-14.96, 131.71, 4], [9.6, 103.82, -88]], "West": [[7.12, 131.5, -85], [-31.79, 139.36, -94], [-24.15, 135.59, -169]]},
	# A room on stilts through the roof of a shed or lean-to, at its spot and so in its wood look. None by the yard fence: from one she could jump over it.
	"stack_small": {"West": [[8.36, 133.86, 4], [33.4, 132.6, 128], [36.7, 145.75, 92], [-19.7, 127, 111]], "East": [[13.1, 147.7, -92], [-15.2, 140.2, 9], [-4.7, 124.3, 181], [23.2, 144, 158]]}, "stack_small_b": {"West": [[11.6, 124.2, 91], [21.1, 124.8, 95], [21.3, 146.5, 87], [-18.4, 108.3, -183]], "East": [[-3.7, 155.8, -178], [-9.3, 144, 171], [-10.66, 113.12, -88]]},
	"stack_big": {"East": [[3, 155.7, 1], [-17.5, 123.5, 176], [-4.1, 149.2, 0], [-25.6, 156, -29]], "West": [[-10, 133.1, 100]]},
	"well_market": {"East": [[7.2, 111.9, 180]]},
	"well_giant": {"East": [[-14.3, 102.2, 0]]},
	"well_gourd": {"East": [[-16.9, 146.5, 0]]}, "well_pots": {"West": [[23.5, 97.5, 0]]},
	"well_boat": {"West": [[6.6, 141, 50]]}, "well_dyers": {"West": [[-17, 119, 0]]},
}
## Which of the eight looks of wood_looks.py each building of PIECES wears, in the same order: 0 brown, 1 silver, 2 pitch,
## 3 mended, 4 smoked, 5 mossy, 6 daubed, 7 lichen. No two within 9 m share one.
const LOOKS := {
	"house_long": {"East": "25604"},
	"roof_gap": {"East": "4147", "West": "0"}, "porch_patched": {"East": "37", "West": "20"}, "crack_shed": {"East": "25202", "West": "7204"}, "loft_open": {"East": "00030", "West": "042"}, "loft_shut": {"East": "217500", "West": "004"},
	"house_mid_corner": {"East": "303"},
	"house_mid_hood": {"East": "00", "West": "2"},
	"house_mid_lean": {"East": "0"},
	"house_small": {"East": "66", "West": "6"},
	"house_small_grass": {"East": "4531", "West": "33"},
	"house_small_low": {"East": "66", "West": "3"},
	"house_small_old": {"East": "551", "West": "75"},
	"house_fallen": {"West": "1"},
	"house_small_side": {"East": "366", "West": "7020262666"},
	"house_small_side_tall": {"East": "16", "West": "35336"},
	"house_small_tall": {"East": "4", "West": "36"},
	"lean_to_3x4": {"East": "2174251227", "West": "5151554707750250"},
	"lean_to_4x3": {"East": "4217147525240", "West": "241545107111"},
	"river_house": {"West": "2"},
	"river_house_net": {"West": "11"},
	"river_house_reed": {"West": "2"},
	"shed_low_3x2": {"East": "7445040570055025474172", "West": "75510747170714127777"},
	"storehouse": {"East": "3201772303170", "West": "232"},
}
## What the walls of each building in LOOKS are made of, in the same order (Kiran, 2027-01-02: too much wood; the trade decides):
## 0 boards, 1 fieldstone, 2 stone foot and boards, 3 stone foot and clay, 4 clay, 5 cobbles set in clay, 6 cobble foot and reed, 7 reed.
## Frames, doors and roofs stay timber and thatch. Rooms on stilts take it from the shed below them, so those sheds are never all stone.
const MATS := {
	"house_long": {"East": "42301"},
	"roof_gap": {"East": "0000", "West": "0"},
	"porch_patched": {"East": "47", "West": "77"},
	"crack_shed": {"East": "77074", "West": "7447"},
	"loft_open": {"East": "47777", "West": "477"},
	"loft_shut": {"East": "004740", "West": "440"},
	"house_mid_corner": {"East": "355"},
	"house_mid_hood": {"East": "66", "West": "1"},
	"house_mid_lean": {"East": "0"},
	"house_small": {"East": "14", "West": "0"},
	"house_small_grass": {"East": "6765", "West": "31"},
	"house_small_low": {"East": "71", "West": "7"},
	"house_small_old": {"East": "445", "West": "65"},
	"house_fallen": {"West": "5"},
	"house_small_side": {"East": "232", "West": "2736457163"},
	"house_small_side_tall": {"East": "16", "West": "51244"},
	"house_small_tall": {"East": "5", "West": "23"},
	"lean_to_3x4": {"East": "5363526256", "West": "2134512615654133"},
	"lean_to_4x3": {"East": "1233326161363", "West": "652315327535"},
	"river_house": {"West": "0"},
	"river_house_net": {"West": "00"},
	"river_house_reed": {"West": "0"},
	"shed_low_3x2": {"East": "6166251131137314566562", "West": "76537611412631207135"},
	"storehouse": {"East": "4242002242400", "West": "224"},
}
## The workshops: weaver clay, basket maker reed, woodworker boards, potter fieldstone.
const WORKSHOP_MATS := {"Roof_A": 4, "Roof_B": 7, "Roof_C": 0, "Roof_Yard": 1}
## Over the streets, looks only (place_common.gd hangs them): [model, wedge, u, height, r, turn, size]. Nothing lower than 3.3 m where people walk.
const OVERHEAD := [
	["cloth_line_red", "East", 10.0, 4.95, 130.6, 0.0, 1.0], ["cloth_line_red", "East", 10.0, 4.95, 135.6, 2.0, 1.0], ["cloth_line_red", "East", 10.1, 4.95, 146.3, -3.0, 1.0],
	["awning_cloth", "East", 10.0, 4.7, 150.2, 0.0, 1.0], ["cloth_line_plain", "East", 1.8, 5.4, 107.2, 78.0, 1.0],
	["roof_rack", "East", 5.2, 3.45, 150.2, 93.0, 1.0], ["roof_rack", "East", 15.0, 3.45, 150.5, -93.0, 1.0], ["roof_rack", "East", 15.25, 3.45, 145.3, -88.0, 1.0],
]
## What gathers against walls, looks only: [kind, wedge, u, r, turn], its back to the wall at turn 0 = -r.
const MESS := [
	["forge", "East", 19.35, 155.4, 90], # the smith, E_HouseLong_04
	["jars", "East", 6.0, 137.6, 90], ["poles", "East", 5.54, 144.35, 93], ["baskets", "East", 14.0, 135.2, -90], ["baskets", "East", 12.1, 148.4, -90],
	["baskets", "East", 2.0, 116.4, 90], ["jars", "East", -0.4, 117.6, 0], ["jars", "East", 1.9, 110.2, 90], ["poles", "East", 1.7, 104.2, 90], ["clay", "West", 25.15, 94.8, -75],
]
## Hearths that burn, besides every smoke hole in homes.gd: [wedge, u, height, r, size, how much thicker]; size 0.1 = 9 m of smoke.
const SMOKE := [["East", 16.7, 5.25, 156.2, 0.14, 1.6], ["East", 26.9, 5.3, 128.5, 0.12],
	["East", 16.6, 5.25, 134.7, 0.10], ["East", -7.5, 5.9, 128.5, 0.10], ["East", -9.2, 5.25, 146.2, 0.10], ["West", 18.0, 5.9, 129.5, 0.10], ["West", 10.4, 5.25, 128.5, 0.10], ["West", -24.8, 5.73, 156.7, 0.10], ["West", -11.5, 5.25, 126.3, 0.10],
	["West", 7.5, 0.6, 104.5, 0.18, 2.2]] # the last one is the firing mound
## The workshops with their walkable roofs, and everything that crosses the river or closes it, under NavSource/WedgeWest (walked on) or Blockers/WedgeWest:
## name -> [scene, u, height, r, turn]. The names stay: markers, ground and tests know them.
const CROSSINGS := {
	"Roof_A": ["workshop_flat_roof_weaver", -11.0, 0.0, 110.0, 0.0], "Roof_B": ["workshop_flat_roof_basket", -11.0, 0.0, 102.0, 0.0],
	"Roof_C": ["workshop_flat_roof_wood", -11.0, 0.0, 94.0, 0.0], "Roof_Yard": ["workshop_flat_roof_potter", 9.0, 0.0, 94.0, 0.0],
	"Bridge_RingStreet": ["bridge_willow", 0.0, 0.0, 120.0, 0.0], "Bridge_Yard": ["bridge_turf", 0.0, 0.0, 100.0, 0.0],
	"Crossing_Roofs": ["vine_bridge", -1.0, 2.2, 94.0, 0.0], "Plank_AB": ["plank_pale", -11.0, 2.2, 106.0, 90.0], "Plank_BC": ["plank_hurdle", -11.0, 2.2, 98.0, 90.0],
	"RiverLanding_South": ["river_landing", 2.0, -0.1, 132.75, 0.0], "RiverLanding_Yard": ["river_landing", 2.0, -0.1, 91.75, 180.0],
}
const RIVER_GATES := {
	"W_WaterGate_90": ["water_gate", 0.0, 0.0, 90.0, 0.0], "W_WaterGate_160": ["water_gate", 0.0, 0.0, 160.0, 180.0], "W_RiverFence": ["river_fence", 0.0, 0.0, 114.0, 0.0],
}
const PLOTS := {"Plot_Hemp": ["East", 27.8, 112.4, 2.0], "Plot_East": ["East", 17.6, 102.7, 2.0], "Plot_Millet": ["West", -32.8, 140.1, 176.0], "Plot_West": ["West", 28.9, 141.7, -172.0]}
## The ring street's last leg used to be a straight line back across ground that has houses now. paint_ground.gd skips these.
const WAY_BACK := [["West", 20.0, 120.0], ["East", -14.0, 120.0], ["East", 10.0, 121.0]]


func _initialize() -> void:
	var errors := SmokeErrorCounter.new()
	OS.add_logger(errors)
	var gp := (load(LEVEL) as PackedScene).instantiate(PackedScene.GEN_EDIT_STATE_MAIN) as Node3D
	for side: String in ["East", "West"]:
		for old: Node in gp.get_node("Blockers/Wedge%s/Buildings" % side).get_children():
			if not KEEP.has(String(old.name)):
				old.get_parent().remove_child(old)
				old.free()
	for i: int in 7: # the old roof crossing, one plank at a time
		var plank: Node = gp.get_node_or_null("NavSource/WedgeWest/Plank_River_%d" % i)
		if plank:
			plank.free()
	_replace(gp, gp.get_node("NavSource/WedgeWest"), CROSSINGS)
	_replace(gp, gp.get_node("Blockers/WedgeWest"), RIVER_GATES)
	var water := PlaneMesh.new()
	water.size = Vector2(6.8, 70.0) # on into the banks, which have crumbled
	water.material = load("res://scenes/world/city/MAT_river_water.tres")
	(gp.get_node("RiverWater") as MeshInstance3D).mesh = water
	(gp.get_node("RiverWater") as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for piece: String in LOOKS:
		for side: String in PIECES[piece]:
			if (LOOKS[piece].get(side, "") as String).length() != (PIECES[piece][side] as Array).size():
				push_error("LOOKS needs one digit for every %s in %s" % [piece, side])
				gp.free()
				quit(1)
				return
			if (MATS[piece].get(side, "") as String).length() != (LOOKS[piece][side] as String).length():
				push_error("MATS needs one digit for every %s in %s" % [piece, side])
				gp.free()
				quit(1)
				return
	var count := 0
	var looks := Image.create(360, 240, false, Image.FORMAT_R8) # two pixels a metre from world x -90, z 70: 0 = no building, else look + 1 + 16 x what its walls are made of
	for piece: String in PIECES:
		var scene := load("res://scenes/world/%s/%s.tscn" % ["scenery" if piece == "gourd_shelf" else "city", piece]) as PackedScene
		for side: String in PIECES[piece]:
			var into: Node = gp.get_node("Blockers/Wedge%s/Buildings" % side)
			for i: int in (PIECES[piece][side] as Array).size():
				var at: Array = PIECES[piece][side][i]
				var body := scene.instantiate(PackedScene.GEN_EDIT_STATE_INSTANCE) as Node3D
				body.name = "%s_%s_%02d" % [side[0], piece.to_pascal_case(), i]
				body.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(at[2] as float)), Vector3(at[0], 0.0, at[1]))
				into.add_child(body)
				body.owner = gp
				count += 1
				if LOOKS.has(piece):
					var spot: Vector3 = _wedge(side) * body.position
					looks.set_pixel(roundi((spot.x + 90.0) * 2.0), roundi((spot.z - 70.0) * 2.0), Color8(int((LOOKS[piece][side] as String)[i]) + 1 + 16 * int((MATS[piece][side] as String)[i]), 0, 0))
	for label: String in WORKSHOP_MATS:
		var spot: Vector3 = _wedge("West") * Vector3(CROSSINGS[label][1], 0.0, CROSSINGS[label][3])
		looks.set_pixel(roundi((spot.x + 90.0) * 2.0), roundi((spot.z - 70.0) * 2.0), Color8(1 + 16 * (WORKSHOP_MATS[label] as int), 0, 0))
	var plots: Array[Node] = gp.get_node("Blockers/Plots").get_children()
	for i: int in plots.size():
		var label: String = PLOTS.keys()[i]
		plots[i].name = label
		(plots[i] as Node3D).transform = _wedge(PLOTS[label][0]) * Transform3D(Basis(Vector3.UP, deg_to_rad(PLOTS[label][3] as float)), Vector3(PLOTS[label][1], 0.0, PLOTS[label][2]))
	var street: Node = gp.get_node("Patrols/RingStreet")
	for old: Node in street.get_children():
		if String(old.name).begins_with("Return_"):
			street.remove_child(old)
			old.free()
	for i: int in WAY_BACK.size():
		var point := Marker3D.new()
		point.name = "Return_%d" % i
		point.position = _wedge(WAY_BACK[i][0]) * Vector3(WAY_BACK[i][1], 0.0, WAY_BACK[i][2])
		street.add_child(point)
		point.owner = gp
	var packed := PackedScene.new()
	var ok: bool = errors.errors == 0 and packed.pack(gp) == OK and ResourceSaver.save(ImageTexture.create_from_image(looks), "res://scenes/world/city/look_map.res") == OK and ResourceSaver.save(packed, LEVEL) == OK
	print("LAYOUT %s: %d pieces" % ["wrote" if ok else "FAILED, nothing written: " + errors.first_error, count])
	gp.free()
	quit(0 if ok else 1)


func _wedge(side: String) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, deg_to_rad(15.0 if side == "East" else -15.0)), Vector3.ZERO)


func _replace(gp: Node3D, into: Node, table: Dictionary) -> void:
	for label: String in table:
		var old: Node = into.get_node_or_null(label)
		var place: int = old.get_index() if old else -1
		if old:
			into.remove_child(old)
			old.free()
		var at: Array = table[label]
		var piece := (load("res://scenes/world/city/%s.tscn" % at[0]) as PackedScene).instantiate(PackedScene.GEN_EDIT_STATE_INSTANCE) as Node3D
		piece.name = label
		piece.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(at[4] as float)), Vector3(at[1], at[2], at[3]))
		into.add_child(piece)
		into.move_child(piece, place)
		piece.owner = gp
