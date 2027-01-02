# Common ring: compact, rundown, busy, overgrown (design and progress)

Owner: P. Approved by Kiran on 2026-12-27. Humaira hasn't been asked: every piece here is a stand-in Humaira can replace, and
the final light is Humaira's. The street plan itself is the table in `scenes/world/city/_build/layout_common.gd`.

**What Kiran decided:** six wells, one per part; P builds every building that was a plain box, in `scenes/world/city/`;
townspeople last (15 walking, 10 in place); three lights to switch between (golden evening, grey after rain, morning mist).
"We are not just looking for accuracy, we are looking to make something beautiful and interesting to look at."

## Progress
| Step | State |
|---|---|
| 0 Branch and baseline | done |
| 1 Three lights | done; **L** switches them |
| 2 Tighter streets | done; both city tests pass on it |
| 3 Market corner | built, waiting for Kiran's look. Worst view 11.25 ms and 1,082 draw calls at 1080p on the RTX 3050 laptop (before this work: 11.91 ms, 880). Over the 8.5 ms planned, which was set from lower, older readings |
| 4 The river | built, waiting for Kiran's look. Both bridges, the vine bridge, roof planks, ramps, landings, water gates and fence, four houses on posts, the boat well and the dyers' well, moving water. Worst view 11.8 ms and 1,306 draw calls (street bridge), over the 1,150 planned. Cutting shadow distance to 55 m saved 260 draw calls but no time, so draw calls are not what costs the time |
| 5 The other boxes | built, waiting for Kiran's look. Four trade workshops and the shared one, firing mound, closed gate, one-way gate, save shrine, old-giant well, stronghold and far rings. Worst view 12.0 ms and 1,663 draw calls (street bridge); 11.9 ms before the step |
| 6 Overgrown and falling apart | built, waiting for Kiran's look. Gourd-tent and pot-tree wells, ten new plant pieces, five damage pieces, two houses under kudzu and a half-fallen one, 40 heaps. All smoke and unit tests pass. Worst view 12.6 to 13.5 ms on a hot laptop (87 °C), 10.2 ms on a cool one the evening before; 2,106 draw calls. Hiding this step's plants and heaps changes the time by less than the readings vary, so the overrun lies elsewhere: find it before the people go in |
| 7 Movement | built, waiting for Kiran's look. 15 lines of washing, harvest, yellow cloth, mats and straw rope from roof to roof, two of them long ones over the ring street; 19 smoke columns, the thick one from the firing mound; 16 hens and 4 cocks that peck, scratch and stroll; two sleeping dogs that breathe. All smoke and unit tests pass. Worst view 12.5 ms (laptop at 72 to 79 °C), no slower than after step 6 |
| 8 People | designed, nothing built: [TOWNSPEOPLE_ROUND1](TOWNSPEOPLE_ROUND1.md), [SPECIAL_HOMES](SPECIAL_HOMES.md), [GANG](GANG.md) (2027-01-02). Waiting for Kiran's look. The homes come before the people, butcher first |
| 9 Finish | |

- **Between steps 4 and 5, asked for by Kiran (27 December 2026): floating plants, wood and homes.**
  - Every plant is now planted by its roots on the surface you see, not only by its middle (`scripts/world/roots.gd`). Both city tests check every root.
  - The timber has eight looks: brown, silver, pitch, mended, smoked, mossy, daubed, lichen. `wood_looks.py` paints them; `LOOKS` in `layout_common.gd` says which building wears which. Reed walls have four tints, chosen by where the house stands.
  - 212 household pieces (`dress_*.py`) make homes of 57 houses and mark the storehouses: `homes.gd` says who lives where. They replace the old roof weeds. Looks only, no collision.

- **After step 7: what costs the frame time (28 December 2026).** Each part was switched off in turn, and the engine's `--gpu-profile` timed each pass.
  - The laptop's own heat explains most of the swing between readings: at 87 °C its graphics chip drops from about 1,900 to 1,460 MHz within seconds. `town_probe.gd` now prints clock and heat; compare only lines with about the same clock.
  - The paint filter was the largest single pass: 2.0 to 2.9 ms. It is now about 0.9 ms with the same picture (largest difference under a thousandth): most of its multiplications were by zero, and radius 2 now has its own path.
  - Worst view now: 7.7 ms at 1,462 MHz and 87 °C (street bridge; 9.3 ms before at about the same clock). That is inside the 8.5 ms planned, with 3.3 ms left for people up to the 11 ms planned.
  - What remains there: surfaces 2.2 ms, shadows about 2.5 ms in all, depth 0.7 ms. Untouched, because they would change the look: two shadow steps instead of four (0.5 to 0.7 ms), softer half-size shadows (0.5 to 0.6 ms), no plant shadows (0.5 to 1.0 ms), drawing at 71% of the resolution each way (about 2 ms with the old filter).

- **Wind and weather (29 December 2026, asked for by Kiran).** Both city rings.
  - One wind for everything, `scripts/world/wind.gd` (autoload `Wind`): gusts travel over the land, so grass, leaves, washing and smoke answer one after another. It veers and swells slowly. Zone 01 and the sandbox get the calm breeze.
  - `scripts/world/city_weather.gd`: rain that slants with the wind, splashes, dripping eaves, rings on water, blown leaves, drifting clouds. Showers rise and ease every 80 seconds. Rain stops at roofs, and the ground under them stays dry, by a height map made with rays in the level's first second or so.
  - **L** now drifts to the next light in 14 seconds instead of jumping. The ground soaks in 15 seconds and dries in 75. The sun sets before it rises somewhere else.
  - Each light's file in `data/world/` has its own `rain`, `wind`, `gusts` and `cloud_cover`.
  - Cost: none that could be measured (slowest views 6.6 ms dry, 6.3 ms in the rain, at about 1,700 to 1,800 MHz).

- **Night (29 December 2026, asked for by Kiran).** About 9 pm, both city rings. **L** and the probe's `mood=` now go 0 evening, 1 night, 2 morning mist, 3 rain.
  - `shaders/city_sky.gdshader`: a moon three days before full that casts the shadows, stars that twinkle, a faint Milky Way.
  - `scripts/world/city_windows.gd`: windows glow in four of five homes with a small lamp in front; torches on the stronghold; lights in the far streets. The three empty houses stay dark. Hens and birds go to roost.
  - Each light's file has its own `night`, `moon` and `windows`; windows also glow a little in the other three lights.
  - Cost: none that could be measured (slowest view 6.3 ms, evening 6.5 ms).

- **Walls by trade (2 January 2027, asked for by Kiran: "too much wood").** Fieldstone, cobbles in clay, clay plaster and woven reed, alone or as a foot under something else. Which home gets what: [SPECIAL_HOMES](SPECIAL_HOMES.md), section 2.
  - `wall_looks.py` paints the four sheets; `MATS` in `layout_common.gd` says which building wears which; `shaders/wall_looks.gdshaderinc` lays them over the wall boards and grass panels of the models that are there. No new models and no extra draw calls.
  - A smith at the market's mouth (`E_HouseLong_04`) with a forge outside (`mess_forge`). Market stalls, tower, palisades and houses on posts stay timber.

- **Cramped corner, a trial (29 December 2026, for Kiran to judge).** Kiran wants the feeling of the village in Sekiro's opening: cramped, poor, unkept. Built at the market's mouth only (East, u 1 to 17, r 136 to 158); the feeling, not its layouts or models.
  - `scenes/world/city/_build/squeeze.py` builds a roof thrown across the side way, five lofts on the thatch, two patched porches, a shed in a crack, roof racks and torn mats under eaves; `damage.py` a slumped roof. Their collision is written by hand in the `.tscn` of the same name.
  - The street there is 4.2 m wide instead of 6.2, the side way 4.1 instead of 5.4. The lofts hang above 3.3 m.
  - Views in the probe: `mouth`, `passage`, `mouth_back`.
- **Cramped, the whole ring (29 December 2026, after Kiran's "yes, keep going").**
  - **Wood and straw weather:** rain streaks, rising damp and rotten patches in `city_timber.gdshader` and `city_surface.gdshader`, by one number, `grime` (0.85; the three better-off houses 0.5). The Outer ring's houses share these materials and get it too.
  - **Ground:** paths are wetter in the middle, and potholes with standing water lie along the guard loops, the market street and the rows' cut-through (`paint_ground.gd`, Common ring only).
  - **Rooms on stilts** (`stack_small`, `stack_small_b`, `stack_big` in `squeeze.py`): 20 of them through the roofs of sheds and lean-tos. These did the most: the sheds are 2 m high, so she used to look over them.
  - **Also new:** 12 lofts, 4 roofs across gaps, 2 porches, 8 sheds in cracks, 7 more sheds and lean-tos in ways that were too wide; more clutter and weeds, torn mats on ten more houses.
  - **Left open on purpose:** the river mouth, the shrine's square and the workshop yard. Fights need room.
  - **None near the shut yard.** A sprinting jump off a 4.7 m roof carries 8.4 m before it drops below the top of a 3 m fence. The city test measures it for every loft and room.
  - **Review found and fixed:** a backyard at E -30, 157 she could drop into but not leave (older than this work; a crate now stands there), porches she could not step onto, a shed that squeezed the rows' cut-through to 1.2 m, smeared grain on half the boards.
  - **Speed at 1080p:** slowest view 7.5 ms in the evening, 7.7 ms at night (limit 8.5).

## Choices made without asking
- Cramped ring: the Outer ring's houses get the same dirt, because the materials are shared.
- She can run over nearly all the roofs: in a town this tight they join up. The shut gate stays shut.
- The market has five long houses and eight stalls, and its tower stands 2 m further left, to keep the stronghold in view.
- The shrine gate turns from bright red to weathered wood, in every level.
- One half-fallen house and two empty ones, in the far west corner and behind the rows.
- The three kinds of shed got their models with the market instead of in step 5: grey boxes spoiled every view.
- Three tiny gaps she could fall into got a crate that fills them, a fourth got firewood steps (W 33.4, 127.2).
- Small wares are not drawn beyond 40 m and cast no shadow.
- The river wells have no mud ring and the dyers' well no red stain: both looked like stiff slabs, and the painted ground is already worn there.
- Far-away plants cast no shadow. The river's leaves are duller than first built.
- The market well's model still has the old mud ring: committed models are locked, so `pieces.py well_market` must be rerun after taking the lock.
- She walks through the thin legs of the river ramps and most props beside the wells; the landings' legs are solid.
- Step 5: the weathered shrine and the new one-way gate show in every level; the closed gate, the plain workshop and the new skyline also show in the Outer ring.
- Step 6: roof grass, turf ridges, roof patches and wall props already existed from the homes round and were used again.
- Step 6: 40 heaps instead of about 60, because each has to leave about 2 m of lane and stay out of its neighbours. Five vine poles instead of nine: only where both ends rest on a roof. Vines, heaps and flowers are placed by rule in `place_common.gd`; wells, houses and gourd shelves in `layout_common.gd`.
- Step 6: leaves within 2.6 m of the camera thin out in fine dots (`foliage.gdshader`, every level), or vines would hide her. It costs no measurable time.
- Step 6: the two side houses that stood empty are lived in again, so there are three dead houses, none on the ring street.
- Step 6, invented: the cloth streamer on the gourd tent, the scarecrow, the stolen door used as a wall patch, how the house fell. The kudzu's flowers use the bush clover picture.
- Step 7: lines, smoke, hens and dogs are placed by rule in `place_common.gd` (`LINES`, `FLOCKS`, `DOGS`, `_lines`, `_smoke`, `_fowl`, `_dogs`). A line hangs only where both ends meet a roof, never through the watch tower or across the guarded views of the stronghold. Every house with a smoke hole smokes. Models: `animals.py` and `lines.py`.
- Step 7: 20 fowl instead of a dozen, in four flocks on open ground. A dozen in this large a ring were hardly ever seen. The sway of `land_smoke.gdshader` was already scaled with the column. No crows: they were in the study, not in the plan.
- Step 7, invented: the birds' and dogs' colours and habits (no haniwa was measured), the straw mat under the curled dog, the dyed and patched washing. The hens' joints are written twice, in `animals.py` and `town_hen.gdshader`: change both.
- **Found, not fixed:** plant models with several materials made before step 6 lose the vertex colours of all but the first (no shade, full sway). The cause is `export()` in `scenery/_build/kit.py`; `climbers.py` works around it. Fixing the old ones means unlocking and rebuilding them, and changes how existing trees look.
- Goods on the workshop decks have no collision, so they never block the rooftop route. The firing mound glows faintly in three cracks. No drying rail: a bar on two posts reads as a shrine gate.
- The distant city has 70 triangles left under its limit of 60,000. Its tree positions are copied by hand into `backdrop.py`: change them there when `place_common.gd` moves the "Outside" trees.
- At her own height only the cloth on the weaver's loom is red. The shrine has a modelled fire and a small warm light. The one-way gate's door stays hanging once lifted, and its posts are solid.
- Also invented: the jars on poles, the red sail, the tray post, the mask under the water, the goose on its pole, the gate's stone weights, and the exact shape of the stronghold and its banners.
- Invented, not dug up: a well pole this early, yellow cloth, a bridge made of a living tree, straw caps over smoke holes, propped window flaps, pitch on house walls.

The four studies below are the source for sizes. Where they differ from the street plan or the table above, the plan wins.
- Cramped corner: three of the market's long houses turned 2 to 3 degrees, four of its households are poorer people now, and weeds stand thicker in the whole market.
- Night: the moon is four times its real size, the sky brighter than real, so she can see to fight.
- Weather: the grey light "after rain" now rains, in showers. The weather never changes by itself, only with L. The wind moves things you see; it does not push her, enemies or loose objects.

# Study 1: art direction

Starred (*) claims come from my rough layout model, not the game. Spots are where she stands; north is 0°, east 90°.

**One idea:** every street aims at something she can't reach: stronghold north, holy mountain east, sunset over the twin peaks west. Hide them in between. East half gold, West half blue.

## A. Rules
1. **Compose the strip above her head.** The horizon sits 31% down and she fills 46–73% of the height. Put interest 0.4–6 m high at 10 m; keep the ground calm.
2. **Widths and sight.** Lanes 3 m, streets 5–6 m (the ring street is 11), one 10–12 m court per part. See 12–18 m before a turn in lanes, 25–35 m in streets, 60 m once per part. The stronghold shows from 20 of 25 street spots today*; choose about seven.
3. **Overhead.** One crossing every 10–12 m in streets, 6–8 m in lanes, 3–4.5 m high (the lens is at 2.5), at most two per view. Tie them roof to roof; a bar across two posts reads as a shrine gate.
4. **Light against dark.** 60% shade, 30% gold, 10% brightest. Dark near edge, lit middle, pale distance. Walking inward, the left is dark and the right lit: goods, people and wells go right, the left stays plain.
5. **Colour.** One accent per part, under 5% of the picture. Madder red is hers: keep other red above head height. Blue-grey and undyed cloth belong to guards and officials.
6. **Rest.** Flat colour fills 57–87% of the arrival frames (sky left out) but 23–44% of the shrine's. Aim for 60%: add to the market, calm the shrine's grass. Heaps within 1 m of a wall, one per 6–8 m, in three sizes. One focal point per view.
7. **Broken rows.** Never three equal ridges together; mix 2.4, 4.8, 6.2 and 8.5 m. Turn houses 3–10°, step fronts 0.5–1.2 m, change something every 4 m.
8. **Brush size.** The filter swallows anything thinner than a hundredth of its distance (15 cm at 15 m). Weeds in big tufts, on ridges and wall feet.

## B. Six parts
With 8.5 m tops, every rooftop spot sees five or six of the markers*.
- **Market, the busy street.** Straw, smoke-brown; accent madder red. Remember: red cloth burning above a blue street. Moves: cloth, dust, crowd. Well E(6.5,117): the market tower, steep roof, two curls.
- **Shrine Square, the quiet room.** Deep green, silver-grey; accent white river pebbles. Remember: the sun caught inside the old tree. Moves: leaves, roosting starlings. Well E(−15,101): the tree's round crown, grown to 10 m.
- **The Rows, the green maze.** Moss, brown thatch; accent pale green gourds. Remember: a tunnel of vines from roof to roof. Moves: gourds, hens, gable smoke. Well E(−14,137): a sweep's long slanting pole, dipping.
- **River Row, decks over dark water.** Silver wood, reed; accent yellow cloth. Remember: porches on posts over the trench. Moves: wet cloth, reeds, an egret. Well W(6,125.5): three tall drying poles with narrow cloths.
- **West Bank, the makers' upper floor.** Old grey wood; accent fresh pink cedar. Remember: walking among drying goods above the lanes. Moves: mats, shavings, one red cloth marking the way up. Well W(−17,121): a carved bird turning on a pole.
- **Workshop Yard, the ember yard.** Ash, clay; accent ember orange. Remember: rows of pots in the last light. Moves: smoke, sparks. Well W(12,105): one thick pale smoke column, a glow at night.

The Rows' and West Bank's wells stay in evening shade*: give them a lamp. Let the shrine's red gate weather to grey.

## C. Eight views
Every subject has a clear line of sight*.
1. **Gate, E(10,153), facing 345°.** Light from the left. Near: dark awning. Middle: a gold bar across the street. Focal: stronghold above her head, tower left of it. Build: tower at E(0.5,116) (at the planned 2.5 its roof touches the stronghold's*); red cloth at u 11–15, over 2.5 m up; two west long houses, not three, with r 139–143.5 open, or r 134–146 gets no sun*.
2. **Ring street, E(20,121), facing 258°.** Against the sun. Near: dark eave, puddle. Middle: people in silhouette. Focal: the tower, black beside the sun. Far: twin peaks. Build: tower; narrow the street from its south side, keeping r 115–121 open.
3. **Shrine, E(−9,107), facing 256°.** Against the sun. Near: storehouse eave. Middle: shrine left, well right. Focal: the sun inside the crown. Far: gold haze. Build: fuller tree with see-through leaves, pebbles.
4. **The Rows, E(−10.5,150), facing 349°.** Near: roofs leaning in, left black, right gold. Middle: vines, the sweep's pole crossing the lane. Focal: the stronghold alone in the slot. Build: vine poles, lean-tos, grassy ridges, a well court replacing the house at E(−15,137).
5. **South bridge, W(−7,120), facing 105°.** Sun behind her. Near: weeds, her long shadow. Middle: the bridge; tree and tower left, yellow cloths right. Focal: the holy mountain right above it, last thing lit. Build: finished bridge, River Row decks, end roofs under 5.5 m.
6. **All three crossings, yard roof W(8,95.5), facing 232°.** Against the sun. Near: the plank crossing, lower right. Middle: north bridge right of centre, south bridge left, its last third behind the yard fence. Focal: the sun over the crossing. Far: red cloth, twin peaks. Build: both bridges, trestles, markers.
7. **River bed, W(0,140), facing 15°.** Near: black willow, upper left. Middle: dark water, south bridge, one gold front right (r 127–130). Focal: the stronghold above the bridge, which hides the other crossings. Build: posts, decks, reeds.
8. **Yard, W(3,100), facing 108°.** Sun behind her. Near: bridge rail. Middle: pots on the roof left, smoking mound right. Focal: holy mountain behind the shrine tree. Build: mound, well, pots.

## D. Golden evening
- **Sun:** 15° high, bearing 258° (light rotation −15, −78, 0). Today's (−36, −30, 0) stands behind her as she walks in, so everything looks flat. Above 20° the sun leaves the frame.
- **Colour:** sun 3500 K (#FFC08C), sky light #C9DAFF, lit to shade 4:1.
- **Haze:** 10% at 25 m, 25% at 70 m (fog density 0.004); peach towards the sun, violet-grey away. The land outside ignores fog: change the two sky colours in `D:/Bleach-Inspired Game/shaders/land_haze.gdshaderinc` too, or the mountains stay midday grey.
- **Lamps:** keep five, ember orange, 4–5 m pools, on the dark side. One doorway in four glows. At night they carry the picture.
- **Keep dark:** under storehouses and decks, the trench, left walls, fences (warm brown, not today's black).
- **Narrow lanes:** a house throws an 18 m shadow. A 3 m lane running inward is blue wall to wall; only thatch above 3.2 m is gold. East cross lanes run along the light and turn gold, so walking inward beats dark, gold, dark every 8 m; West ones catch it on one wall. Sunlit ground in the market street drops from 80% to 18%*. Leave gaps on purpose: a sunlit well needs 14–18 m clear to its west-south-west.

## E. First three changes
1. **Turn the sun, sky and haze.** One light, a few colours, no models.
2. **Move what exists.** Pull houses into the ring street, turn and step them, open the market gap, rerun the ground and planting commands.
3. **Hang the overhead layer, let roofs smoke.** Existing hop, gourd and smoke pieces plus one dyed-cloth kit, no collision.

**Not checked:** the running game, the filter, frame rate, guard loops after packing, ground relief, whether lean-tos open a way round the shut gate. Light and colour are Humaira's decision. Sweep, pebbles and yellow cloth are inventions; bird poles have Yayoi finds, per search summaries. Some searches named published designers, against the brief; the fetch tool cached one PDF on disk.

Sources: [FromSoftware talk](https://www.4gamer.net/games/463/G046388/20211130134/), [Tsushima](https://www.espn.com/esports/story/_/id/29524519/how-made-world-ghost-tsushima), [street widths](https://ashihara.jp/da/html/lect0102ea.htm), [composition](https://www.gamedeveloper.com/design/composition-in-level-design), [bird poles](https://www.pref.tottori.lg.jp/secure/1233485/14katasiro.pdf)

# Study 2: overgrowth and decay

Today plants touch 9–24% of each part's open ground (my count from the scene file), but plants above knee height only 1.5–7%. One fence run in nine has a vine; no roof has anything. The 63 pitched roofs make about 3,200 m², against 5,700 m² of open ground. So send the green up, not out.

## A. Overgrown in five rules

1. **Feet draw the picture.** Bare earth only where people pass daily: a 3–4 m track in the 11 m ring street, 1.2 m lanes, 1.25 m either side of doors, 2 m round wells, stall fronts. From any wall, weeds step down within 1.5 m: chest-high, knee-high, ankle-high.
2. **Green climbs:** wall foot, fence, eave, lower roof, ridge. A surveyed 35-year-old thatch had up to 57% moss and 18% grass on its shady slope, 43% and 6% on the sunny one. Here west slopes are the green ones, as in the house shader. Of the 63 roofs: strong moss on a third, grass on a third, turf ridge on a quarter, vine over the eave on a fifth, three swallowed whole. Keep one in six freshly mended in pale straw, or the green won't show.
3. **Autumn, going over.** 60% tired olive, 25% straw and brown, 10% red-brown stems, 5% flowers and fruit. One vine in four yellowing.
4. **One flower colour per place.** Pink in ditches, violet at wall feet and eaves, white gourd flowers at homes, red only in quiet corners. Patches of 1–3 m, one per view.
5. **Someone lives here.** Plants never block doors, guard loops or test routes, and take at most a third of a lane. On the main street half of every wall stays visible. Over walked routes, growth stays above y 3.1 (the lens is at 2.54 and plants don't stop it).

| Part | Cover, now → goal | Above knee | Picture to remember |
|---|---|---|---|
| Market | 9 → 15% | 2 → 4% | Hop pouring over the long houses' back eaves, fronts clean |
| Shrine square | 11 → 30% | 1.5 → 8% | Ferny well under the hackberry, red lilies at the bank |
| Rows | 24 → 45% | 6 → 18% | A house swallowed by kudzu |
| River row | 22 → 40% | 6.5 → 15% | Pink ditch beside a gourd shelf |
| West bank | 19 → 45% | 7 → 18% | Roofs tied together by vine poles |
| Yard | 10 → 20% | 4 → 6% | The shut fence buried in hop, decks clean |

## B. New plants, ranked by effect

Metres; triangles near/far.

| # | Piece | Triangles | Sits on | Copies | Evidence, ours |
|---|---|---|---|---|---|
| 1 | Eave vine (hop): 3.2 wide, wall foot to eave, 1.6 up the slope | 1,400/180 | Side walls, back corners; at most 0.4 past the eave | 16 | Hop: best proven. On roofs: ours |
| 2 | Roof grass on moss: 2.2×1.6, 0.15–0.45 high | 900/120 | Eave to mid-slope | 60, in threes | Surveyed roof |
| 3 | Turf ridge: 3.0×0.5×0.45, grass, lilies, asters | 800/110 | Along the ridge | 30 | Seen in the 1800s; this early: ours |
| 4 | Fence cloak (hop): 4.4×3.3×0.6, spilling over, plus a thin end piece | 1,200/150 | 3 m fences, runs of 3–5, then a gap | 26 | 11th-century novel; amount: ours |
| 5 | Ditch buckwheat, pink-white: 1.8×1.1×0.5 | 700/90 | 60% of the 190 m of ditch | 70 | Native, flowers July–October |
| 6 | House cloak (kudzu): 7.6×7.2×5.3 | 6,000/800 | Dead houses | 3 | One early find; amount: ours |
| 7 | Gourd shelf: poles 2.6×1.8×2.2, hanging gourds, mat below | 1,800/250 | Side or back walls | 7 | Gourds at Kuroimine; shelf from a 1600s painting |
| 8 | Vine pole: 5.0 long, across two facing roofs at y 3.45 | 900/120 | The 2 m eave gap; lowest leaf y 3.15 | 9 | Ours |
| 9 | Wild aster, dayflower, purple spikes: 1.4×0.8×0.5 | 500/60 | Wall feet, eaves | 45 | All on the surveyed roof |
| 10 | Red spider lily: 2.5×1.2×0.5, 30 bare stems | 900/100 | Shrine bank, one dead house | 6, in two drifts | Arrival disputed |

**Spider lily: yes, two drifts only.** Nothing else gives that shock of red on bare stems, it flowers in mid-September, and folklore calls it a death flower. It probably came in prehistory, perhaps with rice; the first written record is 1484. Keep it off the gate–market–first-roof line, where red means cloth.

Total: about 250,000 near triangles, 7% on top of today's 3.8 million. All need a far mesh, or the skyline pops at 45 m. Build flat, then tilt 32° (small house), 36° (long house), 39° (storehouse). 5 and 9 use two of the three free leaf cells. Let board tops show on shut fences: vines look climbable, and an invisible wall stops her. Wells need nothing new: existing `fern` and `knotweed`; market well trodden bare, Rows well nearly lost. Free first test: tilt existing `short_grass` onto eaves.

## C. How a house runs down

Free first: turn houses 2–6° and lean them up to 2° (the 0.11 m skirt should hide it). In `D:\Bleach-Inspired Game\shaders\city_surface.gdshader`, start moss at the eave and give boards a green foot 0.4 m high.

| State | Size, triangles | Kind | Copies |
|---|---|---|---|
| 1 Wall props | 2–3 poles, 2.6 long, feet 1.0 out; 150 | Add-on | 8 |
| 2 Roof patch | Bark 1.8×1.4 under poles and stones (dark: pale planks mean "stand here"), pale straw 1.6×1.2, or mat 1.2×0.9; 250 | Add-on, 5 cm above thatch | 24 |
| 3 Worn ridge | Ends padded up 0.25, torn 1.4 middle, bare poles: reads as a sag; 500 | Add-on | 6 |
| 4 Hole | Dark dish 1.4×1.1, ragged rim, three rafters; 450 | Add-on, 8 m from the rooftop route | 3 |
| 5 Missing boards | Dark slot 0.4×1.5, loose board leaning, mat inside; 100 | Add-on | 12 |
| 6 Lean-to | 3.0×2.4×2.1; 1,500 | New look for the grey box `D:\Bleach-Inspired Game\scenes\world\city\shack_lean.tscn`; solid | 5 |
| 7 Dead house | `house_small_old`, hole, kudzu cloak, chest-high weeds, no smoke | Add-ons | 2: E(-33,153), W(-11,153) |
| 8 Half-fallen house | 8.0×6.5, one gable standing 3.6, roof on the ground; 6,000 | **New model, needs Kiran's yes** | 1: W(-29,153) |

Add-ons can't lower a ridge; a truly sagging house is a new model too.

Each house gets one roof mark, one wall mark and at most one climber, never its neighbour's: 4 kinds × 5 roofs × 4 walls = 80 looks. Give damage a cause: the dead house's missing boards are the patch next door. Families short on dues are moved a ring out, which explains empty houses.

## D. Small mess

**What:** jar, basket and mat by the door. Firewood, ash and rubbish along the door wall, within 5–8 m. Broken pots, husks and old mats in back lanes. A 1.5 m heap of black old thatch under each new patch; fresh reed bundles beside one in three. Straw caught behind ditch planks.

**Grouping:** hand-make 12 small groups and place about 60 from a hand-written list: Market 14, Rows 14, West bank 12, River row 10, Yard 6, Shrine square 4. Each has one cause (door, post, corner, tree), one big thing touching the wall (0.8–1.2 m), 2–3 middle and 6–12 small ones, stretched 3×0.8 m along the wall. Drop a random third each time. Uneven gaps, 3–9 m. One house in five swept clean, one in five a disgrace. No single dots: today's evenly spaced bushes look scripted.

**Solid:** firewood, big jars, thatch heaps, lean-tos, shelf posts. Keep them 1.5 m from guard loops and test routes, leave 2 m of each lane, and stay under 0.9 m high near eaves (she jumps 1.28 m, the lowest eave is 2.31). **Not solid:** litter, mats, baskets, boards, plants. Chest-high plants look like hiding places, but nothing hides her yet.

## E. Leave out

- More than three dead houses, or any on the ring street
- Open holes in lived-in roofs, vines over used doors
- Rubble, charred walls, bare dead trees, all-grey colour
- Every roof green, every fence kudzu
- Gourds sprawling over thatch (a Korean picture), iris ridges (a Chinese plant)
- Ivy, wisteria, red maples

## F. Sources

- Plants counted on a real thatch: https://nh.kanagawa-museum.jp/assets/icp/contents/1600216029355/simple/Bull13_129-142_oizuru.pdf
- Ridges wear first (British): https://thatchinginfo.com/maintaining-a-thatched-roof/
- Planted ridges, 1800s: https://hanamoriyashiki.blogspot.com/2019/10
- 11th-century novel, vines shutting gates: https://ja.wikisource.org/wiki/%E6%BA%90%E6%B0%8F%E7%89%A9%E8%AA%9E/%E8%93%AC%E7%94%9F
- Gourd flowers on poor people's fences: https://intojapanwaraku.com/culture/224835/
- Gourd shelf painting: https://serai.jp/shop/1097282
- Kuroimine paths, fences, gourds: https://online.bunka.go.jp/heritages/detail/216059
- Kudzu-covered houses: https://gigazine.net/gsc_news/en/20080422_kudzu_house
- Ditch buckwheat: https://botanic.jp/plants-ma/mizoso.htm
- Spider lily: https://ja.wikid.org/%E3%83%92%E3%82%AC%E3%83%B3%E3%83%90%E3%83%8A
- Rubbish near the door: https://www.penn.museum/sites/expedition/incorporating-the-outdoors-as-living-space/
- Clean middle, messy edge: https://cambridge.org/core/journals/latin-american-antiquity/article/abs/cultivation-intensity-and-residential-site-structure-an-ethnoarchaeological-examination-of-peasant-agriculture-in-the-sierra-de-los-tuxtlas-veracruz-mexico/DB6DFAFFA2D1D7C8B03D5C071F33EEBC
- Stones on roofs, medieval onwards: https://projects.mcah.columbia.edu/jaanus/node/3709

**Not checked:** nothing was run in Godot or Blender. Triangles, copies and goals are estimates; cover counts plant outlines, not leaves. I found no photos of a collapsed thatched house, so C3, C4 and C8 are general knowledge. The fetch tool saved one museum PDF by itself, outside the project; one early search named a 19th-century author.

# Study 3: wells and bridges

Spots are (u, r); sizes in metres. "Attested" = found in a source in D; everything else is ours.

## A. SIX WELLS

**Rules for all six**
- One kit: poles in three lengths, split boards, dug-out log ring, lashings, corded jar, dug-out bucket, gourd dipper, dark shaft wall with water disc, mud apron. Existing textures plus one dark water material.
- The ground is one unbroken mesh, so no real shaft: water sits at y 0.1 inside a dark wall, seen once the camera tips down about 35 degrees.
- Rim 0.85. An invisible cone steeper than 50 degrees on top slides her off.
- The navmesh reads only box shapes and merges all boxes of one body. Give each outlying post its own body; make roofs and cones convex shapes. Seat bodies within 0.1 of the painted ground, or the city test fails.
- 5-6 m marks often hide behind 4.8 m ridges: keep one open lane pointing at each well.

**1. Market: the nodding pole, E(17.5, 117).** A well sweep. Forked post 3.6 tall at E(20.8, 117); pole 6.8 long at 42 degrees, tip y 6.5; boulder on the low end, underside y 1.8. Square board rim 1.2 with corner posts. Best kept: one new pale board, ten jars queuing. Inside: dark water, a bucket afloat. Story: tally cuts on the post, one row per stall; one row stops. Moves: the pole nods 0.1 every 5 s, the rope drips. 2,200 triangles. Solid: 1.25 box, 0.35 post. Attested: plank frame, corded jars; not a sweep this early.

**2. Shrine square: the old giant, E(-9.5, 107).** Dug-out camphor trunk, 2.3 outside, 1.9 inside, split and rope-bound, brim-full (water y 0.65), spilling through a mossy notch among sedge and ferns. Mark: one 6 m pole with a carved water bird that turns in the wind. Inside: a pale wooden face cut from a hoe blade, somebody's last tool, among pots and peach stones. From walking height the water mirrors the sky; look down and a face looks back. 2,100 triangles. Solid: two 1.7 boxes, one turned 45 degrees, top y 0.6, no cone. Attested: the trunk, a mask cut from a hoe, bird-shaped wood for poles.

**3. The Rows: the gourd tent, E(-15, 145)**, on that storehouse's plot. Three poles on a 2.8 circle cross at y 4.4; one runs on to 7. Gourd and hop vines smother it, open on two sides. Rim: log ring 1.1 wide, four rough boards. Worst kept: leaning, deep mud. Inside: green water, fallen leaves. Story: ten gourd dippers on knotted strings, one per family; one string is cut, its dipper cracked in the mud: that family was moved out. Moves: 16 pale gourds sway, leaf-light flickers on water. 5,500 triangles. Solid: 1.15 box, three 0.2 feet. Attested: log lining with four boards; bottle gourds (SCENERY_PLAN).

**4. River Row: the broken boat, W(5.8, 141)**, in plain view from the street bridge. A dug-out's bow stands 5.2 tall, 0.9 narrowing to 0.25, leaning 8 degrees to the river. Cut bow and stern face each other as the rim, mouth 1.3 x 0.9. Mossy, propped, with paddles, fish trap, sedge. Inside: adze marks, brown water. Story: the river was shut to boats, so the boat became the well. Moves: a net hung from the tip swings and drips. 2,400 triangles. Solid: box 1.6 along r x 1.2; bow 0.9 x 0.35. Attested: bow and stern as lining.

**5. West bank: the dyers' roof, W(-17, 119)**, marking the way to the roof ramp. Straw roof 3.2 x 2.8 on four crooked posts, eave 2.4, ridge 4.5, too steep to stand on; grass on the ridge, one sagging corner propped. Board rim 1.2. Story: one side of the rim is a house door, bolt hole and all, the last of somebody's home. Inside: clear water reflecting red. Moves: five wet red cloth strips, 0.3 x 1.0; the rinse stains the mud. 4,600 triangles. Solid: 1.25 box, four 0.2 posts. Attested: reused door; clay models of a gabled house over a well, but for the elite.

**6. Workshop yard: the pot tree, W(23.5, 97.5).** Dead tree at W(24.9, 98), 5 tall, 17 pots hung by the neck from lopped limbs, lowest y 1.9; it shows over the shut fence from the shrine square. Rim: two fired clay rings 1.1 wide, cracked and tied, among sherds and heaped clay. Inside: milky water at y 0.3. Story: two perfect jars on clean undyed cord are the officials' share. Moves: pots turn and glint. 3,900 triangles. Solid: 1.2 box, 0.45 trunk. Attested: pots as linings, not rings this wide.

## B. THE TWO RIVER BRIDGES

Make two new scenes: the Outer ring also uses `bridge_6m.tscn`. The deck box stays.

**Street bridge, W(0, 120): the fallen willow. This is the sight.**
- A willow 11 long, 1.1 to 0.8 thick, lies across the river along r 122.65, against the deck's south edge (y -0.33 to 0.77). Root plate 2.6 across at u 5.2.
- It is still alive: eight shoots 2.5-3.6 tall rise in a row from it, leaves trailing to the water beside the banks. A 2.4 gap in the middle frames the stronghold from the river bed and banks to the south. A low southern sun would light the leaves from behind.
- Deck: 24 split planks, two new and pale, the rest grey with mossy edges; logs and bank posts as in COMMON_BUILDINGS_PARTS.md.
- North rail: five crooked posts and a mossy pole at 0.9, with a 1.6 break.
- Story: knots tied in the shoots, one for each neighbour moved out.
- 6,800 triangles. Trunk box 0.7 wide, so nothing walkable forms on top. Trunk and rails go in the bridge scene; under Blockers they would fail the ground test.

**Yard bridge, W(0, 100): the turf bridge.**
- Five 0.22 logs (y -0.50 to -0.28), thirty uneven cross poles, brushwood, 0.15 of earth. Brown path 1.6 wide, grass shoulders to y 0.12, slumped edges trailing roots and hop, long only within 0.8 of the banks. A hole is patched with a door laid flush.
- North side: four forked posts, one crooked branch, hop vine. South side: open, a half-buried kerb.
- 4,700 triangles.
- Problem: a gravel bar leaves 2.15 of headroom at u 2 today, and 1.95 under these logs. Adding the bridge's rectangle to `flat` in `paint_ground.gd` gives 2.2.

**Rails: solid, 0.95 high, just outside the deck.** They keep walkers and lunging duelists on. A held jump clears them, a tap does not. She drops 2.7 (no fall damage found); a duelist must go round by a ramp, about 32 m (street) or 22 m (yard), on a 16 m leash, so the leap is an escape. The break and the open side let her step off.

## C. THE ROOFTOP CROSSING: yes, a vine bridge

- **Flat:** the boards, y 2.2, 2 wide, u -8 to 6, gaps under 0.05. One 14 x 0.2 x 2 box can replace the seven.
- **May sag:** hand vines, from y 4.7 at the posts to 3.15 mid-span. Loose tails hang to y 1.55 only over water (u -3 to 0.5); over the river ramp (u 1 to 3) nothing below 1.95.
- **Supports**, replacing the two planned trestles: two living trunks at u -3.6, two posts against the workshop wall at u 5.7 (nearer pinches the river ramp), all at r 92.7 and 95.3, 4.6-5.0 tall, 0.3 thick, leaning outwards, a cross log under the boards. Never join two tops with a bar: it reads as a shrine gate.
- **Sides:** vine uprights every 0.5 plus diagonals, 3-4 cm thick, half new and pale, half grey, some in yellow leaf. Solid 0.9 boxes outside the deck. She can leap them: 4.9 down.
- 4,000 triangles.
- **Roof planks:** A-B pale boards with one grey wall board; B-C a woven hurdle by the basket maker. Both 2 x 2, flat.
- **Ramps:** keep boards and cross-sticks. Street ramp: one hand vine, a red strip at its foot. River ramps: mossy lower third, one new pale tread, ferns.

## D. SOURCES

Pages read:
- [Well booklet](https://sitereports.nabunken.go.jp/files/attach/65/65567/140808_1_%E4%BA%95%E6%88%B8%E3%82%92%E3%81%AE%E3%81%9E%E3%81%84%E3%81%A6%E3%81%BF%E3%82%8C%E3%81%B0%E3%83%BC%E8%80%83%E5%8F%A4%E5%AD%A6%E3%81%8B%E3%82%89%E3%81%BF%E3%81%9F%E4%BA%95%E6%88%B8%E3%81%A8%E4%BA%BA%E3%81%AE%E3%81%8B%E3%81%8B%E3%82%8F%E3%82%8A%E3%81%A8%E3%81%BE%E3%81%A4.pdf): log lining with boards, reused door, pot linings, corded jars
- [Kyuhoji](https://www.pref.osaka.lg.jp/o180150/bunkazaihogo/maibun/kyuhougi2.html): bow and stern as lining, late 5th century
- [Ikegami-Sone](https://en.wikipedia.org/wiki/Ikegami-Sone_Site): 2.3 m camphor well
- [Takarazuka tomb 1](https://online.bunka.go.jp/heritages/detail/158928): clay well-houses, early 5th century
- [Nihon Shoki 7](https://zh.wikisource.org/wiki/日本書紀/卷第七): officials cross a fallen giant tree
- [Earth bridges](https://projects.mcah.columbia.edu/jaanus/record/dobashi): usually no rails, grass and moss
- [Iya bridge](https://www.gltjp.com/ja/article/item/21661/): 45 x 2 m, rebuilt every three years
- [Well sweep](https://ja.wikipedia.org/wiki/釣瓶): form, no date

Search extracts only:
- [Mask cut from a hoe](https://www.pref.nara.jp/secure/264293/R3_06_makimukuiseki.pdf), 3rd century
- [Bird-shaped wood with pole holes](https://www.pref.aichi.jp/uploaded/attachment/520698.pdf)
- [Iya hung from trees](https://www.travel.co.jp/guide/article/3722/)
- [Buried willow trunks sprout](https://rakuno.repo.nii.ac.jp/record/4471/files/S-29-1-25.pdf)
- [Knotted pine as a travel prayer](https://www.asahi-net.or.jp/~sg2h-ymst/yamatouta/sennin/arima2.html), 7th century

**Not confirmed:** when sweeps reached Japan; any excavated log or vine bridge of the period; roofed wells for ordinary people; one fallen willow growing a row of trees.

**Not checked:** nothing was run or modelled, including enemy paths round the new rails. Triangles, sight lines, chase distances and jumps are my sums. Spots checked against today's layout only: at least 1.5 from walls, 2.5 from guard routes.

# Study 4: engine and cost

All paths are under `D:/Bleach-Inspired Game/`. "Est." marks estimates; the rest I read, counted or checked in Godot's docs and source.

## A. Where things go

|Thing|Where|Rule|
|---|---|---|
|Homes, lean-tos, sheds, wells, solid clutter|`scenes/levels/city_common/CityCommon_Gameplay.tscn`, `Blockers/Wedge…`|One body each, its box reaching the ground|
|Bridges|`NavSource/Wedge…`, as now|Legs leave the middle 3 m of the river bed open|
|Ropes, cloth, awnings, roof and wall plants, smoke, animals|`CityCommon_Scenery.tscn`, new groups Overhead, Homes, Walls, Smoke, Animals|No collision. Pieces in the old groups must touch the ground, or the test fails|

**Space:** homes stand on a 9 × 8 m grid, 3 m between walls. No home fits between two others; a lean-to up to 1.4 m deep does. The 25 homes must go in the 11 m ring street (about 10, est.), plaza, yard and edges.

**Files:**
- `scenes/world/city/`: new scenes for lean-tos, wells and clutter. For uneven ridges, copy the home scenes, scale only `Model` (0.88–1.12) and give each its own boxes. Their file names must start with `house`.
- `scenes/world/scenery/_build/paint_ground.gd`: add `"Well": 2.6` to `WORN` (matches node names), plus a wet patch like the pig pen's. Treat small clutter like `lantern_post` (lines 160 and 246), or each piece flattens the ground 1.1 m around it.
- `scenes/world/scenery/_build/place_common.gd`: add new homes to `HOUSES`, or they get no weeds. Keep 2 m clear round wells. Roof plants: ray down onto `RoofShape`, reusing grass, fern and hop. Wall plants: `hop_fence` at 0.9 size.
- `tests/smoke/city_common_smoke_test.gd`: `HOUSES`, `HOUSE_COPIES` (33 to about 58), one wall size per scene. The ridge check on line 120 must multiply by the model's scale.

**Limits the tests already enforce:** no solid props on the 2.2 m workshop decks, nothing nearer the inner bank than r 91.3.

**New checks:**
- One reachable well in each of the six parts.
- Nothing overhead below 3.3 m above walkable ground.
- Camera at least 2.5 m from her on 90% of the three walked routes.
- No rope or cloth across the view of the stronghold; today's check only sees solid things.
- No `GreyboxMesh` left in the bridges.

## B. Camera
Use both fixes, heights first. The lens is 2.5 m up at the usual 15° tilt and 3.2 m at 25°.

1. Over walkable ground, the lowest point (sag included) is 3.3 m. The lens then passes underneath up to 27°.
2. Between 1.8 and 3.3 m only where she can't stand: over a counter, over a lean-to's pile, within 0.6 m of a wall. No walk-under roofs: a solid one at 2.2 m pulls the camera in to 1.9 m.
3. Main routes 4 m between walls. Tight lanes 1.5–2 m wide, straight, under 10 m long.
4. A near-camera dissolve in `shaders/foliage.gdshader`, which cloth, rope and awnings will share. It already cuts out leaves, so this costs almost nothing. Leave `city_surface.gdshader` alone: houses would lose their cheap shadow path.

```glsl
// top of fragment()
float near = smoothstep(1.4, 2.6, length(VERTEX)); // metres from the lens
float dots = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))));
if (!IN_SHADOW_PASS && near < dots) { discard; } // its shadow stays whole
```

## C. Cost
- **Merging:** yes, Forward+ merges copies that share mesh, material and detail level. Not mirrored copies, see-through materials or skinned meshes. Here 40 houses drew in 3 calls. New kinds cost draw calls; copies cost only triangles.
- **MultiMesh:** drawn or hidden as a whole, with one detail level for all copies. Use it only for smoke, birds and chickens.
- **Distance limits:** clutter and roof plants 45 m, ropes and cloth 60 m, no shadow under 0.45 m. Leave fading off: it makes things see-through.
- **Occlusion culling:** try last. It costs CPU time, does nothing for sun shadows, and hides only things whose whole bounding box is covered. Wall-high boxes hide nothing taller than the lens; house-shaped ones, 4 m high, hide whole homes from about 13 m. Keep it only if it saves 0.7 ms.

**Budget** (est., worst spot, 1080p):

|Kind|Calls|Triangles in view|ms|
|---|---|---|---|
|25 homes, modelled boxes|60|250k|0.8|
|Lean-tos, sheds: 5 kinds, 2,000 each|60|40k|0.15|
|Wells, clutter: 14 kinds, 1,000 each|110|40k|0.15|
|Overhead: 8 kinds, 400 each|50|15k|0.1|
|Roof and wall plants, existing kinds|20|150k|0.3|
|Smoke, animals, water|10|10k|0.1|
|Light|5|0|0.5|
|**Total**|**315**|**505k**|**2.1**|

**Cap: 8.5 ms and 1,150 calls without people.** The house test ran up to 1.6 times slower on a hot GPU, so 8.5 plus about 2.5 for people (est.) is already the limit.

**People:** keep 500 calls free (est.). The guardian has 35 parts, 10 of them skinned, so eight need about 110 calls, and again in each shadow layer they touch. Joining the skinned parts into three halves that. If calls run over, use 2 shadow layers instead of 4.

If something must go, cut clutter, not light, smoke or cloth: those make the picture.

## D. Cheap movement
- **Cloth, ropes, mats, awnings:** `foliage.gdshader` with plain colours. Vertex red is 0 at the rope and 1 at the hem; sway 0.2 m. Low sun already glows through it.
- **Smoke:** `shaders/land_smoke.gdshader`, about 20 columns scaled 0.12 wide and 0.13 tall (12 m). Tie its fixed 3.4 m wobble to the height. One call.
- **Crows:** one row in `FLOCKS` in `scenes/world/scenery/_build/land.gd`. No new call.
- **Chickens:** about 12 in one MultiMesh, with a new 25-line pecking shader. Two dogs, asleep.
- **River:** `RiverWater` is a still box. Give it a 20-line shader with two sliding ripple layers.
- Skip dripping.

## E. Evening light
Stays in `TEMP_PlaceholderLighting`, as a request to Humaira.
- **Sun:** rotation (−19, −80, 0), just south of west. It lights the street from the side and faces her on the bridge going west. A 4.8 m ridge throws a 14 m shadow. Colour (1.0, 0.76, 0.5), energy 1.8, shadow distance 80 m instead of 120.
- **Haze:** depth fog from 30 to 170 m, at most 0.3, sun scatter 0.25. Nearly free. Any thicker and the fences look hazier than the hills, which ignore fog.
- **Glow:** about 0.4 ms (est.).
- **Shafts:** 6–10 soft additive cards at smoke holes and trees, 0.1 ms (est.). Volumetric fog (density 0.006, length 64, anisotropy 0.6) may cost 0.6–1.2 ms (est.): only if the worst spot stays under the cap.
- **Sky:** warm it, copy its colours into `shaders/land_haze.gdshaderinc`, and tint clouds and smoke, which ignore the sun.
- **Avoid:** SDFGI, VoxelGI, SSR, SSIL, sun angular distance above 0, shadowed lamps, big see-through sheets near the lens.

## F. Pipeline
1. First, a 60-line `tests/perf/town_probe.gd` based on the painterly probe: GPU ms, CPU ms and calls at eight markers.
2. One script, `scenes/world/city/_build/pieces.py`, importing the small house script's functions (loft, pole, board, rope, lash), as the mid-house script does. Models go in `scenes/world/city/models/`.
3. Two materials there on the same two sheets, with `eave_shade` 0 and `wall_tint` 1, or the house shader darkens new pieces like walls. The sheets have no clay, red or salt: use plain-colour foliage materials.
4. `scripts/world/scenery_import.gd`: one line, so models take materials from their own folder.
5. Swap `GreyboxMesh` for the model in the existing scenes and keep the collision. No rebake.
6. One layout table, `scenes/world/city/_build/layout_common.gd`: name, scene, wedge, u, r, turn. Fill it by printing today's positions. It replaces only what it owns; gates, patrols and markers stay. `place_common.gd` reads the same table, so ropes follow their houses.
7. One shell script: layout, walking map, ground, walking map, plants, both city tests, stopping at the first failure. `rebuild_zone01_navmesh.gd` needs no change.

## G. Likely failures
1. The camera jams in tight lanes. Today's eaves already pull it in to 2.1 m at a 25° tilt.
2. The people don't fit: nobody has measured them.
3. A moved house breaks the level: an empty large-monster map (it needs one stretch 5.5 m wide), a ditch within 0.8 m, or a roof route past the shut gate.
4. Clutter flattens the ground, or turns to noise under the brush filter.
5. Shared scenes change the Outer ring too, or a build step is skipped.

So build and measure the market first.

**Not checked:** nothing was run in Godot or Blender. Nobody has seen the dissolve through the brush filter. I found no fog cost for this card and no recorded CPU time. I assumed today's 5.5–6.4 ms came from a cool GPU.

Sources: [merging](https://docs.godotengine.org/en/4.7/tutorials/performance/optimizing_3d_performance.html), [merging code](https://raw.githubusercontent.com/godotengine/godot/4.7-stable/servers/rendering/renderer_rd/forward_clustered/render_forward_clustered.cpp), [culling code](https://raw.githubusercontent.com/godotengine/godot/4.7-stable/servers/rendering/renderer_scene_cull.cpp), [MultiMesh](https://docs.godotengine.org/en/stable/tutorials/performance/using_multimesh.html), [fading](https://docs.godotengine.org/en/4.7/tutorials/3d/visibility_ranges.html), [occlusion](https://docs.godotengine.org/en/stable/tutorials/3d/occlusion_culling.html), [shaders](https://docs.godotengine.org/en/4.7/tutorials/shaders/shader_reference/spatial_shader.html), [shadows](https://docs.godotengine.org/en/4.7/tutorials/3d/lights_and_shadows.html), [fog](https://docs.godotengine.org/en/4.7/tutorials/3d/volumetric_fog.html)
