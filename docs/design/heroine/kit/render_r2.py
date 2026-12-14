# blender -b --factory-startup --python docs/design/heroine/kit/render_r2.py
import sys, os
P = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, P)
import bpy, build, body, kit, costume

OUT = os.path.join(P, "out2")
os.makedirs(OUT, exist_ok=True)
NAMES = ["A4", "A5", "A6", "G1"]
sc, picked = build.build_lineup(NAMES)
bpy.context.view_layer.update()
print("ORDER", [n for n, _ in picked])
print("HURTBOX", build.hurtbox_report(sc))
n = len(picked)
kw = dict(names_count=n, scale=5.2)
for v in ("front", "back", "q_back", "q_front"):
    build.render(os.path.join(OUT, f"r2_{v}.png"), view=v, res=(1600, 800), **kw)
    build.render(os.path.join(OUT, f"r2_sil_{v}.png"), view=v, mode="silhouette", res=(1600, 800), **kw)
build.render(os.path.join(OUT, "r2_sil_back_155.png"), view="back", mode="silhouette", res=(474, 237), **kw)
build.render(os.path.join(OUT, "r2_color_qback_155.png"), view="q_back", res=(474, 237), **kw)
build.render(os.path.join(OUT, "r2_fog_back_44.png"), view="back", mode="silhouette", res=(134, 67), bg=(0.66, 0.69, 0.72), fog=(0.40, 0.42, 0.45), **kw)

# A5 in the greatsword guard, alone
kit.clear_scene()
build.build_pose("A5", body.GUARD, "greatsword", 0.0)
for v in ("q_front", "q_back"):
    build.render(os.path.join(OUT, f"r2_A5_guard_{v}.png"), view=v, res=(800, 800), scale=2.6, cx=0.0)
build.render(os.path.join(OUT, "r2_A5_guard_sil.png"), view="q_front", mode="silhouette", res=(800, 800), scale=2.6, cx=0.0)
print("DONE")
