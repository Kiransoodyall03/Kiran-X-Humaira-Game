extends RefCounted
## Tells whether a plant stands on what you see: its roots (the lowest points of its model) against the visible surfaces, which
## can differ from the collision. Used when planting (place_common.gd) and by the city tests.

const LAYER := 1 << 19 ## the visible surfaces, as solids of their own
const LOW := 0.03 ## metres above the plant's origin that still count as root
const HANGS := 0.08 ## a root this far above the surface shows air under it

static var _points: Dictionary[String, PackedVector3Array] = {}


## Makes everything solid you see under `level` hittable on LAYER. Wait two physics frames before the first ray.
static func add_surfaces(level: Node3D, into: Node) -> void:
	var shapes: Dictionary[Mesh, Shape3D] = {}
	for node: Node in level.find_children("*", "MeshInstance3D", true, false):
		var part := node as MeshInstance3D
		if part.mesh == null or not part.is_visible_in_tree() or String(part.name).ends_with("_far") or String(level.get_path_to(part)).contains("Trees/") or String(part.name) in ["RiverWater", "DebugVolume"]:
			continue
		if not shapes.has(part.mesh):
			shapes[part.mesh] = part.mesh.create_trimesh_shape()
		if shapes[part.mesh] == null:
			continue
		var body := StaticBody3D.new()
		body.collision_layer = LAYER
		body.collision_mask = 0
		var shape := CollisionShape3D.new()
		shape.shape = shapes[part.mesh]
		body.add_child(shape)
		into.add_child(body)
		body.global_transform = part.global_transform


## Up to 48 root points of a plant scene: the outermost ones all round, then some from everywhere between.
static func points(plant: Node3D) -> PackedVector3Array:
	var key: String = plant.scene_file_path
	if _points.has(key):
		return _points[key]
	var low := PackedVector3Array()
	for node: Node in plant.find_children("*", "MeshInstance3D", true, false):
		if String(node.name).ends_with("_far"):
			continue
		var at := Transform3D.IDENTITY
		var up: Node = node
		while up != plant:
			at = (up as Node3D).transform * at
			up = up.get_parent()
		for v: Vector3 in (node as MeshInstance3D).mesh.get_faces():
			if (at * v).y < LOW:
				low.append(at * v)
	var some := PackedVector3Array()
	if not low.is_empty():
		for i: int in 16:
			var way := Vector3.RIGHT.rotated(Vector3.UP, TAU * i / 16.0)
			var best: Vector3 = low[0]
			for v: Vector3 in low:
				if v.dot(way) > best.dot(way):
					best = v
			some.append(best)
		for i: int in mini(32, low.size()):
			some.append(low[i * low.size() / mini(32, low.size())])
	_points[key] = some
	return some


## How far each root point hangs above the surface under it (metres); below 0 it is in the ground.
static func gaps(plant: Node3D, at: Transform3D, space: PhysicsDirectSpaceState3D) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	for p: Vector3 in points(plant):
		var root: Vector3 = at * p
		var ray := PhysicsRayQueryParameters3D.create(root + Vector3.UP * 0.6, root + Vector3.DOWN * 9.0, LAYER)
		var hit: Dictionary = space.intersect_ray(ray)
		if hit.is_empty(): # a ray can slip through the seam between two triangles
			ray.from += Vector3(0.01, 0.0, 0.013)
			ray.to += Vector3(0.01, 0.0, 0.013)
			hit = space.intersect_ray(ray)
		out.append(9.0 if hit.is_empty() else root.y - (hit["position"] as Vector3).y)
	return out
