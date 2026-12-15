"""Exports the current guardian (work in progress: no chain bones yet) to Godot.

    python -I source_art/characters/guardian/scripts/blender_run.py source_art/characters/guardian/scripts/export_wip.py

    python -I .../blender_run.py .../export_wip.py clay    (no textures: the clay files, on purpose)

Reads _cache/work/assembly_baked.blend, the textured kit bake.py makes. Refused, before anything is written: a missing
bake (unless "clay"), a "fast" bake, a bake that left a set out, or one made from an older assembly.blend (re-run
bake.py). Reads it as a copy, so a build writing it at the same time can't be caught half-way) and writes
assets/characters/guardian/SK_guardian_shieldbearer.glb: the culled body, eyes, brows, lashes, teeth, guardian_rig and every
low kit piece (helmet, cuirass, guards, skirt, garments) in the T-pose, with the variant_B / variant_C shape keys as morph
targets, and the one-frame poses guardian_t_pose and guardian_carry_pose (assemble.make_actions) as animations. Rigid pieces ride their parent bone (Godot makes BoneAttachment3Ds); garments are skinned. Also writes the low shield, staff and
mirror from _cache/work/pieces/props_baked.blend (same rules against props.blend) as SM_guardian_shield / _staff / _mirror.glb.
Textures go inside the glbs (Godot extracts them next to each glb on import); tangents are exported so the baked
normal maps get the same tangent space the bake used.
shortcut: stands in for the real export.py (validate_asset, props, LOD names); replace it when the kit is built.
"""
import json
import os
import shutil
import sys
import tempfile

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gkit import geo  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.dirname(geo.GUARDIAN)))
OUT = os.path.join(REPO, "assets", "characters", "guardian", "SK_guardian_shieldbearer.glb")
NAMES = ["guardian_body_culled", "guardian_eyes", "guardian_eyebrows", "guardian_eyelashes", "guardian_teeth", "guardian_rig"]

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SKIN = os.path.join(geo.GUARDIAN, "_cache", "packs", "makehuman_system_assets", "skins", "young_asian_male",
                    "young_lightskinned_male_diffuse3.png")


def source(clay, baked, sets):
    """The baked file, or the clay one when "clay" was asked for. Exits (nothing written yet) on a bad bake."""
    if "clay" in ARGS:
        return clay
    if not os.path.exists(baked):
        sys.exit(f"no {os.path.basename(baked)}: run bake.py (or pass clay to export without textures)")
    bpy.ops.wm.open_mainfile(filepath=baked)
    state = json.loads(bpy.context.scene.get("guardian_bake", "{}"))
    problem = ("it is a fast bake" if state.get("fast", True) else
               f"it lacks the sets {sorted(set(sets) - set(state.get('sets', [])))}" if not set(sets) <= set(state.get("sets", [])) else
               f"{os.path.basename(clay)} changed since it was baked" if state.get("src_mtime") != os.path.getmtime(clay) else None)
    if problem:
        sys.exit(f"{os.path.basename(baked)} can't be exported: {problem}. Re-run bake.py (all sets, not fast).")
    return baked


ASSEMBLY_SRC = source(os.path.join(geo.WORK, "assembly.blend"), os.path.join(geo.WORK, "assembly_baked.blend"),
                      ("armour", "cloth"))
PROPS_SRC = source(os.path.join(geo.PIECES, "props.blend"), os.path.join(geo.PIECES, "props_baked.blend"),
                   ("shield", "staff", "mirror"))
tmp = os.path.join(tempfile.mkdtemp(), "assembly.blend")
shutil.copyfile(ASSEMBLY_SRC, tmp)
bpy.ops.wm.open_mainfile(filepath=tmp)
for img in bpy.data.images:  # "//" paths are relative to the original, not the copy
    if img.source == "FILE" and img.filepath.startswith("//"):
        img.filepath = bpy.path.abspath(img.filepath, start=geo.WORK)
        img.reload()

missing = [n for n in NAMES if n not in bpy.data.objects]
assert not missing, f"assembly.blend lacks {missing}"
if "clay" not in ARGS:
    # Skin: MakeHuman's CC0 young East Asian male diffuse (it fits the body's MakeHuman UVs). Godot adds SSS and the
    # A/B/C tone tints (guardian_showcase.gd). shortcut: no skin normal or roughness map; the detail-map pass adds them.
    assert os.path.exists(SKIN), f"no {SKIN}: unpack makehuman_system_assets_cc0.zip into _cache/packs"
    named = os.path.join(geo.WORK, "textures", "T_guardian_skin_albedo.png")  # the glb names the texture by file
    os.makedirs(os.path.dirname(named), exist_ok=True)
    shutil.copyfile(SKIN, named)
    img = bpy.data.images.load(named)
    mat = bpy.data.materials.new("guardian_skin")
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = img
    mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.55
    bpy.data.objects["guardian_body_culled"].data.materials[0] = mat
KIT = sorted(o.name for o in bpy.data.objects if o.type == "MESH" and o.get("level") == "low" and o.get("piece") != "props")
assert len(KIT) >= 20, f"assembly.blend has too few low kit pieces: {KIT}"
NAMES += KIT
for obj in bpy.context.view_layer.objects:
    obj.select_set(obj.name in NAMES)
    if obj.type == "MESH" and obj.data.shape_keys:
        for kb in obj.data.shape_keys.key_blocks[1:]:
            kb.value = 0.0  # export the basis (variant A); Godot picks the face by blend shape
bpy.context.view_layer.objects.active = bpy.data.objects["guardian_rig"]
# POSE, not REST: the exporter samples the pose actions from the evaluated pose (REST made both come out as the
# T-pose). The T-pose action (every bone at rest) keeps the exported scene itself in the T-pose.
rig_obj = bpy.data.objects["guardian_rig"]
rig_obj.data.pose_position = "POSE"
rig_obj.animation_data.action = bpy.data.actions["guardian_t_pose"]
bpy.context.view_layer.update()

os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.export_scene.gltf(
    filepath=OUT, export_format="GLB", use_selection=True, export_apply=False,
    export_skins=True, export_morph=True, export_morph_normal=True, export_animations=True,
    export_animation_mode="ACTIONS", export_yup=True, export_image_format="AUTO", export_tangents=True,
)
assert os.path.getsize(OUT) > 0
print("EXPORTED", OUT, os.path.getsize(OUT), "bytes")
for n in NAMES:
    obj = bpy.data.objects[n]
    keys = [kb.name for kb in obj.data.shape_keys.key_blocks] if obj.type == "MESH" and obj.data.shape_keys else []
    mats = [m.name for m in obj.data.materials if m] if obj.type == "MESH" else []
    print("  ", n, obj.type, keys, mats)

# Props: the low (game) mesh of each, one glb apiece, origin at its grip / knob as build_props.py made it.
bpy.ops.wm.open_mainfile(filepath=PROPS_SRC)
props = [o for o in bpy.data.objects if o.type == "MESH" and o.get("level") == "low" and o.get("export")]
assert len(props) == 3, f"expected 3 low props in props.blend, found {[o.name for o in props]}"
for obj in props:
    out = os.path.join(os.path.dirname(OUT), obj["export"] + ".glb")
    for other in bpy.context.view_layer.objects:
        other.select_set(other is obj)
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_apply=True,
                              export_animations=False, export_yup=True, export_tangents=True)
    print("EXPORTED", out, os.path.getsize(out), "bytes", len(obj.data.polygons), "faces")
