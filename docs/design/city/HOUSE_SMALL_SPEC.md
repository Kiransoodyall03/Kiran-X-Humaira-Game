# Small common house: build spec

Owner: P (built by Blender script, Kiran's exception of 2026-12-15 for `city_house_small/**` only, widened 2026-12-16 to three variations; Humaira has not been asked yet) · Status: BUILT 2026-12-16. Frame time is measured (section 12). Still open: Kiran's eye (checks 16-20).

## 1. Purpose
The city's first finished building. It replaces the greybox inside `scenes/world/city/house_small.tscn`, so all 40 placed copies in the Common ring update at once. It is a closed shell with no interior. It also sets up the two material sets and the shader that later city buildings will use.

**What must read, by distance**

| Distance | Must read |
|---|---|
| 30 m | Pale thatch over dark walls. The ridge is longer than the eaves, so the gables lean out. Dark pinned ridge band. |
| 10 m | Five thick, uneven thatch courses. Vertical split boards crossed by crooked poles. Grass gable. Low plank door. |
| 2-4 m | Cut straw ends in the eave, rope lashings, pole ends under the gable, a rope pull, mud at the base |

**Never on this house:** ridge billets, crossed finials, tall bargeboards, upturned or concave roof, smooth daub, stone base, sill beam, chimney, iron, tiles, paper screens, porch.

**How the three designs were combined**
- **Player-first** is the base: unchanged collision, closed parts, height-based weathering.
- **Kit-first** gives the tested import route, shared sheets, lapped gable grass, and fewer but thicker courses.
- **Silhouette-first** gives the leaning gable and the light/dark separation.

## 2. Facts and our inventions

### Supported by sources

| Point used | Source |
|---|---|
| Ground-level homes with board or thatch walls; also used by commoners from the late Kofun period | [Hiroshima prefectural museum](https://www.pref.hiroshima.lg.jp/site/rekimin/fudoki-kodai.html) |
| Vertical timbers held by horizontal rails (seen in the photo; [a probable tool workshop](https://ja.wikipedia.org/wiki/西沼田遺跡)) | [Nishinumata House 15](https://commons.wikimedia.org/wiki/File:House_No._15_and_Paling_Fence_of_Tendo_City_Nishinumata_Site_Park.jpg) |
| Corner posts joined by horizontal wall battens | [House haniwa, Namegawa](https://online.bunka.go.jp/heritages/detail/234551/1) |
| Ground-level houses about 5-7 m a side at Kuroimine | [Thesis summary](https://www.tuad.ac.jp/g_document/works/2021/2660/) |
| A gable roof on a wall-less cattle shelter (not a home) | [Kuroimine](https://online.bunka.go.jp/heritages/detail/216059) |
| Roof about 1.28 times the floor length (our calculation; ours is 1.26) | [Akabori haniwa](https://online.bunka.go.jp/heritages/detail/470908) |
| Stepped courses, small ridge-end opening, low earth pad (seen in the photo; a higher-status house) | [Nishinumata House 10](https://commons.wikimedia.org/wiki/File:House_No._10_of_Tendo_City_Nishinumata_Site_Park.jpg) |
| Plank door with battens, small slatted window, grass held by poles | [Nakasuji PDF](https://www.ohoka-inst.com/nakasuji_iseki222.pdf) |
| Ridge billets signal status, so they are left out | [JAANUS: katsuogi](https://projects.mcah.columbia.edu/jaanus/record/katsuogi) |
| Split and hewn timber; large rip saws came much later | [Tool history paper](https://www.jstage.jst.go.jp/article/dougukan/14/0/14_BTCTM1401/_article/-char/en) |
| Thatch about 35 cm thick, eaves 90 cm or more (later practice, not Kofun evidence; our 0.30 m eave is thin) | [JAANUS: kayabuki](https://projects.mcah.columbia.edu/jaanus/record/kayabuki) |

### Our inventions
- **A gable roof on a common dwelling.** The reconstructed ground-level house at Nakasuji is hipped. We keep the gable because the greybox roof and its collision are a gable prism.
- **Wall, eave and ridge heights and the 32° pitch.** They come from the greybox. Reconstructions look steeper.
- **This exact combination:** boards, outside battens, grass gable, ridge on the short axis, door in the gable. Each part is attested, but no single excavated house shows them all.
- **Boards instead of grass walls.** Grass is the best-attested common wall. Boards are also attested, match "Plank houses" in `docs/CITY.md`, and stay distinct from the thatch through the painterly filter. Grass walls are left for a later variant or the outer ring's sheds.
- Course count and thickness, the bark ridge on a common house, lashing pattern, the opening as a smoke vent, moss, jitter sizes, and all colours except fresh cedar.

## 3. Axes and fixed envelope
- Blender metres, Z up. **Godot +Z (front) = Blender -Y. Godot (x, y, z) = Blender (x, z, -y).**
- X is the 6 m side. Y is the ridge and the 5 m side. The door is on -Y. Origin is bottom centre, transforms applied.
- Wall box: x ±3.00, y ±2.50, z 0-2.60.
- **The visible thatch top follows the existing collision slope**; its thickness hangs below. House roofs can already be reached by jumping, so a lowered roof would make her float.

**Roof formula, for the +X side (mirror for -X)**
- A point = (3.5, 2.6) + s·(-0.847, 0.532) + o·(0.532, 0.847) in (x, z).
- `s` runs from 0 (eave) to 4.134 m (ridge). `o` is the distance from the collision plane.
- Half length along Y at `s`: **2.80 + 0.35 · s/4.134**. Eaves are 5.60 m long and the ridge is 6.30 m.

## 4. Parts
Every part is a **closed** mesh with outward faces. TH = thatch material, TI = timber material. "r" is radius. Triangle counts are measured from the build.

| # | Part | Dimensions and position | Mat | Tris |
|---|---|---|---|---|
| 1 | **Thatch shell** | One welded section (34 points) lofted over 32 stations, about 0.18 m apart. Details below. | TH | 2,300 |
| 2 | **Ridge roll** | Straw roll r 0.10, centre z 4.70, y ±3.12, 10-sided | TH | 56 |
| 3 | **Bark saddle** | 5 overlapping sheets, each 1.36 long, 0.04 thick, 0.12 overlap, y ±3.16. Folded over the roll and 0.46 down each slope at o = +0.06. Top at z 4.86; the lower edge rests on the thatch, ragged ±0.03 | TI | 580 |
| 4 | **Ridge poles** | 4 poles, r 0.03, at 0.18 and 0.38 down each slope, on the bark. Ends uneven, y ±3.10-3.20. Wobble ±0.02 | TI | 224 |
| 5 | **Ridge ties** | 5 rope bands draped over the poles, 0.05 wide, 0.02 thick, at y -2.4, -1.25, 0.05, 1.2, 2.45 | TI | 260 |
| 6 | **Board walls** | One extrusion of the wall outline, z -0.10 to 2.60. About 100 vertical boards, 0.16-0.25 wide, set back 0-0.025 from the box face; neighbours differ by at least 0.008. Door notch at x ±0.50, back face y -2.40 | TI | 820 |
| 7 | **Posts** | 14 posts, 8-sided, 2 segments, z -0.10 to 2.60, 10% taper, crook ±0.015. Corners r 0.075 at (±2.95, ±2.45). Others r 0.065: sides (±2.95, ±0.85); front (±1.80, -2.45) and door (±0.57, -2.45); back (±1.00, 2.45). Door posts r 0.075 at y -2.465, so they stand 4 cm proud | TI | 620 |
| 8 | **Battens** | r 0.03, 5-sided, wobble ±0.015. **Sides:** x ±3.03, z 0.50, 1.20, 1.90, y ±2.55. **Back:** y 2.53, z 0.56, 1.26, 1.96, x ±3.06. **Front:** y -2.53, same heights; the lower two stop at the door posts, the top one runs across above the lintel | TI | 700 |
| 9 | **Lashings** | An X of two rope bands over each of the 42 post crossings, sinking into the boards on both sides of the post. At corners, lash the side battens only | TI | 1,680 |
| 10 | **Door leaf** | Leaf 0.98 wide: 4 boards, 0.05 thick, z 0.16-1.82, front y -2.43, gaps 0.006, tops uneven by 0.02. Two battens 0.96 x 0.08 x 0.03 at z 0.35 and 1.60, off the wall battens. Its own paler board band | TI | 75 |
| 11 | **Door frame** | Threshold log x ±0.56, y -2.56 to -2.36, z -0.10 to 0.16, worn 0.03 in the middle. Lintel pole r 0.07, x ±0.75, centre (y -2.51, z 1.86). Pivot stubs r 0.025 at x -0.46. Rope pull loop, 0.10 across, at x +0.36, z 1.00 | TI | 165 |
| 12 | **Over-door boards** | 4 boards, x ±0.50, z 1.88-2.60, front y -2.49 | TI | 50 |
| 13 | **Window, +X wall only** | Centre y -1.65, z 1.55, size 0.50 x 0.40. Dark panel at x 3.01, four frame poles r 0.025, 5 upright sticks r 0.015 | TI | 135 |
| 14 | **Gable grass** (both) | Lower tier z 2.57-3.50 (clipped at x ±3.00), face y ±2.47. Upper tier z 3.44-4.46, face y ±2.50, with a ragged lower edge (±0.03). Sides follow the slope at o = -0.25, so they end inside the thatch | TH | 240 |
| 15 | **Gable poles** (both) | Tie pole r 0.055, z 2.58, y ±2.53, x ±2.85; it hides the board/grass seam. Batten r 0.028, z 3.42, y ±2.53, x ±1.50 | TI | 205 |
| 16 | **Smoke opening** (both) | Dark triangle, base 0.50 at z 3.95, apex z 4.25, at y ±2.51. Three frame poles r 0.02 and two crooked sticks r 0.015 | TI | 175 |
| 17 | **Roof timber ends** (both) | 8-sided stubs starting at y ±2.40: ridge pole r 0.06 at (0, 4.36) to y ±2.95; purlins r 0.055 at (±1.60, 3.37) to y ±2.85; wall plates r 0.06 at (±2.95, 2.52) to y ±2.72 | TI | 280 |
| 18 | **Verge poles** (both) | r 0.045, under the thatch edge from (±3.24, z 2.36, y ±2.68) to (±0.04, z 4.39, y ±3.00). They never cross above the roof | TI | 224 |
| 19 | **Rafter tips** | 6 per side, r 0.035, tucked against the thatch underside, x 2.90 to 3.22, y evenly spaced from -2.35 to 2.35 | TI | 190 |
| 20 | **Earth pad** | Mitred ring: z +0.05 at the wall, sloping to -0.02 at 0.30 m out | TI | 145 |
| 21 | **Straw tufts** | 30 clusters of 3 solid spikes, 0.04-0.07 long, rooted on the eave nose, pointing out and down | TH | 360 |
| | **Total** | | | **9,504** |

**Thatch section, per slope**
- Five courses of 0.827 m. For course `c`, with `C` = c · 0.827:
  - trough at (C - 0.06, -0.06), below the nose so the step faces out, not down
  - nose at (C - 0.03, +0.01)
  - lip top at (C + 0.05, +0.04)
- This makes steps about 0.10 m thick. Seven thin courses looked like wooden shingles in the prototype.
- Eave: bottom corner (0, -0.30), mid face (-0.01, -0.14), nose (-0.02, +0.01). The lowest edge is at about z 2.35, down to 2.31 with jitter.
- Underside: flat at o = -0.30, with one point at the wall line (x 3.00, z 2.56) and the centre at z 4.45. It covers the wall top.
- Gable ends are cut faces that keep the stepped profile, jittered ±0.03 along Y.

**Thatch jitter (fixed seed)**
- Course lips ±0.028 along the slope and ±0.012 in `o`.
- Eave ±0.04 along the slope, in clumps of 1-2 stations.
- Sag, scaled by s/4.134: +0.02 at the ridge ends, -0.02 at mid-length.

## 5. Materials
Two sheets, each with `albedo`, `normal` (OpenGL +Y) and `orm` (R = AO, G = roughness, B = 0). Each is 2048 px for 4 x 4 m. **U repeats. V is split into bands** with an 8 px margin inside each band edge. No downloads and no scans are used.

### `T_city_thatch_*`: drawn straw

| Band | V (m) | Content | Colour |
|---|---|---|---|
| field_a | 0.00-0.92 | Roof course, stalks along V | #A58A5C to #8A7552, 10% #7F7668, gaps #3E362B |
| field_b | 0.92-1.84 | Same, other seed | same |
| gable | 1.84-3.24 | Straighter upright grass, slightly greyer | #9A8B6C to #857C6A |
| cut | 3.24-3.60 | Packed stem ends: dots, not stripes | #B59A66 to #8C7448 |
| side | 3.60-4.00 | Stalks along U. Not used by this house: on the gable edge it looked like a wooden bargeboard | as field |

`build_textures.py` draws every stalk and stem into a height map and takes the normal map from its slope and the AO from its hollows; counts and sizes are in the script. Stalks are 6-14 mm wide in clumps of about 3.5 cm. Cut stems are 8-12 mm across on a jittered grid, so they stay round.

V runs down the course. Darken V 0.00-0.15 m of each field band by 25%: that end sits under the next course. The step face of every course uses the `cut` band. From the course's lip to its nose the same stalks run on.

### `T_city_timber_*`: drawn wood, bark, rope and earth

| Band | V (m) | Recipe | Colour |
|---|---|---|---|
| 7 boards | 0.00-1.96 (0.28 each) | Grain along U: noise about 1.5/m along and 60/m across, bent by slow noise. Thin cracks. Faint adze facets. No saw lines | 4 brown #7C5A3E to #5E432F, 1 grey-brown #7A6450 to #5D4B3D, 1 grey #75685A to #5A4D42, and the door #A08463 to #7D6347 |
| round | 1.96-2.46 | Softer grain, long drying cracks, stretched facets | #7A5A40 to #5C4230 |
| bark | 2.46-3.02 | Coarse fibres along V (down the slope), torn edges | #6B625A to #4A433C |
| rope | 3.02-3.22 | 10 parallel ropes along U with a whole number of twists per 4 m | #9A8560 to #5A4D3A |
| end grain | 3.22-3.48 | 16 ringed discs, one every 0.25 m in U | #8C7448 to #6A4C35 |
| earth | 3.48-3.84 | Low-contrast noise, few pebbles | #7A6248 |
| soot | 3.84-4.00 | Nearly flat dark; the upper half is near-black, for the window and smoke openings | #2A2420, #0C0A09 |

- Drawn the same way, from noise that repeats along U. The first edge of each board band has a dark painted joint: real gaps are thinner than a pixel beyond 10 m and shimmer, so only about one joint in eight is cut.
- Colours are estimates; tune them in the look test. Grey, damp and moss come from the shader, so bake the middle age.

## 6. UVs and texel density
- One UV map, in metres / 4, written by the script as it builds. No unwrap and no vertex colours. Overlap is intended.
- **Density is 512 px/m, ±15%.** Exempt: rope, straw tufts, the corners of the earth pad, pole ends, soot panels, pole and post wrap direction, and the thatch underside above the wall line, where straw may stretch along its length.

| Part | U | V |
|---|---|---|
| Thatch courses | along Y | down the course; alternate field_a / field_b |
| Eave face, roll ends | along Y | cut band |
| Gable thatch edge | along the slope | cut band |
| Boards | height | one of the six wall-board bands |
| Poles and posts | length | around the round band, seam facing the wall |
| Bark sheets | along Y | down each side |
| Rope parts | around or along the rope | rope band |

- Each course, board and pole gets a random U offset. End discs snap to 0.25 m.

## 7. Shader and variation
**Changed 27 December 2026:** `MAT_city_timber.tres` now uses [city_timber.gdshader](../../../shaders/city_timber.gdshader) with eight wood looks (`T_wood_looks.png`, see [CITY](../../CITY.md)); only the thatch and reed still use `city_surface.gdshader`.

The first version: one shader, `shaders/city_surface.gdshader`, for both materials. This code compiled in 4.7.2, and 40 copies of the prototype drew in 3 draw calls on the RTX 3050. Textures, shadows and frame time were not part of that test.

The code is in [city_surface.gdshader](../../../shaders/city_surface.gdshader). Thatch has `moss_amount` 0.8. Timber has `eave_shade` 0.35 and `board_bands` 6, which swaps the six wall-board bands per house so the grey boards land in different places.

- **Each house differs** in brightness, greyness, moss and texture position, all from its world position. No placed copy needs editing. Older (greyer) houses also get more moss.
- Moss favours world north-west, taking -Z as north. The city's roofs face roughly ±X, so a due-north direction would barely touch them.
- **One mesh per kind of house**: this one and its three [variations](HOUSE_SMALL_VARIANTS_PLAN.md). Never use negative scale or per-house materials; both break batching.

## 8. Files and build order
1. Add `source_art/env/city_house_small/_cache/` to `.gitignore`.
2. `source_art/env/city_house_small/scripts/build_house.py`: geometry, UVs, checks, previews, the `.blend` and the glb.
3. Clay renders at 2, 4, 10 and 30 m, looking up under the eave and from a 2.2 m rooftop, beside a 1.70 m figure. Fix the shape before any texture work.
4. `source_art/env/city_house_small/scripts/build_textures.py`: writes six PNGs to `assets/env/city_house_small/`. View each as a 2 x 1 repeat.
5. Godot integration (section 9), then the look test.

**Script rules**
- Run both through the existing `source_art/characters/guardian/scripts/blender_run.py`.
- The house scripts stand alone: gkit has no UVs, and its preview camera cannot look up or down.
- Write one `loft(rings, uv_fn, mat)` that makes every part.
- Triangulate, mark edges sharper than 40° as sharp (80° on poles and sticks, so they shade round), add weighted normals, then export with the prop call in `export_wip.py`.

## 9. Godot integration
- **Export** `assets/env/city_house_small/SM_city_house_small.glb`: one mesh, two surfaces, tangents on, no images, materials named `city_thatch` and `city_timber`.
- **Link materials** in the `.glb.import` file: under `_subresources` → `materials` → each name, set `use_external/enabled` to true and `use_external/path` to the matching `.tres`. This worked from a headless import in the prototype.
- **Texture imports:** compress mode 2, high quality, mipmaps on, `detect_3d` off. Normals: `normal_map=1`. ORM: `roughness/mode=3` with `src_normal` set. Reimport, then commit the `.import` files.
- **Scene:** in `house_small.tscn`, delete `GreyboxMesh` with its children and add the glb instance as `Model`, with no transform. Keep the root, its UID and both collision nodes.
- **Collision: unchanged.** `WallsShape` stays a 6 x 2.6 x 5 BoxShape3D and `RoofShape` stays as it is. No navmesh rebake.
- **LODs:** Godot's automatic ones. The timber's only start beyond about 370 m because its parts are small and separate, so in the district it always draws in full. If frame time needs it, split the smallest timber parts into a second mesh with a visibility range. No visibility ranges and no occluders.
- **Docs:** update the building note in `docs/CITY.md` to say `house_small` is finished and P-built.

**Accepted small mismatches**
- The collision ledge sticks out up to 0.20 m past the thatch at the eave corners.
- The camera can dip about 5 cm into the outer 9 cm of eave thatch.
- Her feet sink about 6 cm into the ridge bark.
- The door is 1.66 m tall and the eave hangs to about 2.3 m, below the 2.4 m passage metric. Nobody walks through either. **Open request to Humaira:** `ART_SPEC.md` locks that metric, so this exemption needs their agreement.
- The origin is bottom centre, as in the greybox, not a grid corner. Same open request.

## 10. Acceptance checks

**`build_house.py` exits 1 on any failure**
1. Total is 10,000 triangles or fewer, with exactly one mesh, two materials and no n-gons.
2. Every part has no loose or non-manifold elements and no inward-facing islands.
3. Bounds: |x| ≤ 3.60, |y| ≤ 3.22, z from -0.12 to 5.00.
4. Between z 0.05 and 2.15, nothing is more than 0.10 m outside the 6 x 5 m wall box.
5. The lowest thatch-shell point is at z 2.28 or higher.
6. Vertical rays on a 0.25 m grid over the roof (|y| ≤ 2.75, ridge bark excluded): 90% of hits are within 0.07 m of the collision slope, and all are within 0.12 m.
7. The thatch is at least 0.60 m longer at the ridge than at the eaves.
8. Every UV stays inside its band in V. Density is printed for review, not enforced.

**`build_textures.py` exits 1 on any failure**

9. The mean difference between the first and last pixel columns is no more than 1.5 times that of two neighbouring columns, for all six maps.
10. Mean sRGB luminance (0-1): field bands 0.44-0.56, board bands 0.32-0.42, and at least 0.10 apart. The ORM blue channel is 0.

**Godot, automated.** Add one function to `tests/smoke/city_common_smoke_test.gd` for checks 11 and 12.

11. Each kind of small house has one model mesh with two surfaces. Each uses a ShaderMaterial with all three textures set, and each has at least one LOD in `RenderingServer.mesh_get_surface()`. This query works headless.
12. `WallsShape` is still a 6 x 2.6 x 5 box, and all 40 small-house spots are filled.
13. (Run `--import` first after a pull: `--script` never imports.) The whole city smoke test passes, including the street, rooftop and river walks, with no engine errors.

**Godot, windowed on the RTX 3050 Laptop, 1080p, filter on**

14. 40 copies in view of a test camera take 8 main-pass draw calls or fewer.
15. A CityCommon street corner with the new houses stays at or under 16.6 ms per frame, and adds no more than 1.5 ms over the greybox.

**By eye, still and moving, with screenshots for Kiran**

16. At 30 m, someone who has not seen it calls it an old Japanese house, and roof and walls are clearly separate.
17. At 10 and 20 m, the courses read as thatch, not shingles, and the straw does not shimmer.
18. At 2 m in a lane and looking up under the eave, there are no holes, stretched straw or floating lashings.
19. From a 2.2 m rooftop, a row of five houses does not look cloned.
20. Standing on the thatch, her feet look planted.

**If a check fails:** for shimmer, lower `normal_strength` first. For frame time, shorten the sun's 120 m shadow distance first, then see the LOD note in section 9.

## 11. Out of scope
- Interior, opening door, smoke effect, lantern light.
- Clutter props (jars, baskets, firewood), which would be separate meshes later.
- Other buildings. They may reference these materials and this shader, but each needs its own ownership exception before P builds it.
- A steeper roof. It would change collision and could open new rooftop routes.
- Occlusion culling, project rendering settings, lightmaps, level lighting.

---
## 12. Measured cost (2026-12-16)
RTX 3050 Laptop, 1920 x 1080 internal resolution (1280 x 720 window at 1.5 scale), painterly filter on, no guardians. GPU ms, median, switching between versions every 20 frames. Two passes: the GPU was hot (88-89 °C) and power-limited to about 600-1,100 MHz, and the first pass ran slower.

| View | Greybox | House | Added |
|---|---|---|---|
| Arrival | 5.9 / 5.4 | 6.6 / 5.9 | 0.6 / 0.5 |
| Ring street | 7.8 / 5.3 | 9.0 / 5.8 | 1.2 / 0.5 |
| High roof | 10.3 / 6.6 | 11.1 / 7.0 | 0.8 / 0.4 |
| Overhead view of the district | 8.7 / 5.8 | 9.8 / 6.4 | 1.1 / 0.6 |
| House filling the view | 7.8 / 5.3 | 10.4 / 6.5 | 2.6 / 1.2 |

- **Check 14 passes:** all the visible copies together add 3 main-pass draw calls.
- **Check 15 passes on the street**, in both passes. A house filling the view went over the 1.5 ms allowance in the slower pass only. Every view stays under 16.6 ms of GPU time.
- Shadows are only 0.1-0.4 ms of it, so splitting the timber for LODs is not worth doing.
