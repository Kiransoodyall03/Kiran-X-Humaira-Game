# The land round the city
Owner: P (Kiran) · Date: 2026-12-23 · Status: **built, in both ring levels.** Looks only: nobody can walk there.

![Views from both rings](land_around.jpg)

**Goal:** the city must not feel like it stands in the middle of nowhere. From the lanes only things that stand up show over the fences, so the work went into mountains, smoke, clouds and trees; the fields are for rooftops and the gap in the palisade.

## What is there
| Part | What you see | Real or ours |
|---|---|---|
| Mountains | Three rings of hills. The eastern wall is near and green, the south lies in blue layers, the west has Mount Kongo, Katsuragi and the two small peaks of Nijo far off, the north is almost open | The skyline's angles and bearings were measured on Japan's ground-height maps (GSI). The shapes under it are ours: no map data is in the game |
| Holy mountain | A broad, dark, uncut cone at bearing 113 | Mount Miwa. That nobody cut wood there around 300 CE is a fair guess, not a find |
| Plain | Rough grass by the moat, small uneven paddies west and south, dry plots east, old river beds, a river, a stream, roads | Paddy shapes from Nakanishi-Akitsu (made larger here, or they would blur). The colours are ours, and so is where each field lies |
| Burial mounds | The great key-shaped mound to the south, still being built: stone steps below, bare earth above. A smaller stone one by the road, half grown over, and three green ones | Hashihaka, Hokenoyama, Ishizuka, Katsuyama, Kurozuka. That the great one is unfinished is ours: the real one was done by about 290 |
| Villages | Twelve, with 114 roofs, groves and hearth smoke | This corner of the basin was thickly settled, but the nearest known village was about 1 km off. The number and places are ours, and closer than life |
| Beyond the Breach | **No hearth smoke** between bearings 118 and 150: only a burnt village on the road, crows over it and one dark plume far up the valley | Story, ours: this is where the refugees and the monsters come from |
| Sky | One slow band of broken cloud, a few kites, egrets and crows | A fine day: less cloud than the real average for September to October. The birds are ones seen there today; egrets and crows are drawn twice their size, or they look like dirt |

## Choices made without asking, all **(recommended)** and easy to change
- **Mountains 1.45 to 2.1 times higher than life** (`RAISE`). At true height the western ones vanish behind most fences.
- **The great mound stands 100 m nearer and about a quarter higher than life**, for the same reason. The smaller mounds are up to 40% higher too, and two of them stand nearer.
- **Old holy mountain replaced:** it was 13 degrees high and steep like a volcano; now 11.5 and broad (seen from the city centre).
- **The burnt village and the dark plume** (`BURNT` in `land.py`, `FarFire` in `land.gd`).
- **The great mound is unfinished**, because people are put to work there while the Breach starves. A new story idea: Kiran, please confirm or drop it.

## For Humaira to decide (not asked yet)
- **Clouds.** They hang in our scene, not in the sky, so the light setup is untouched. Hide the node `Clouds` to try without. To drop them for good, remove the `_clouds()` call in `land.gd`.
- **Haze.** Each hill fades into the sky behind it, in our own shader. It copies two colours from the placeholder sky: if the sky changes, change `SKY_TOP` and `SKY_HORIZON` in `shaders/land_haze.gdshaderinc` too, or the hills won't match (linear values, not the colour picker's). Don't add fog in the Environment for the land: these materials ignore it, except the 60 nearest trees, which use the normal leaf material.
- **Final colours** of the woods, fields and stone.

## Cost
At 1080p on the RTX 3050 Laptop, with the painterly filter on and the duelist and monster paused: **0.4–0.8 ms** of GPU time per frame at eight spots, 30–39 draw calls and 670,000–880,000 triangles. The whole frame takes 4.2–4.7 ms in the Outer ring and 5.5–6.4 ms in the Common ring; the budget at 60 fps is 16.7 ms. The 60 nearest trees cast no shadow: it would double the draw calls and hardly shows.

## Rebuild
From the project folder, in this order. `GODOT` is the Godot console exe.
```
python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/scenery/_build/surfaces.py crowns clouds
python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/scenery/_build/land.py
GODOT=<console exe> sh scenes/world/scenery/_build/import.sh
godot --headless --path . --script res://scenes/world/scenery/_build/land.gd
```
- The first line makes the tree-top and cloud pictures; skip it if those don't change.
- `land.py` takes about a minute. Add `map`, `ground` or `bits` to run one step. After `ground` also run `bits`, because the trees stand on those hills.
- `land.gd` keeps copies of the hackberry, oak, willow and chestnut models. After changing one of those, run `land.gd` again.
- Layout is in tables at the top of `land.py`: skyline, hill foot, river, roads, mounds, villages. Birds are in `land.gd`.
- `land.gd` overwrites `land_around.tscn` and `land/*.res`. Don't edit those by hand.
- Slopes nobody can see from the city are left out. If a later level puts the camera higher than 12 m in the middle of the city or 6 m at its edge (the heroine's floor plus 2 to 3 m), raise the eyes in `seen()` and rebuild.

## Not checked
- **Map credit.** The skyline's angles were worked out from Japan's GSI elevation maps, which ask for a credit, and some of that survey data needs approval. Check before release whether either applies to us.
- Nobody has walked through it yet; it was judged from in-game pictures and tests.
- The other rings' plain yellow roofs in the distance are still greybox.
- Time of day: it was only seen in the placeholder light.

## Sources
- **Skyline:** GSI elevation tiles (DEM10B), `https://cyberjapandata.gsi.go.jp/xyz/dem/{z}/{x}/{y}.txt`; the angles from Makimuku are our own measurement.
- **Mounds:** Japanese Wikipedia on [Hashihaka](https://ja.wikipedia.org/wiki/箸墓古墳), [Hokenoyama](https://ja.wikipedia.org/wiki/ホケノ山古墳), [Ishizuka](https://ja.wikipedia.org/wiki/纒向石塚古墳), [Katsuyama](https://ja.wikipedia.org/wiki/纒向勝山古墳) and [Kurozuka](https://ja.wikipedia.org/wiki/黒塚古墳).
- **Paddies:** Nakanishi-Akitsu, in the [final report of KAKEN 16H01961](https://kaken.nii.ac.jp/en/file/KAKENHI-PROJECT-16H01961/16H01961seika.pdf).
- **Clouds:** [JMA monthly normals for Nara](https://www.data.jma.go.jp/stats/etrn/view/nml_sfc_ym.php?prec_no=64&block_no=47780).
