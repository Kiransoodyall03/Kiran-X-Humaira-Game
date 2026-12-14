import importlib, math
import kit, body, costume
for m in (kit, body, costume):
    importlib.reload(m)
import bpy
from mathutils import Vector

SPACING = 0.9
HELD = {"scabbard", "grip", "ring_pommel", "guard_plate", "shield", "shield_band", "staff", "staff_rope", "streamer", "hand_mirror",
        "gs_blade", "gs_guard", "kt_blade", "kt_guard", "spear_shaft", "spear_head"}


def build_lineup(names=None):
    import guardian
    importlib.reload(guardian)
    costume.PALETTES["G"] = guardian.PAL_G
    sc = kit.clear_scene()
    allv = costume.VARIANTS + guardian.VARIANTS
    picked = [v for n in (names or [v[0] for v in allv]) for v in allv if v[0] == n]
    for i, (name, fn) in enumerate(picked):
        g = kit.new_group(name, i * SPACING)
        body.mannequin(bust=False)
        fn()
        pal = costume.PALETTES[name[0]]
        for o in g.children:
            c = pal.get(o.get("tag"), (1, 0, 1))
            o.color = (*c, 1)
    kit.ROOT = None
    return sc, picked


def hurtbox_report(sc):
    """Max horizontal distance of costume from her centre between knee and shoulder height (sword excluded)."""
    out = {}
    for g in [o for o in sc.objects if o.type == "EMPTY"]:
        best = 0.0
        for o in g.children:
            if o.name.split(".")[0] in HELD:  # carried gear sits outside the hurtbox by design
                continue
            mw = o.matrix_world
            for v in o.data.vertices:
                w = mw @ v.co
                if 0.45 < w.z < 1.35:
                    best = max(best, math.hypot(w.x - g.location.x, w.y))
        out[g.name] = round(best, 3)
    return out


def render(path, view="front", mode="color", res=(2400, 800), scale=None, names_count=8, bg=(1, 1, 1), fog=None, cx=None):
    """Ortho render of the lineup. mode: color | silhouette | value. view: front | back | side | q_front | q_back."""
    sc = bpy.context.scene
    cam = bpy.data.objects.get("StudyCam")
    if cam is None:
        cam = bpy.data.objects.new("StudyCam", bpy.data.cameras.new("StudyCam"))
        sc.collection.objects.link(cam)
    elif cam.name not in sc.objects:
        sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.type = "ORTHO"
    width = (names_count - 1) * SPACING + 0.9
    cx = (names_count - 1) * SPACING / 2 if cx is None else cx
    yaw = dict(front=0, back=180, side=90, q_front=35, q_back=145)[view]
    r = math.radians(yaw)
    d = 10
    cam.location = (cx - math.sin(r) * d, -math.cos(r) * d, 0.9)
    cam.rotation_euler = (math.radians(90), 0, -r)
    cam.data.ortho_scale = scale or max(width, 1.95 * res[0] / res[1])
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    try:
        sc.render.engine = "BLENDER_WORKBENCH"
    except TypeError as e:
        print(e)
    sh = sc.display.shading
    sc.render.film_transparent = False
    w = sc.world or bpy.data.worlds.new("StudyWorld")
    sc.world = w
    w.color = bg
    if mode == "silhouette":
        sh.light = "FLAT"
        sh.color_type = "SINGLE"
        sh.single_color = (0.0, 0.0, 0.0) if fog is None else fog
        sh.show_cavity = False
        sh.show_shadows = False
    elif mode == "value":
        sh.light = "FLAT"
        sh.color_type = "OBJECT"
    else:
        sh.light = "STUDIO"
        sh.color_type = "OBJECT"
        sh.show_cavity = True
        sh.cavity_type = "WORLD"
    sh.show_object_outline = False
    sc.display_settings.display_device = sc.display_settings.display_device
    sc.view_settings.view_transform = "Standard"
    sc.render.filepath = path
    sc.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    return path


def build_pose(name, pose, form="greatsword", x=0.0, palette=None):
    """One variant in a pose with the sword drawn."""
    costume.POSE, costume.DRAWN = pose, True
    try:
        g = kit.new_group(name + "_" + form, x)
        body.mannequin(pose, bust=False)
        dict(costume.VARIANTS)[name]()
        costume.drawn_sword(form)
        pal = palette or costume.PALETTES[name[0]]
        for o in g.children:
            o.color = (*pal.get(o.get("tag"), (1, 0, 1)), 1)
    finally:
        costume.POSE, costume.DRAWN = body.STAND, False
        kit.ROOT = None
    return g
