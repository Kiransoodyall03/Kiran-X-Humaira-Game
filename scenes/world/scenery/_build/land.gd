extends SceneTree
## Puts the land round the city together: land_around.tscn, used by both ring levels, from what land.py made. Looks only.
## godot --headless --path . --script res://scenes/world/scenery/_build/land.gd  (after land.py and an import)

const DIR := "res://scenes/world/scenery/"
const PLACES := DIR + "_build/_cache/land.json"
const CLOSE_TREES := ["hackberry", "oak_large", "willow_bank", "chestnut"] ## these stand close enough for real leaves
const EIGHTHS := 8 ## a MultiMesh is drawn whole or not at all, so the far trees are cut in eighths like the ground
## Flocks: middle (x, height, z), how many, circle radius, metres a second, wing beats a second, wingspan, colour.
## Egrets and crows are twice their real size: at 300 m a real crow is two pixels and looks like dirt.
const FLOCKS := [
	[Vector3(215, 62, 330), 3, 46.0, 9.0, 0.0, 2.3, Color(0.09, 0.07, 0.055)], # black kites over the way out of the gap
	[Vector3(-330, 74, -120), 2, 60.0, 9.5, 0.0, 2.3, Color(0.09, 0.07, 0.055)],
	[Vector3(-330, 13, 290), 10, 85.0, 10.0, 2.2, 2.8, Color(0.86, 0.86, 0.84)], # white egrets over the paddies
	[Vector3(120, 14, 430), 6, 70.0, 10.0, 2.2, 2.8, Color(0.86, 0.86, 0.84)],
	[Vector3(335, 30, 300), 11, 34.0, 9.0, 2.6, 2.7, Color(0.03, 0.03, 0.035)], # crows over the burnt village
]

var _root := Node3D.new()
var _failed := false


func _initialize() -> void:
	if not FileAccess.file_exists(PLACES):
		push_error("SCENERY: %s is missing, run land.py first" % PLACES)
		quit(1)
		return
	_root.name = "LandAround"
	var places: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(PLACES)) as Dictionary
	var ground := (load(DIR + "models/SM_land.glb") as PackedScene).instantiate()
	ground.name = "Ground"
	_add(_root, ground)
	var bits := (load(DIR + "models/SM_land_bits.glb") as PackedScene).instantiate()
	for kind: String in ["tree", "grove", "cedar", "bush"]:
		var by_eighth: Array[Array] = []
		for i: int in EIGHTHS:
			by_eighth.append([])
		for place: Array in places[kind]:
			var bearing: float = fposmod(rad_to_deg(atan2(place[0] as float, -(place[2] as float))), 360.0)
			by_eighth[int(bearing * EIGHTHS / 360.0) % EIGHTHS].append(place)
		var group := Node3D.new()
		group.name = kind.capitalize() + ("es" if kind == "bush" else "s")
		_add(_root, group)
		for i: int in EIGHTHS:
			_copies(group, "%s_%d" % [kind, i], _mesh(bits, "SM_land_" + kind), _transforms(by_eighth[i]))
	for kind: String in ["house", "store", "ruin", "tuft"]:
		_copies(_root, kind + "s", _mesh(bits, "SM_land_" + kind), _transforms(places[kind] as Array))
	bits.free()
	var close: Array = places["close_tree"]
	for i: int in CLOSE_TREES.size():
		var model := (load(DIR + "models/SM_%s.glb" % CLOSE_TREES[i]) as PackedScene).instantiate()
		_copies(_root, "close_" + CLOSE_TREES[i], _mesh(model, "SM_%s_far" % CLOSE_TREES[i]), _transforms(close.filter(func(p: Array) -> bool: return close.find(p) % CLOSE_TREES.size() == i)))
		model.free()
	var smoke := _copies(_root, "smoke", _strip(), _transforms(places["smoke"] as Array))
	smoke.custom_aabb = AABB(Vector3(-900, -10, -900), Vector3(1800, 180, 1800)) # the shader bends it out of its own bounds
	var fire := MeshInstance3D.new() # the far fire up the valley: the same strip, bigger and darker
	fire.name = "FarFire"
	fire.mesh = smoke.multimesh.mesh
	fire.material_override = load(DIR + "MAT_scenery_land_fire.tres") as Material
	fire.transform = Transform3D(Basis.from_scale(Vector3(4.2, 2.7, 4.2)), Vector3(1700.0 * sin(deg_to_rad(132.0)), 30.0, -1700.0 * cos(deg_to_rad(132.0))))
	fire.custom_aabb = AABB(Vector3(-60, 0, -60), Vector3(120, 100, 120))
	fire.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_add(_root, fire)
	_birds()
	_clouds()
	var scene := PackedScene.new()
	var error: Error = scene.pack(_root)
	if error == OK:
		error = ResourceSaver.save(scene, DIR + "land_around.tscn")
	_root.free()
	print("SCENERY %s land_around.tscn" % ("FAILED to write" if error != OK or _failed else "wrote"))
	quit(0 if error == OK and not _failed else 1)


func _add(parent: Node, child: Node) -> void:
	parent.add_child(child)
	child.owner = _root


func _mesh(model: Node, part: String) -> Mesh:
	return (model.find_child(part, true, false) as MeshInstance3D).mesh


## Twelve numbers a copy. Written as one buffer, because headless Godot ignores set_instance_transform().
func _transforms(places: Array) -> PackedFloat32Array:
	var buffer := PackedFloat32Array()
	for place: Array in places:
		var size: float = place[3]
		var basis := Basis(Vector3.UP, place[4] as float).scaled_local(Vector3(size, size * (place[5] as float), size))
		for row: int in 3:
			buffer.append_array([basis.x[row], basis.y[row], basis.z[row], place[row] as float])
	return buffer


func _copies(parent: Node, label: String, mesh: Mesh, buffer: PackedFloat32Array, custom := false) -> MultiMeshInstance3D:
	var multi := MultiMesh.new()
	multi.transform_format = MultiMesh.TRANSFORM_3D
	multi.use_colors = custom
	multi.use_custom_data = custom
	multi.mesh = mesh
	multi.instance_count = buffer.size() / (20 if custom else 12)
	multi.buffer = buffer
	var node := MultiMeshInstance3D.new()
	node.name = label.to_pascal_case()
	node.multimesh = _save(multi, label) as MultiMesh
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_add(parent, node)
	return node


func _save(resource: Resource, label: String) -> Resource:
	var path: String = DIR + "land/%s.res" % label
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(DIR + "land"))
	if ResourceSaver.save(resource, path, ResourceSaver.FLAG_COMPRESS) != OK:
		_failed = true
	return load(path)


func _surface(vertices: PackedVector3Array, uvs: PackedVector2Array, indices: PackedInt32Array, material: String) -> ArrayMesh:
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = vertices
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	arrays[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	mesh.surface_set_material(0, load(DIR + "MAT_scenery_%s.tres" % material) as Material)
	return mesh


## A smoke column: eight pieces up. The shader gives it its size.
func _strip() -> ArrayMesh:
	var vertices := PackedVector3Array()
	var uvs := PackedVector2Array()
	var indices := PackedInt32Array()
	for i: int in 9:
		for side: int in 2:
			vertices.append(Vector3(side - 0.5, i / 8.0, 0))
			uvs.append(Vector2(side, i / 8.0))
		if i > 0:
			var k: int = i * 2
			indices.append_array([k - 2, k - 1, k, k - 1, k + 1, k])
	return _surface(vertices, uvs, indices, "land_smoke")


func _birds() -> void:
	var vertices := PackedVector3Array([Vector3(0, 0, -0.26), Vector3(0, 0.02, 0.05), Vector3(0, 0, 0.24), Vector3(0.05, 0, -0.08), Vector3(-0.05, 0, -0.08), # beak, back, tail, shoulders
		Vector3(0.24, 0, -0.11), Vector3(0.5, 0, 0.02), Vector3(0.22, 0, 0.05), Vector3(-0.24, 0, -0.11), Vector3(-0.5, 0, 0.02), Vector3(-0.22, 0, 0.05)])
	var uvs := PackedVector2Array()
	uvs.resize(vertices.size())
	var bird := _surface(vertices, uvs, PackedInt32Array([0, 3, 4, 4, 3, 2, 3, 5, 1, 5, 7, 1, 5, 6, 7, 4, 1, 8, 8, 1, 10, 8, 10, 9]), "land_birds")
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	var buffer := PackedFloat32Array()
	for flock: Array in FLOCKS:
		var middle: Vector3 = flock[0]
		var colour: Color = flock[6]
		var lead: float = rng.randf()
		for i: int in flock[1] as int:
			var p: Vector3 = middle + Vector3(rng.randfn(0, 9), rng.randfn(0, 5), rng.randfn(0, 9))
			var size: float = (flock[5] as float) * rng.randf_range(0.9, 1.1)
			var gliding: bool = flock[4] == 0.0
			var on_circle: float = rng.randf() if gliding else lead + rng.randfn(0, 0.035)
			buffer.append_array([size, 0, 0, p.x, 0, size, 0, p.y, 0, 0, size, p.z, colour.r, colour.g, colour.b, 1.0,
				(flock[2] as float) * rng.randf_range(0.9, 1.1) if gliding else flock[2] as float, flock[3], fposmod(on_circle, 1.0), flock[4]])
	_copies(_root, "birds", bird, buffer, true).custom_aabb = AABB(Vector3(-600, 0, -600), Vector3(1200, 160, 1200))


## The band the clouds are painted on: from the horizon to 60 degrees up, just inside how far the camera sees.
func _clouds() -> void:
	var vertices := PackedVector3Array()
	var uvs := PackedVector2Array()
	var indices := PackedInt32Array()
	for row: int in 9:
		for i: int in 49:
			var up: float = deg_to_rad(row * 7.5)
			vertices.append(Vector3(0, 0, -3690.0).rotated(Vector3.RIGHT, up).rotated(Vector3.UP, -i * TAU / 48.0))
			uvs.append(Vector2(i / 48.0, 1.0 - row / 8.0))
			if row > 0 and i > 0:
				var k: int = row * 49 + i
				indices.append_array([k - 50, k - 49, k, k - 50, k, k - 1])
	var node := MeshInstance3D.new()
	node.name = "Clouds"
	node.mesh = _save(_surface(vertices, uvs, indices, "land_clouds"), "cloud_band") as Mesh
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.sorting_offset = -5000.0 # behind the smoke
	_add(_root, node)
