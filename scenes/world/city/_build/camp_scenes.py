"""Writes the collision scene of every piece of camps.py: ../<piece>.tscn. Boxes as [across, height, depth, x, z, turn], a tent as
["tent", half width, height, depth]: too steep to stand on. Existing files keep their uid. Import the models first.
    python scenes/world/city/_build/camp_scenes.py      (from the project folder)"""
import math
import os
import re

CITY = "scenes/world/city/"
SHAPES = {
    "tent_ridge": [["tent", 1.6, 2.1, 3.6]], "tent_lean": [["tent", 1.65, 2.0, 2.3]], "tent_round": [["tent", 1.45, 2.7, 2.9]], "tent_torn": [[2.6, .55, 2.2, 0, 0, 0]],
    "camp_fire": [[.95, .25, .95, 0, 0, 0]], "camp_sledge": [[1.3, .8, 2.8, 0, -.1, 0]], "bandage_line": [[3.1, 1.8, .15, 0, 0, 0]], "grave_mounds": [[3.1, .25, 2.0, 0, 0, 0]],
    "cattle_hold": [[6.1, 1.7, .2, 0, -2.5, 0], [.2, 1.7, 5.1, -3, 0, 0], [.2, 1.7, 5.1, 3, 0, 0], [6.1, 1.7, .2, 0, 2.5, 0]],
    "ruin_corner": [[6.2, 2.4, .36, 0, -2.5, 0], [.36, 2.4, 5.2, -3, 0, 0]],
    "ruin_front": [[2.3, 2.4, .36, -1.88, 0, 0], [2.3, 2.4, .36, 1.88, 0, 0]],
    "ruin_gable": [[5.3, 3.2, .36, 0, -2, 0], [.36, 2.2, 3.6, 2.5, -.3, 0], [.36, 2.2, 2.3, -2.5, -.9, 0]],
    "stake_row": [[4.1, 1.7, 1.1, 0, .1, 0]], "fire_trench": [[4.0, .2, 1.5, 0, 0, 0]], "hiding_pit": [[1.9, .35, 1.5, .2, 0, 0]],
    "alarm_rope": [[.16, 1.6, .16, -3, 0, 0], [.16, 1.6, .16, 0, 0, 0], [.16, 1.6, .16, 3, 0, 0]],
    "lookout": [[2.4, 4.4, 2.4, 0, 0, 0]], "claw_scar": [],
    **{"camp_stall_" + k: [[2.4, 1.9, 1.7, 0, 0, 0]] for k in ("pots", "food", "salt", "scrap", "cloth")},
}


def scene(name, shapes):
    path = CITY + name + ".tscn"
    uid = re.search(r'uid="uid://[^"]+"', open(path, encoding="utf-8").readline()) if os.path.exists(path) else None
    subs, nodes = [], []
    for i, s in enumerate(shapes):
        if s[0] == "tent":
            _, w, h, d = s
            pts = ", ".join("%g, %g, %g" % q for z in (d / 2, -d / 2) for q in ((w, 0, z), (0, h, z), (-w, 0, z)))
            subs.append('[sub_resource type="ConvexPolygonShape3D" id="s%d"]\npoints = PackedVector3Array(%s)\n' % (i, pts))
            where = (1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0)
        else:
            w, h, d, x, z, turn = s
            subs.append('[sub_resource type="BoxShape3D" id="s%d"]\nsize = Vector3(%g, %g, %g)\n' % (i, w, h, d))
            c, n = math.cos(math.radians(turn)), math.sin(math.radians(turn))
            where = (c, 0, n, 0, 1, 0, -n, 0, c, x, h / 2, z)
        label = "WallsShape" if i == 0 else "Shape%d" % i
        nodes.append('[node name="%s" type="CollisionShape3D" parent="."]\ntransform = Transform3D(%s)\nshape = SubResource("s%d")\n' % (label, ", ".join("%g" % v for v in where), i))
    title = "".join(w.title() for w in name.split("_"))
    body = '[node name="%s" type="%s"]\n%s' % (title, "StaticBody3D" if shapes else "Node3D", "collision_mask = 0\n" if shapes else "")
    text = ["[gd_scene format=3%s]\n" % (" " + uid[0] if uid else ""), '[ext_resource type="PackedScene" path="res://%smodels/SM_%s.glb" id="model"]\n' % (CITY, name), *subs, body, '[node name="Model" parent="." instance=ExtResource("model")]\n', *nodes]
    open(path, "w", encoding="utf-8", newline="\n").write("\n".join(text))


if __name__ == "__main__":
    for k, v in SHAPES.items():
        scene(k, v)
    print("%d scenes" % len(SHAPES))
