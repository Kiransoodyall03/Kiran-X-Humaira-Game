@tool
class_name CityWeather
extends Node3D
## The weather's moving parts in a city level: falling rain, splashes, dripping eaves, blown leaves and drifting clouds. CityLight
## says how hard it blows and rains. Rain stops at roofs by `roof_map`, the height of the first solid thing under the open sky.

const BOX: float = 40.0 ## as in rain.gdshader
const CELL: float = 0.5 ## metres of the roof map
const RAYS_A_FRAME: int = 4000
const NOTHING: float = -100.0
const CEILING: float = 40.0 ## rays start here
const MOST_DRIPS: int = 3000
const DROP_SPEED: float = 9.0
const SHOWER_SECONDS: float = 80.0 ## from one hard shower to the next
const SOAK_SECONDS: float = 15.0
const DRY_SECONDS: float = 75.0

var rain: float = 0.0 ## 0-1, what the light asks for; showers come and go below it
var wet: float = 0.0 ## what the ground is heading for

var _wet_now: float = 0.0
var _rain_now: float = 0.0
var _clock: float = 0.0
var _drift: float = 0.0
var _fallen: Vector3 = Vector3.ZERO
var _carried: Vector3 = Vector3.ZERO
var _roof_texture: ImageTexture
var _heights: Image
var _corner: Vector2
var _streaks: MultiMeshInstance3D
var _splashes: MultiMeshInstance3D
var _drips: MultiMeshInstance3D
var _leaves: MultiMeshInstance3D


func _ready() -> void:
	_streaks = _swarm(preload("res://shaders/rain.gdshader"), 14000, 0)
	_splashes = _swarm(preload("res://shaders/rain.gdshader"), 1800, 1)
	_leaves = _swarm(preload("res://shaders/blown_leaf.gdshader"), 260, 0)
	if not Engine.is_editor_hint():
		_map_roofs()


func _process(delta: float) -> void:
	_clock = fmod(_clock + delta, SHOWER_SECONDS)
	_rain_now = rain * (0.65 + 0.35 * cos(_clock * TAU / SHOWER_SECONDS))
	_wet_now = move_toward(_wet_now, wet, delta / (SOAK_SECONDS if wet > _wet_now else DRY_SECONDS))
	var blows: Vector2 = Wind.way() * Wind.strength
	var fall := Vector3(blows.x * 1.8, -DROP_SPEED, blows.y * 1.8)
	_fallen = (_fallen + fall * delta).posmod(BOX)
	_carried = (_carried + Vector3(blows.x * 2.2, -0.7, blows.y * 2.2) * delta).posmod(BOX)
	_drift = fposmod(_drift + delta * Wind.strength / 1800.0, 1.0)
	for swarm: MultiMeshInstance3D in [_streaks, _splashes]:
		swarm.visible = _rain_now > 0.01
	(_streaks.material_override as ShaderMaterial).set_shader_parameter(&"fallen", _fallen)
	(_streaks.material_override as ShaderMaterial).set_shader_parameter(&"fall", fall)
	(_leaves.material_override as ShaderMaterial).set_shader_parameter(&"drifted", _carried)
	if _drips != null:
		_drips.visible = _wet_now > 0.01
	_tell()


func _exit_tree() -> void:
	RenderingServer.global_shader_parameter_set(&"roof_rect", Vector4.ZERO)
	RenderingServer.global_shader_parameter_set(&"roof_map", RID())


## No waiting: everything as wet and rainy as it will get.
func settle() -> void:
	_wet_now = wet
	_clock = 0.0
	_rain_now = rain
	_tell()


func rain_now() -> float:
	return _rain_now


func wet_now() -> float:
	return _wet_now


func roofs_mapped() -> bool:
	return _drips != null


## Height of the first solid thing under the open sky, NOTHING where the map has none.
func roof_at(spot: Vector3) -> float:
	var cell := Vector2i(((Vector2(spot.x, spot.z) - _corner) / CELL).floor())
	if _heights == null or not Rect2i(Vector2i.ZERO, _heights.get_size()).has_point(cell):
		return NOTHING
	return _heights.get_pixelv(cell).r


func _tell() -> void:
	RenderingServer.global_shader_parameter_set(&"rain", _rain_now)
	RenderingServer.global_shader_parameter_set(&"wetness", _wet_now)
	RenderingServer.global_shader_parameter_set(&"cloud_drift", _drift)


func _swarm(shader: Shader, count: int, kind: int) -> MultiMeshInstance3D:
	var mesh := MultiMesh.new()
	mesh.transform_format = MultiMesh.TRANSFORM_3D
	mesh.use_custom_data = kind == 2
	mesh.mesh = QuadMesh.new()
	mesh.instance_count = count
	for i: int in count:
		mesh.set_instance_transform(i, Transform3D.IDENTITY)
	var swarm := MultiMeshInstance3D.new()
	swarm.multimesh = mesh
	swarm.custom_aabb = AABB(Vector3(-1000, -100, -1000), Vector3(2000, 300, 2000)) # the shader moves them round the camera
	swarm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	swarm.top_level = true
	var look := ShaderMaterial.new()
	look.shader = shader
	if shader.resource_path.ends_with("rain.gdshader"):
		look.set_shader_parameter(&"kind", kind)
		look.render_priority = 1 # its box is centred on the level, so sorting by distance would put the river over it
	swarm.material_override = look
	add_child(swarm)
	return swarm


## Rays straight down on a grid over the level's ground, a few thousand a frame.
func _map_roofs() -> void:
	await get_tree().physics_frame
	await get_tree().physics_frame
	if not is_inside_tree():
		return
	var area: AABB = _ground_box()
	if area.size.x < CELL or area.size.z < CELL:
		return
	var wide: int = ceili(area.size.x / CELL)
	var deep: int = ceili(area.size.z / CELL)
	var heights := PackedFloat32Array()
	heights.resize(wide * deep)
	var ray := PhysicsRayQueryParameters3D.new()
	ray.collision_mask = 1 # world
	var unseen: Array[RID] = [] # the level's invisible walls stop no rain
	for body: Node in owner.owner.find_children("*", "StaticBody3D", true, false):
		if body.get_parent().name == &"Boundary_Invisible":
			unseen.append((body as StaticBody3D).get_rid())
	ray.exclude = unseen
	for i: int in heights.size():
		if i % RAYS_A_FRAME == RAYS_A_FRAME - 1:
			await get_tree().physics_frame
			if not is_inside_tree():
				return
		ray.from = Vector3(area.position.x + (float(i % wide) + 0.5) * CELL, CEILING, area.position.z + (float(i / wide) + 0.5) * CELL)
		ray.to = ray.from + Vector3.DOWN * 60.0
		var hit: Dictionary = get_world_3d().direct_space_state.intersect_ray(ray)
		heights[i] = NOTHING if hit.is_empty() else (hit["position"] as Vector3).y
	_heights = Image.create_from_data(wide, deep, false, Image.FORMAT_RF, heights.to_byte_array())
	_corner = Vector2(area.position.x, area.position.z)
	_roof_texture = ImageTexture.create_from_image(_heights)
	RenderingServer.global_shader_parameter_set(&"roof_map", _roof_texture)
	RenderingServer.global_shader_parameter_set(&"roof_rect", Vector4(area.position.x, area.position.z, 1.0 / (wide * CELL), 1.0 / (deep * CELL)))
	_hang_drips(heights, wide, deep, area)


func _ground_box() -> AABB:
	var box := AABB()
	for node: Node in owner.owner.find_children("*", "MeshInstance3D", true, false) if owner != null and owner.owner != null else []:
		var piece: MeshInstance3D = node
		if piece.mesh == null or piece.mesh.get_surface_count() == 0:
			continue
		var look: ShaderMaterial = piece.get_active_material(0) as ShaderMaterial
		if look != null and look.shader.resource_path.ends_with("/ground.gdshader"):
			var one: AABB = piece.global_transform * piece.get_aabb()
			box = box.merge(one) if box.has_surface() else one
	return box


## Drops fall where a roof ends: a cell with one at least 1.6 m lower beside it.
func _hang_drips(heights: PackedFloat32Array, wide: int, deep: int, area: AABB) -> void:
	var edges: Array[Vector4] = [] # x, y, z and the height it falls to
	for i: int in heights.size():
		if i % RAYS_A_FRAME == RAYS_A_FRAME - 1:
			await get_tree().physics_frame
			if not is_inside_tree():
				return
		var x: int = i % wide
		var z: int = i / wide
		for step: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			var to := Vector2i(x, z) + step
			if to.x < 0 or to.y < 0 or to.x >= wide or to.y >= deep:
				continue
			var below: float = heights[to.y * wide + to.x]
			if below > NOTHING and heights[i] - below > 1.6 and heights[i] - below < 8.0:
				edges.append(Vector4(area.position.x + (x + 0.5 + step.x * 0.5) * CELL, heights[i], area.position.z + (z + 0.5 + step.y * 0.5) * CELL, below))
	var random := RandomNumberGenerator.new()
	random.seed = 1
	var count: int = mini(edges.size(), MOST_DRIPS)
	_drips = _swarm(preload("res://shaders/rain.gdshader"), count, 2)
	for i: int in count:
		var swap: int = random.randi_range(i, edges.size() - 1)
		var one: Vector4 = edges[swap]
		edges[swap] = edges[i]
		_drips.multimesh.set_instance_transform(i, Transform3D(Basis.IDENTITY, Vector3(one.x, one.y, one.z)))
		_drips.multimesh.set_instance_custom_data(i, Color(one.w, 0.0, 0.0))
