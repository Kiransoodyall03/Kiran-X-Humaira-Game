extends SceneTree
## Puts together city_silhouette.tscn and city_silhouette_outer.tscn from what backdrop.py made (see there). Looks only.
## godot --headless --path . --script res://scenes/world/city/_build/build_backdrop.gd -- in=<folder> [out=<folder>]
## Without `out` it writes into the project. City tests read the copies' places from each MultiMesh's buffer: twelve numbers a copy.

const CITY := "res://scenes/world/city/"
const PARTS := CITY + "backdrop/" ## where the finished meshes live, whatever `out` says
const BITS := "res://scenes/world/scenery/MAT_scenery_land_bits.tres"
const SMOKE := "res://scenes/world/scenery/land/smoke.res"
const LOOKS: Dictionary[String, String] = {
	"thatch": CITY + "MAT_town_thatch.tres", "timber": CITY + "MAT_town_timber.tres", "cloth": CITY + "MAT_town_cloth.tres"}
## Scene, root, ids and the parts that differ. The ids are the ones the scenes have always had.
const SCENES: Array[Dictionary] = [
	{"file": "city_silhouette", "root": "CitySilhouette", "uid": "uid://bn6033vf4wnos", "id": 1022808618, "places": "common", "grounds": ["common_part", "outer_all"],
		"ids": {"OfficialsTerrace": 993633984, "StrongholdTerrace": 1766726370, "CommonRingGround": 2016260432, "OuterRingGround": 1881707125, "Walls": 420826962, "Roofs": 858152430, "Fences": 1008582886}},
	{"file": "city_silhouette_outer", "root": "CitySilhouetteOuter", "uid": "uid://c6voem2bxyyuf", "id": 342980992, "places": "outer", "grounds": ["common_all", "outer_part"],
		"ids": {"OfficialsTerrace": 133547427, "StrongholdTerrace": 931869863, "CommonRingGround": 1318360819, "OuterRingGround": 74223608, "Walls": 47302475, "Roofs": 480740340, "Fences": 2118741299}},
]

var _from := ""
var _to := PARTS
var _scenes := CITY
var _failed := false


func _initialize() -> void:
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("in="):
			_from = arg.substr(3)
		elif arg.begins_with("out="):
			_to = arg.substr(4) + "/"
			_scenes = _to
	var places: Variant = JSON.parse_string(FileAccess.get_file_as_string(_from + "/places.json"))
	if not places is Dictionary:
		push_error("BACKDROP: no places.json in '%s': run backdrop.py first" % _from)
		quit(1)
		return
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(_to))
	var earth := StandardMaterial3D.new()
	earth.vertex_color_use_as_albedo = true
	earth.roughness = 0.9
	earth.resource_name = "backdrop_earth"
	earth = _save(earth, "MAT_backdrop_earth.tres") as StandardMaterial3D
	for scene: Dictionary in SCENES:
		_write(scene, (places as Dictionary)[scene["places"]] as Dictionary, earth)
	quit(1 if _failed else 0)


func _write(scene: Dictionary, places: Dictionary, earth: Material) -> void:
	var tag: String = scene["places"]
	var grounds: Array = scene["grounds"]
	var bits := load(BITS) as Material
	var nodes: Array[Array] = [ # name, the resource it shows
		["OfficialsTerrace", _mesh("officials", "goods", earth)], ["StrongholdTerrace", _mesh("stronghold", "goods", bits)],
		["CommonRingGround", _mesh(grounds[0] as String, "goods", earth)], ["OuterRingGround", _mesh(grounds[1] as String, "goods", earth)],
		["Banners", _mesh("stronghold", "cloth")],
		["Walls", _copies(tag + "_walls", _mesh("lot", "timber"), places["lot"] as Array)], ["Roofs", _copies(tag + "_roofs", _mesh("lot", "thatch"), places["lot"] as Array)],
		["Fences", _copies(tag + "_fences", _mesh("fence", "timber"), places["fence"] as Array)],
		["HallWalls", _copies(tag + "_hall_walls", _mesh("hall", "timber"), places["hall"] as Array)], ["HallRoofs", _copies(tag + "_hall_roofs", _mesh("hall", "thatch"), places["hall"] as Array)],
		["PitHomes", _copies(tag + "_pits", _mesh("pit", "thatch"), places["pit"] as Array)],
		["Smoke", _copies(tag + "_smoke", (load(SMOKE) as MultiMesh).mesh, places["smoke"] as Array)],
	]
	var head := ""
	var body := ""
	var triangles := 0
	var calls := 0
	for i: int in nodes.size():
		var label: String = nodes[i][0]
		var shown: Resource = nodes[i][1]
		var multi := shown as MultiMesh
		var mesh: Mesh = multi.mesh if multi != null else shown as Mesh
		var faces: int = mesh.get_faces().size() / 3 * (multi.instance_count if multi != null else 1)
		triangles += faces
		calls += mesh.get_surface_count()
		print("  %-18s %6d triangles" % [label, faces])
		head += '[ext_resource type="%s" path="%s" id="%d"]\n' % [shown.get_class(), shown.resource_path, i + 1]
		var ids: Dictionary = scene["ids"]
		body += '\n[node name="%s" type="%s" parent="."%s]\n' % [label, "MultiMeshInstance3D" if multi != null else "MeshInstance3D", " unique_id=%d" % ids[label] if ids.has(label) else ""]
		body += "cast_shadow = 0\n"
		if label == "Smoke": # the shader bends it out of its own bounds
			body += "custom_aabb = AABB(-140, 0, -140, 280, 100, 280)\n"
		elif label == "Banners":
			body += "extra_cull_margin = 4.0\n"
		body += '%s = ExtResource("%d")\n' % ["multimesh" if multi != null else "mesh", i + 1]
	var file := FileAccess.open(_scenes + (scene["file"] as String) + ".tscn", FileAccess.WRITE)
	if file == null:
		push_error("BACKDROP: cannot write %s" % scene["file"])
		_failed = true
		return
	file.store_string('[gd_scene format=3 uid="%s"]\n\n%s\n[node name="%s" type="Node3D" unique_id=%d]\n%s' % [scene["uid"], head, scene["root"], scene["id"], body])
	print("BACKDROP %s: %d triangles, %d draw calls" % [scene["file"], triangles, calls])
	if triangles > 60000 or calls > 12:
		push_error("BACKDROP: over its 60,000 triangles or 12 draw calls")
		_failed = true


## One material's part of a model, saved on its own.
func _mesh(piece: String, slot: String, look: Material = null) -> Mesh:
	var file: String = "%s_%s.res" % [piece, slot]
	if ResourceLoader.has_cached(PARTS + file):
		return load(PARTS + file) as Mesh
	var state := GLTFState.new()
	var model := GLTFDocument.new()
	if model.append_from_file("%s/SM_backdrop_%s.glb" % [_from, piece], state) != OK:
		_failed = true
		return ArrayMesh.new()
	var root_node: Node = model.generate_scene(state)
	for node: Node in root_node.find_children("*", "MeshInstance3D", true, false):
		var mesh := (node as MeshInstance3D).mesh as ArrayMesh
		if mesh.surface_get_material(0).resource_name == "town_" + slot:
			mesh.surface_set_material(0, look if look != null else load(LOOKS[slot]) as Material)
			root_node.free()
			return _save(mesh, file) as Mesh
	push_error("BACKDROP: %s has no %s" % [piece, slot])
	_failed = true
	root_node.free()
	return ArrayMesh.new()


func _copies(label: String, mesh: Mesh, places: Array) -> MultiMesh:
	var buffer := PackedFloat32Array()
	for p: Array in places:
		var basis := Basis(Vector3.UP, p[3] as float).scaled_local(Vector3(p[4] as float, p[5] as float, p[6] as float))
		for row: int in 3:
			buffer.append_array([basis.x[row], basis.y[row], basis.z[row], p[row] as float])
	var multi := MultiMesh.new()
	multi.transform_format = MultiMesh.TRANSFORM_3D
	multi.mesh = mesh
	multi.instance_count = places.size()
	multi.buffer = buffer
	return _save(multi, label + ".res") as MultiMesh


var _kept: Array[Resource] = [] # so that the next part finds this one under its final path


func _save(resource: Resource, file: String) -> Resource:
	resource.take_over_path(PARTS + file)
	if ResourceSaver.save(resource, _to + file, ResourceSaver.FLAG_COMPRESS) != OK:
		push_error("BACKDROP: cannot save %s" % file)
		_failed = true
	_kept.append(resource)
	return resource
