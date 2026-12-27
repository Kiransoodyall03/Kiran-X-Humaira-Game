@tool
extends EditorScenePostImport
## Finishes a scenery model as Godot imports it: shared materials by name, and the light "_far" mesh takes over from
## the detailed one past FAR_SWITCH. See docs/design/scenery/SCENERY_PLAN.md.

const FAR_SWITCH := {"tree": 34.0, "plant": 20.0}
const LOW := 1.2 ## Pieces this short (metres) with no far mesh are not drawn beyond LOW_GONE.
const LOW_GONE := 45.0
const TINY := 0.45 ## Grass and litter below this cast no shadow: over a thousand of them stand in one district.


func _post_import(scene: Node) -> Object:
	var meshes: Array[Node] = scene.find_children("*", "MeshInstance3D", true, false)
	var folder: String = get_source_file().get_base_dir().get_base_dir() # models/ lies next to its materials
	var in_town: bool = folder.ends_with("/city")
	var has_far: bool = meshes.any(func(m: Node) -> bool: return String(m.name).ends_with("_far"))
	var tall := 0.0 # of the detailed mesh: both must change over at the same distance
	for node: Node in meshes:
		if not String(node.name).ends_with("_far"):
			tall = maxf(tall, (node as MeshInstance3D).mesh.get_aabb().size.y)
	for node: Node in meshes:
		var part := node as MeshInstance3D
		for i: int in part.mesh.get_surface_count():
			var path: String = "%s/MAT_%s.tres" % [folder, part.mesh.surface_get_material(i).resource_name]
			if not ResourceLoader.exists(path):
				push_error("Scenery: no material %s for %s" % [path, get_source_file()])
				continue
			part.mesh.surface_set_material(i, load(path) as Material)
		if String(part.name) == "SM_hearth_smoke":
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			part.extra_cull_margin = 15.0 # the shader moves it far outside its own box
		elif String(part.name).begins_with("SM_land"):
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		elif has_far:
			var switch: float = FAR_SWITCH["tree" if tall > 3.5 else "plant"]
			if String(part.name).ends_with("_far"):
				part.visibility_range_begin = switch
				if switch == FAR_SWITCH["plant"]: # nobody sees a weed's shadow that far off, and there are hundreds
					part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			else:
				part.visibility_range_end = switch
		elif in_town and String(part.name).ends_with("_goods"): # small wares: too small to miss far off or in the shadows
			part.visibility_range_end = 40.0
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		elif part.mesh.get_aabb().size.y < LOW and not in_town: # planks and firewood stay
			part.visibility_range_end = LOW_GONE
			if part.mesh.get_aabb().size.y < TINY:
				part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return scene
