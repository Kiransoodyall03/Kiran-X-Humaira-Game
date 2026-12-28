extends SceneTree
## Makes the scene for each scenery model that has none yet, and lays every piece out in SceneryGarden.tscn.
## Existing piece scenes are never overwritten. Import first, then:
## godot --headless --path . --script res://scenes/world/scenery/_build/scenes.gd

const DIR := "res://scenes/world/scenery/"
const GARDEN := "res://scenes/levels/sandbox/SceneryGarden.tscn"
## name: [row in the garden, trunk radius, trunk height]. Radius 0 = nothing to bump into, except a "rock", which is solid.
## A box that isn't a trunk: [row, 0, 0, size, middle].
const PIECES := {
	"oak_large": ["tree", 0.32, 2.6], "hackberry": ["tree", 0.36, 5.0], "willow_bank": ["tree", 0.24, 1.4], "cedar_tall": ["tree", 0.32, 3.0],
	"peach": ["small", 0.12, 1.0], "camellia": ["small", 0.12, 1.0], "river_bamboo": ["small", 0.55, 2.0], "paper_mulberry": ["small", 0.0, 0.0],
	"deutzia_hedge": ["small", 0.0, 0.0], "bush_clover": ["small", 0.0, 0.0], "hop_fence": ["small", 0.0, 0.0], "kudzu_mound": ["small", 0.0, 0.0],
	"susuki": ["plant", 0.0, 0.0], "reeds": ["plant", 0.0, 0.0], "cattails": ["plant", 0.0, 0.0], "rice_patch": ["plant", 0.0, 0.0],
	"mugwort": ["plant", 0.0, 0.0], "dwarf_bamboo": ["plant", 0.0, 0.0], "hop_mound": ["plant", 0.0, 0.0],
	"cogon_grass": ["low", 0.0, 0.0], "short_grass": ["low", 0.0, 0.0], "lane_weeds": ["low", 0.0, 0.0], "knotweed": ["low", 0.0, 0.0],
	"fern": ["low", 0.0, 0.0], "cobbles": ["low", 0.0, 0.0], "rock_group": ["rock", 0.0, 0.0], "boulder_large": ["rock", 0.0, 0.0],
	"willow_many": ["tree", 0.42, 1.0], "wild_mulberry": ["small", 0.14, 1.0], "brush_fence": ["fence", 0.0, 0.0, Vector3(2.05, 1.5, 0.24), Vector3(0, 0.75, 0)],
	"brush_fence_fallen": ["fence", 0.0, 0.0, Vector3(2.0, 0.8, 1.2), Vector3(0, 0.4, 0.65)],
	"cocklebur": ["plant", 0.0, 0.0], "wild_lettuce": ["plant", 0.0, 0.0], "goosefoot": ["plant", 0.0, 0.0], "melon_vine": ["low", 0.0, 0.0],
	"sedge": ["low", 0.0, 0.0], "arrowhead": ["low", 0.0, 0.0],
	"chestnut": ["tree", 0.26, 2.0], "gourd_fence": ["plot", 0.0, 0.0], "millet_plot": ["plot", 0.0, 0.0], "hemp_plants": ["plot", 0.0, 0.0],
	"hemp_bundles": ["plot", 0.0, 0.0], "bracken": ["plot", 0.0, 0.0], "patrinia": ["plot", 0.0, 0.0], "fountain_grass": ["plot", 0.0, 0.0],
	"stubble": ["plot", 0.0, 0.0], "driftwood": ["plot", 0.0, 0.0], "stump_sprouting": ["plot", 0.26, 0.55],
	"eave_vine": ["wild", 0.0, 0.0], "fence_cloak": ["wild", 0.0, 0.0], "fence_cloak_end": ["wild", 0.0, 0.0], "house_cloak": ["wild", 0.0, 0.0],
	"gourd_shelf": ["wild", 0.0, 0.0, Vector3(2.6, 2.1, 1.8), Vector3(0, 1.05, 0.9)], "vine_pole": ["wild", 0.0, 0.0], "ditch_buckwheat": ["low", 0.0, 0.0], "wall_asters": ["low", 0.0, 0.0],
	"spider_lily": ["low", 0.0, 0.0], "eave_flowers": ["low", 0.0, 0.0],
	"litter_straw": ["litter", 0.0, 0.0], "litter_wood": ["litter", 0.0, 0.0], "litter_sherds": ["litter", 0.0, 0.0], "litter_stones": ["litter", 0.0, 0.0], "litter_twigs": ["litter", 0.0, 0.0],
}
const ROWS := {"tree": [-20.0, 11.0], "small": [-9.0, 4.6], "plant": [-2.0, 3.6], "low": [3.5, 2.8], "rock": [8.0, 3.4], "fence": [10.5, 3.2], "plot": [18.0, 3.6], "litter": [22.0, 3.0], "wild": [32.0, 8.0]} ## z, spacing


func _initialize() -> void:
	for piece: String in PIECES:
		if not ResourceLoader.exists(DIR + piece + ".tscn"):
			_make_piece(piece, PIECES[piece] as Array)
	_make_garden()
	quit()


func _make_piece(piece: String, info: Array) -> void:
	var radius: float = info[1]
	var root: Node3D
	var solid: bool = info[0] == "rock"
	if radius > 0.0 or solid or info.size() > 3:
		var body := StaticBody3D.new()
		body.collision_mask = 0
		root = body
	else:
		root = Node3D.new()
	root.name = piece.to_pascal_case()
	var model := (load(DIR + "models/SM_%s.glb" % piece) as PackedScene).instantiate()
	model.name = "Model"
	_add(root, model, root)
	if radius > 0.0 or info.size() > 3:
		var shape := BoxShape3D.new() # a box, because the navmesh tool cuts around boxes only
		shape.size = info[3] if info.size() > 3 else Vector3(radius * 1.8, info[2], radius * 1.8)
		var trunk := CollisionShape3D.new()
		trunk.name = "Shape" if info.size() > 3 else "TrunkShape"
		trunk.shape = shape
		trunk.position = info[4] if info.size() > 4 else Vector3(0, shape.size.y / 2.0, 0)
		_add(root, trunk, root)
	if solid:
		var hull := CollisionShape3D.new()
		hull.name = "StoneShape"
		hull.shape = (model.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh.create_convex_shape(true, true)
		_add(root, hull, root)
	_save(root, DIR + piece + ".tscn")


func _make_garden() -> void:
	var root := Node3D.new()
	root.name = "SceneryGarden"
	var city := (load("res://scenes/levels/city_common/CityCommon.tscn") as PackedScene).instantiate()
	var light := city.get_node("TEMP_PlaceholderLighting")
	for part: String in ["WorldEnvironment", "Sun"]: # the same light as the city
		_add(root, light.get_node(part).duplicate(), root)
	city.free()
	var ground := StaticBody3D.new()
	ground.name = "Ground"
	_add(root, ground, root)
	var mesh := MeshInstance3D.new()
	mesh.name = "Mesh"
	var box := BoxMesh.new()
	box.size = Vector3(120, 1, 80)
	box.material = load(DIR + "MAT_scenery_ground.tres") as Material
	mesh.mesh = box
	mesh.position.y = -0.5
	_add(ground, mesh, root)
	var floor_shape := CollisionShape3D.new()
	floor_shape.name = "Shape"
	var floor_box := BoxShape3D.new()
	floor_box.size = box.size
	floor_shape.shape = floor_box
	floor_shape.position.y = -0.5
	_add(ground, floor_shape, root)
	for row: String in ROWS:
		var names: Array = PIECES.keys().filter(func(p: String) -> bool: return PIECES[p][0] == row)
		for i: int in names.size():
			var piece := (load(DIR + names[i] + ".tscn") as PackedScene).instantiate() as Node3D
			piece.position = Vector3((i - (names.size() - 1) / 2.0) * ROWS[row][1], 0, ROWS[row][0])
			_add(root, piece, root)
			var label := Label3D.new()
			label.name = "Label_" + names[i]
			label.text = (names[i] as String).replace("_", " ")
			label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
			label.pixel_size = 0.003
			label.position = piece.position + Vector3(0, 0.15, 0.9 if row != "tree" else 1.6)
			_add(root, label, root)
	var house := (load("res://scenes/world/city/house_small.tscn") as PackedScene).instantiate() as Node3D
	house.position = Vector3(-22, 0, 2) # for size
	house.rotation.y = PI / 2
	_add(root, house, root)
	var heroine := (load("res://scenes/actors/heroine.tscn") as PackedScene).instantiate() as Node3D
	heroine.position = Vector3(0, 0.05, 14)
	_add(root, heroine, root)
	_save(root, GARDEN)


func _add(parent: Node, child: Node, owned_by: Node) -> void:
	parent.add_child(child)
	child.owner = owned_by


func _save(root: Node, path: String) -> void:
	var scene := PackedScene.new()
	var error: Error = scene.pack(root)
	if error == OK:
		error = ResourceSaver.save(scene, path)
	print("SCENERY %s %s" % ["wrote" if error == OK else "FAILED to write", path])
	root.free()
