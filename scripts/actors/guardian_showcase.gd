class_name GuardianShowcase
extends Node3D
## Shows the guardian model with no AI yet: picks the face variant, holds the carry pose exported from Blender
## (assemble.py CARRY) and puts the shield in the left hand, the staff in the right and the mirror on the cuirass,
## placed the way assemble.py places them, so the fit it checks (shield clear of the skirt) holds in game.
## shortcut: a static stand-in until the guardian has clips, socket bones and an EnemyBody; delete it then.

## The one-frame carry pose in the model's glb (assemble.make_actions, exported by export_wip.py).
const CARRY_POSE := &"guardian_carry_pose"
## Where the mirror sits on the cuirass and which way it faces, in the model's space (metres, +Y up, +Z forward).
## shortcut: copied from cuirass_shell_low's mirror_point / mirror_normal; the mirror_chest socket bone replaces it.
const MIRROR_POINT := Vector3(0.0, 1.2903, 0.1875)
const MIRROR_NORMAL := Vector3(0.0, 0.0687, 0.9976)
## The fist's centre from middle_01's root, in the hand's rest frame (assemble.py GRIP_OFF, model axes; x mirrored
## on the right).
const GRIP_OFF := Vector3(0.010, -0.024, 0.0)
## Height of the staff's origin (its rope grip): its foot then stands on the ground (assemble.py STAFF_GRIP_Z).
const STAFF_GRIP_Y := 0.80
## Skin tone per variant, multiplied over the skin texture (spec "Variants": three skin tones as material tints).
const SKIN_TONES := {"A": Color(1.0, 1.0, 1.0), "B": Color(0.86, 0.76, 0.66), "C": Color(1.0, 0.93, 0.84)}
## Material name export_wip.py gives the textured body.
const SKIN_MATERIAL := "guardian_skin"

@export_enum("A", "B", "C") var variant: String = "A"

@onready var _shield: Node3D = $Shield
@onready var _staff: Node3D = $Staff
@onready var _mirror: Node3D = $Mirror


func _ready() -> void:
	for node: Node in find_children("*", "MeshInstance3D", true, false):
		var mesh: MeshInstance3D = node as MeshInstance3D
		for v: String in ["B", "C"]:
			var index: int = mesh.find_blend_shape_by_name("variant_" + v)
			if index >= 0:
				mesh.set_blend_shape_value(index, 1.0 if v == variant else 0.0)
		_tone_skin(mesh)
	var skeletons: Array[Node] = find_children("*", "Skeleton3D", true, false)
	if skeletons.is_empty():
		push_warning("guardian model has no Skeleton3D")
		return
	var skeleton: Skeleton3D = skeletons[0] as Skeleton3D
	if not _hold_carry_pose():
		return
	# The model's upright, facing-forward frame, in skeleton space.
	var upright: Basis = (skeleton.global_basis.inverse() * global_basis).orthonormalized()
	var grip_l: Vector3 = _grip(skeleton, "l", upright)
	var grip_r: Vector3 = _grip(skeleton, "r", upright)
	var shield_turn: Basis = Basis(upright * Vector3.UP, _shield_yaw(skeleton, upright))
	_attach(skeleton, _shield, "hand_l", Transform3D(shield_turn * upright, grip_l))
	var staff_at: Vector3 = upright.inverse() * grip_r
	staff_at.y = STAFF_GRIP_Y
	_attach(skeleton, _staff, "hand_r", Transform3D(upright, upright * staff_at))
	var facing: Basis = Basis.looking_at(-MIRROR_NORMAL, Vector3.UP)
	_attach(skeleton, _mirror, "spine_03", Transform3D(upright * facing, upright * MIRROR_POINT))


## Gives the skin surfaces of `mesh` their own copy of the skin material: subsurface scattering and the variant's tone.
func _tone_skin(mesh: MeshInstance3D) -> void:
	if mesh.mesh == null:
		return
	for surface: int in mesh.mesh.get_surface_count():
		var skin: BaseMaterial3D = mesh.mesh.surface_get_material(surface) as BaseMaterial3D
		if skin == null or skin.resource_name != SKIN_MATERIAL:
			continue
		skin = skin.duplicate() as BaseMaterial3D
		skin.albedo_color = SKIN_TONES[variant]
		skin.subsurf_scatter_enabled = true
		skin.subsurf_scatter_skin_mode = true
		skin.subsurf_scatter_strength = 0.3
		mesh.set_surface_override_material(surface, skin)


## Plays the carry pose and applies it now, so the props can be placed on the posed hands.
func _hold_carry_pose() -> bool:
	var players: Array[Node] = find_children("*", "AnimationPlayer", true, false)
	var player: AnimationPlayer = null if players.is_empty() else players[0] as AnimationPlayer
	if player == null or not player.has_animation(CARRY_POSE):
		push_warning("guardian model lacks the animation %s; re-run export_wip.py" % CARRY_POSE)
		return false
	player.play(CARRY_POSE)
	player.seek(0.0, true)
	return true


## The centre of the closed fist, in skeleton space: GRIP_OFF from middle_01's root, carried by the hand bone.
func _grip(skeleton: Skeleton3D, side: String, upright: Basis) -> Vector3:
	var hand: int = skeleton.find_bone("hand_" + side)
	var off: Vector3 = GRIP_OFF * Vector3(1.0 if side == "l" else -1.0, 1.0, 1.0)
	var knuckle_rest: Vector3 = skeleton.get_bone_global_rest(skeleton.find_bone("middle_01_" + side)).origin
	var hand_motion: Transform3D = skeleton.get_bone_global_pose(hand) * skeleton.get_bone_global_rest(hand).affine_inverse()
	return hand_motion * (knuckle_rest + upright * off)


## Yaw (radians, about the model's up) that lines the shield's grip bar up with the left fist's knuckle line.
func _shield_yaw(skeleton: Skeleton3D, upright: Basis) -> float:
	var index_root: Vector3 = skeleton.get_bone_global_pose(skeleton.find_bone("index_01_l")).origin
	var pinky_root: Vector3 = skeleton.get_bone_global_pose(skeleton.find_bone("pinky_01_l")).origin
	var k: Vector3 = upright.inverse() * (pinky_root - index_root)
	if k.x < 0.0:
		k = -k
	return atan2(-k.z, k.x)


## Rides `prop` on `bone` so it follows the pose, placed at `at` (skeleton space) in the current pose.
func _attach(skeleton: Skeleton3D, prop: Node3D, bone: String, at: Transform3D) -> void:
	var index: int = skeleton.find_bone(bone)
	if index < 0:
		push_warning("guardian rig lacks bone %s" % bone)
		return
	var attachment := BoneAttachment3D.new()
	attachment.bone_name = bone
	skeleton.add_child(attachment)
	prop.reparent(attachment, false)
	prop.transform = skeleton.get_bone_global_pose(index).affine_inverse() * at
