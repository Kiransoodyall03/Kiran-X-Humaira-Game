"""Puts the finished models into the city's scenes: in each scene the plain boxes (GreyboxMesh) make way for the model, the collision
stays. Also writes the stalls' scenes, one for each kind of goods, with market_stall.tscn's collision. Safe to run again.

    python scenes/world/city/_build/model_scenes.py      (from the project folder, before an import)
"""
import glob
import os
import re

CITY = "scenes/world/city/"
VARIANTS = {"market_stall": "stall_", "workshop_flat_roof": "workshop_"}  # base scene -> its models: <base>_<kind>.tscn is made for each


def put(scene, model, out=None, name=None):
    text = open(CITY + scene + ".tscn", encoding="utf-8").read()
    blocks = re.split(r"\n(?=\[)", text.strip())
    keep = [b for b in blocks if not re.match(r'\[node name="(GreyboxMesh|Model)"|\[node [^\]]*parent="GreyboxMesh', b) and 'id="model"' not in b]
    while True:  # drop what only the boxes used
        body = "\n".join(keep)
        unused = [b for b in keep if b.startswith("[sub_resource") and body.count('"%s"' % re.search(r' id="([^"]+)"', b)[1]) == 1]
        if not unused:
            break
        keep = [b for b in keep if b not in unused]
    if out:
        keep[0] = re.sub(r' uid="[^"]*"', "", keep[0])
        keep = [re.sub(r" unique_id=\d+", "", b) for b in keep]
    keep.insert(1, '[ext_resource type="PackedScene" path="res://%smodels/SM_%s.glb" id="model"]\n' % (CITY, model))
    root = next(i for i, b in enumerate(keep) if b.startswith("[node"))
    if out:
        keep[root] = re.sub(r'name="[^"]*"', 'name="%s"' % name, keep[root], count=1)
    keep.insert(root + 1, '[node name="Model" parent="." instance=ExtResource("model")]\n')
    open(CITY + (out or scene) + ".tscn", "w", encoding="utf-8", newline="\n").write("\n".join(b.rstrip() + "\n" for b in keep))


def main():
    models = [os.path.basename(p)[3:-4] for p in glob.glob(CITY + "models/SM_*.glb")]
    for model in sorted(models):
        base = next((b for b, start in VARIANTS.items() if model != b and model.startswith(start)), None)
        if base:
            kind = model[len(VARIANTS[base]):]
            put(base, model, "%s_%s" % (base, kind), "".join(w.title() for w in (base + "_" + kind).split("_")))
        elif os.path.exists(CITY + model + ".tscn"):
            put(model, model)
        else:
            continue
        print("scene for", model)


main()
