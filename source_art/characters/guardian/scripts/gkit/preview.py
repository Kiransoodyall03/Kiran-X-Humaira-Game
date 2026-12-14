"""Clay previews for the guardian build scripts: ortho turnaround views on a height line, and perspective close-ups.
Workbench by default: objects are coloured with their object colour (obj.color). With cycles=True they render in
Cycles with their own materials under a three-light look-dev rig (the GPU when Cycles finds one). Hide what you don't
want with hide_render. Blender units are metres, the character faces -Y, origin at the feet.

Contact-sheet helpers (moved out of build_props.py), writing to PREVIEWS (_cache/work/previews):
    COLOR_TYPE               Workbench colour source, "OBJECT" (obj.color); set "MATERIAL" for objects with several
                             palette tags (one material slot per tag).
    show(objs)               Renders only these mesh objects (hide_render on every other mesh).
    png(path)                Loads a PNG as an (h, w, 4) float array (bottom row first) and deletes the file.
    save_png(path, px)       Writes such an array to path as PNG.
    sheet(name, rows)        Stitches rows of tiles (top row first) into PREVIEWS/<name>.png.
    turn_tiles(objs, lift, yaws, span, centre_z, line_z, size)  turnaround() tiles of objs lifted by lift, per yaw.
    close_tiles(objs, target, yaws, dist, lens, size, cycles)  One closeup() strip of objs as a tile.
    fog_read(obj, height, name)  Round-1 30 m fog test of obj's front (height metres tall): PREVIEWS/<name>.png and
                             a 6x copy <name>_x6.png.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Vector

from . import geo

PREVIEWS = os.path.join(geo.WORK, "previews")
COLOR_TYPE = "OBJECT"
LINE = (0.15, 0.35, 0.85)
# Look-dev lights for Cycles (direction from the subject, watts at 2.1 m, size at 2.1 m): key high front-left, a
# weak fill front-right, a rim from behind.
LIGHTS = (("key", (-1.7, -1.05, 0.75), 75.0, 0.8), ("fill", (1.6, -1.35, -0.05), 8.0, 1.5),
          ("rim", (0.9, 1.75, 0.55), 45.0, 0.8))


def _cycles(sc, samples):
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.seed = samples, True, 0
    sc.cycles.max_bounces, sc.cycles.transparent_max_bounces = 8, 16  # brow and lash cards stack their alpha
    sc.cycles.device = "CPU"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue
        prefs.get_devices()
        if any(d.type == kind for d in prefs.devices):
            for d in prefs.devices:
                d.use = d.type == kind
            sc.cycles.device = "GPU"
            break
    sc.view_settings.view_transform = "AgX"
    sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value, bg.inputs["Strength"].default_value = (0.18, 0.18, 0.19, 1), 0.08


def _lights(target, dist):
    """Places the look-dev lights around target at dist metres, keeping their light on it the same as at 2.1 m."""
    k = dist / 2.1
    for name, offset, watts, size in LIGHTS:
        obj = bpy.data.objects.get("preview_" + name)
        if obj is None:
            obj = bpy.data.objects.new("preview_" + name, bpy.data.lights.new("preview_" + name, "AREA"))
            bpy.context.scene.collection.objects.link(obj)
        obj.data.energy, obj.data.size = watts * k * k, size * k
        obj.location = target + Vector(offset).normalized() * dist
        obj.rotation_euler = (target - obj.location).to_track_quat("-Z", "Y").to_euler()


def _setup(bg=(1.0, 1.0, 1.0), cycles=False, samples=32):
    sc = bpy.context.scene
    sc.world = sc.world or bpy.data.worlds.new("preview_world")
    if cycles:
        _cycles(sc, samples)
    else:
        sc.render.engine = "BLENDER_WORKBENCH"
        sh = sc.display.shading
        sh.light, sh.color_type = "STUDIO", COLOR_TYPE
        sh.show_cavity, sh.cavity_type = True, "WORLD"
        sh.show_object_outline = False
        sc.view_settings.view_transform = "Standard"
        sc.world.color = bg
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    sc.render.resolution_percentage = 100
    for stamp in ("date", "time", "render_time", "memory", "hostname", "filename"):  # PNG metadata that changes
        setattr(sc.render, f"use_stamp_{stamp}", False)
    cam = bpy.data.objects.get("preview_cam")
    if cam is None:
        cam = bpy.data.objects.new("preview_cam", bpy.data.cameras.new("preview_cam"))
        sc.collection.objects.link(cam)
    sc.camera = cam
    return sc, cam


def _temp(name, data, loc, rot):
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location, obj.rotation_euler, obj.color = loc, rot, (*LINE, 1.0)
    return obj


def _bar(z, yaw, behind, width):
    """A 4 mm bar at height z, square to a camera at this yaw, set behind the subject."""
    sx, sy, sz = width / 2, 0.0005, 0.002
    verts = [(x, y, zz) for x in (-sx, sx) for y in (-sy, sy) for zz in (-sz, sz)]
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    mesh = bpy.data.meshes.new("preview_bar")
    mesh.from_pydata(verts, [], faces)
    return _temp("preview_bar", mesh, behind + Vector((0, 0, z)), (0, 0, yaw))


def _label(text, loc, yaw):
    curve = bpy.data.curves.new("preview_label", "FONT")
    curve.body, curve.size = text, 0.05
    return _temp("preview_label", curve, loc, (math.radians(90), 0, yaw))


def turnaround(path, yaw_deg, line_z=1.70, size=1200, span=2.0, centre_z=0.9, cycles=False):
    """Ortho render of everything visible, seen from yaw_deg (0 front, 90 his left side, 180 back), with a
    reference line at line_z and a ground line. span is the frame height and width in metres."""
    sc, cam = _setup(cycles=cycles)
    r = math.radians(yaw_deg)
    view, right = Vector((-math.sin(r), math.cos(r), 0)), Vector((math.cos(r), math.sin(r), 0))
    cam.data.type, cam.data.ortho_scale = "ORTHO", span
    cam.location, cam.rotation_euler = Vector((0, 0, centre_z)) - view * 6, (math.radians(90), 0, r)
    if cycles:
        _lights(Vector((0, 0, centre_z)), 4.0)
    behind = view * 1.0
    temps = [_bar(line_z, r, behind, span * 1.2), _bar(0.0, r, behind, span * 1.2),
             _label(f"{line_z:.2f} m", behind - right * (span * 0.48) + Vector((0, 0, line_z + 0.012)), r)]
    sc.render.resolution_x = sc.render.resolution_y = size
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    for obj in temps:
        data = obj.data
        bpy.data.objects.remove(obj, do_unlink=True)
        (bpy.data.meshes if isinstance(data, bpy.types.Mesh) else bpy.data.curves).remove(data)
    return path


def closeup(path, target, yaws_deg, dist=1.5, lens=90.0, size=1000, cycles=False):
    """Perspective renders of target from dist metres at each yaw, side by side in one PNG (90 mm on a 24 mm
    sensor frames about 0.4 m at 1.5 m)."""
    sc, cam = _setup(cycles=cycles)
    cam.data.type, cam.data.lens = "PERSP", lens
    cam.data.sensor_fit, cam.data.sensor_height = "VERTICAL", 24.0
    sc.render.resolution_x = sc.render.resolution_y = size
    if cycles:
        _lights(target, 2.1)
    tiles = []
    for i, yaw in enumerate(yaws_deg):
        r = math.radians(yaw)
        cam.location = target + Vector((math.sin(r), -math.cos(r), 0)) * dist
        cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = f"{path}.tile{i}.png"
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(sc.render.filepath)
        px = np.empty(size * size * 4, np.float32)
        img.pixels.foreach_get(px)
        tiles.append(px.reshape(size, size, 4))
        bpy.data.images.remove(img)
        os.remove(sc.render.filepath)
    sheet = np.concatenate(tiles, axis=1)
    out = bpy.data.images.new("preview_sheet", sheet.shape[1], sheet.shape[0])
    out.pixels.foreach_set(sheet.ravel())
    out.filepath_raw, out.file_format = path, "PNG"
    out.save()
    bpy.data.images.remove(out)
    return path


# ---------------------------------------------------------------- contact sheets
def _tmp(kind):
    """A scratch PNG path in PREVIEWS, unique per process (kit pieces build in parallel)."""
    return os.path.join(PREVIEWS, f"_{kind}_{os.getpid()}.png")


def show(objs):
    for o in bpy.context.scene.objects:
        if o.type == "MESH":
            o.hide_render = o not in objs


def png(path):
    img = bpy.data.images.load(path)
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    os.remove(path)
    return px.reshape(h, w, 4)


def save_png(path, px):
    img = bpy.data.images.new("preview_sheet", px.shape[1], px.shape[0])
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw, img.file_format = path, "PNG"
    img.save()
    bpy.data.images.remove(img)
    return path


def sheet(name, rows):
    """Stitches rows of tiles (top row first; Blender pixel rows run bottom-up) into PREVIEWS/<name>.png."""
    w = max(sum(t.shape[1] for t in r) for r in rows)
    lines = [np.concatenate(r + [np.ones((r[0].shape[0], w - sum(t.shape[1] for t in r), 4), np.float32)], axis=1)
             for r in rows]
    return save_png(os.path.join(PREVIEWS, f"{name}.png"), np.concatenate(lines[::-1], axis=0))


def turn_tiles(objs, lift, yaws, span, centre_z, line_z, size=620):
    show(objs)
    for o in objs:
        o.location.z = lift
    tiles = [png(turnaround(_tmp("tile"), yaw, line_z=line_z, size=size, span=span, centre_z=centre_z)) for yaw in yaws]
    for o in objs:
        o.location.z = 0.0
    return tiles


def close_tiles(objs, target, yaws, dist=1.5, lens=90.0, size=620, cycles=False):
    show(objs)
    return [png(closeup(_tmp("close"), Vector(target), yaws, dist=dist, lens=lens, size=size, cycles=cycles))]


FOG_BG = (0.66, 0.69, 0.72)  # round-1 fog test background; its silhouettes were flat (0.40, 0.42, 0.45)
# Share of fog in a colour at 30 m. The game has no fog yet, so bracket it from round 1's silhouette tone: 0.35 if
# that tone is the guardian's average colour seen through fog, 0.60 if it is black seen through fog.
FOG_VEILS = (0.35, 0.60)


def fog_read(obj, height, name):
    """The round-1 fog test for obj's front (height metres tall): flat palette colours veiled toward the fog, front
    view; columns at 44 px tall and at the round-1 30 m scale (1.70 m = 44 px), rows per veil. Writes
    PREVIEWS/<name>.png and a 6x copy <name>_x6.png, and returns the copy's path."""
    sc, cam = _setup(bg=FOG_BG)
    sh = sc.display.shading
    sh.light, sh.show_cavity, sh.show_shadows = "FLAT", False, False
    show([obj])
    mats = list(obj.data.materials)
    saved = [tuple(m.diffuse_color) for m in mats]
    cam.data.type = "ORTHO"
    cam.location, cam.rotation_euler = (0, -6, 0), (math.pi / 2, 0, 0)
    sc.render.resolution_x = sc.render.resolution_y = 64
    rows = []
    for veil in FOG_VEILS:
        for m, c in zip(mats, saved):
            m.diffuse_color = (*[a + (f - a) * veil for a, f in zip(c[:3], FOG_BG)], 1.0)
        rows.append([])
        for tall in (44, 44 * height / 1.70):
            cam.data.ortho_scale = height * 64 / tall
            sc.render.filepath = _tmp("fog")
            bpy.ops.render.render(write_still=True)
            rows[-1].append(png(sc.render.filepath))
    for m, c in zip(mats, saved):
        m.diffuse_color = c
    px = np.concatenate([np.concatenate(r, axis=1) for r in rows][::-1], axis=0)
    save_png(os.path.join(PREVIEWS, f"{name}.png"), px)
    return save_png(os.path.join(PREVIEWS, f"{name}_x6.png"), np.repeat(np.repeat(px, 6, 0), 6, 1))
