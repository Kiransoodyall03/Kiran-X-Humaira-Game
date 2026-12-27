extends RefCounted
## Gives a level's ground its height (docs/design/scenery/SCENERY_PLAN.md, "The ground"): lanes worn down by feet, open ground
## swelling between them, gullies under the eaves, a crumbling river bank and gravel bars. paint_ground.gd runs it, because
## height, wear and wet all come from the same paths. Real shapes behind it: earth banks with a gully round the houses
## (Yao-minami, Toro), straight ditches about 1.3 m wide (Makimuku), lanes trodden down by feet, no wheel ruts.
## Everything that stands on the ground keeps it at its own level, so no wall, fence or bridge end is left hanging.

const STEP := 0.5 ## metres between the mesh's points; the mask carries the finer relief for the shading
const BED := -2.7
const BASE_TOP := -0.9 ## a solid block under the thin ground, so nothing falls through; under 1.8 m of room, so no navmesh in between
const LIP := 0.7 ## how far the river bank's edge may have crumbled back
const PUDDLE := 0.05 ## deepest puddle
const BANK_FOOT := 0.36 ## how far the bank under the middle wall leans out at its foot
const BANK_CLEAR := 0.6 ## it stays upright this far to either side of anything close in front of it, so she fits through
## Ditches of the Common ring, leading to the river or the street: the wedge, then its corners (u, r).
const DITCHES := [["East", Vector2(-36, 141), Vector2(-1.5, 141), Vector2(-1.5, 124.5)], ["East", Vector2(30.5, 157.5), Vector2(30.5, 148.5), Vector2(32.2, 145), Vector2(32.2, 124.5)],
	["West", Vector2(-40, 144.3), Vector2(-20.5, 144.3), Vector2(-15.5, 141), Vector2(-2.6, 141)], ["West", Vector2(37, 137.4), Vector2(25.5, 137.4), Vector2(21.5, 134.2), Vector2(2.6, 134.3)],
	["West", Vector2(40, 148.3), Vector2(26, 148), Vector2(22, 151.1), Vector2(2.6, 151.1)]]

var rect: Rect2
var pixel: float
var size: Vector2i
var sink := PackedFloat32Array() ## how deep feet have worn it, metres
var free := PackedFloat32Array() ## 0 = has to stay level, 1 = may move
var wall := PackedFloat32Array() ## metres to the nearest building, up to 5
var bank := PackedFloat32Array() ## height of the earth heaped round that building
var ditch := PackedFloat32Array() ## how deep it is dug out, metres
var touch := PackedFloat32Array() ## 1 where something stands on the ground, fading out round it
var height := PackedFloat32Array()
var _noise := FastNoiseLite.new()


func _init(area: Rect2, metres: float, cells: Vector2i) -> void:
	rect = area
	pixel = metres
	size = cells
	for layer: PackedFloat32Array in [sink, free, wall, bank, ditch, touch, height]:
		layer.resize(size.x * size.y)
	free.fill(1.0)
	wall.fill(5.0)
	_noise.seed = 11
	_noise.frequency = 1.0
	_noise.fractal_octaves = 2


func noise(p: Vector2, metres: float, offset: float = 0.0) -> float:
	return clampf(_noise.get_noise_2d(p.x / metres + offset, p.y / metres - offset) * 1.6, -1.0, 1.0)


## `outline` stands on the ground: level up to `near` metres from it, free again past `far`. `shade` = it darkens the ground.
func keep_level(outline: PackedVector2Array, near: float, far: float, shade: bool = true) -> void:
	_round(outline, far, func(i: int, d: float) -> void:
		free[i] = minf(free[i], smoothstep(near, far, d))
		if shade:
			touch[i] = maxf(touch[i], 1.0 - smoothstep(0.0, 0.5, d)))


## Beaten earth at least `least` metres high all over `outline`, to cover a model's own floor there. After shape().
func cover(outline: PackedVector2Array, least: float) -> void:
	_round(outline, 1.2, func(i: int, d: float) -> void:
		height[i] = lerpf(height[i], maxf(height[i], least), 1.0 - smoothstep(0.6, 1.2, d))) # past the edge by more than the mesh's step


## A building: earth `heap` metres high is banked up against its walls.
func building(outline: PackedVector2Array, heap: float) -> void:
	_round(outline, 5.0, func(i: int, d: float) -> void:
		touch[i] = maxf(touch[i], 1.0 - smoothstep(0.0, 0.5, d))
		if d < wall[i]:
			wall[i] = d
			bank[i] = heap)


func _round(outline: PackedVector2Array, far: float, each: Callable) -> void:
	var box := Rect2(outline[0], Vector2.ZERO)
	for p: Vector2 in outline:
		box = box.expand(p)
	box = box.grow(far)
	for y: int in range(maxi(0, _cell(box.position).y), mini(size.y, _cell(box.end).y + 2)):
		for x: int in range(maxi(0, _cell(box.position).x), mini(size.x, _cell(box.end).x + 2)):
			var p: Vector2 = _middle(x, y)
			each.call(y * size.x + x, 0.0 if Geometry2D.is_point_in_polygon(p, outline) else _distance(p, outline))


## `trodden` = where feet keep the earth down, so there is no bank and no ditch in front of a door.
func shape(trodden: PackedFloat32Array) -> void:
	for y: int in size.y:
		for x: int in size.x:
			var i: int = y * size.x + x
			var p: Vector2 = _middle(x, y)
			var worn: float = minf(sink[i] / 0.12, 1.0)
			var open: float = lerpf(-0.10, 0.05 + 0.15 * noise(p, 11.0) + 0.03 * noise(p, 3.5, 40.0), smoothstep(1.2, 4.5, wall[i])) # rain runs off from the houses
			var lie: float = lerpf(open, 0.07 * noise(p, 7.0, 80.0) - sink[i], worn) * smoothstep(0.5, 2.0, wall[i])
			var dug := 0.0
			if wall[i] > 0.0:
				var uneven: float = 0.75 + 0.35 * noise(p, 2.6, 60.0)
				dug = bank[i] * uneven * (1.0 - smoothstep(0.55, 1.45, wall[i])) - bank[i] * 0.6 * (1.0 - smoothstep(0.0, 0.55, absf(wall[i] - 1.8)))
				dug -= ditch[i] * smoothstep(0.35, 1.0, wall[i])
			height[i] = (lie + dug * (1.0 - smoothstep(0.45, 0.85, trodden[i]))) * free[i]
	var soft: PackedFloat32Array = height.duplicate() # one round of smoothing: no creases where paths meet
	for y: int in range(1, size.y - 1):
		for x: int in range(1, size.x - 1):
			var i: int = y * size.x + x
			height[i] = soft[i] * 0.4 + (soft[i - 1] + soft[i + 1] + soft[i - size.x] + soft[i + size.x]) * 0.15


## Where rain is left standing: 1 at a puddle's edge, more under water, less above it (10 per metre). Every low spot is filled
## a few centimetres; if that spreads into a pond, or reaches a deeper spot, the water would have run on. Most have soaked away:
## it rained a day or two ago. `seen_there` = whether a puddle at that point is worth having.
func water(seen_there: Callable) -> PackedFloat32Array:
	var wet := PackedFloat32Array()
	wet.resize(height.size())
	var around: Array[int] = [-1, 1, -size.x, size.x]
	var found := PackedVector2Array()
	for y: int in range(2, size.y - 2):
		for x: int in range(2, size.x - 2):
			var start: int = y * size.x + x
			var where: Vector2 = _middle(x, y)
			if height[start] > -0.06 or around.any(func(step: int) -> bool: return height[start + step] < height[start]) or not seen_there.call(where):
				continue
			var left: float = clampf(0.5 + noise(where, 9.0, 120.0), 0.0, 1.0)
			if left < (0.6 if sink[start] > 0.05 else 0.9) or Array(found).any(func(other: Vector2) -> bool: return other.distance_to(where) < 9.0):
				continue
			var surface: float = height[start] + PUDDLE * maxf(left, 0.7)
			var pond := PackedInt32Array([start])
			var seen: Dictionary[int, bool] = {start: true}
			var runs_on := false
			var k := 0
			while k < pond.size() and pond.size() * pixel * pixel < 6.0 and not runs_on:
				runs_on = height[pond[k]] < height[start] - 0.01
				for step: int in around:
					var j: int = pond[k] + step
					if j >= 0 and j < height.size() and not seen.has(j) and height[j] < surface:
						seen[j] = true
						pond.append(j)
				k += 1
			var area: float = pond.size() * pixel * pixel
			if runs_on or area < 0.9 or area >= 6.0:
				continue
			found.append(where)
			for i: int in pond: # and a damp margin round it, fading out
				for dy: int in range(-4, 5):
					for dx: int in range(-4, 5):
						var j: int = i + dy * size.x + dx
						if j >= 0 and j < height.size(): # beside the pond it stays mud, however low: water doesn't climb over a rim
							wet[j] = maxf(wet[j], minf(1.0 + (surface - height[j]) * 10.0 - 0.9 * Vector2(dx, dy).length() * pixel, INF if seen.has(j) else 0.88))
	print("GROUND %d puddles: %s" % [found.size(), found])
	return wet


## Height at a point, between the cells.
func at(p: Vector2) -> float:
	return _sample(height, p)


## Metres to the nearest building, up to 5.
func wall_at(p: Vector2) -> float:
	return _sample(wall, p)


func _sample(layer: PackedFloat32Array, p: Vector2) -> float:
	var q: Vector2 = ((p - rect.position) / pixel - Vector2(0.5, 0.5)).clamp(Vector2.ZERO, Vector2(size) - Vector2(1.001, 1.001))
	var c := Vector2i(q)
	var f: Vector2 = q - Vector2(c)
	var i: int = c.y * size.x + c.x
	return lerpf(lerpf(layer[i], layer[i + 1], f.x), lerpf(layer[i + size.x], layer[i + size.x + 1], f.x), f.y)


## How far the bank's edge has crumbled back at `r` along the river, on side -1 or 1. Nothing crumbles under a bridge or ramp.
func lip(wedge: Transform3D, side: float, r: float) -> float:
	var hold := 1.0
	for x: float in [3.1, 3.7, 4.2]:
		for along: float in [-0.5, 0.0, 0.5]:
			var p: Vector3 = wedge * Vector3(side * x, 0.0, r + along)
			hold = minf(hold, _sample(free, Vector2(p.x, p.z)))
	return hold * LIP * clampf(0.45 + 0.5 * noise(Vector2(r, side * 50.0), 5.0) + 0.2 * noise(Vector2(r, side * 90.0), 1.3), 0.04, 1.0)


## Replaces a floor's mesh and top collision. `edges` = its sides (x at row r) in the wedge's own grid; `river` = the side
## of it that is river bank: -1 its low x, 1 its high x, 0 none.
func build_floor(body: StaticBody3D, wedge: Transform3D, from: Callable, to: Callable, rows: Vector2, river: int, material: Material, path: String) -> Error:
	var count := Vector2i(ceili(maxf(to.call(rows.y) - from.call(rows.y), to.call(rows.x) - from.call(rows.x)) / STEP), roundi((rows.y - rows.x) / STEP))
	var lines: Array[PackedVector3Array] = []
	for j: int in count.y + 1:
		var r: float = lerpf(rows.x, rows.y, float(j) / count.y)
		var a: float = from.call(r)
		var b: float = to.call(r)
		var back: float = lip(wedge, -float(river), r) if river != 0 else 0.0
		if river < 0:
			a += back
		elif river > 0:
			b -= back
		var line := PackedVector3Array()
		for i: int in count.x + 1:
			var x: float = lerpf(a, b, float(i) / count.x)
			var p: Vector3 = wedge * Vector3(x, 0.0, r)
			var y: float = at(Vector2(p.x, p.z))
			if river != 0: # the turf's edge sags before it breaks off
				y -= (0.12 + 0.14 * noise(Vector2(r, river * 30.0), 3.0)) * minf(back / 0.25, 1.0) * (1.0 - smoothstep(0.0, 1.3, absf(x - (a if river < 0 else b))))
			line.append(Vector3(x, y, r))
		if river != 0:
			var face := PackedVector3Array()
			var edge: Vector3 = line[0] if river < 0 else line[-1]
			for f: float in [0.12, 0.35, 0.6, 0.82, 1.0]: # steep all the way: no ledge to stand on
				var lean: float = back * (1.0 - pow(f, 0.8)) + 0.05 * back * noise(Vector2(r, f * 9.0), 1.1)
				face.append(Vector3(edge.x + (lean - back) * (1.0 if river < 0 else -1.0), lerpf(edge.y, -3.2, f), r))
			if river < 0:
				face.reverse()
				line = face + line
			else:
				line = line + face
		lines.append(line)
	return _finish(body, lines, material, path)


## The river's bed: gravel bars that swap sides, and earth fallen from the banks along its edges.
func build_bed(body: StaticBody3D, wedge: Transform3D, rows: Vector2, half: float, level_at: Array[Rect2], material: Material, path: String) -> Error:
	var under: float = half + 0.3 # on under the banks' faces, so there is no gap at their foot
	var count := Vector2i(roundi(under * 2.0 / STEP), roundi((rows.y - rows.x) / STEP))
	var lines: Array[PackedVector3Array] = []
	for j: int in count.y + 1:
		var r: float = lerpf(rows.x, rows.y, float(j) / count.y)
		var line := PackedVector3Array()
		var side: float = signf(sin(r * 0.21))
		for i: int in count.x + 1:
			var x: float = lerpf(-under, under, float(i) / count.x)
			var hold := 1.0
			for flat: Rect2 in level_at:
				hold = minf(hold, smoothstep(0.2, 1.4, Vector2(x, r).distance_to(Vector2(x, r).clamp(flat.position, flat.end))))
			var bar: float = 0.36 * absf(sin(r * 0.21)) * smoothstep(0.3, 2.0, x * side)
			var toe: float = 0.30 * smoothstep(half - 0.9, half, absf(x)) * (0.6 + 0.4 * noise(Vector2(r, x), 2.0))
			line.append(Vector3(x, BED + hold * (maxf(bar, toe) + 0.05 * noise(Vector2(x, r), 1.7) - 0.05), r))
		lines.append(line)
	return _finish(body, lines, material, path)


## The earth bank under the middle wall, instead of its plain box: it leans out to its foot, rain has run down it, and soil is
## heaped against the fence on top. `against` = where something stands close in front of it (u from, to). `river` = the bed
## passes under its middle.
func build_bank(body: StaticBody3D, wedge: Transform3D, against: Array[Vector2], river: bool, material: Material, path: String) -> Error:
	var box := body.get_node("Shape") as CollisionShape3D
	var solid: Vector3 = (box.shape as BoxShape3D).size
	var front: float = box.position.z + solid.z / 2.0
	var half: float = solid.x / 2.0 + 0.13 # the two wedges' banks meet at an angle
	var steps: int = roundi(half * 2.0 / 0.3)
	var lines: Array[PackedVector3Array] = []
	var shades := PackedColorArray() ## dips hold shade, ribs are bleached
	for j: int in steps + 1:
		var u: float = lerpf(-half, half, float(j) / steps)
		var hold := 1.0
		for span: Vector2 in against:
			hold = minf(hold, smoothstep(BANK_CLEAR / 2.0, 1.0, absf(u - (span.x + span.y) / 2.0) - (span.y - span.x) / 2.0))
		var low: float = 0.0 if river and absf(u) < 4.2 else -0.3
		var world: Vector3 = wedge * Vector3(u, 0.0, front)
		var line := PackedVector3Array([Vector3(u, low, front - solid.z)])
		shades.append(Color.WHITE)
		for f: float in [0.0, 0.1, 0.2, 0.32, 0.45, 0.58, 0.7, 0.82, 0.92, 1.0]:
			var y: float = lerpf(low, solid.y, f)
			var runnels: float = (0.15 * noise(Vector2(world.x, y * 0.22), 1.3) + 0.07 * noise(Vector2(world.x, y * 0.8), 0.6, 20.0)) * (1.0 - absf(f * 2.0 - 1.0) * 0.6) # down the middle; the fence and the ground hold the edges
			var slump: float = 0.10 * maxf(0.0, noise(Vector2(world.x, world.z), 5.0, 30.0)) * (1.0 - f) * (1.0 - f)
			var solid_to: float = lerpf(BANK_FOOT, 0.05, clampf(y / solid.y, 0.0, 1.0)) # the face she touches: any further out, the camera would see behind the bank
			line.append(Vector3(u, y, front + 0.03 + hold * clampf(0.27 * (1.0 - f) + slump + 0.04 + runnels, 0.0, solid_to + 0.05)))
			var shade: float = clampf(1.05 + runnels * 3.0, 0.5, 1.2) * (1.0 - 0.35 * smoothstep(0.85, 1.0, f)) * (1.0 - 0.25 * (1.0 - smoothstep(0.0, 0.15, f)))
			shades.append(Color(shade, shade, shade))
		line.append(Vector3(u, solid.y + 0.02 + 0.16 * maxf(0.0, noise(Vector2(world.x, world.z), 1.7, 70.0)), front + 0.02))
		line.append(Vector3(u, solid.y + 0.02, front - solid.z))
		shades.append_array([Color.WHITE, Color.WHITE])
		lines.append(line)
	for old: Node in body.get_children():
		if (old.name as String).begins_with("FootShape") or (old.name as String).begins_with("FaceShape"):
			body.remove_child(old)
			old.free()
	var spans: Array[Vector2] = against.duplicate()
	spans.append(Vector2(solid.x / 2.0 + BANK_CLEAR, INF))
	spans.sort()
	var from: float = -solid.x / 2.0
	for i: int in spans.size():
		var to: float = spans[i].x - BANK_CLEAR
		if to - from > 0.3:
			_lean(body, str(i), from, to, front, solid.y)
		from = maxf(from, spans[i].y + BANK_CLEAR)
	return OK if _show(body, lines, material, path, shades) != null else FAILED


## What she touches of the leaning bank from u `from` to `to`.
func _lean(body: StaticBody3D, number: String, from: float, to: float, front: float, high: float) -> void:
	var foot := BoxShape3D.new() # for the navmesh, which reads only boxes; it lies inside the face
	foot.size = Vector3(to - from, 0.2, BANK_FOOT - 0.03)
	var face := ConvexPolygonShape3D.new()
	var corners := PackedVector3Array()
	for u: float in [from, to]:
		corners.append_array([Vector3(u, 0.0, front - 0.1), Vector3(u, 0.0, front + BANK_FOOT), Vector3(u, high, front + 0.05), Vector3(u, high, front - 0.1)])
	face.points = corners
	_solid(body, "FootShape" + number, foot, Vector3((from + to) / 2.0, 0.1, front + foot.size.z / 2.0))
	_solid(body, "FaceShape" + number, face, Vector3.ZERO)


func _solid(body: StaticBody3D, label: String, shape_to: Shape3D, at_point: Vector3) -> void:
	var node := CollisionShape3D.new()
	node.name = label
	node.shape = shape_to
	node.position = at_point
	body.add_child(node)
	node.owner = body.owner


func _finish(body: StaticBody3D, lines: Array[PackedVector3Array], material: Material, path: String) -> Error:
	var mesh: ArrayMesh = _show(body, lines, material, path)
	if mesh == null:
		return FAILED
	var solid: ConcavePolygonShape3D = mesh.create_trimesh_shape()
	var error: Error = ResourceSaver.save(solid, path + "_shape.res", ResourceSaver.FLAG_COMPRESS)
	solid.take_over_path(path + "_shape.res")
	var top := body.get_node("TopShape" if body.has_node("TopShape") else "Shape") as CollisionShape3D
	top.shape = solid
	top.transform = Transform3D.IDENTITY
	return error


## Lines of points to a mesh: saved, and put in place of the body's own. Null if it can't be saved. `shades` = one per point, or none.
func _show(body: StaticBody3D, lines: Array[PackedVector3Array], material: Material, path: String, shades := PackedColorArray()) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var width: int = lines[0].size()
	var k := 0
	for line: PackedVector3Array in lines:
		for p: Vector3 in line:
			if not shades.is_empty():
				st.set_color(shades[k])
			st.add_vertex(p)
			k += 1
	for j: int in lines.size() - 1:
		for i: int in width - 1:
			var a: int = j * width + i
			var b: int = a + width
			# Alternating diagonals: no grain in the ground.
			for corner: int in ([a, a + 1, b, a + 1, b + 1, b] if (i + j) % 2 == 0 else [a, a + 1, b + 1, a, b + 1, b]) as Array[int]:
				st.add_index(corner)
	st.generate_normals()
	st.set_material(material)
	var mesh: ArrayMesh = st.commit()
	if ResourceSaver.save(mesh, path + "_mesh.res", ResourceSaver.FLAG_COMPRESS) != OK:
		return null
	mesh.take_over_path(path + "_mesh.res")
	var view := body.get_node("Mesh") as MeshInstance3D
	view.mesh = mesh
	view.transform = Transform3D.IDENTITY
	print("GROUND %s: %d triangles" % [path.get_file(), (lines.size() - 1) * (width - 1) * 2])
	return mesh


func _cell(p: Vector2) -> Vector2i:
	return Vector2i(((p - rect.position) / pixel).floor())


func _middle(x: int, y: int) -> Vector2:
	return rect.position + (Vector2(x, y) + Vector2(0.5, 0.5)) * pixel


func _distance(p: Vector2, outline: PackedVector2Array) -> float:
	var d := INF
	for i: int in outline.size():
		d = minf(d, p.distance_to(Geometry2D.get_closest_point_to_segment(p, outline[i], outline[(i + 1) % outline.size()])))
	return d
