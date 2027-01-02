class_name CityWindows
extends Node3D
## The hearth light that falls out of windows after dark. city_timber.gdshader makes the panes glow; this puts a small lamp in front
## of each lit one, found by the pane's place on the timber sheet, so no house needs an edit. The city beyond the level gets dots of
## light, and its stronghold torches; open fires light the camps. CityLight sets how bright.

const PANE_V: float = 0.989 ## the window panes' place on the sheet, as PANE_V in city_timber.gdshader
const AT_HOME: float = 0.8 ## as there: the share of buildings with a light on
const SALT: float = 885.0 ## as there; chosen so that the three empty houses and the holes in walls stay dark
const FIRE: Color = Color(1.0, 0.69, 0.38)
const TOP: float = 3.0 ## metres: panes above this are smoke holes
const ENERGY: float = 1.1
const TORCH_ENERGY: float = 7.0
const FAR_LIGHTS: int = 3 ## to a block of far houses
## On the stronghold, before a wall each: the gate, the terrace, the towers, the keep. The city's middle is at 0, 0.
const TORCHES: Array[Vector3] = [Vector3(-5.5, 13, 41.5), Vector3(5.5, 13, 41.5), Vector3(-13, 11, 27.5), Vector3(13, 11, 28.5),
	Vector3(-25, 24, 28.5), Vector3(25, 24, 28.5), Vector3(-14, 17, 13), Vector3(14, 17, 13), Vector3(-8, 22, 7.5), Vector3(8, 22, 7.5)]

var _lamps: Array[OmniLight3D] = []
var _torches: Array[OmniLight3D] = []
var _far: MultiMeshInstance3D
var _walls: Array[CollisionShape3D] = []


func _ready() -> void:
	for node: Node in owner.owner.find_children("WallsShape", "CollisionShape3D", true, false) if owner != null and owner.owner != null else []:
		if (node as CollisionShape3D).shape is BoxShape3D:
			_walls.append(node as CollisionShape3D)
	var known: Dictionary[Mesh, Array] = {}
	for node: Node in owner.owner.find_children("*", "MeshInstance3D", true, false) if owner != null and owner.owner != null else []:
		var piece: MeshInstance3D = node
		if piece.mesh == null or not at_home(piece.global_position):
			continue
		if not known.has(piece.mesh):
			known[piece.mesh] = _panes(piece)
		for pane: Transform3D in known[piece.mesh]:
			_hang(piece.global_transform * pane.origin, piece.global_basis * pane.basis.z)
	for node: Node in owner.owner.find_children("*Fire*", "StaticBody3D", true, false) if owner != null and owner.owner != null else []:
		if String(node.name).contains("CampFire") or String(node.name).contains("FirePit"):
			_hang((node as Node3D).global_position + Vector3.UP * 0.9, Vector3.ZERO, 7.0)
	_light_the_city()


func glow(windows: float) -> void:
	for lamp: OmniLight3D in _lamps:
		lamp.light_energy = ENERGY * windows
		lamp.visible = windows > 0.0
	for torch: OmniLight3D in _torches:
		torch.light_energy = TORCH_ENERGY * windows
		torch.visible = windows > 0.0
	_far.visible = windows > 0.0


func count() -> int:
	return _lamps.size()


## As in the shader: hash() of copy_hash.gdshaderinc.
static func at_home(place: Vector3) -> bool:
	return _hash(roundi(place.x * 2.0) + int(SALT), roundi(place.z * 2.0) + int(SALT)) < AT_HOME


static func _hash(x: int, y: int) -> float:
	const BITS: int = 0xFFFFFFFF
	var h: int = ((x & BITS) * 1597334677 & BITS) ^ ((y & BITS) * 3812015801 & BITS)
	h = (h ^ (h >> 16)) * 2246822519 & BITS
	h = (h ^ (h >> 13)) * 3266489917 & BITS
	return float(h ^ (h >> 16)) / 4294967295.0


func _hang(at: Vector3, outward: Vector3, reach: float = 4.5) -> void:
	var spot: Vector3 = at + outward.normalized() * 0.6
	for wall: CollisionShape3D in _walls: # houses stand close: not inside the neighbour's
		var size: Vector3 = (wall.shape as BoxShape3D).size
		if AABB(-size / 2.0, size).has_point(wall.global_transform.affine_inverse() * spot):
			return
	var lamp := OmniLight3D.new()
	lamp.light_color = FIRE
	lamp.light_specular = 0.2
	lamp.omni_range = reach
	lamp.omni_attenuation = 1.2
	lamp.distance_fade_enabled = true
	lamp.distance_fade_begin = 32.0
	lamp.distance_fade_length = 10.0
	add_child(lamp)
	lamp.global_position = spot
	_lamps.append(lamp)


func _light_the_city() -> void:
	var spots: Array[Vector3] = TORCHES.duplicate()
	for at: Vector3 in TORCHES:
		var torch := OmniLight3D.new()
		torch.light_color = FIRE
		torch.light_specular = 0.0
		torch.omni_range = 16.0
		add_child(torch)
		torch.global_position = at + Vector3(0.0, 0.0, 1.5)
		_torches.append(torch)
	var random := RandomNumberGenerator.new()
	random.seed = 1
	for walls: String in ["Walls", "HallWalls"]:
		for node: Node in owner.owner.find_children(walls, "MultiMeshInstance3D", true, false) if owner != null and owner.owner != null else []:
			var blocks: MultiMeshInstance3D = node
			var box: AABB = blocks.multimesh.mesh.get_aabb()
			for i: int in blocks.multimesh.instance_count:
				for n: int in FAR_LIGHTS:
					var z: float = box.end.z + 1.8 if random.randf() < 0.5 else box.position.z - 1.8
					var local := Vector3(random.randf_range(box.position.x, box.end.x), random.randf_range(1.8, 3.0), z) # out in the lane: eaves would hide it
					spots.append(blocks.global_transform * blocks.multimesh.get_instance_transform(i) * local)
	var dots := MultiMesh.new()
	dots.transform_format = MultiMesh.TRANSFORM_3D
	dots.mesh = QuadMesh.new()
	dots.instance_count = spots.size()
	for i: int in spots.size():
		dots.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * (2.6 if i < TORCHES.size() else 1.5)), spots[i]))
	_far = MultiMeshInstance3D.new()
	_far.multimesh = dots
	_far.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var look := ShaderMaterial.new()
	look.shader = preload("res://shaders/far_light.gdshader")
	_far.material_override = look
	_far.top_level = true
	add_child(_far)


## The model's window panes: middle, and z = out of the wall.
func _panes(piece: MeshInstance3D) -> Array:
	var boxes: Array[AABB] = []
	for surface: int in piece.mesh.get_surface_count():
		var look: ShaderMaterial = piece.get_active_material(surface) as ShaderMaterial
		if look == null or not look.shader.resource_path.ends_with("/city_timber.gdshader"):
			continue
		var arrays: Array = piece.mesh.surface_get_arrays(surface)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var sheet: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
		for i: int in points.size():
			if absf(1.0 - sheet[i].y - PANE_V) > 0.002 or points[i].y > TOP:
				continue
			var found: bool = false
			for b: int in boxes.size():
				if boxes[b].grow(1.4 - boxes[b].get_longest_axis_size()).has_point(points[i]):
					boxes[b] = boxes[b].expand(points[i])
					found = true
					break
			if not found:
				boxes.append(AABB(points[i], Vector3.ZERO))
	var panes: Array = []
	for box: AABB in boxes:
		var middle: Vector3 = box.get_center()
		var outward: Vector3 = Vector3(signf(middle.x), 0.0, 0.0) if box.size.x < box.size.z else Vector3(0.0, 0.0, signf(middle.z))
		if box.size.y > 0.2 and box.size.y < 1.2 and outward != Vector3.ZERO:
			panes.append(Transform3D(Basis(outward.cross(Vector3.UP), Vector3.UP, outward), middle))
	return panes
