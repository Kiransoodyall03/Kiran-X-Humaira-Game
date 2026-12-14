"""Conventions shared by the guardian kit scripts: paths, palette tags, high/low collections, metadata.

Blender units are metres, Z is up, the character faces -Y, origin at the feet. Every kit object
carries custom properties: "tag" (palette/material), "piece" (which build script made it) and
"bone" (the semantic bone it rides on: head, neck, chest, spine, hips, upperarm_L/R, forearm_L/R,
hand_L/R, thigh_L/R, shin_L/R, foot_L/R, skirt_plate_F/B/L/R/FL/FR, or "skin" for cloth that gets
weights). Each piece is built twice: a "high" collection (bevels, rivets, folds; the bake source
and the clay-review render) and a "low" collection (the game mesh, counted against the budget).
"""
import json
import os

import bpy

SCRIPTS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUARDIAN = os.path.dirname(SCRIPTS)
WORK = os.path.join(GUARDIAN, "_cache", "work")
PIECES = os.path.join(WORK, "pieces")

# Blockout values from GUARDIAN_MODEL_SPEC.md (linear RGB); final albedo comes at texturing.
PALETTE = {
    "cloth": (0.22, 0.27, 0.33),
    "cloth2": (0.30, 0.32, 0.35),
    "iron": (0.30, 0.30, 0.32),
    "bronze": (0.55, 0.40, 0.20),
    "rope": (0.80, 0.74, 0.58),
    "wood": (0.40, 0.30, 0.20),
    "leather": (0.30, 0.22, 0.15),
    "skin": (0.62, 0.47, 0.38),
    "soot": (0.08, 0.07, 0.06),  # soot-darkened carving on the shield's triangle bands
}
METAL = {"iron", "bronze"}


def landmarks():
    """The body's T-pose landmarks written by build_body.py."""
    with open(os.path.join(WORK, "body_landmarks.json"), encoding="utf-8") as f:
        return json.load(f)


def reset_scene():
    """Empties the factory scene of a background Blender run."""
    scene = bpy.context.scene
    for obj in list(scene.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for block in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
        for item in list(block):
            if item.users == 0:
                block.remove(item)
    return scene


def collection(name):
    """A child collection of the scene ("high" or "low"), made on first use."""
    coll = bpy.data.collections.get(name)
    if coll is None:
        coll = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(coll)
    return coll


def material(tag):
    """One plain material per palette tag, named clay_<tag>."""
    assert tag in PALETTE, f"unknown tag {tag!r}; add it to PALETTE in gkit/geo.py"
    mat = bpy.data.materials.get("clay_" + tag)
    if mat is None:
        mat = bpy.data.materials.new("clay_" + tag)
        mat.diffuse_color = (*PALETTE[tag], 1.0)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (*PALETTE[tag], 1.0)
        bsdf.inputs["Metallic"].default_value = 1.0 if tag in METAL else 0.0
        bsdf.inputs["Roughness"].default_value = 0.4 if tag in METAL else 0.8
    return mat


def finish(obj, tag, piece, bone, level):
    """Files a built object under its collection with its material and metadata, and returns it."""
    assert level in ("high", "low")
    for coll in list(obj.users_collection):
        coll.objects.unlink(obj)
    collection(level).objects.link(obj)
    obj.data.materials.clear()
    obj.data.materials.append(material(tag))
    obj["tag"], obj["piece"], obj["bone"], obj["level"] = tag, piece, bone, level
    return obj


def triangles(obj):
    """Triangle count of the object as evaluated (modifiers included)."""
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = evaluated.to_mesh()
    count = sum(len(p.vertices) - 2 for p in mesh.polygons)
    evaluated.to_mesh_clear()
    return count


def save_piece(name):
    """Saves the current file as _cache/work/pieces/<name>.blend and returns the path."""
    os.makedirs(PIECES, exist_ok=True)
    path = os.path.join(PIECES, name + ".blend")
    bpy.ops.wm.save_as_mainfile(filepath=path, check_existing=False)
    return path
