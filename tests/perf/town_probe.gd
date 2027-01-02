extends SceneTree
## Windowed look and cost probe for the Common ring, or with `outer` the Outer ring: frame time, draw calls and pictures from fixed spots, so two versions
## can be compared. Not a headless test: it needs a real Forward+ window. Run from the project folder:
##   godot --path . --position 1940,40 --script res://tests/perf/town_probe.gd -- shots=<absolute folder> mood=<0-3> only=<view,view>
## (add `fast` to take the pictures and skip the measuring)
## On an NVIDIA card each line ends with the clock and heat it was timed at: a laptop slows down by a third or more when hot, so
## compare only lines with about the same clock. Every argument is optional. Without `shots` it only measures. The spots are wedge (E or W), u, eye height, r, bearing.

const LEVEL: String = "res://scenes/levels/city_common/CityCommon.tscn"
const VIEWS: Dictionary[String, Array] = {
	"gate": ["E", 10.0, 2.2, 153.0, 345.0], "ring": ["E", 20.0, 2.2, 121.0, 258.0],
	"shrine": ["E", -9.5, 2.2, 105.0, 256.0], "rows": ["E", -14.0, 2.2, 148.0, 350.0],
	"bridge": ["W", -7.0, 2.2, 120.0, 105.0], "crossings": ["W", 8.0, 4.3, 95.5, 232.0],
	"river": ["W", 0.0, -0.6, 140.0, 15.0], "yard": ["W", 3.0, 2.2, 100.0, 108.0],
	"lane": ["E", -22.0, 2.2, 141.0, 80.0], "west": ["W", -20.0, 2.2, 145.0, 200.0], "roofs": ["E", -14.0, 8.5, 158.0, 350.0], "bundles": ["W", 14.0, 1.9, 135.0, 20.0],
	"vine": ["W", -6.5, 4.4, 94.0, 104.0], "willow": ["W", 0.5, -1.0, 131.0, 18.0], "homes": ["W", 7.5, 2.2, 136.5, 300.0], "boat": ["W", 9.5, 2.2, 134.0, 210.0],
	"ridge": ["E", 0.0, 7.0, 123.0, 252.0], "mouth": ["E", 10.6, 2.3, 158.6, 341.0], "passage": ["E", 9.8, 1.7, 142.6, 271.0], "mouth_back": ["E", 10.0, 1.7, 137.2, 163.0],
	"smith": ["E", 22.3, 2.0, 159.2, 300.0], "stable": ["W", 22.0, 2.2, 118.0, 150.0], "butcher": ["E", 9.6, 2.2, 153.5, 300.0], "weavers": ["W", -4.0, 2.2, 104.0, 285.0],
	"well_market": ["E", 9.0, 2.2, 117.5, 350.0], "well_shrine": ["E", -11.0, 2.2, 106.0, 320.0],
	"well_rows": ["E", -13.0, 2.2, 149.5, 325.0], "well_river": ["W", 6.0, 2.2, 135.0, 170.0],
	"well_west": ["W", -13.0, 2.2, 121.5, 285.0], "well_yard": ["W", 18.5, 2.2, 100.0, 80.0],
}
const OUTER_LEVEL: String = "res://scenes/levels/city_outer/CityOuter.tscn"
const OUTER_WEDGES: Dictionary[String, float] = {"BE": 45.0, "BW": 15.0, "KE": -15.0, "KW": -45.0}
const OUTER_VIEWS: Dictionary[String, Array] = {
	"arrival": ["BE", 53.0, 0.2, 213.0, 265.0], "gap": ["BE", -4.0, 0.2, 212.0, 155.0], "gap_back": ["BE", 3.0, 0.2, 236.0, 325.0], "lane_east": ["BE", 20.0, 0.2, 183.0, 300.0],
	"street": ["BE", -6.0, 0.2, 173.0, 300.0], "street_west": ["BW", -8.0, 0.2, 173.5, 300.0], "forecourt": ["BW", 12.0, 0.2, 182.0, 335.0], "camp": ["BW", -14.0, 0.2, 196.0, 60.0],
	"over": ["BW", 5.0, 9.0, 224.0, 340.0], "over_gap": ["BE", -20.0, 10.0, 200.0, 125.0], "yard": ["KE", 12.0, 0.2, 180.0, 60.0], "pens": ["KE", -30.0, 0.2, 196.0, 110.0],
	"homes": ["KW", 20.0, 0.2, 210.0, 300.0], "slag": ["KW", -8.0, 0.2, 185.0, 330.0],
}
const SAMPLE_FRAMES: int = 40

var _args: Dictionary[String, String] = {}


func _initialize() -> void:
	for arg: String in OS.get_cmdline_user_args():
		_args[arg.get_slice("=", 0)] = arg.get_slice("=", 1)
	_run.call_deferred()


func _run() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var outer: bool = _args.has("outer")
	var views: Dictionary[String, Array] = OUTER_VIEWS if outer else VIEWS
	root.size = Vector2i(960, 540)
	var level: Node = (load(OUTER_LEVEL if outer else LEVEL) as PackedScene).instantiate()
	root.add_child(level)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	var light: Node = level.get_node("TEMP_PlaceholderLighting")
	if _args.has("mood") and light.has_method("show_mood"):
		light.call("show_mood", _args["mood"].to_int())
	var she: Node3D = level.find_child("Heroine", true, false) as Node3D
	she.hide()
	for body: Node in level.find_children("*", "CharacterBody3D", true, false):
		body.process_mode = Node.PROCESS_MODE_DISABLED
	for layer: Node in level.find_children("*", "CanvasLayer", true, false):
		(layer as CanvasLayer).hide()
	for volume: Node in level.find_children("DebugVolume", "VisualInstance3D", true, false):
		(volume as VisualInstance3D).hide()
	var cam := Camera3D.new()
	cam.fov = 70.0
	cam.far = 4000.0
	cam.compositor = (she.find_children("*", "Camera3D", true, false)[0] as Camera3D).compositor
	root.add_child(cam)
	cam.make_current()
	var vp: RID = root.get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	var clock: Dictionary = OS.execute_with_pipe("nvidia-smi", ["--query-gpu=clocks.gr,temperature.gpu", "--format=csv,noheader", "-lms", "150"], false)
	var at: String = ""
	print("TOWN PROBE on %s, window at %s" % [RenderingServer.get_video_adapter_name(), DisplayServer.window_get_position()])
	for i: int in 40:
		await process_frame
	var worst: Array[float] = [0.0, 0.0]
	for view: String in views:
		if _args.has("only") and not view in _args["only"].split(","):
			continue
		if _args.has("mood") and light.has_method("show_mood"):
			light.call("show_mood", _args["mood"].to_int()) # every view starts at the same point of the shower
		var v: Array = views[view]
		var eye: Vector3 = Vector3(v[1], v[2], v[3]).rotated(Vector3.UP, deg_to_rad(OUTER_WEDGES[v[0]] if outer else 15.0 if v[0] == "E" else -15.0))
		var bearing: float = deg_to_rad(v[4] as float) - (deg_to_rad(OUTER_WEDGES[v[0]]) if outer else 0.0) # outer: 0 = towards the city's middle
		cam.look_at_from_position(eye, eye + Vector3(sin(bearing), 0.02, -cos(bearing)))
		if _args.has("shots"):
			root.scaling_3d_scale = 1.0
			for i: int in 6:
				await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png("%s/%s.png" % [_args["shots"], view])
			if _args.has("fast"):
				continue
		root.scaling_3d_scale = 2.0 # draws at 1920 x 1080 on any screen
		for i: int in 10:
			await process_frame
		var times: Array[float] = []
		for i: int in SAMPLE_FRAMES:
			await process_frame
			times.append(RenderingServer.viewport_get_measured_render_time_gpu(vp))
		times.sort()
		while not clock.is_empty():
			var line: String = (clock["stdio"] as FileAccess).get_line()
			if line.is_empty():
				break
			at = line.strip_edges()
		var calls: int = RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
		var tris: int = RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)
		worst = [maxf(worst[0], times[SAMPLE_FRAMES / 2]), maxf(worst[1], calls)]
		print("  %-12s %5.2f ms  %4d draw calls  %5dk triangles  %s C" % [view, times[SAMPLE_FRAMES / 2], calls, tris / 1000, at if at else "?"])
	print("  worst        %5.2f ms  %4d draw calls (1080p)" % worst)
	if not clock.is_empty():
		OS.kill(clock["pid"] as int)
	quit()
