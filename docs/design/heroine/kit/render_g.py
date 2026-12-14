# blender -b --factory-startup --python docs/design/heroine/kit/render_g.py
import sys, os
P = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, P)
import bpy, build, body, kit, costume

OUT = os.path.join(P, "out3")
os.makedirs(OUT, exist_ok=True)
NAMES = ["A5", "G1", "G2", "G3"]
sc, picked = build.build_lineup(NAMES)
bpy.context.view_layer.update()
print("ORDER", [n for n, _ in picked])
print("HURTBOX", build.hurtbox_report(sc))
n = len(picked)
kw = dict(names_count=n, scale=5.2)
for v in ("front", "back", "q_back", "q_front"):
    build.render(os.path.join(OUT, f"g_{v}.png"), view=v, res=(1600, 800), **kw)
    build.render(os.path.join(OUT, f"g_sil_{v}.png"), view=v, mode="silhouette", res=(1600, 800), **kw)
build.render(os.path.join(OUT, "g_sil_back_155.png"), view="back", mode="silhouette", res=(474, 237), **kw)
build.render(os.path.join(OUT, "g_color_qback_155.png"), view="q_back", res=(474, 237), **kw)
build.render(os.path.join(OUT, "g_fog_back_44.png"), view="back", mode="silhouette", res=(134, 67), bg=(0.66, 0.69, 0.72), fog=(0.40, 0.42, 0.45), **kw)

build.render(os.path.join(OUT, "g_fog_front_44.png"), view="front", mode="silhouette", res=(134, 67), bg=(0.66, 0.69, 0.72), fog=(0.40, 0.42, 0.45), **kw)
build.render(os.path.join(OUT, "g_sil_front_155.png"), view="front", mode="silhouette", res=(474, 237), **kw)
print("DONE")
