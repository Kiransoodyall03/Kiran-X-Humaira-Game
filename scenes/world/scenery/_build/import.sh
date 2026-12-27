#!/bin/sh
# After pieces.py: imports new or changed models with the scenery settings, makes missing scenes, rebuilds the garden.
# Run from the project folder: GODOT=<console exe> sh scenes/world/scenery/_build/import.sh [scenes/world/city]
# With another folder it only imports: models/ next to the MAT_*.tres they use. Those keep Godot's own LODs.
set -e
"$GODOT" --headless --path . --import 2>&1 | grep -iE "error" && exit 1
folder="${1:-scenes/world/scenery}"
cd "$folder"
flat=$(grep -lE '^compress/mode=0' textures/*.png.import 2>/dev/null || true)
if [ -n "$flat" ]; then # new textures: compressed for the graphics card, with smaller copies for the distance
	sed -i 's/^compress\/mode=0/compress\/mode=2/; s/^compress\/high_quality=false/compress\/high_quality=true/; s/^mipmaps\/generate=false/mipmaps\/generate=true/; s/^detect_3d\/compress_to=1/detect_3d\/compress_to=0/; s/^process\/fix_alpha_border=true/process\/fix_alpha_border=false/' $flat
	for f in $flat; do case $f in *_normal.png.import) sed -i 's/^compress\/normal_map=0/compress\/normal_map=1/' $f ;; esac; done
fi
new=$(grep -lE '^import_script/path=""' models/*.glb.import || true)
if [ -n "$new$flat" ]; then
	[ -z "$new" ] || sed -i 's#^import_script/path=""#import_script/path="res://scripts/world/scenery_import.gd"#' $new
	[ -z "$new" ] || [ -n "$1" ] || sed -i 's/^meshes\/generate_lods=true/meshes\/generate_lods=false/' $new
	cd ../../..
	"$GODOT" --headless --path . --import 2>&1 | grep -iE "error" && exit 1
else
	cd ../../..
fi
[ -n "$1" ] || "$GODOT" --headless --path . --script res://scenes/world/scenery/_build/scenes.gd 2>&1 | grep -E "SCENERY|ERROR|  at"
