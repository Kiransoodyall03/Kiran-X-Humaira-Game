# People, animals and homes of the Common ring. Run from the repo root:
# /d/Blender/blender.exe -b --factory-startup --python-exit-code 1 --python docs/design/heroine/kit/render_town.py [-- people gang homes ...]
import math, os, sys
P = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, P)
import bpy
from mathutils import Matrix
import build, body, costume, guardian, kit, town

OUT = os.path.join(P, "out_town")
os.makedirs(OUT, exist_ok=True)
ONLY = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PX_155, PX_44 = 155 / 1.70, 44 / 1.70  # pixels per metre at the two in-game sizes
ARMS = {n + j for n in ("uarm", "farm", "hand", "sl_u", "sl_f", "clay_arm", "dyed", "dyed_hand") for j in ("", "_j")}  # busy arms reach out of the body width
FOG = dict(mode="silhouette", bg=(0.66, 0.69, 0.72), fog=(0.40, 0.42, 0.45))


def stage(centre, yaw=0, pitch=0):
    """Turn the whole set in front of build.render's fixed front camera, so that function needs no change."""
    s = bpy.data.objects.get("Stage")
    if s is None:
        s = bpy.data.objects.new("Stage", None)
        bpy.context.scene.collection.objects.link(s)
    for g in bpy.context.scene.objects:
        if g.type == "EMPTY" and g is not s and g.parent is None:
            g.parent = s
    s.matrix_world = (Matrix.Translation((0, 40, 0.9)) @ Matrix.Rotation(math.radians(pitch), 4, "X")
                      @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Translation([-c for c in centre]))
    bpy.context.view_layer.update()


def shot(name, centre, w, h, px, yaw=0, pitch=0, **kw):
    stage(centre, yaw, pitch)
    res = (round(w * px), round(h * px))
    build.render(os.path.join(OUT, name + ".png"), res=res, scale=max(w, h), cx=0.0, **kw)


def heroine_and_guardians(x):
    """The check figures, with the palettes they were approved in."""
    costume.PALETTES["G"] = guardian.PAL_G
    for name, fn in [("A5", costume.A5)] + guardian.VARIANTS:
        x += 0.6
        g = kit.new_group(name, x)
        body.mannequin(bust=False)
        fn()
        for o in g.children:
            o.color = (*costume.PALETTES[name[0]][o["tag"]], 1)
        kit.ROOT = None
        x += 0.6
    return x


def sheet(key, names, height=2.4, check=False, views=("front", "back")):
    if ONLY and key not in ONLY:
        return
    kit.clear_scene()
    x = heroine_and_guardians(0.0) if check else 0.0
    for n in names:
        w = town.FIGURES[n][2]
        town.add(n, x + w / 2)
        x += w
    bpy.context.view_layer.update()
    build.HELD |= ARMS | {o.name.split(".")[0] for o in bpy.context.scene.objects if o.name.startswith("ld_")}
    wide = build.hurtbox_report(bpy.context.scene)
    print("BODY WIDTH", key, wide)
    for n in names:
        if n not in town.SEATED:
            assert wide[n] <= 0.40, f"{n} is wider than the 0.40 m hurtbox: {wide[n]}"
    c, w, h = (x / 2, 0, height / 2 - 0.05), x + 0.1, height
    px = min(150, 2600 / w)
    for v in views:
        shot(f"{key}_{v}", c, w, h, px, yaw=dict(front=0, back=180, q_front=-35)[v])
    shot(f"{key}_sil_front", c, w, h, px, mode="silhouette")
    shot(f"{key}_sil_155", c, w, h, PX_155, mode="silhouette")
    shot(f"{key}_fog_44", c, w, h, PX_44, **FOG)


F = list(town.FIGURES)
sheet("hard", ["Komori", "Machi", "Mukashi", "Yomogi", "Okibi", "Omoshi"])
sheet("people", F[:15], height=3.3)
sheet("gang", F[15:22])
sheet("homeless", F[22:25], height=2.0)
sheet("types", F[25:35])
sheet("animals", ["KomoriOut", "Man", "Horse", "Ox", "Pig", "Dog", "Birds", "Cage"], height=2.0, views=("front",))
sheet("check", ["Ninai", "Nagori", "Okibi", "Nawate", "Machi", "Bar"], height=2.6, check=True)
import outskirts  # the Outer ring: adds its people to town.FIGURES
sheet("outer", list(outskirts.NAMED), height=2.6)
sheet("outer_types", list(outskirts.TYPES), height=2.5)
sheet("outer_check", ["Kogare", "Ukon", "Uguisu", "Todome", "Watcher", "Bandaged"], height=2.6, check=True)
if not ONLY or "homes" in ONLY:
    import town_homes
    town_homes.render(shot, FOG)
print("DONE")
