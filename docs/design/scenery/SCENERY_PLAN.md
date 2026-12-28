# Scenery plan: plants, trees and stones

Status: all three rounds are built, and the Common and Outer rings are planted. The Common ring's ground has real height (2026-12-22).
Asked for by Kiran on 2026-12-21: a loop of designing and building scenery, starting from research into what really grew at our location. Where Kiran gave no answer, the recommended one was used; those choices are marked **(recommended)** and are easy to change.

![The planted Common ring](common_ring_planted.png)

## Choices
| Choice | Picked | Why |
|---|---|---|
| Location **(recommended)** | Foot of the hills in the south-east Nara Basin: Makimuku and Mount Miwa | It is already the city's main reference in [CITY.md](../../CITY.md), and its pollen and seeds have been studied in detail. |
| Season **(recommended)** | Early autumn, mid September to mid October | Fits the mood: silver grass, ripe rice, plants gone to seed, trees still green. |
| How green is the city | Open grass and weeds, very few trees, woods only on the eastern hills | Early Makimuku was almost treeless: herbs were over half the pollen and grass about 40%. |
| Who builds it **(recommended)** | P, by Blender script, in `scenes/world/scenery/` | That folder is P's, so no ownership rule is bent. Humaira hasn't been asked. Moving it to `assets/env/scenery/` would need a new exception. |

## Round 1: built
Evidence: **A** = found at Makimuku or elsewhere in the Nara Basin · **B** = found elsewhere in Japan in the period · **C** = old texts or native range only, so a reasonable guess. Triangles are near / far; "–" means there is no far model.

| Piece | What it is | Evidence | Height | Triangles | Where it goes |
|---|---|---|---|---|---|
| `hackberry` | Japanese hackberry (enoki) | A | 8.3 m | 9,584 / 1,482 | One landmark tree; moat edges |
| `oak_large` | Ring-cupped oak (arakashi) | A | 9.9 m | 9,254 / 1,386 | Eastern hill foot, tomb mounds |
| `willow_bank` | Round-leaf willow, never the weeping kind | A (genus only) | 6.1 m | 7,744 / 1,116 | River and ditch banks |
| `cedar_tall` | Japanese cedar | A | 14.7 m | 8,838 / 1,136 | One or two near the eastern quarter |
| `peach` | Peach, unpruned | A (2,769 stones in one pit) | 3.9 m | 2,606 / 654 | House plots |
| `camellia` | Wild camellia | A | 3.6 m | 4,572 / 740 | House plots, hill foot |
| `paper_mulberry` | Paper mulberry bush | A | 2.8 m | 1,070 / 120 | House feet, fences |
| `river_bamboo` | Thin river bamboo (medake), canes under 3 cm | B | 3.8 m | 2,700 / 220 | River banks |
| `dwarf_bamboo` | Dwarf bamboo (nezasa) | A for the family, C for the species | 1.0 m | 2,720 / 120 | Dry bank tops |
| `deutzia_hedge` | Deutzia bush | C | 1.8 m | 2,400 / 220 | An odd shrub only: **not** a hedge (see Corrections) |
| `bush_clover` | Bush clover, last few flowers | C | 1.6 m | 1,800 / 160 | Wild edges, not the town |
| `hop_fence`, `hop_mound` | Japanese hop, on a fence and on the ground | A, the best-proven wild vine | 2.7 m, 0.7 m | 1,040, 920 / – | Neglected fences and plots |
| `kudzu_mound` | Kudzu | A (one sample, early Yayoi) | 1.2 m | 1,040 / – | Wood edges |
| `susuki` | Silver grass | A for grass, B for the species | 1.9 m | 1,656 / – | Any dry open ground |
| `reeds`, `cattails` | Common reed, cattail | A | 2.4 m, 1.8 m | 2,960, 1,306 / – | River bed, ditches |
| `rice_patch` | Rice, uneven and leaning | A | 0.8 m | 5,733 / – | Low wet fields outside the city only |
| `cogon_grass`, `short_grass` | Cogon grass, trodden turf | C | 0.4 m, 0.2 m | 1,860, 1,920 / – | Banks, wall feet |
| `lane_weeds` | Goosegrass and plantain | B | 0.2 m | 2,388 / – | Lane edges |
| `mugwort` | Mugwort | A | 1.4 m | 860 / – | Back walls, rubbish |
| `knotweed` | Red knotweed | A for the genus | 0.6 m | 360 / – | House feet |
| `fern` | Autumn fern | A for ferns, C for the species | 0.3 m | 140 / – | Shaded hill floor |
| `cobbles` | River stones | A | 0.13 m | 1,908 / – | River bed |
| `rock_group`, `boulder_large` | Tan granite, dark Miwa gabbro | A | 0.5 m, 0.8 m | 600, 420 / – | Hill foot; not on the city's own ground |
| `land_around` | Everything outside the city: mountains, plain, villages, mounds, clouds. Replaces `basin_hills`; see [LAND_AROUND](LAND_AROUND.md) | A for the skyline | – | – | Around the city, looks only |

## Round 2: built
![Round 2 in the Common ring](common_ring_round2.jpg)

| Piece | What it is | Evidence | Height | Triangles | Where it goes |
|---|---|---|---|---|---|
| Ground (`ground.gdshader`) | Yellow-brown clay, mud with puddles, river gravel, grey flood sand; dark cut banks | A | – | – | Every floor and bank |
| `brush_fence`, `brush_fence_fallen` | Cut oak branches with dead leaves, held upright between lashed poles | B (Kuroimine) | 1.7 m, 1.1 m | 2,117 / 219 | Round vegetable plots; solid |
| `melon_vine` | Melon on the ground, a few fruits left | A (2,076 seeds in one pit) | 0.2 m | 892 / – | Inside the plots |
| `cocklebur` | Cocklebur with hooked burs | A | 0.8 m | 496 / – | House feet, bank tops |
| `wild_lettuce` | Tall wild lettuce, pale yellow flowers | A for the plant family | 1.7 m | 350 / – | Back walls, fences |
| `goosefoot` | Goosefoot, seed heads going red | A for the plant family | 1.2 m | 744 / – | Back walls, fences |
| `willow_many` | Willow with six stems from one root | A (genus only) | 5.5 m | 7,642 / 1,396 | River banks |
| `wild_mulberry` | Wild mulberry | A | 5.1 m | 4,890 / about 750 | Beyond the fences |
| `sedge` | Sedge tussocks | A for the genus | 0.7 m | 2,556 / – | Water's edge |
| `arrowhead` | Arrowhead, standing in shallow water | A | 0.6 m | 640 / – | Slack river edge |

Choices made without asking, all **(recommended)** and easy to change:
- **The fences are solid.** She would otherwise walk through a 1.5 m fence. They stand only round four small plots beside houses (`Blockers/Plots`), off the patrol loops and routes, with one side open. They could hide her.
- **Weather:** a day or two after rain. Damp paths, a few puddles, wet lines under the eaves.
- **How bare:** about a quarter of the ground is worn, along the patrol loops, from every door to the street, and down the market.
- **River water** is now clear brownish instead of placeholder blue.

## Round 3: built
![Round 3 in both rings](round3_both_rings.jpg)

| Piece | What it is | Evidence | Height | Triangles | Where it goes |
|---|---|---|---|---|---|
| `gourd_fence` | Bottle gourd on a fence, pale fruit | A for the plant, a guess for the fence | 1.7 m | 1,540 / – | Outside of plot fences |
| `millet_plot` | Ripe foxtail millet | A | 1.2 m | 5,236 / 1,180 | One plot |
| `hemp_plants`, `hemp_bundles` | A few seed plants left; cut stalks drying on a wall | A | 2.1 m, 2.0 m | 454 / 48, 1,560 / – | One plot |
| `driftwood` | Flood wood | C | 0.6 m | 1,256 / – | River edges |
| `fountain_grass` | Dark bottle-brush grass | C ([native](https://mikawanoyasou.org/data/tikarasiba.htm), no find) | 0.8 m | 1,694 / – | Lane edges, fences |
| `chestnut` | Chestnut with spiny husks | A | 7.9 m | 7,742 / 1,140 | Beyond the fences |
| `stump_sprouting` | Cut stump growing new shoots | C | 1.4 m | 575 / – | Outer ring; solid |
| `stubble` | Cut rice | C | 0.2 m | 2,427 / – | Field outside the gap |
| `bracken`, `patrinia` | Bracken; tall yellow patrinia | C | 0.9 m, 1.1 m | 286, 42 / – | Wild ground past the ditch only |

Barnyard millet was left out: one kind of millet is enough at this size.

**See them all:** open `scenes/levels/sandbox/SceneryGarden.tscn` and press **F6**.

## Round 4: built (Common ring, step 6)
Climbers from `climbers.py`, flowers from `flowers.py` (leaf sheet `leaves3`). Why each one, and the evidence: [COMMON_RING_DRESSING](../city/COMMON_RING_DRESSING.md), study 2.

| Piece | What it is | Triangles | Where it goes |
|---|---|---|---|
| `eave_vine` | Hop up a wall and onto the thatch | 1,146 / 134 | Back and side walls, 16 |
| `fence_cloak`, `fence_cloak_end` | Hop over a 3 m fence, and its thin end | 1,086 / 134, 358 / 54 | Runs of three to five, then bare boards |
| `house_cloak` | Kudzu over a whole small house | 5,954 / 640 | The two empty houses |
| `gourd_shelf` | Gourds hanging from a pole shelf; solid | 1,804 / 202 | Seven house walls |
| `vine_pole` | Vines on a pole from roof to roof | 886 / 70 | Five lanes |
| `ditch_buckwheat` | Pink-white ditch flowers | 700 / 90 | Along the ditches |
| `wall_asters` | Wild aster and lilyturf | 500 / 60 | Wall feet |
| `eave_flowers` | The same, trailing from old thatch | 336 / 44 | Eaves of run-down houses |
| `spider_lily` | Red spider lily | 896 / 94 | Two drifts only: shrine bank, dead houses |

## The ground of the Common ring
Asked for by Kiran on 2026-12-22: it had to feel real and not flat. It was a level plane with paint on it. Now the shape, the wear and the wet all come from the same paths.

![Before, above; after, below](common_ring_ground.jpg)

| What | Size here | Where it comes from |
|---|---|---|
| Lanes worn down by feet, with one darker footprint track wandering along them | 0.25–0.3 m deep | Main path about 0.8 m wide, side paths about 0.3 m (Kuroimine). No carts in Japan then, so no wheel ruts |
| Earth bank and gully round each house, trodden away at the doors | 0.06–0.18 m high | Yao-minami, Toro |
| Five ditches between the houses, straight but for two with a corner | about 1.3 m wide | Makimuku, whose ditches are 1.3–2.4 m wide |
| River: crumbled lip, gravel bars, uneven bed | lip up to 0.7 m back | Ours |
| The raised bank under the officials' fence: earth tamped in layers, streaked by rain, a sloping foot (upright beside gates, roofs and landings, so she fits past), grass along the top | 3 m high, foot 0.36 m out | Ours |
| Nineteen puddles, only where the ground really dips; mud where wet meets worn; pale dry crests | 0.05 m deep at most | Ours, for a day or two after rain |
| Litter: straw, split and burnt wood, broken pots, twigs, stones | – | Husks, burnt and split wood and sherds are common finds in pits. Where they lie here is ours |

- **Everything that stands on the ground keeps it level at its own feet**, so no wall, stall or bridge end hangs in the air. Lantern posts are lowered onto it instead. A large monster's flat base can still hang 0.2–0.5 m over a dip, because its shape is one wide disc.
- **She walks on what she sees:** the collision is the same mesh.
- **The Outer ring is still flat.** The same script can shape it. Only its paint changed on 2026-12-22: the pale strip along the ditch and river lips is gone.
- **The sun in the level's placeholder light was lowered to 36°**, because low light is what makes the shape show. The final light is Humaira's, so this is a request, not a decision.

| Piece | What it is | Triangles | Where it goes |
|---|---|---|---|
| `litter_straw` | Loose straw | 510 | Doors, stalls, storehouses |
| `litter_wood` | Split wood and charred ends | 524 | Woodworker's shed, stacks, doors |
| `litter_sherds` | Broken orange-buff pots | 620 | Ditches, house backs |
| `litter_stones` | Fist-size stones | 660 | Ditches, lane edges |
| `litter_twigs` | Fallen twigs and leaves | 1,056 | Under trees, ditches |

## Planted in the Common ring
- **`CityCommon_Scenery.tscn`**, written by script: about 2,450 low plants, stones and scraps (1,100 of them at the houses' feet, 107 on and under the raised bank), thirteen trees beyond the fences, and the [land round the city](LAND_AROUND.md). Nothing in it blocks her. The script keeps clear of doors, the insides of houses, the air over ditches, stalls, crates, gates, ramps, the shrine and the patrol loops, and leaves the middle of the river bed open.
- **`CityCommon_Gameplay.tscn`, `Blockers/Trees`**: six trees with solid trunks (hackberry behind the shrine, camellia by the market, peach in the yard, two willows and a bamboo stand on the river). The navmeshes are baked around them.
- **`Blockers/Plots`**: four vegetable plots with solid brushwood fences: two of melons, one of millet, one of hemp. Gourds climb three of the fences.
- **The ground** (`city_common_ground.res` and `ground/`), painted and shaped by script from the level itself. **Don't delete these files:** the script starts from them. If one is lost, restore it from git.
- **Cost** at 1080p on the RTX 3050 Laptop, with the painterly filter on and the other characters paused: 5.1–6.8 ms of GPU time per frame at six spots, 798–995 draw calls. Pieces under 0.45 m cast no shadow (`TINY` in `scenery_import.gd`), which saves about 140 draw calls. The budget at 60 fps is 16.7 ms. Measured before the [land round the city](LAND_AROUND.md) replaced the old hills.

## Planted in the Outer ring
- **`CityOuter_Scenery.tscn`**, written by `place_outer.gd`: about 2,600 low plants and eleven trees across the moat. Weeds grow rank on scrap, bones and pig pens, and thin in the lanes. Reeds line the ditch and river, with the middle left open. Silver grass, bracken and patrinia grow only past the ditch. A half-cut rice field lies outside the gap, with the monster's way in kept clear.
- **`CityOuter_Gameplay.tscn`, `Blockers/Trees`**: ten sprouting stumps, two willows and a wild mulberry, all solid. The navmeshes are baked around them.
- **The ground**: one painted mask, two materials. The Breach is grey-brown mud; the Killing Ground is red-brown.
- **Cost**, measured the same way: 3.7–5.6 ms at seven spots, 782–1,409 draw calls. The plants are 0.3–1.2 ms and 177–328 draw calls of that. Also from before the new land.

Choices made without asking, all **(recommended)** and easy to change:
- **Almost no living trees in the Outer ring:** people here burn whatever they can cut, so stumps tell the story.
- **The red soil of the Killing Ground** was toned down from orange; it stays redder than the Breach so the two sections read apart.

## Corrections from the fact check
- **Deutzia hedges:** no evidence for living hedges in our period. Kofun house plots were ringed with **leafy brushwood fences** (Kuroimine, 6th century), built in round 2.
- **Peach:** the excavators infer a peach and plum wood near the residence, so a few trees among houses are well supported.
- **Cedar:** grew nearby in the late 3rd to 4th century. One or two old ones by the eastern quarter are fine.
- **Paths:** at Kuroimine the main path was about 0.8 m wide and side paths about 0.3 m. Weeds can take the rest.

## Left
Nothing on the list is unbuilt. **Only if a place needs them:** chinquapin, sakaki, red elder, zelkova, red pine, red-brown cut bank, leaf litter.

## Don't use
Moso or any bamboo thicker than 3 cm, ginkgo, Somei-yoshino cherry, osmanthus, black locust, weeping willow, goldenrod, white clover, cosmos, fleabane, safflower in bloom, spring flowers, cogon grass plumes, planted rows of cedar, hills of red pine, short even modern rice, red and yellow leaf carpets, cobbled lanes, stone-lined ditches (timber planks instead).
**Red spider lily:** left out. Experts disagree on when it arrived; the first written record is from 1484. It could come back if the team wants it.

## How it works
- `shape_ground.gd` makes the height and `paint_ground.gd` runs it, so there is one command. To move a ditch, change `DITCHES` at its top.
- `shaders/foliage.gdshader`: wind, leaf cut-outs, and a slightly different colour for each copy depending on where it stands. `shaders/rock.gdshader`: stone from three sides with moss on top. `shaders/ground.gdshader`: the ground, laid on by world position, so floors need no UVs.
- `scripts/world/scenery_import.gd` runs on import: it sets the shared materials and when the far model takes over (trees 34 m, bushes 20 m). Low plants without a far model disappear past 45 m; ones over 1.2 m (silver grass, reeds, mugwort) never do. If draw calls become a problem, give those a far model first.
- Each piece is a scene in `scenes/world/scenery/`. Trees and rocks are solid, the rest isn't. **Solid trees go under `Blockers/Trees`, then rebake.** Don't put them in the scenery scene.

**Rebuild** (from the project folder, in this order; `GODOT` is the Godot console exe):
```
python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/scenery/_build/leaves.py
python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/scenery/_build/surfaces.py
python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/scenery/_build/pieces.py all
sh scenes/world/scenery/_build/import.sh
```
**After moving a building in the Common ring** (the paths come from the navmesh, the navmesh lies on the ground, and the plants stand on it, so the order matters):
```
godot --headless --path . --script res://scripts/levels/rebuild_zone01_navmesh.gd -- city_common
godot --headless --path . --script res://scenes/world/scenery/_build/paint_ground.gd -- city_common
godot --headless --path . --script res://scripts/levels/rebuild_zone01_navmesh.gd -- city_common
godot --headless --path . --script res://scenes/world/scenery/_build/place_common.gd
```
**In the Outer ring:** rebuild the navmesh with `-- city_outer`, then `place_outer.gd`, then `paint_ground.gd -- city_outer`.

**After changing the hackberry, oak, willow or chestnut**, also run `land.gd`, which keeps copies of them ([LAND_AROUND](LAND_AROUND.md)).

`place_common.gd` and `place_outer.gd` overwrite `CityCommon_Scenery.tscn` and `CityOuter_Scenery.tscn`, so don't plant by hand in those scenes: change the script, or use a scene of your own. `paint_ground.gd` overwrites the ground's meshes in `scenes/levels/city_common/ground/`.

**If a step fails** it says why and ends with exit code 1. Part of the ground may already be saved by then, so fix the cause and run all four again. `city_common_smoke_test.gd` notices some skipped steps, not all, so always run all four.

## Not checked
- Nobody has walked through it yet; it was judged from in-game pictures and tests.
- Frame rate with a crowd and eight guardians in view.
- Colours come from photos without a colour card, so treat them as close, not exact.
- The fullest Makimuku plant list (Kanehara 2013) was too large to open.

## Sources
- Pollen at Makimuku and its tomb moats: [Sakurai city journal 3](https://www.city.sakurai.lg.jp/material/files/group/54/kiyou3.pdf)
- Seeds in pit SK38: [journal 12](https://www.city.sakurai.lg.jp/material/files/group/54/kiyou12_2.pdf) · in pit SK-3001: [newsletter 3](https://www.city.sakurai.lg.jp/material/files/group/54/tushin-3.pdf)
- Ditch pollen and river gravel: [Makimuku report 4](https://www.city.sakurai.lg.jp/material/files/group/54/makimuku-4.pdf) · bamboo in basin soils: [journal 6](https://www.city.sakurai.lg.jp/material/files/group/54/kiyou6.pdf)
- Buried forest at Nakanishi: [Kashihara institute](https://www.kashikoken.jp/under_construction/wp-content/uploads/2022/03/kiyo45-okada.pdf)
- Ground, ditches and rocks: [site plan](https://www.city.sakurai.lg.jp/material/files/group/54/maki-hozon.pdf), [2013 report](https://www.city.sakurai.lg.jp/material/files/group/54/gaihou.pdf), [2026 leaflet](https://www.city.sakurai.lg.jp/material/files/group/54/makimuku209.pdf)
- Cocklebur: [Kyoto red list](https://www.pref.kyoto.jp/kankyo/rdb/bio/db/flo0042.html) · tall wild lettuce: [Mikawa wild plants](https://mikawanoyasou.org/data/akinonogesi.htm)
- House banks and gullies: [Yao-minami booklet](https://www.occh.or.jp/static/pdf/data/booklet/H18_yayoimurano.pdf), [Toro museum](https://www.shizuoka-toromuseum.jp/experience/stroll/) · ditch widths: Makimuku report 4 and the site plan above
- Brushwood fences and path widths at Kuroimine: [Cultural Heritage Online](https://online.bunka.go.jp/heritages/detail/216059)
- Plant sizes: [Mikawa wild plants](https://mikawanoyasou.org/)
