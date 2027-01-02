# The city (name TBD)

Owners: P (layout & gameplay sections) · A (visual sections) · Status: DRAFT 2026-12-15, for Kiran and Humaira to react to; Common and Outer slices greyboxed

**Decided (Kiran, 2026-12-15):** one city that is the ordinary people's town, the guardian stronghold and the political centre together. It is the first major organized city. It is laid out as a circle with the stronghold in the middle, and wealth falls the further out you go.

Everything marked _(proposal)_ is not decided yet.

## Role in the game
- **Story:** the first time people have lived this close together under one order. The safety it promises is real in the middle and runs out at the edge.
- **Political tension** _(proposal)_: a council of clan heads governs and the guardian order protects. The order hides from the council that it keeps the sword, and what is inside it.
- **Opening** _(proposal)_: she steals the sword at the centre and flees outward. The escape passes through every ring, so the player learns the city's shape and its inequality without being told. Later she has to work her way back in.
- **Pillars:** 2 (stealth among people she won't kill) and 4 (shortcuts and vistas: the centre is visible from everywhere).

## Rings
All radii and heights are _(proposal)_, to be tested in greybox. Each ring is a terrace, so the poor look up at power.

| Ring | Radius | Ground | Who lives there | Buildings | Play |
|---|---|---|---|---|---|
| 1 Stronghold | 0–40 m | +10 m | Guardian order, the sword's shrine | Great raised hall, watchtowers, inner palisade | Hardest stealth; opening and late game |
| 2 Officials | 40–90 m | +5 m | Clan heads, council, envoys | Raised-floor halls in fenced compounds, storehouses, council hall | Stealth: wide, lit, few hiding places |
| 3 Common | 90–160 m | +2 m | Craftspeople, traders, guardian families | Plank houses, workshops, market, storehouses | Stealth: dense, rooftops, crowds' clutter |
| 4 Outer | 160–240 m | 0 m | Farmers, refugees, the orphaned | Sunken thatched pit houses, sheds, broken fences, paddies | Few patrols; monsters get in |

The whole circle is 480 m across: about 18 ha, roughly ten times Zone 01's footprint. At her 4.5 m/s walk, the edge to the centre is under a minute in a straight line, so bends and gates must make it feel longer. Bigger would only add empty ground.

**Sections and economy:** the rings are divided into 17 sections: six are to be built, and three are greyboxed so far. What each one makes, who lives there and what she can trade are in [DISTRICTS_ECONOMY_PLAN](design/city/DISTRICTS_ECONOMY_PLAN.md) (plan, 2026-12-16). The Common ring's [people](design/city/TOWNSPEOPLE_ROUND1.md), their [special homes](design/city/SPECIAL_HOMES.md) and its [gang](design/city/GANG.md) are designed but not built (2027-01-02).

## Keeping it ours
A ring city with the powerful at the centre and the poor outside is close to both Attack on Titan **and Bleach's own city**. The layout is fine to use; these choices make it different:

- **No giant walls.** Rings are divided by moats, earth banks and 3 m palisades.
- **No numbered districts**, no four compass gates, no white-walled grid streets, no black-and-white guards.
- **Gates don't line up.** Each is offset from the last, so there is no straight road to the centre. This is also good for defence, sightlines and performance.
- **One river cuts through the circle.** It enters clean at the top and leaves dirty at the bottom, and it is a stealth route under every boundary.
- **Japanese basis:** moated settlements of the Yayoi period and planned centres of the early Kofun period (see References).

## Building a circle from a 1 m grid
- Each ring boundary is a **12-sided polygon**: straight palisade runs plus one 30° corner piece. At these sizes it reads as round, and the kit stays straight and snaps.
- Each 30° wedge is one rotated parent node. Everything inside it sits on that wedge's own 1 m grid.
- Wealth is shown by **one kit in different conditions**: floor height, roof, timber finish, spacing and clutter change per ring. It is not four separate kits.

## First district: the Common ring by the middle gate (greybox built 2026-12-15)
A 60° slice (two wedges) of ring 3, about 0.9 ha: roughly half Zone 01's footprint, but much denser. It shows two wealth levels at once, because the officials' roofs and the stronghold rise over the gate.

```mermaid
graph LR
  O[Outer gate: arrival] --> M[Market street]
  M --> SH[Ring street and shrine]
  SH --> W[Street: west bank lane, two bridges]
  SH --> R[High: rooftops, planks over the river]
  SH --> L[Low: river bed, under both bridges]
  W --> Y
  R --> Y[Workshop yard: patrol crossing]
  L --> Y
  Y --> G[Middle gate to Officials' ring]
  Y --> SC{{Shortcut: one-way gate}}
  SC -.opens back to.-> SH
```

![Greybox overview](design/city/greybox_overview.png)

Greybox checks (all in `tests/smoke/city_common_smoke_test.gd`):
- [x] She walks from the outer gate to the middle gate by street, rooftop and river.
- [x] The stronghold landmark is visible from the arrival point, the market and the rooftops.
- [x] The shortcut opens only from the yard side and returns to the shrine (81 m → 34 m).
- [x] Patrol routes are walkable on the human navmesh.
- [x] Every edge is closed higher than she can jump. (Fixed 2026-12-21: from the rooftop route she could land on a ledge beside the officials' fence.)

**Run it:** open `scenes/levels/city_common/CityCommon.tscn` and press **F6**. Scene y = 0 is the Common ring's ground; the city centre is the scene origin, so other districts can share the same coordinates.

### Reusing the buildings
Every piece is its own scene in `scenes/world/city/`: `house_small` (and `house_small_grass`, `house_small_side`, `house_small_old`), `house_long`, `storehouse`, `workshop_flat_roof` (walkable roof; also `_weaver`, `_basket`, `_wood`, `_potter`), `firing_mound`, `market_stall`, `palisade_run_4m`, `palisade_corner`, `gate_closed`, `bridge_6m` and `roof_plank_2m` (Outer ring only), `roof_ramp`, `river_ramp`, `crate_1m`, `lantern_post`. For the river: `bridge_willow`, `bridge_turf`, `vine_bridge`, `plank_pale`, `plank_hurdle`, `river_landing`, `water_gate`, `river_fence`, `river_house` (and `river_house_net`, `river_house_reed`), `well_boat`, `well_dyers`, `well_giant`.

**In the Common ring, buildings, crossings and water gates are placed by the tables in `scenes/world/city/_build/layout_common.gd`.** Edit those and run `build_common.sh` in the same folder; anything moved by hand in the scene is put back the next time it runs. The steps below are for the Outer ring.

1. In `CityCommon_Gameplay.tscn`, select a building and press **Ctrl+D**, or drag a scene in from `scenes/world/city/`.
2. Solid things go under `Blockers/WedgeEast` or `WedgeWest`. Things she walks on (bridges, planks, ramps, flat roofs) go under `NavSource/WedgeEast` or `WedgeWest`. Snap to 1 m; each wedge has its own rotated grid.
3. Run the four commands under "After moving a building in the Common ring" in [SCENERY_PLAN](design/scenery/SCENERY_PLAN.md), in order: rebake, shape and paint the ground, rebake, replant. The ground is shaped round the buildings, so a rebake alone leaves a house over a ditch or a door in the weeds. `city_common_smoke_test.gd` catches it if you forget.

**Changing a building scene changes every copy.** When Humaira's model is ready, it replaces the `GreyboxMesh` node inside that one scene; the collision stays.

**`house_small` is the first finished building** (built by P by Blender script, see [HOUSE_SMALL_SPEC](design/city/HOUSE_SMALL_SPEC.md)). It has three [variations](design/city/HOUSE_SMALL_VARIANTS_PLAN.md): grass walls, a side door, and an old patched one. All are the same size with the same collision, so you can swap one for another without rebaking. Each kind is one mesh, and all share two materials. Each copy's brightness, greyness and moss come from where it stands. Its wood look is its digit in `LOOKS` in `scenes/world/city/_build/layout_common.gd` (one digit for each building in `PIECES`; that script writes `look_map.res`). Elsewhere the look comes from where it stands. So just place it; don't scale it negatively or give a copy its own material. Rebuild: `python -I source_art/characters/guardian/scripts/blender_run.py source_art/env/city_house_small/scripts/build_house.py` (add `grass`, `side` or `old` for a variation, and `build_textures.py`; after that one also `python scenes/world/city/_build/wood_looks.py assets/env/city_house_small/T_city_timber_albedo.png scenes/world/city/textures/T_wood_looks.png`, which paints the colours of the timber), then `godot --headless --path . --import`.

**The market and river pieces are models too** (built by P by Blender script, `scenes/world/city/_build/`); progress is in [COMMON_RING_DRESSING](design/city/COMMON_RING_DRESSING.md). The distant city (`city_silhouette*.tscn`) is built by `backdrop.py`, then `build_backdrop.gd`. See [COMMON_BUILDINGS_DESIGN](design/city/COMMON_BUILDINGS_DESIGN.md) (2026-12-22).

**Three better-off houses are finished models too** (dues-keeper, woodworker, guardian's family): [HOUSE_MID_DESIGN](design/city/HOUSE_MID_DESIGN.md) (2026-12-22). Seven copies of `house_mid_corner`, `house_mid_lean` and `house_mid_hood` stand among the 33 small houses. Read its placing rules before you move one: some spots open a way round the shortcut gate.

`city_silhouette.tscn` is the rest of the city as distant shapes: no collision, look only.

**Plants, trees and stones** are in `scenes/world/scenery/`, with their research and rules in [SCENERY_PLAN](design/scenery/SCENERY_PLAN.md). `CityCommon_Scenery.tscn` is written by a script, and so is the ground: its lanes, ditches, banks and puddles are real height, worked out from the layout. **After moving buildings, run the four commands under "After moving a building" in SCENERY_PLAN, in that order.** Solid trees go under `Blockers/Trees`, fenced vegetable plots under `Blockers/Plots`. The Outer ring works the same way, with `place_outer.gd` and `paint_ground.gd -- city_outer`; its ground is still flat.

### Known limits
- She can't climb or crouch yet, so the rooftops use ramps and planks, and the river is 2.7 m deep instead of a crawlspace. The space under raised storehouses is blocked.
- Both gates are closed ends. `*_TEMP_DistrictEdge` fences stand where the next districts will join.
- The coloured boxes are debug marks for lantern light, patrols, hiding spots and routes.

**Not in this district:** the other rings (simple silhouettes only), interiors, shops, dialogue, crowds, background loading. **Missing dependency:** guardian patrol and detection AI does not exist yet. Build it against this greybox, before final art.

## Second district: the Outer ring (greybox built 2026-12-21)
A 120° slice (four wedges) of ring 4, 2 m below the Common ring: the **Breach** (grey mud, right of the fence as you face the centre) and the **Killing Ground** (red-brown earth, left). Both follow section 5 of [DISTRICTS_ECONOMY_PLAN](design/city/DISTRICTS_ECONOMY_PLAN.md).

```mermaid
graph LR
  A[Arrival: Far Paddies edge] --> Y[Scrap yard: large monster, gap in the palisade]
  A --> LN[Lane under the bank]
  Y --> LN
  LN --> F[Market's outer gate, closed: beggars]
  F --> P[Passage: lit, watched]
  P --> K[Butchers' yard]
  K --> B[Bridge] --> S[Slag bank: closed gate to the Forge Row]
  Y --> D[Low: waste ditch under the fence] --> R[River bed]
  R --> S
  R --> W[Closed water gate to the Great Market]
  D --> H[Hanging hides, plank bridge, pig pens] --> S
  K --> SC{{Shortcut: one-way gate}}
  SC -.opens back to.-> SH[Rope-tree shrine]
```

**Since 2 January 2027 it is a ring of camps:** tents round fires, a ruined street along the wall, stalls, pens and defences at the gap. What, why and how to rebuild it: [OUTER_RING_CAMPS](design/city/OUTER_RING_CAMPS.md). Its buildings are placed by `scenes/world/city/_build/layout_outer.gd`; run `build_outer.sh` in the same folder after changing it. The picture below is the older greybox.

**To look around:** press **Esc** in any level and pick an area (`scripts/ui/level_menu.gd`).

![Outer ring greybox](design/city/greybox_outer.png)

Greybox checks (all in `tests/smoke/city_outer_smoke_test.gd`):
- [x] She walks the lane to the forge gate, and the ditch, hides and river routes. The ditch and hides routes stay out of every lamp's light.
- [x] The large monster can come in through the 12 m gap. No enemy notices her on arrival or at the shrine.
- [x] The stronghold is in sight from the arrival point, the scrap yard and the shrine. (Close under the bank, the palisade hides it.)
- [x] Every edge is closed higher than she can jump, and nothing beside the ramps lets her walk around the lit passage.
- [x] Each section has loops for 15 walkers and 10 grey figures in place.
- [x] The shortcut opens only from the Killing Ground (128 m → 90 m back to the shrine, and it skips the lit passage).

**Run it:** open `scenes/levels/city_outer/CityOuter.tscn` and press **F6**. Rebake with `-- city_outer`.

**New pieces** in `scenes/world/city/`: `shack_lean`, `shack_tent`, `shack_boards`, `pit_house`, `pit_house_patched`, `windbreak`, `fire_pit`, `hook_post`, `rope_tree`, `guard_post_ruined`, `scrap_heap`, `bone_heap`, `butcher_shed`, `pig_pen`, `hide_frame`, `smokehouse`, `bank_ramp`, `person_standin` (looks only) and `city_silhouette_outer`. Solid things go under `Blockers/<wedge>/Buildings`. All are grey stand-ins.

**Shack roofs** have an invisible block on top, because the plan says they won't hold her. Pig pens are 1.5 m high so she can't jump in.

**Limits:** the people don't move and the smoke, pigs and lamps have no rules yet. The gate to the Common ring is closed and the two city levels aren't joined. The story props (meat piles, hoe tag, essence ash) aren't placed.

## Performance target
60 fps at 1080p on the RTX 3050 Laptop with 8 guardians in view and the painterly filter on (the bar in `design/guardians/guardian_production_BRIEF.md`). Measure it on one finished street corner before dressing the rest.

## Visual sections — A
_Starting suggestions from P; Humaira hasn't reviewed them._
- Mood / time of day / weather:
- Landmark: the stronghold's great hall on its rise.
- Kit list to agree: post, plank wall, wattle wall, raised floor, stairs, thatch roof (slope, ridge, gable), pit-house shell, storehouse, palisade run, 30° palisade corner, gate, watchtower, bridge, bank edge, 3–4 clutter props.
- Colour by ring:

## Open decisions
1. Is this district the vertical slice, or does it come after? (Scope lock is this week.)
2. Does the theft happen here as the opening? If so, what is Zone 01: the land outside the walls?
3. ~~Who rules?~~ **Decided by Kiran, 2026-12-16:** an uneasy split. The order holds safety and takes the rice; the clan heads hold the iron.
4. Where is the hideout: in the outer ring or outside the city?
5. `VISION.md` is edited jointly. Its "hideout hub" structure needs a line about the city if both agree.
6. How does this city relate to the later city in `WORLD_BIBLE.md`: the same place, or is it destroyed?

## References
- [Yoshinogari](https://en.wikipedia.org/wiki/Yoshinogari_site) (Yayoi): two inner enclosures inside a larger outer moat. Its [South Inner Enclosure](https://www.yoshinogari.jp/en/introduction/restore/minaminaikaku/) has watchtowers where the moat bulges outward, pit dwellings and a meeting hall.
- [Makimuku](https://en.wikipedia.org/wiki/Makimuku_ruins) (early Kofun): large aligned buildings and a canal; some researchers suggest it was Japan's first city.
- Neither was a neat circle sorted by wealth. That part is our invention.
- These come from search summaries. Check primary sources before modelling.
