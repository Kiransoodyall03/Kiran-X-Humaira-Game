# Builds the retarget test fixtures for tests/smoke/animation_smoke_test.gd:
#   SK_fixture.glb     - a 1.70 m humanoid stand-in (rig + rigid box mesh), no animations
#   A_fixture_set.glb  - the same armature with two clips:
#       A_heroine_idle-loop          right arm swings 60 deg back and returns (level), root bone still
#       A_heroine_greatsword_light_1 right arm swings forward, then back, root bone moves 0.6 m forward (root motion)
# Bone names are Mixamo-style on purpose (not the humanoid profile names) and the bones keep
# Blender's own axes, so the fixture only plays through the SkeletonProfileHumanoid retarget,
# like Humaira's rig and any Mixamo/Quaternius placeholder clips (ART_SPEC.md "Rigs").
#
# Regenerate (Blender 5.2), then run `godot --headless --path . --import`. The glbs are LFS
# lockable (read-only until locked), so lock them first and unlock after pushing:
#   git lfs lock tests/fixtures/rig/SK_fixture.glb tests/fixtures/rig/A_fixture_set.glb
#   blender --background --factory-startup --python tests/fixtures/rig/make_fixture_rig.py
import os
import bmesh
import bpy
from mathutils import Euler, Vector

OUT = os.path.dirname(os.path.abspath(__file__))

FPS = 60
SCENE = "fixture_rig"

# name: (head, tail, parent), metres; the character faces -Y in Blender (+Z in Godot).
BONES = {
    "Hips": ((0, 0, 0.95), (0, 0, 1.05), "Root"),
    "Spine": ((0, 0, 1.05), (0, 0, 1.17), "Hips"),
    "Spine1": ((0, 0, 1.17), (0, 0, 1.29), "Spine"),
    "Spine2": ((0, 0, 1.29), (0, 0, 1.42), "Spine1"),
    "Neck": ((0, 0, 1.42), (0, 0, 1.52), "Spine2"),
    "Head": ((0, 0, 1.52), (0, 0, 1.70), "Neck"),
}
for side, sign in (("Left", 1), ("Right", -1)):
    BONES.update({
        side + "Shoulder": ((0.03 * sign, 0, 1.38), (0.16 * sign, 0, 1.39), "Spine2"),
        side + "Arm": ((0.16 * sign, 0, 1.39), (0.43 * sign, 0, 1.39), side + "Shoulder"),
        side + "ForeArm": ((0.43 * sign, 0, 1.39), (0.67 * sign, 0, 1.39), side + "Arm"),
        side + "Hand": ((0.67 * sign, 0, 1.39), (0.76 * sign, 0, 1.39), side + "ForeArm"),
        side + "UpLeg": ((0.09 * sign, 0, 0.95), (0.09 * sign, 0, 0.52), "Hips"),
        side + "Leg": ((0.09 * sign, 0, 0.52), (0.09 * sign, 0, 0.08), side + "UpLeg"),
        side + "Foot": ((0.09 * sign, 0, 0.08), (0.09 * sign, -0.12, 0.02), side + "Leg"),
        side + "ToeBase": ((0.09 * sign, -0.12, 0.02), (0.09 * sign, -0.20, 0.02), side + "Foot"),
    })


def build_rig(scene):
    arm = bpy.data.armatures.new("FixtureRig")
    rig = bpy.data.objects.new("FixtureRig", arm)
    scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    root = arm.edit_bones.new("Root")  # root-motion bone at the feet (ART_SPEC.md)
    root.head, root.tail = (0, 0, 0), (0, 0.2, 0)
    for name, (head, tail, _parent) in BONES.items():
        bone = arm.edit_bones.new(name)
        bone.head, bone.tail = head, tail
    for name, (_head, _tail, parent) in BONES.items():
        arm.edit_bones[name].parent = arm.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    return rig


def build_body(scene, rig):
    bm = bmesh.new()
    groups = {}
    for name, (head, tail, _parent) in BONES.items():
        h, t = Vector(head), Vector(tail)
        thick = 0.10 if name == "Head" else 0.15 if name.startswith(("Hips", "Spine")) else 0.05
        verts = bmesh.ops.create_cube(bm, size=1.0)["verts"]
        turn = Vector((0, 0, 1)).rotation_difference((t - h).normalized())
        for v in verts:
            v.co = turn @ Vector((v.co.x * thick * 2, v.co.y * thick * 2, (v.co.z + 0.5) * (t - h).length)) + h
        groups[name] = verts
    bm.verts.index_update()
    ids = {name: [v.index for v in verts] for name, verts in groups.items()}
    mesh = bpy.data.meshes.new("SK_fixture")
    bm.to_mesh(mesh)
    bm.free()
    body = bpy.data.objects.new("SK_fixture", mesh)
    scene.collection.objects.link(body)
    for name, vids in ids.items():
        body.vertex_groups.new(name=name).add(vids, 1.0, "REPLACE")
    body.parent = rig
    body.modifiers.new("Armature", "ARMATURE").object = rig
    return body


def key_clip(rig, name, frames, arm_angles, root_forward):
    """Keys RightArm's rotation (degrees about the bone's local Z) and Root's forward position."""
    action = bpy.data.actions.new(name)
    action.use_fake_user = True
    rig.animation_data_create().action = action
    arm_bone = rig.pose.bones["RightArm"]
    root_bone = rig.pose.bones["Root"]
    arm_bone.rotation_mode = "QUATERNION"
    last = len(arm_angles) - 1
    for i, angle in enumerate(arm_angles):
        frame = 1 + round(i * (frames - 1) / last)
        arm_bone.rotation_quaternion = Euler((0.0, 0.0, -angle * 3.14159265 / 180.0)).to_quaternion()
        arm_bone.keyframe_insert("rotation_quaternion", frame=frame)
        # Root moves along the character's forward (-Y in Blender); its bone axis Y points +Y.
        root_bone.location = (0.0, -root_forward * i / last, 0.0)
        root_bone.keyframe_insert("location", frame=frame)
    action.frame_range = (1, frames)
    return action


def export(path, objects, animations):
    for o in bpy.context.scene.objects:
        o.select_set(o in objects)
    bpy.ops.export_scene.gltf(
        filepath=path, export_format="GLB", use_selection=True, use_active_scene=True,
        export_yup=True, export_skins=True, export_animations=animations,
        export_animation_mode="ACTIONS", export_apply=True)


def main():
    # Glb export with ACTIONS mode takes every clip in the file, so never run inside an open .blend.
    assert bpy.app.background and not bpy.data.filepath, "run only with the blender --background command above"
    scene = bpy.data.scenes.new(SCENE)
    if bpy.context.window:
        bpy.context.window.scene = scene
    scene.render.fps = FPS
    rig = build_rig(scene)
    body = build_body(scene, rig)
    export(os.path.join(OUT, "SK_fixture.glb"), [rig, body], False)
    key_clip(rig, "A_heroine_idle-loop", 60, [0, 60, 0], 0.0)
    key_clip(rig, "A_heroine_greatsword_light_1", 49, [0, -40, 70, 0], 0.6)
    rig.animation_data.action = None
    export(os.path.join(OUT, "A_fixture_set.glb"), [rig], True)
    print("fixtures written to", OUT)


main()
